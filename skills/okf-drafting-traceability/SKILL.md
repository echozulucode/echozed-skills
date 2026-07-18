---
name: okf-drafting-traceability
description: >-
  Convert an accepted candidate topic into a DRAFT Open Knowledge Format (OKF) concept with
  claim-level citations, structured anchors, and cross-domain relationships — OKF v0.1 conformant and
  profile-compliant. Use whenever the user wants to draft an OKF concept, write something up as a
  curated concept with citations, turn an accepted candidate into knowledge, build claim-level
  traceability, or produce an OKF-conformant markdown concept. Phase 6 of the OKF suite: it consumes
  accepted candidates from okf-topic-curation-planner and hands drafts to okf-review-maintenance. It
  enforces one iron rule — no claim without a resolvable anchor — labels every inference beyond a
  direct fact, and never marks a draft approved (approval is a human gate owned by review). It writes
  ONLY into knowledge/ and generated/traceability/, and may reference review interviews but never
  edits them.
---

# OKF Drafting and Traceability

Use this skill to turn an **accepted candidate topic** into a **draft OKF concept**: a Markdown file
with profile frontmatter, a `# Claims` list where every claim carries a resolvable citation anchor, a
`# Open questions` section, and cross-domain relationships. The output is OKF v0.1 conformant *and*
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
can ever be approved. Drafts get `status: draft` or `status: needs_review`. **Never `approved`.**

## Write boundary (obey)

This skill **writes ONLY** into:

- `knowledge/*` — the OKF bundle (concept `.md`, `index.md`, `log.md`).
- `generated/traceability/*` — derived claim→anchor traceability outputs (safe to rebuild).

It **reads** `candidates/*`, `extraction/*`, `analysis/*`, and `reviews/interviews/*`, but it must
**never edit** them. Review may change only a concept's `status` field; it owns approval. If you find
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
| Scaffold concept from candidate (`new_concept.py`) | Write Overview / claim statements from evidence | Approve a concept (`status: approved`) |
| Conformance check (`okf_conformance.py`) | Choose claim granularity, phrase relationships | Resolve a contradiction / dispute |
| Claim/anchor check (`check_claims.py`) | Decide what is a direct fact vs an inference | Designate authority scope |
| Anchor validity (`valid_anchor`) | Draft `derived_from` labels + confidence | Sign off release readiness |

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
frontmatter: `type`, `okf_version: "0.1"`, `profile_version`, `concept_id: concept:<slug>`, `title`,
`description` (one sentence), `status: draft`, `authority_scope` (from the candidate's evidence kind —
code ⇒ `implemented_behavior`, OpenAPI ⇒ `contract`, ADR/rationale ⇒ `rationale`, etc.), `confidence`,
`owners/smes`, `product_scope/version_scope`, `security_classification`, `review_due`, and
`generated_content: ai-assisted-reviewed`. Field names and enums are in
`references/profile-and-frontmatter.md` and `_schemas/okf-profile.schema.json`.

Write the body: `# Overview` (context prose), `# Claims` (each as `- claim:slug — statement`), and
`# Open questions` (carry the candidate's open questions; unresolved questions are why a concept stays a
draft). Cross-link related concepts with normal markdown links using **bundle-absolute** paths
(`/concepts/...`); the surrounding prose asserts the relationship type
(`references/relationships.md`).

### 4. Attach citations (claim_id → source_ref anchor)
For every `claim:` id in the body, add a `citations` entry mapping `claim_id` → `source_ref` (a valid
anchor). For inference claims, also set `derived_from: [<anchors>]`. Populate the cross-domain
traceability arrays — `related_symbols`, `related_operations`, `related_tests`, `related_models` — from
the candidate evidence and analysis maps, so the concept is reachable from code/contract/model views.

### 5. Run conformance + claim checks (deterministic gate)
Both must pass before handoff:

```
python scripts/okf_conformance.py knowledge/            # bundle-level OKF v0.1 conformance
python scripts/check_claims.py knowledge/concepts/<file>.md   # claim/anchor/profile checks
```

`okf_conformance.py` verifies every non-reserved `.md` has parseable frontmatter with a non-empty
`type`, and reports reserved files (`index.md`, `log.md`). `check_claims.py` verifies every `claim:` id
under `# Claims` has a matching citation whose `source_ref` is a valid anchor, that required profile keys
(`type`, `status`, `authority_scope`, `concept_id`) are present, that inference claims are labeled
`derived_from`, and that `status` is not `approved`. Fix every violation until both exit 0.

### 6. Mark draft / needs_review and hand off
Set `status: draft` (or `needs_review` when the concept is ready for a specific SME and has open
questions or a contradiction to resolve). Emit or refresh the traceability output under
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
- **Temptation to approve**: not this skill's call. Downgrade to `draft`/`needs_review` and route to
  review with the specific unresolved question.

## Bundled resources — load on demand

References (read when the workflow points to them; inside a project prefer `_schemas/` + `_conventions/`):

- `references/okf-spec.md` — verified OKF v0.1 facts: `type`, reserved files, frontmatter, concept ID,
  conformance, cross-linking.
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
  examples.

Scripts (stdlib Python only; run directly — no third-party packages):

- `scripts/new_concept.py --candidate PATH --out knowledge/.../file.md` — scaffold a concept from a
  candidate-topic YAML, carrying each evidence ref into a citation, minting claim ids, and setting
  `status: draft`, `generated_content: ai-assisted-reviewed`, `okf_version: "0.1"`.
- `scripts/check_claims.py CONCEPT.md` — claim/anchor/profile-key checks; nonzero exit on any violation.
- `scripts/okf_conformance.py knowledge/` — walk the bundle for OKF v0.1 conformance.
- `scripts/_okf.py` — shared helper (verbatim copy from the orchestrator);
  `from _okf import load_yaml, dump_yaml, read_frontmatter, valid_anchor, iter_files`.
