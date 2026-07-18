# Authority model — multidimensional, not one ranking

The most damaging failure mode in a knowledge base is **authority confusion**: treating one source kind
as the single truth for everything. It is not. Source code is authoritative for what is *implemented*,
not for what was *intended*, *promised in a contract*, or *done in operations*. A requirement is
authoritative for intent, not for proof that the code matches it. Authority is therefore **per
dimension**, and every concept records which dimension its claims speak to via `authority_scope`.

Set this matrix in `project.yaml` during Phase 0 and have a human approve it. Drafting and review both
read it: a claim's `authority_scope` must match the kind of source cited, or review flags it.

| Source kind | Authoritative for | NOT authoritative for | Status tags |
|---|---|---|---|
| Source code at pinned commit | Implemented behavior, symbols/interfaces actually present, local logic paths | Intended behavior, contractual promises, operator procedures, rationale | `implemented`, `verified_against_code`, `version_scoped` |
| Generated/validated OpenAPI | HTTP contract surface when tied to build/validation | Hidden internals, runtime exceptions unless documented | `contract`, `generated_from_code`, `validated_against_code` |
| AsyncAPI | Event/message contract when governed and versioned | Full broker runtime semantics unless verified | `event_contract`, `validated_against_runtime` |
| SysML v2 model | Architecture, requirements structure, verification relations in MBSE scope | Software implementation details not synced into the model | `design_authority`, `model_element_reference` |
| Tests | Behaviors actually checked | Complete intended behavior; absence of bugs | `verified_by_test`, `partial_coverage` |
| Requirements / ADRs | Intended behavior, rationale, decision history | Proof implementation matches intent | `intent`, `rationale`, `needs_implementation_check` |
| SME interview | Clarification, tacit knowledge, triage of contradictions | Sole final authority for high-risk facts without evidence | `confirmed_by_sme`, `needs_evidence_followup` |
| Operations docs / runbooks | Operational procedures, incident practice | Proof current software still behaves as documented | `operations`, `review_interval_required` |

## How authority drives the workflow

- **Drafting** picks `authority_scope` from the cited source kind. A claim about "what the API promises"
  cites the contract and is scoped `contract`; a claim about "what the service actually does" cites the
  code and is scoped `implemented_behavior`. Do not blur the two into one sentence.
- **Contradiction handling** often turns out to be an authority mismatch, not an error: the contract says
  one thing (intent/promise) and the code does another (implemented). Record both with their scopes and
  route the "which governs release X?" question to an SME rather than picking a winner automatically.
- **Review** escalates any high-risk claim whose only support is an SME statement to `needs_evidence_
  followup` — tacit knowledge clarifies, but does not by itself canonize a high-risk fact.
- **Version scope** matters as much as kind: code is authoritative for the *commit analyzed*. A claim
  that applies only after release Y carries `version_scope.from_release`, so retrieval can filter by
  product and release rather than serving stale truth.

## Why not a single ranking

A fixed ranking ("code beats docs") produces confident wrong answers: it would let implemented behavior
override a contract the organization is *contractually bound* to honor, or let a runbook override code
that has since changed. Keeping authority multidimensional forces each claim to say what it is really a
claim *about*, which is exactly what makes the knowledge base auditable and safe to retrieve from.
