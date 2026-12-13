---
name: okf-drafting-traceability
description: >-
  Convert an accepted candidate topic into a DRAFT Open Knowledge Format (OKF) concept with
  claim-level citations, structured anchors, and cross-domain relationships — OKF v0.2 conformant and
  profile-compliant. Use whenever the user wants to draft an OKF concept, write something up as a
  curated concept with citations, turn an accepted candidate into knowledge, build claim-level
  traceability, or produce an OKF-conformant markdown concept. Phase 6 of the OKF suite: it consumes
  accepted candidates from okf-topic-curation-planner and hands drafts to okf-review-maintenance. It
  enforces one iron rule — no claim without a resolvable anchor — labels every inference beyond a
  direct fact, and never marks a draft approved (approval is a human gate owned by review). It writes
  ONLY into knowledge/ and generated/traceability/, and may reference review interviews but never
  edits them.
---

## Version routing (read before writing)

Use the declared bundle version and project-local contract. For an explicitly scoped 0.3 draft-only task, use the custom orchestrator's references/okf-v03-pilot.md and scripts/okf03_authoring.py; never use this folder's legacy new_concept.py or okf_conformance.py for 0.3. Those legacy helpers use 0.1-era fields/rules and do not demonstrate conformance to the 0.2 profile either. The 0.3 pilot creates a new cited draft only; it does not invent a fact or verification or approve publication.

# OKF Drafting and Traceability

Use this skill to turn an **accepted candidate topic** into a **draft OKF concept**: a Markdown file
with profile frontmatter, a `# Claims` list where every claim carries a resolvable citation anchor, a
`# Open questions` section, and cross-domain relationships. The output is OKF v0.2 conformant *and*
compliant with the organizational profile — and it is a **draft**, never an approval.

**Why this skill is separate and strict.** Curated knowledge only earns trust when every assertion
traces to preserved evidence and no unreviewed AI synthesis is allowed to become de facto truth. This
skill is the one place concept prose is authored, so it is where the evidence/inference boundary is
enforced mechanically: claims are checked against anchors by a script, inference is labeled, and the
`approved` state is unreachable from here. A human review gate (owned by `okf-review-maintenance`) is
the only path to approval.

## The iron rule (enforced everywhere)

**No claim without a resolvable anchor.** Every claim in a concept body must have a matching `citations`
entry in frontmatter whose `source_ref` is a valid anchor per the shared grammar. Every assertion that
goes **beyond a direct fact** — synthesis across sources, generalization, inference — must be **labeled**
with `derived_from` (the supporting citations), a `confidence` level, and must survive review before it
can ever be approved. Drafts get `review_status: draft` or `needs_review`. **Never `approved`.**

## OKF v0.2: two things that will trip you up

This skill targets **OKF v0.2** and organizational profile **2.0.0**. Two v0.2 changes bite immediately:

1. **`status` is not the governance field any more.** v0.2 §5.4 claims `status` for a three-value
   lifecycle (`draft`/`stable`/`deprecated`). The profile's seven-value governance vocabulary moved to
   **`review_status`**, and `status` is now *derived* from it — never hand-set. Drafting emits
   `review_status: draft|needs_review`, which always derives `status: draft`.
2. **Drafting never writes `verified`.** v0.2 records confirmation in `verified: [{by, at}]`, and a
   concept with no `verified` key sits at the **unverified** trust tier — which is the honest state for
   a draft. Writing it here would forge a review that never happened. `okf-review-maintenance` owns it.

Also new and non-optional in practice: `generated: {by, at}` replaces `timestamp`, `stale_after`
mirrors `review_due`, and every distinct citation anchor gets a `sources` entry whose id is the markdown
footnote label attributing the claim. See `references/okf-spec.md` and
`references/profile-and-frontmatter.md`.

## Write boundary (obey)

This skill **writes ONLY** into:

- `knowledge/*` — the OKF bundle (concept `.md`, `index.md`, `log.md`).
- `generated/traceability/*` — derived claim→anchor traceability outputs (safe to rebuild).

It **reads** `candidates/*`, `extraction/*`, `analysis/*`, and `reviews/interviews/*`, but it must
**never edit** them. Review may change only a concept's `review_status`/`status` pair and its
`verified` field; it owns approval. If you find
yourself wanting to edit a source, extraction, candidate, or interview, stop — that is another skill's
boundary.

## Defer to the project

Inside a scaffolded knowledge project, the materialized `_schemas/` and `_conventions/` directories are
the **source of truth** — read the profile schema, anchor grammar, and state model from there. The
`references/` bundled with this skill are a **standalone fallback** for when you are not inside a
scaffolded project (or are explaining the method). If the two ever disagree, the project's `_schemas/`
and `_conventions/` win.

