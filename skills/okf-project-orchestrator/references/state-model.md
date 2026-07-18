# State model — four levels

Track state at exactly four levels. Finer granularity produces noise at first release; coarser breaks
traceability and revalidation. The four levels are independent state machines that reference each other:

- **source** — a pinned repository/document/model in the corpus.
- **candidate topic** — a proposed unit of knowledge, before any concept exists.
- **concept** — a curated OKF document (`knowledge/**.md`).
- **claim** — an individually cited assertion inside a concept.

The `status` field on concepts and candidates uses these states. `scripts/validate_state.py` enforces
the legal transitions below; do not hand-edit an artifact into a state that skips a required gate.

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
| `drafting` | `awaiting_review` | every claim has a resolvable anchor; inferences labeled |
| `drafting` | `disputed` | a contradiction record blocking the draft |
| `awaiting_review` | `verified` | an SME review record (named reviewer for high-risk claims) |
| `verified` | `approved` | approval recorded; no open high-risk claim |
| `approved` | `published` | included in a tagged baseline manifest |
| `published` | `revalidation_required` | a change-impact record touches one of its claims |
| `approved` | `superseded` | a newer concept supersedes it (superseded-by ref) |
| `approved` | `invalidated` | an invalidation record; concept filtered from current baseline |

## Rules that keep the ledger honest

- **No approval without a review record.** `verified → approved` requires the named-reviewer record for
  any high-risk claim. This is the line between "an AI wrote it" and "a human owns it."
- **Invalidated and superseded content never disappears.** It is retained for audit but filtered from the
  current baseline and from retrieval, so invalidated claims are never served as current truth.
- **Disputed is a real, publishable state only when flagged.** A contradicted claim may remain visible if
  it carries a `disputed` marker and a contradiction record; it must never be silently presented as fact.
- **Revalidation is targeted.** `published → revalidation_required` is driven by change-impact, and only
  the impacted claims move — the rest of the concept stays `published`.

## Source-level states

Sources move `discovered → inventoried → extracted`, then stay pinned. A source that changes upstream is
not edited in place; a new baseline is pinned and the diff pipeline computes what it impacts. This is why
the three separations hold: evidence is immutable within a baseline.
