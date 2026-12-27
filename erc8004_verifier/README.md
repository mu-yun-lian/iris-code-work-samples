# ERC-8004 AI Agent Identity Verifier — delivery README

## What is delivered

- `verify_agent.py` — read-only Python CLI that resolves an ERC-8004 agent ID on Base at a pinned block.
- `sample_report.json` — observed report for five public agent IDs (1, 2, 3, 2106, 8004).
- `test_verifier.py` — 7 tests covering chain/registry evidence, known owners, metadata states, ABI decoding, data URIs and missing records.
- `README.md` — this file.

## What the tool checks

1. `eth_chainId` must be Base mainnet (8453); the registry is `0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`.
2. `ownerOf(uint256)` at the pinned block: if it reverts or is empty, status is `MISSING_RECORD`.
3. `tokenURI(uint256)` at the same block: empty is `MISSING_METADATA`; a URI is decoded from ABI.
4. Metadata is fetched from a data URI, HTTPS URL, or IPFS (Pinata gateway); unreachable/unsupported metadata is an explicit status, not a false match.
5. The report includes chain ID, registry, block number, block timestamp and block hash for the read.

No private keys, no writes, and no wallet connections are used.

## Observed run (2026-12-27, Base mainnet)

- Agent 1: `VALID` — owner `0x89e9e1ab11dd1b138b1dce6d6a4a0926aafd5029`; metadata is a data URI.
- Agent 2: `METADATA_UNREACHABLE` — owner `0x6f0fabebc27a866be65336cb64deef9880b5c1ac`; the metadata host returned HTTP 530.
- Agent 3: `VALID` — owner `0x67722c823010ceb4bed5325fe109196c0f67d053`.
- Agent 2106: `VALID` — owner `0xd3868e1ed738ced6945a574a7c769433bed5d474`; IPFS metadata resolved through Pinata.
- Agent 8004: `MISSING_METADATA` — owner exists but `tokenURI` is empty.
- A missing agent ID `999999999` returns `MISSING_RECORD`.

## Run and verify

```bash
python verify_agent.py
python -m unittest -v test_verifier
```

The tests read the saved live report plus a live missing-record check. Network access is required for the live check; if the RPC is unavailable, that test fails rather than reporting a pass.

## Method, provenance and limitations

The registry address and ERC-8004 identity interface are public and were checked against the Execution Market and Base ecosystem references on 2026-12-27:

- https://docs.execution.market/identity/erc-8004
- https://eips.ethereum.org/EIPS/eip-8004
- https://base.org

The report is point-in-time: `ownerOf` and `tokenURI` can change after the block shown. The tool does not verify signatures, reputation, metadata truthfulness, or the agent's off-chain behavior. A `VALID` status means the registry returned an owner and a readable metadata document; it is not an endorsement. Agent 2's metadata host being down is reported as unreachable, not as an absent agent. No private keys or user data are used.
