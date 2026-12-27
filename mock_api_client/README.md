# Mock API Error Handling Client — delivery README

## What is delivered

- `client.py` — a small standard-library HTTP client with bounded, safe retry behavior.
- `mock_server.py` — a local mock server for 400, 401, 429, 500 and an idempotent side-effect route.
- `test_client.py` — seven tests covering non-retryable 4xx, Retry-After, 5xx retry, bounded budget, and idempotency replay.
- `README.md` — this file.

## Behavior

- **Retries:** 429, 500, 502, 503 and 504 only.
- **Never retries:** 400, 401 and other non-429 4xx responses.
- **Idempotency:** GET/HEAD/OPTIONS may retry; POST (and other methods) retry only when an `Idempotency-Key` is supplied.
- **Backoff:** honors `Retry-After` when present; otherwise bounded exponential backoff with a small deterministic jitter.
- **Bounds:** `max_attempts` is enforced; exhaustion raises `RetryExhausted` with `attempts` and `last_status`.
- **Local only:** the mock server binds to 127.0.0.1; no external calls, credentials, or real services.

## Method and provenance

The retry policy is a direct implementation of the safety rule: retry transport failures and transient server responses only when repeating the request cannot create an uncontrolled duplicate side effect. The idempotency test uses a server-side key store to prove that two logical requests produce one side effect. The mock server is synthetic and original. RFC 9110 (HTTP Semantics) and the CloudEvents specification were consulted for terminology on 2026-12-27:

- <https://www.rfc-editor.org/rfc/rfc9110>
- <https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md>

## Limitations and unknowns

- This is a teaching/reference implementation, not a production HTTP stack; it does not cover streaming, proxies, TLS pinning, connection pools, or all status codes.
- The client uses `urllib`; production code should use a maintained HTTP library and a real structured logger.
- `Retry-After` HTTP-date handling uses the local clock; clock skew is not tested.
- The mock server is not a security boundary and must remain on loopback.
- The tests do not cover every network failure mode (DNS, TLS, partial reads).

## Verification

Run from this folder:

```bash
python -m unittest -v test_client
```

Observed on 2026-12-27 (expected: 7 tests, all passing):

- `test_400_is_not_retried` — pass
- `test_401_is_not_retried` — pass
- `test_429_is_retried_and_honors_retry_after` — pass
- `test_500_is_retried_then_succeeds` — pass
- `test_budget_is_bounded` — pass
- `test_post_with_idempotency_key_replays_once` — pass
- `test_post_without_key_does_not_retry_500` — pass

If a test fails, inspect the call count in `MockState.hits` and the side-effect list; do not increase `max_attempts` to hide a retry-policy bug.
