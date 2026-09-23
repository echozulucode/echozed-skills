# Primary-source examples

Read only the cards relevant to the user's communication problem. These are a purposive library of observable strategies, not a ranking of speakers or evidence that a strategy improves audience outcomes. All links were opened and the stated text inspected on **2026-09-23**. Publication dates below are those displayed by the source; undated living pages may change. Section names and distinctive content descriptions are locators, not invented video timestamps. No recordings were watched for this library, and rendered diagram geometry was not inspected.

The **sequence** describes the source. **Transfer (interpretation)** is this skill's proposed application. Borrow the approach, not another author's anecdotes, measurements, voice, or authority. Technical examples are historical communication specimens; independently validate commands and architecture advice before reuse.

| Need | Start with |
|---|---|
| Resolve an apparent technical contradiction | 1 |
| Make a bounded architectural recommendation | 2, 9 |
| Explain how a design problem develops | 3 |
| Teach through a diagnostic question | 4 |
| Build a new mental model from a concrete mechanism | 5 |
| Orient readers without a dramatic story | 6 |
| Improve an incident account without inventing certainty | 7 |
| Write an executable tutorial with minimal narrative | 8 |

## 1. Martin Fowler: distinguish before debating

**Source:** [Microservices and the First Law of Distributed Objects](https://martinfowler.com/articles/distributed-objects-microservices.html), 13 August 2014. Inspected article body. **Locator:** opening apparent contradiction; product price/availability example; final uncertainty paragraphs before Further Reading.

**Sequence:** A reader's challenge introduces the issue. Fowler distinguishes distributed objects from microservices, explains local versus remote calls through a batching example, then considers distribution costs and contrary experience. The ending leaves architectural judgment conditional on incomplete evidence.

**Transfer (interpretation):** For a blog challenging a familiar rule, first identify which definition or scope differs. Make the mechanism concrete before arguing the recommendation. Finish by stating what the evidence cannot settle. This offers conceptual tension without inventing a crisis or protagonist.

**Avoid when:** The reader needs a decision immediately. Put the decision first and move this reasoning underneath it. Do not convert the historical examples into current comparative proof.

## 2. Martin Fowler: recommendation with visible exceptions

**Source:** [Monolith First](https://martinfowler.com/bliki/MonolithFirst.html), 3 June 2015. Inspected article body and notes. **Locator:** opening numbered observations; paragraphs on service boundaries; final counterargument and tentative conclusion.

**Sequence:** Reported experience motivates a preference. The article supplies two reasons, explores several implementation paths, acknowledges a competing position, and limits confidence in the available anecdotes. A footnote qualifies the assumption that any monolith can later be decomposed.

**Transfer (interpretation):** Give a technical recommendation a visible reasoning chain: observed pattern, relevant constraint, options, contrary case, confidence boundary. Preserve the exception that could change the reader's decision. A useful coaching question is: which condition would make your preferred option inappropriate?

**Avoid when:** Anecdotes are being presented as a controlled comparison. Preserve their evidence type; this post does not establish a universal architecture rule. For a short decision memo, compress the paths into an options table. Card 1 is a verified companion for reasoning about distribution costs.

## 3. Sandi Metz: a recognizable sequence, then a repair

**Source:** [The Wrong Abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction), 20 January 2016. Inspected article body. **Locator:** numbered programmer sequence, steps 1–8; three-step repair following the discussion of sunk costs.

**Sequence:** Metz states a provocative principle, depicts a generalized pattern of abstraction accumulating conditional behavior, explains the pressure to preserve existing work, and gives a concrete way to reconsider the design.

**Transfer (interpretation):** Use a compact scenario to make a mechanism recognizable, then move quickly to the action the reader can take. Distinguish this generalized teaching pattern from a documented historical incident. When coaching, ask which change in requirements made the original model stop fitting; that detail may carry more explanatory value than a colorful scene.

**Avoid when:** The scenario would flatten materially different cases into one moral. Preserve necessary conditions and alternatives. Do not treat the source's forceful phrasing as evidence that every conditional signals a bad abstraction, or present its illustrative programmers as the user's colleagues.

## 4. Julia Evans: question, observation, explanation

**Source:** [A swiss army knife of debugging tools: talk & transcript](https://jvns.ca/blog/2016/09/17/strange-loop-talk/), 17 September 2016. Inspected the author's approximate written transcript, specifically configuration-file and slow-program examples. The author explicitly says it was written without rewatching the talk.

**Locator:** transcript passage about choosing between `.bashrc` and `.bash_profile`; subsequent three slow programs.

**Sequence:** A practical question motivates a tool. The text supplies just enough operating-system explanation, observes output, and interprets it. Later examples distinguish superficially similar performance symptoms. Tool limitations remain visible.

**Transfer (interpretation):** For a tutorial or teaching presentation, organize each demonstration around one diagnostic question and an observable result. Ask the author for the actual output and what would disconfirm the explanation. A small genuine uncertainty can supply curiosity without withholding operational guidance.

**Avoid when:** Writing an urgent runbook. Give the procedure directly. This inspection supports the written explanatory sequence, not claims about live timing, gestures, audience reaction, or demonstration success.

## 5. Martin Kleppmann: familiar system to changed mental model

**Source:** [Turning the database inside-out with Apache Samza](https://martin.kleppmann.com/2015/03/04/turning-the-database-inside-out.html), 4 March 2015. Inspected opening through replication and transition to secondary indexes. This is an edited, expanded transcript of the Strange Loop 2014 talk.

**Locator:** three-tier architecture introduction; first example, replication; shopping-cart update and logical-log explanation.

**Sequence:** A familiar architecture exposes a conceptual problem. A shopping-cart change grounds replication, then the account distinguishes a mutation instruction from the enduring fact of a change. The text promises to return to that distinction after other examples.

**Transfer (interpretation):** Introduce the existing mental model, trace one concrete operation, name the new abstraction, and reuse that operation when increasing complexity. Ask which example can remain consistent across sections.

**Avoid when:** The audience needs a migration decision and its risks immediately. A teaching progression cannot substitute for those facts. [The author's Øredev page](https://martin.kleppmann.com/2015/11/05/database-inside-out-at-oredev.html), dated 5 November 2015, provides further-study video and slide links; only its page text was inspected, not that performance.

## 6. C4: scope and audience without a dramatic arc

**Sources:** [System context diagram](https://c4model.com/diagrams/system-context) and [Container diagram](https://c4model.com/diagrams/container), official C4 documentation, undated living pages. Inspected explanatory text and scope/audience sections; diagram rendering not evaluated.

**Locator:** Scope, Primary elements, Supporting elements, Intended audience; Container diagram Notes.

**Sequence:** The documentation establishes a system's surroundings, then offers a view inside its boundary. Each page explicitly names what belongs in the view and who it serves. The container page separates deployment concerns from its own scope.

**Transfer (interpretation):** This is a **minimal-narrative model** for architecture orientation. Choose the reader's question and level of detail before drawing or narrating. Use a diagram plus a short explanation of the relevant boundary; a personal anecdote is unnecessary. The container page is verified further study after context.

**Avoid when:** A static structural view must explain event order, failure propagation, or the reason for a decision. Add the appropriate behavioral view or decision rationale instead of making one diagram answer every question.

## 7. Google SRE: compare the account, preserve the evidence

**Source:** [Postmortem Culture: Learning from Failure](https://sre.google/workbook/postmortem-culture/), Site Reliability Workbook, chapter 10. Inspected Case Study, Bad Postmortem and critique, plus Good Postmortem through root causes. Chapter publication date not independently established; example incident dated 11 August 2014.

**Locator:** Missing context, Key details omitted, Animated language; Good Postmortem's impact and uncertainty statements.

**Sequence:** A maintenance incident is explained, a deliberately poor account is criticized, then the improved account exposes impact, mechanism, and limits in the data. The source says some names are fictionalized and sensitive values replaced.

**Transfer (interpretation):** Coach by comparing one weak passage with a repair and explaining the reader's lost information. Build incident sections around evidence and contributing conditions, not blame or a hero. Preserve estimated and unknown values as such.

**Avoid when:** The facts do not establish the cause. Do not import this case's causal certainty into an unresolved incident. Do not fill the source's redactions with plausible numbers or treat altered names as independently verified identities.

## 8. Kelsey Hightower: verification carries the tutorial

**Sources:** [Kubernetes The Hard Way](https://github.com/kelseyhightower/kubernetes-the-hard-way) and its [Smoke Test](https://github.com/kelseyhightower/kubernetes-the-hard-way/blob/master/docs/12-smoke-test.md), living repository. Inspected README and smoke-test text on the access date; no commit pin or original publication date established; commands not executed.

**Locator:** README Target Audience and Labs; Smoke Test Data Encryption, Deployments, Port Forwarding, and Services.

**Sequence:** The README states the learning purpose and boundaries. The lab names a capability, gives a command, shows expected output, and explains what to inspect. It explicitly limits a service option when an integration is absent.

**Transfer (interpretation):** This is a **minimal-narrative model** for technical instruction: purpose, action, observation, interpretation. Completion evidence provides progression. Ask for prerequisites and success checks before asking for an anecdote. Preserve conditions next to the affected step.

**Avoid when:** A production runbook is required. The source expressly frames the result as a learning environment, not production readiness. Transfer its explanatory pattern, not unvalidated commands or version assumptions.

## 9. Michael Nygard: demonstrate the document form itself

**Source:** [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), 15 November 2011. Inspected full article text. **Locator:** Context, Decision, Status, Consequences, Experience Report.

**Sequence:** The article identifies the problem of missing decision rationale, proposes small decision records, specifies their contents and lifecycle, then states consequences. Its own organization demonstrates the form being proposed. The experience report labels the early basis for the author's observations.

**Transfer (interpretation):** A third **minimal-narrative model**: an artifact can teach through its own structure. For an ADR, keep forces, decision, status, and positive, negative, and neutral consequences findable. Ask what future maintainers must know to reconsider the choice. This can coexist with a brief answer-first summary when the present reader needs one.

**Avoid when:** The objective is a complete system description or an unmade decision is being narrated as settled. Match status to actual agreement. The reported experience is practitioner feedback, not measured proof that this format improves decision quality.

## Using these cards in coaching

Select one relevant example and identify the transferable move in one sentence. Then demonstrate that move using the user's facts, preserving unknowns. If no authentic example fits, use direct explanation or a clearly labeled synthetic teaching case. Do not claim the user's outcome will match the source, and do not make reading the library a prerequisite for receiving a useful draft.
