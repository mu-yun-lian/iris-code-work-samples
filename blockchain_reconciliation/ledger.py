"""Local synthetic blockchain payment reconciliation prototype.

No RPC, no private keys, no mainnet transfers. The ledger is a SQLite event store
that deduplicates on an idempotency key and on the on-chain natural key
(tx_hash, log_index), then derives a payment status from explicit events.
"""
from __future__ import annotations

import json
import sqlite3
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENTS = Decimal("0.01")
ALLOWED_TYPES = {"payment_pending", "payment_failed", "payment_partial", "payment_succeeded"}
STATUS_BY_TYPE = {
    "payment_pending": "PENDING",
    "payment_failed": "FAILED",
    "payment_partial": "PARTIAL",
    "payment_succeeded": "SUCCESS",
}
REQUIRED = ("event_id", "payment_id", "expected_amount", "currency", "event_type", "tx_hash", "log_index", "amount")


def money(value) -> Decimal:
    try:
        return Decimal(str(value)).quantize(CENTS, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"invalid amount: {value!r}") from exc


class Ledger:
    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS payments (
                payment_id TEXT PRIMARY KEY,
                expected_amount TEXT NOT NULL,
                currency TEXT NOT NULL,
                received_amount TEXT NOT NULL DEFAULT '0.00',
                status TEXT NOT NULL,
                last_event_id TEXT
            );
            CREATE TABLE IF NOT EXISTS events (
                idempotency_key TEXT PRIMARY KEY,
                event_id TEXT NOT NULL,
                payment_id TEXT NOT NULL,
                tx_hash TEXT NOT NULL,
                log_index INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                amount TEXT NOT NULL,
                block_number INTEGER,
                event_time TEXT,
                outcome TEXT NOT NULL,
                UNIQUE (tx_hash, log_index)
            );
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def _event_exists(self, key: str) -> bool:
        return self.conn.execute("SELECT 1 FROM events WHERE idempotency_key = ?", (key,)).fetchone() is not None

    def _natural_exists(self, tx_hash: str, log_index: int) -> bool:
        return self.conn.execute(
            "SELECT 1 FROM events WHERE tx_hash = ? AND log_index = ?", (tx_hash, log_index)
        ).fetchone() is not None

    def ingest(self, event: dict) -> dict:
        missing = [field for field in REQUIRED if field not in event or event[field] is None or event[field] == ""]
        if missing:
            return {"event_id": event.get("event_id"), "outcome": "REJECTED", "reason": "missing:" + ",".join(missing)}

        key = str(event.get("idempotency_key") or event["event_id"])
        if self._event_exists(key):
            return {"event_id": event["event_id"], "outcome": "DUPLICATE_EVENT", "reason": "same idempotency key"}
        if self._natural_exists(str(event["tx_hash"]), int(event["log_index"])):
            return {"event_id": event["event_id"], "outcome": "DUPLICATE_NATURAL", "reason": "same tx_hash/log_index"}

        event_type = event["event_type"]
        if event_type not in ALLOWED_TYPES:
            return {"event_id": event["event_id"], "outcome": "REJECTED", "reason": "unsupported event_type"}

        try:
            expected = money(event["expected_amount"])
            amount = money(event["amount"])
        except ValueError as exc:
            return {"event_id": event["event_id"], "outcome": "REJECTED", "reason": str(exc)}
        if expected <= 0 or amount < 0:
            return {"event_id": event["event_id"], "outcome": "REJECTED", "reason": "non-positive expected or negative amount"}

        payment = self.conn.execute(
            "SELECT * FROM payments WHERE payment_id = ?", (event["payment_id"],)
        ).fetchone()
        if payment is None:
            payment = {
                "payment_id": event["payment_id"],
                "expected_amount": str(expected),
                "currency": event["currency"],
                "received_amount": "0.00",
                "status": "PENDING",
                "last_event_id": None,
            }
            self.conn.execute(
                "INSERT INTO payments (payment_id, expected_amount, currency, received_amount, status, last_event_id) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    payment["payment_id"],
                    payment["expected_amount"],
                    payment["currency"],
                    payment["received_amount"],
                    payment["status"],
                    payment["last_event_id"],
                ),
            )
        if payment["currency"] != event["currency"]:
            self.conn.rollback()
            return {"event_id": event["event_id"], "outcome": "REJECTED", "reason": "currency mismatch"}
        if money(payment["expected_amount"]) != expected:
            self.conn.rollback()
            return {"event_id": event["event_id"], "outcome": "REJECTED", "reason": "expected_amount mismatch"}

        received = money(payment["received_amount"])
        if event_type == "payment_pending":
            new_status = "PENDING" if received == 0 else ("PARTIAL" if received < expected else "SUCCESS")
        elif event_type == "payment_failed":
            new_status = "FAILED"
        else:
            received += amount
            if received < expected:
                new_status = "PARTIAL"
            elif received == expected:
                new_status = "SUCCESS"
            else:
                new_status = "OVERPAID"
        self.conn.execute(
            "INSERT INTO events (idempotency_key, event_id, payment_id, tx_hash, log_index, event_type, amount, block_number, event_time, outcome) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                key,
                event["event_id"],
                event["payment_id"],
                str(event["tx_hash"]),
                int(event["log_index"]),
                event_type,
                str(amount),
                event.get("block_number"),
                event.get("event_time"),
                new_status,
            ),
        )
        self.conn.execute(
            "UPDATE payments SET received_amount = ?, status = ?, last_event_id = ? WHERE payment_id = ?",
            (str(received), new_status, event["event_id"], event["payment_id"]),
        )
        self.conn.commit()
        return {"event_id": event["event_id"], "payment_id": event["payment_id"], "outcome": "ACCEPTED", "status": new_status}

    def summary(self, results: list[dict]) -> dict:
        rows = self.conn.execute("SELECT * FROM payments ORDER BY payment_id").fetchall()
        expected = sum((money(row["expected_amount"]) for row in rows), Decimal("0"))
        received = sum((money(row["received_amount"]) for row in rows), Decimal("0"))
        counts: dict[str, int] = {}
        for row in rows:
            counts[row["status"]] = counts.get(row["status"], 0) + 1
        duplicate_events = sum(1 for r in results if r.get("outcome", "").startswith("DUPLICATE"))
        rejected = sum(1 for r in results if r.get("outcome") == "REJECTED")
        return {
            "payments": len(rows),
            "expected_total": str(expected),
            "received_total": str(received),
            "outstanding_total": str(expected - received),
            "status_counts": counts,
            "duplicate_events": duplicate_events,
            "rejected_events": rejected,
            "results": results,
        }
