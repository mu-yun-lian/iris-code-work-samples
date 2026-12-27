# On-Chain Data Missingness Test Suite — delivery README

## What is delivered

- `cases.json` — six synthetic cases with inputs, context, and expected handling.
- `missingness.py` — a small classifier that returns an explicit status and handling for each case. It does not call an RPC.
- `test_missingness.py` — seven tests (six per-case plus a count check).
- `README.md` — this file.

## The six cases

| ID | Case | Expected status | Test expectation |
|---|---|---|---|
| C1 | Absent field | `ABSENT` | Absence is not zero; quarantine the row. |
| C2 | Explicit null | `NULL_VALUE` | Report a null finding; keep out of totals. |
| C3 | Truncated bytes | `TRUNCATED` | Reject decoded value; do not pad. |
| C4 | Zero versus absent | `ZERO_VALUE` | Zero is a valid observed value. |
| C5 | Stale block | `STALE` | Wait for confirmations; do not count yet. |
| C6 | Duplicate log | `DUPLICATE` | Deduplicate on `(tx_hash, log_index)`. |

## Why this matters

On-chain decoders can produce four different-looking states—absent, null, zero, and truncated—that a careless pipeline may collapse into `0`. That collapse is not a cosmetic bug: it changes totals and can turn an unknown balance into a confident but wrong number. The suite makes each state explicit and forces a handling choice. The duplicate case adds the identity axis: two identical-looking logs can be the same event, so the unit is `(tx_hash, log_index)`, not just a transaction hash.

## Method and provenance

The six cases and the classifier are original synthetic examples. They use only local JSON; no live chain, RPC, wallet, or external service is touched. General event-envelope and idempotency terminology was informed by the CloudEvents specification and RFC 9110, both checked on 2026-12-27:

- <https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md>
- <https://www.rfc-editor.org/rfc/rfc9110>

No source text is reproduced.

## Limitations and unknowns

- The classifier is a teaching example, not a production decoder. It does not parse ABI data or validate signatures.
- `C5` uses a simplified confirmation rule; production reorg handling needs a finality policy and a re-query strategy.
- `C6` uses `(tx_hash, log_index)` as identity; chains or indexers with different identity rules need their own key.
- No real chain data was inspected; all values are synthetic.
- The suite does not cover timestamp skew, missing receipts, or inconsistent block hashes.

## Verify

```bash
python missingness.py
python -m unittest -v test_missingness
```

Observed on 2026-12-27: `cases.json` has 6 cases; `missingness.py` emits six results; `test_missingness` reports 7 tests passing.

Expected result statuses in order: `ABSENT`, `NULL_VALUE`, `TRUNCATED`, `ZERO_VALUE`, `STALE`, `DUPLICATE`.
