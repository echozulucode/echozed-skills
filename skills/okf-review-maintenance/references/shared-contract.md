# Shared contract (standalone fallback)

Inside a scaffolded knowledge project, read `_schemas/` and `_conventions/` as the source of truth. This
file is the compact fallback for when this skill runs standalone. If the two disagree, the project wins.

## Write boundary

This skill (`okf-review-maintenance`) writes **only**:

- `reviews/*` — SME packets, review records, corrections, invalidations.
- concept **`status` fields** in `knowledge/**.md` frontmatter — the single state token, not the body.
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

- High-risk claims require a named `reviewed_by`; no `verified → approved` without it.
- Invalidated/superseded content is **retained for audit but filtered** from the current baseline and
  retrieval — never served as current truth, never deleted.
- Deterministic (diff, discovery, anchor resolution) first; AI (narration, question generation,
  contradiction explanation) second; human (approval, invalidation, dispute resolution, release
  readiness) final.
