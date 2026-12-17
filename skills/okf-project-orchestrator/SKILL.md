---
name: okf-project-orchestrator
description: >-
  Plan, scaffold, and govern a curated, traceable Open Knowledge Format (OKF) knowledge base built
  from a large heterogeneous corpus (code repos, Word/PDF/PowerPoint/Excel docs, OpenAPI/AsyncAPI
  contracts, SysML v2 models, diagrams). Use this FIRST whenever the user wants to turn a big body of
  documents and source code into reusable, cited, reviewable engineering knowledge for AI agents and
  onboarding — even if they don't say "OKF". Trigger on: "build a knowledge base from these
  documents", "set up an OKF project", define scope and authority, plan the next curation batch,
  "what's the project status", a phase transition, a validator failure,
  or a changed-source event. This is the hub coordinating the five specialized OKF skills (intake,
  repo/model mapper, topic planner, drafting, review): it owns project state, the shared profile and
  schemas, the phase workflow, and the write boundaries between evidence, candidates, and knowledge.
  It scaffolds and routes work; it never drafts concept prose itself.
---

## Version routing (read before writing)

The existing workflow below is the explicit 0.2 / Profile 2.0 route. For a new opt-in 0.3 draft-only bundle, read [the versioned pilot](references/okf-v03-pilot.md). Do not run the existing scaffold, an externally supplied 0.2 publication adapter, or the 0.2 profile against a 0.3 project. Do not infer a migration from an absent version. Coordinate the 0.3 draft with the drafting skill; this pilot checks pinned local text spans only. Keep 0.3 approval and publication blocked.

For compatibility, migration, or release preparation, use [the migration and release runbook](references/okf-compatibility-release.md). The orchestrator is the day-to-day maintainer within the approved scope. It prepares migration receipts and release candidates, but cannot choose its own release authority or infer a human approval.

# OKF Project Orchestrator

Use this skill to run the program that turns an unstructured corpus into an **approved, traceable OKF
baseline** — and to keep it healthy as sources change. The orchestrator is the **hub**: it defines the
shared contract every other skill obeys, tracks state, and decides what happens next. It deliberately
does **not** extract documents, map code, invent topics, or write concept prose — those belong to the
specialized skills so each can be permissioned, tested, and trusted separately.

**Why a hub-and-artifacts design.** A single "summarize everything" pass cannot be audited, resumed, or
corrected. This program instead preserves evidence first, derives normalized extraction second, proposes
candidate topics third, and only then drafts reviewed OKF concepts with claim-level citations. Skills
coordinate through **explicit Git-reviewable files**, not hidden shared state — so any phase is
resumable, any artifact is reviewable in a diff, and no AI synthesis becomes "truth" without passing a
human gate. Keep canonical artifacts portable; treat databases, search, and graph indexes as **derived**.

## The three separations (never collapse them)

1. **Original evidence** — sources preserved at a pinned commit/hash. Never edited to "fix" knowledge.
2. **Faithful normalized extraction** — text + anchors that mirror the source, with uncertainty recorded.
3. **Curated reusable knowledge** — reviewed OKF concepts that *cite* evidence, never replace it.

Candidate topics sit between extraction and curated knowledge as their own artifacts, so the team can
split, merge, defer, or reject them without editing "official" knowledge prematurely.

## Where this skill fits in the suite

| Phase work | Skill that owns it | Writes into |
|---|---|---|
| Scope, state, routing, validation, publishing | **okf-project-orchestrator** (this) | `project.yaml`, `scope.yaml`, `workflow/*`, `generated/dashboards/*` |
| Discovery, faithful extraction, anchors | `okf-corpus-intake` | `sources/*`, `extraction/*` |
| Code / contract / model topology | `okf-repo-model-mapper` | `analysis/*` |
| Candidate topics, dedup, contradictions, batches | `okf-topic-curation-planner` | `candidates/*`, `workflow/backlog/*` |
| Draft OKF concepts + claims + citations | `okf-drafting-traceability` | `knowledge/*`, `generated/traceability/*` |
| SME review, corrections, invalidations, change-impact | `okf-review-maintenance` | `reviews/*`, concept `status` fields |

This skill reads everything and writes only workflow/dashboard artifacts. It must **not** edit
`knowledge/*` concept content, `extraction/*` sources, or review records directly — that is how write
boundaries stay auditable. When it needs concept prose, a map, or a review, it routes to the owning skill.

## Deterministic vs AI vs human — the through-line of the whole program

| Do it with a script (deterministic) | Do it with AI reasoning | Reserve for a human |
|---|---|---|
| Discovery, hashing, manifests | Topic proposal, contradiction explanation | Authority designation |
| Parsing, schema/state validation | Draft prose, relationship suggestions | Dispute resolution |
| Symbol/dependency indexing, git diff | SME question generation | Approval, invalidation |
| Anchor resolution, link/orphan checks | Impact narration | Release readiness |

Prefer the deterministic column whenever a result is objectively computable. AI outputs are candidates
for review, never approvals. Encode this split in every handoff you plan.

## Workflow: Phase 0 to Phase 10

