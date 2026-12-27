import json
import unittest
from pathlib import Path

from verify_agent import decode_abi_string, fetch_metadata, verify

ROOT = Path(__file__).resolve().parent
REGISTRY = "0x8004A169FB4a3325136EB29fA0ceB6D2e539a432"


def encode_string(value: str) -> str:
    raw = value.encode()
    return "0x" + (32).to_bytes(32, "big").hex() + len(raw).to_bytes(32, "big").hex() + raw.hex().ljust((len(raw) + 31) // 32 * 64, "0")


class VerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT / "sample_report.json").read_text(encoding="utf-8"))
        cls.by_id = {x["agent_id"]: x for x in cls.report}

    def test_five_public_agents(self):
        self.assertEqual([x["agent_id"] for x in self.report], [1, 2, 3, 2106, 8004])

    def test_chain_and_registry_evidence(self):
        for item in self.report:
            self.assertEqual(item["chain_id"], 8453)
            self.assertEqual(item["registry"], REGISTRY)
            self.assertGreater(item["block_number"], 0)
            self.assertTrue(item["block_timestamp"])

    def test_known_owners(self):
        self.assertEqual(self.by_id[1]["owner"], "0x89e9e1ab11dd1b138b1dce6d6a4a0926aafd5029")
        self.assertEqual(self.by_id[2106]["owner"], "0xd3868e1ed738ced6945a574a7c769433bed5d474")

    def test_metadata_or_explicit_missing(self):
        self.assertEqual(self.by_id[1]["status"], "VALID")
        self.assertEqual(self.by_id[3]["status"], "VALID")
        self.assertEqual(self.by_id[2106]["status"], "VALID")
        self.assertEqual(self.by_id[2]["status"], "METADATA_UNREACHABLE")
        self.assertEqual(self.by_id[8004]["status"], "MISSING_METADATA")
        for item in self.report:
            if item["status"] == "VALID":
                self.assertIsInstance(item["metadata"], dict)

    def test_decode_abi_string(self):
        self.assertEqual(decode_abi_string(encode_string("ipfs://example")), "ipfs://example")
        self.assertIsNone(decode_abi_string("0x"))

    def test_data_uri_metadata(self):
        import base64
        payload = json.dumps({"name": "Synthetic", "active": True}).encode()
        uri = "data:application/json;base64," + base64.b64encode(payload).decode()
        meta, err = fetch_metadata(uri)
        self.assertIsNone(err)
        self.assertEqual(meta["name"], "Synthetic")

    def test_missing_record(self):
        result = verify(999999999)
        self.assertEqual(result["status"], "MISSING_RECORD")
        self.assertEqual(result["chain_id"], 8453)


if __name__ == "__main__":
    unittest.main(verbosity=2)
