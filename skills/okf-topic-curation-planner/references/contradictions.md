# Contradictions — record the disagreement, route the resolution

Cross-source contradiction detection is discovery Signal 5 and one of the most valuable things this skill
produces. A knowledge base that silently averages two disagreeing sources, or quietly picks one, is worse
than useless — it ships a confident wrong answer. This skill's job is to **surface** the disagreement as
its own artifact and **route** the resolution to the right authority, never to auto-decide.

## The key insight: a contradiction is usually an AUTHORITY MISMATCH

Most "contradictions" between engineering sources are not bugs in one source. They are two sources that
are each authoritative for a **different dimension**, describing the same subject:

- The **contract** (OpenAPI/AsyncAPI) is authoritative for what the system *promises* — intent, the
  surface the organization is bound to honor. Scope: `contract`.
- The **code** at a pinned commit is authoritative for what the system *actually does* — implemented
  behavior. Scope: `implemented_behavior`.
- The **runbook** is authoritative for *operational practice*, not proof the current build still behaves
  that way. Scope: `operations`.
- The **requirement/ADR** is authoritative for *intended behavior and rationale*, not proof of match.
  Scope: `intent`.

So when the partner-api runbook says "authorization is synchronous" and the code returns `202 Accepted`
and completes asynchronously, that is not "the runbook is wrong." It is: the contract/runbook describes
one release's promise, the code describes another release's behavior, and the real question is **which
governs release X?** That question belongs to an SME, not to a similarity script and not to you.

## What NOT to do

- **Do not auto-pick a winner.** A fixed ranking ("code beats docs") lets implemented behavior override a
  contract the organization is contractually bound to honor, or lets a stale runbook override changed
  code. Both are dangerous.
- **Do not merge the two claims into one sentence.** "The API is synchronous but actually async" hides the
  authority structure. Record two scoped claims, not one blurred one.
- **Do not drop either side.** Both anchors are preserved so review can adjudicate against evidence.

## The contradiction record model

Emit one record per disagreement into a contradiction artifact (template
`assets/templates/contradiction.yaml`), then reference it from every affected candidate's
`contradictions[]` list. A record captures **both scopes with their anchors**:

| Field | Meaning |
|---|---|
| `contradiction_id` | `ctr-####`, stable id referenced by candidates. |
| `subject` | The one thing both sources describe (e.g. "order authorization response mode"). |
| `sides[]` | Two or more entries, each with `scope` (contract / implemented_behavior / operations / intent), `statement`, `evidence.ref` (a valid anchor), and optional `version_scope`. |
| `kind` | `authority_mismatch` (most common), `version_drift`, `factual_conflict`, or `terminology_conflict`. |
| `question_for_sme` | The focused decision, e.g. "Which governs release 2026.3 — the published contract or the deployed behavior?" |
| `routed_to` | Proposed SME / owner for the decision. |
| `status` | `open` (default from this skill) → an SME later resolves it in `reviews/`. |
| `blocks[]` | Candidate IDs whose drafting is blocked until resolution. |

## How it drives the workflow

1. **Detection (this skill, AI-assisted).** Compare assertions about the same subject across source kinds
   using the analysis maps and extraction. When they diverge, write the record and set `kind`.
2. **Flagging (this skill, deterministic once decided).** Reference the record from each affected
   candidate and note it as a content-class `contradicted` item in the review plan — a heavy-review flag.
3. **Blocking (state model).** A candidate with an open contradiction is not ready for drafting; drafting
   maps this to the `drafting → disputed` transition, and the disputed state is only publishable if
   flagged, never as silent fact.
4. **Routing (human).** The `question_for_sme` goes to `okf-review-maintenance`, which records the SME
   decision. This skill does **not** write into `reviews/` — it only proposes the routing.

## Version scope matters as much as source kind

Code is authoritative for the *commit analyzed*; a contract for the *version published*. A contradiction
is frequently just version drift: the code changed in release Y but the runbook still documents release X.
Capture `version_scope` on each side so review can filter by release rather than declaring a source
"wrong." A record whose sides differ only in `version_scope` is a `version_drift`, and the resolution is
usually "both are correct, for different releases" plus a `version_scope.from_release` on the eventual
concept.
