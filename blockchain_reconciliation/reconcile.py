"""Run the synthetic reconciliation ledger and print a JSON summary."""
from __future__ import annotations

import argparse
import json
import os
import sys

from ledger import Ledger


def run(events_path: str, db_path: str, reset: bool = False) -> dict:
    if reset and db_path != ":memory:" and os.path.exists(db_path):
        os.remove(db_path)
    ledger = Ledger(db_path)
    try:
        with open(events_path, encoding="utf-8") as handle:
            events = json.load(handle)
        results = [ledger.ingest(event) for event in events]
        return ledger.summary(results)
    finally:
        ledger.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", default="sample_events.json")
    parser.add_argument("--db", default="ledger.db")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    summary = run(args.events, args.db, args.reset)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
