# The organizational profile and concept frontmatter

The profile adds governance and traceability fields on top of OKF v0.2 as extra frontmatter keys (a
legal OKF extension — see `okf-spec.md`; v0.2 promoted "consumers SHOULD NOT reject unknown keys" to
**MUST NOT**). Inside a scaffolded project the machine-readable contract is
`_schemas/okf-profile.schema.json`; this file mirrors it as the standalone fallback.

**Profile version 2.0.0** targets OKF v0.2. The major bump is not cosmetic: `status` changed meaning.

## What v0.2 took over from the profile

Four things the profile used to invent names for are now standard. Use the standard name.

| Profile 1.0.0 (OKF v0.1) | Profile 2.0.0 (OKF v0.2) | Note |
|---|---|---|
| `timestamp: <ISO 8601>` | `generated: { by: <actor>, at: <ISO 8601> }` | Records *who* as well as *when* |
| *(nothing — review outcomes lived only in review records)* | `verified: [{ by, at }]` | Written by review, never by drafting |
| `review_due: <date>` | `stale_after: <date>` (+ `review_due` retained) | Same semantics, standard name |
| `citations` only | `sources` + `citations` | Different granularity — see below |

## The `status` collision — read this before writing frontmatter

OKF v0.2 §5.4 claims the key `status` for a three-value lifecycle vocabulary. The profile already used
`status` for a seven-value governance vocabulary. Same key, different meaning, and it cannot be resolved
by adding a key.

**Resolution: governance moves to `review_status`. `status` carries the v0.2 vocabulary and is
derived — never hand-set.**

| `review_status` (profile, authoritative) | derived `status` (v0.2) |
|---|---|
| `draft`, `needs_review`, `disputed` | `draft` |
| `reviewed`, `approved` | `stable` |
| `superseded`, `invalidated` | `deprecated` |

Two consequences worth internalizing:

- **This skill sets only `review_status: draft` or `needs_review`**, so the `status` it emits is always
  `draft`. `approved` remains a human gate owned by review.
- The rename applies **only to OKF concept frontmatter**. The `status` field on workflow ledger items,
  candidate topics, and source manifests is project machinery outside the bundle and keeps its name.
  Do not "fix" those.

There is a second naming hazard: the state model has a `verified` **state** between `awaiting_review`
and `approved`, and v0.2 has a `verified` **field** recording confirmation events. Different things.

## Frontmatter fields

Required by OKF v0.2:

- `type` — kind of concept (`Concept`, `Procedure`, `Troubleshooting`, `Decision`, `Reference`,
  `Attested Computation`, …). Non-empty string. This is the **only** OKF-required field.

Recommended by OKF v0.2 (use them):

- `title`, `description` (single sentence), `resource` (URI), `tags` (list).
  Note `timestamp` is no longer among them.

Adopted from OKF v0.2 (optional in the spec; **treat as expected** in this profile):

| Field | Shape | Who writes it |
|---|---|---|
| `generated` | `{ by: <actor>, at: <ISO 8601> }` | drafting |
| `status` | `draft` \| `stable` \| `deprecated` — **derived from `review_status`** | drafting (derived) |
| `stale_after` | `YYYY-MM-DD` | drafting (mirrors `review_due`) |
| `sources` | list of `{ id, resource, title?, author?, last_modified?, usage_count? }` | drafting |
| `verified` | list of `{ by, at }` | **review only — never drafting** |

Profile additions (why each exists):

| Field | Why it exists |
|---|---|
| `okf_version` | Pin the spec consumed, now `"0.2"`. |
| `profile_version` | Internal compatibility control, now `"2.0.0"`. |
| `concept_id` | Stable identity independent of file path; pattern `concept:[a-z0-9][a-z0-9-]*`. |
| `review_status` | Governance lifecycle (see enum below). Drafting sets only `draft` / `needs_review`. |
| `authority_scope` | What the concept is authoritative *for* (see enum below). |
| `confidence` | `low` / `medium` / `high` — human-readable + machine-filterable uncertainty. |
| `owners`, `reviewers`, `smes` | Governance routing (lists). |
| `product_scope`, `version_scope` | Applicability across products / releases. |
| `security_classification` | `public` / `internal` / `confidential` / `restricted`. |
| `citations` | Claim→source references — per-claim, where `sources` is per-document. |
| `related_symbols`, `related_operations`, `related_tests`, `related_models` | Cross-domain traceability. |
| `correction_history` | Audit trail beyond Git diff. |
| `review_due` | ISO date; freshness governance (the governance-side twin of `stale_after`). |
| `generated_content` | Labels AI involvement for workflow filtering. |

Consumers that do not understand these keys must preserve them (an OKF **MUST** in v0.2), so the profile
never breaks interoperability with a plain OKF reader.

## Enumerations (from the schema)

- `review_status`: `draft`, `needs_review`, `reviewed`, `approved`, `disputed`, `superseded`,
  `invalidated`. **This skill sets only `draft` or `needs_review`.** `approved` is a human gate owned by
  review.
- `status`: `draft`, `stable`, `deprecated`. Derived from `review_status`; never hand-set.
- `authority_scope`: `implemented_behavior`, `contract`, `event_contract`, `intent`, `operations`,
  `rationale`, `design_authority`. Pick from the dominant evidence kind — code ⇒ `implemented_behavior`,
  OpenAPI operation ⇒ `contract`, AsyncAPI ⇒ `event_contract`, runbook ⇒ `operations`, ADR ⇒ `rationale`.
- `confidence`: `low`, `medium`, `high`.
- `security_classification`: `public`, `internal`, `confidential`, `restricted`.
- `generated_content`: `human-authored`, `ai-assisted-reviewed`, `ai-generated-unreviewed`. Drafts from
  this skill are `ai-assisted-reviewed`.

