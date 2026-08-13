# Shared contract (standalone fallback)

This is the compact fallback copy of the contract this skill obeys. **Inside a scaffolded
knowledge-project, the project's `_schemas/` and `_conventions/` are the source of truth** — read them
first; this file only governs when you are running standalone.

## Write boundary

This skill writes **ONLY** into:

- `analysis/repositories/*` — symbol indexes, dependency maps
- `analysis/interfaces/*` — OpenAPI/AsyncAPI contract maps
- `analysis/models/*` — SysML v2 element references, preserved diagram sources

Read-only for this skill: `knowledge/*`, `reviews/*`, `sources/*`, `extraction/*`, `candidates/*`,
`project.yaml`, `scope.yaml`. Read `sources/manifests/*` to learn pinned baselines; never write there.
Found a problem in a source or extraction? Raise it to the orchestrator; do not patch another skill's
files.

## Anchor grammar

| Prefix | Shape | Notes |
|---|---|---|
| `repo:` | `repo:NAME@COMMIT#fully.qualified.Symbol` or `repo:NAME@COMMIT#path/file.ext:START-END` | `COMMIT` = 7–40 hex |
| `spec:` | `spec:NAME@VERSION#/paths/~1orders~1authorize/post` or `spec:NAME@VERSION#operationId` | version from `info.version` |
| `model:` | `model:REPO#ELEMENT_ID@MODEL_VERSION` | prefer stable element ID |
| `diagram:` | `diagram:PATH#node_or_block_id` | preserve source, not screenshots |

JSON Pointer escaping (spec anchors): `/` → `~1`, `~` → `~0`.

Validator regexes (must match; `scripts/_okf.py::valid_anchor` is the authority):

```
repo     ^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$
spec     ^spec:[A-Za-z0-9._\-]+@[^#]+#.+$
model    ^model:[A-Za-z0-9._\-/]+#[^@]+@.+$
diagram  ^diagram:[^#]+#.+$
```

Stability: prefer symbol/element anchors over line spans (lines drift, symbols/IDs persist). Always pin
the baseline (`@COMMIT` / `@VERSION` / `@MODEL_VERSION`). Do not rewrite existing anchors in place when a
source changes — a changed baseline is a new mapping pass.

## Resolve-or-flag rule

Every reference must either:

1. **Resolve** against a pinned baseline (the symbol/operation/element exists at that pin), **or**
2. be **explicitly flagged** in the artifact's `unresolved` list with the raw target and the reason.

An unresolved edge is an **acceptable, visible** state. A **wrong resolution is not** — a confidently
wrong link corrupts every downstream claim. When in doubt, flag it. Never invent a commit, operationId,
or element ID to make an edge look resolved.

## Native contracts and models

Keep OpenAPI, AsyncAPI, and SysML v2 in their **native** forms and reference them by anchor. Never
dilute a contract or model into prose-only "truth". Preserve diagram source text
(mermaid/plantuml/graphviz/draw.io) — native source or SVG-with-embedded-XML, not screenshots.

## authority_scope stays distinct

- contract operation → the **promise** (`contract` / `event_contract`)
- code symbol → the **implemented** behavior (`implemented`)
- model element → the **design** (`design_authority`)

Link them with edges; never merge them into one claim. Disagreement between promise, implementation, and
design is a finding to route to review, not an error to smooth over.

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
