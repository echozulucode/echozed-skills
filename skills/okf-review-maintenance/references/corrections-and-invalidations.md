# Corrections and invalidations

These two record types capture the semantics that Git cannot: **why** a claim is now wrong, and **which**
downstream concepts are affected. They are Git-reviewable YAML in `reviews/corrections/` and
`reviews/invalidations/`, one record per file, matching the canonical schemas.

## Why Git history alone is insufficient

Git shows that a file changed and the textual diff of the change. It does **not** tell you:

- **Why** a claim is now false — a refactor that renames a symbol changes the file without changing
  behavior; a one-line change to a default can invert a documented promise. The diff looks similar; the
  semantic impact is opposite.
- **Which** curated concepts/claims depended on the old truth — that mapping lives in citation anchors,
  not in the source repo's history.
- **What** must happen downstream — rebuild the search index? reopen an SME question? notify an owner?

Git also loses the link across **refactors**: move a function to a new file and the old line-span anchor
is gone, but the claim it supported still exists. Correction and invalidation records are keyed to
`concept_id`/`claim_id`, not to file lines, so they survive refactors and remain the durable record of
"this claim's truth changed."

## Correction record (matches `correction.schema.json`)

A **semantic correction** to a specific claim: the statement is now different, but the concept still
belongs in the baseline once updated.

| Field | Meaning |
|---|---|
| `correction_id` | `corr-*` (pattern `^corr-[0-9a-z-]+$`) |
| `applies_to.concept_id` | required; the concept |
| `applies_to.claim_id` | the specific claim |
| `correction_type` | `changed_interface` \| `changed_behavior` \| `changed_procedure` \| `factual_error` \| `scope_change` \| `clarification` |
| `previous_statement` | the claim as it read |
| `new_statement` | what it should say now |
| `reason` | why it changed (e.g. "Interface changed in release 2026.3") |
| `evidence` | anchors supporting the new statement |
| `reviewed_by` | named reviewer (required for high-risk) |
| `recorded_by` | who logged it (may be this skill) |
| `status` | `proposed` \| `approved` \| `rejected` |
| `date` | ISO date |
| `downstream_actions` | list — see below |

A correction does **not** rewrite the concept body. It records the change and drives a reopened drafting
work item; `okf-drafting-traceability` updates the prose and citations. This skill only flips the
concept's `review_status` (and the `status` derived from it). Note the record's own `status`
(`proposed|approved|rejected`) is a different field on a different artifact -- it is record
machinery outside the OKF bundle and keeps its name.

## Invalidation record (matches `invalidation.schema.json`)

Marks a concept/claim as **no longer valid**. Used when content is wrong-and-not-simply-restatable, or
replaced.

| Field | Meaning |
|---|---|
| `invalidation_id` | `inv-*` (pattern `^inv-[0-9a-z-]+$`) |
| `applies_to.concept_id` | required |
| `applies_to.claim_id` | optional |
| `reason` | why it is invalid |
| `superseded_by` | `concept_id` that replaces it, if any |
| `evidence` | anchors |
| `reviewed_by` / `recorded_by` | governance |
| `status` | `proposed` \| `approved` |
| `date` | ISO date |

On approval the concept's `review_status` becomes `invalidated` (or `superseded` when
`superseded_by` is set); either derives OKF v0.2 `status: deprecated`. The content is retained for
audit and filtered from the current baseline -- `deprecated` in v0.2 means exactly that: kept for
links and history, no longer current.

## Retained but filtered — never deleted

Invalidated and superseded content is **retained for audit but filtered from the current baseline and from
retrieval**. The concept file stays on disk with its old statement and evidence intact; derived indexes
(`generated/search/*`, `generated/onboarding/*`) rebuild to exclude it so it is never served as current
truth. Deleting it would destroy the audit trail and the ability to answer "what did we used to believe,
and why did that change?" A `disputed` claim is different again: it may remain *visible* if it carries a
`disputed` marker and a contradiction record, but must never be presented as settled fact.

## Downstream actions

`downstream_actions` on a correction (and the implied actions of an invalidation) tell the orchestrator
what derived work the change requires. First-release vocabulary:

- `rebuild_search_index` — the derived search index must be regenerated so the corrected/filtered claim
  is no longer retrievable in its old form.
- `revalidate_onboarding_module: <module>` — an onboarding page built from this concept must be rebuilt.
- `notify_owner: <team>` — the owning team is told a claim they depend on changed.
- (change-impact adds: `regenerate_contract_map`, `reopen_sme_question_set`, `block_publish_until_review`.)

These are advisory to the orchestrator, which owns invoking the derived builders — this skill records the
actions but does not run the rebuilds itself (they live outside its write boundary).
