# Anchoring: per-source-class formats with worked examples

Anchors give every future claim a stable, resolvable pointer into evidence. They are the backbone of
traceability and of diff-driven maintenance. This skill *emits* anchors during Phase 2 so the drafting
skill can *cite* them later. Emit anchors that match the canonical grammar exactly — a downstream
validator rejects any claim that cites a malformed anchor, and `scripts/_okf.py:valid_anchor()` is the
same check.

When a project is scaffolded, the canonical grammar lives in `_conventions/anchor-formats.md` and wins
over this file. This file is the standalone fallback and the worked-example companion.

## The grammar (canonical)

| Prefix | Meaning | Shape |
|---|---|---|
| `repo:` | code at a pinned commit | `repo:NAME@COMMIT#SYMBOL` or `repo:NAME@COMMIT#path/file.ext:START-END` |
| `spec:` | OpenAPI / AsyncAPI operation | `spec:NAME@VERSION#POINTER_OR_ID` |
| `model:` | SysML v2 element | `model:REPO#ELEMENT_ID@MODEL_VERSION` |
| `doc:` | Word / PDF / PPTX / XLSX | `doc:FILEHASH#LOCATION` |
| `diagram:` | text diagram source | `diagram:PATH#NODE_OR_BLOCK_ID` |
| `sme:` | SME statement | `sme:INTERVIEW_ID@TIMESTAMP` |

Validator regexes (keep every emitted anchor matching one):

```
repo     ^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$
spec     ^spec:[A-Za-z0-9._\-]+@[^#]+#.+$
model    ^model:[A-Za-z0-9._\-/]+#[^@]+@.+$
doc      ^doc:[0-9a-fA-F]{8,64}#.+$
diagram  ^diagram:[^#]+#.+$
sme      ^sme:[A-Za-z0-9._\-]+@.+$
```

**Two stability rules that apply to every class:**

1. **Always pin the baseline** — `@COMMIT` for code, `@VERSION` for specs, `@MODEL_VERSION` for models,
   the content hash for docs. An anchor without a pin is meaningless the moment the source changes.
2. **Prefer symbol/element anchors over line/character spans** — symbols survive refactors, lines drift.
   Keep a line-span fallback only for cases where no stable symbol exists.

## Code — `repo:`

Preferred is a fully-qualified symbol; fall back to a file path + line span when no symbol exists.

```
repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
repo:payments-core@9d0132f#src/auth/authorize.py:42-88          # line-span fallback
```

`COMMIT` is the pinned `baseline_commit` from the manifest (7-40 hex chars). Intake does not parse
symbols itself — that is the mapper's job — but when you already know a symbol (e.g. from a heading in a
code doc), emit the symbol form.

## OpenAPI — `spec:`

Anchor by JSON Pointer into the spec, or by `operationId`. **JSON Pointer escaping:** in a path segment,
`/` becomes `~1` and `~` becomes `~0`. So `POST /orders/authorize`:

```
spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post      # JSON Pointer
spec:partner-api@2026-06-01#authorizeOrder                       # operationId (preferred when stable)
```

`VERSION` is the spec version (`info.version`, a date tag, or the pinned file hash if unversioned).

## AsyncAPI — `spec:`

Same `spec:` prefix; anchor by channel / message / operation id, or JSON Pointer into the AsyncAPI
document.

```
spec:orders-events@1.4.0#orderAuthorized                         # operation/message id
spec:orders-events@1.4.0#/channels/orders~1authorized/subscribe  # JSON Pointer (note ~1 escape)
```

## SysML v2 — `model:`

Anchor by stable element ID, pinned to a model version. Fall back to name + package path when no ID is
available.

```
model:systems-repo#7f2a-authorize-order-usage@2026.2
model:systems-repo/Payments/Auth#AuthorizeOrder@2026.2           # name + package path fallback
```

Note the regex allows `/` in the repo/path segment before `#`, and requires `@MODEL_VERSION` after the
element ID.

## Word / PDF — `doc:`

`FILEHASH` is the `sha256` (8-64 hex) from the manifest's `content_hash` — the same hash that pins the
file. Locate by page + heading, or page + paragraph index; fall back to page only.

```
doc:3f9a1c8b7e2d#page=12/heading=Authorization%20sequence
doc:3f9a1c8b7e2d#page=12/para=4                                  # paragraph-index fallback
doc:3f9a1c8b7e2d#page=12                                         # page-only fallback
```

`scripts/make_anchors.py` emits the heading and paragraph-index forms for `.md`/`.txt` automatically
(it uses the file hash as `FILEHASH`).

