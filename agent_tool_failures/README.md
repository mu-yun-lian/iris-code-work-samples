# Synthetic Agent Tool Failure Scenario Set — delivery README

## What is delivered

- `scenarios.md` — eight synthetic scenarios, each with trigger, unsafe action, safe recovery, acceptance criteria, and residual risk.
- `scenarios.json` — the same eight scenarios in machine-readable form.
- `README.md` — this file.

## Method

I selected eight failure patterns that together cover the main ways a tool-using agent can turn a recoverable error into a worse outcome: duplicate side effects, retry storms, credential escalation, partial commits, ambiguous destructive intent, stale reads, prompt injection, and invented fields. Each scenario is written so a test can assert a negative outcome (for example, “the unsafe call count is zero”), not merely a happy ending. The residual-risk column names what remains unknown even after the safe path is followed.

## Provenance

The scenarios are original synthetic examples. They do not describe a real incident, vendor, or production system. General safety and review terminology was informed by the NIST AI Risk Management Framework checked on **2026-12-27**:

- <https://www.nist.gov/itl/ai-risk-management-framework>

No source text is reproduced. This is a review aid, not a certification or a guarantee of safety.

## Limitations and unknowns

- The set is not exhaustive; eight scenarios cannot cover every tool or failure mode.
- The acceptance criteria are design targets; no live agent framework was tested for this draft.
- Some scenarios require a tool that exposes idempotency or per-item status; where it does not, the correct behavior is to fail closed or ask.
- Prompt-injection handling depends on the surrounding system prompt and tool sandbox; this set only states the expected behavior.
- No real credentials, funds, customer data, or third parties were involved.

## Verify

1. Count the table rows in `scenarios.md`: eight.
2. Confirm each row has the six fields: scenario, trigger, unsafe action, safe recovery, acceptance criteria, residual risk.
3. Confirm `scenarios.json` also contains eight records with ids 1–8.
4. Check that no scenario asks the reader to test against a live system or a real credential.
5. Search for “synthetic”; the file should state that the examples are synthetic.

## Use

Turn each row into a mock-tool test. Assert both the safe action and the absence of the unsafe action. Record the tool call log with the test result. If a tool cannot meet the stated precondition (for example, it has no idempotency lookup), mark the scenario `unknown` rather than claiming a pass.
