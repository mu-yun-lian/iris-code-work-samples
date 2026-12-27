# Agent Ownership Evidence Checklist — delivery README

## What is delivered

- `checklist.md` — six evidence types, source requirements, caution notes, a reviewer worksheet, and acceptance tests.

## Method

I started from the question a reviewer actually needs to answer: *who can be held accountable for this agent, and what can I re-check?* I separated six kinds of evidence that are often conflated—legal entity, account/domain control, wallet/on-chain identity, human attestation, operational control, and financial/legal authority. For each, the checklist states what it can prove, the minimum source quality, and the ways it is commonly over-read. A minimum-package rule keeps low-impact reviews proportionate and high-impact reviews from relying on a single self-assertion.

## Provenance

The structure is original to this delivery. General review principles were checked against public references on **2026-12-27**:

- W3C Verifiable Credentials Data Model 2.0 — <https://www.w3.org/TR/vc-data-model-2.0/>
- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>
- EIP-8004: Trustless Agents — <https://eips.ethereum.org/EIPS/eip-8004>
- FATF Recommendations — <https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Fatf-recommendations.html>

No source text is reproduced. The checklist is not a legal opinion or a compliance certification.

## Limitations and unknowns

- The checklist is a working draft, not a validated audit instrument.
- Legal-entity registry procedures vary by jurisdiction; the reviewer must use the competent registry.
- ERC-8004 is an emerging standard; deployments and registry semantics differ. Treat registry records as evidence, not as a universal identity system.
- No live agent was evaluated for this deliverable, and no real KYC/KYB vendor was contacted.
- Privacy and data-minimization requirements vary; redact before sharing evidence.

## Verify the artifact

1. Count the evidence types: six numbered rows in the table.
2. Confirm each row has a source requirement and at least one caution note.
3. Confirm the worksheet has six rows and a decision/conditions field.
4. Check the four source URLs are public; they were accessed on 2026-12-27.
5. Search the file for “synthetic”; no personal data or customer identifier should be present.

## Reuse

Apply the gates in order, record the evidence actually seen, and state any gap rather than inferring the missing fact. For a high-impact engagement, require evidence 1 or 4 plus 2 or 3, plus 5, plus 6 when money changes hands. Set an expiry or re-review trigger for every accepted package.
