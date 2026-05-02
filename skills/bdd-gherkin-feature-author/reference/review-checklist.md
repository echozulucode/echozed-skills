# Feature File Review Checklist

**When to read this:** The user asks you to review, audit, critique, or revise existing Gherkin feature files. Use this as the spine of your review pass.

---

## How to run a review

A good review proposes **concrete rewrites**, not just a list of complaints. For each problem you find, quote the offending step verbatim, name the issue, and write the corrected step. Group findings by priority - intent leakage is more serious than perspective inconsistency.

Review in this order. Earlier passes catch the most damaging problems; later passes are polish.

1. Intent leakage (the scenario is too tied to implementation)
2. Structural issues (multiple behaviors, dependent scenarios, ordering)
3. Style and consistency
4. Tags and organization
5. Test pyramid fit

---

## Pass 1: Intent leakage

These are the issues that make scenarios brittle and unreadable. Catch them first.

- [ ] **No raw numbers with units in scenario text.** Scan for patterns like `\d+\s*(px|pixel|ms|millisecond|seconds?)` and `\d+\s*x\s*\d+`. Each hit is a candidate for a YAML interaction contract entry. The scenario should refer to the concept abstractly ("significant movement," "long press," "brief delay").
- [ ] **No CSS selectors, HTML IDs, or class names.** Patterns to scan: `#\w+`, `\.\w+-\w+`, words like `display:`, `margin`, `padding`, `width`, `height`, `<div>`. These are implementation noise.
- [ ] **No HTTP status codes, SQL fragments, or API response schemas.** `200 OK`, `SELECT *`, `JSON schema validates` belong in API tests, not Gherkin.
- [ ] **No step-by-step UI mechanics.** "Click email field, type x, click password field, type y, click Submit" → "log in with valid credentials." Ask: would this scenario need to change if the UI was redesigned but the behavior stayed the same? If yes, it's too low-level.
- [ ] **Outcomes described in user-observable terms.** "X offset remains 0" → "no panning occurs." "isLoggedIn flag is true" → "the user's dashboard is displayed."
- [ ] **Domain language is consistent.** Synonyms ("small movement" vs "tiny drag") for the same concept fragment the step library. Pick one term per concept.

**Exception:** Numbers tied to a regulatory requirement or accessibility standard can stay if the scenario is tagged `@regulatory` or `@a11y`. See [tagging-strategy.md](tagging-strategy.md).

---

## Pass 2: Structure

- [ ] **One behavior per scenario.** A second `When` after a `Then` means split the scenario.
- [ ] **Strict Given-When-Then order.** Setup → action → observation. No interleaving.
- [ ] **No compound steps.** "Given the user is logged in and has an item in the cart" → split into two `Given` steps.
- [ ] **Independent scenarios.** Each scenario must run on its own. If a scenario starts with no Given and assumes leftover state from a previous scenario, that's a bug.
- [ ] **Step count is reasonable.** Target 3-5 steps per scenario, rarely more than 7. A 12-step scenario almost always means multiple behaviors are mashed together.
- [ ] **Step lines are short.** Roughly under 120 characters. Long step lines usually carry detail that should be removed or pushed into a step parameter.
- [ ] **Background carries only universally-shared setup.** If only some scenarios in the file need a particular Given, it doesn't belong in the Background. If the Background has more than 3-4 steps, scenarios become hard to read in isolation.

---

## Pass 3: Style and consistency

- [ ] **Third person, present tense, throughout.** "When Alice submits the form" not "When I submit the form" and not "When Alice will submit the form."
- [ ] **Scenario titles describe the behavior, not just the situation.** "User sees an error message on incorrect login" beats "Login error" or "Test 12."
- [ ] **Feature title and narrative are clear.** A short "As a / I want / So that" block helps readers grasp the feature's purpose.
- [ ] **Test data is meaningful.** "Alice with a 10% off coupon" beats "user1 with code XYZ."
- [ ] **Outcomes are specific.** "Then the user sees 5 search results, each containing the word 'camera'" beats "Then results are displayed."
- [ ] **Consistent terminology with the rest of the suite.** If other features call them "orders," don't switch to "purchases" here.

---

## Pass 4: Tags and organization

- [ ] **Tags pull their weight.** Each tag should control execution, link to a requirement, or signal special handling. Decorative tags (`@important`, `@v1`) are noise.
- [ ] **Special-case scenarios are tagged appropriately.** Regulated values → `@regulatory`. Accessibility-related → `@a11y`. Platform-specific → `@windows`, `@macos`, `@linux`, `@touch`. Slow integration tests → `@integration` or `@e2e`.
- [ ] **Feature file size.** 5-20 scenarios is the sweet spot. More than 20: split by sub-feature, by `Rule:`, or by user role.
- [ ] **File name matches feature.** `user_authentication.feature` for `Feature: User Authentication`.
- [ ] **Directory structure matches business domain.** Group by feature area, not by technical layer.

---

## Pass 5: Test pyramid fit

- [ ] **Scenarios cover behaviors, not boundary values.** If you see scenarios for 1px, 2px, 3px movements, that's unit-test territory. The Gherkin should have one scenario for "small movements are ignored" and one for "sufficient movement is honored." The exact threshold lives in YAML and is verified by a unit test.
- [ ] **No scenarios duplicate API or unit test coverage.** Gherkin acceptance tests should be the small set at the top of the pyramid, not a parallel test suite.
- [ ] **Slow scenarios are tagged or separated.** Long device-level integration tests should not run on every commit.

---

## Output template for a review

When you report findings to the user, structure it like this:

```
## Critical issues (intent leakage)

1. `Scenario: Small movements are ignored` line 8
   Issue: pixel value in scenario text
   Current: `When the user clicks and drags the map view by 1 pixel`
   Suggested: `When the user Shift+clicks without significant movement`
   Fix in YAML: add `interactionRules.panning.significantMovementThreshold` (default: 2px, touch override: 4px)

## Structural issues

2. `Scenario: Coupon application` lines 14-19
   Issue: two When-Then pairs - this is two scenarios
   Suggested: split into "User with valid coupon receives discount" and "User with expired coupon sees error"

## Style polish

3. Multiple scenarios mix "I" and "Alice" perspectives
   Suggested: convert all to third person with named actors

## Tags and organization

4. The 25-scenario `payments.feature` is hard to navigate
   Suggested: split by `Rule:` (`Free trial`, `Paid subscription`, `Refunds`) or into separate files
```

For larger reviews, consider sorting findings by severity and showing the top issues first. The user usually wants the highest-leverage rewrites, not an exhaustive list.

---

## Quick smell test

If a single one of these is true, the scenario probably needs work:

- The scenario contains a number followed by `px`, `ms`, `seconds`, or `pixels`
- The scenario contains `#`, `.classname`, `<tag>`, or quotes around a CSS property
- The scenario has more than 7 steps
- The scenario has two `When` keywords
- The scenario starts with "I" and another scenario in the same file uses a third-person actor
- A reader cannot tell what the scenario verifies from its title alone
- The scenario depends on a previous scenario having run
- A change to the UI (button label, layout) would force the scenario to be rewritten

When in doubt, ask: **would this still read correctly in 12 months after the UI has been redesigned?**
