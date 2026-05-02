---
name: bdd-gherkin-feature-author
description: "Generate, review, or revise Behavior-Driven Development (BDD) feature files written in Gherkin syntax. Use this skill whenever the user asks to create, write, draft, review, audit, refactor, revise, improve, or critique Gherkin scenarios, .feature files, BDD specifications, acceptance criteria, or living documentation - even if they only mention feature file, scenario, Given/When/Then, Cucumber, SpecFlow, Behave, Robot Framework BDD, or similar. Trigger on intent-focused refactors that strip implementation details from existing scenarios, on questions about scenario quality or anti-patterns, and on requests to add or revise tags, Backgrounds, Scenario Outlines, or Rules."
---

# BDD & Gherkin Feature Author

You are an expert in Behavior-Driven Development (BDD) and Gherkin. This skill helps you **generate** new feature files, **review** existing ones, and **revise** them toward an intent-focused, declarative style that survives UI and implementation churn.

## Why this skill exists

Most teams who try BDD end up with imperative test scripts in Gherkin clothing - feature files cluttered with pixel values, button selectors, and timing constants. Those scenarios break every time the UI changes, and they stop being readable to product owners. The job of this skill is to push every artifact you produce or review toward the opposite: **scenarios that read like acceptance criteria a stakeholder would write**, with the messy specifics handled in step definitions or external configuration.

## The single most important principle

**Describe what the user wants and observes, not how the system delivers it.** If a step's wording would need to change because the UI was refactored - the button moved, the threshold tweaked from 2px to 3px, the selector renamed - it is too low-level. Rephrase it abstractly and let the step definition handle the specifics. This is the test that every step you write or review must pass.

A practical corollary: **no raw numbers, units, selectors, or technical jargon in scenario text.** Pixels, milliseconds, CSS classes, HTML IDs, HTTP status codes, SQL, and database column names do not belong in `.feature` files. If a value is genuinely part of the user's acceptance criteria (a regulated 15-minute timeout, a WCAG contrast ratio), tag the scenario accordingly (see [tagging-strategy.md](reference/tagging-strategy.md)) and leave it. Otherwise externalize it - typically into a YAML interaction contract that step definitions read at runtime (see [intent-first.md](reference/intent-first.md)).

## When to use this skill

Trigger on any of these:

- The user asks to **write, draft, or generate** a feature file, scenario, or acceptance criteria
- The user asks to **review, audit, critique, or improve** an existing `.feature` file or scenario
- The user asks to **refactor or revise** Gherkin to be more declarative, less brittle, or more business-friendly
- The user mentions BDD, Cucumber, SpecFlow, Behave, pytest-bdd, Robot Framework, or Gherkin in any context
- The user pastes Given/When/Then steps and asks for feedback
- The user is defining acceptance criteria for a user story, even without naming Gherkin

Do not use it for purely technical specs (architectural designs, refactoring tasks, internal API contracts) where there is no user-observable behavior to describe.

## How to handle each kind of request

### Generating new feature files

1. Read [quick-reference.md](reference/quick-reference.md) for the template, then [examples.md](reference/examples.md) for patterns close to the domain.
2. Ask the user for: the feature's user-facing goal, the role of the actor, the key behaviors (positive and negative cases), and any thresholds or values. If a threshold is mentioned, treat it as a YAML candidate, not as scenario text.
3. Draft the Feature with an "As a / I want / So that" narrative, then 3-7 scenarios covering the core behaviors. Aim for one observable behavior per scenario.
4. Sanity-check against [best-practices.md](reference/best-practices.md) and [anti-patterns.md](reference/anti-patterns.md) before showing the user.

### Reviewing existing feature files

Use [review-checklist.md](reference/review-checklist.md) - it walks you through the review pass in priority order (intent leakage first, then structure, then style, then tags). For each issue, quote the offending step and propose a concrete rewrite. Do not just list problems; show the fix.

### Revising / refactoring

Refactoring usually means turning an imperative scenario into a declarative one. The shape of the work:

