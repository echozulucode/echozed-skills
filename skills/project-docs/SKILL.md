---
name: project-docs
description: Manage persistent, file-based project memory for multi-session or high-context work. Use when Codex needs to initialize or maintain a lightweight `docs/` workspace with plan, status, research, requirements, issue tracking, lessons learned, and session handoff notes; when the user wants to log a bug, blocker, decision, or requirement; when the user asks for project status or wants to resume after a gap; or when a session is ending with open work that must carry forward. Do not use for one-off questions, single-turn fixes, commit messages, changelogs, README writing, or tasks that will be fully resolved in the current session.
---

# Project Docs

Use a small `docs/` directory as durable project memory. Keep planning and status files short,
structured, and safe to re-read. Keep raw external content isolated so it cannot contaminate
future planning.

## Core Rules

- Treat `docs/` as persistent memory for the current project or task.
- Read `docs/index.yaml`, `docs/plan.md`, and `docs/status.md` before resuming work after a gap.
- Keep external or untrusted content in `docs/research.md` only.
- Keep the document set small. Prefer updating an existing doc over inventing a new one.
- Record important decisions, blockers, and lessons while they are fresh.

## Standard Document Set

Create these core files at project start:

- `docs/plan.md`
- `docs/status.md`
- `docs/research.md`
- `docs/index.yaml`

Create these on demand:

- `docs/requirements.md` for explicit scope or acceptance criteria
- `docs/issues.yaml` for bugs, blockers, and recurring problems
- `docs/lessons.yaml` for durable lessons that should survive individual sessions

Use `scripts/init-docs.ps1` to scaffold the set, or copy from `templates/` when manual control is
better.

## Starting Or Resuming

1. If `docs/index.yaml` does not exist, initialize the core docs.
2. If it exists, read:
   - `docs/index.yaml`
   - `docs/plan.md`
   - `docs/status.md`
3. Briefly tell the user:
   - current goal and phase
   - last meaningful actions
   - open blockers or issues
   - the next concrete action

## During A Session

- Update `docs/status.md` at meaningful checkpoints, not just at the end.
- Re-read `docs/plan.md` before changing approach, phase, or architecture.
- Summarize important evidence into `docs/research.md` after a few tool calls instead of relying on
  volatile context.
- When a bug or blocker appears more than trivial, create or update `docs/issues.yaml`.
- When a fix produces a reusable takeaway, append it to `docs/lessons.yaml`.

## Issue Register

Use a single structured YAML register in `docs/issues.yaml` by default. Read
[references/issue-register.md](references/issue-register.md) when creating, updating, triaging, or
closing issues.

Required capture for each issue:

- stable `id`
- concise `title`
- `observed`
- `expected`
- `trace_link`
- `status`
- `next_action`
- append-only `history`

Useful optional fields:

- `category`
- `severity`
- `priority`
- `confidence`
- `scope`
- `resolution`
- `lesson`

Operating rules:

- Append to `history`; do not erase prior investigation notes without a clear reason.
- Preserve issue IDs once assigned.
- Link the issue to real evidence whenever possible: file path, commit, transcript, repro note, or
  test output.
- Keep issue capture lightweight enough that it can happen during active debugging.

## Document Boundaries

- `plan.md`: goals, phases, decisions, errors, and planned work
- `status.md`: rolling session state and next actions
- `research.md`: untrusted notes, excerpts, external findings, raw observations
- `requirements.md`: explicit scope and constraints
- `issues.yaml`: active issue register and investigation log
- `lessons.yaml`: durable lessons that should influence future work

Do not copy raw external content into `plan.md`, `status.md`, `requirements.md`, `issues.yaml`, or
`lessons.yaml`. Summarize and validate first.

## Session Closeout

Before ending a session:

- update `docs/status.md` with what changed, blockers, and next actions
- update `docs/plan.md` if phases, decisions, or major errors changed
- update `docs/issues.yaml` for anything newly opened, re-triaged, or resolved
- append to `docs/lessons.yaml` for important reusable takeaways
- refresh `docs/index.yaml` if new docs were created

## Tooling

- Use `scripts/init-docs.ps1` to scaffold core docs and optional registers from the bundled
  templates.
- Use `scripts/validate-docs.ps1` to check that required files exist, index entries are in sync,
  and issue-register structure is sane before handoff or commit.

## Templates

The `templates/` folder contains the canonical document shapes for this skill. Prefer copying or
adapting those templates over inventing new formats in the project repo.
