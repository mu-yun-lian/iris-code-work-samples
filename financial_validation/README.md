# Synthetic Financial Dataset Validation — delivery README

## What is delivered

- `data.json` — 20 synthetic rows with intentional data-quality defects.
- `validate.py` — standard-library validator and CLI.
- `test_validate.py` — six tests asserting the exact expected findings.
- `README.md` — this file.

## Dataset and expected findings

The 20 rows are synthetic. Fields: `id`, `account_id`, `date`, `amount`, `currency`, `quantity`, `unit_price`, `unit`.

Expected findings for the supplied file:

- **Duplicate IDs:** `TX-003` at rows 3 and 8 (one duplicate group).
- **Missing values:** 4 fields — row 5 `account_id`, row 9 `amount`, row 13 `currency`, row 17 `quantity`.
- **Unit errors:** 1 — row 11 `unit = "kg"` (allowed: `share`, `unit`).
- **Arithmetic errors:** 1 — row 15 amount `999.00`, expected `30.00` for quantity 3 × unit price 10.00.
- **Row count:** 20.

The validator also flags unknown currencies outside `{USD, EUR}` and reports arithmetic mismatches rounded to cents. It is a data-quality check, not an accounting audit.

## Method and provenance

The checks are literal, independently verifiable computations:

1. Group rows by `id` and report any group with more than one row.
2. For each required field, report a row if the key is absent, null, or an empty string.
3. Compare `currency` and `unit` to explicit allow-lists.
4. Compute `quantity × unit_price` with Decimal and compare to `amount` at two decimal places.

No real financial data, customer identifiers, market prices, or external services are used. Monetary examples are synthetic. The method is original; general data-quality terminology was checked against the public references below on 2026-12-27:

- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>
- W3C Verifiable Credentials Data Model 2.0 — <https://www.w3.org/TR/vc-data-model-2.0/>

## Limitations and unknowns

- This is a synthetic teaching example, not a production ledger validator.
- Dates are checked for presence only; no timezone or date-range validation is performed.
- `unit` and `currency` allow-lists are intentionally small; real use requires a controlled taxonomy.
- Arithmetic uses Decimal but does not model taxes, fees, FX conversion, or rounding policy.
- The validator reports findings; it does not repair, deduplicate, or write back data.

## Verify

Run:

```bash
python validate.py data.json
python -m unittest -v test_validate
```

Observed on 2026-12-27:

- `row_count`: 20
- `duplicate_ids`: 1
- `missing_fields`: 4
- `unit_errors`: 1
- `arithmetic_errors`: 1
- Tests: 6 passed.

CLI exit code is `2` when findings are present and `0` when the dataset is clean; that is intentional so a pipeline can gate on it.
