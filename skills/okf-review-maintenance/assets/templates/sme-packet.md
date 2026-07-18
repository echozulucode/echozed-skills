# SME review packet — <concept title>

- concept_id: concept:<id>
- reviewer (SME): <name>            # REQUIRED to be named for any high-risk claim
- review_due / needed_by: <YYYY-MM-DD>
- prepared_by: okf-review-maintenance
- source of claim list: <concept citations | change-impact record cs-...>

Answer each block. One claim, one question, one decidable output. Your answer becomes a typed record
(review / correction / invalidation) — see the desired-output token.

---

## claim:<claim-id>   (from concept:<concept-id>)

**Claim as written:** <the sentence exactly as it reads in the concept body>

**authority_scope:** <implemented_behavior | contract | intent | operations | rationale>

**Current evidence:**
- <anchor 1>        # e.g. repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
- <anchor 2>        # e.g. spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post

**Contradiction (if any):** <contradiction record ref, or "none">

**Question for SME:** <ONE focused question — pull from the first-release question set>

**Desired output:** <the exact answer shape, e.g. `validated` / `partially_validated` / `drift_detected`;
owner split; updated procedure or invalidation; relationship type + confidence; version constraints>

**SME decision:** <confirmed | correction | invalidation | disputed>
**Answer / notes:** <SME fills>
**reviewed_by:** <named reviewer>          # required for high-risk
**follow-up record:** <corr-... | inv-... | review-record ref | none>

---

<repeat one block per claim>
