# Relationships and cross-domain traceability

OKF v0.2 has **no special relationship syntax** — concepts relate through normal Markdown links, and the
*prose around the link* states what the relationship is. The profile adds structured `related_*` arrays
so a concept is also reachable from code, contract, test, and model views. Both mechanisms matter: prose
links tell a human the story; the arrays make the concept machine-navigable.

## Markdown links assert relationships

A link from concept A to concept B is itself the assertion that A and B are related. OKF does not encode
the *type* of the relationship in the link — the surrounding sentence does.

- Use **bundle-absolute** paths (begin with `/`): `[order authorization](/concepts/order-authorization)`.
  Bundle-absolute links survive the bundle being mounted at different roots; relative links are more
  fragile.
- Let the prose carry the relationship type. Write the sentence so the relationship is unambiguous:

  - depends on — "Authorization **depends on** [merchant eligibility](/concepts/merchant-eligibility)."
  - refines / specializes — "This **refines** the general [checkout flow](/concepts/checkout-flow)."
  - supersedes — "This **supersedes** [the legacy sync flow](/concepts/legacy-sync-authorization)."
  - contradicts — "This **contradicts** [the runbook's stated order](/procedures/legacy-runbook); see
    the contradiction record." (Contradictions are also carried in review, not resolved by the link.)
  - implements a contract — "This behavior **implements** [the partner API contract](/concepts/partner-api-orders)."

- Broken links do **not** break OKF conformance (consumers tolerate them). They are a quality signal for
  validation/review, so prefer linking to a concept that already exists; if the target is not yet
  drafted, mention it in `# Open questions` rather than linking to a dead path.

## Populating the `related_*` arrays

These frontmatter arrays are the cross-domain backbone. They hold **anchors** (same grammar as
citations), pointing outward from the concept into the four evidence domains:

| Field | Holds | Typical anchor |
|---|---|---|
| `related_symbols` | code symbols this concept describes or depends on | `repo:NAME@COMMIT#fully.qualified.Symbol` |
| `related_operations` | API/event operations | `spec:NAME@VERSION#/paths/~1p/post` or `#operationId` |
| `related_tests` | tests that exercise the behavior | `repo:NAME@COMMIT#TestClass.testMethod` |
| `related_models` | SysML v2 / architecture elements | `model:REPO#ELEMENT_ID@MODEL_VERSION` |

Rules of thumb:

- **Derive them from the candidate's evidence and the analysis maps.** Every code symbol you cited is a
  `related_symbols` entry; every OpenAPI/AsyncAPI operation is a `related_operations` entry; and so on.
  A citation and a `related_*` entry can (and often do) point at the same anchor — the citation ties an
  anchor to a *claim*, the `related_*` entry ties it to the *concept*.
- **Add tests and models even when no single claim cites them**, if they are part of the concept's
  neighborhood. This is what lets a code-view or model-view tool find the concept from the other side.
- **Keep anchors valid and pinned.** An entry that does not match the anchor grammar is dead weight and
  will not resolve under diff-driven maintenance. Prefer symbol/element anchors over line spans.

## `related_*` versus `sources`

OKF v0.2 added `sources` (§5.1), which also holds anchors. It is not a replacement for the `related_*`
arrays, and the three layers answer different questions:

| Layer | Question it answers | Granularity |
|---|---|---|
| `citations` | what evidence backs *this claim*? | per claim |
| `sources` | what did *this document* derive from? | per document |
| `related_*` | what else in the codebase/contract/model neighborhood is *this concept about*? | per concept, per domain |

`sources` is derived mechanically from `citations` — every distinct anchor, once. `related_*` is a
curation judgement and legitimately includes anchors no claim cites (a test that exercises the behavior,
a model element in the neighborhood). Do not collapse them: dropping `related_*` in favor of `sources`
would silently shrink the reverse index the diff pipeline depends on.

Note also that v0.2 expresses **lineage** through links rather than a dedicated field: when a
`sources[].resource` points at another OKF concept, the derivation edge already exists in the bundle
graph, and a consumer may recurse into that source's own `sources`. There is no external `derived_from`
in the spec — the profile's `citations[].derived_from` is a claim-level inference label, a different
thing entirely.

## Why both mechanisms

Prose links make the knowledge readable and let a reviewer follow intent. The `related_*` arrays make it
**traceable in both directions** — when a symbol, operation, test, or model changes, the diff pipeline
uses these anchors to find every impacted concept and queue exactly those claims for revalidation. A
concept that only has prose links is readable but not maintainable; one that only has arrays is
navigable but tells no story. Populate both.
