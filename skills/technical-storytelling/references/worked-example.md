# One case, three communication jobs

This entire case is **synthetic teaching material**. Its system, counts, timings, decisions, and constraints are invented; none represents a real organization or measured engineering benefit. It is a new fixture informed by the source research, not a reproduction of that report's numerical example.

Read this to see how the same evidence changes shape across an ADR, blog, and presentation. Copy the reasoning pattern, not the facts.

## Shared fact sheet

| ID | Synthetic case fact or explicit status |
|---|---|
| F1 | Checkout currently performs inventory confirmation, commits an order, then waits for a synchronous notification-provider call before returning success. A notification error after commit can leave the client uncertain whether the order succeeded. |
| F2 | A synthetic diagnostic dataset contains 100 successful checkout requests collected in one 30-minute test at a fixed offered load. Each request has exactly one non-overlapping, sequential notification call. Arithmetic mean checkout duration is 500 ms; arithmetic mean notification-call duration is 120 ms across those same 100 requests. These are means, not percentiles. Failed requests are excluded. |
| F3 | In a separate synthetic 30-day operational incident record, three of seven checkout incidents involved degraded notification-provider behavior. “Involved” does not establish sole cause or a preventable-incident count. |
| F4 | Orders and notification intent must commit together in the existing relational database. A new datastore is disallowed for this proposal. Notification may arrive later; inventory confirmation must remain synchronous. |
| F5 | Platform and application teams jointly propose a transactional outbox: write order and notification intent in one database transaction, then dispatch notification asynchronously. Proposed status only; no approval or deployment is established. |
| F6 | Asynchronous dispatch permits repeated attempts and duplicate delivery. Consumers must be idempotent; outbox backlog, retry behavior, and cleanup need operational ownership. Delayed notifications are an accepted proposed tradeoff. |
| F7 | Alternatives are retaining the synchronous call, a best-effort asynchronous call without durable intent, and publishing directly to a separate broker after the order commit. The latter two leave an unaddressed crash window between committing the order and recording/sending notification intent. A broker alone does not make the database write and publication atomic. |
| F8 | No after-change measurement exists. Retry policy, owner assignments, numerical acceptance thresholds, and workload representativeness remain undecided. The proposed next action is approval to design a limited pilot, not approval for broad rollout. |

The 120/500 ratio is 24% of the **sum of observed request durations in this successful-request sample**, because the same count appears in both means. It is not a share of p95, a population-wide estimate, or a predicted 24% latency improvement. Avoid the ratio if it adds little. The incident record and test dataset have different collection windows and populations.

## Architecture decision record

**Weak opening:** “As distributed systems evolve, we must embrace event-driven architecture. The outbox will eliminate notification incidents and make checkout 24% faster.”

Problems: an unsupported universal premise, a promised reliability outcome, and conversion of a sample timing ratio into a causal prediction. The decision and its status are unclear.

**Improved ADR excerpt — synthetic case**

### Proposed decision

Approve design of a limited pilot that moves notification delivery behind a transactional outbox in the existing database. Keep inventory confirmation synchronous. Broad rollout is outside this decision; no after-change results exist.

### Context and drivers

Checkout currently waits for notification after committing the order. A provider error can therefore leave the client uncertain about an order that already exists. We need to preserve atomic recording of the order and notification intent without introducing a new datastore.

In the synthetic 100-request successful-checkout test, mean notification-call duration was 120 ms and mean checkout duration was 500 ms. These observations identify work in the current request path; they do not predict the pilot's effect. In a separate 30-day record, notification-provider degradation was involved in three of seven checkout incidents. That association does not show all three would be prevented.

### Options

| Option | Relevant consequence |
|---|---|
| Retain synchronous notification | Preserves the current design and provider dependency in checkout completion. |
| Best-effort asynchronous call | Removes waiting but leaves notification intent vulnerable to a crash after order commit. |
| Direct broker publication after commit | Does not by itself close the gap between database commit and publication. |
| Transactional outbox | Records order and intent atomically in the existing database; requires asynchronous processing and duplicate-safe handling. |

### Consequences and open work

The platform and application teams propose the outbox jointly. Notifications may be delayed or repeated. Consumers must be idempotent, and backlog, retry, and cleanup responsibilities must be assigned. Before executing a pilot, define retry policy, workload, and numerical acceptance thresholds. No throughput, latency, or incident reduction is claimed.

**Why this works:** The requested decision comes first. Evidence explains attention to the problem without promising a result. Constraints, alternatives, collaboration, and consequences remain reviewable. A chronological discovery story would add little to this reader's job.

## Technical blog

**Weak passage:** “We learned the hard way that synchronous calls never scale. After switching to events, our checkout became fast and reliable.”

