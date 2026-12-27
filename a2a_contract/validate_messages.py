"""Validate synthetic agent-to-agent messages: schema plus local semantics."""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import ValidationError, validate

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "message-schema.json").read_text(encoding="utf-8"))
ALLOWED_CAPABILITIES = {"read:artifacts", "write:result"}


def check_messages(messages: list[dict]) -> list[dict]:
    results: list[dict] = []
    last_version: dict[str, int] = {}
    seen_keys: set[str] = set()
    for message in messages:
        mid = message.get("message_id")
        try:
            validate(instance=message, schema=SCHEMA)
        except ValidationError as exc:
            results.append({"message_id": mid, "outcome": "INVALID", "reason": exc.message})
            continue
        key = message.get("idempotency_key")
        if key and key in seen_keys:
            results.append({"message_id": mid, "outcome": "DUPLICATE", "reason": "idempotency_key already seen"})
            continue
        task = message["task_id"]
        if task in last_version and message["state_version"] <= last_version[task]:
            results.append({"message_id": mid, "outcome": "STALE", "reason": "state_version not newer than last accepted"})
            continue
        unsupported = sorted(set(message["capabilities"]) - ALLOWED_CAPABILITIES)
        if unsupported:
            results.append({"message_id": mid, "outcome": "UNSUPPORTED_CAPABILITY", "reason": ",".join(unsupported)})
            continue
        if key:
            seen_keys.add(key)
        last_version[task] = message["state_version"]
        results.append({"message_id": mid, "outcome": "VALID"})
    return results


def main() -> None:
    messages = json.loads((ROOT / "messages.json").read_text(encoding="utf-8"))
    print(json.dumps(check_messages(messages), indent=2))


if __name__ == "__main__":
    main()
