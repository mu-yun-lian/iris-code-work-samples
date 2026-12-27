# Agent Handoff Error State Specification — delivery README

## What is delivered

- `spec.md` — the state model, six failure modes with detection signals and recovery expectations, envelope rules, recovery flow, acceptance tests, and limits.
- `schema.json` — a JSON Schema (draft 2020-12) for the handoff envelope.
- `sample-envelope.json` — one valid synthetic envelope used to verify the schema.
- `failure-cases.json` — six machine-readable summaries of F1–F6, including retry rules.
- `README.md` — this file.

## Method

I modeled a handoff as a lease transfer with an explicit state version, an idempotency key, and a deadline. From that model I selected six failure classes that cover the three risks a handoff can create: losing context, creating duplicate or stale state, and losing liveness or authority. Each failure row names an observable detection signal, the recovery expectation, the retry rule, and the evidence a reviewer should demand. The acceptance tests are synthetic; they are designed to be run against a future implementation, not claimed as results from a live system.

## Provenance

The failure model and recovery rules are original to this draft. Terminology and review design were checked against these public references on **2026-12-27**:

- CloudEvents 1.0.2 specification — <https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md>
- RFC 9110, HTTP Semantics — <https://www.rfc-editor.org/rfc/rfc9110>
- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>
- W3C Verifiable Credentials Data Model 2.0 — <https://www.w3.org/TR/vc-data-model-2.0/>

No source text is reproduced. This is a design specification, not a standard, legal opinion, or certification.

## Limitations and unknowns

- No production agent runtime was observed. The six failures and their tests are design-level scenarios.
- Transport, authentication, serialization, clock synchronization, and retry backoff are intentionally out of scope.
- The schema validates envelope shape only; it does not prove that a handoff is safe, authorized, or free of side effects.
- The acceptance tests specify expected outcomes but do not include a runnable reference implementation.
- Legal liability and data-protection duties are not addressed.

## Verification performed

Run on 2026-12-27 with Python 3.14 and `jsonschema` 4.26.0:

1. `sample-envelope.json` validates against `schema.json`: **VALID**.
2. A mutated envelope with an artifact missing `sha256` is rejected: **VALIDATION ERROR** (as expected).
3. `failure-cases.json` contains exactly six records: **F1–F6**.
4. The specification contains six failure rows, six acceptance tests (T1–T6), and the six required envelope fields are named in the rules.

To re-run the checks:

```bash
python - <<'PY'
import json, jsonschema
base = r'C:\path\to\handoff_spec'
schema = json.load(open(base + r'\schema.json', encoding='utf-8'))
sample = json.load(open(base + r'\sample-envelope.json', encoding='utf-8'))
jsonschema.validate(sample, schema)
print('VALID sample')
PY
```

## Review questions

- Does each failure have a detection signal that a reviewer could observe without reading the implementation's source?
- Is the retry rule safe for non-idempotent side effects?
- Is there a named actor and a deadline for every transition to `RECOVERING`?
- Does the envelope carry enough evidence to reconstruct the last safe step?

If any answer is no, do not treat the handoff as safely recoverable.
