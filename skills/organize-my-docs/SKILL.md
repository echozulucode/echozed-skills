---
name: organize-my-docs
description: Reorganize, consolidate, and maintain EXISTING software documentation into a structured 4-layer model that separates authoritative project truth from temporary AI drafts. Trigger whenever the user wants to organize, clean up, consolidate, restructure, or tidy scattered, messy, or stale markdown across a repo — e.g. "organize my docs", "clean up the docs folder", "consolidate the markdown spread across the repo", "sort these random .md files" — and also when you notice scattered markdown that should be consolidated even if the user does not say "docs". It may create supporting structure (ADRs, doc-map.yaml, indexes), but do NOT trigger merely to author one new document (a single ADR, architecture, component, interface, or README) or to scaffold docs for a brand-new empty project. Not for project status/issue tracking (use the project-docs skill), code/docstring docs, API-reference generation, or summarizing a file. Compatible with project-docs; preserves its files in place.
---

# Organize My Design Docs

Organize, create, and maintain structured software design documentation using a scalable 4-layer model, separating authoritative project truth from temporary AI output. This skill reorganizes **documentation only** — never source code — and never moves anything until the user has approved a written plan.

---

## 1. Non-negotiable safety rules (read first)

This skill rearranges files in someone's repository. That is inherently risky, so these rules come before everything else. When anything below conflicts with a later section, a reference file, or a template, **these rules win.**

### Reference precedence

- **SKILL.md is authoritative.** If any file in `references/` or `templates/` appears to contradict this document, follow this document. (Reference files give background and examples; they are not licenses to bypass the safety rules.)
- **Never use git.** Do not run `git mv`, `git add`, `git commit`, or any other git command to perform the reorganization. Use plain file operations (`mv`, `cp`, `mkdir`) so the user can review the diff and decide for themselves when and how to commit. The *only* exception is if the user explicitly asks you to use git.
- **Never delete — always archive.** Never run `rm`, `Remove-Item`, or any delete operation on a user's file. When a file should leave its current location, move it to `/docs/archive/`, preserving its relative path where practical. This keeps history recoverable.

### What you must never touch

