# Review planning — batches, owners, SMEs, and work items

Phase 5 turns a reviewed candidate set into an **accepted curation plan**: a topic hierarchy, review
batches with owners and SMEs, and work items the orchestrator can schedule. The plan is where you make the
future review cost *visible* — so leaders can staff it — by flagging which topics will need heavy review.

## Content-class framing — flag the review load up front

Every candidate will, once drafted, assert claims of different kinds. The **content-class** of a claim
determines how much review it needs and whether it can ever reach the approved baseline. Tag each
candidate with the dominant content-class(es) so the plan flags heavy items before drafting starts.

| Content class | Review load | Allowed in approved baseline? | Marking the plan should carry |
|---|---|---|---|
| **Direct fact from source** | Light — verify the citation resolves | Yes | citation to a source anchor |
| **Derived synthesis** (from several sources) | Medium — must be labeled + reviewed | Yes, if labeled and reviewed | `derived_from`, confidence, supporting citations |
| **SME-confirmed clarification** | Medium — needs a named reviewer | Yes | interview-record reference |
| **Open question** | Deferred — cannot be approved as-is | No, unless concept stays non-approved | `status: needs_review` |
| **Unsupported hypothesis** | Heavy — must not leak to publish | No — blocked from publish | kept only in review metadata |
| **Contradicted claim** | Heavy — needs SME adjudication | Only if flagged `disputed` or superseded | contradiction record ref |

A candidate dominated by **derived synthesis**, **unsupported hypothesis**, or **contradicted** claims is a
review-heavy item. Say so in the plan; do not let it look like a light "direct fact" topic and ambush the
reviewer later.

## Building the topic hierarchy

Organize accepted candidates into a hierarchy that maps onto the OKF bundle shape without drafting
anything. The hierarchy is a **planning view over candidate IDs**, not knowledge files:

- Group by subsystem/product first, then by OKF type (`concept`, `procedure`, `troubleshooting`,
  `decision`, `reference`).
- Record parent/child and `related` links between candidate IDs so drafting inherits the structure and
  cross-links resolve later.
- Keep it in the review plan (`assets/templates/review-plan.yaml`), never in `knowledge/`.

## Batching heuristics

Size batches so a reviewer can actually finish one. A batch should:

- share **one owning team** and, where possible, **one subsystem** — context-switching is the hidden cost;
- pair each contradicted/high-risk candidate with the **SME** who can adjudicate it;
- stay within a reviewable size (roughly 5–15 candidates for a first-release pilot batch);
- **front-load blockers**: a batch containing an open contradiction is scheduled so the SME question is
  answered before the dependent drafting starts.

## Owners vs SMEs

- `proposed_owner` — the **team** accountable for the topic's runtime/domain (from CODEOWNERS, repo
  manifests, ADR ownership notes). Owners accept scope and steward the concept over time.
- `proposed_sme` — the **individual** who can confirm a high-risk or contradicted claim. Assign an SME to
  any candidate carrying a `contradicted`, `unsupported hypothesis`, or high-`importance` claim. A
  high-risk claim whose only support would be an SME statement is marked `needs_evidence_followup` — tacit
  knowledge clarifies but does not by itself canonize a high-risk fact.

These are **proposals**. The human/orchestrator confirms owners and SMEs; you do not assign final
authority.

## Work-item shape

Emit one work item per batch into `workflow/backlog/`. Each item names:

| Field | Contents |
|---|---|
| `work_item_id` | `wi-####`. |
| `phase` | `5` (curation planning) or the review phase it feeds. |
| `owning_skill` | the skill that will act (`okf-drafting-traceability` for drafting, `okf-review-maintenance` for SME review). |
| `candidates[]` | the candidate IDs in this batch. |
| `proposed_owner` / `proposed_sme` | routing. |
| `content_class_flags[]` | the heavy-review flags (`derived_synthesis`, `contradicted`, ...). |
| `blocking_contradictions[]` | contradiction IDs that must resolve first. |
| `priority` | from importance + blast radius. |

The orchestrator reads these to schedule work and records scope/merge/reject decisions in
`workflow/decisions.md`. Your output is a plan and a queue — not approvals, and not drafted concepts.
