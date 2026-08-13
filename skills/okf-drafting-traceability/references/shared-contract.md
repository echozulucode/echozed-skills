# Shared contract (standalone fallback)

A compact restatement of the suite contract this skill must obey. Inside a scaffolded knowledge project,
`_schemas/` and `_conventions/` are the source of truth and override this file; this exists so the skill
still functions standalone.

## Write boundary

This skill **writes ONLY**:

- `knowledge/*` — the OKF bundle (concept `.md` files, `index.md`, `log.md`).
- `generated/traceability/*` — derived claim→anchor traceability (rebuildable).

It **reads** `candidates/*`, `extraction/*`, `analysis/*`, and `reviews/interviews/*`, and **must not
edit** any of them. Review may change only a concept's `review_status`/`status` pair and its `verified`
field, and owns the `approved` gate.

## Anchor grammar

Every citation `source_ref` and every `related_*` entry must be a valid anchor.

| Prefix | Meaning | Shape |
|---|---|---|
| `repo:` | code at a pinned commit | `repo:NAME@COMMIT#Symbol` or `repo:NAME@COMMIT#path/file.ext:START-END` |
| `spec:` | OpenAPI/AsyncAPI operation | `spec:NAME@VERSION#POINTER_OR_ID` |
| `model:` | SysML v2 element | `model:REPO#ELEMENT_ID@MODEL_VERSION` |
| `doc:` | Word/PDF/PPT/Excel | `doc:FILEHASH#LOCATION` |
| `diagram:` | text diagram source | `diagram:PATH#NODE_OR_BLOCK_ID` |
| `sme:` | SME statement | `sme:INTERVIEW_ID@TIMESTAMP` |

Validator regexes (mirrored by `_okf.valid_anchor`):

```
repo     ^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$
spec     ^spec:[A-Za-z0-9._\-]+@[^#]+#.+$
model    ^model:[A-Za-z0-9._\-/]+#[^@]+@.+$
doc      ^doc:[0-9a-fA-F]{8,64}#.+$
diagram  ^diagram:[^#]+#.+$
sme      ^sme:[A-Za-z0-9._\-]+@.+$
```

JSON Pointer escaping (OpenAPI/AsyncAPI): `/` → `~1`, `~` → `~0`. So `POST /orders/authorize` becomes
`spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post`. An `operationId` may be used instead:
`spec:partner-api@2026-06-01#authorizeOrder`.

## OKF v0.2 field contract (profile 2.0.0)

Targets **OKF v0.2**. Four rules the whole suite shares:

1. **`status` is derived, `review_status` is authoritative.** v0.2 §5.4 claims `status` for a
   three-value lifecycle (`draft`/`stable`/`deprecated`); the profile's seven-value governance
   vocabulary moved to `review_status`. Mapping: `draft`,`needs_review`,`disputed` → `draft`;
   `reviewed`,`approved` → `stable`; `superseded`,`invalidated` → `deprecated`. This rename applies
   **only to OKF concept frontmatter** — ledger items, candidate topics, and source manifests keep
   their own `status`.
2. **`generated: {by, at}` replaces `timestamp`**, and `verified: [{by, at}]` records confirmation.
   Only review writes `verified`.
3. **Actors** (`generated.by`, `verified[].by`, `sources[].author`) are `human:<id>`, `process:<id>`,
   or `<producer>/<version>`. Trust tiering keys off the literal `human:` prefix.
4. **`sources` is derived from `citations`** — one entry per distinct anchor, id from `source_id()`,
   and that id is the markdown footnote label attributing the claim.

### Source-id derivation (identical in every skill — `_okf.source_id`)

Strip the scheme, lowercase, collapse non-alphanumeric runs to `-`, trim. Full hash, never a prefix.

```
doc:d37824a1d6e8e8af#gltf-meshes  ->  d37824a1d6e8e8af-gltf-meshes
```

## Required profile keys (checked by `check_claims.py`)

A conformant draft concept must carry at least:

- `type` — non-empty (OKF-required, and the only OKF-required key).
- `review_status` — `draft` or `needs_review` (never `approved` from this skill), with `status`
  agreeing under the mapping above.
- `authority_scope` — one of the profile enum values.
- `concept_id` — `concept:[a-z0-9][a-z0-9-]*`.
- `generated` — `{by, at}` with `by` a valid actor.

Plus, for traceability: every `claim:` under `# Claims` has a `citations` entry with a valid
`source_ref`, a `sources` entry for that anchor, and a footnote carrying its id; every inference claim
carries `derived_from`.

## The iron rule

**No claim without a resolvable anchor**, and every inference beyond a direct fact is labeled
(`derived_from` + `confidence` + supporting citations). Drafts are `review_status: draft`/`needs_review`
(derived `status: draft`); approval is a human gate owned by review. A draft carries no `verified` key,
which puts it at the **unverified** trust tier (v0.2 §5.3) — exactly right until a human signs off.
