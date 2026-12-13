---
name: okf-review-maintenance
description: >-
  Run SME review and diff-driven maintenance for a curated, traceable Open Knowledge Format (OKF)
  knowledge base: assemble evidence-led review packets, record decisions, and keep revalidation
  targeted so only impacted claims move. Use whenever the user wants to prepare an SME review packet,
  record this correction or invalidation, ask what in the base is affected by this change, revalidate
  after this commit, or run a freshness / review-due sweep. Trigger on: an endpoint or symbol changed
  and you need the impacted concepts/claims, a source or contract change event, a draft awaiting SME
  sign-off, a stale review_due date, or a contradiction needing a ruling. Phase 7 and Phase 10 of the
  OKF suite; consumes drafts from okf-drafting-traceability, reports change-impact to
  okf-project-orchestrator. Writes ONLY into reviews/*, concept review_status/status/verified fields, and
  generated/change-impact/* — never evidence, extraction, or concept prose.
---

## Version routing (read before writing)

Apply the project-local review contract for legacy projects. For a 0.3 bundle, derive trust only from current events, at or after generated.at when it exists; preserve older verification history. Do not use legacy review write helpers or publication gates on 0.3. Use the orchestrator's references/okf-v03-pilot.md for the draft-only boundary; approval remains blocked until compatible claim and ledger gates exist.

# OKF Review & Maintenance

Use this skill to move drafted knowledge past a **human gate** and to keep an approved baseline honest as
its sources change. Two jobs: **(A) SME review** — turn a claim plus its evidence into a focused packet, a
reviewer decision, and (when the world moved) a correction or invalidation record; **(B) maintenance** —
take a diff between two baselines, resolve it through anchors to the exact impacted claims, and produce a
ranked, human-gated review plan. Both jobs exist because **Git history shows *that* a file changed, not
*why* a claim is now wrong or *which* concepts are invalid.** That "why" and "which" live in explicit,
Git-reviewable records that survive refactors and drive downstream rebuilds and retrieval filters.

**Why packets and records beat conversation.** A vague "does this still look right?" chat produces no
artifact, no anchor, no owner, and nothing a validator or a future diff can reconcile against. An
evidence-led packet forces exactly one question per claim against the specific evidence, and its answer
becomes a typed record. That is the difference between "an AI said so" and "a named human owns this."

## OKF v0.2: this skill owns `verified`

Since OKF v0.2 a review decision is not only a record in `reviews/` — it also writes a machine-readable
confirmation event onto the concept:

```yaml
verified:                                  # append, never overwrite; a bare mapping = a one-element list
  - { by: human:jane.doe, at: "2026-08-20T09:00:00Z" }
review_status: reviewed                    # profile governance token (was `status` in profile 1.0.0)
status: stable                             # OKF v0.2 5.4, DERIVED from review_status
```

Three things to get right:

1. **The `human:` prefix is load-bearing.** Consumers derive a trust tier from `verified` alone: no key
   ⇒ *unverified*, non-`human:` actors only ⇒ *machine-confirmed*, at least one `human:<id>` ⇒
   *human-reviewed*. A reviewer recorded as `jane.doe` silently downgrades a human sign-off.
2. **Never write `verified` without a review record.** The event and the typed record are two halves of
   one act. An event with nothing behind it fabricates human sign-off — the exact failure the trust
   tiers exist to prevent.
3. **`status` is derived, never hand-set.** `draft`/`needs_review`/`disputed` → `draft`;
   `reviewed`/`approved` → `stable`; `superseded`/`invalidated` → `deprecated`.

Beware the word collision: `review_status: verified` is a *position in the workflow*, while `verified:`
in frontmatter is the *list of confirmation events*. Different things; see `_conventions/state-model.md`.

## Write boundary (do not cross)

This skill writes **only**:

- `reviews/*` — SME packets, review records, correction records, invalidation records.
- concept **`review_status`, `status`, and `verified` fields** in `knowledge/**.md` frontmatter — the
  state tokens and the confirmation events, never the body prose. `review_status` is the governance
  token; OKF v0.2 `status` (`draft`/`stable`/`deprecated`) is derived from it; `verified` is an
  append-only list of `{by, at}` and this skill is the only one permitted to write it.
- `generated/change-impact/*` — computed impact records (derived; safe to delete and rebuild).

It must **not** edit intake baselines (`sources/*`), `extraction/*`, `analysis/*`, `candidates/*`, or any
concept **body** — claims, overview, citations. A correction records that a claim is now wrong; it does
**not** rewrite the concept. Rewriting is `okf-drafting-traceability`'s job, reopened via a work item.
When a change needs new prose or new citations, route it back through the orchestrator, don't patch here.

## Defer to the project when scaffolded

Inside a scaffolded knowledge project, the materialized `_schemas/` and `_conventions/` are the **source
of truth** — read the correction/invalidation/change-impact schemas and the anchor grammar from there.
This skill's `references/` are a standalone fallback for when you are not inside a project. If the two ever
disagree, the project's `_schemas/` win.

## Deterministic → AI → human (never collapse the order)

| Deterministic first (script) | AI second (advisory) | Human final (owns it) |
|---|---|---|
| `git diff --name-only` between baselines | Narrate impact: why each claim is affected | Approve a correction / invalidation |
| Discover changed files, resolve anchors | Generate the ONE focused SME question per claim | Resolve a dispute / contradiction |
| Map `repo:NAME@…` citations to claims/concepts | Explain a contradiction (usually authority mismatch) | Designate the named reviewer |
| Freshness sweep against `review_due` | Rank the review plan by risk | Release readiness / unblock publish |
| Schema-validate every emitted record | Draft the correction record text | Sign a high-risk claim |

Deterministic results are facts. AI results are **candidates for review, never approvals**. A high-risk
claim REQUIRES a named reviewer recorded in the review/correction record — no `verified → approved`
transition without it (see the state model). The scripts do the mapping; a person does the deciding.

## Retention and filtering (invalidated ≠ deleted)

Invalidated and superseded content is **retained for audit but filtered from the current baseline and from
retrieval** — it is never served as current truth. An invalidation record marks the concept/claim and
(optionally) names the `superseded_by` replacement; the concept's `review_status` flips to `invalidated` or
`superseded`, and derived search/onboarding indexes rebuild to exclude it. The evidence and the old
statement stay on disk so the audit trail is complete. Never delete an invalidated concept to "clean up."

---

## Workflow A — SME review

Run when a draft reaches `awaiting_review`, when a review is due, or when a contradiction needs a ruling.

1. **Select the claims.** Read the concept with `read_frontmatter`; take its `citations` (each `claim_id`
   + `source_ref`) and any `related_*` anchors. For a targeted review, take the claim list from a
   change-impact record instead.
2. **Assemble the packet (deterministic + AI).** `python scripts/sme_packet.py --concept <path>` emits an
   `sme-packet.md`: per claim it pulls the citation(s), any contradiction ref, and scaffolds ONE focused
   question and the desired output. Fill the question from the first-release question set in
   `references/sme-review.md` (service ownership; API behavior → `validated` / `partially_validated` /
   `drift_detected`; troubleshooting sequence; architecture relation → intent vs accidental coupling;
   version applicability). One claim, one question, one decidable output — never a broad "review this."
3. **Capture the decision (human).** The named SME answers. Record it in a `review-record.yaml`
   (`assets/templates/`). High-risk claims MUST carry a named `reviewed_by`; an SME-only high-risk fact
   with no corroborating evidence stays `needs_evidence_followup`, not `approved`.
4. **Record the outcome.**
   - *Confirmed* → note the review record, append `verified: {by: human:<id>, at: <ISO 8601>}` to the
     concept, and advance `review_status` `needs_review → reviewed` with the derived `status: stable`
     (then a
     human approval advances `verified → approved`).
   - *Wrong-now* → write a **correction** record (`correction.yaml`) with `previous_statement`,
     `new_statement`, `reason`, `evidence`, `reviewed_by`, `downstream_actions`. Reopen drafting to update
     the prose — the correction does not rewrite it.
   - *No-longer-valid* → write an **invalidation** record (`invalidation.yaml`); set `review_status` to
     `invalidated` (or `superseded` with `superseded_by`). Content is retained but filtered.
   - *Contradicted* → keep the claim visible only with a `disputed` marker + contradiction record; route
     the "which governs release X?" question to the SME rather than picking a winner.
5. **Update status + hand back.** Change only the `review_status` token, the `status` derived from it,
   and the appended `verified` event. Report the new records and any reopened
   work items to `okf-project-orchestrator`. Record fields and downstream actions:
   `references/corrections-and-invalidations.md`.

---

## Workflow B — diff-driven maintenance

Run on a changed-source event ("`partner-api`'s authorize endpoint changed in commit `2fa113b`") or a
publish-time freshness sweep. Never recurate everything — move only what the diff impacts.

1. **Compute the diff (deterministic).**
   `python scripts/diff_pipeline.py --repo NAME --old SHA --new SHA --knowledge <knowledge/dir> --repo-path <checkout>`.
   It runs `git diff --name-only OLD NEW` via subprocess, collects changed files, then scans
   `knowledge/**/*.md` frontmatter `citations` + `related_*` anchors for any `repo:NAME@…` that references
   a changed file/path. If git is unavailable, pass `--changed-files a.py,b.java` to degrade gracefully.
2. **Emit the impact record.** The script writes a `change-impact.yaml` (matches
   `change-impact.schema.json`): `changed_sources`, `impacted_claims`, `impacted_concepts`,
   `impact_reason`, `recommended_actions`, `priority`. This is the deterministic map from files → claims.
3. **Narrate and rank (AI, advisory).** Explain *why* each claim is impacted (e.g.
   `operation_response_changed`: sync → async) and rank the plan by risk. High-risk contract/behavior
   changes go first; a comment-only diff may impact nothing.
4. **Route (human gate).** For each impacted claim: flip `published → revalidation_required` (only the
   impacted claims move; the rest of the concept stays `published`), open a review packet (Workflow A),
   and — where the diff is a real semantic change — draft the correction record for a reviewer to approve.
   `block_publish_until_review` on high priority.
5. **Freshness sweep.** `python scripts/freshness_scan.py --knowledge <dir> --today YYYY-MM-DD` flags every
   concept whose `review_due` is in the past. Stale concepts become review packets, not silent truth.

Full detail, the diff→anchor→claim resolution, and the work-type table: `references/change-impact.md`.

---

## Getting started

- **A packet before Thursday's review:** run `sme_packet.py --concept <path>`, fill the questions from the
  question set, hand to the SME.
- **"What's affected by commit X?":** run `diff_pipeline.py`, read the emitted `change-impact.yaml`, then
  open packets only for the impacted claims.
- **A correction/invalidation:** copy the matching template, fill it to the schema, set `status: proposed`,
  and route to a named reviewer — approval is a human act.

## Scripts (stdlib Python, run directly — no third-party packages)

- `scripts/diff_pipeline.py --repo NAME --old SHA --new SHA --knowledge DIR [--repo-path DIR] [--changed-files a,b] [--out FILE]`
  — diff → anchor resolution → `change-impact.yaml`.
- `scripts/sme_packet.py --concept PATH [--out FILE]` — concept → evidence-led `sme-packet.md`.
- `scripts/freshness_scan.py --knowledge DIR [--today YYYY-MM-DD]` — list concepts past `review_due`.
- `scripts/_okf.py` — shared helper (`load_yaml`, `dump_yaml`, `read_frontmatter`, `valid_anchor`,
  `iter_files`); verbatim copy of the orchestrator's, kept in sync across the suite.

## Bundled resources — load on demand

References (read when the workflow points to them):

- `references/sme-review.md` — evidence-led packet structure and the first-release SME question set.
- `references/corrections-and-invalidations.md` — record models, downstream actions, why Git alone is
  insufficient, and how invalidated content is retained-but-filtered.
- `references/change-impact.md` — diff-driven maintenance in detail + the deterministic/AI/human table.
- `references/shared-contract.md` — compact standalone fallback: write boundary, anchor grammar, fields.

Assets (templates — fill to the schema, one record per file):

- `assets/templates/sme-packet.md` — packet scaffold (claim + evidence + contradiction + question + output).
- `assets/templates/review-record.yaml` — a decision.
- `assets/templates/correction.yaml` — matches `correction.schema.json` (`corr-*`).
- `assets/templates/invalidation.yaml` — matches `invalidation.schema.json` (`inv-*`).
- `assets/templates/change-impact.yaml` — matches `change-impact.schema.json`.
