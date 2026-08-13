# SME review — evidence-led packets

A review packet exists to convert a claim into a **decidable question against specific evidence**. The
unit is one claim. For each claim you show: the claim as written, the current evidence (its citation
anchors), any contradiction record that touches it, exactly ONE focused question, and the desired output
shape. The SME's answer becomes a typed record (review / correction / invalidation) — never a loose chat.

## Packet structure (one block per claim)

```
## claim:<id>  (from concept:<id>)
Claim as written:  <the sentence in the concept body>
authority_scope:   <implemented_behavior | contract | intent | operations | rationale>
Current evidence:
  - <anchor>                      # e.g. repo:payments-core@9d0132f#...authorize
  - <anchor>                      # e.g. spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
Contradiction (if any):          <contradiction record ref, or "none">
Trust tier now:                  <unverified | machine-confirmed | human-reviewed>
Question for SME:                <ONE focused question — see the question set>
Desired output:                  <the exact answer shape you need back>
Decision:                        <SME fills: confirmed | correction | invalidation | disputed>
Reviewed_by:                     <named reviewer — REQUIRED for high-risk claims>
```

`scripts/sme_packet.py --concept <path>` generates this scaffold from a concept's `citations` and
`related_*` anchors; you fill the question and desired output from the set below.

## What a decision writes back (OKF v0.2)

This is the skill that owns the `verified` field, and it is the only one that may write it. A recorded
decision updates **three** things on the concept, together:

```yaml
verified:                                      # v0.2 §5.2 -- append, never overwrite
  - { by: human:jane.doe, at: "2026-08-20T09:00:00Z" }
review_status: reviewed                        # profile governance (was `status` in profile 1.0.0)
status: stable                                 # v0.2 §5.4, DERIVED from review_status
```

- **`verified` is evidence, not a flag.** It is a list of independent confirmation events, so a human
  sign-off and a later nightly process check coexist. Append; the latest `at` answers "how recently."
  A single verifier may be written as a bare `{by, at}` mapping — consumers must read that as a
  one-element list.
- **The actor prefix is load-bearing.** Consumers derive a trust tier from `verified` alone (§5.3):
  no key ⇒ **unverified**, non-`human:` actors only ⇒ **machine-confirmed**, at least one `human:<id>`
  ⇒ **human-reviewed**. A reviewer recorded as `jane.doe` instead of `human:jane.doe` silently
  downgrades a human sign-off to machine output.
- **Never write `verified` without a review record.** The field and the typed record are two halves of
  the same act; a `verified` event with nothing behind it fabricates human sign-off, which is exactly
  what the tiers exist to prevent.
- **`status` is derived, never hand-set.** `draft`/`needs_review`/`disputed` → `draft`;
  `reviewed`/`approved` → `stable`; `superseded`/`invalidated` → `deprecated`.

Freshness is a separate axis: `stale_after` (with the legacy `review_due` as its governance twin) is
what `freshness_scan.py` reads. A concept can be `stable` and stale at once — that is the signal to open
a packet, not a state that changes itself.

## First-release SME question set

Pull the question and the desired-output token from this table by claim topic. The output tokens are not
prose — they are the values a reviewer returns, so a correction/invalidation/status change is unambiguous.

| Topic | Evidence shown | Question for SME | Desired output |
|---|---|---|---|
| Service ownership | CODEOWNERS, repo manifest, ADR ownership note | Which team owns runtime behavior vs API contract changes? | Owner split with rationale |
| API behavior | OpenAPI operation + implementation symbol links | Does the published contract fully match deployed behavior for release X? | `validated`, `partially_validated`, or `drift_detected` |
| Troubleshooting sequence | Runbook + test logs + code path | Is this still the correct operator sequence for the current deployment? | Updated procedure or invalidation |
| Architecture relation | SysML/diagram element + repo dependency map | Is this dependency architectural intent or accidental implementation coupling? | Relationship type + confidence |
| Version applicability | Commit range + release notes | Does this concept apply to all supported releases or only after version Y? | Version constraints (`version_scope`) |

### How each output routes

- **API behavior → `drift_detected`**: the contract and the code disagree. This is usually an *authority
  mismatch*, not an error — the contract is authoritative for the promise, the code for the implemented
  behavior. Record both scopes; if a semantic change occurred, write a correction; route "which governs
  release X?" to the SME. Do not silently pick a winner.
- **Troubleshooting → invalidation**: an operator sequence that no longer works is invalidated (retained,
  filtered), optionally `superseded_by` the new procedure.
- **Architecture relation → accidental coupling**: mark confidence low and flag for a design decision;
  do not canonize accidental coupling as intended architecture.
- **Version applicability**: answers set `version_scope.from_release` so retrieval filters by release
  rather than serving stale truth to the wrong version.

## High-risk claims need a named reviewer

A high-risk claim cannot reach `approved` without a **named** `reviewed_by` and a matching
`verified: {by: human:<id>, at: ...}` event on the concept. An SME statement that is the *only* support
for a high-risk fact stays `needs_evidence_followup` — tacit knowledge clarifies and triages, it does not
by itself canonize a high-risk fact. This is the line between "an AI wrote it" and "a human owns it",
and since v0.2 that line is machine-readable: the **human-reviewed** trust tier is exactly the assertion
that a person put their name on it.

Note the word `verified` does double duty and the two uses must not be conflated: `review_status:
verified` is a position in the workflow (between `awaiting_review` and `approved`), while `verified:`
in frontmatter is the list of confirmation events. See `_conventions/state-model.md`.

## Why packets beat vague conversation

A "does this still look right?" chat produces no artifact: no anchor, no owner, no output token, nothing a
validator or a future diff can reconcile against. A packet forces one claim, one evidence set, one
question, one decidable output — and its answer is a Git-reviewable record with a named owner. Packets are
also **resumable**: an unanswered packet is a visible queue item, not a forgotten Slack thread. Repeated
unanswered questions and unresolved contradictions are themselves failure signals the orchestrator surfaces.