| Category | Examples | Rule |
|---|---|---|
| Entry-point files | `README.md`, `quick-start.md` | Stay in root, never moved or renamed |
| IDE/agent context files | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CURSOR.md`, any `*_CONTEXT.md` in root | Stay in root — IDEs read them from there |
| project-docs files | `docs/plan.md`, `docs/status.md`, `docs/index.yaml`, `docs/issues.yaml`, `docs/lessons.yaml`, `docs/research.md`, `docs/requirements.md` | Stay in `docs/` (see §3 compatibility) |
| Source code | `.rs`, `.js`, `.ts`, `.py`, `.go`, `.c`, configs like `.toml`/`package.json`, and **any directory containing them** | Never moved, renamed, or deleted |
| BDD feature files | `*.feature` | Never moved, modified, or deleted |
| Vendored / external dirs | `ref/`, `reference/`, `external/`, `vendor/`, `node_modules/`, `target/`, `dist/`, `build/` | Never reorganized |
| Anything in `.gitignore` | build outputs, caches, secrets | Never reorganized |

**Why these exist:** entry points and IDE context files are integration points users and tools expect in fixed places; moving source breaks builds and imports; project-docs owns its own files; vendored and gitignored content is not ours to rearrange.

### When unsure, stop and ask

If you cannot confidently classify a file, or a file looks like it might contain a mix of authoritative and source content, do not move it. List it under "ambiguous" in the plan (§4) and let the user decide. Err toward leaving things where they are.

---

## 2. Four actions for every file

A common failure mode is treating "organize" as "move everything." Most real docs do not want a blind move. For each candidate file, choose **one** of:

- **Keep** — file stays exactly where it is (e.g., a `src/parser/README.md` that documents code in place, a root `README.md`). Use this as the default when in doubt.
- **Move** — relocate the file as-is to its proper layer, because it is already a single-purpose authoritative or procedural doc (e.g., `BUILD.md` → `docs/build.md`).
- **Extract** — the file mixes concerns (a root `README.md` holding architecture + setup + usage, or a source README with embedded design notes). Copy the useful content into a new authoritative doc, and leave the original in place *or* archive it. Never destroy the source of an extraction.
- **Archive** — the file is obsolete, superseded, or a historical log (e.g., `PHASE_2_COMPLETE.md`). Move it to `/docs/archive/`. Extract any lasting lessons into an ADR or `decisions.md` first.

Prefer **keep** and **extract** over aggressive **move**. The goal is better-organized, trustworthy documentation — not a tidier-looking root at the cost of broken links and lost context.

---

## 3. Authority hierarchy & project-docs compatibility

Documentation is organized by **authority** — how much an AI agent or developer should trust it:

- **HIGH (project truth):** `/context/`, `/design/adr/`
- **MEDIUM (design notes):** `/design/components/`, `/design/interfaces/`, `/design/features/`
- **PROCEDURAL (high authority for operations):** `/docs/`
- **LOW (drafts, unreviewed):** `/ai/`

**Golden rule:** AI-generated content starts in `/ai/drafts/`. After review, promote validated content into `/context/`, `/design/`, or `/docs/`, then move the superseded draft to `/docs/archive/`. (Research outputs live in `/docs/research/`.)

### Compatibility with the project-docs skill

This skill coexists with **project-docs**, which owns specific files in `docs/`. Never reorganize them (see §1 table). In particular:

- **Requirements precedence:** if `docs/requirements.md` exists under project-docs conventions, treat it as the current source of truth. Do **not** move or duplicate it into `context/requirements.md` unless the user approves migration. The same applies to `docs/research.md`. When both a `docs/` and a `context/` version exist, name the conflict in the plan and ask which is authoritative rather than guessing.

---

## 4. Workflow

Follow this order. **Never move a file before completing steps 1–4.**

### Step 1 — Safe inventory (scan)

Read `.gitignore` first, then enumerate markdown without descending into source/vendor/build trees. A safe baseline scan:

```bash
find . \
  -path './.git' -prune -o \
  -path './node_modules' -prune -o \
  -path './vendor' -prune -o \
  -path './target' -prune -o \
  -path './dist' -prune -o \
  -path './build' -prune -o \
  -name '*.md' -type f -print
