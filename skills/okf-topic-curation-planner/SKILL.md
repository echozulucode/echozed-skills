---
name: okf-topic-curation-planner
description: >-
  Phase 4-5 of the OKF knowledge suite: turn faithful extraction plus repository/contract/model maps
  into a reviewed set of candidate topics and a curation plan. Use whenever the user wants to propose
  candidate topics, find duplicate or overlapping content, detect contradictions across sources, plan
  curation batches or SME assignments, or build the topic hierarchy. Trigger: "propose candidate
  topics for partner-api onboarding", "find duplicate candidates", "where does the runbook contradict
  the code", "plan the review batches", "build the topic hierarchy". Proposes
  topics with a HYBRID evidence-led method (repository decomposition, interface extraction, recurring
  entities, procedure cues, cross-source contradiction) - not pure summarization, topic-modeling, or
  ontology extraction. Candidate topics are their OWN artifacts existing BEFORE any concept is drafted,
  so they split, merge, defer, or reject without editing knowledge. Writes ONLY into candidates/ and
  workflow/backlog/; feeds okf-drafting-traceability.
---

## Version routing

This task writes candidate topics outside the portable bundle. Preserve pinned evidence and accepted-for-drafting state; route a 0.3 draft to the orchestrator's explicit pilot, not the legacy concept generator.

# OKF Topic and Curation Planner

Use this skill to turn honest evidence into a **reviewed set of candidate topics and an accepted
curation plan** — the bridge between extracted/mapped evidence and drafted OKF concepts. This is
Phases 4-5 of the OKF suite: discover candidate topics, dedup them, detect contradictions, build a
topic hierarchy, and plan review batches (owners, SMEs, work items).

**The one principle that governs everything here: candidate topics are their OWN artifacts, and they
exist BEFORE any concept is drafted.** A candidate is a *proposal* — "here is a unit of knowledge we
might write, here is the evidence for it, here is who should own it." Because it is a standalone file
and not yet part of `knowledge/`, the team can split it, merge it, defer it, reject it, or escalate it
**without editing official knowledge**. That is the whole point: no AI-proposed topic becomes "truth"
by accident, and no premature summary contaminates the OKF bundle. You produce proposals and a plan;
drafting happens later, in `okf-drafting-traceability`, against candidates a human accepted.

## Write boundary (hard)

This skill writes **only** into `candidates/*` (topics, merges, rejects) and `workflow/backlog/*` (work
items). Everything else — `knowledge/*`, `extraction/*`, `analysis/*`, `sources/*`, `reviews/*`,
`validation/*`, `generated/*`, `project.yaml`, `scope.yaml`, `workflow/status.yaml` — is **read-only**
for you. In particular you **must not touch approved `knowledge/*`**: a curation planner that could edit
the bundle would let an unreviewed proposal masquerade as approved knowledge, destroying the separation
between *evidence*, *candidates*, and *curated knowledge*. When you need something outside your boundary,
hand off to the owning skill through the orchestrator; never reach across.

## Defer to the project when one exists

When you run inside a scaffolded knowledge-project, the materialized `_schemas/` and `_conventions/`
directories are the **source of truth** — read the candidate-topic schema, anchor grammar, authority
matrix, and state model from there, because the orchestrator copied the canonical versions in and they
may be newer than this skill's bundle. This skill's own `references/` are the **standalone fallback**:
use them when no project has been scaffolded yet, or when a convention file is missing. If the two ever
disagree, the project's `_schemas/` and `_conventions/` win.

## Deterministic vs AI vs human — know which hat you are wearing

Only some of this work is objectively computable. Do that with the scripts so it is byte-identical on a
rerun; reserve your own reasoning for genuine judgment, and label it; and leave the authority calls to a
human. Never let an AI proposal cross a gate that belongs to a person.

| Do with a script (deterministic) | Do with AI judgment (a proposal, human-triaged) | Reserve for a human |
|---|---|---|
| Lexical dedup: word-shingle Jaccard over title+summary+evidence | Propose a candidate topic and its scope/type | Accept a candidate for drafting |
| Emit duplicate clusters above a threshold | Explain *why* two sources contradict | Resolve "which governs release X?" |
| Lint candidates for valid anchors, status, owner, scope | Assign proposed owner/SME, importance, risks | Approve a merge or a rejection |
| Count candidates by scope/status for the plan | Classify a claim's content-class for review load | Designate authority for a source |

