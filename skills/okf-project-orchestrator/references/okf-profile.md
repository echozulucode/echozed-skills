# The organizational OKF profile (over OKF v0.2) and anchor strategy

OKF v0.2 is still intentionally minimal — a directory of Markdown files with YAML frontmatter, only
`type` required, `index.md` and `log.md` reserved, and normal markdown links for cross-linking. What
v0.2 added is not structure but **trust**: provenance (`sources`), who produced and confirmed the content
(`generated`, `verified`), whether it is still current (`status`, `stale_after`), and — for computed
values — whether a number was produced the sanctioned way (`type: Attested Computation`).

Even so, v0.2 is still too thin for authority, review routing, applicability, correction tracking, and
claim-level traceability. The spec explicitly requires consumers to **preserve unknown frontmatter keys**
(promoted from SHOULD to **MUST** in v0.2 §4.1), so the right move remains to **profile OKF, not fork
it**: add governance fields as extra frontmatter keys. A bundle using this profile is still a conformant
OKF v0.2 bundle.

This file is the canonical definition. `scaffold_project.py` copies the machine-readable version
(`assets/schemas/okf-profile.schema.json`) into each project's `_schemas/`, and the drafting skill
validates concepts against it.

**Profile version: 2.0.0** (was 1.0.0 over OKF v0.1). The major bump is not cosmetic — `status` changed
meaning. See the collision section below before touching any generator.

## What v0.2 took over from the profile

Where v0.2 standardizes a concern the profile had invented a name for, defer to the standard name.

| Profile 1.0.0 (OKF v0.1) | Profile 2.0.0 (OKF v0.2) | Action |
|---|---|---|
| `timestamp: <ISO 8601>` | `generated: { by: <actor>, at: <ISO 8601> }` | adopt; drop `timestamp` |
| *(nothing)* | `verified: [{ by, at }]` | adopt — this is where review sign-off lands |
| `review_due: <date>` | `stale_after: <date>` | adopt; keep `review_due` as the governance twin |
| `citations` only | `sources` (per document) **+** `citations` (per claim) | adopt both; `sources` is derived |
| `status:` 7-value governance enum | **`review_status`** + derived `status` | **rename** |

Everything else in the profile — `concept_id`, `authority_scope`, `confidence`, `owners`/`reviewers`/
`smes`, `product_scope`, `version_scope`, `security_classification`, `related_*`, `correction_history`,
`generated_content` — has no v0.2 equivalent and is retained as a legal extension.

## The `status` collision

OKF v0.2 §5.4 claims the key `status` for a three-value lifecycle vocabulary. The profile already used
`status` for a seven-value governance vocabulary, and generated catalog documents used `status: indexed`.
Same key, three different meanings, and no amount of adding keys resolves it.

**Resolution: governance moves to `review_status`; `status` carries the v0.2 vocabulary and is derived,
never hand-set.**

| `review_status` (authoritative) | derived `status` (v0.2) |
|---|---|
| `draft`, `needs_review`, `disputed` | `draft` |
| `reviewed`, `approved` | `stable` |
| `superseded`, `invalidated` | `deprecated` |
| `indexed` (generated catalog documents, never review-routed) | `stable` |

**Scope limit — read this before running a find-and-replace.** The rename applies *only to OKF concept
frontmatter*. Workflow ledger items, candidate topics, source manifests, and review records all carry
their own unrelated `status` field and keep it. Only documents inside the bundle change.

## The second naming hazard: `verified`

The state model (`state-model.md`) has a `verified` **state** sitting between `awaiting_review` and
`approved`. OKF v0.2 has a `verified` **frontmatter field** holding confirmation events. They are
different things and must not be conflated:

- `review_status: verified` — a position in the governance workflow.
- `verified: [{by, at}]` — the evidence that someone confirmed the content, from which consumers derive
  a trust tier (§5.3). Written only by `okf-review-maintenance`.

In practice they move together: recording a review decision writes the `verified` event *and* advances
`review_status`.

## Profile frontmatter fields

Required by OKF v0.2:

- `type` — kind of concept (e.g. `Concept`, `Procedure`, `Troubleshooting`, `Decision`, `Reference`,
  `Attested Computation`). The only always-required key; a concept carrying just `type` is conformant.

Recommended by OKF v0.2 (use them):

- `title`, `description` (single sentence), `resource` (URI of the underlying asset), `tags`.
  `timestamp` is no longer recommended — it was superseded by `generated.at`.

Adopted from OKF v0.2 (optional in the spec, expected in this profile):

| Field | Shape | Written by |
|---|---|---|
| `generated` | `{ by: <actor>, at: <ISO 8601> }` | drafting / generators |
| `verified` | list of `{ by, at }` (bare mapping = one-element list) | **review only** |
| `status` | `draft` \| `stable` \| `deprecated`, derived from `review_status` | drafting / generators |
| `stale_after` | `YYYY-MM-DD` absolute date | drafting |
| `sources` | list of `{ id, resource, title?, author?, usage_count?, last_modified? }` | drafting |
| `usage_window` | `{ from, to }`, a **sibling** of `sources` | drafting, when `usage_count` is used |
| `runtime`, `parameters`, `computation`, `executor`, `attester` | Attested Computation contract (§10) | author of the computation |

Profile additions (why each exists):

