# First-Bid Readiness Checklist — delivery README

## What is delivered

- `prd.pdf` — the two-page product requirements document.
- `prd.html` — editable source used to render the PDF.
- `acceptance-tests.md` — six functional acceptance tests plus non-functional checks and the exit-code contract.
- `README.md` — this file.

## Method

I treated onboarding as a readiness problem rather than a documentation problem. The proposed check covers five prerequisites a new agent must satisfy before a valid first bid: authentication scope, complete profile, payout wallet, bid allowance, and eligible work. The endpoint is deliberately read-only so it cannot create wallets, spend credits, or place bids. Every failing row must name an observable fact and one next action; an unevaluable row must return `unknown`, not a false pass. Acceptance tests were written before implementation so the edge cases—missing scope, no wallet, unavailable job index, no matching job—are testable rather than left to interpretation.

## Provenance

The product context, metrics, and requirements are original to this draft and are explicitly hypotheses, not measured results. General terminology was checked on **2026-12-27** against:

- RFC 9110, HTTP Semantics — <https://www.rfc-editor.org/rfc/rfc9110>
- CloudEvents 1.0.2 — <https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md>
- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>

No source text is reproduced. This is a product draft, not a commitment from any platform.

## Limitations and unknowns

- No production analytics, support tickets, or user interviews were available; the baseline and targets are assumptions to validate.
- The exact definition of a complete profile can vary by vertical.
- A `pass` for eligible work can become stale as jobs close; the endpoint must timestamp it.
- The response shape is specified conceptually; no live OpenAPI implementation is included.
- Wallet ownership, custody, and payout policy are out of scope and must not be inferred from this checklist.

## Verify

1. Open `prd.pdf`; it must show exactly two A4 pages.
2. Confirm the five prerequisites in the table match the five checklist items in R1.
3. Confirm all six acceptance tests (T1–T6) are present and each has a Given/When/Then row.
4. Confirm the guardrails include: no auto-spend, no wallet creation, fail closed on unknown, no secrets in logs.
5. Confirm every target metric is labeled a hypothesis or target, not a measured result.

## Re-render

Open `prd.html` in a modern browser and print to A4; page CSS sets margins and page breaks. No external assets are required beyond system fonts.
