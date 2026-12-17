# Dense design sheets: one story, several coordinated views

Use this for a game, product or technical design that must carry enough detail to make or review decisions. A one-page design is not necessarily a one-diagram page. A standalone diagram still fits when the user asks only for a flow, a topology or a small mechanism.

For scope bands and print-versus-screen defaults, use [density and medium](density-and-medium.md).

## Let the user steer without making them author the brief

- Establish the reader, the main question, intended reading medium/size, and facts or constraints that must survive. Honor an explicit request for a smaller scope, a visual style or a different centerpiece. Ask one focused question only when the answer changes the center, a consequential rule, or whether the target page can carry the detail. Otherwise proceed with a reversible panel plan and say what you assumed.
- For fictional concept design, propose specific, labeled options so the user has something to react to. For existing products and technical systems, preserve sourced behavior and terminology, separate proposals from reality, and mark missing values or relationships as open. A plausible invention is not a spec.
- For a substantial sheet, settle the content before polishing: write the takeaway, sketch the reading order, name each panel's question, and list what readers must be able to trace. Surface a tradeoff only if it matters; do not demand preapproval for every panel.

## Compose around a dominant view

1. Give the most space and visual weight to the mechanism, spatial layout, or journey that answers the main question. Choose that view over a hero illustration when the illustration cannot explain behavior. In a game map, tie actions to actual places; distinguish movement from the loop that advances game time.
2. Place supporting views next to the part they explain: a matrix for comparable attributes, named personas or roles for meaningful behavior differences, a state/decision diagram for rules that change what is allowed, a representative image for what a scenario looks like, and a tiny worked path for a difficult rule. Avoid same-size dashboard tiles and repeated prose.
3. Use one vocabulary and stable short labels across views. Bind panels by proximity and light cross-references such as “W2 • Rain” or “R2 • Queue cap”; avoid connecting every panel to everything. Use consistent alignment, comparable columns, and predictable panel headings. A blank cell must mean something: unknown, not applicable, or deliberately empty.
4. Show repeated scenario views at the same viewpoint and scale where comparison matters. Preserve landmarks; change only the visual features that show the relevant difference. Put a caption on each, not just a tint. Style is welcome when it helps the reader understand what changes; decorative art yields space to meaning.
5. Fit for the delivery size. Plan margins, gutters, a readable label/body type scale and table row heights before drawing. For print, try 10–12 pt body at final physical size as a starting point, then check the actual export. For screen, check the intended viewport and declared zoom; keep the main path visible at fit-to-page and the detail comfortably readable at the promised reading scale. Widen columns, shorten repeated labels, rearrange, or use a larger sheet if appropriate. Move secondary detail to the companion source before shrinking required rules. This is guidance, not a numerical guarantee.
6. **For screen-first work, design for two reading scales.** Fit-to-page should communicate the topic, dominant view, major regions and how to navigate; it need not make every cell readable. Set a useful detail zoom and use the extra canvas for real decisions, fixture/part views, behavior, units, values or exceptions rather than bigger labels and empty tiles. Use section names and landmarks to find the right area after zooming. Prefer a technical plate, annotated map, field guide or working design board over a slide deck layout.

## Pick support by domain, not by template

| Domain | Main view | Supporting views | Trace before delivery |
| --- | --- | --- | --- |
| Game design | Loop on a play-space map, encounter, or state progression | Weather/mode matrix, named customer types, matched scene views, economy/decision rules with playtest status | Follow a normal case and an exception from condition to player choice, rule and outcome |
| Software or product | One user action or input from entry to outcome through meaningful ownership boundaries | Role or journey snapshots, interface/state matrix, failure/recovery, acceptance examples | Work a concrete success and a failure; show who owns the decision and what the user sees |
| Embedded software | Boundary view tracing stimulus to output across task, queue/device and hardware boundaries | Interface table with direction/units, timing or sequence inset, operating modes, watchdog/fault/recovery sourced from the design | Follow one sample or command end to end and a stale/invalid/fault case; never guess rates or deadlines |
| Electrical overview | Functional power/signal paths and relevant connectors or domains | Net/interface table, labeled signal or power classes, operating modes, authoritative schematic cross-reference | Follow source to load and the applicable return/reference; label off-sheet links, distinguish junctions from crossings, and don't invent pinouts/ratings |
| Controls model | Reference, controller, plant, measurement/feedback and any relevant disturbances or mode selection | I/O with units and sign, rates when known, modes/limits, timing, fault/transition scenario | Walk one normal operating case and one limit/mode transition; distinguish command from measurement and review sign, units, direction and time base |

Do not imply a conceptual overview is a verified schematic, runnable simulation, or safety analysis. Cite source model/document and revision for authoritative values when available. For general diagramming, use just the views that serve the question.

## Acceptance

- **Glance:** could a new reader point to the central story and say what changes?
- **Read:** can they compare two cases without mentally rescaling or hunting for definitions? Can they find the rule that explains the different outcomes, including the exception?
- **Inspect:** are names, quantities, arrows, states, units and panel references consistent? Does each panel add information? Can the page be read at the declared output size without clipping, guesswork or color-only meaning?
- **Revise:** change one rule that affects multiple views. Verify all affected views change and unrelated ones do not. Do not treat a polished picture, an AI review, or zero geometry warnings as evidence of human comprehension.

## Research behind the recommendations

- [Stone Librande: One-Page Designs](https://gdcvault.com/play/1012356/One-Page) and [Simulating a City, One Page at a Time](https://gdcvault.com/play/1017708/Simulating-a-City-One-Page): bounded visual explanations for game systems. Use the approach, not copied art or slides.
- [Edward Tufte: Envisioning Information](https://www.edwardtufte.com/book/envisioning-information/): micro/macro reading, layering, and small multiples inform the overview/detail hierarchy and like-for-like scenario panels.
- [C4 notation guidance](https://c4model.com/diagrams/notation): scope/title, consistent notation, and meaningful relationship labels support independent reading. Adopt these ideas without forcing C4 onto every sheet.
- [MathWorks: Signal flow in Simulink models](https://www.mathworks.com/help/simulink/mdl_gd/maab/db_0141signalflowinsimulinkmodels.html) and [KiCad: Schematic Editor](https://docs.kicad.org/master/en/eeschema/eeschema.html): preserve meaningful signal direction and connectivity conventions, rather than styling all engineering interconnects like generic process arrows.

The center/support layout, review questions, and type starting points are this skill's recommendations, not findings that those sources have validated for OnePage.
