# Model, interview, and views

## Source of truth

Keep one versioned private JSON file per review. Top level: `version: 1`, `review` (title, period, audience), `evidence`, `nodes`, and `edges`. Keep graph IDs stable, not derived from positions or display names. Free-text statements should be printable without a dashboard.

| Object | Required content |
|---|---|
| Evidence | ID, kind (`artifact`, `interview`, or `observation`), source locator, excerpt or bounded observation. A release alone is not evidence somebody used it. |
| Work | Node ID, kind `work`, label, detail, state, and evidence IDs. Include role and collaborators when known. Use distinct work IDs even if the same artifact is cited. |
| Advance | Node kind `advance`. Describe the new ability or knowledge, not a duplicate of the work title. |
| Impact | Node kind `impact`. Describe who experienced what change under what scope. An expected outcome stays proposed. |
| Goal | Node kind `goal`. Name the priority and distinguish a proposed framing from one actually stated. |
| Edge | `from`, `to`, `relation`, `why`, `evidence`. Allowed: work `enables` advance, advance `contributes_to` impact, impact `supports` goal. For contributions that only work together, give incoming edges the same optional `joint_group` label and explain the relationship. |

Node state: `proposed` = hypothesis or missing record, `demonstrated` = delivered or tested capability, `observed` = scoped outcome in real use, `stated` = an explicitly documented or reported goal. Goals use proposed/stated; impact uses proposed/observed. All nonproposed nodes require evidence; observed impacts need at least one interview or observation and must state limits in detail. Owner statements can support owner-reported observations; don't treat those as independent confirmation. Edges may lack evidence during intake; an empty edge evidence list means tentative linkage, not zero effect. Optional `tags` are facets, not ownership or roll-ups. Do not assign numeric edge weights by default.

Trace each executive claim down to the exact set of work, capability and source locators. Distinguish “this removed steps for a specified group” from “this didn’t require administrator privileges on the tested path”; never imply removal of IT governance or savings numbers. “The tool ran on one developer machine” and “teams used it” belong in different claim states.

## Progression card (private Markdown, before the graph)

| Field | What to capture |
|---|---|
| Before | The previous approach or limitation. Keep existing platform capability and partner contributions visible. |
| First in scope | First for this team, tool or deployment path. Distinguish an adaptation from invention. |
| Turning point | Experiment or decision that changed direction; include what did not work if meaningful. |
| Lesson | The reusable principle or workflow the team kept, supported by evidence or labeled as interpretation. |
| Capability and unlock | A working ability and what it made possible next; use a dated reuse or corroborated use when available. |
| Boundary and credit | What the evidence does not prove, and who contributed where. |

Fictional example: A team could already build and publish desktop utilities. Its first app-managed update was not an invention; packaging the release steps into one reusable path let two other utilities adopt it. Release history supports repeatability, not department-wide adoption. Routine details of the notification belong in supporting notes, not the lead claim. Ask, if unresolved, which decision made the path portable beyond the original utility. Do not ask about the exact dialog or permissions unless that changed the engineering decision.

## Interview queue

Keep one private file with open, answered, deferred and skipped entries. Record the unresolved fact, what sources already cover, why the answer changes the story, and its provenance. Prefer questions like "What did the first attempt teach you that you carried into the next tool?" over implementation trivia. If a fact only narrows assurance for a side claim, omit or qualify that claim rather than prolonging the interview. Continue assembling progression cards from history without waiting. Do not propose an unsupported outcome merely to fill a column.

## Visualization choices

- **Default relationship view:** four columns and equal-weight links, color by layer or domain, mark proposed outcomes and tentative links, select a node to trace its ancestry and descendants. Keep one canonical node per ID and an evidence/detail pane. Filter by domain, claim state or goal as the inventory grows. No invented “impact scores.”
- **Executive Minto tree:** answer first, then two to four distinct outcome arguments and their best examples. A cross-cutting project may appear as a reference under multiple branches; deduplicate IDs in any counts. Do not force unrelated items under the strongest claim.
- **Sunburst/icicle:** useful to browse a single-parent *projection*, not as the original evidence map. Choose one primary parent for each leaf and retain secondary links in the detail panel; if wedge area counts items, label it as item count, not impact.
- **Sankey:** use only if links carry an additive, clearly defined flow and shared units are allocated exactly once. D3 Sankey uses link values for widths, so a semantic “contributes to” graph should use equal-width paths without claiming a flow.
- **Tech tree:** a useful separate dependency or chronology view using independently supported prerequisites. Do not treat chronology as a causal edge in the impact map.

References: [Barbara Minto's organizing concept](https://www.barbaraminto.com/concept), [D3 hierarchy](https://d3js.org/d3-hierarchy), [D3 Sankey](https://github.com/d3/d3-sankey). The included HTML is an offline, dependency-free starter for checking the story, not a D3 dashboard. For large portfolios start with a focused slice and keep the full catalog separately.
