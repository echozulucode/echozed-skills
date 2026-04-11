# Issue Register

Use a single YAML issue register at `docs/issues.yaml` unless the user explicitly wants a different
layout. Keep it easy to scan, easy to diff, and easy for an agent to update during active work.

## Recommended Shape

```yaml
version: 1
project: "PROJECT_NAME"
updated: YYYY-MM-DD
issues:
  - id: ISSUE-20260410-001
    title: "Short issue title"
    category: bug
    severity: medium
    priority: p2
    confidence: medium
    scope: local
    observed: |
      What actually happened.
    expected: |
      What should have happened.
    trace_link: "path/to/file.ts:42 or commit/abc123"
    status: investigating
    next_action: "Run the failing path with added logging."
    resolution: null
    lesson: null
    history:
      - timestamp: 2026-04-10T15:00:00Z
        note: "Issue created during debugging."
```

## Required Fields

- `id`
- `title`
- `observed`
- `expected`
- `trace_link`
- `status`
- `next_action`
- `history`

These fields keep the register useful even when capture has to happen quickly.

## Optional Fields

- `category`
- `severity`
- `priority`
- `confidence`
- `scope`
- `resolution`
- `lesson`

Add these when they materially improve triage or phase-gating.

## Status Values

Use a small status set:

- `open`
- `investigating`
- `blocked`
- `resolved`
- `wont_fix`
- `duplicate`

## Operating Rules

- Append new history entries with ISO timestamps; do not silently discard earlier context.
- Preserve IDs once assigned.
- Prefer minimal diffs; update only the issue entry you are touching.
- Link to concrete evidence whenever possible.
- If crucial information is missing, capture what is known and note the gap rather than inventing
  facts.

## Triage Guidance

- Severity describes impact. Priority describes urgency.
- Use `scope: systemic` when the issue affects multiple prompts, modules, or workflows.
- Before delivery or release-style milestones, check for unresolved `critical` or `high` severity
  issues.

## When To Create Lessons

When an issue is resolved and the fix reveals a reusable pattern, copy the takeaway into
`docs/lessons.yaml` and link back to the source issue in the lesson entry.
