import unittest

from client import RetryExhausted, request
from mock_server import MockServer


class RetryTests(unittest.TestCase):
    def setUp(self):
        self.server = MockServer(fail_until=2).start()
        self.base = self.server.base_url

    def tearDown(self):
        self.server.stop()

    def test_400_is_not_retried(self):
        with self.assertRaises(RetryExhausted) as ctx:
            request("GET", self.base + "/bad-request", max_attempts=4)
        self.assertEqual(ctx.exception.attempts, 1)
        self.assertEqual(self.server.state.hits["/bad-request"], 1)

    def test_401_is_not_retried(self):
        with self.assertRaises(RetryExhausted) as ctx:
            request("GET", self.base + "/unauthorized", max_attempts=4)
        self.assertEqual(ctx.exception.attempts, 1)
        self.assertEqual(self.server.state.hits["/unauthorized"], 1)

    def test_429_is_retried_and_honors_retry_after(self):
        sleeps = []
        result = request("GET", self.base + "/rate-limit", max_attempts=4, base_delay=9, sleep=sleeps.append)
        self.assertEqual(result.status, 200)
        self.assertEqual(result.attempts, 3)
        self.assertEqual(self.server.state.hits["/rate-limit"], 3)
        self.assertEqual(sleeps, [0.0, 0.0])  # Retry-After: 0 wins over base_delay

    def test_500_is_retried_then_succeeds(self):
        result = request("GET", self.base + "/server-error", max_attempts=4, base_delay=0, sleep=lambda _: None)
        self.assertEqual(result.status, 200)
        self.assertEqual(result.attempts, 3)
        self.assertEqual(self.server.state.hits["/server-error"], 3)

    def test_budget_is_bounded(self):
        with self.assertRaises(RetryExhausted) as ctx:
            request("GET", self.base + "/server-error", max_attempts=2, base_delay=0, sleep=lambda _: None)
        self.assertEqual(ctx.exception.attempts, 2)
        self.assertEqual(self.server.state.hits["/server-error"], 2)

    def test_post_with_idempotency_key_replays_once(self):
        key = "idem-test-1"
        first = request("POST", self.base + "/side-effect", body={"x": 1}, idempotency_key=key)
        second = request("POST", self.base + "/side-effect", body={"x": 1}, idempotency_key=key)
        self.assertEqual(first.body["replayed"], False)
        self.assertEqual(second.body["replayed"], True)
        self.assertEqual(self.server.state.side_effects.count(key), 1)

    def test_post_without_key_does_not_retry_500(self):
        with self.assertRaises(RetryExhausted) as ctx:
            request("POST", self.base + "/server-error", body={}, max_attempts=3, sleep=lambda _: None)
        self.assertEqual(ctx.exception.attempts, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
