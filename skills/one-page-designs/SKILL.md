---
name: one-page-designs
description: Choose, structure, or review a single-sheet visual design for game mechanics, software and product behavior, or general diagrams. Use when a team needs a map, loop, anatomy, or process it can understand without a live explanation. Independent of any editor.
---

# Design on one sheet

First decide what the sheet lets one audience understand, explain, or decide. Pick one governing story, even when the design needs several coordinated views. If essential details need scrolling, a table the reader must query, or formal requirements and exceptions, use a companion artifact instead of shrinking the sheet. The page is a useful view, not the authority for every underlying fact.

For a game or product concept, embedded software, electrical or controls design, default to a **zoomable working design board** when the scope warrants it: prioritize the main story at fit-to-page; let readers zoom into serious design detail, including useful original or cleared artwork, tables, rules and exceptions. Do not impose a slide or print-size default on a screen-first board. One page is a scope boundary, not a demand for minimal content. Use the [dense design sheet guide](reference/dense-design-sheets.md) for composition, user steering and domain review. For a standalone diagram, stay focused.

Use [density and medium defaults](reference/density-and-medium.md) to choose a focused diagram, working sheet, system board, or reference plate, then check the actual viewing distance for screen or paper. Default to a 17 × 11 in landscape (tabloid) vector document for actual-size reference and review copies. Larger plotter paper is optional output, not a reason to enlarge the master.

## Select the central visual structure

| Brief | Put at the center | Support it with | Acceptance |
| --- | --- | --- | --- |
| Game mechanic or encounter | Player loop, state transition, or route decision | Rules, variants, personas, feedback, reset or progression as needed | A reader can trace success and recovery from one choice |
| Software or product behavior | One action or datum from trigger to result | Ownership boundaries, handoffs, failure and recovery | A reader can name what owns the decision and what happens on failure |
| Embedded, electrical or controls overview | Trace the key data, power, or control path with clear boundaries | Interface/units, modes, timing or sample views from the source | A reader can trace normal and exception behavior without inventing links |
| General diagram | An ordered flow, topology, or comparison | Labeled arrows, a legend, units where useful | Every route ends at the intended endpoint and is intelligible without color |
| Annotated training or runbook | One original object or actual procedure | Numbered callouts, stop conditions, one learning check | A reader can explain or perform the next safe step without narration |

Use the [pattern selector](reference/pattern-selector.md) to distinguish a loop from a flow, a state machine from a procedure, or a topology from a timeline.

## Compose and test

1. Write a plain-language thesis and sketch the reading path before styling the page. Group neighbors by meaning, not by what fits.
2. Make the main idea visible at a glance. Use the next reading layer for choice and flow; let detail type carry rules only if it remains comfortably readable at the intended detail zoom or physical viewing distance.
3. Show relationships with verb labels or line styles as well as color. Numerals should explain design behavior, not decorate a status dashboard.
4. Ask an unfamiliar reader to name the main idea after a glance and explain the key choice and its consequence after a brief read. Trace one failure branch yourself. Revise the design if the reader needs narration. These are practical checks, not claimed research thresholds.
5. Identify implemented behavior, proposals, and open questions. Keep citations for material facts and exceptions, and leave detailed evidence in a companion artifact. Only use owned or cleared artwork; recreate the reasoning in your own examples rather than duplicating an existing slide or illustration.

For editing in the OnePage application, use `onepage-page-builder` where available. Inspired by [Stone Librande's one-page design practice](https://www.stonetronix.com/gdc-2010/); this portable guide is an independently worded adaptation, not a reproduction of the slides, artwork, or research bundle. Design heuristics here are not universal performance claims.
