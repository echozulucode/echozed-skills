# The organizational profile and concept frontmatter

The profile adds governance and traceability fields on top of OKF v0.1 as extra frontmatter keys (a
legal OKF extension — see `okf-spec.md`). Inside a scaffolded project the machine-readable contract is
`_schemas/okf-profile.schema.json`; this file mirrors it as the standalone fallback.

## Frontmatter fields

Required by OKF v0.1:

- `type` — kind of concept (`Concept`, `Procedure`, `Troubleshooting`, `Decision`, `Reference`, …).
  Non-empty string. This is the **only** OKF-required field.

Recommended by OKF v0.1 (use them):

- `title`, `description` (single sentence), `resource` (URI), `tags` (list), `timestamp` (ISO 8601).

Profile additions (why each exists):

| Field | Why it exists |
|---|---|
| `okf_version` | Pin the spec draft consumed, e.g. `"0.1"`. |
| `profile_version` | Internal compatibility control, e.g. `"1.0.0"`. |
| `concept_id` | Stable identity independent of file path; pattern `concept:[a-z0-9][a-z0-9-]*`. |
| `status` | Lifecycle state (see enum below). Drafting sets only `draft` / `needs_review`. |
| `authority_scope` | What the concept is authoritative *for* (see enum below). |
| `confidence` | `low` / `medium` / `high` — human-readable + machine-filterable uncertainty. |
| `owners`, `reviewers`, `smes` | Governance routing (lists). |
| `product_scope`, `version_scope` | Applicability across products / releases. |
| `security_classification` | `public` / `internal` / `confidential` / `restricted`. |
| `citations` | Structured claim→source references (the traceability backbone). |
| `related_symbols`, `related_operations`, `related_tests`, `related_models` | Cross-domain traceability. |
| `correction_history` | Audit trail beyond Git diff. |
| `review_due` | ISO date; freshness governance. |
| `generated_content` | Labels AI involvement for workflow filtering. |

Consumers that do not understand these keys must preserve them (OKF rule), so the profile never breaks
interoperability with a plain OKF reader.

## Enumerations (from the schema)

- `status`: `draft`, `needs_review`, `reviewed`, `approved`, `disputed`, `superseded`, `invalidated`.
  **This skill sets only `draft` or `needs_review`.** `approved` is a human gate owned by review.
- `authority_scope`: `implemented_behavior`, `contract`, `event_contract`, `intent`, `operations`,
  `rationale`, `design_authority`. Pick from the dominant evidence kind — code ⇒ `implemented_behavior`,
  OpenAPI operation ⇒ `contract`, AsyncAPI ⇒ `event_contract`, runbook ⇒ `operations`, ADR ⇒ `rationale`.
- `confidence`: `low`, `medium`, `high`.
- `security_classification`: `public`, `internal`, `confidential`, `restricted`.
- `generated_content`: `human-authored`, `ai-assisted-reviewed`, `ai-generated-unreviewed`. Drafts from
  this skill are `ai-assisted-reviewed`.

## Claims and citations

A **claim** is an individually cited assertion. In the concept body, claims are listed under a `# Claims`
heading as `- claim:slug — statement`, each with a stable claim id (pattern `claim:[a-z0-9][a-z0-9-]*`).
In frontmatter, `citations` maps each `claim_id` to a `source_ref` anchor. The enforced rule: **no claim
without a resolvable anchor**, and every inference beyond a direct fact is labeled `derived_from` (the
supporting anchors) with a `confidence`. A `citations` entry is:

```yaml
- claim_id: claim:auth-seq-001
  source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
  # inference claims add:
  # derived_from: [repo:...#Symbol, spec:...#/paths/...]
```

## Full worked concept example

This mirrors the abridged example in the orchestrator's `okf-profile.md` and the research doc, expanded
with a second (derived) claim so the inference labeling is visible.

```markdown
---
type: Procedure
okf_version: "0.1"
profile_version: "1.0.0"
concept_id: concept:order-authorization-workflow
title: Order authorization workflow
description: Current implemented authorization sequence for card-not-present checkout.
status: needs_review
authority_scope: implemented_behavior
confidence: medium
owners: [team-payments-runtime]
smes: [jane.doe]
product_scope: [payments-core, partner-api]
version_scope: { from_release: "2026.2" }
security_classification: internal
related_symbols:
  - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
related_operations:
  - spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
related_tests:
  - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderServiceTest.rejectsIneligibleMerchant
citations:
  - claim_id: claim:auth-seq-001
    source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
  - claim_id: claim:auth-contract-002
    source_ref: spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
  - claim_id: claim:auth-eligibility-first-003
    source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
    derived_from:
      - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
      - spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
review_due: 2027-01-15
generated_content: ai-assisted-reviewed
---

# Overview
This concept describes the currently implemented authorization path for partner-originated orders. It
relates to the partner API contract at [/concepts/partner-api-orders](/concepts/partner-api-orders),
which the implemented behavior below must satisfy.

# Claims
- claim:auth-seq-001 — The service validates merchant eligibility before acquirer selection.
- claim:auth-contract-002 — The partner API exposes authorization as `POST /orders/authorize`.
- claim:auth-eligibility-first-003 — Because eligibility is validated before acquirer selection and the
  contract returns 403 for ineligible merchants, an ineligible merchant is rejected without ever
  reaching an acquirer. (derived — see `derived_from`; confidence: medium.)

# Open questions
- Retry policy for secondary acquirer fallback remains under review.
```

Claims 001 and 002 are **direct facts** (each cites one source). Claim 003 is a **derived synthesis** —
it combines the code path and the contract into a conclusion neither states alone, so it carries
`derived_from` and a `confidence`, and the concept stays `needs_review` until an SME confirms it.