The rule: lexical duplicate detection is deterministic (run `cluster_candidates.py`); topic proposal and
contradiction explanation are AI reasoning that a human triages; acceptance, merges, and authority calls
are human decisions. An AI-proposed cluster is a *suggestion to a reviewer*, never an automatic merge.

## Why hybrid, evidence-led discovery

Do **not** discover topics by any single pure method. Local document-by-document summarization is too
narrow — it re-emits each file and misses the cross-repository concept. Corpus-wide topic modeling is too
abstract — it yields fuzzy clusters no SME can own or cite. Ontology/term extraction overfits the
vocabulary that happens to appear and mistakes wording for structure. The strongest first-release method
combines five evidence signals so a topic is grounded in real anchors, not vibes. Full method and the
rationale for beating each pure approach: `references/discovery-method.md`.

## Workflow: gather evidence to emit candidates and work items

Run these in order. Early steps are cheap and prevent expensive rework; do not propose topics before you
have gathered the evidence maps, and do not plan batches before contradictions are surfaced.

### 1. Gather evidence
Read the upstream artifacts that ground every proposal: `extraction/normalized/` + `extraction/anchors/`
(from `okf-corpus-intake`) and `analysis/repositories/`, `analysis/interfaces/`, `analysis/models/`,
`analysis/terminology/`, `analysis/contradictions/` (from `okf-repo-model-mapper`). Also read `scope.yaml`
so out-of-scope material is classified, not silently proposed. If the maps are missing, the corpus is not
ready for Phase 4 — route back through the orchestrator rather than inventing structure.

### 2. Run the five discovery signals
Propose candidate topics using all five signals together (detail in `references/discovery-method.md`):
(1) **repository/component decomposition** — services, modules, packages become candidate scopes;
(2) **interface/contract extraction** — OpenAPI/AsyncAPI operations and SysML ports become contract
topics; (3) **recurring entities and relationships** — terms/entities that recur across sources become
concept topics; (4) **procedure and troubleshooting cues** — runbooks, sequences, and "how to" material
become procedure/troubleshooting topics; (5) **cross-source contradiction detection** — see step 4. Each
candidate MUST carry at least one evidence ref with a valid anchor (`repo:`, `spec:`, `model:`, `doc:`,
`diagram:`, `sme:`) — a topic with no resolvable evidence is not a candidate, it is a guess. Write each
into `candidates/topics/` using `assets/templates/candidate-topic.yaml`.

### 3. Deduplicate (deterministic first, human-triaged)
The same concept surfaces from many sources; do not inflate it into ten topics. Run
`python scripts/cluster_candidates.py --dir <project>/candidates/topics --out <project>/candidates/merges
--threshold 0.5` to compute word-shingle Jaccard similarity over title+summary+evidence refs and emit a
duplicate-cluster record for each group above the threshold. These clusters are **suggestions**: a human
(or you, then a human) picks the canonical candidate and marks the rest `duplicate` with a
duplicate-cluster ref — the script never merges automatically. Shape:
`assets/templates/duplicate-cluster.yaml`.

### 4. Detect contradictions across sources
Surface where two sources disagree, and record the disagreement as its own artifact. The critical insight
(from `references/contradictions.md`): a contradiction is often **not an error but an AUTHORITY MISMATCH**
— the contract promises one thing (intent) and the code does another (implemented behavior). Record
**both** scopes with their anchors and route the "which governs release X?" question to SME review; never
auto-pick a winner. Write a contradiction record (`assets/templates/contradiction.yaml`), reference it
from each affected candidate's `contradictions[]`, and flag those candidates so drafting knows they are
blocked until the mismatch is triaged.

