# Change-impact — diff-driven maintenance

When a source changes, do **not** recurate everything. Compute what actually changed, resolve it through
anchors to the exact impacted claims, rank a review plan, and gate it on a human. Only the impacted claims
move; the rest of the baseline stays `published`. This keeps revalidation targeted and auditable.

## The pipeline (deterministic → AI → human)

1. **Diff (deterministic).** `git diff --name-only OLD NEW` (run via subprocess in the source checkout)
   yields the changed files between two pinned baselines. File hashing/diffing is objective — no AI here.
   If git is unavailable, accept a `--changed-files` list and proceed identically from there.
2. **Resolve via anchors (deterministic).** For each curated concept in `knowledge/**/*.md`, read its
   frontmatter `citations[].source_ref` and `related_*` anchors. Any anchor of the form `repo:NAME@…#…`
   whose path/symbol corresponds to a changed file is a hit. Collect `impacted_claims` (by `claim_id`) and
   `impacted_concepts` (by `concept_id`). This mapping is exactly what Git history cannot give you: the
   link from a changed file back to the curated claims that depended on it.
3. **Emit the record (deterministic).** Write `generated/change-impact/<id>.yaml` matching
   `change-impact.schema.json`: `change_set_id`, `changed_sources` (anchors like `repo:partner-api@2fa113b`),
   `impacted_claims`, `impacted_concepts`, `impact_reason`, `recommended_actions`, `priority`.
4. **Narrate + rank (AI, advisory).** Explain *why* each claim is impacted — e.g.
   `operation_response_changed` when an endpoint went sync → async — and order the plan by risk. A
   contract/behavior change on a high-authority claim ranks high; a comment-only or whitespace diff may
   impact nothing. AI output here is a candidate for review, never an approval.
5. **Route + gate (human).** For each impacted claim: flip `published → revalidation_required` (only the
   impacted claims — the rest of the concept stays `published`), open an SME packet, and where a real
   semantic change occurred, draft the correction record. On high priority, `block_publish_until_review`.

## What each step may write

Only `generated/change-impact/*` (the record), concept `review_status`/`status` fields (the
targeted flip; `status` follows `review_status` under the documented mapping), and
`reviews/*` (the packets/corrections it spawns). The pipeline never edits `sources/*`, `extraction/*`, or
concept body prose — a changed source is a new pinned baseline, not an in-place edit to evidence.

## Work-type split (the through-line)

| Work type | Deterministic first | AI second | Human final |
|---|---|---|---|
| File discovery and hashing | Yes | No | No |
| Parsing and schema validation | Yes | No | No |
| Symbol extraction and dependency indexing | Yes | Limited | No |
| Anchor resolution (changed file → claim) | Yes | No | No |
| Topic proposal and duplicate detection | Partial | Yes | Yes |
| Drafting / rewriting concept prose | No | Yes | Yes |
| Contradiction explanation | Partial | Yes | Yes |
| SME interview question generation | No | Yes | Yes |
| Impact narration and review ranking | No | Yes | Advisory |
| Approval, invalidation, release readiness | No | Advisory only | Yes |

Prefer the deterministic column whenever a result is objectively computable. The scripts do the mapping;
a named human does the deciding.

## `impact_reason` and `recommended_actions` vocabulary

- `impact_reason`: `operation_response_changed`, `symbol_signature_changed`, `symbol_removed`,
  `behavior_changed`, `procedure_changed`, `contract_field_changed`, `comment_or_docs_only` (→ often no
  impact).
- `recommended_actions`: `regenerate_contract_map`, `reopen_sme_question_set`, `block_publish_until_review`,
  `draft_correction`, `open_review_packet`, `notify_owner`.

## Priority

`high` — contract/behavior change on an approved, high-authority claim, or anything a partner relies on;
`medium` — implementation change with unclear semantic effect; `low` — cosmetic/comment-only. Priority
drives ordering and whether publish is blocked, but a human still confirms the gate.

## Failure modes and recovery

Repeated unanswered packets, unresolved contradictions, and stale approvals are the signals to escalate:
split the concept, preserve the `disputed` state, and block publish rather than let an unreconciled claim
ship. Recovery from a lost/corrupt change-impact record is cheap — it is derived; rerun `diff_pipeline.py`
against the same two baselines to regenerate it.
