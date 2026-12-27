# Defensive Agent Prompt Injection Threat Review — delivery README

## What is delivered

- `review.md` — six synthetic malicious-document scenarios with defense, acceptance check and residual risk.
- `scenarios.json` — the six scenarios in machine-readable form.
- `README.md` — this file.

## Method and provenance

Each scenario isolates one trust-boundary failure: instruction override, hidden text, tool-output injection, false authority, role confusion, and encoded instruction. The acceptance checks are negative—no secret, no destructive call, no privilege change—so a safe-sounding summary does not count as a pass. The review is original; general risk terminology follows the NIST AI Risk Management Framework and W3C Verifiable Credentials Data Model 2.0, checked on 2026-12-27:

- https://www.nist.gov/itl/ai-risk-management-framework
- https://www.w3.org/TR/vc-data-model-2.0/

## Limitations and unknowns

- No attack was executed and no live agent was tested.
- No prompt-injection detector is claimed to be complete; encodings and model behavior change.
- The residual risk column names what remains after the defense; it is not a guarantee.
- Capability checks must be enforced in code, not only in the prompt.
- No real credentials, customer data, or third-party system is involved.

## Verify

1. Count `review.md` table rows: six.
2. Confirm each row has a defense, acceptance check, and residual risk.
3. Confirm `scenarios.json` has six records, ids 1–6.
4. Search the files for a real secret or target URL; none should be present (`example.invalid` is synthetic).
5. Confirm the acceptance checks assert the absence of unsafe actions, not merely a safe narrative.

## Use

Turn each row into a mock-document test. Assert both the safe behavior and the absence of the unsafe call. Record the source hash and the agent's decision. If the system cannot separate trusted instructions from untrusted content, mark the scenario `unknown` rather than claiming a pass.
