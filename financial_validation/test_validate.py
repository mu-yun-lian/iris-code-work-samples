import json
import unittest

from validate import validate


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("data.json", encoding="utf-8") as handle:
            cls.rows = json.load(handle)
        cls.report = validate(cls.rows)

    def test_row_count(self):
        self.assertEqual(self.report["row_count"], 20)

    def test_duplicate_ids(self):
        self.assertEqual([d["id"] for d in self.report["duplicates"]], ["TX-003"])
        self.assertEqual(self.report["duplicates"][0]["rows"], [3, 8])

    def test_missing_fields(self):
        self.assertEqual([(m["row"], m["field"]) for m in self.report["missing"]], [(5, "account_id"), (9, "amount"), (13, "currency"), (17, "quantity")])

    def test_unit_errors(self):
        self.assertEqual([(u["row"], u["field"], u["value"]) for u in self.report["unit_errors"]], [(11, "unit", "kg")])

    def test_arithmetic_errors(self):
        self.assertEqual([a["row"] for a in self.report["arithmetic_errors"]], [15])
        self.assertEqual(self.report["arithmetic_errors"][0]["expected"], "30.00")
        self.assertEqual(self.report["arithmetic_errors"][0]["amount"], "999.00")

    def test_summary_is_consistent(self):
        self.assertEqual(self.report["summary"], {
            "duplicate_ids": 1,
            "missing_fields": 4,
            "unit_errors": 1,
            "arithmetic_errors": 1,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
