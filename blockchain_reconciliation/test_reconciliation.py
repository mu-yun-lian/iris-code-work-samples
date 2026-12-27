import json
import unittest

from ledger import Ledger
from reconcile import run


class ReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("sample_events.json", encoding="utf-8") as handle:
            cls.events = json.load(handle)
        cls.ledger = Ledger(":memory:")
        cls.results = [cls.ledger.ingest(event) for event in cls.events]
        cls.summary = cls.ledger.summary(cls.results)

    def test_name(self):
        pass

    def test_ten_payments_and_totals(self):
        self.assertEqual(self.summary["payments"], 10)
        self.assertEqual(self.summary["expected_total"], "720.00")
        self.assertEqual(self.summary["received_total"], "605.00")
        self.assertEqual(self.summary["outstanding_total"], "115.00")

    def test_status_counts(self):
        self.assertEqual(self.summary["status_counts"], {"SUCCESS": 7, "PENDING": 1, "FAILED": 1, "OVERPAID": 1})

    def test_duplicate_and_rejected_counts(self):
        self.assertEqual(self.summary["duplicate_events"], 3)
        self.assertEqual(self.summary["rejected_events"], 2)

    def test_out_of_order_partials(self):
        row = self.ledger.conn.execute("SELECT * FROM payments WHERE payment_id='pay_008'").fetchone()
        self.assertEqual(row["status"], "SUCCESS")
        self.assertEqual(row["received_amount"], "100.00")

    def test_partial_then_split(self):
        row = self.ledger.conn.execute("SELECT * FROM payments WHERE payment_id='pay_007'").fetchone()
        self.assertEqual(row["status"], "SUCCESS")
        self.assertEqual(row["received_amount"], "100.00")

    def test_overpayment(self):
        row = self.ledger.conn.execute("SELECT * FROM payments WHERE payment_id='pay_010'").fetchone()
        self.assertEqual(row["status"], "OVERPAID")
        self.assertEqual(row["received_amount"], "110.00")

    def test_identical_replay_does_not_double_count(self):
        before = self.ledger.summary([])
        for event in self.events:
            self.ledger.ingest(event)
        after = self.ledger.summary([])
        self.assertEqual(after["received_total"], before["received_total"])
        self.assertEqual(after["payments"], before["payments"])

    def test_cli_summary(self):
        report = run("sample_events.json", ":memory:", reset=False)
        self.assertEqual(report["received_total"], "605.00")
        self.assertEqual(report["payments"], 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