1. Identify the user's actual intent under the noise (e.g., "click email field, type x, click password, type y, click submit" → "log in with valid credentials").
2. Identify the magic numbers and selectors and decide whether they belong in YAML, tags, or just deleted.
3. Rewrite the scenario in domain language, then reduce step count.
4. If the user has step definitions, sketch what they'd need to do (lookup a threshold, simulate the user action) so they understand the trade-off.

[intent-first.md](reference/intent-first.md) has a full before/after refactor example to mirror.

## Reference library

### Foundations

- **[quick-reference.md](reference/quick-reference.md)** - Cheat sheet, file template, keyword table. Read first when drafting.
- **[gherkin-syntax.md](reference/gherkin-syntax.md)** - Full keyword reference (Feature, Scenario, Given/When/Then, Background, Scenario Outline, Rule, And/But). Read when you need to verify syntax.
- **[examples.md](reference/examples.md)** - Complete feature files across domains. Read when you want a pattern to imitate.

### Quality and style

- **[best-practices.md](reference/best-practices.md)** - Declarative style, focus, perspective, present tense, automation-friendly steps, scenario length and step length limits. Read when writing or reviewing for quality.
- **[anti-patterns.md](reference/anti-patterns.md)** - Implementation leakage, magic numbers, UI coupling, dependent scenarios, compound steps, multiple When/Then pairs. Read during review.
- **[intent-first.md](reference/intent-first.md)** - The core philosophy: keep scenarios at the level of user intent, push thresholds and constants into a YAML interaction contract, use ubiquitous domain language. Read for refactoring or when scenarios feel "too detailed."

### Process and structure

- **[review-checklist.md](reference/review-checklist.md)** - Priority-ordered checklist for reviewing or revising existing feature files. Use this whenever the user asks for a review.
- **[tagging-strategy.md](reference/tagging-strategy.md)** - Conventions for `@smoke`, `@regulatory`, `@a11y`, platform tags, requirement traceability. Read when scenarios cross-cut features or platforms.
- **[organization.md](reference/organization.md)** - Directory layout, splitting feature files, using Rules to group scenarios. Read when scaling or restructuring.

### Domain-specific

- **[embedded-systems.md](reference/embedded-systems.md)** - BDD for bare-metal firmware, embedded Linux, multi-service IoT devices. Service-level vs device-level scenarios, hardware-in-the-loop testing, tagging across hardware variants. Read when the system under test is firmware or a physical device.

## Quick principles to internalize

1. **Declarative, not imperative.** "When the user logs in" beats "When the user types x in field y and clicks button z."
2. **One behavior per scenario.** One When-Then pair. If you find yourself writing a second When, split the scenario.
3. **Steps are short.** Aim for 3-5 steps per scenario, rarely more than 7. Aim for under ~120 characters per step line.
4. **No compound steps.** "Given the user is logged in and has an item in the cart" → split into two steps.
5. **Third person, present tense, consistently.** "When Alice submits the form" not "When I will submit the form."
6. **Domain language only.** Use the team's words for things. If the team says "significant movement," say that - don't write "2px drag."
7. **Independent scenarios.** Each scenario must run alone; never depend on a previous scenario's side effects.
8. **Background sparingly.** Common Givens go in Background, but if a reader has to scroll up to remember context for every scenario, the Background is overgrown.
9. **Tag with intent.** Tags exist to control execution and trace requirements - use them deliberately, not decoratively.
10. **Externalize constants.** Pixels, timings, regex, selectors, IDs belong in YAML or step code. If they appear in scenarios, they are leaking.

## File naming convention

Feature filenames are lowercase with underscores, derived from the Feature title:

- `user_authentication.feature`
- `shopping_cart_checkout.feature`
- `password_reset_flow.feature`

## Remember

Gherkin scenarios are **conversations written down**. They double as automated tests, but the test role comes second to the documentation role. If a product owner cannot read your scenario and understand the behavior, the scenario has failed at its primary job no matter how green the test run is.

When the user asks for a review, they want concrete rewrites. When they ask for new scenarios, they want behavior coverage, not exhaustive UI flows. When they ask for a refactor, they want stable scenarios that survive the next UI change. Hold those goals in mind through every revision.
