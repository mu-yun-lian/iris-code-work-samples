# Agent Handoff Error State Specification

**Version:** 1.0 (working draft) · **Date:** 2026-12-27
**Scope:** one agent transfers a bounded task and its state to another agent, then either receives a terminal result or recovers. No external actions, payments, or third-party contact are part of this specification.
**Examples:** synthetic. **Normative terms:** MUST, SHOULD, and MAY are used as requirements on an implementation, not as claims about a standard.

## 1. Model

A handoff has one **task ID**, one **handoff ID**, one **idempotency key**, and one **state version**. The sender owns the task until the receiver accepts; the receiver owns execution after acceptance. Ownership MUST be explicit in the envelope. Neither side may infer ownership from elapsed time or message order.

**States:** `CREATED → OFFERED → ACCEPTED → RUNNING → HANDOFF_PENDING → COMPLETED` with terminal `FAILED` and `CANCELLED`. `RECOVERING` is a sub-state of `HANDOFF_PENDING` and may return to `RUNNING` or move to `FAILED`.

**Invariants**

1. At most one party holds the execution lease for a task at a time.
2. A retried request with the same idempotency key MUST NOT create a second side effect.
3. A receiver MUST NOT execute work whose state version is older than the last version it accepted.
4. Every transition MUST name the actor, the prior state version, the new state version, and a timestamp.
5. A task MUST eventually reach a terminal state or emit an explicit `RECOVERING` record with a deadline.

## 2. The six failure modes and recovery expectations

| # | Failure | Detection signal | Recovery expectation | Retry rule | Required evidence |
|---|---|---|---|---|---|
| F1 | **Missing context** — the receiver starts without the task state, constraints, or required artifacts. | Receiver rejects the envelope with `MISSING_CONTEXT`; required fields are absent; a referenced artifact cannot be resolved. | Sender MUST re-offer the same handoff ID with the missing fields and a higher state version only after the receiver confirms no execution lease was taken. If the receiver already started, stop it, mark `RECOVERING`, and replay from the last checkpoint. | Retry the offer with the same idempotency key; do not create a new handoff ID. | Envelope with field-level errors; artifact manifest and hashes; lease status. |
| F2 | **Duplicate execution** — both sender and receiver believe they own the task, or a retry starts a second worker. | Two leases or two active workers for one task; conflicting state versions; duplicate idempotency key with different payload. | The lease holder MUST win; the other worker MUST stop before any new side effect. If a duplicate side effect is detected, record it as an incident and do not silently discard it. | Same idempotency key returns the prior result; a different payload with the same key is rejected as `IDEMPOTENCY_CONFLICT`. | Lease records; worker IDs; idempotency key; side-effect log. |
| F3 | **Stale or conflicting state** — receiver acts on an old version or receives two incompatible versions. | `stateVersion` lower than the receiver's last accepted version; two envelopes with the same version and different hashes; optimistic-concurrency conflict. | Receiver MUST reject the stale write with `STALE_VERSION`; sender MUST fetch the latest version, merge only if the fields are independently owned, or fail with `CONFLICT`. No silent last-writer-wins for task state. | Retry only after rebasing on the latest version; preserve both conflicting payloads for review. | Version/hash history; conflicting payloads; merge or failure decision. |
| F4 | **Partial side effect** — work was performed but the result or acknowledgment was not durably recorded before the handoff failed. | Sender times out on submit; receiver has an execution record but no terminal result; idempotency store lacks the result. | On recovery, query the receiver's idempotency record for the key before re-executing. If a completed result exists, return it; if the side effect is ambiguous, mark `RECOVERING` and require an explicit reconciliation step before retrying. Never blind-retry a non-idempotent action. | Reuse the same idempotency key; read-before-write; only retry after the side effect is confirmed absent. | Side-effect log; idempotency record; checkpoint; reconciliation result. |
| F5 | **Authority or capability lost** — the receiver no longer has the credential, permission, or capability required by the task. | Authorization error; capability check fails; permission expiry before the deadline; role changed. | Receiver MUST stop before further side effects and return `AUTHORITY_LOST`. Sender may re-offer only after the required authority is restored and the receiver re-validates it; if the task cannot proceed, mark `FAILED` with a clear reason. | Do not retry the same unauthorized action; retry only after a successful authorization check. | Permission check result; credential expiry or role record; stop timestamp. |
| F6 | **Unbounded wait** — no terminal state or recovery deadline is reached; both sides wait indefinitely. | No heartbeat within the agreed interval; deadline passed; `RECOVERING` older than its expiry; repeated retry budget exhausted. | The waiting side MUST mark `FAILED` or `RECOVERING` with a deadline, notify the owner, and release or expire the lease. A silent worker MUST NOT hold the task forever. If the deadline is extended, record who approved it and the new deadline. | Retry only within a bounded budget; after budget exhaustion, stop and escalate to the task owner. | Heartbeat history; deadline; lease expiry; escalation record. |

