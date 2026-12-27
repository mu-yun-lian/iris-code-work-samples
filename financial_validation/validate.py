"""Validate a small synthetic financial dataset.

Checks: duplicate ids, missing required values, allowed units/currencies,
and amount == quantity * unit_price (rounded to cents).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

REQUIRED = ("id", "account_id", "date", "amount", "currency", "quantity", "unit_price", "unit")
ALLOWED_CURRENCIES = {"USD", "EUR"}
ALLOWED_UNITS = {"share", "unit"}


def validate(rows: list[dict]) -> dict:
    duplicates: dict[str, list[int]] = defaultdict(list)
    missing: list[dict] = []
    unit_errors: list[dict] = []
    arithmetic_errors: list[dict] = []

    for index, row in enumerate(rows, start=1):
        if row.get("id") is not None:
            duplicates[str(row["id"])].append(index)
        for field in REQUIRED:
            if field not in row or row[field] is None or row[field] == "":
                missing.append({"row": index, "field": field})
        if row.get("currency") and row["currency"] not in ALLOWED_CURRENCIES:
            unit_errors.append({"row": index, "field": "currency", "value": row["currency"], "allowed": sorted(ALLOWED_CURRENCIES)})
        if row.get("unit") and row["unit"] not in ALLOWED_UNITS:
            unit_errors.append({"row": index, "field": "unit", "value": row["unit"], "allowed": sorted(ALLOWED_UNITS)})
        try:
            amount = Decimal(str(row["amount"]))
            quantity = Decimal(str(row["quantity"]))
            price = Decimal(str(row["unit_price"]))
            expected = (quantity * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            actual = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if actual != expected:
                arithmetic_errors.append({
                    "row": index, "id": row.get("id"), "amount": str(actual),
                    "expected": str(expected), "quantity": str(quantity), "unit_price": str(price)
                })
        except Exception:
            # Missing values are already reported; malformed numbers are a separate missing finding.
            if row.get("amount") is not None and row.get("quantity") is not None and row.get("unit_price") is not None:
                missing.append({"row": index, "field": "numeric_amount_quantity_price"})

    return {
        "row_count": len(rows),
        "duplicates": [{"id": key, "rows": positions} for key, positions in sorted(duplicates.items()) if len(positions) > 1],
        "missing": missing,
        "unit_errors": unit_errors,
        "arithmetic_errors": arithmetic_errors,
        "summary": {
            "duplicate_ids": sum(1 for positions in duplicates.values() if len(positions) > 1),
            "missing_fields": len(missing),
            "unit_errors": len(unit_errors),
            "arithmetic_errors": len(arithmetic_errors),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="data.json")
    args = parser.parse_args()
    with open(args.path, encoding="utf-8") as handle:
        rows = json.load(handle)
    report = validate(rows)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not (report["duplicates"] or report["missing"] or report["unit_errors"] or report["arithmetic_errors"]) else 2


if __name__ == "__main__":
    sys.exit(main())
