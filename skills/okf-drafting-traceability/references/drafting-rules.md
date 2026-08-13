# Drafting rules: the evidence/inference boundary

These rules are strict and machine-checkable on purpose. They exist to protect one property: **no
unreviewed AI synthesis ever becomes de facto truth.** A curated knowledge base is only more trustworthy
than a pile of summaries if every assertion is traceable to preserved evidence and every step *beyond*
the evidence is labeled as such and gated by a human. `check_claims.py` enforces the mechanical parts;
the rest is authoring discipline.

## The claim-record concept

A **claim** is the atom of traceability: one individually citable assertion, small enough to be checked
against a single anchor. In the concept body a claim is a line under `# Claims`:

```
- claim:auth-seq-001 — The service validates merchant eligibility before acquirer selection.
```

Each claim id (`claim:[a-z0-9][a-z0-9-]*`) must appear in frontmatter `citations` with a `source_ref`
anchor. A standalone claim record can also live on its own (`assets/templates/claim-record.yaml`) when a
claim is tracked outside a concept, but the in-concept form above is the primary vehicle.

Granularity rule: split an assertion into multiple claims until **each claim maps cleanly to one
anchor**. If a sentence needs two anchors to be true, it is either two claims or one derived claim.

## The content-class table

For every assertion, classify it and apply the required marking. This is the enforceable contract.

| Content class | Allowed in draft? | Allowed in approved baseline? | Required marking |
|---|---|---|---|
| **Direct fact from source** | Yes | Yes | Citation to a source anchor (`citations[].source_ref`). |
| **Derived synthesis from several sources** | Yes | Yes — only if labeled and reviewed | `derived_from` (supporting anchors) + `confidence` + supporting citations. |
| **SME-confirmed clarification** | Yes | Yes | Reference to the interview record (`sme:INTERVIEW_ID@TS`) as the `source_ref`. |
| **Open question** | Yes | No — unless the concept is not `approved` | Listed under `# Open questions`; keeps `review_status: needs_review`. |
| **Unsupported hypothesis** | Yes — only in review metadata, never as a body claim | No — blocked from publish | Not a citable claim; route to review, do not cite. |
| **Contradicted claim** | Yes | Only if flagged `disputed` or superseded by a correction record | Contradiction record reference; claim marked, not silently dropped. |

Reading the table:

- **Direct fact** is the safe default. If you can point at exactly one anchor that says it, cite it and
  move on.
- **Derived synthesis** is where value *and* risk live. Synthesis across sources is allowed and often the
  point of curation — but it is an inference, so it must carry `derived_from` and a `confidence`, and it
  cannot reach `approved` without review. Never present synthesis as a bare direct fact.
- **SME-confirmed clarification** is evidence too: the interview is the source. Cite it with an `sme:`
  anchor; do not launder an SME opinion into an unattributed direct fact.
- **Open questions** are first-class. Their presence is *why* a concept stays a draft. Listing them
  honestly is better than resolving them by guessing.
- **Unsupported hypothesis** must not become a citable claim. If you cannot anchor it and it is not an
  honest labeled inference, it belongs in review metadata (a question for an SME), not in the concept
  body. Publishing it would make an unproven guess look curated — exactly the failure mode the program
  exists to prevent.
- **Contradicted claim**: when evidence conflicts, do **not** pick a winner silently. Keep the claim,
  mark it, reference the contradiction record, and route to review. The `disputed` review_status and correction
  records are how conflict is carried honestly to a human.

## The iron rule, restated

**No claim without a resolvable anchor.** Concretely, for every `claim:` id under `# Claims`:

1. there is a `citations` entry with that `claim_id`, a `sources` entry for its anchor, and a `[^id]`
   footnote on the claim line carrying that source id;
2. its `source_ref` is a **valid anchor** (matches the grammar in `shared-contract.md`);
3. if the claim is an inference (derived synthesis), it also carries `derived_from` with the supporting
   anchors and a `confidence`.

A claim that fails any of these fails `check_claims.py` and cannot be handed off.

## Status discipline

Drafts get `review_status: draft` or `needs_review` (both derive `status: draft`). **Never `approved`.**
Approval is a human gate
owned by `okf-review-maintenance`; reaching it requires the review record the state transition demands.
Use `needs_review` (rather than `draft`) when the concept is ready for a specific SME — it has open
questions to resolve, a derived claim to confirm, or a contradiction to adjudicate. Use `draft` while it
is still being authored.

## Why deterministic checks, not just good intentions

Authoring discipline drifts under deadline pressure; a script does not. The conformance and claim checks
are the guardrail that lets the team move fast on prose while guaranteeing the traceability invariants
hold. Prose is AI-authored and human-reviewed; the invariants are enforced by code.
