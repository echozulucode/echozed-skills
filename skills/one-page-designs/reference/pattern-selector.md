# Pick a diagram from the reader's question

| Reader's question | Pick | Avoid when | What to trace |
| --- | --- | --- | --- |
| What does the player repeat, and why? | Core loop | The action ends and does not return; use a flow | Lead action, feedback, real return condition |
| What changes allowed behavior? | State machine | States are only numbered procedure steps | Trigger, source state, next state, reset |
| What happens next, and who receives it? | Flow or swimlane | Ownership adds no information; remove lanes | One success and one return, stop or escalation |
| What is connected and who owns it? | Context diagram or topology | Temporal order matters more; follow one message | A labeled crossing of a boundary, including direction |
| Which combinations differ? | Matrix | There is one route or a single obvious decision | One intersection, exception, meaning of a blank |
| Where is the part or place? | Annotated anatomy or map | Position does not carry meaning | Landmark, actual callout target, next action |

Default to the fewest relationships a reader needs. Split the page if the same arrow must mean different things, if required labels cannot stay legible, or when a second audience needs a different entry point. Keep labels consistent across views. Do not invent timing, ownership, or transitions to fill space.

Game: show the goal and consequential choice before tuning. Software and products: follow one event across a boundary and give the unhappy path the same care. General diagrams: fix direction, label, and endpoint before decorating.
