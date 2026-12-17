# Build, review, and prove the page is editable

Use this after choosing the pattern. Consult the running build for tool names, arguments and availability. Do not replay a saved wire payload into an unknown build.

## 1. Write a small page spec

Record the audience, the one idea the page should communicate, its final viewing size, and what should be obvious at a glance and after a brief read. List the actual states or entities and relationships before drawing. Mark conditional edges with the trigger and name failure and recovery paths. For real claims, capture evidence or label uncertainty. Sketch the central view, supporting regions and one reading order. For a [dense sheet](recipe-dense-design-sheet.md), state the question each panel answers and assign cross-panel IDs; define at least two readback cases. Use one visual hierarchy; reinforce color with labels, shape, weight, or line style.

## 2. Build in reviewable passes

- **Skeleton:** set page size, title, broad regions and theme. Prefer kept layouts and fitted text before fixed coordinates. Check page bounds early. Fixed positions are appropriate when spatial fidelity is the requirement.
- **Meaning:** fill the primary content first. Name objects by role and purpose. Use components for repeated structures and test the longest instance. Ensure visible labels and object semantics agree.
- **Connections:** choose natural sides or ports. Give each arrow a verb, state transition, or condition. Put callouts beside what they explain. Avoid routes through cards, especially sections that the router may not treat as obstacles.
- **Polish:** fix defects at the layout, component or routing rule first. Get a fresh revision after a conflict or human edit. If multiple passes expose the same failure, reduce content or change the composition rather than shrinking text or moving ten objects by hand.

## 3. Check three views independently

| View | Inspect | A clean result can still miss |
| --- | --- | --- |
| Engine | Last transaction warnings; clipping, overflow, undrawn items, overlaps, crowded routes | Connectors through sections; imported art can flood a capped warning list |
| Picture | Final reading size and each region: alignment, awkward instance wrapping, leader tips, label clearance, contrast, reading order | A convincing image may encode a wrong dependency |
| Meaning | Trace successful and failed scenarios; confirm visible labels match inventory and facts match the brief | A file that draws today may fail when edited |

Use the build's preview and object-query tools, or CLI warnings and inventory where available. On an art-heavy page, try a separate scratch preview with the art hidden to isolate geometry defects; restore it for the real check. Note intentional overlaps. If visual inspection was unavailable, do not say it passed.

## 4. Test the saved page

1. Save a new native .opd, reopen in a fresh process, then export from the saved file.
2. In a separate verification copy, grow a key label or insert a step in a kept layout. Reopen and export it. Check bounds, actual movement or fitted sizing, and the semantic endpoints of affected connectors. For dense sheets, also change a rule or variant with multiple references; update each affected view and compare unrelated ones. A longer label that still fits without movement is not proof of reflow. Confirm the original is unchanged.
3. If asked for interchange, check draw.io support on the installed build. Open the actual export in the intended editor and inspect native shapes, labels and connectors. Report lossy elements; do not imply a Visio or draw.io round trip.

Deliver the native source and requested exports. Note a specific defect you corrected, checks passed, and what's unverified. Tool-call count and zero warnings do not prove a reader understood the result.
