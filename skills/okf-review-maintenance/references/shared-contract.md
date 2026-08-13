# Shared contract (standalone fallback)

Inside a scaffolded knowledge project, read `_schemas/` and `_conventions/` as the source of truth. This
file is the compact fallback for when this skill runs standalone. If the two disagree, the project wins.

## Write boundary

This skill (`okf-review-maintenance`) writes **only**:

- `reviews/*` — SME packets, review records, corrections, invalidations.
- concept **`review_status` / `status` / `verified` fields** in `knowledge/**.md` frontmatter --
  the state tokens and the confirmation events, never the body. `review_status` is the governance
  token; `status` (OKF v0.2 draft|stable|deprecated) is DERIVED from it and must be written to
  match; `verified` is an append-only list of `{by, at}` and this is the ONLY skill that writes it.
- `generated/change-impact/*` — derived impact records.

It must **not** edit `sources/*`, `extraction/*`, `analysis/*`, `candidates/*`, or any concept **body**
(claims, prose, citations). Rewriting prose is `okf-drafting-traceability`'s job, reopened via a work item.

## Anchor grammar

Every claim cites a stable, resolvable anchor. Emitted anchors must match these regexes (from the shared
`_okf.py` / `_conventions/anchor-formats.md`):

| Prefix | Shape | Regex |
|---|---|---|
| `repo:` | `repo:NAME@COMMIT#SYMBOL` or `…#path/file.ext:START-END` | `^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$` |
| `spec:` | `spec:NAME@VERSION#POINTER_OR_ID` | `^spec:[A-Za-z0-9._\-]+@[^#]+#.+$` |
| `model:` | `model:REPO#ELEMENT_ID@MODEL_VERSION` | `^model:[A-Za-z0-9._\-/]+#[^@]+@.+$` |
| `doc:` | `doc:FILEHASH#LOCATION` | `^doc:[0-9a-fA-F]{8,64}#.+$` |
| `diagram:` | `diagram:PATH#NODE_OR_BLOCK_ID` | `^diagram:[^#]+#.+$` |
| `sme:` | `sme:INTERVIEW_ID@TIMESTAMP` | `^sme:[A-Za-z0-9._\-]+@.+$` |

OpenAPI JSON Pointers escape `/` as `~1`: `POST /orders/authorize` →
`spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post`. Prefer symbol/element anchors over line
spans (lines drift under refactors). Do not rewrite existing anchors in place when a source changes — the
diff pipeline maps old anchors to impacted claims and a correction updates citations deliberately.

## Record fields (summary)

**Correction** (`corr-*`): `correction_id`, `applies_to{concept_id, claim_id}`, `correction_type`
(`changed_interface|changed_behavior|changed_procedure|factual_error|scope_change|clarification`),
`previous_statement`, `new_statement`, `reason`, `evidence[]`, `reviewed_by`, `recorded_by`,
`status` (`proposed|approved|rejected`), `date`, `downstream_actions[]`.

**Invalidation** (`inv-*`): `invalidation_id`, `applies_to{concept_id, claim_id}`, `reason`,
`superseded_by`, `evidence[]`, `reviewed_by`, `recorded_by`, `status` (`proposed|approved`), `date`.

**Change-impact**: `change_set_id`, `changed_sources[]`, `impacted_claims[]`, `impacted_concepts[]`,
`impact_reason[]`, `recommended_actions[]`, `priority` (`low|medium|high`).

## Named-reviewer and filtering rules

- High-risk claims require a named `reviewed_by`; no `verified -> approved` without it, and the
  concept must carry a matching `verified: {by: human:<id>, at: ...}` event. The actor prefix is
  load-bearing: `human:` is what makes the derived trust tier `human-reviewed` (v0.2 5.3).
- Invalidated/superseded content is **retained for audit but filtered** from the current baseline and
  retrieval — never served as current truth, never deleted.
- Deterministic (diff, discovery, anchor resolution) first; AI (narration, question generation,
  contradiction explanation) second; human (approval, invalidation, dispute resolution, release
  readiness) final.

## OKF v0.2 field contract (profile 2.0.0)

The suite targets **OKF v0.2**. Four rules every skill shares, repeated here so this file stands alone:

1. **`status` is derived; `review_status` is authoritative.** v0.2 5.4 claims `status` for a three-value
   lifecycle (`draft`/`stable`/`deprecated`), so the profile's seven-value governance vocabulary moved to
   `review_status`. Mapping: `draft`,`needs_review`,`disputed` -> `draft`; `reviewed`,`approved` ->
   `stable`; `superseded`,`invalidated` -> `deprecated`.
   **Scope limit:** this rename applies *only to OKF concept frontmatter*. The `status` field on source
   manifests, candidate topics, workflow ledger items, and correction/invalidation records is unrelated
   project machinery outside the bundle and keeps its name. Do not "fix" those.
2. **`generated: {by, at}` replaces `timestamp`;** `verified: [{by, at}]` records confirmation and is
   written only by `okf-review-maintenance`. A bare `verified` mapping reads as a one-element list.
3. **Actors** (`generated.by`, `verified[].by`) are `human:<id>`, `process:<id>`, or
   `<producer>/<version>`. Trust tiering keys off the literal `human:` prefix (v0.2 5.3):
   no `verified` ⇒ *unverified*, non-`human:` only ⇒ *machine-confirmed*, any `human:` ⇒
   *human-reviewed*. `sources[].author` additionally accepts `team:`/`org:`/`publisher:`.
4. **`sources` is derived from `citations`** — one entry per distinct anchor, id from
   `_okf.source_id()` (strip scheme, lowercase, collapse non-alphanumeric runs to `-`, full hash never a
   prefix). That id is the markdown footnote label attributing the claim, so intake and drafting must
   derive it identically.

Also: `stale_after` (absolute `YYYY-MM-DD`, stale *on* the date) is the v0.2 name for `review_due`; only
a bundle-root `index.md` may carry frontmatter, and only `okf_version: "0.2"`.
