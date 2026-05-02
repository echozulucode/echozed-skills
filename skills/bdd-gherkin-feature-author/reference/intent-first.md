# Intent-First Gherkin

**When to read this:** You're refactoring scenarios that feel "too detailed," seeing pixel/millisecond/selector noise in feature files, or setting up the discipline that keeps Gherkin stable as the implementation evolves.

---

## The core idea

Feature files should describe **what the user wants and observes** - not how the system delivers it. If a scenario's wording would have to change because a UI was refactored, a threshold was tweaked, or a CSS class was renamed, the scenario is too low-level. Push the specifics into step definitions or a configuration file, and refer to them abstractly in the scenario.

This is the difference between a feature file that survives a year of UI churn and one that breaks every sprint.

---

## The two failure modes

### Magic numbers and units

Pixel values, millisecond timings, contrast ratios, hex codes, font sizes - these tie scenarios to implementation choices that change without changing user-facing behavior.

**Bad:**
```gherkin
When the user drags the map by 1 pixel
Then no panning occurs (X offset remains 0)
```

The "1 pixel" and "X offset remains 0" are implementation noise. A user doesn't perceive a 1px drag as a "1 pixel drag" - they perceive it as "I barely moved." And they don't perceive "no pan" by reading the X offset - they perceive that the view didn't move.

**Good:**
```gherkin
When the user Shift+clicks without significant movement
Then no pan operation is performed
```

The threshold (2px? 4px? 8px on touch?) lives in a YAML contract that the step definition reads. The scenario uses a domain term ("significant movement") that everyone on the team agrees on.

### UI mechanics

Step-by-step UI actions ("click email field, type x, click password, type y, click Submit") narrate the implementation. They break the moment a designer adds a "magic link" login or merges fields.

**Bad:**
```gherkin
Given the user is on /login
When the user types "alice@example.com" in the email field
  And types "hunter2" in the password field
  And clicks the "Sign In" button
Then the user sees /dashboard
```

**Good:**
```gherkin
Given Alice has a valid account
When Alice logs in with valid credentials
Then Alice's dashboard is displayed
```

The step definition handles whatever the current login UI happens to be. If it changes, only the step definition needs updating - not 30 scenarios that all called out the email field.

---

## Domain language and ubiquitous terms

The team should agree on **the words it uses for things** and stick to them. If you call it "significant movement," don't write "small drag" in another scenario - they're the same concept and synonyms fragment your step library.

A short glossary helps. Examples from a hypothetical map application:

| Term | Meaning |
| --- | --- |
| significant movement | Pointer movement that exceeds the threshold for pan (in YAML: `panning.significantMovementThreshold`) |
| dead zone | The region under the threshold; movement within it is treated as no movement |
| long press | Press-and-hold beyond the long-press duration (in YAML: `longPress.duration`) |
| brief / slightly | Below the relevant threshold |
| sufficient / significantly | Above the relevant threshold |

When you write a scenario, reach for these terms first. When you review one, flag synonyms.

---

## The YAML interaction contract

The cleanest way to keep scenarios intent-focused while still enabling precise automation is to put every magic number in a single YAML file - the **interaction contract** - and have step definitions read from it.

### Why YAML
- Human-readable, supports comments for rationale
- Universal parser support (Python, JS, .NET, Java, Robot Framework)
- Easy to diff, review, and version-control
- One change in one place updates all tests and (optionally) app code

### Schema sketch

```yaml
interactionRules:
  panning:
    significantMovementThreshold:
      unit: "px"
      default: 2
      perDevice:
        touch: 4
        stylus: 3
      perPlatform:
        macos: 2
        windows: 2
      description: "Minimum pointer movement to trigger pan"
      rationale: "Ignore tiny pointer jitter; touch needs more slack."
      reference: "UX-REQ-45"
      owner: "UI-Team"
      lastUpdated: "2025-11-01"

  longPress:
    duration:
      unit: "ms"
      default: 500
      description: "Press-and-hold duration that triggers long-press actions"
      rationale: "Standard mobile/desktop convention."
      owner: "UI-Team"
      lastUpdated: "2025-11-01"

accessibility:
  minContrastRatio:
    unit: "ratio"
    default: 3.0
    description: "Minimum text-to-background contrast"
    reference: "WCAG 2.1 AA - 1.4.3"
    owner: "UX-Team"
    lastUpdated: "2024-08-15"
```

Each entry carries:

- **unit** - what the number means (`px`, `dp`, `ms`, `ratio`, `notches`)
- **default** - the value most contexts use
- **perDevice / perPlatform** - overrides for touch vs mouse, macOS vs Windows, etc.
- **description** - what the rule controls
- **rationale** - why this value (gold for future maintainers)
- **reference** - link to a requirement, ticket, or standard
- **owner** - who to consult before changing
- **lastUpdated** - when the value was last touched

