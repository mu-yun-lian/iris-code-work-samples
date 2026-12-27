import unittest

from harness import Harness


def event(event_id, payment_id="pay_1", event_type="payment_created", amount="10.00"):
    return {"event_id": event_id, "payment_id": payment_id, "event_type": event_type, "amount": amount, "created_at": "2026-12-27T00:00:00Z"}


class WebhookTests(unittest.TestCase):
    def setUp(self):
        self.h = Harness()

    def test_created_then_succeeded(self):
        self.assertEqual(self.h.deliver(event("e1")).status, "CREATED")
        self.assertEqual(self.h.deliver(event("e2", event_type="payment_succeeded")).status, "SUCCESS")
        self.assertEqual(self.h.summary()["payments"], 1)

    def test_duplicate_same_event_id(self):
        self.h.deliver(event("e1"))
        r = self.h.deliver(event("e1"))
        self.assertEqual(r.outcome, "DUPLICATE")
        self.assertEqual(self.h.summary()["events"], 1)

    def test_out_of_order_terminal_retained(self):
        self.assertEqual(self.h.deliver(event("e2", event_type="payment_succeeded")).status, "SUCCESS")
        r = self.h.deliver(event("e1", event_type="payment_created"))
        self.assertEqual(r.status, "SUCCESS")
        self.assertEqual(self.h.status["pay_1"], "SUCCESS")

    def test_pending_after_success_does_not_regress(self):
        self.h.deliver(event("e2", event_type="payment_succeeded"))
        r = self.h.deliver(event("e3", event_type="payment_pending"))
        self.assertEqual(r.status, "SUCCESS")
        self.assertEqual(self.h.status["pay_1"], "SUCCESS")

    def test_unknown_event_quarantined(self):
        r = self.h.deliver(event("e4", event_type="payment.weird"))
        self.assertEqual(r.outcome, "QUARANTINED")
        self.assertEqual(self.h.summary()["quarantined"], 1)
        self.assertNotIn("pay_1", self.h.status)

    def test_same_id_different_payload_conflicts(self):
        self.h.deliver(event("e5", amount="10.00"))
        r = self.h.deliver(event("e5", amount="11.00"))
        self.assertEqual(r.outcome, "IDEMPOTENCY_CONFLICT")
        self.assertEqual(self.h.summary()["idempotency_conflicts"], 1)
        self.assertEqual(self.h.summary()["events"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
