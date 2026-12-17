# Choose density by the reader's job and the destination

Pick **scope** and **reading medium** separately. Size is not scope: a small mechanic can need large type on a wall, and a dense architecture board can stay usable on a laptop through zoom. Use these as defaults unless the user names the emphasis, medium, or readability requirements. Ask one focused question only if the answer materially changes the design; otherwise declare a reversible default.

## 1. Pick the scope before drawing

These support counts are planning prompts, not minimums, maximums, or scoring criteria. A half-page state table may carry more information than a dozen tiny cards.

| Scope | Default shape | Meaningful depth | Examples |
| --- | --- | --- | --- |
| **Focused diagram** | One main view; often no insets, sometimes one or two | One behavior, key choice, comparable variant, or recovery/exception when it matters. Use art only when space, form, or recognition carries meaning. | One game mechanic, one API handoff, a state transition, a single timing figure |
| **Working design sheet** | One primary view plus roughly two to four distinct supporting views | Show enough states, interfaces, cases, and evidence to review the feature or subsystem. Walk a normal case and a materially different case through all relevant panels. | A level or feature, a product journey, embedded data flow with timing/I/O and fault handling, one control loop with limits |
| **System or concept board** | Main map, loop, or system view plus roughly four to eight groups if useful | Show how different actors, operating modes, rules and subsystems interact. Add comparison studies, concrete cases, and decisions that change what gets built. Use more than one reading depth. | Lemonade Stand game concept; a product family; a coherent embedded, power, or controls overview |
| **Reference plate** | Diagram and indexed detail, not necessarily a hero image | Give each dense label a lookup target, define symbols and units; cite the authoritative model/schematic and revision. Separate a functional overview from documents that specify actual wiring, geometry, safety or timing. | Connector map, wiring overview, state-transition matrix, controls interface plate |

**Increase detail** when a condition changes a decision, an interface needs traceability, a failure is easy to overlook, or the artwork explains a real design difference. **Stop** when material repeats, answers a second unrelated question, cannot be found or read at the target scale, or only belongs in a complete source inventory. Use a named companion sheet or source link rather than hiding essential logic. C4's [diagram guidance](https://c4model.com/diagrams) similarly favors choosing only levels that add value; these scope bands are OnePage heuristics, not C4 rules.

## 2. Choose the medium and reading distances

**Default handout and canvas:** Author the standard editable vector document at 17 × 11 in landscape (tabloid). Keep it readable and easy to reference at actual size; use stable region IDs and a revision/date. Use normal printer margins only; do not reserve a notes area. Digital readers can zoom into vector detail without changing page size. For a larger wall copy, enlarge that same vector page uniformly to fit the plotter’s imageable area, retaining aspect ratio. Use a custom screen-only master or a separate print composition only when the brief warrants it.

| Destination | At a glance | At reading distance |
| --- | --- | --- |
| Screen-first | Fit-to-page: title, mechanism, landmarks, where details live | At a named zoom/view, read every required rule, value, unit and exception without hunting. Zoom is expected. |
| Desk print / 17 × 11 in landscape by default | Whole sheet on the desk | Start around 10–12 pt for normal reading at final physical size; choose table styles by proof, not by number alone. |
| Plotter, close-up working board | Roughly 4–6 ft: recognize the title, main path and region names | Roughly 1–2 ft: start around 18–24 pt for dense detail; use 24–32 pt readily for shared main labels/rules. Test the smallest required text and thinnest lines. |
| Plotter, group readout | Ask which labels/data everyone must read without walking up | Start around 24–36 pt for text read around 3 ft; at 4–6 ft try 36–48 pt or more for the key labels read at that distance. Reserve close-up type only for detail the group does not need to follow. |

These are *starting sizes at final output*, not accessibility guarantees. Poster guidance from [KU Leuven ICTS](https://admin.kuleuven.be/icts/english/research/dissemination/sciposter/poster-sw-print) distinguishes main content from close details, and the [University of Chicago Library](https://guides.lib.uchicago.edu/researchposters/text) starts body text at 24 pt at approximately 3 ft. Our working-board ranges adapt those ideas; actual contrast, font proportions, line weight, lighting and readers matter. Title and landmarks need not carry the entire body of information at a distance.

If presentation and individual close-up conflict, use the same content in a zoomable source and a separately sized print view rather than making one layout do both badly. A fixed-size technical drawing is not permission to stretch to fill. Proof before calling it plotter-ready.
