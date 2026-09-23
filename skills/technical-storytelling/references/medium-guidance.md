# Adapting the structure to the medium

The medium changes information placement, not the underlying facts. When converting between formats, retain the central claim, scope, material alternatives, constraints, measurement meaning, and uncertainty. A shorter version may link to detail, but must still expose any caveat that could change the audience's decision.

## Architecture and decision documentation

Make the governing question and recommendation easy to find. A useful sequence is decision/status, context and decision drivers, options, rationale and evidence, consequences, then open questions or follow-up. Respect an existing ADR or RFC template; improve the argument inside it rather than replacing it gratuitously.

- Distinguish a proposed decision from an approved one. Do not invent approval, owners, deadlines, or consensus.
- Compare viable alternatives using consistent dimensions tied to constraints. Include why the strongest alternative was not selected and the accepted downside of the chosen option.
- Show architectural relationships at the audience's required level. A context diagram can orient non-specialists; a sequence or component diagram can explain a mechanism. Include the labels, boundaries, and relevant failure path needed to read it.
- Place evidence beside claims and detailed substantiation behind useful links or appendices. Do not bury a material risk in an appendix.
- Prefer stable headings, descriptive links, concise summaries, and tables for scanning. An embedded story earns space only if it clarifies a decision driver better than direct explanation.

If the supplied evidence does not support a decision, deliver the supported analysis and a conditional recommendation or explicit decision gap. Do not turn good prose into architectural authority.

## Explanatory documentation and tutorials

Start with the learner's goal and prerequisites. Use a simple accurate mental model, then walk a representative example through it. Explain why each consequential step follows, including expected observations. Introduce complexity when the current model needs it.

Distinguish a learning simplification from production guidance. Surface exclusions and environment assumptions early enough to prevent misuse. A diagram should explain a relationship the prose would otherwise make difficult to follow, not merely decorate the lesson.

## Operational references and runbooks

Optimize for retrieval and correct execution. Use conditions, prerequisites, exact commands or parameters, expected results, verification, and supplied rollback or escalation information.

Preserve operational semantics: command text, order-dependent steps, flags, thresholds, warnings, stop conditions, and recovery conditions. If the source appears wrong or ambiguous, flag it rather than silently “fixing” it through a storytelling edit. Do not invent a missing rollback; identify the gap.

Keep conditions adjacent to the action they control. Remove dramatic openings, suspense, and personal anecdotes that delay execution. A compact explanation of why a step matters may help, provided the operator can still find the step immediately.

## Engineering blogs

Choose a promise the article can fulfill: explain a mechanism, question a common assumption, show a constrained tradeoff, or share a real learning experience. An opening question or concrete symptom is useful when the body answers it promptly.

A common sequence is problem or question, smallest useful model, representative worked example, reasoning and alternatives, limits, then implication. Personal chronology is optional; it should not crowd out the explanation readers came for.

Give code, traces, or examples enough context to support the claimed behavior. Label synthetic examples at first use. Separate observed behavior from general advice. A migration story must retain confounders and negative consequences, even if that makes its conclusion less sweeping.

Avoid a universal “always use X” lesson from one project. End with conditions under which the insight applies and, when useful, a concrete question readers can ask about their own systems.

## Presentations and speaker plans

First distinguish a decision presentation from a teaching talk. Put the recommendation early in a decision deck. A teaching talk may build through a question, example, prediction, or demonstration if this helps comprehension.

Keep four channels distinct in a substantial plan:

| Channel | What to specify |
|---|---|
| Spoken content | The point, reasoning, example, or explanation the speaker delivers |
| Visual content | Diagram, evidence, contrast, labels, or short assertion visible to the audience |
| Transition | Why the next beat follows, or the question that leads into it |
| Time budget | Duration for the beat, including any demonstration or interaction |

Use a row per major beat or slide when that helps planning. Spoken content can be notes or full script according to the request; it should not merely repeat slide text. Necessary labels, quotations, accessibility text, and technical definitions can legitimately appear on screen.

Add durations to the requested total and state whether Q&A is included. Estimate spoken density conservatively, leaving time to inspect diagrams, explain hard transitions, and pause. Timing arithmetic is a planning check, not evidence of a rehearsed duration.

Use assertions as slide titles when they clarify what the evidence shows. Introduce relevant labels before walking a diagram. Synchronize discussion with the visible element being discussed. Keep caveats visible when they affect the current claim.

For live demonstrations, distinguish observed or tested behavior from an untested plan. Suggest a fallback only when useful; do not claim it has been rehearsed. For a very short talk, favor one important idea with support over a catalogue of themes.

End with the required decision, next action, bounded principle, or open question. The strongest ending may acknowledge what remains unknown.

## Incidents and technical retrospectives

Lead with current impact or status when the audience needs it. Separate observations, timeline, hypotheses, confirmed contributors, mitigations, and remaining investigation. Chronology helps reconstruct an incident but is not a causal proof.

Preserve missing telemetry, conflicting accounts, concurrent changes, and the distinction between a recovery action and a root cause. Use system conditions and available evidence rather than blame or imagined thoughts. Carry supplied owners, action items, and verification criteria forward; mark missing ones as gaps if they matter.

A retrospective can contain a short human episode, but it must not replace the causal investigation or recast shared work as personal heroism.

## General storytelling and fiction

For nonfiction anecdotes, choose a concrete change relevant to the listener. CART is useful when the story naturally contains context, action, an observed result, and meaning. It is also valid to end with an unresolved question or a changed understanding rather than a successful result.

For fiction, honor the desired genre, audience, emotional experience, narrator, and length. Invent character, dialogue, action, and setting as appropriate to the brief. Focus on meaningful choices, coherent perspective, selective detail, and change. These may be subtle; conflict and a tidy moral are not mandatory.

Use targeted questions only for creative choices that materially change the requested story. When the brief gives enough freedom, make reasonable choices and write. Do not require engineering metrics, a factual evidence map, a team attribution audit, or a business takeaway for a fictional scene.

If a fictional or hypothetical vignette accompanies technical instruction, label its illustrative role and keep the technical mechanism accurate. Do not use its invented outcome as support for a real-world efficacy claim.