Run these in order; each has an explicit exit gate. Do not skip ahead — early phases are cheap and
prevent expensive rework. Full detail (inputs, outputs, gates, reruns) is in
`references/process-and-phases.md`; read it before planning a phase you have not run before.

0. **Scope & authority** — define products, versions, SMEs, and the authority matrix. Scaffold the
   project. Gate: scope + authority approved.
1. **Inventory** — enumerate and pin in-scope sources (→ intake). Gate: sources pinned.
2. **Extract** — faithful normalized text + anchors + uncertainty (→ intake). Gate: extraction recorded.
3. **Map** — code/contract/model topology (→ mapper). Gate: core topology documented.
4. **Discover** — candidate topics, duplicates, contradictions (→ planner). Gate: candidate set reviewed.
5. **Plan curation** — hierarchy, owners, SME batches (→ planner + this). Gate: review plan accepted.
6. **Draft** — OKF concepts with claims + citations (→ drafting). Gate: no unsupported claims in drafts.
7. **SME review** — packets, decisions, corrections (→ review). Gate: high-risk claims resolved/disputed.
8. **Validate** — schema, links, staleness, orphans (validators + this). Gate: validation gates pass.
9. **Publish baseline** — approved bundle, status ledger, known gaps (this). Gate: baseline tagged/reproducible.
10. **Maintain** — diff-driven revalidation of impacted claims (→ review). Gate: impacted items reconciled.

## State model (four levels)

Track state at **source**, **candidate topic**, **concept**, and **claim** — no finer at first release
(noise) and no coarser (traceability breaks). Legal transitions and the full state diagram live in
`references/state-model.md`. Enforce them with `scripts/validate_state.py`; never hand-edit a concept
into `approved` without the review record the transition requires.

## Getting started on a new project

1. **Confirm scope with the user**: which products, which repositories, which releases, who the SMEs
   are, and what "authoritative" means for each source kind. Capture answers into `project.yaml` and
   `scope.yaml` from `assets/templates/`.
2. **Scaffold** the repository:
   `python scripts/scaffold_project.py --target <path-to-knowledge-project>`.
   This materializes the directory layout, copies the canonical schemas into `_schemas/`, and copies the
   shared conventions into `_conventions/`. Those materialized copies are the **source of truth** the
   specialized skills read — so all six skills stay consistent even when installed separately.
3. **Set the authority matrix** using `references/authority-model.md`. Source code at a pinned commit is
   authoritative only for *implemented behavior*, not intent, contracts, or operations. Getting this
   wrong is the program's biggest risk, so make it explicit and reviewed before any drafting.
4. **Initialize** `workflow/status.yaml` and hand Phase 1 to `okf-corpus-intake`.

## Ongoing coordination

- **Plan the next batch**: read manifests + `workflow/status.yaml`, then
  `python scripts/build_queue.py` to derive work items grouped by owning skill and phase.
- **Report status**: `python scripts/status_report.py` rolls counts by state into
  `generated/dashboards/status.md` and surfaces stalled reviews, failed gates, and freshness debt.
- **On a changed-source event**: do not recurate everything. Route to `okf-review-maintenance` for a
  diff-driven change-impact report, then queue only the impacted claims/concepts for revalidation.
- **On a validator failure**: block publish, open a work item naming the exact failing artifact/field,
  and route to the owning skill — never patch another skill's artifacts from here.

## Pilot guidance

Keep the first pass narrow enough to finish but broad enough to exercise the hard parts: one subsystem
across **3–5 repositories**, a mixed corpus (docs + one diagram format + one contract), **25–75 candidate
topics → 15–40 reviewed concepts**, one lead SME + one backup, and at least one each of: a contradiction,
a correction, a source-code change, and an incremental revalidation. Success = ≥90% of approved claims
traced to anchors, zero unsupported approved claims in an audit sample, one change propagated end-to-end.

## Bundled resources — load on demand

References (read when planning the relevant phase):

- `references/process-and-phases.md` — Phase 0–10 with inputs, outputs, gates, and rerun rules.
- `references/state-model.md` — the four-level state model, legal transitions, and the state diagram.
- `references/authority-model.md` — the multidimensional source-authority matrix and status tags.
- `references/repository-layout.md` — the `knowledge-project/` tree and per-skill write boundaries.
- `references/okf-profile.md` — the organizational profile (2.0.0) over OKF v0.2: fields, the
  `status`/`review_status` split, the actor convention, Attested Computation, and anchor strategy.

Assets:

- `assets/schemas/*` — canonical schemas (profile, manifests, candidates, corrections, impact, gates)
  copied into each project's `_schemas/` by the scaffold script. This is the contract the suite shares.
- `assets/templates/*` — starter `project.yaml`, `scope.yaml`, `status.yaml`, `decisions.md`.

Scripts (stdlib Python, run directly — no third-party packages required):

- `scripts/scaffold_project.py --target DIR` — materialize layout + `_schemas/` + `_conventions/`.
- `scripts/status_report.py [--project DIR]` — roll up state counts + risks into a dashboard.
- `scripts/build_queue.py [--project DIR]` — derive the next work items from manifests + status.
- `scripts/validate_state.py [--project DIR]` — check state transitions are legal and gated artifacts exist.