Problems: invented lived experience, an unsupported general rule, and an outcome the fact sheet explicitly lacks.

**Improved blog excerpt — synthetic case**

### An order can succeed while checkout looks unsuccessful

Consider a synthetic checkout path: confirm inventory, commit the order, call a notification provider, then return success. If the last call fails, the order may already exist even though the client did not receive success. The interesting boundary is between committing the order and completing the client's request.

A best-effort asynchronous notification removes the wait, but creates another question: what happens if the process stops after committing the order and before sending the notification? Publishing to a broker after the commit leaves the same gap unless another mechanism addresses it.

A transactional outbox addresses the recording gap. The order and notification intent are written in the same database transaction; a dispatcher delivers the notification later. In this example that fits the constraint against a new datastore. Inventory confirmation still remains in the synchronous path.

The boundary moves, and so does the operational work. Repeated attempts can duplicate delivery, consumers need idempotency, and someone must own backlog, retry behavior, and cleanup. Notifications can arrive later. This is a proposal from the platform and application teams, not a report of a completed rollout.

The synthetic diagnostic test gives a reason to investigate: notification calls averaged 120 ms within checkout requests averaging 500 ms, across 100 successful requests at a fixed offered load during 30 minutes. It does not establish a future speedup or represent failed requests. Separately, provider degradation appeared in three of seven incidents over 30 days; it was not established as their sole cause.

The next step is to design a limited pilot with explicit workload, retry policy, owners, and acceptance thresholds. The bounded lesson is that durable intent and successful delivery are different promises. An outbox can help make the first atomic with an order; it still leaves the second to an asynchronous system whose behavior must be designed and evaluated.

**Why this works:** A concrete failure possibility motivates the mechanism. The alternative exposes what the outbox is meant to address. The ending teaches a distinction rather than announcing an unobserved victory. No personal anecdote is needed.

## Five-minute architecture presentation

Audience: reviewers deciding whether to approve design of a limited pilot. This is a synthetic slide-and-speaker outline, not a finished timed script. Rehearsal is needed. The segments total exactly 300 seconds; Q&A is outside this slot.

| Time | Spoken message | Visual | Transition |
|---|---|---|---|
| 0:00–0:35 (35 s) | “Approve design of a limited outbox pilot for notifications. Keep inventory synchronous. We have no after-change results.” | Proposed decision, scope, and status in three short lines; label the case synthetic. | “Here is the boundary we want to change.” |
| 0:35–1:20 (45 s) | Walk inventory → order commit → provider call → success. Explain that provider failure after commit can leave the client uncertain. | One request path with the commit point highlighted. | “Our observations justify investigation, not a promised result.” |
| 1:20–2:00 (40 s) | State the 100 successful requests, 30-minute test, fixed offered load, and 500 ms/120 ms arithmetic means. Separately state three of seven incidents involved provider degradation over 30 days. Failed requests are excluded from timings; involvement is not sole cause. | Two clearly separated evidence panels with population/window labels. No projected improvement chart. | “Any alternative must also preserve notification intent.” |
| 2:00–2:50 (50 s) | Explain atomic order-plus-intent commit in the existing database, followed by asynchronous dispatch. Compare the crash gap in best-effort sending and direct post-commit broker publication. | Before/after sequence with transaction boundary; concise alternatives strip including the synchronous option. | “Durability does not remove the delivery work.” |
| 2:50–4:10 (80 s) | Discuss delayed delivery, duplicate-safe consumers, backlog, retries, and cleanup. Name platform/application collaboration. Separate the defined design from undecided owners, retry policy, workload representativeness, and numerical thresholds. | Two columns: proposed consequences and unresolved pilot design. | “Those open items define the next decision.” |
| 4:10–5:00 (50 s) | Restate approval to design a limited pilot, with owner assignment, retry policy, workload, and acceptance criteria as design outputs. No rollout approval or measured benefit is asserted. | Decision request plus next design outputs. | End with the decision request; invite questions afterward. |

**Weak slide:** “24% faster. Three incidents prevented. Event-driven transformation.”

**Improved slide:** “Design a limited notification-outbox pilot. Preserve atomic order and intent. Evaluate delivery behavior before rollout.”

**Why this works:** The request is available immediately. Words explain behavior while diagrams show relationships. Timing gives real space to consequences and open work. The evidence panel preserves its limited populations instead of turning numbers into sales claims.

## Cross-medium preservation check

Each transformation preserves proposed status, existing-database constraint, synchronous inventory, real alternatives, team attribution, duplicate/delay costs, and absent after-change evidence. The ADR optimizes a decision; the blog explains a mechanism; the talk allocates attention and time. If an adaptation loses a material constraint or upgrades uncertainty, repair it even if the prose is more compelling.
