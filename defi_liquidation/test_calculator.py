import json
import unittest
from decimal import Decimal

from calculator import evaluate


class CalculatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("cases.json", encoding="utf-8") as handle:
            cls.cases = json.load(handle)
        cls.results = {case["id"]: evaluate(case) for case in cls.cases}

    def test_four_positions(self):
        self.assertEqual(len(self.cases), 4)

    def test_eth_trigger_and_health(self):
        r = self.results["P1"]
        self.assertEqual(r.trigger_price, "1454.545455")
        self.assertEqual(r.health_factor, "1.100000")
        self.assertFalse(r.liquidatable_at_current)

    def test_btc_trigger_and_health(self):
        r = self.results["P2"]
        self.assertEqual(r.trigger_price, "37500.000000")
        self.assertEqual(r.health_factor, "1.066667")
        self.assertFalse(r.liquidatable_at_current)

    def test_sol_trigger_and_health(self):
        r = self.results["P3"]
        self.assertEqual(r.trigger_price, "10.666667")
        self.assertEqual(r.health_factor, "1.125000")
        self.assertFalse(r.liquidatable_at_current)

    def test_link_trigger_and_health(self):
        r = self.results["P4"]
        self.assertEqual(r.trigger_price, "6.428571")
        self.assertEqual(r.health_factor, "1.088889")
        self.assertFalse(r.liquidatable_at_current)

    def test_below_trigger_is_liquidatable(self):
        case = dict(self.cases[0]); case["current_price"] = "1454.54"
        r = evaluate(case)
        self.assertTrue(r.liquidatable_at_current)
        self.assertLess(Decimal(r.health_factor), Decimal("1"))

    def test_invalid_input_rejected(self):
        case = dict(self.cases[0]); case["collateral"] = "0"
        with self.assertRaises(ValueError):
            evaluate(case)


if __name__ == "__main__":
    unittest.main(verbosity=2)
