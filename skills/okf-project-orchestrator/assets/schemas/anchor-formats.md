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
