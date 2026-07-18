# The OKF generation process — Phase 0 to Phase 10

This is the end-to-end process for turning a large body of documents and source code into an approved,
traceable OKF baseline, and for keeping it correct as sources change. Each phase names its objective,
inputs, primary outputs, the skill that owns it, and the **gate** that must pass before exiting. Phases
are resumable: every output is a file, so a rerun re-reads state rather than starting over.

The guiding principle: **preserve evidence → derive extraction → propose candidates → draft reviewed
concepts → validate → publish → maintain by diff.** Never let a later phase reach back and edit an
earlier phase's canonical artifacts; corrections flow forward as new records.

## Phase 0 — Scope & authority

- **Objective**: decide what is in scope and what "authoritative" means for each source kind.
- **Inputs**: stakeholder input, product/release list, SME roster, security constraints.
- **Outputs**: `project.yaml`, `scope.yaml`, the authority matrix (in `project.yaml`), a pilot definition.
- **Owner**: orchestrator + human leads.
- **Gate**: scope and authority explicitly approved by a human. Authority is the single highest-leverage
  decision — source code is authoritative for *implemented behavior only*, not intent/contract/operations.

## Phase 1 — Inventory

- **Objective**: enumerate every in-scope source and pin it so findings cannot drift.
- **Inputs**: repository URLs, file shares, document exports, access rules.
- **Outputs**: source manifests (`sources/manifests/*`), repository baselines (`sources/baselines/*`),
  an `unsupported-sources.yaml` register for formats that cannot be handled yet.
- **Owner**: `okf-corpus-intake` (deterministic discovery + hashing).
- **Gate**: in-scope sources enumerated and pinned to a hash or commit.

## Phase 2 — Extract

- **Objective**: produce faithful normalized text and stable anchors, recording uncertainty honestly.
- **Inputs**: pinned sources from Phase 1.
- **Outputs**: `extraction/normalized/*`, `extraction/anchors/*`, `extraction/reports/*`.
- **Owner**: `okf-corpus-intake`.
- **Gate**: extraction completeness and uncertainty recorded per source (including OCR confidence and
  any lossy conversions). Faithful extraction is not curation — do not summarize here.

## Phase 3 — Map

- **Objective**: build the code/contract/model topology that later phases cite.
- **Inputs**: repo manifests, extracted indices, OpenAPI/AsyncAPI/SysML references.
- **Outputs**: `analysis/repositories/*`, `analysis/interfaces/*`, `analysis/models/*`, architecture notes.
- **Owner**: `okf-repo-model-mapper`.
- **Gate**: core topology documented; every reference resolves against a pinned baseline or is explicitly
  flagged unresolved. Unresolved is an acceptable, visible state — a wrong resolution is not.

## Phase 4 — Discover

- **Objective**: propose candidate topics, duplicate clusters, and contradictions — evidence-led.
- **Inputs**: normalized extraction, repository maps, scope rules.
- **Outputs**: `candidates/topics/*`, `candidates/merges/*`, `analysis/contradictions/*`.
- **Owner**: `okf-topic-curation-planner`.
- **Gate**: candidate set reviewed for the pilot. Candidates are their own artifacts and must exist
  **before** any concept is drafted, so topics can be split/merged/deferred/rejected without touching
  official knowledge.

## Phase 5 — Plan curation

- **Objective**: turn accepted candidates into a work plan.
- **Inputs**: candidate topics, contradictions, scope, SME availability.
- **Outputs**: topic hierarchy, owners, SME batches, `workflow/backlog/*` work items.
- **Owner**: `okf-topic-curation-planner` + orchestrator.
- **Gate**: review plan accepted by leads.

## Phase 6 — Draft

- **Objective**: convert accepted candidates into draft OKF concepts with claim-level traceability.
- **Inputs**: candidate records, evidence refs, the profile schema, relationship targets.
- **Outputs**: draft concepts (`knowledge/*`), claim records, citations, relationship records.
- **Owner**: `okf-drafting-traceability`.
- **Gate**: no unsupported claim in the draft set — every claim carries a resolvable anchor and every
  inference is labeled. Drafts are `status: draft` or `needs_review`, never `approved`.

## Phase 7 — SME review

- **Objective**: validate high-risk claims with the right human and record the outcome.
- **Inputs**: draft concepts, change-impact files, interview history, quality reports.
- **Outputs**: `reviews/interviews/*`, `reviews/review-records/*`, `reviews/corrections/*`, confirmations.
- **Owner**: `okf-review-maintenance` + SMEs.
- **Gate**: high-risk claims resolved or explicitly marked `disputed`. A dispute is a valid end state; a
  silent unresolved claim is not.

## Phase 8 — Validate

- **Objective**: prove the repository meets quality gates before publishing.
- **Inputs**: the drafted/reviewed bundle, schemas, quality gates.
- **Outputs**: `validation/reports/*` (schema results, broken links, stale flags, orphan concepts).
- **Owner**: deterministic validators + orchestrator.
- **Gate**: all gates in `validation/quality-gates.yaml` pass, or failures are triaged into work items.

## Phase 9 — Publish baseline

- **Objective**: cut a reproducible baseline that downstream systems can trust.
- **Inputs**: approved concepts, status ledger, known gaps.
- **Outputs**: approved bundle, `sources/baselines/*` baseline manifest, known-gaps list; derived search
  and graph indexes regenerated under `generated/`.
- **Owner**: orchestrator.
- **Gate**: baseline tagged and reproducible from pinned sources + approved concepts.

## Phase 10 — Maintain

- **Objective**: keep the baseline correct as sources change, without full recuration.
- **Inputs**: new commits/exports, prior baseline, anchors.
- **Outputs**: `generated/change-impact/*`, revalidation work items, updated concepts.
- **Owner**: diff pipeline (`okf-review-maintenance`) + orchestrator.
- **Gate**: impacted items reconciled — either revalidated, corrected, or invalidated. Only impacted
  claims and concepts move; everything else stays put.

## Rerun rules

- Reruns are safe and expected. Deterministic steps (inventory, extraction, mapping, validation, diffing)
  are idempotent given the same pinned inputs.
- A rerun that changes an anchor must produce a correction/impact record, not a silent overwrite — the
  audit trail depends on it.
- When a source changes, recompute only from the changed set forward. `build_queue.py` and the diff
  pipeline exist so you never rebuild the whole corpus to absorb one change.
