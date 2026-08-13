# Anchor grammar (canonical)

Anchors give every claim a stable, resolvable pointer into evidence. They are the backbone of
traceability and of diff-driven maintenance. This file is copied into each project's `_conventions/` so
all skills resolve and emit anchors the same way. The regexes below are what the validators use; keep
emitted anchors matching them.

## Prefixes

| Prefix | Meaning | Shape |
|---|---|---|
| `repo:` | code at a pinned commit | `repo:NAME@COMMIT#SYMBOL` or `repo:NAME@COMMIT#path/file.ext:START-END` |
| `spec:` | OpenAPI/AsyncAPI operation | `spec:NAME@VERSION#POINTER_OR_ID` |
| `model:` | SysML v2 element | `model:REPO#ELEMENT_ID@MODEL_VERSION` |
| `doc:` | Word/PDF/PPT/Excel | `doc:FILEHASH#LOCATION` |
| `diagram:` | text diagram source | `diagram:PATH#NODE_OR_BLOCK_ID` |
| `sme:` | SME statement | `sme:INTERVIEW_ID@TIMESTAMP` |

## Reference regexes (used by validators)

```
repo     ^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$
spec     ^spec:[A-Za-z0-9._\-]+@[^#]+#.+$
model    ^model:[A-Za-z0-9._\-/]+#[^@]+@.+$
doc      ^doc:[0-9a-fA-F]{8,64}#.+$
diagram  ^diagram:[^#]+#.+$
sme      ^sme:[A-Za-z0-9._\-]+@.+$
```

Any anchor that does not match one of these is invalid; a claim citing an invalid anchor cannot pass
`check_claims.py`.

## JSON Pointer escaping (OpenAPI/AsyncAPI)

Path segments escape `/` as `~1` and `~` as `~0`. So the operation `POST /orders/authorize` becomes
`spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post`. An `operationId` may be used instead:
`spec:partner-api@2026-06-01#authorizeOrder`.

## Stability guidance

- Prefer symbol/element anchors over line spans — lines drift under refactors, symbols are more stable.
- Always pin: `@COMMIT` for code, `@VERSION` for specs, `@MODEL_VERSION` for models, content hash for docs.
- When a source changes, do not rewrite existing anchors in place. The diff pipeline maps old anchors to
  impacted claims and emits a change-impact record; corrections then update citations deliberately.

## Deriving a `sources[].id` from an anchor (OKF v0.2 §5.1)

v0.2 records document-level provenance in a frontmatter `sources` list and attributes an individual
claim with a **markdown footnote whose label is a `sources[].id`**. That id is derived from the anchor,
never invented, so the same anchor always yields the same label:

> Strip the scheme (`doc:`, `repo:`, `spec:`, `model:`, `diagram:`, `sme:`), lowercase, collapse every
> run of non-alphanumeric characters to a single `-`, and trim leading/trailing `-`.

```
doc:d37824a1d6e8e8af#gltf-meshes                    ->  d37824a1d6e8e8af-gltf-meshes
repo:payments-core@9d0132f#com.acme.auth.Authorize  ->  payments-core-9d0132f-com-acme-auth-authorize
spec:partner-api@2026-06-01#/paths/~1orders/post    ->  partner-api-2026-06-01-paths-1orders-post
```

Two rules that matter:

- **Keep the full hash, never a prefix.** Truncating to 8 characters would let two distinct documents
  collide on one id and silently merge their provenance.
- **The result must be alphanumeric-and-hyphen only**, because it is also a markdown footnote label.

The canonical implementation is `_okf.source_id()`, shipped identically in every skill. Intake and
drafting MUST agree on it — if they drift, footnote labels stop resolving to their `sources` entries and
per-claim attribution breaks with no error at the OKF level.

Labels are keyed rather than positional (`sources[0]`) on purpose: agents constantly rewrite these
documents, and a positional index misattributes silently the moment the list is reordered.
