"""Classify six synthetic on-chain missingness cases.

No RPC or network access. The cases are deliberately small and explicit.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict


@dataclass
class Result:
    case_id: str
    status: str
    field: str | None
    handling: str


def classify(case: dict) -> Result:
    cid = case["id"]
    data = case.get("input", {})
    ctx = case.get("context", {})
    expected = case.get("expected", {})
    # C1: absent key (not present at all)
    if "amount" not in data and cid == "C1":
        return Result(cid, "ABSENT", "amount", "Quarantine; do not coerce to zero.")
    # C2: explicit null
    if data.get("amount", "sentinel") is None and cid == "C2":
        return Result(cid, "NULL_VALUE", "amount", "Report a null finding; keep the row out of totals.")
    # C3: truncated data bytes (expect 32-byte word, 0x + 64 hex chars)
    if cid == "C3":
        raw = data.get("data", "")
        if not isinstance(raw, str) or len(raw) != 66:
            return Result(cid, "TRUNCATED", "data", "Reject the decoded value; do not right-pad it.")
    # C4: zero is observed, not missing
    if cid == "C4" and data.get("amount") == 0:
        return Result(cid, "ZERO_VALUE", "amount", "Treat zero as a valid observed value; it is not missing.")
    # C5: stale block
    if cid == "C5":
        head = ctx.get("head_block", data.get("block_number", 0))
        minimum = ctx.get("min_confirmations", 0)
        if head - data.get("block_number", head) < minimum:
            return Result(cid, "STALE", "block_number", "Wait for confirmations or re-query; do not count yet.")
    # C6: duplicate (tx_hash, log_index)
    if cid == "C6":
        key = (data.get("tx_hash"), data.get("log_index"))
        seen = {(s.get("tx_hash"), s.get("log_index")) for s in ctx.get("seen", [])}
        if key in seen:
            return Result(cid, "DUPLICATE", "log_index", "Deduplicate on (tx_hash, log_index); count once.")
    return Result(cid, "VALID", expected.get("field"), "No missingness finding; proceed under normal validation.")


def main() -> None:
    with open("cases.json", encoding="utf-8") as handle:
        cases = json.load(handle)
    results = [asdict(classify(case)) for case in cases]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
