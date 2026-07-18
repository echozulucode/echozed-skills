# Shared contract — standalone fallback

This is a compact restatement of the parts of the OKF suite contract that this skill needs, so it works
**before any project is scaffolded**. When a project *does* exist, its materialized `_schemas/` and
`_conventions/` are the source of truth and win over anything here.

## Write boundary

This skill writes **only**:

- `candidates/topics/` — candidate topic records.
- `candidates/merges/` — duplicate-cluster records.
- `candidates/rejects/` — out-of-scope / rejected candidates.
- `workflow/backlog/` — work items and the review plan.

Everything else is **read-only**, and approved `knowledge/*` is strictly off-limits. This is what keeps
*original evidence*, *faithful extraction*, *candidate proposals*, and *curated knowledge* separable and
auditable. Read from `extraction/*` and `analysis/*` (upstream), `scope.yaml` (classification), and the
project's `_schemas/`/`_conventions/`; hand off outside your boundary through the orchestrator.

## Anchor grammar (evidence refs)

Every evidence ref must match one of these, or a downstream validator rejects any claim citing it.
`valid_anchor()` in `scripts/_okf.py` enforces the regexes.

| Prefix | Shape | For |
|---|---|---|
| `repo:` | `repo:NAME@COMMIT#Symbol` or `repo:NAME@COMMIT#path/file.ext:START-END` | code at a pinned commit |
| `spec:` | `spec:NAME@VERSION#POINTER_OR_ID` | OpenAPI/AsyncAPI operation |
| `model:` | `model:REPO#ELEMENT_ID@MODEL_VERSION` | SysML v2 element |
| `doc:` | `doc:FILEHASH#LOCATION` | Word/PDF/PPT/Excel |
| `diagram:` | `diagram:PATH#NODE_OR_BLOCK_ID` | text diagram source |
| `sme:` | `sme:INTERVIEW_ID@TIMESTAMP` | SME statement |

OpenAPI/AsyncAPI JSON Pointers escape `/` as `~1` and `~` as `~0`; e.g. `POST /orders/authorize` →
`spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post`, or use an `operationId`:
`spec:partner-api@2026-06-01#authorizeOrder`. Prefer symbol/element anchors over line spans — lines drift
under refactors, symbols do not.

## Candidate topic fields (from candidate-topic.schema.json)

Required: `candidate_id`, `proposed_title`, `proposed_type`, `evidence` (≥1), `status`.

| Field | Notes |
|---|---|
| `candidate_id` | `cand:slug` — pattern `^cand:[a-z0-9][a-z0-9-]*$`. |
| `proposed_title` | non-empty. |
| `proposed_type` | e.g. `concept`, `procedure`, `troubleshooting`, `decision`, `reference`. |
| `summary` | one to three sentences. |
| `evidence[]` | each `{kind, ref}`; `kind` ∈ code_symbol, openapi_operation, asyncapi_operation, sysml_element, document, diagram, sme_statement; `ref` a valid anchor. |
| `confidence` | `low` / `medium` / `high`. |
| `importance` | `low` / `medium` / `high`. |
| `risks[]` | free-text risk tags. |
| `contradictions[]` | each `{ref}` pointing at a contradiction record. |
| `open_questions[]` | free-text. |
| `proposed_owner` | team accountable. |
| `proposed_sme` | individual who can confirm high-risk/contradicted claims. |
| `scope_class` | `in_scope` / `out_of_scope` / `deferred`. |
| `status` | `candidate` / `awaiting_sme` / `accepted_for_drafting` / `duplicate` / `out_of_scope` / `rejected`. Only a human sets `accepted_for_drafting`. |

## Candidate lifecycle (state model, condensed)

`extracted → candidate` requires a candidate record with evidence refs. From `candidate` a topic may go to
`drafting` (human/planner accepts), `duplicate` (needs a duplicate-cluster record naming the canonical
candidate), or `out_of_scope` (needs a scope decision recorded in `workflow/decisions.md`). Never
hand-edit a candidate into a state that skips its required artifact.

## Deterministic vs AI vs human

Lexical dedup and linting are **deterministic** (scripts). Topic proposal, scope/type classification, and
contradiction explanation are **AI proposals**, always human-triaged. Accepting a candidate, approving a
merge, resolving a contradiction, and designating authority are **human** decisions.