```

On Windows/PowerShell, the equivalent is `Get-ChildItem -Recurse -Filter *.md` with the same directories excluded. Then, on top of the scan:

- Honor every pattern in `.gitignore` — skip anything it ignores.
- Skip files under source, vendored, or reference folders (`ref/`, `reference/`, `external/`, `vendor/`, `src/`, etc.) unless the user explicitly approves touching them.
- Treat a directory as source/vendored if it contains source files, a manifest (`Cargo.toml`, `package.json`, `go.mod`…), or a `.git` (submodule), even if its name looks generic.
- Leave source-local `README.md` files in place by default (consider **extract**, not **move**).

### Step 2 — Classify

For each file, decide its purpose, authority, and one of the four actions (§2). Use the classification table in §6.

### Step 3 — Produce a dry-run plan (mandatory format)

Never present a vague plan like "I'll move the docs into the right folders." Always output the following before touching anything:

**A. Proposed actions table**

| File | Current location | Action | Proposed location | Reason | Risk |
|---|---|---|---|---|---|
| `ARCHITECTURE.md` | root | Move | `context/architecture.md` | high-level architecture | inbound links need update |
| `README.md` | root | Extract | (stays) → new `context/architecture.md` | mixes overview + design | keep README as overview |
| `notes.md` | root | Move | `ai/drafts/YYYY-MM-DD-notes.md` | unreviewed scratch | may contain useful content |
| `PHASE_2_COMPLETE.md` | root | Archive | `docs/archive/PHASE_2_COMPLETE.md` | historical log | extract lessons first |

**B. Protected files found** — list every protected file you detected (README, CLAUDE.md, docs/plan.md, `.feature` files, etc.) and confirm they will not be touched.

**C. Files that will not be touched** — source dirs, vendored/external dirs, submodules.

**D. Excluded by `.gitignore`** — directories/files skipped because they are ignored.

**E. Ambiguous — needs your decision** — files you could not confidently classify, or `docs/` vs `context/` conflicts.

**F. Link updates expected after moves** — which files reference the paths you plan to change.

### Step 4 — Get explicit approval

Present the plan and wait. Do not proceed on implied consent.

### Step 5 — Execute

Use plain file operations only. Create directories as needed (`mkdir -p`). Move/copy/extract per the approved plan. Archive instead of deleting.

### Step 6 — Update links & validate (mandatory)

Moving markdown without fixing references makes documentation *worse*, so this step is not optional:

1. Search the repo for links to every old path you changed (markdown links, image links, relative paths).
2. Check inbound references from `README.md`, `doc-map.yaml`, and agent context files (`AGENTS.md`, `CLAUDE.md`, etc.).
3. Update relative links to point at new locations.
4. Validate that every referenced file now exists.
5. Report any links you could not resolve as "unresolved broken links" — do not silently leave them.

### Step 7 — Summary

Report what moved, what was extracted, what was archived, what was left untouched, links updated, and any unresolved issues for the user to act on.

---

## 5. Canonical structure

Scale the structure to the project. Start minimal; add layers only as the project grows.

### `/context/` — project truth (HIGH)
```
Minimal:        README.md, requirements.md
Standard:       + architecture.md, glossary.md, decisions.md
Comprehensive:  + constraints.md, ai-context.md
```

### `/design/` — design records (MEDIUM–HIGH)
```
Minimal:        adr/
Standard:       + components/, interfaces/
Comprehensive:  + features/, diagrams/
```

### `/docs/` — procedural knowledge + research + archive (HIGH for operations)
```
Minimal:        setup.md, build.md
Standard:       + testing.md, deployment.md, troubleshooting.md
Comprehensive:  + developer-workflow.md, release-process.md
Always allowed: research/   # research outputs / investigations
                archive/    # superseded material (never deleted — moved here)
```
`/docs/` usually already exists — don't recreate it. project-docs files live here untouched.
`docs/research/` and `docs/archive/` are non-procedural holding folders that live
under `docs/` (not `ai/`); create them only when something needs to go in them.

### `/ai/` — AI working area (LOW)

The AI working area holds **only unreviewed drafts** and optional working scratch.
Research and archive are NOT here — they live under `docs/` (see above).

```
Required:
  /ai/drafts/      # AI-generated docs awaiting review

Optional (add only if the project actually needs them):
  /ai/notes/       # working notes, observations, AI clarification questions
  /ai/plans/       # planning scratch
  /ai/prompts/     # reusable prompts for recurring tasks
  /ai/reviews/     # AI-generated review notes
```

Notes:
- Research outputs go in `docs/research/`; superseded drafts/docs are archived in `docs/archive/`.
- Some projects nest the working area at `/docs/ai/` instead of root `/ai/`. Respect the existing location.
- **There is no `/ai/issues/`.** *Project* issues and unresolved implementation questions belong in `docs/issues.yaml` (owned by project-docs). Temporary AI-only clarification notes go in `/ai/notes/` (or `/ai/drafts/`).

Quick setup for a new project (only create what's missing):
```bash
mkdir -p context design/adr ai/drafts docs/research docs/archive
# docs/ usually exists already — don't recreate it
```

---

## 6. Classification table

| If the file is… | Action & destination |
|---|---|
| Project entry point (`README.md`, `quick-start.md`) | **Keep** in root |
| IDE/agent context (`CLAUDE.md`, `AGENTS.md`, …) | **Keep** in root |
| project-docs file (`docs/plan.md`, `issues.yaml`, …) | **Keep** in `docs/` |
| `.feature` file or any source file | **Keep** in place |
| High-level architecture | **Move/Extract** → `context/architecture.md` |
| Requirements / why it exists | **Move/Extract** → `context/requirements.md` (unless `docs/requirements.md` owns it — §3) |
| Design decision with trade-offs | **Move/Extract** → `design/adr/NNNN-title.md` |
| Component/service design | **Move/Extract** → `design/components/name.md` |
| API / protocol / schema | **Move/Extract** → `design/interfaces/name.md` |
| User-facing feature description | **Move/Extract** → `design/features/name.md` |
| How-to / setup / build / deploy | **Move** → `docs/topic.md` |
| Source-local README with mixed content | **Extract** key design into `design/`, **Keep** original |
| Random notes (`notes.md`, `scratch.md`) | **Move** → `ai/drafts/YYYY-MM-DD-topic.md`, then review |
| Research output / investigation | **Move** → `docs/research/topic.md` |
| Phase log / obsolete / superseded | **Archive** → `docs/archive/` (extract lessons first) |
| Can't classify confidently | **Ask** — list under "ambiguous" in the plan |

**Naming:** `lower-kebab-case.md`. ADRs: `NNNN-short-title.md`. AI drafts: `YYYY-MM-DD-topic.md`. Avoid `New Document.md`, `misc.md`.

---

## 7. doc-map.yaml

For medium and large projects, maintain `doc-map.yaml` in the project root so AI tools know where authoritative information lives. Small projects can skip it.

### Schema

`version`, `project.name`, and `authority` are the only required fields. Missing optional files are allowed — omit keys rather than pointing at files that don't exist.

```yaml
version: 1                      # required
project:                        # required
  name: project-name            # required
  description: one-liner        # optional
  primary_language: rust        # optional
  scale: small|medium|large     # optional

