# Changelog - organize-my-docs Skill

## 2026-06-07 - Consistency & Safety-Workflow Pass

Resolved contradictions between `SKILL.md`, the reference files, and the templates, and formalized the dry-run/validation workflow. Behavior is unchanged in spirit (still cautious, plan-first), but now internally consistent and harder to misread.

### Conflicts removed
- **Reference precedence is now explicit.** `SKILL.md` states up front that it overrides any reference file or template, that git is never used unless the user asks, and that files are archived, never deleted.
- **`migration-guide.md` no longer contradicts the safety rules.** All `git mv` / `git add` / `git commit` examples are now plain `mv`/`cp` by default, with git shown only as an optional, user-requested alternative. The "delete phase logs" / "delete if obsolete" guidance is replaced with archive-only.
- **`/ai/` structure normalized everywhere.** One canonical shape: required `drafts/`, `research/`, `archive/`; optional `notes/`, `plans/`, `prompts/`, `reviews/`. `/ai/issues/` is removed — project issues live in `docs/issues.yaml`; AI-only clarification notes go in `/ai/notes/` or `/ai/drafts/`. Updated the quick-setup `mkdir`, the doc-map example, and the `ai-context.md` template to match (the template previously pointed unresolved questions at the now-removed `/ai/issues/`).

### Workflow strengthened
- **Mandatory dry-run plan format** before any move: a proposed-actions table (file / current / action / proposed / reason / risk) plus sections for protected files found, files not touched, `.gitignore` exclusions, ambiguous files needing a decision, and expected link updates.
- **Four explicit actions** for every file — keep / move / extract / archive — so a root or source-local README can be *extracted from* rather than blindly moved.
- **Safe inventory scan** pattern that prunes `.git`, `node_modules`, `vendor`, `target`, `dist`, `build` and then honors `.gitignore`.
- **Post-move link validation is now a required step:** find inbound links to changed paths, update relative links, verify referenced files exist, and report unresolved broken links.
- **`doc-map.yaml` now has a schema** with required (`version`, `project.name`, `authority`) vs optional fields.
- **`docs/requirements.md` vs `context/requirements.md` precedence clarified:** if project-docs owns `docs/requirements.md`, it stays the source of truth unless the user approves migration (same for `docs/research.md`).

### Structure
- `SKILL.md` reorganized: safety rules first, then actions, authority/compatibility, workflow, canonical structure, classification table, doc-map schema, templates, examples, references. Deduplicated repeated constraints.

## 2026-05-14 - Major Update Based on User Feedback

### Issues Fixed

1. **Special root files now protected**
   - `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` - These are IDE integration files and MUST stay in root
   - `README.md` - Project entry point, always stays in root
   - `quick-start.md` - Fresh clone setup guide (<500 lines), always stays in root
   - Added `CURSOR.md` and any `*_CONTEXT.md` files to protected list

2. **Aligned with project-docs skill**
   - `docs/plan.md` - Implementation plan (stays in docs/)
   - `docs/status.md` - Session status (stays in docs/)
   - `docs/issues.yaml` - Issue register (stays in docs/)
   - `docs/lessons.yaml` - Lessons learned (stays in docs/)
   - `docs/research.md` - Research notes (stays in docs/)
   - `docs/requirements.md` - Requirements (stays in docs/)
   - **NEVER** move these to `/ai/` or reorganize them

3. **Simplified `/ai/` folder structure**
   - Reduced to minimal subdirectories: `drafts/`, `research/`, `issues/`
   - Removed: `prompts/`, `reviews/`, `skills/` from standard structure
   - Added clear note: project management files belong in `/docs/`, not `/ai/`

4. **Protected source code directories**
   - Added explicit rule: NEVER move or delete directories containing source code
   - Added special directory protection: `external/`, `reference/`, `ref/`, `vendor/`, `node_modules/`
   - Added `.gitignore` check requirement - must read and respect gitignored content
   - Removed bug where `ref/rioservice` directory could be deleted

5. **Added workflow enforcement**
   - **New 6-step workflow order** that MUST be followed:
     1. Read `.gitignore`
     2. Identify ALL protected content
     3. Plan the reorganization
     4. Present plan to user for approval
     5. Execute moves (only if approved)
     6. Present summary
   - Added explicit warning: "Never start moving files without completing steps 1-4 first"

### Changes to Structure

**Before:**
```
/ai/
  drafts/
  research/
  issues/
  prompts/     ← Removed from standard
  reviews/     ← Removed from standard
  skills/      ← Removed from standard
```

**After:**
```
/ai/
  drafts/      # AI-generated docs awaiting review
  research/    # AI research outputs
  issues/      # Clarifications, contradictions (NOT project issues)
```

### Changes to Constraints

**Added:**
- Check `.gitignore` FIRST before any reorganization
- Protect IDE context files: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CURSOR.md`
- Protect project-docs files in their canonical locations
- Protect `external/`, `reference/`, `ref/` directories
- Explicit workflow order with user approval step

**Updated:**
- Clarified that `README.md` and `quick-start.md` ALWAYS stay in root
- Emphasized project-docs compatibility
- Made clear distinction between project issues (docs/issues.yaml) and AI issues (ai/issues/)

### Documentation Updates

- Added "Workflow Order" section with mandatory 6-step sequence
- Updated "Critical Constraints" with more specific examples
- Updated "Scaling Guidance" to show project-docs files in each tier
- Added compatibility note in description about project-docs skill
- Updated "Common migrations" with explicit "KEEP IN ROOT" instructions

### Why These Changes Matter

1. **Prevents IDE integration breakage** - AGENTS.md, CLAUDE.md, etc. are read by IDEs
2. **Maintains project-docs compatibility** - Two skills can coexist without conflicts
3. **Protects source code** - No more accidental moves or deletes of code directories
4. **Respects .gitignore** - Won't reorganize vendor code, external libs, or ignored content
5. **Enforces user approval** - Must present plan before executing moves
6. **Keeps root entry points** - README.md and quick-start.md stay where users expect them

### Testing Recommendations

When testing the updated skill:

1. Create a test repo with:
   - `AGENTS.md` in root
   - `docs/plan.md`, `docs/status.md`, `docs/issues.yaml`
   - A `ref/` or `external/` directory
   - A `.gitignore` file
   - `README.md` and `quick-start.md` in root

2. Run: "organize my docs for @test-repo"

3. Verify:
   - Root files stay in place
   - `docs/plan.md`, `docs/status.md`, `docs/issues.yaml` stay in docs/
   - `ref/` or `external/` directories are not touched
   - Gitignored content is not reorganized
   - You see a plan BEFORE any files are moved
   - `/ai/` folder has only: drafts/, research/, issues/

### Migration Guide for Existing Projects

If you already organized docs with the old version:

1. **Undo the changes** (user's plan)
2. **Run the updated skill** on a clean state
3. The new version will:
   - Keep AGENTS.md, CLAUDE.md, GEMINI.md in root
   - Keep README.md and quick-start.md in root
   - Not touch docs/plan.md, docs/status.md, docs/issues.yaml
   - Not touch ref/, external/, or gitignored directories
   - Create simpler /ai/ structure

### Questions or Issues?

If the skill still misbehaves:
- Check that you're using the latest version
- Verify the skill description includes project-docs compatibility note
- Ensure .gitignore is being read first
- Check that the 6-step workflow is being followed
