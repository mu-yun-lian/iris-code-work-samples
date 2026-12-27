# Synthetic Payment Webhook Idempotency Test Harness — delivery README

## What is delivered

- `harness.py` — local, in-memory webhook receiver with event-id dedupe, payload digest conflict detection, out-of-order terminal-state protection and quarantine.
- `test_webhooks.py` — six tests (normal, duplicate, out-of-order, pending-after-success, unknown type, same-id/different-payload).
- `README.md` — this file.

## The six cases

1. `payment_created` → `payment_succeeded` builds one payment and reaches `SUCCESS`.
2. The same event id delivered twice is `DUPLICATE` and does not add an event.
3. A succeeded event before a created event keeps the terminal `SUCCESS` state.
4. A late pending event does not regress `SUCCESS`.
5. An unsupported event type is quarantined and does not create or change a payment.
6. The same event id with a different payload is an `IDEMPOTENCY_CONFLICT`.

## Method and provenance

The harness uses an in-memory event store keyed by `event_id`, plus a SHA-256 digest of the canonical payload. Terminal statuses (`SUCCESS`, `FAILED`) are never regressed by a late lower-rank event. This mirrors the safe-retry/idempotency rules in the runnable retry client sample. CloudEvents 1.0.2 and RFC 9110 were checked on 2026-12-27 for event-id/idempotency terminology:

- https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md
- https://www.rfc-editor.org/rfc/rfc9110

No external network, webhook provider, secret, or transaction is used. All events are synthetic.

## Limitations and unknowns

- In-memory only; production needs durable storage and exactly-once/at-least-once semantics at the boundary.
- No signature verification or replay-window check is implemented.
- Terminal-state precedence is a local design choice; a payment reversal event is out of scope.
- The harness does not test SQLite or concurrent writers; use a lock/transaction in production.
- No claim is made about any provider's real webhook behavior.

## Verify

```bash
python -m unittest -v test_webhooks
```

Observed on 2026-12-27: six tests passed.