## Actors (OKF v0.2 §7)

Every identity in `generated.by` and `verified[].by` uses one convention: `<producer>/<version>` for
agents and tools, `human:<id>` for a person, `process:<id>` for an automated process. Trust tiering keys
off the literal `human:` prefix — a hand-authored concept whose `generated.by` omits it is silently
misclassified as machine output.

`sources[].author` is deliberately looser in this profile. v0.2 §5.1 says it uses the actor convention,
but every worked example in the spec writes a collective author as `team:ga4-docs` / `team:finance-fpa`,
which §7 does not define. The schema therefore also accepts `team:`, `org:`, and `publisher:` there. The
two fields that feed trust tiering stay strict.

## Claims, citations, and sources

Three layers, each doing a different job. Do not collapse them.

1. **Claims** — in the body, under `# Claims`, as `- claim:slug — statement`, each with a stable claim id
   (pattern `claim:[a-z0-9][a-z0-9-]*`).
2. **`citations`** (profile) — the traceability backbone: maps each `claim_id` to a `source_ref` anchor.
   The enforced rule is **no claim without a resolvable anchor**, and every inference beyond a direct
   fact is labeled `derived_from` (the supporting anchors) with a `confidence`.
3. **`sources`** (OKF v0.2) — document-level provenance: one entry per *distinct anchor* used anywhere in
   `citations`, so a plain v0.2 consumer can see where the concept came from without understanding the
   profile.

`sources` is derived mechanically from `citations`; it is not a second place to record judgement.

### Source-id derivation rule (must match `okf-corpus-intake`)

A `sources[].id` is the anchor with its scheme (`doc:`, `repo:`, `spec:`, `model:`, `diagram:`, `sme:`)
stripped and every run of non-alphanumeric characters collapsed to a single `-`, trimmed of leading and
trailing `-`, lowercased:

```
doc:d37824a1d6e8e8af#gltf-meshes                       -> d37824a1d6e8e8af-gltf-meshes
repo:payments-core@9d0132f#com.acme.auth.Authorize     -> payments-core-9d0132f-com-acme-auth-authorize
spec:partner-api@2026-06-01#/paths/~1orders/post       -> partner-api-2026-06-01-paths-1orders-post
```

Use the **full** hash, never a prefix, so ids cannot collide. This string is also the markdown footnote
label, which is why it must be alphanumeric-and-hyphen only.

### Per-claim footnotes

Each claim line carries a footnote whose label is the `sources[].id` of its `source_ref`, and the
definitions go in a block at the end of the body:

```markdown
# Claims

- claim:auth-seq-001 — The service validates merchant eligibility before acquirer selection.[^payments-core-9d0132f-com-acme-auth-authorize]

[^payments-core-9d0132f-com-acme-auth-authorize]: AuthorizeOrderService.authorize
```

The footnote label is the join key into `sources`; a consumer resolves attribution through the matching
entry, not by parsing the footnote prose. `check_claims.py` enforces both directions: every footnote
label resolves to a `sources[].id`, and every `sources[].id` is reachable from a claim.

A `citations` entry is:

```yaml
- claim_id: claim:auth-seq-001
  source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
  # inference claims add:
  # derived_from: [repo:...#Symbol, spec:...#/paths/...]
  # confidence: medium
```

## Full worked concept example

```markdown
---
type: Procedure
okf_version: "0.2"
profile_version: "2.0.0"
concept_id: concept:order-authorization-workflow
title: Order authorization workflow
description: Current implemented authorization sequence for card-not-present checkout.
resource: https://git.example.com/payments-core
tags: [payments, authorization, partner-api]
generated: { by: okf-drafting-traceability/1.0, at: "2026-08-12T00:00:00Z" }
status: draft
review_status: needs_review
stale_after: "2027-01-15"
review_due: "2027-01-15"
authority_scope: implemented_behavior
confidence: medium
owners: [team-payments-runtime]
smes: [human:jane.doe]
product_scope: [payments-core, partner-api]
version_scope: { from_release: "2026.2" }
security_classification: internal
sources:
  - id: payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize
    resource: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
    title: AuthorizeOrderService.authorize
    author: team:payments-runtime
  - id: partner-api-2026-06-01-paths-1orders-1authorize-post
    resource: spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
    title: POST /orders/authorize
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
    confidence: medium
generated_content: ai-assisted-reviewed
---

# Overview
This concept describes the currently implemented authorization path for partner-originated orders. It
relates to the partner API contract at [/concepts/partner-api-orders](/concepts/partner-api-orders),
which the implemented behavior below must satisfy.

# Claims
- claim:auth-seq-001 — The service validates merchant eligibility before acquirer
  selection.[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]
- claim:auth-contract-002 — The partner API exposes authorization as `POST
  /orders/authorize`.[^partner-api-2026-06-01-paths-1orders-1authorize-post]
- claim:auth-eligibility-first-003 — Because eligibility is validated before acquirer selection and the
  contract returns 403 for ineligible merchants, an ineligible merchant is rejected without ever
  reaching an acquirer. (derived — see `derived_from`; confidence:
  medium.)[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]

# Open questions
- Retry policy for secondary acquirer fallback remains under review.

[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]: AuthorizeOrderService.authorize
[^partner-api-2026-06-01-paths-1orders-1authorize-post]: POST /orders/authorize
```

Claims 001 and 002 are **direct facts** (each cites one source). Claim 003 is a **derived synthesis** —
it combines the code path and the contract into a conclusion neither states alone, so it carries
`derived_from` and a `confidence`, and the concept stays `review_status: needs_review` until an SME
confirms it. No `verified` key appears: the concept is at the **unverified** trust tier until review
writes one.
