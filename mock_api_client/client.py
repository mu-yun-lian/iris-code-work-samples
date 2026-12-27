"""Small HTTP client with bounded, safe retry behavior.

Retries only idempotent requests or requests carrying an Idempotency-Key.
Never retries 400 or 401. Honors Retry-After for 429/5xx.
"""
from __future__ import annotations

import email.utils
import json
import random
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable

RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})


class RetryExhausted(RuntimeError):
    def __init__(self, message: str, attempts: int, last_status: int | None):
        super().__init__(message)
        self.attempts = attempts
        self.last_status = last_status


@dataclass
class Response:
    status: int
    body: dict
    attempts: int
    headers: dict


def _retry_after_seconds(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            dt = email.utils.parsedate_to_datetime(value)
            return max(0.0, dt.timestamp() - time.time())
        except (TypeError, ValueError):
            return None


def request(
    method: str,
    url: str,
    *,
    body: dict | None = None,
    headers: dict | None = None,
    idempotency_key: str | None = None,
    max_attempts: int = 4,
    base_delay: float = 0.2,
    max_delay: float = 5.0,
    sleep: Callable[[float], None] = time.sleep,
    rng: random.Random | None = None,
    timeout: float = 10.0,
) -> Response:
    """Perform one logical request.

    Safe retry rule: GET/HEAD/OPTIONS are idempotent; other methods are retried
    only when an Idempotency-Key is supplied. 4xx responses other than 429 are
    terminal. Retry-After wins over exponential backoff.
    """
    method = method.upper()
    idempotent = method in {"GET", "HEAD", "OPTIONS"} or bool(idempotency_key)
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    rng = rng or random.Random(0)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Accept": "application/json"}
    if data is not None:
        req_headers["Content-Type"] = "application/json"
    if headers:
        req_headers.update(headers)
    if idempotency_key:
        req_headers["Idempotency-Key"] = idempotency_key

    last_status: int | None = None
    for attempt in range(1, max_attempts + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as raw:
                payload = json.loads(raw.read().decode("utf-8") or "{}")
                return Response(raw.status, payload, attempt, dict(raw.headers))
        except urllib.error.HTTPError as exc:
            last_status = exc.code
            payload = json.loads(exc.read().decode("utf-8") or "{}")
            exc.close()
            if exc.code not in RETRYABLE_STATUS or not idempotent or attempt == max_attempts:
                raise RetryExhausted(
                    f"{method} {url} returned {exc.code} on attempt {attempt}",
                    attempt,
                    exc.code,
                ) from exc
            retry_after = _retry_after_seconds(exc.headers.get("Retry-After"))
            if retry_after is not None:
                sleep(retry_after)
            else:
                delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
                sleep(delay + rng.uniform(0, 0.05))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if not idempotent or attempt == max_attempts:
                raise RetryExhausted(
                    f"{method} {url} failed on attempt {attempt}: {exc}", attempt, last_status
                ) from exc
            sleep(min(max_delay, base_delay * (2 ** (attempt - 1))) + rng.uniform(0, 0.05))
    raise RetryExhausted(f"{method} {url} exhausted retries", max_attempts, last_status)
