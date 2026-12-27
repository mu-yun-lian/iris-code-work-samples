"""Local synthetic webhook idempotency harness. No external calls or transactions."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

ALLOWED = {"payment_created": 0, "payment_pending": 1, "payment_succeeded": 2, "payment_failed": 2}


@dataclass
class Result:
    event_id: str
    outcome: str
    status: str | None = None
    reason: str | None = None


class Harness:
    def __init__(self) -> None:
        self.events: dict[str, dict] = {}
        self.quarantined: list[dict] = []
        self.status: dict[str, str] = {}
        self.conflicts = 0

    @staticmethod
    def digest(event: dict) -> str:
        canonical = json.dumps({k: event[k] for k in sorted(event) if k != "event_id"}, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode()).hexdigest()

    def deliver(self, event: dict) -> Result:
        eid = str(event.get("event_id") or "")
        if not eid:
            self.quarantined.append(event)
            return Result(eid, "QUARANTINED", reason="missing event_id")
        if eid in self.events:
            if self.events[eid]["digest"] != self.digest(event):
                self.conflicts += 1
                return Result(eid, "IDEMPOTENCY_CONFLICT", status=self.status.get(str(event.get("payment_id"))), reason="same event_id, different payload")
            return Result(eid, "DUPLICATE", status=self.status.get(str(event.get("payment_id"))))
        etype = event.get("event_type")
        if etype not in ALLOWED:
            self.quarantined.append(event)
            return Result(eid, "QUARANTINED", reason="unsupported event_type")
        payment_id = str(event.get("payment_id") or "")
        if not payment_id:
            self.quarantined.append(event)
            return Result(eid, "QUARANTINED", reason="missing payment_id")
        self.events[eid] = {"digest": self.digest(event), "event": event}
        current = self.status.get(payment_id)
        # Out-of-order safety: a terminal state is never regressed by a late lower-rank event.
        if current in {"SUCCESS", "FAILED"}:
            return Result(eid, "ACCEPTED", status=current, reason="terminal state retained")
        self.status[payment_id] = {"payment_created": "CREATED", "payment_pending": "PENDING", "payment_succeeded": "SUCCESS", "payment_failed": "FAILED"}[etype]
        return Result(eid, "ACCEPTED", status=self.status[payment_id])

    def summary(self) -> dict:
        return {
            "events": len(self.events),
            "payments": len(self.status),
            "quarantined": len(self.quarantined),
            "idempotency_conflicts": self.conflicts,
            "statuses": dict(sorted(self.status.items())),
        }
