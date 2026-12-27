import json
import unittest

from missingness import classify


class MissingnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("cases.json", encoding="utf-8") as handle:
            cls.cases = json.load(handle)
        cls.by_id = {case["id"]: classify(case) for case in cls.cases}

    def test_six_cases(self):
        self.assertEqual(len(self.cases), 6)

    def test_c1_absent_is_not_zero(self):
        self.assertEqual(self.by_id["C1"].status, "ABSENT")

    def test_c2_null(self):
        self.assertEqual(self.by_id["C2"].status, "NULL_VALUE")

    def test_c3_truncated(self):
        self.assertEqual(self.by_id["C3"].status, "TRUNCATED")

    def test_c4_zero_is_valid(self):
        self.assertEqual(self.by_id["C4"].status, "ZERO_VALUE")
        self.assertNotEqual(self.by_id["C4"].status, "ABSENT")

    def test_c5_stale(self):
        self.assertEqual(self.by_id["C5"].status, "STALE")

    def test_c6_duplicate(self):
        self.assertEqual(self.by_id["C6"].status, "DUPLICATE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
