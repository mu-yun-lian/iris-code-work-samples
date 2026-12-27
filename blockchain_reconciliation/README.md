# Blockchain Payment Reconciliation Prototype — delivery README

## What is delivered

- `ledger.py` — SQLite event ledger with idempotency and natural-key deduplication.
- `reconcile.py` — CLI that ingests `sample_events.json` and prints a JSON reconciliation summary.
- `sample_events.json` — 18 synthetic events across 12 payment IDs (10 payments are created; two invalid events are rejected).
- `test_reconciliation.py` — 9 tests covering totals, status counts, duplicates, partials, out-of-order events, overpayment, replay safety and the CLI.
- `README.md` — this file.

## Architecture

Every event has an `idempotency_key` (defaults to `event_id`) and an on-chain natural key `(tx_hash, log_index)`. The ledger checks both before inserting anything; a replay is returned as `DUPLICATE_EVENT` or `DUPLICATE_NATURAL` and cannot change the payment's received amount. Payments are a separate table so a replay never creates a second row. All amounts use Decimal and two-decimal rounding. No RPC, private key, wallet, or mainnet transaction is used.

The sample covers:

- successful full payment (`pay_001`),
- pending (`pay_002`),
- failed (`pay_003`),
- duplicate event by idempotency key (`pay_004`),
- duplicate by `(tx_hash, log_index)` with a different event id (`pay_005`),
- two partials summing to the expected amount (`pay_006`),
- partial + duplicate + final partial (`pay_007`),
- out-of-order partials (`pay_008`),
- unsupported event type (`pay_009`, rejected),
- overpayment (`pay_010`, flagged),
- missing `tx_hash` (`pay_011`, rejected),
- clean settlement (`pay_012`).

Expected summary: 10 payments, expected `720.00`, received `605.00`, outstanding `115.00`; success 7, pending 1, failed 1, overpaid 1; 3 duplicate events and 2 rejected events.

## Run and verify

```bash
python -m unittest -v test_reconciliation
python reconcile.py --events sample_events.json --db ledger.db --reset
```

No third-party packages are needed. The database is local and can be deleted safely; it contains only synthetic events.

## Method, provenance and limitations

This is a local design prototype for reconciliation logic, not a chain indexer. The event identity and idempotency rules are original; general event-envelope terminology follows the CloudEvents 1.0.2 specification and RFC 9110, both checked on 2026-12-27:

- https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md
- https://www.rfc-editor.org/rfc/rfc9110

Limitations:

- No real chain data, RPC, confirmations, reorg handling, fees, decimals, or ERC-20 transfer parsing.
- `tx_hash` is treated as an opaque string; `log_index` is assumed unique for a transfer log.
- The sample uses USD strings; a production model needs token decimals and a canonical amount representation.
- `payment_succeeded` of 100 followed by a partial would be flagged OVERPAID rather than interpreted as a correction; explicit reversal events are out of scope.
- This is not an accounting ledger and does not provide legal or tax advice.
