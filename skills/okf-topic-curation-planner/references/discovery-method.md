# Discovery method — the five evidence signals

Candidate topics are discovered by a **hybrid, evidence-led** method. No single pure technique is
trustworthy on a large heterogeneous corpus, so this skill combines five signals that each ground a
topic in a real, resolvable anchor. Read this before running Phase 4.

## Why hybrid beats each pure method

| Pure method | Failure mode | What it misses |
|---|---|---|
| Local document-by-document summarization | Too **narrow** | The cross-repository concept that no single file states; it re-emits each doc as its own "topic" and inflates the set. |
| Corpus-wide topic modeling (LDA/embeddings clusters) | Too **abstract** | Ownership and citability — a fuzzy cluster is not a unit an SME can own, cite, or draft against; the clusters don't map to interfaces or procedures. |
| Ontology / term extraction | **Overfits terms** | Structure — it mistakes the vocabulary that happens to appear for the real concepts; two names for one thing become two topics, and an important concept with no distinctive term is lost. |

The hybrid method fixes all three: it starts from **evidence structure** (repos, contracts, models,
procedures) rather than from prose or vocabulary, so every candidate is anchored, ownable, and citable
*before* anyone drafts. The five signals below are run together, not in isolation.

## Signal 1 — repository / component decomposition

Read `analysis/repositories/` (dependency + symbol maps from `okf-repo-model-mapper`). Each meaningful
unit — a service, module, package, or subsystem — is a candidate *scope*. A repo that authorizes orders
suggests an "Order authorization" concept/procedure topic; a shared library suggests a reference topic.

- Evidence kind: `code_symbol`, anchor `repo:NAME@COMMIT#Symbol`.
- Use the dependency edges to propose **relationship** topics (A calls B) and to seed the hierarchy.
- Do not propose one topic per file — propose per cohesive responsibility, and let dedup (step 3) fold
  near-duplicates that several files produced.

## Signal 2 — interface / contract extraction

Read `analysis/interfaces/` (OpenAPI/AsyncAPI maps) and `analysis/models/` (SysML v2). Each operation,
channel, message, or port is a candidate **contract topic** — the thing the organization *promises*.

- Evidence kinds: `openapi_operation` / `asyncapi_operation` (`spec:NAME@VERSION#pointer_or_id`),
  `sysml_element` (`model:REPO#ID@VER`).
- Keep the contract topic **separate** from the implementation topic even when they describe the same
  feature: one is authoritative for the *promise* (`contract`), the other for *implemented behavior*.
  Blurring them is exactly what produces the authority mismatch in `references/contradictions.md`.

## Signal 3 — recurring entities and relationships

Read `analysis/terminology/`. An entity, term, or relationship that **recurs across multiple sources**
(not just one doc) is a candidate **concept topic**. Recurrence across sources is the signal that it is a
real shared concept and not one author's phrasing.

- Evidence kinds: `document` (`doc:FILEHASH#...`), plus the `repo:`/`spec:` refs where the entity appears
  in code or contracts, so the concept is tied to structure and not only to prose.
- Prefer the entity that appears in code/contract *and* prose; a term that appears only in one document is
  weaker and often belongs as a `deferred` candidate until a second source corroborates it.

## Signal 4 — procedure and troubleshooting cues

Read extraction and runbooks for imperative, sequential, or diagnostic material: numbered steps, "how to
deploy", "if X then Y", incident playbooks, checklists. These are candidate **procedure** or
**troubleshooting** topics — distinct from concepts because their content-class and review cadence differ
(operations docs carry `review_interval_required`; see the authority matrix).

- Evidence kinds: `document` (`doc:`), often with a `diagram:` for a sequence, and a `repo:` for the code
  path the procedure exercises.
- Flag any procedure whose only support is a runbook: it is authoritative for *operational practice*, not
  proof the current software still behaves that way — a prime SME-review and contradiction candidate.

## Signal 5 — cross-source contradiction detection

Compare what different sources assert about the *same* subject across kinds — contract vs code, runbook vs
code, requirement vs implementation, SME statement vs any of them. Where they disagree, emit a
contradiction record and reference it from each affected candidate. This signal both *finds* topics
(a disagreement is usually a topic worth writing carefully) and *flags* them as review-heavy. The full
model, and why a contradiction is usually an **authority mismatch** rather than an error, is in
`references/contradictions.md`.

## Output discipline

- Every candidate carries **≥1 evidence ref with a valid anchor**. A proposal with no resolvable evidence
  is not a candidate — drop it or record it as an `open_question` on a related candidate.
- Set `confidence` from how many independent sources corroborate the topic, and `importance` from blast
  radius (customer impact, safety, onboarding centrality).
- Propose; do not accept. Moving a candidate to `accepted_for_drafting` is a human decision.
