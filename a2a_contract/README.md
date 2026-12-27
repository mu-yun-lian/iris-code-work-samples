# Agent-to-Agent Message Contract Validation Prototype — delivery README

## What is delivered

- `message-schema.json` — JSON Schema (draft 2020-12) for a bounded A2A message.
- `messages.json` — six synthetic messages.
- `validate_messages.py` — schema + local semantic checks.
- `test_messages.py` — six tests asserting every outcome.
- `README.md` — this file.

## The six messages

1. `m1` — valid request; accepted.
2. `m2` — missing `task_id`; `INVALID`.
3. `m3` — `state_version` is a string, not an integer; `INVALID`.
4. `m4` — reuses `idem-1`; `DUPLICATE`.
5. `m5` — task A version 1 after version 2 was accepted; `STALE`.
6. `m6` — requests `write:root` outside the allowed set; `UNSUPPORTED_CAPABILITY`.

Schema validation is separated from semantics: shape errors are `INVALID`, while duplicate idempotency keys, version regressions and unapproved capabilities are typed semantic outcomes.

## Method and provenance

The schema and messages are original synthetic examples. Validation uses `jsonschema` 4.26.0 and only local files. General event/contract terminology was checked against CloudEvents 1.0.2 and RFC 9110 on 2026-12-27:

- https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md
- https://www.rfc-editor.org/rfc/rfc9110

## Limitations and unknowns

- No transport, authentication, signature, or delivery guarantee is modeled.
- The allowed capability set is deliberately tiny; production needs a registry and scope mapping.
- State versions are per task in this prototype; multi-agent leases are out of scope.
- A valid message here is structurally and locally acceptable; it does not prove runtime authorization.

## Verify

```bash
python validate_messages.py
python -m unittest -v test_messages
```

Observed on 2026-12-27: six messages; six tests passed; `m1` valid, `m2`/`m3` invalid, `m4` duplicate, `m5` stale, `m6` unsupported capability.