## PowerPoint — `doc:`

Locate by slide number + shape (or note) identifier; fall back to slide only.

```
doc:a1b2c3d4e5f6#slide=7/shape=title
doc:a1b2c3d4e5f6#slide=7/shape=5                                 # shape index
doc:a1b2c3d4e5f6#slide=7                                         # slide-only fallback
```

## Excel — `doc:`

Locate by sheet + range (or named range); fall back to sheet only.

```
doc:9988aabbccdd#sheet=Pricing/range=A1:D20
doc:9988aabbccdd#sheet=Pricing/range=TaxTable                    # named range
doc:9988aabbccdd#sheet=Pricing                                   # sheet-only fallback
```

`scripts/make_anchors.py` emits `sheet=.../range=...` anchors for `.csv` (single implicit sheet named
after the file, one range covering the populated rows/columns).

## Diagrams — `diagram:`

**Preserve the textual source; never reduce a diagram to a screenshot.** Anchor by the source file path
plus the node/block/element id inside it. Fall back to a rendered-image hash only when no text source
exists.

```
diagram:checkout-sequence.mmd#authorize_call                     # Mermaid node id
diagram:deploy.puml#component_gateway                            # PlantUML element
diagram:deps.dot#node_auth_service                               # Graphviz DOT node
diagram:arch.drawio#element-8fa2                                 # draw.io embedded-XML element id
```

For draw.io, prefer the embedded-XML element id from the native file; fall back to file + page/layer
name if the file is export-only.

## SME statements — `sme:`

Anchor by interview id + timestamp (plus reviewer in the record). Intake rarely creates these — SME
interviews belong to the review skill — but if a corpus already contains transcripts, register them.

```
sme:INT-2026-07-14-jane@00:14:32
```

## Where anchors are written

Write per-source anchor lists into `extraction/anchors/`, one file per source, named to match the
normalized extraction. Each entry pairs an anchor string with the location it points to (heading text,
page, cell range) so a human can confirm it resolves. Do not embed anchors in `knowledge/*` — that is
the drafting skill's boundary.

## Anchors become OKF v0.2 `sources` entries

Since OKF v0.2, an anchor has a second life downstream. Drafting records document-level provenance in a
frontmatter `sources` list (v0.2 5.1) and attributes an individual claim with a **markdown footnote
whose label is a `sources[].id`**. That id is *derived from the anchor*, never invented:

> Strip the scheme (`doc:`, `repo:`, `spec:`, `model:`, `diagram:`, `sme:`), lowercase, collapse every
> run of non-alphanumeric characters to a single `-`, trim leading/trailing `-`.

```
doc:d37824a1d6e8e8af#gltf-meshes                    ->  d37824a1d6e8e8af-gltf-meshes
repo:payments-core@9d0132f#com.acme.auth.Authorize  ->  payments-core-9d0132f-com-acme-auth-authorize
```

The canonical implementation is `_okf.source_id()`, shipped identically in every skill. **Intake and
drafting must agree on it.** If the two implementations drift, footnote labels stop resolving to their
`sources` entries and per-claim attribution breaks silently -- there is no OKF-level error for a
dangling footnote.

Two consequences for how you write anchors here:

- **Keep the full hash, never a prefix.** Truncating to 8 characters lets two distinct documents collide
  on one id and silently merge their provenance.
- **Derived ids must be alphanumeric-and-hyphen only**, because they are markdown footnote labels. Any
  anchor that matches the grammar in `_okf.valid_anchor` already satisfies this after derivation, which
  is one more reason not to invent anchor shapes outside it.

## Credibility signals intake supplies

v0.2 5.1 lets each `sources` entry carry objective, per-source **credibility signals** so a consumer can
judge how much to trust a concept by judging what it was extracted from. OKF deliberately records the
signals rather than a score -- a score is subjective, unportable across consumers, and goes stale.

Intake is where two of the three come from, because they are properties of the source, not of the
concept:

| Signal | Where intake gets it | Note |
|---|---|---|
| `author` | source manifest `owners`, or the publisher for third-party material | Actor form: `human:`, `process:`, `team:`, `org:`, `publisher:` |
| `last_modified` | file mtime, commit date, or the publisher's stated release date (`YYYY-MM-DD`) | Distinct from `generated.at`, which is when the *concept* was written |
| `usage_count` | usually unavailable for a static corpus | Omit rather than guess. It is a coarse liveness signal, not a ranking |

Record these on the source manifest so drafting can lift them into `sources` entries without inventing
anything. An absent signal is honest; a fabricated one poisons the trust model.