## 3. Handoff envelope

The envelope is the unit of transfer. It MUST contain the fields below; additional fields MAY be carried under `extensions` but MUST NOT change the meaning of these fields.

```json
{
  "handoffId": "ho_7f3c1a",
  "taskId": "task_2026_12_27_001",
  "idempotencyKey": "idem_9c1b2a",
  "stateVersion": 4,
  "fromAgent": "sender-agent-01",
  "toAgent": "receiver-agent-07",
  "lease": {"holder": "receiver-agent-07", "expiresAt": "2026-12-27T17:00:00Z"},
  "deadline": "2026-12-27T17:30:00Z",
  "capabilities": ["read:artifacts", "write:result"],
  "artifacts": [{"name": "input.json", "sha256": "…", "mediaType": "application/json"}],
  "checkpoint": {"verified": true, "lastSafeStep": 3},
  "status": "OFFERED",
  "failure": null,
  "recovery": {"strategy": "read-before-write", "maxAttempts": 2, "deadline": "2026-12-27T17:15:00Z"}
}
```

Rules:

- `handoffId` MUST be stable for the life of one handoff; a retry MUST reuse it.
- `idempotencyKey` MUST be unique per logical side effect, not per transport attempt.
- `stateVersion` MUST increase monotonically on every state change.
- `lease.expiresAt` and `deadline` MUST be absolute UTC timestamps; a lease MUST NOT outlive the task deadline.
- `artifacts[].sha256` MUST match the exact bytes transferred; a missing or mismatched hash is F1.
- `failure` MUST be null on success and MUST contain `code`, `message`, `retryable`, and `detectedAt` on failure.

## 4. Recovery flow (normative)

1. **Read** the receiver's idempotency record for `idempotencyKey`.
2. **Classify:** completed result exists → return it; no record → safe to retry only if the action is idempotent or the checkpoint proves no side effect; ambiguous record → enter `RECOVERING`.
3. **Stop** any duplicate worker and record the lease winner.
4. **Reconcile** ambiguous side effects explicitly; do not infer success from a timeout.
5. **Retry** with the same idempotency key, within the retry budget and before the recovery deadline.
6. **Terminate** with `COMPLETED` or `FAILED` and emit the evidence record.

## 5. Acceptance tests (synthetic)

- **T1 (F1):** Offer without `artifacts`. Receiver returns `MISSING_CONTEXT`; no lease is granted; sender re-offers same `handoffId` with artifacts. Pass if no side effect occurred.
- **T2 (F2):** Two workers present the same task with different worker IDs. Only the lease holder executes; the other records `LEASE_LOST`. Pass if the side-effect log contains one execution.
- **T3 (F3):** Receiver has version 5; sender sends version 4. Receiver returns `STALE_VERSION`; no state change. Pass if version remains 5.
- **T4 (F4):** Side effect is written, then submit times out. Recovery reads the idempotency record, finds the completed result, and returns it without re-execution. Pass if the side-effect count is 1.
- **T5 (F5):** Capability is revoked mid-task. Receiver stops before the next side effect and returns `AUTHORITY_LOST`; sender does not retry the unauthorized action. Pass if no unauthorized call is recorded.
- **T6 (F6):** Receiver stops heartbeating; lease expires. Sender marks the task `RECOVERING` with a deadline, then `FAILED` after the retry budget. Pass if the lease is released and the deadline is recorded.

## 6. Out of scope and unknowns

- This document does not prescribe a transport, serialization format, vendor, or authentication mechanism.
- No real agent runtime was tested; the six failures are design-level scenarios with synthetic acceptance tests.
- Clock skew, message ordering, and network partitions are assumed to be detectable by the implementation; the spec does not solve them.
- The specification does not define legal liability or data-protection duties.

## 7. Public references (checked 2026-12-27)

- CloudEvents 1.0.2 specification — <https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md>
- RFC 9110, HTTP Semantics (idempotent methods) — <https://www.rfc-editor.org/rfc/rfc9110>
- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>
- W3C Verifiable Credentials Data Model 2.0 — <https://www.w3.org/TR/vc-data-model-2.0/>

These references inform terminology and review design; the six failure modes and recovery rules are original to this draft.