| Field | Why it is needed |
|---|---|
| `okf_version` | Pin the spec consumed (now `"0.2"`) |
| `profile_version` | Internal compatibility control (now `"2.0.0"`) |
| `concept_id` | Stable identity independent of file path |
| `review_status` | `draft`, `needs_review`, `reviewed`, `approved`, `disputed`, `superseded`, `invalidated` |
| `authority_scope` | `implemented_behavior`, `contract`, `event_contract`, `intent`, `operations`, `rationale`, `design_authority` |
| `confidence` | Human-readable + machine-filterable uncertainty (`low`/`medium`/`high`) |
| `owners`, `reviewers`, `smes` | Governance routing |
| `product_scope`, `version_scope` | Applicability across products/releases |
| `security_classification` | Access and publication control |
| `citations` | Claim→source references — finer-grained than v0.2 `sources` |
| `related_symbols`, `related_operations`, `related_tests`, `related_models` | Cross-domain traceability |
| `correction_history` | Audit trail beyond Git diff |
| `review_due` | Freshness governance (ISO date); the governance twin of `stale_after` |
| `generated_content` | Labels AI involvement, e.g. `ai-assisted-reviewed`, for workflow filtering |

Consumers that do not understand these keys **must** preserve them (v0.2 §4.1), so the profile never
breaks interoperability with a plain OKF reader.

## Actor convention (OKF v0.2 §7)

`generated.by` and `verified[].by` are `<producer>/<version>` for agents and tools, `human:<id>` for a
person, `process:<id>` for an automated process. Trust tiering keys off the literal `human:` prefix, so
it must be exact — a hand-authored concept whose `generated.by` reads `eric-zimmerman` instead of
`human:eric-zimmerman` is silently classified as machine output.

`sources[].author` is looser by necessity: §5.1 says it uses the actor convention, but every worked
example in the spec writes a collective author as `team:ga4-docs`, which §7 does not define. The schema
accepts `team:`, `org:`, and `publisher:` there in addition to the three §7 forms.

## Claims, citations, and sources — three layers

A **claim** is an individually cited assertion. In the concept body, list claims under a `# Claims`
heading with a stable `claim_id`; in frontmatter, `citations` maps each `claim_id` to a `source_ref`
anchor. The rule the drafting skill enforces: **no claim without a resolvable anchor**, and every
inference beyond a direct fact is labeled (`derived_from`, with confidence and supporting citations).

v0.2 adds a third layer above that: `sources` records document-level provenance, one entry per distinct
anchor, and per-claim attribution is a **markdown footnote whose label is a `sources[].id`**. The three
layers answer different questions and are not substitutes:

| Layer | Question | Granularity |
|---|---|---|
| `citations` | what evidence backs *this claim*? | per claim |
| `sources` | what did *this document* derive from? | per document |
| `related_*` | what else is this concept *about*? | per concept, per domain |

`sources` is derived mechanically from `citations`, so it is never a second place to record judgement.

### Source-id derivation (identical in intake and drafting — `_okf.source_id`)

Strip the anchor's scheme, lowercase, collapse every run of non-alphanumeric characters to a single `-`,
trim. Use the **full** hash, never a prefix, so ids cannot collide. The result is also the markdown
footnote label, which is why it must be alphanumeric-and-hyphen only.

```
doc:d37824a1d6e8e8af#gltf-meshes                    -> d37824a1d6e8e8af-gltf-meshes
repo:payments-core@9d0132f#com.acme.auth.Authorize  -> payments-core-9d0132f-com-acme-auth-authorize
```

Labels are keyed rather than positional (`sources[0]`) on purpose: agents constantly rewrite these
documents, and a positional index misattributes silently the moment the list is reordered.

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

## Attested Computation (OKF v0.2 §10)

When a concept asserts a *computed* value — a count, a total, a measured ratio — v0.2 lets you record
the sanctioned way to compute it so a consumer can confirm the number was produced that way rather than
improvised. Provenance answers "where did this claim come from"; attestation answers "was this number
produced the way we said it must be."

A sanctioned computation is a **standalone concept** of `type: Attested Computation`, never a field on
the concept that uses it. Concepts that need the value link to it with a normal markdown link.

```yaml
type: Attested Computation
runtime: python                                   # REQUIRED for this type
parameters:
  - { name: pack, type: string, required: false }
computation: /analysis/tools/map_uv_regions.py    # or an inline `# Computation` fence
executor:
  resource: /references/executors/run-python.md
  receipt: [argv, stdout_digest, result]
attester:
  resource: /references/attesters/uv-regions.py   # deterministic, NO LLM
```

The agent may supply **values for the declared `parameters` only**; it must never author or edit the
computation. Receipts and verdicts are runtime artifacts and are **not stored in the bundle**.

`verified` and attestation both exist and are not substitutes: `verified` confirms the *definition* still
matches policy (doc-level, slow, stored); attestation confirms a single *run* produced the value the
sanctioned way (per-call, runtime, not stored).

## Example concept (abridged)

```markdown
---
type: Procedure
okf_version: "0.2"
profile_version: "2.0.0"
concept_id: concept:order-authorization-workflow
title: Order authorization workflow
description: Current implemented authorization sequence for card-not-present checkout.
generated: { by: okf-drafting-traceability/1.0, at: "2026-08-12T00:00:00Z" }
verified:  { by: human:jane.doe, at: "2026-08-20T09:00:00Z" }
status: stable
review_status: reviewed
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
related_symbols:
  - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
citations:
  - claim_id: claim:auth-seq-001
    source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
generated_content: ai-assisted-reviewed
---

# Overview
This concept describes the currently implemented authorization path for partner-originated orders.

# Claims
- claim:auth-seq-001 — The service validates merchant eligibility before acquirer
  selection.[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]

# Open questions
- Retry policy for secondary acquirer fallback remains under review.

[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]: AuthorizeOrderService.authorize
```

This example is shown **after** review, so it carries a `verified` event by a `human:` actor — the
**human-reviewed** trust tier — with `review_status: reviewed` and its derived `status: stable`. A fresh
draft has no `verified` key at all and sits at the **unverified** tier, which is the honest state.