### 5. Classify scope and content-class
For each candidate set `scope_class` (`in_scope`, `out_of_scope`, `deferred`) against `scope.yaml`; put
`out_of_scope` and `deferred` reasoning where a human can see it (out-of-scope candidates move to
`candidates/rejects/` with a decision the orchestrator records in `workflow/decisions.md`). Then tag the
**content-class** of what the topic will assert — direct fact / derived synthesis / SME-confirmed / open
question / unsupported hypothesis / contradicted — so the plan can flag what will need heavy review
(`references/review-planning.md`). A candidate that is mostly derived synthesis or contradicted is a
review-heavy item; say so now, not at drafting time.

### 6. Build the topic hierarchy
Organize accepted candidates into a hierarchy that maps onto the OKF bundle's shape (concepts,
procedures, troubleshooting, decisions, references) without drafting anything. The hierarchy is a
planning view over candidate IDs — parent/child and related links — not new knowledge files. Keep it in
the review plan, not in `knowledge/`.

### 7. Plan review batches and emit work items
Group candidates into review batches by owning team, subsystem, and SME, sized so a reviewer can finish a
batch (detail and batching heuristics in `references/review-planning.md`). Assign a `proposed_owner` and,
where a high-risk or contradicted claim is involved, a `proposed_sme`. Emit a review plan
(`assets/templates/review-plan.yaml`) and one work item per batch into `workflow/backlog/`, each naming
the candidates, the owner/SME, the content-class flags, and any blocking contradictions.

### 8. Lint before hand-off
Run `python scripts/candidate_lint.py --dir <project>/candidates/topics` to verify every candidate has at
least one evidence ref with a **valid** anchor, a `status`, a `proposed_owner`, and a `scope_class`. Fix
violations before hand-off — a candidate that fails the lint is not ready to be accepted for drafting.

## Hand-off

When Phases 4-5 are done — candidates proposed and linted, duplicates clustered, contradictions recorded,
scope and content-class classified, hierarchy built, review batches planned — the candidate set is ready:

- **`okf-drafting-traceability`** reads accepted candidates (`status: accepted_for_drafting`) from
  `candidates/topics/` and turns each into a draft OKF concept with claim-level citations. Only a human
  moves a candidate to `accepted_for_drafting`; you propose, you do not accept.
- The **orchestrator** reads your `workflow/backlog/*` to schedule review and records scope/merge/reject
  decisions in `workflow/decisions.md`.

Signal completion through the orchestrator's `workflow/status.yaml` (the orchestrator writes it; you do
not). Your deliverable is a reviewed set of proposals and a plan — not concepts, and not approvals.

## Bundled resources — load on demand

References (read when the workflow points to them):

- `references/discovery-method.md` — the five discovery signals with examples, and why the hybrid method
  beats pure summarization (too narrow), corpus topic-modeling (too abstract), and ontology extraction
  (overfits terms).
- `references/contradictions.md` — the contradiction record model, cross-source detection, and the
  authority-mismatch insight (contract-promise vs implemented-behavior) that routes to review, not
  auto-resolution.
- `references/review-planning.md` — batching, owners, SME assignment, work-item shape, and the six
  content-classes that flag review-heavy items.
- `references/shared-contract.md` — compact standalone restatement of the write boundary, anchor grammar,
  and candidate fields, so the skill works before any project is scaffolded.

Assets (templates you fill in and write into the project):

- `assets/templates/candidate-topic.yaml` — one candidate topic (schema field names).
- `assets/templates/duplicate-cluster.yaml` — a cluster of duplicate/overlapping candidates.
- `assets/templates/contradiction.yaml` — a cross-source contradiction record with both scopes.
- `assets/templates/review-plan.yaml` — the topic hierarchy + review batches + SME assignments.

Scripts (stdlib Python, run directly — no third-party packages required):

- `scripts/cluster_candidates.py --dir DIR --out DIR [--threshold 0.5]` — word-shingle Jaccard dedup over
  `candidates/topics/*.y*ml`; emits duplicate-cluster records above the threshold.
- `scripts/candidate_lint.py --dir DIR` — verify each candidate has a valid-anchor evidence ref, a status,
  a proposed_owner, and a scope_class; nonzero exit on any violation.
- `scripts/_okf.py` — shared helper (YAML/anchor/frontmatter), copied verbatim from the orchestrator so
  handling is identical across the suite.
