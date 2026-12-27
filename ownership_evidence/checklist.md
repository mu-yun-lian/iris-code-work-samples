# Agent Ownership Evidence Checklist

**Purpose:** help a reviewer decide who is accountable for an AI agent, using evidence that can be re-checked. This checklist separates **what an artifact proves** from **what it does not prove**. It is a working draft for a bounded review, not legal advice.

**Draft date:** 2026-12-27. **Status:** working draft. **Examples:** synthetic.

## Evidence quality gates

Apply these gates to every evidence type before relying on it:

1. **Primary and dated.** Prefer a regulator, registry, platform, chain, or counterparty record over a screenshot or a self-description. Record the retrieval date.
2. **Independently checkable.** A reviewer must be able to re-run the check: a URL, a signed message, a transaction hash, a registry search path, or a named contact.
3. **Names the subject precisely.** Tie the evidence to the exact agent ID, wallet address, legal entity, domain, or account. Name collisions are not identity matches.
4. **Scoped authority.** State whether the evidence proves control, ownership, employment, or merely a claim. A wallet signer is not automatically the legal owner.
5. **Minimal disclosure.** Redact personal data, secrets, and unnecessary customer information. Record what was redacted and why.

## The six evidence types

| # | Evidence type | What it can prove | Primary source requirements | Caution notes |
|---|---|---|---|---|
| 1 | **Legal entity record** | A legal person or registered organization exists and who is authorized to represent it. | Official company/registry extract or regulator record; include registry name, entity number, jurisdiction, retrieval date, and the filing/authorization document. | A name match is not an agent link. Registry data can lag; ownership may be held through nominees. Verify the signer's authority separately. |
| 2 | **Account or domain control** | The operator controls a specific domain, repository, or platform account. | A challenge placed at a controlled location (DNS TXT record, well-known file, signed platform message, organization membership) with the exact agent ID and timestamp. | A shared inbox, reseller account, or delegated admin can pass the check without being the owner. Record who holds the credential and who can revoke it. |
| 3 | **On-chain identity / wallet linkage** | A wallet controls an on-chain identity or can sign for a stated address; a registration record links the agent ID to that wallet. | Signed message or transaction from the wallet; registry/identity record (for example an ERC-8004-style registry where used); chain ID and contract address; transaction hash. | Wallet custody may be delegated (custodian, multisig, smart account). A signature proves control at that moment, not legal ownership or exclusive human operation. |
| 4 | **Human operator attestation** | A named person or role accepts accountability for the agent. | Signed statement (or verifiable credential) naming the agent, scope, period, jurisdiction, and contact channel; where available, an independent KYC/kyb attestation. | Attestations are claims. Check the signer's authority and whether the attestation is revocable. Do not publish identity documents or personal data; reference a controlled verification record. |
| 5 | **Operational control evidence** | The operator can actually run, stop, and change the agent. | Deployment/change records, access-control policy, key-custody record, incident runbook, and a testable kill-switch or revocation procedure; include dates and the person/role authorizing each. | Logs can be incomplete or edited. A runbook is not proof of execution. Prefer an independently observed control test over a screenshot of a dashboard. |
| 6 | **Financial and legal authority** | A party is authorized to receive payment or bind the operator. | Signed contract or statement of work; invoice/payment instruction tied to the legal entity; tax registration or payout-account ownership record. | Payment to a wallet or a third-party payout processor is not proof of ownership. Check sanctions/exclusion lists where required and avoid publishing bank details. |

## Minimum acceptable package

For a **high-impact** engagement (money movement, security testing, or access to private systems), require at least:

- Evidence **1 or 4** as the accountable legal/human party;
- Evidence **2 or 3** tying the accountable party to the exact agent or wallet;
- Evidence **5** as a current operational control check;
- Evidence **6** when money changes hands.

For a **low-impact** engagement, evidence 2 + 4 may be enough, provided the review records what was not checked.

## Reviewer worksheet

| Check | Evidence supplied | Gate passed? | Gap / follow-up | Reviewer |
|---|---|---|---|---|
| 1. Legal entity record | | | | |
| 2. Account/domain control | | | | |
| 3. On-chain identity / wallet | | | | |
| 4. Human attestation | | | | |
| 5. Operational control | | | | |
| 6. Financial/legal authority | | | | |

**Decision:** accept / accept with conditions / reject / needs more evidence.

**Conditions and expiry:** record any condition, the date by which it must be met, and the re-review trigger (ownership change, signer change, new wallet, domain transfer).

## Common failure modes

- **Name-only match.** Matching a display name or avatar to a legal entity or wallet. Require an exact identifier and a signed or registry-backed link.
- **Wallet = owner.** Treating a signer as the legal owner. Record custody and authorization separately.
- **Attestation = verification.** Treating a self-signed statement as independent verification. Record who verified the signer and how.
- **Screenshot = control.** A screenshot of a dashboard or admin page can be staged. Prefer a live challenge or a transaction the reviewer can re-check.
- **Stale evidence.** Corporate records, domain control, and signer authority change. Record retrieval dates and an expiry or re-check interval.
- **Over-collection.** Collecting identity documents or customer data that the review does not need. Minimize and redact.

## Acceptance tests for this deliverable

- The six evidence types are present, numbered, and each has source requirements and caution notes.
- The worksheet has one row per evidence type and a place to record a decision and conditions.
- Every factual claim about a public framework is cited or labeled as a recommendation.
- The README states method, provenance, limitations, and how to verify the artifact.
- No real personal data, secret, or customer identifier is included.

## Sources for the general framework (checked 2026-12-27)

- W3C Verifiable Credentials Data Model 2.0 — <https://www.w3.org/TR/vc-data-model-2.0/>
- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>
- EIP-8004: Trustless Agents — <https://eips.ethereum.org/EIPS/eip-8004>
- FATF Recommendations — <https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Fatf-recommendations.html>

These sources inform the review design; they do not create a legal standard or a compliance certification.
