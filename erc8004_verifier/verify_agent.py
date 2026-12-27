"""ERC-8004 public agent verifier (read-only, no private keys).

Reads Base mainnet registry state at a pinned block, decodes tokenURI, resolves
data/https/ipfs metadata where available, and reports explicit missing states.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import urllib.request
from datetime import datetime, timezone
from typing import Any

import requests

DEFAULT_RPC = "https://mainnet.base.org"
DEFAULT_REGISTRY = "0x8004A169FB4a3325136EB29fA0ceB6D2e539a432"
DEFAULT_IDS = [1, 2, 3, 2106, 8004]


def rpc_call(rpc: str, method: str, params: list, timeout: int = 20) -> dict:
    response = requests.post(rpc, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=timeout)
    response.raise_for_status()
    return response.json()


def hex_int(value: str) -> int:
    return int(value, 16)


def decode_abi_string(result: str) -> str | None:
    if not result or result == "0x":
        return None
    raw = bytes.fromhex(result[2:])
    if len(raw) < 64:
        return None
    offset = int.from_bytes(raw[:32], "big")
    if offset + 32 > len(raw):
        return None
    length = int.from_bytes(raw[offset:offset + 32], "big")
    if offset + 32 + length > len(raw):
        return None
    return raw[offset + 32:offset + 32 + length].decode("utf-8", "replace")


def call_at(rpc: str, registry: str, function_selector: str, agent_id: int, block: str) -> tuple[str | None, str | None]:
    data = function_selector + hex(agent_id)[2:].rjust(64, "0")
    result = rpc_call(rpc, "eth_call", [{"to": registry, "data": data}, block])
    if "error" in result:
        return None, str(result["error"])
    return result.get("result"), None


def fetch_metadata(uri: str, timeout: int = 20) -> tuple[dict | None, str | None]:
    try:
        if uri.startswith("data:application/json;base64,"):
            return json.loads(base64.b64decode(uri.split(",", 1)[1]).decode("utf-8")), None
        if uri.startswith("ipfs://"):
            url = "https://gateway.pinata.cloud/ipfs/" + uri[len("ipfs://"):].lstrip("/")
        elif uri.startswith("http://") or uri.startswith("https://"):
            url = uri
        else:
            return None, "unsupported metadata URI scheme"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; IrisCodeVerifier/1.0)"})
        with urllib.request.urlopen(req, timeout=timeout) as raw:
            return json.loads(raw.read().decode("utf-8")), None
    except Exception as exc:  # network/MIME/JSON failures are explicit unknowns
        return None, str(exc)


def verify(agent_id: int, rpc: str = DEFAULT_RPC, registry: str = DEFAULT_REGISTRY) -> dict:
    chain = rpc_call(rpc, "eth_chainId", [])
    block = rpc_call(rpc, "eth_blockNumber", [])
    if "error" in chain or "error" in block:
        return {"agent_id": agent_id, "status": "RPC_UNAVAILABLE", "error": chain.get("error") or block.get("error")}
    block_number = hex_int(block["result"])
    block_info = rpc_call(rpc, "eth_getBlockByNumber", [block["result"], False])
    block_obj = block_info.get("result") or {}
    owner_raw, owner_error = call_at(rpc, registry, "0x6352211e", agent_id, block["result"])  # ownerOf(uint256)
    if owner_error or not owner_raw or owner_raw == "0x":
        return {
            "agent_id": agent_id,
            "status": "MISSING_RECORD",
            "chain_id": hex_int(chain["result"]),
            "registry": registry,
            "block_number": block_number,
            "block_timestamp": block_obj.get("timestamp"),
            "error": owner_error or "ownerOf returned no record",
        }
    owner = "0x" + owner_raw[-40:]
    uri_raw, uri_error = call_at(rpc, registry, "0xc87b56dd", agent_id, block["result"])  # tokenURI(uint256)
    if uri_error or not uri_raw:
        return {"agent_id": agent_id, "status": "MISSING_URI", "owner": owner, "chain_id": hex_int(chain["result"]), "registry": registry, "block_number": block_number, "block_timestamp": block_obj.get("timestamp"), "error": uri_error}
    uri = decode_abi_string(uri_raw)
    if not uri:
        return {"agent_id": agent_id, "status": "MISSING_METADATA", "owner": owner, "chain_id": hex_int(chain["result"]), "registry": registry, "block_number": block_number, "block_timestamp": block_obj.get("timestamp"), "metadata_uri": None}
    metadata, metadata_error = fetch_metadata(uri)
    status = "VALID" if metadata is not None else "METADATA_UNREACHABLE"
    if metadata_error and "unsupported" in metadata_error:
        status = "UNSUPPORTED_URI"
    return {
        "agent_id": agent_id,
        "status": status,
        "owner": owner,
        "metadata_uri": uri,
        "metadata": metadata,
        "metadata_error": metadata_error,
        "chain_id": hex_int(chain["result"]),
        "registry": registry,
        "block_number": block_number,
        "block_timestamp": block_obj.get("timestamp"),
        "block_hash": block_obj.get("hash"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-id", type=int, action="append")
    parser.add_argument("--rpc", default=DEFAULT_RPC)
    parser.add_argument("--registry", default=DEFAULT_REGISTRY)
    args = parser.parse_args()
    ids = args.agent_id or DEFAULT_IDS
    reports = [verify(i, args.rpc, args.registry) for i in ids]
    print(json.dumps(reports, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
