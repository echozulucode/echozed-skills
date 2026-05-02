# Tagging Strategy

**When to read this:** You're deciding how to tag scenarios, your suite has cross-cutting concerns (regulated values, accessibility, platform variants), or you need to control which scenarios run in which CI lane.

---

## What tags are for

Tags (the `@tag` syntax that goes above a `Feature:` or `Scenario:`) earn their keep when they do at least one of:

1. **Control execution** - run only `@smoke` on every commit, only `@e2e` nightly
2. **Link to requirements** - `@REQ-1234` or `@JIRA-5678` for traceability
3. **Signal special handling** - `@regulatory` permits hardcoded numbers that linters would otherwise flag
4. **Mark scope or context** - `@windows`, `@touch`, `@admin-only`

If a tag doesn't do any of those, it's clutter. Resist the urge to add `@important`, `@v1`, `@authored-by-bob`.

---

## Conventions

- **Lowercase, hyphen-separated.** `@dark-mode`, not `@DarkMode` or `@dark_mode`. Consistency matters because tags are usually filtered with literal string matches.
- **No duplicates.** If you have `@payment` and `@payments` and `@billing`, pick one and update everything.
- **Document the vocabulary.** Maintain a short tag reference (in the project README or wiki) so new contributors know what each tag means.

---

## The standard tag set

These tags appear in most well-organized BDD suites. Adapt the list to your project's needs but keep it small.

### Execution control

| Tag | Meaning |
| --- | --- |
| `@smoke` | Quick sanity-check subset; run on every commit |
| `@regression` | Full coverage suite; run on every PR or nightly |
| `@e2e` / `@integration` | Slow end-to-end tests; run nightly or on demand |
| `@manual` | Cannot be automated; filtered out of automated runs |
| `@wip` | Work-in-progress; skipped by default |
| `@flaky` | Known intermittent failure; quarantined while being fixed |

### Special handling

| Tag | Meaning |
| --- | --- |
| `@regulatory` | Scenario contains values mandated by law or policy (15-min timeout, retention period). Linters allow numbers in tagged scenarios. |
| `@a11y` | Accessibility-related; may include WCAG-mandated values like contrast ratios. |
| `@security` | Security-sensitive behavior; may need extra review or restricted environments. |
| `@destructive` | Modifies shared state in ways that need cleanup or isolation. |

### Scope and context

| Tag | Meaning |
| --- | --- |
| `@windows`, `@macos`, `@linux` | Platform-specific scenario; filter execution to matching environments |
| `@touch`, `@mouse`, `@stylus`, `@keyboard` | Input-modality-specific |
| `@mobile`, `@desktop` | Form-factor-specific |
| `@admin`, `@guest`, `@premium` | User role for the scenario |
| `@HWv1`, `@HWv2`, `@baremetal`, `@linux-build` | Hardware or build variant (embedded contexts) |

### Traceability

| Tag | Meaning |
| --- | --- |
| `@REQ-<id>` | Links to a requirement document or backlog item |
| `@JIRA-<id>` / `@LINEAR-<id>` | Links to a tracking-system ticket |
| `@spec-1.4.3` | Links to a section of an external spec (e.g., WCAG 2.1, ISO 26262) |

---

## Tag placement

Tags can live above the `Feature:` (apply to every scenario in the file) or above an individual `Scenario:`.

```gherkin
@payments
Feature: Refund Processing
  As a customer service agent
  I want to issue refunds
  So that customers can be reimbursed

  @smoke @regression
  Scenario: Full refund on a valid order
    ...

  @regression
  Scenario: Partial refund splits funds across original payment methods
    ...

  @manual @regulatory
  Scenario: Refund rejected after 90-day window
    ...
```

Tags applied to the Feature stack with tags applied to Scenarios.

---

## When numbers are allowed because of a tag

The `@regulatory` and `@a11y` tags exist mainly so that scenarios containing specific numeric values can pass a linter that otherwise blocks raw numbers. The number is in the scenario because **the number itself is part of the contract**.

```gherkin
@regulatory @REQ-SEC-12
Scenario: Session times out after 15 minutes of inactivity
  Given the user has been inactive for 14 minutes
  When 1 more minute passes without activity
  Then the user is logged out
    And the user is redirected to the login page
```

```gherkin
@a11y @spec-WCAG-1.4.3
Scenario: Body text meets minimum contrast ratio
  Given a page rendered in default theme
  Then the body text has a contrast ratio of at least 4.5:1 against its background
```

The `@regulatory` and `@a11y` tags signal to the reviewer (and the linter) that the number is intentional and traceable. Without the tag, the same scenario should be rewritten to use abstract language and push the value into YAML.

---

## Tags and CI integration

Most BDD runners support tag expressions. A few common patterns:

```bash
# PR pipeline: fast subset
cucumber --tags "@smoke and not @flaky"

# Nightly: full regression except WIP and manual
cucumber --tags "@regression and not @wip and not @manual"

# Mac-only lane
cucumber --tags "@macos or not (@windows or @linux)"
```

Document which tag expressions each pipeline uses so contributors know how to opt scenarios in or out.

---

## What to avoid

- **Tag soup.** A scenario with `@smoke @regression @e2e @critical @v1 @important @auth` says nothing useful. Pick the tags that matter.
- **Tags as comments.** "@bob-fixed-this-2024" is not a tag; it's a comment that should be in the commit history or the scenario name.
- **Inconsistent vocabulary.** `@a11y` in one file, `@accessibility` in another - pick one.
- **Forgetting to retire tags.** When `@wip` becomes ready, remove the tag. When a hardware variant is sunset, remove `@HWv1`. Stale tags lie about the scenario.

---

## Quick decision tree

Before adding a tag, ask:

1. **Does it control which scenarios run in CI?** → Yes, add it.
2. **Does it link to a requirement, ticket, or external spec?** → Yes, add it.
3. **Does it grant the scenario a special handling rule (linter exemption, restricted env)?** → Yes, add it.
4. **Does it describe a platform, role, or context the scenario only applies to?** → Yes, add it.
5. **None of the above?** → Don't add it.
