# SME review packet — <concept title>

- concept_id: concept:<id>
- reviewer (SME): <name>            # REQUIRED to be named for any high-risk claim
- review_status: <draft | needs_review | disputed>   (OKF v0.2 status: <draft>)
- trust tier now: <unverified | machine-confirmed | human-reviewed>
- stale_after / needed_by: <YYYY-MM-DD>
- prepared_by: okf-review-maintenance
- source of claim list: <concept citations | change-impact record cs-...>

Answer each block. One claim, one question, one decidable output. Your answer becomes a typed record
(review / correction / invalidation) — see the desired-output token.

Recording a decision also writes the OKF v0.2 confirmation event onto the concept:
`verified: {by: human:<id>, at: <ISO 8601>}`, appended to any existing events, alongside the
`review_status` change and the `status` derived from it. The `human:` prefix is what raises the derived
trust tier to **human-reviewed** — omit it and a human sign-off reads as machine output.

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
**reviewed_by:** <human:named-reviewer>    # required for high-risk; use the `human:<id>` actor form
**verified_at:** <ISO 8601>                # becomes the `verified` event's `at` on a `confirmed` decision
**follow-up record:** <corr-... | inv-... | review-record ref | none>

---

<repeat one block per claim>