## Deterministic vs AI vs human

| Do with a script (deterministic) | Do with AI reasoning | Reserve for a human |
|---|---|---|
| Scaffold concept from candidate (`new_concept.py`) | Write Overview / claim statements from evidence | Approve a concept (`review_status: approved`) |
| Conformance check (`okf_conformance.py`) | Choose claim granularity, phrase relationships | Resolve a contradiction / dispute |
| Claim/anchor check (`check_claims.py`) | Decide what is a direct fact vs an inference | Designate authority scope |
| Anchor validity (`valid_anchor`) | Draft `derived_from` labels + confidence | Sign off release readiness |
| Derive `sources` + footnote ids (`source_id`) | Judge which anchor best supports a claim | Record `verified` (§5.2) |

Conformance, claim, and anchor checks are **deterministic scripts** and must pass before handoff. The
prose is **AI-authored and human-reviewed** — mark it `generated_content: ai-assisted-reviewed` and hand
to review; it is never self-approved.

## Workflow

Work through these in order. Do not draft prose before the evidence is mapped to claims.

### 1. Take the accepted candidate
Read the candidate topic record (`candidates/topics/<id>.yaml`, shape in
`_schemas/candidate-topic.schema.json`). Confirm `status: accepted_for_drafting`. If it is not accepted,
stop and route back to `okf-topic-curation-planner` — drafting an un-accepted candidate skips the
curation gate. Note its `evidence[]` refs, `proposed_type`, `proposed_owner/sme`, `open_questions`, and
any `contradictions`.

### 2. Map evidence to claims
Turn each evidentiary fact into a **claim**: one individually citable assertion. Each candidate
`evidence[].ref` becomes at least one citation `source_ref`. Decide granularity so that each claim is
checkable against a single anchor. Separate:

- **direct facts** — restate what one source says; cite that source's anchor.
- **derived synthesis** — combine several sources or generalize; this is an *inference* and MUST be
  labeled `derived_from: [<supporting anchors>]` with a `confidence`.

See `references/drafting-rules.md` for the full content-class table (what is allowed in a draft, what is
allowed in an approved baseline, and the required marking for each class).

### 3. Write the concept with profile frontmatter
Start from `assets/templates/concept.md` (or run `scripts/new_concept.py`). Populate the profile
frontmatter: `type`, `okf_version: "0.2"`, `profile_version: "2.0.0"`, `concept_id: concept:<slug>`,
`title`, `description` (one sentence), `generated: {by, at}`, `review_status: draft` with the derived
`status: draft`, `authority_scope` (from the candidate's evidence kind — code ⇒
`implemented_behavior`, OpenAPI ⇒ `contract`, ADR/rationale ⇒ `rationale`, etc.), `confidence`,
`owners/smes`, `product_scope/version_scope`, `security_classification`, `review_due` +
`stale_after`, and `generated_content: ai-assisted-reviewed`. Field names and enums are in
`references/profile-and-frontmatter.md` and `_schemas/okf-profile.schema.json`.

Write the body: `# Overview` (context prose), `# Claims` (each as `- claim:slug — statement[^source-id]`),
and `# Open questions` (carry the candidate's open questions; unresolved questions are why a concept
stays a draft), then the footnote-definition block. Cross-link related concepts with normal markdown
links using **bundle-absolute** paths (`/concepts/...`); the surrounding prose asserts the relationship
type (`references/relationships.md`).

### 4. Attach citations, sources, and footnotes
For every `claim:` id in the body, add a `citations` entry mapping `claim_id` → `source_ref` (a valid
anchor). For inference claims, also set `derived_from: [<anchors>]`.

Then derive the v0.2 provenance layer mechanically — it is not a second place to record judgement:
every **distinct** anchor across `source_ref` and `derived_from` gets one `sources` entry whose `id`
comes from `_okf.source_id()`, and that id becomes the `[^id]` footnote on the claim it supports plus a
definition at the end of the body. `check_claims.py` enforces both directions, so an unreferenced
source or an unresolvable footnote fails the gate.

Populate the cross-domain traceability arrays — `related_symbols`, `related_operations`,
`related_tests`, `related_models` — from the candidate evidence and analysis maps, so the concept is
reachable from code/contract/model views. These are **not** replaced by `sources`; see
`references/relationships.md` for why all three layers exist.

### 5. Run conformance + claim checks (deterministic gate)
Both must pass before handoff:

```
python scripts/okf_conformance.py knowledge/            # bundle-level OKF v0.2 conformance
python scripts/check_claims.py knowledge/concepts/<file>.md   # claim/anchor/profile checks
```

