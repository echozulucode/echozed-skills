# Shared contract (standalone fallback)

This file restates the pieces of the OKF shared contract that intake needs, so the skill works **before
any project has been scaffolded** (early Phase 1) or when a `_conventions/` file is missing. When a
project *has* been scaffolded, its materialized `_schemas/` and `_conventions/` are the source of truth
and win over this file. Keep this in sync with the orchestrator's canonical copies.

## Write boundary

This skill writes **only** into:

- `sources/*` — source manifests, baselines, the unsupported-sources register, access policies.
- `extraction/*` — normalized text, anchors, extraction reports.

Everything else is **read-only** for intake: `project.yaml`, `scope.yaml`, `workflow/*`, `analysis/*`,
`candidates/*`, `knowledge/*`, `reviews/*`, `validation/*`, `generated/*`. This boundary is the
mechanism that keeps *original evidence*, *faithful extraction*, and *curated knowledge* separable and
auditable. Route anything outside the boundary to the owning skill through the orchestrator.

## Directories this skill owns

```text
sources/
├── manifests/              # one manifest per source, pinned by hash/commit
├── baselines/              # baseline manifests per release/tag (orchestrator sets at publish)
├── unsupported-sources.yaml
└── access-policies.yaml
extraction/
├── normalized/             # faithful extracted text, mirrors the source
├── anchors/                # stable anchors per source
└── reports/                # extraction completeness + uncertainty
```

## Anchor grammar (summary)

Full grammar and worked examples in `anchoring.md`. Prefixes and validator regexes:

```
repo     ^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$
spec     ^spec:[A-Za-z0-9._\-]+@[^#]+#.+$
model    ^model:[A-Za-z0-9._\-/]+#[^@]+@.+$
doc      ^doc:[0-9a-fA-F]{8,64}#.+$
diagram  ^diagram:[^#]+#.+$
sme      ^sme:[A-Za-z0-9._\-]+@.+$
```

- `repo:NAME@COMMIT#SYMBOL` or `repo:NAME@COMMIT#path/file.ext:START-END`
- `spec:NAME@VERSION#/paths/~1p~1x/post` or `spec:NAME@VERSION#operationId`
  (JSON Pointer escapes: `/` → `~1`, `~` → `~0`)
- `model:REPO#ELEMENT_ID@MODEL_VERSION`
- `doc:FILEHASH#page=N/heading=...` (PPTX `#slide=N/shape=...`, XLSX `#sheet=NAME/range=A1:B4`)
- `diagram:PATH#node_or_block_id`
- `sme:INTERVIEW_ID@TIMESTAMP`

Always pin the baseline; prefer symbol/element anchors over line spans. `scripts/_okf.py:valid_anchor()`
implements exactly these regexes — use it to check anything you emit.

## Source-manifest fields

One manifest per source in `sources/manifests/`, matching `_schemas/source-manifest.schema.json`.
Required: `source_id`, `source_kind`, `authority_scope`, `status`.

| Field | Meaning |
|---|---|
| `source_id` | e.g. `repo:payments-core` or `doc:<hash>` |
| `source_kind` | `repository`, `document`, `spreadsheet`, `presentation`, `openapi`, `asyncapi`, `sysml`, `diagram`, `sme_interview`, `other` |
| `repo_url` | optional approved location; the inventory helper writes null |
| `default_branch` | default branch (repositories) |
| `baseline_commit` | pinned commit (repositories) |
| `content_hash` | `sha256` (file-based sources) |
| `path` | location in the corpus |
| `owners` | owning team(s) — a judgment call, confirm with the user |
| `authority_scope` | `implemented_behavior`, `contract`, `event_contract`, `intent`, `operations`, `rationale`, `design_authority` |
| `products` | products this source pertains to |
| `contains` | `{ languages: [...], contracts: [...], diagrams: [...] }` |
| `status` | `discovered`, `inventoried`, `extracted`, `unsupported` |

Pin repositories to a `baseline_commit` and files to a `content_hash` — an anchor is only meaningful
against a known baseline. `owners`, `authority_scope`, and `products` are judgment fields: the inventory
script leaves placeholders; you confirm them with the user rather than guessing.

## Status progression for a source

```
discovered  ->  inventoried  ->  extracted
                     |
                     +-------->  unsupported   (no faithful extraction path; register it)
```

`discovered` = found on the walk. `inventoried` = pinned (commit or hash) with a complete manifest.
`extracted` = faithful normalized text + anchors produced, uncertainty recorded. `unsupported` =
registered in `sources/unsupported-sources.yaml` with a reason and manual action.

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
