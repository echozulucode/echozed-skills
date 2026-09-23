# Discover material and coach the author

Read this when input is sparse, reasoning is buried, or the user wants to improve their storytelling process. Use the smallest useful part. These are practical design heuristics, not a validated interview protocol.

## Diagnose before asking

Extract audience, desired audience change, artifact, constraints, central claim, supplied evidence, alternatives, uncertainty, and voice from existing material. Keep facts, interpretations, assumptions, and gaps distinct. An increase in support tickets does not establish customer emotion; a result after a rollout does not establish causation.

Ask only questions whose answers can change the next useful output. A complete draft may need none. For missing essentials, normally ask one to three questions; never more than five in a round unless a comprehensive interview was requested. Give an outline, partial repair, or provisional recommendation alongside questions when useful. State an assumption if it is low-impact and easy to revise. Never assume a missing outcome, cause, measurement, quotation, or lived experience.

Prioritize:

| Gap | Useful question | Why it matters |
|---|---|---|
| Unclear audience purpose | What should readers decide, understand, feel, or do afterward? | Selects structure and ending. |
| Unsupported outcome | What was measured, over which period, against what baseline, and what else changed? | Bounds the result and causal claim. |
| Missing decision drivers | Which constraint ruled out the strongest alternative? | Exposes reasoning rather than a technology preference. |
| Uncertain incident | Which observations are established, and what evidence would distinguish the hypotheses? | Keeps investigation honest. |
| Abstract mechanism | Walk one request, event, or action through the point where behavior changes. | Produces an explanatory example or diagram. |
| Vague stakes | Who or what experienced the consequence, and how do we know? | Replaces generic importance with an observable effect. |
| Unclear change | Did behavior, understanding, ownership, or an outcome change? | Allows a learning story without inventing success. |
| Missing boundaries | When would this recommendation cease to apply? | Makes the takeaway transferable without making it universal. |
| Attribution risk | Who contributed to diagnosis, decision, and implementation? | Preserves shared ownership. |
| Fiction lacks direction | What does the character want, what complicates it, and what should the ending feel like? | Guides invention inside the user's creative intent. |

Personal anecdotes and emotional disclosure are optional. Do not request a vulnerable moment just to decorate a technical explanation. For general nonfiction, use the same evidence discipline with relevant units: an observed interaction, documented choice, or supplied experience can replace a request trace. For explicit fiction, invent details consistent with the brief and world; do not demand evidence for fictional events or force a business takeaway.

## When the answer is unknown

An unknown is information, not a reason to repeat the interview. Choose the next useful action:

- Narrow a claim to what is known: “tickets decreased” instead of “reliability improved.”
- Mark a consequential hole with `[evidence needed: baseline and comparison period]` in working drafts.
- Present a hypothesis with a way to test it.
- Use a direct explanation instead of an unavailable anecdote.
- Offer a clearly labeled hypothetical teaching example when appropriate; never present it as the author's experience.
- Keep an unfinished outcome unfinished. A decision, next experiment, or changed understanding can be the ending.

If a final artifact cannot responsibly contain a placeholder, omit the unsupported claim and explain the omission briefly outside the artifact. Do not block unrelated drafting on missing optional enrichment.

## Coach through a concrete repair

Select one or two high-impact issues, not a full scorecard by default. Use: **issue → audience consequence → small repair → reusable question**. Tie comments to an actual passage. Preserve what already works.

Example: “The causal claim is stronger than the comparison permits. A reviewer cannot distinguish architecture effects from the simultaneous capacity increase. Replace ‘The architecture cut latency 40%’ with ‘Latency was 40% lower after rollout; capacity also increased, so this comparison does not isolate the architecture's contribution.’ Next time ask: what else changed in the measurement window?”

For requested structured reviews, assess these dimensions as absent/harmful, partial, or effective. Give passage evidence rather than a decorative numeric total:

| Dimension | Effective behavior |
|---|---|
| Purpose and structure | The sequence serves a clear audience task. |
| Central claim | The answer is identifiable and appropriately bounded. |
| Evidence and causality | Observations support claims; confounders and uncertainty remain adjacent. |
| Tradeoffs | Real alternatives, constraints, and consequences remain visible where relevant. |
| Examples | Concrete material explains a mechanism, choice, or boundary. |
| Medium | Navigation, diagrams, spoken delivery, or procedures carry their appropriate work. |
| Voice and ownership | The author remains recognizable and collaborators retain credit. |

Fiction uses purpose, structure, specificity, voice, motivation, and internal consistency; omit evidence and engineering-tradeoff scoring unless the task actually calls for it.

## Abbreviated interactions

All exchanges below are invented teaching examples, not user history.

### Sparse notes

**User:** “Queue migration. Cron missed work. Retries better. Five minutes for VP. Maybe fewer incidents.”

**Assistant:** “Use an answer-first update: why recovery matters → old/new recovery behavior → available evidence → remaining cost → next decision. Keep incident reduction unclaimed for now. What decision should the VP make? What exactly happened when cron missed work? What evidence of improvement exists? Those answers determine the ending, mechanism, and strength of the result.”

**User:** “Funding another pilot. Unavailable host meant the scheduled batch never ran. We have no outcome data yet.”

**Assistant:** “Open with the request to fund another pilot, explain the batch-start failure mode, and describe retries as the design response. End with the proposed validation plan, clearly marked as a proposal. Coaching: replace ‘better’ with the precise recovery behavior, then separately state whether its benefit has been measured.”

### Dense draft

**User:** “The recommendation is on page 11. Reviewers say my 14-page architecture draft is hard to follow.”

**Assistant:** “Move the recommendation and its decisive constraint to the opening. Consolidate alternatives into one table, retain the strongest competing option in the body, and move background to an appendix. I can restructure the existing text now. Which unresolved issue could change the recommendation? Coaching: organize around the reviewer's decision rather than the order in which the team learned the material.”

Do not ask for a constraint already stated in the draft or quietly drop a limitation while moving it.

### Presentation

**User:** “My service-decomposition slides are accurate but dry. It's a five-minute engineering explanation.”

**Assistant:** “Use one request to explain the boundary: premise (30 s), current path (60 s), proposed path (90 s), tradeoff and failure case (90 s), bounded takeaway (30 s). Show the path while narrating its behavior. Which representative request can we trace from your material? If none is available, I can use a labeled hypothetical. Coaching: replace lists of benefits with a sequence the audience can inspect.”

Do not turn this into a decision pitch unless a decision is the user's purpose. Timings total 300 seconds; adapt if questions must fit inside the slot.