authority:                      # required (at least one key)
  requirements: context/requirements.md   # or docs/requirements.md if project-docs owns it
  architecture: context/architecture.md
  constraints: context/constraints.md      # optional
  glossary: context/glossary.md            # optional

design:                         # optional
  adr_index: design/adr/README.md
  components:
    data-service: design/components/data-service.md
  interfaces:
    rest-api: design/interfaces/rest-api.md

procedures:                     # optional
  setup: docs/setup.md
  build: docs/build.md
  test: docs/testing.md
  deploy: docs/deployment.md
  research: docs/research/       # optional — research outputs / investigations
  archive: docs/archive/         # optional — superseded material (never deleted)

ai:                             # optional
  working_area: ai/drafts/
  draft_policy: "Drafts start in ai/drafts/; promote after review into docs/ or design/; move the superseded draft to docs/archive/. Research goes in docs/research/."
```

Update `doc-map.yaml` whenever you create or move an authoritative document, and keep its paths in sync after Step 6.

---

## 8. Templates

Starting points in `templates/` — adapt to the domain, don't over-engineer:
- `component-design.md` — services/modules
- `interface-design.md` — APIs/protocols
- `adr-template.md` — architecture decisions
- `feature-design.md` — user-facing features
- `ai-context.md` — AI-friendly project context

---

## 9. Examples

**"Organize my docs"** on a repo with `README.md`, `ARCHITECTURE.md`, `BUILD.md`, `notes.md`, `PHASE_1_COMPLETE.md`, a `ref/` vendored dir, and `docs/plan.md`:
1. Read `.gitignore`; run the safe inventory scan.
2. Detect protected: `README.md`, `docs/plan.md`, `ref/`. Mark untouched.
3. Plan: `ARCHITECTURE.md` → Move `context/architecture.md`; `BUILD.md` → Move `docs/build.md`; `notes.md` → Move `ai/drafts/2026-06-07-notes.md`; `PHASE_1_COMPLETE.md` → Archive (extract lessons to ADR first); `README.md` → Extract architecture if it's buried there.
4. Present the dry-run plan tables. Wait for approval.
5. Execute with `mv`/`mkdir`. 6. Update links to `ARCHITECTURE.md`/`BUILD.md`. 7. Summarize.

**"Set up docs for my new prototype"**: minimal only — `README.md` + `quick-start.md` in root, `context/requirements.md`, `docs/setup.md` + `docs/build.md`, `ai/drafts/`. Skip `doc-map.yaml` and extra layers.

---

## 10. References

Background and detail (this SKILL.md overrides them if they ever disagree):
- `references/migration-guide.md` — migrating existing documentation
- `references/adr-guide.md` — when and how to write ADRs
- `references/doc-health.md` — auditing documentation completeness