`okf_conformance.py` verifies every non-reserved `.md` has parseable frontmatter with a non-empty
`type`, applies the v0.2 §8 index/log frontmatter rules, and reports v0.2 family violations as warnings
(`--strict` promotes them to failures). `check_claims.py` verifies every `claim:` id under `# Claims`
has a matching citation whose `source_ref` is a valid anchor, that required profile keys (`type`,
`review_status`, `authority_scope`, `concept_id`, `generated`) are present, that `status` agrees with
`review_status`, that inference claims are labeled `derived_from`, that `sources` and the body footnotes
resolve both ways, and that neither `review_status: approved` nor any `verified` entry has been written
here. Fix every violation until both exit 0.

### 6. Mark draft / needs_review and hand off
Set `review_status: draft` (or `needs_review` when the concept is ready for a specific SME and has open
questions or a contradiction to resolve); either derives `status: draft`. Leave `verified` absent — the
concept is correctly at the **unverified** trust tier. Emit or refresh the traceability output under
`generated/traceability/`. Hand the concept to `okf-review-maintenance` — do **not** set `approved`
yourself. If a contradiction is unresolved, keep any contradicted claim explicitly marked and route it
to review rather than silently picking a side (see `references/drafting-rules.md`).

## Failure modes and recovery

- **Unsupported synthesis** (a claim with no anchor, or inference not labeled): `check_claims.py` fails.
  Either find and cite the supporting evidence, downgrade the claim to an open question, or label it
  `derived_from` with honest confidence. Never invent an anchor.
- **Broken / invalid reference**: an anchor that does not match the grammar fails validation. Fix the
  anchor to a real pinned symbol/operation/element; do not loosen the check.
- **Missing applicability scope**: no `product_scope`/`version_scope` — add it so downstream retrieval
  can filter; an unscoped concept silently over-applies.
- **Temptation to approve**: not this skill's call. Downgrade to `review_status: draft`/`needs_review`
  and route to review with the specific unresolved question.
- **Temptation to write `verified`**: also not this skill's call, and worse — it fabricates a review
  event, which is what the trust tiers exist to make impossible. Leave the key absent.
- **Unresolvable footnote**: a `[^label]` whose id is not in `sources`, or a `sources` entry nothing
  cites. Both fail `check_claims.py`. Derive ids with `_okf.source_id()` rather than typing them.

## Bundled resources — load on demand

References (read when the workflow points to them; inside a project prefer `_schemas/` + `_conventions/`):

- `references/okf-spec.md` — verified OKF v0.2 facts: `type`, reserved files, the trust/provenance/
  lifecycle families, the actor convention, Attested Computation, conformance, cross-linking.
- `references/profile-and-frontmatter.md` — profile fields + enums and a full worked concept example.
- `references/drafting-rules.md` — the content-class table, the claim-record concept, and the
  evidence/inference boundary explained with WHY.
- `references/relationships.md` — how markdown links assert relationships and how to populate the
  `related_*` arrays.
- `references/shared-contract.md` — compact standalone fallback: write boundary, anchor grammar,
  required profile keys.

Assets:

- `assets/templates/concept.md` — profile frontmatter + `# Overview` / `# Claims` / `# Open questions`
  body; passes this skill's own conformance and claim checks.
- `assets/templates/claim-record.yaml` — a standalone claim record.
- `assets/templates/index.md`, `assets/templates/log.md` — OKF reserved directory-listing and history
  examples. Both are frontmatter-free: v0.2 §8 permits frontmatter only on a bundle-root `index.md`,
  and only `okf_version`.

Scripts (stdlib Python only; run directly — no third-party packages):

- `scripts/new_concept.py --candidate PATH --out knowledge/.../file.md [--at ISO8601]` — scaffold a
  concept from a candidate-topic YAML, carrying each evidence ref into a citation, a `sources` entry,
  and a claim footnote; minting claim ids; and setting `review_status: draft` (derived `status: draft`),
  `generated: {by, at}`, `generated_content: ai-assisted-reviewed`, `okf_version: "0.2"`.
- `scripts/check_claims.py CONCEPT.md` — claim/anchor/profile-key checks; nonzero exit on any violation.
- `scripts/okf_conformance.py knowledge/` — walk the bundle for OKF v0.2 conformance (`--strict`
  promotes v0.2 family warnings to failures).
- `scripts/_okf.py` — shared helper (verbatim copy from the orchestrator);
  `from _okf import load_yaml, dump_yaml, read_frontmatter, valid_anchor, iter_files` plus the v0.2
  helpers `source_id, derive_status, valid_actor, normalize_verified, trust_tier`. Every skill ships an
  identical copy — `source_id` in particular MUST match intake's, or footnote labels stop resolving.
