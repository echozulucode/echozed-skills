# Pick a brief before drawing

Choose the first mode that fits. Pick the decision or behavior the page must explain, not the
number of panels it can hold. These are starting patterns, not required templates.

## 1. Game design (default for a game brief)

**Use for:** core loops, level beats and routes, state machines, progression, or a mechanic pitch.
**Hero:** the player's repeated action and the feedback that changes the next decision. For a
level, use the route with landmarks and decision points instead of forcing a loop.
**Support:** for a complete game design, combine the main map or loop with variant tables, comparable representative views, named personas, and rules that explain choices and outcomes. For a narrow mechanic, one support panel may suffice. Mark hypotheses
as playtest questions; use original, owned or licensed art.
**Check:** can a reader walk through one success and one failure or reset without narration?
The arrows must match the actual rules; don't close a loop just to make it look good.
**Starter:** “Make a one-page game design for Lantern Courier. Pick up a light, choose a lit
detour or a darker shortcut, deliver it, and unlock the next route. An extinguished light sends
you back to the last checkpoint. Show the loop, the tradeoff and the reset. Do not invent tuning.”
Read [Game-design recipe](recipe-game-one-pager.md); for a complete layout and flow, see [Lemonade Stand](../examples/lemonade-stand/atlas/README.md). For a focused illustrated tabloid handout, see [Lantern Courier](../examples/lantern-courier/README.md).

## 2. Software and product development

**Use for:** architecture and data flow, a product concept, user journey, or a design tradeoff.
**Hero:** follow one concrete user action or data item from trigger through outcome. Show the
ownership boundary that matters; distinguish current behavior, proposals and open questions.
**Support:** constraints, failure or fallback path, key interfaces, and acceptance behavior.
**Check:** can someone trace the happy path, say what owns each decision, and tell what is unbuilt?
**Starter:** “Show how an offline sensor log becomes an operator report. Trace one record across
capture, local storage, review and export. Label invalid-input handling and show proposed items
as proposed.” Use [architecture](recipe-architecture-blueprint.md) or
[how-it-works](recipe-how-it-works.md). Do not infer behavior from repository names.

## 3. General diagramming

**Use for:** the single-page flows, swimlanes, context diagrams, handoff maps and topologies
you might otherwise draw in Visio or draw.io. Clarify native-editable or interchange requirements
up front. Do not promise VSDX/draw.io round-trip or treat PDF/PNG/SVG as the native source.
**Hero:** one reading direction, a semantic label for each entity and a verb or condition on
each meaningful edge. Use lanes only for true ownership boundaries.
**Check:** trace every branch to its handoff, merge or end. Verify endpoint and direction,
greyscale readability, and inspect routes even when collision counts are zero.
**Starter:** “Draw a swimlane for author → reviewer → publisher. Review either approves
publication or returns changes to the author. No invented tools or approval tiers.”
Use [how-it-works](recipe-how-it-works.md) or [architecture](recipe-architecture-blueprint.md).

## Optional specialties

- **Embedded, electrical and controls design:** center the signal, power or data path; use supporting interfaces and units, operating modes, timing or sequence, and a credible fault case. Use the [dense sheet recipe](recipe-dense-design-sheet.md). Distinguish a conceptual overview from a sourced schematic or model; never fill unknowns with plausible numbers.

- **Annotated anatomy and training:** one owned hero image or vector, short numbered callouts,
  real endpoints, and a quick check the learner can do. [Hero callouts](recipe-hero-callouts.md)
  covers the composition. A route or leader can be wrong even if it does not collide.
- **Decision or runbook sheet:** give one decision or procedure, the precondition, small number
  of steps, stop/rollback condition, and how to verify success. Separate an established
  procedure from a proposal. [How-it-works](recipe-how-it-works.md) gives the structure.

Common finish: use the live server's instructions and schemas, run the skill's verification loop,
review the picture at actual reading size, save the editable `.opd`, and export from the saved file.
For a deliberate no-write review, do not save or export over existing files.
