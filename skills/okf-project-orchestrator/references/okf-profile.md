# The organizational OKF profile (over OKF v0.1) and anchor strategy

OKF v0.1 is intentionally minimal — a directory of Markdown files with YAML frontmatter, only `type`
required, `index.md` and `log.md` reserved, and normal markdown links for cross-linking. That minimalism
is great for portability but too thin for authority, review, applicability, correction tracking, and
traceability. The spec explicitly asks consumers to **preserve unknown frontmatter keys**, so the right
move is to **profile OKF, not fork it**: add governance fields as extra frontmatter keys. A bundle using
this profile is still a conformant OKF v0.1 bundle.

This file is the canonical definition. `scaffold_project.py` copies the machine-readable version
(`assets/schemas/okf-profile.schema.json`) into each project's `_schemas/`, and the drafting skill
validates concepts against it.

## Profile frontmatter fields

Required by OKF v0.1:

- `type` — kind of concept (e.g. `Concept`, `Procedure`, `Troubleshooting`, `Decision`, `Reference`).

Recommended by OKF v0.1 (use them):

- `title`, `description` (single sentence), `resource` (URI of the underlying asset), `tags`,
  `timestamp` (ISO 8601 of last meaningful change).

Profile additions (why each exists):

| Field | Why it is needed |
|---|---|
| `okf_version` | Pin the spec draft consumed (e.g. `"0.1"`) |
| `profile_version` | Internal compatibility control |
| `concept_id` | Stable identity independent of file path |
| `status` | `draft`, `reviewed`, `approved`, `disputed`, `superseded`, `invalidated` |
| `authority_scope` | `implemented_behavior`, `contract`, `intent`, `operations`, `rationale` |
| `confidence` | Human-readable + machine-filterable uncertainty (`low`/`medium`/`high`) |
| `owners`, `reviewers`, `smes` | Governance routing |
| `product_scope`, `version_scope` | Applicability across products/releases |
| `security_classification` | Access and publication control |
| `citations` | Structured claim→source references, not only body-text links |
| `related_symbols`, `related_operations`, `related_tests`, `related_models` | Cross-domain traceability |
| `correction_history` | Audit trail beyond Git diff |
| `review_due` | Freshness governance (ISO date) |
| `generated_content` | Labels AI involvement, e.g. `ai-assisted-reviewed`, for workflow filtering |

Consumers that do not understand these keys must preserve them (OKF rule), so the profile never breaks
interoperability with a plain OKF reader.

## Claims and citations

A **claim** is an individually cited assertion. In the concept body, list claims under a `# Claims`
heading with a stable `claim_id`; in frontmatter, `citations` maps each `claim_id` to a `source_ref`
anchor. The rule the drafting skill enforces: **no claim without a resolvable anchor**, and every
inference beyond a direct fact is labeled (`derived_from`, with confidence and supporting citations).

## Anchor strategy

Claim-level traceability is what separates a curated knowledge base from a pile of summaries. Anchors
must be stable across refactors where possible, with a defined fallback. Use this grammar (also in
`assets/schemas/anchor-formats.md`, copied to `_conventions/`):

| Source class | Preferred anchor | Fallback anchor |
|---|---|---|
| Code | `repo:NAME@COMMIT#fully.qualified.Symbol` (+ optional line span) | `repo:NAME@COMMIT#path/to/file.ext:START-END` |
| OpenAPI | `spec:NAME@VERSION#/paths/~1p~1x/post` or `#operationId` | JSON Pointer into the spec |
| AsyncAPI | `spec:NAME@VERSION#channel/message/operation id` | JSON Pointer into the spec |
| SysML v2 | `model:REPO#ELEMENT_ID@MODEL_VERSION` | name + package path |
| Word/PDF | `doc:FILEHASH#page=N/heading=...` or paragraph index | `doc:FILEHASH#page=N` |
| PowerPoint | `doc:FILEHASH#slide=N/shape=...` | `doc:FILEHASH#slide=N` |
| Excel | `doc:FILEHASH#sheet=NAME/range=A1:B4` or named range | `doc:FILEHASH#sheet=NAME` |
| Mermaid/PlantUML/Graphviz | `diagram:PATH#block_or_node_id` or file hash | rendered image hash |
| draw.io | `diagram:PATH#element_id` (embedded XML) | file + page/layer name |
| SME statement | `sme:INTERVIEW_ID@TIMESTAMP` + reviewer | transcript location |

Notes:

- JSON Pointer path segments escape `/` as `~1` and `~` as `~0` (so `/orders/authorize` →
  `~1orders~1authorize`). This is why OpenAPI anchors look like `#/paths/~1orders~1authorize/post`.
- Commit-pinned code anchors are why Phase 1 pins baselines: an anchor is only meaningful against a
  known commit. When code moves, the diff pipeline maps old anchors to impacted claims.
- Prefer symbol/element anchors over line spans; lines drift, symbols are more stable. Keep a line-span
  fallback for cases where no symbol exists.

## Example concept (abridged)

```markdown
---
type: Procedure
okf_version: "0.1"
profile_version: "1.0.0"
concept_id: concept:order-authorization-workflow
title: Order authorization workflow
description: Current implemented authorization sequence for card-not-present checkout.
status: reviewed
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
citations:
  - claim_id: claim:auth-seq-001
    source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
review_due: 2027-01-15
generated_content: ai-assisted-reviewed
---

# Overview
This concept describes the currently implemented authorization path for partner-originated orders.

# Claims
- claim:auth-seq-001 — The service validates merchant eligibility before acquirer selection.

# Open questions
- Retry policy for secondary acquirer fallback remains under review.
```
