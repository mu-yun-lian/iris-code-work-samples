import json
import unittest
from pathlib import Path

from validate_messages import check_messages

ROOT = Path(__file__).resolve().parent


class MessageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.messages = json.loads((ROOT / "messages.json").read_text(encoding="utf-8"))
        cls.results = {r["message_id"]: r for r in check_messages(cls.messages)}

    def test_six_messages(self):
        self.assertEqual(len(self.messages), 6)

    def test_valid_message(self):
        self.assertEqual(self.results["m1"]["outcome"], "VALID")

    def test_missing_task_id(self):
        self.assertEqual(self.results["m2"]["outcome"], "INVALID")

    def test_wrong_type(self):
        self.assertEqual(self.results["m3"]["outcome"], "INVALID")

    def test_duplicate_idempotency_key(self):
        self.assertEqual(self.results["m4"]["outcome"], "DUPLICATE")

    def test_stale_version(self):
        self.assertEqual(self.results["m5"]["outcome"], "STALE")

    def test_unsupported_capability(self):
        self.assertEqual(self.results["m6"]["outcome"], "UNSUPPORTED_CAPABILITY")


if __name__ == "__main__":
    unittest.main(verbosity=2)