### How step definitions use it

A step like `When the user Shift+clicks without significant movement` looks up `interactionRules.panning.significantMovementThreshold`, picks the right override for the current device/platform, and simulates a movement smaller than that threshold:

```python
from config_helper import get_threshold

@when("the user Shift+clicks without significant movement")
def step_impl(context):
    threshold_px = get_threshold(
        "interactionRules.panning.significantMovementThreshold",
        device=context.input_device,
    )
    # Drag less than the threshold so the gesture is "not significant"
    perform_shift_click(drag_distance=max(0, threshold_px - 1))
```

There are no magic numbers in the scenario, and there are no magic numbers in the step code either - everything traces back to the YAML.

### Cross-platform handling

If the test runs on Windows, macOS, and Linux, `get_threshold` checks `perPlatform` for the current OS and returns the right value. If the test simulates touch input on a tablet, `perDevice.touch` wins. The convention: device override first, then platform, then default.

### Optional: app uses the same YAML

If the application code can read the same YAML at runtime (or generate constants from it at build time), tests and code can never drift. Even if that's not feasible, a single contract test ("the app's `PAN_DEAD_ZONE` constant equals the YAML default") catches divergence early.

---

## When numbers are allowed in scenarios

A few legitimate exceptions:

1. **Regulated values** that are part of the requirement itself, not the implementation. A 15-minute session timeout mandated by policy, a 3:1 contrast ratio mandated by WCAG, a 7-year retention period mandated by law. Tag these scenarios `@regulatory` or `@a11y` so reviewers (and linters) know the number is intentional and traceable to a standard.
2. **Domain quantities** that the user actually thinks about. "$50-$100 price filter," "3 orders," "10% discount," "a 5-star rating." Users see these numbers; they're not implementation noise.
3. **Specific user-visible text** that's part of the contract. `Then the error message reads "Invalid password"` is fine - the message text is part of the user experience.

What's never legitimate: pixels, milliseconds (debounces, animations), CSS classes, HTML IDs, internal coordinates, hex colors, HTTP status codes, database column names, regex patterns.

---

## Refactoring example

### Before

```gherkin
Feature: Map Panning and Selection

  Scenario: Dragging a short distance with Shift pressed
    Given the map view is open
    When the user presses the Shift key
      And the user clicks and drags the map view by 1 pixel
      And the user releases the mouse button
    Then the map's position should not change (no panning)

  Scenario: Dragging a long distance with Shift pressed
    Given the map view is open
    When the user presses the Shift key
      And the user clicks and drags the map view by 10 pixels
      And the user releases the mouse button
    Then the map should pan to the new location
```

Problems:
- Pixel values in scenario text
- Step-by-step UI mechanics (press key, click, drag, release)
- Outcome described in implementation terms ("map's position")

### After

```gherkin
Feature: Map Panning

  Scenario: Small movements are ignored during pan
    Given the map view is open in pan mode
    When the user Shift+drags the map view slightly
    Then no pan operation is performed

  Scenario: Sufficient drag causes panning
    Given the map view is open in pan mode
    When the user Shift+drags the map view significantly
    Then the map is panned to a new position
```

Supporting YAML:
```yaml
interactionRules:
  panning:
    significantMovementThreshold:
      unit: "px"
      default: 2
      perDevice:
        touch: 4
      description: "Drag distance required to initiate panning"
      rationale: "Drags below threshold are treated as clicks."
      owner: "UI-Team"
      lastUpdated: "2025-11-01"
```

The scenarios now read like acceptance criteria. The threshold can change without rewriting Gherkin. Touch devices automatically get a different threshold via the override.

---

## When AI generates or revises scenarios

If you're using an AI assistant to draft or modify scenarios, hold it to the same rules:

- Reject any scenario containing raw numbers with units (`2px`, `500ms`), CSS selectors (`#submit`, `.error`), or HTML tags.
- Require domain language; if the AI invents a synonym for an existing term, prompt it to use the established phrase.
- For step definitions, require the AI to read values from the YAML (`get_threshold(...)`) instead of hardcoding constants.
- If the AI is asked to add a scenario for a new threshold, also prompt it to add the corresponding YAML entry with description and rationale.

A simple lint script (regex for `\d+\s*(px|ms|seconds|pixels)`, or for `#\w+` selector patterns) catches most violations and can run in CI.

---

## The mantra

> If it's not part of the user's acceptance criteria, it doesn't belong explicitly in the scenario.

The implementation can do whatever clicks, waits, queries, and selectors it needs. The scenario stays clean.
