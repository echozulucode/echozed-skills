# Choosing a structure and using storytelling techniques

Choose a structure by the audience's job, not by how dramatic the source material sounds. These are adaptable patterns, not mandatory headings or claims of validated superiority.

## Whole-artifact choices

| Pattern | Sequence | Prefer when | Watch for |
|---|---|---|---|
| Answer first | Recommendation → constraints → options/evidence → consequences → next decision | Reviewers or executives need to act | A recommendation unsupported by the supplied evidence; preserve uncertainty early |
| Context and governing question | Shared situation → meaningful complication → question → answer and support | A short setup is necessary to understand the decision | Delaying an answer the audience already knows how to evaluate |
| Mechanism first | Observed problem → simplest accurate model → mechanism → interventions → boundary | The audience cannot evaluate the recommendation without understanding behavior | Explaining every subsystem instead of the causal path that matters |
| Claim with support | Claim → evidence → reasoning → boundary | A disputed proposition needs scrutiny | Treating an example as proof, or a source citation as an explanation |
| Progressive explanation | Simple accurate case → worked example → new complexity → revised model | Teaching a concept or procedure | Starting with a false simplification that later has to be unlearned |
| Before/after | Comparable baseline → change → observed differences → other changes → qualified implication | A migration, refactoring, or conceptual shift has a meaningful contrast | Different workloads, metrics, periods, or populations masquerading as improvement |
| Factual investigation | Current impact/status → observations/timeline → hypotheses → evidence → mitigation → open work | Incident causes are uncertain or distributed | A neat ending, blame, or single root cause unsupported by the investigation |
| Demonstration | Predict behavior → show/observe → inspect mechanism → vary one condition → generalize within limits | A tool or behavior is best understood by seeing it | A flawless staged demo presented as representative production evidence |
| Direct reference/procedure | Lookup labels or prerequisites → steps/data → verification → recovery | Retrieval or execution dominates | Added narrative that separates conditions from their commands |
| Short case/CART | Context → Action → Result → Takeaway | One credible episode helps explain a larger point | Dropping alternatives, uncertainty, or attribution for brevity |
| Fictional arc | Desire or situation → resistance/change → consequential choices → resolution or intentional openness | The task is a creative story | Forcing a business lesson or technical evidence template into the fiction |

When offering options, explain a real difference: decision-led gives reviewers the recommendation immediately; mechanism-led first equips unfamiliar readers to assess it. Recommend one based on the actual audience. Do not offer unnecessary alternatives for a straightforward edit.

## CART with evidence boundaries

Shannon Jenkins's *Speak Better Than 99% of People: A Practical Guide to Storytelling*, page 4 of the user-supplied PDF, defines CART as **Context, Action, Result, Takeaway**. Its value here is a compact case shape, not a proven universal method. The [official guide landing page](https://www.shannonjenkins.co/storytellingguide) identifies the publication; page 4 of the supplied PDF is the source for these labels. The landing page was checked on 2026-09-23 and requires a form to download the guide; no form was submitted. The skill is usable without obtaining the PDF.

- **Context:** Who or what faced which consequential condition? Include the constraint needed to understand the choice; compress unrelated background.
- **Action:** What was actually done, by whom, and why? Retain the strongest alternative if omitting it would distort the decision.
- **Result:** What was observed? Keep measurement definitions, other simultaneous changes, downsides, and pending outcomes visible. “No outcome measured yet” is legitimate.
- **Takeaway:** What can this audience responsibly infer, decide, or try? Keep it no broader than the evidence supports.

For collaborative engineering, focus on a system, decision point, and consequence when a single protagonist would erase contribution. A human-scale moment is optional. An end-to-end trace can be the concrete anchor.

Use CART as the whole artifact for a short retrospective anecdote, or as one case inside another structure. An ADR still needs a decision and consequences; a postmortem still needs hypotheses and corrective work; a runbook still needs directly accessible steps.

**Synthetic miniature:** “A team had a fixed storage budget. It trialed compression on a representative sample. The sample used less space, but CPU increased and production behavior remains unmeasured. The next decision is whether the measured storage savings justify a controlled pilot.” The result is bounded; it does not invent production success or promise that compression always wins.

## Seven conditional techniques

These adapt the supplied guide's techniques. Use only those that improve this artifact.

| Technique | Useful implementation | Counterexample and boundary |
|---|---|---|
| Curiosity | Pose a specific question the explanation will resolve | Do not withhold a recovery step, recommendation, prerequisite, or material risk |
| Tension | Expose a real conflict between goals, constraints, or plausible explanations | A routine tradeoff need not become an existential crisis |
| Specificity | Follow one request, trace, decision, or verified moment that reveals the mechanism | Do not invent dialogue or make an atypical sample look representative |
| Pace | Compress setup and allocate space or time to difficult reasoning | Rapid prose or a compressed slide can hide the most important uncertainty |
| Surprise | Show a genuine counterexample or changed interpretation | Do not cherry-pick an anomaly or manufacture a twist |
| Personal connection | Include relevant lived experience with accurate ownership | Do not infer feelings from ticket counts or pressure the author to disclose personal details |
| Takeaway | State the decision, bounded principle, action, or unresolved question | A memorable slogan must not erase a material condition |

The related “one person, one moment, one change” heuristic can test focus in a short story. It is not a rule about how systems fail or how teams create results.

## Evidence checks before an engaging claim

For an outcome claim, distinguish what changed, what was measured, the comparison basis, and what else changed. Use causal language only as strongly as the supplied evidence warrants. A sequential account such as “after rollout” does not by itself support “because of rollout.”

For an anecdote, distinguish witnessed detail from memory, paraphrase, and constructed illustration. A fictional scene may illustrate an idea; it cannot establish historical authorship or engineering effectiveness.

For an analogy, identify which relationship maps and where the analogy stops. Return to the actual system before drawing a technical conclusion.

For a visual or table, ask which relationship or comparison becomes easier to inspect. Prefer it over a narrative when the audience needs to compare dimensions, navigate a topology, or execute a sequence.
