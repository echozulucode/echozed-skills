# State model — four levels

Track state at exactly four levels. Finer granularity produces noise at first release; coarser breaks
traceability and revalidation. The four levels are independent state machines that reference each other:

- **source** — a pinned repository/document/model in the corpus.
- **candidate topic** — a proposed unit of knowledge, before any concept exists.
- **concept** — a curated OKF document (`knowledge/**.md`).
- **claim** — an individually cited assertion inside a concept.

The **ledger** (`workflow/status.yaml`) carries the states below on its items, and
`scripts/validate_state.py` enforces the legal transitions; do not hand-edit an artifact into a state
that skips a required gate.

## Three vocabularies, deliberately distinct

Since OKF v0.2 this needs saying explicitly, because the names overlap and the overlap has caused real
confusion:

| Where | Field | Vocabulary | Purpose |
|---|---|---|---|
| `workflow/status.yaml` items | `status` | the full lifecycle below (`discovered` … `published`, `superseded`, `invalidated`) | the workflow state machine, spanning all four levels |
| concept frontmatter | `review_status` | `draft`, `needs_review`, `reviewed`, `approved`, `disputed`, `superseded`, `invalidated` | the concept-document projection of that machine |
| concept frontmatter | `status` | `draft`, `stable`, `deprecated` | **OKF v0.2 §5.4**, derived from `review_status`, never hand-set |

The ledger vocabulary is broader on purpose: it also covers source and candidate states that no concept
document can be in (`discovered`, `inventoried`, `extracted`, `duplicate`, `out_of_scope`), plus
`published`, which is a property of a tagged baseline rather than of the document.

**Projection, ledger → `review_status` → `status`:**

| Ledger state | `review_status` | derived `status` |
|---|---|---|
| `drafting` | `draft` | `draft` |
| `awaiting_review` | `needs_review` | `draft` |
| `disputed` | `disputed` | `draft` |
| `revalidation_required` | `needs_review` | `draft` |
| `verified` | `reviewed` | `stable` |
| `approved` | `approved` | `stable` |
| `published` | `approved` | `stable` |
| `superseded` | `superseded` | `deprecated` |
| `invalidated` | `invalidated` | `deprecated` |

Some projects record the projected value directly on ledger concept items (`needs_review` rather than
`awaiting_review`). That is acceptable as long as it is consistent and the validator compares like with
like — but pick one and keep the ledger and the frontmatter in agreement, because the repository
validator cross-checks them.

## `review_status: verified` is not the `verified` frontmatter field

Two different things that happen to share a word, and conflating them corrupts the audit trail:

- **`verified` (a state)** — a position in the workflow, between `awaiting_review` and `approved`.
- **`verified` (an OKF v0.2 field)** — a list of `{by, at}` confirmation events on the concept, from
  which consumers derive a trust tier: no key ⇒ *unverified*, non-`human:` actors only ⇒
  *machine-confirmed*, at least one `human:<id>` ⇒ *human-reviewed* (§5.3).

They move together in practice: recording an SME decision writes the `verified` event **and** advances
the state. But the field is evidence, and the state is workflow position. Only
`okf-review-maintenance` writes the field; drafting must leave it absent, which correctly leaves a
fresh draft at the *unverified* tier.

## Concept / candidate lifecycle

```
[*] --> discovered
discovered --> inventoried
inventoried --> extracted
extracted --> candidate
candidate --> drafting
drafting --> awaiting_review
awaiting_review --> verified
verified --> approved
approved --> published

candidate --> duplicate
candidate --> out_of_scope
drafting --> disputed
disputed --> awaiting_review

published --> revalidation_required
revalidation_required --> drafting

approved --> superseded
approved --> invalidated
```

## Legal transitions (what each requires)

| From | To | Requires |
|---|---|---|
| `discovered` | `inventoried` | pinned hash/commit in a source manifest |
| `inventoried` | `extracted` | normalized extraction + anchors + extraction report |
| `extracted` | `candidate` | a candidate-topic record with evidence refs |
| `candidate` | `drafting` | candidate accepted for drafting (human or planner decision) |
| `candidate` | `duplicate` | a duplicate-cluster record naming the canonical candidate |
| `candidate` | `out_of_scope` | a scope decision recorded in `workflow/decisions.md` |
| `drafting` | `awaiting_review` | every claim has a resolvable anchor; inferences labeled; `sources` and claim footnotes resolve both ways |
| `drafting` | `disputed` | a contradiction record blocking the draft |
| `awaiting_review` | `verified` | an SME review record (named reviewer for high-risk claims) **and** a `verified: {by, at}` event on the concept |
| `verified` | `approved` | approval recorded; no open high-risk claim |
| `approved` | `published` | included in a tagged baseline manifest |
| `published` | `revalidation_required` | a change-impact record touches one of its claims |
| `approved` | `superseded` | a newer concept supersedes it (superseded-by ref) |
| `approved` | `invalidated` | an invalidation record; concept filtered from current baseline |

## Rules that keep the ledger honest

- **No approval without a review record.** `verified → approved` requires the named-reviewer record for
  any high-risk claim. This is the line between "an AI wrote it" and "a human owns it."
- **A trust tier is derived, never asserted.** `awaiting_review → verified` must write a real
  `verified: {by: human:<id>, at: ...}` event. Writing the state without the event, or the event without
  a review record, fabricates human sign-off — precisely what the tiers exist to make impossible.
- **`status` is derived, never hand-set.** If a concept's `status` disagrees with its `review_status`
  under the projection above, the document is wrong, not the mapping. The repository validator checks
  this.
- **Invalidated and superseded content never disappears.** It is retained for audit but filtered from the
  current baseline and from retrieval, so invalidated claims are never served as current truth.
- **Disputed is a real, publishable state only when flagged.** A contradicted claim may remain visible if
  it carries a `disputed` marker and a contradiction record; it must never be silently presented as fact.
- **Revalidation is targeted.** `published → revalidation_required` is driven by change-impact, and only
  the impacted claims move — the rest of the concept stays `published`.
- **Historical records are pinned to the baseline where they arose.** A resolved contradiction, a
  superseded concept, and an old correction all legitimately cite evidence that no longer resolves.
  Gate freshness checks on record status; rewriting history so validation passes destroys the audit
  trail the model exists to provide.

## Freshness is a separate axis

`stale_after` (OKF v0.2 §5.5) and its governance twin `review_due` are **not** states. A concept can be
`approved`/`stable` and past its `stale_after` at the same time — that is the signal to open a review
packet, not a transition that happens on its own. `freshness_scan.py` finds them; a human decides.

## Source-level states

Sources move `discovered → inventoried → extracted`, then stay pinned. A source that changes upstream is
not edited in place; a new baseline is pinned and the diff pipeline computes what it impacts. This is why
the three separations hold: evidence is immutable within a baseline.
