# Documentation Migration Guide

Guide for migrating existing scattered documentation into the 4-layer structure.

> **Precedence:** `SKILL.md` is authoritative. If anything here conflicts with it, follow `SKILL.md`. In particular: **do not run git commands** to perform a migration unless the user explicitly asks (use plain `mv`/`cp`/`mkdir` so the user reviews the diff), and **never delete files — archive them instead**. The `git`-based examples below are shown only as an *optional, user-requested* alternative; the plain-`mv` form is the default.

## Assessment Phase

Before moving files, scan and classify your existing documentation:

### 1. Inventory Existing Files

```bash
# Find all markdown files
find . -name "*.md" -type f

# Categorize by location
# - Root level files
# - docs/ folder
# - Scattered in subdirectories
# - Phase completion logs
# - AI-generated content
```

### 2. Classify Each File

For each markdown file, determine:

- **Purpose**: Context? Design? Procedure? Draft?
- **Authority**: High (source of truth), Medium (useful notes), Low (drafts)
- **Status**: Current, Stale, Obsolete, Duplicate
- **Target Location**: Where should it go?

### Classification Decision Tree

```
Is it...
├─ High-level architecture or requirements?
│  └─> /context/ (architecture.md, requirements.md)
│
├─ A design decision with trade-offs?
│  └─> /design/adr/NNNN-title.md
│
├─ Component/service design details?
│  └─> /design/components/name.md
│
├─ API/protocol/interface specification?
│  └─> /design/interfaces/name.md
│
├─ Feature description?
│  └─> /design/features/name.md
│
├─ How-to/procedural guide?
│  └─> /docs/topic.md
│
├─ AI draft or temporary output?
│  └─> /ai/drafts/date-topic.md
│
├─ Phase completion log?
│  └─> Extract lasting lessons, then archive (never delete)
│
└─ Unknown/unclear?
   └─> /ai/drafts/ for review
```

## Common Migration Patterns

### Pattern 1: Root-Level README

**Source**: `/README.md`  
**Action**: Keep at root, extract architecture details

```
1. Keep overview section in README.md
2. Extract architecture → /context/architecture.md
3. Extract requirements → /context/requirements.md
4. Extract how-to sections → /docs/setup.md or /docs/build.md
5. Update README to reference new files
```

### Pattern 2: Build/Setup Documentation

**Sources**: `/BUILD.md`, `/SETUP.md`, `/INSTALL.md`  
**Target**: `/docs/`

```bash
mv BUILD.md docs/build.md
mv SETUP.md docs/setup.md
# Then update internal links (see "Update Cross-References" below)
```

### Pattern 3: Architecture Documentation

**Sources**: `/ARCHITECTURE.md`, `/DESIGN.md`, various architecture docs  
**Target**: `/context/architecture.md` or `/design/components/`

**Decision criteria**:
- High-level system architecture → `/context/architecture.md`
- Component-specific design → `/design/components/component-name.md`
- Interface specifications → `/design/interfaces/interface-name.md`

### Pattern 4: Phase Completion Logs

**Sources**: `/PHASE_1_COMPLETE.md`, `/PHASE_2_COMPLETE.md`, etc.  
**Actions**:

1. **Extract valuable lessons** → Add to `/context/decisions.md` or create ADRs
2. **Extract design decisions** → `/design/adr/`
3. **Archive the log** → Move to `/docs/archive/` or `/docs/milestones/` (never delete, even if it seems redundant — archiving preserves history and is recoverable)

```bash
# Extract any lasting lessons/decisions into ADRs first, then archive:
mkdir -p docs/archive
mv PHASE_*_COMPLETE.md docs/archive/
```

### Pattern 5: Random Notes Files

**Sources**: `/notes.md`, `/ideas.md`, `/scratch.md`  
**Target**: `/ai/drafts/` for review

```bash
mkdir -p ai/drafts
mv notes.md ai/drafts/2026-05-08-notes-for-review.md
# Review content
# Promote useful parts to appropriate locations
# Archive after extraction (never delete)
```

### Pattern 6: Scattered Technical Docs

**Sources**: Various `.md` files in subdirectories  
**Actions**:

1. **Determine category** (component, interface, feature, procedure)
2. **Move to appropriate design folder**
3. **Update cross-references**

```bash
# Example: Component documentation scattered in src/
# Prefer EXTRACT for source-local READMEs (copy design content out, keep the
# original next to the code). Only MOVE a file that is purely a design doc.
cp src/fault-service/DESIGN.md design/components/fault-service.md   # extract
mv standalone-component-notes.md design/components/data-service.md  # move
```

### Pattern 7: API/Protocol Documentation

**Sources**: API docs, protocol specs, message format docs  
**Target**: `/design/interfaces/`

```bash
mv docs/API.md design/interfaces/rest-api.md
mv docs/PROTOCOL.md design/interfaces/zmq-messages.md
mv docs/MODBUS.md design/interfaces/modbus-interface.md
```

## Migration Workflow

### Step 1: Prepare Structure

```bash
# Create directory structure
mkdir -p context
mkdir -p design/{adr,components,interfaces,features,diagrams}
mkdir -p docs
mkdir -p ai/{drafts,research,archive}
```

### Step 2: Move Files

**Default: use plain file operations so the user can review the diff before committing.**

```bash
mkdir -p design/components
mv OLD_LOCATION.md design/components/new-location.md
```

> Optional (only if the user explicitly asks you to handle git): `git mv OLD_LOCATION.md new-location.md` preserves history in a single step. Do not do this by default — let the user decide when and how to stage and commit.

### Step 3: Update Cross-References

After moving files, update all internal links:

```bash
# Find broken links (if you have a link checker)
# Or search for common patterns
grep -r "docs/OLD" .
grep -r "\[.*\](.*\.md)" .
```

Common link updates:
- `docs/BUILD.md` → `docs/build.md`
- `ARCHITECTURE.md` → `context/architecture.md`
- `../notes/design.md` → `design/components/name.md`

### Step 4: Create Index Files

Add README.md files to major directories:

**`/context/README.md`**:
```markdown
# Project Context

High-authority documentation about what this system is and why it exists.

- [Requirements](requirements.md) - Why this system exists
- [Architecture](architecture.md) - How it's structured
- [Glossary](glossary.md) - Domain terminology
```

**`/design/adr/README.md`**:
```markdown
# Architecture Decision Records

## Active Decisions

- [ADR-0001: Use ZeroMQ for IPC](0001-use-zeromq-for-ipc.md)
- [ADR-0002: Use FlatBuffers for messages](0002-use-flatbuffers.md)

## Superseded Decisions

- None yet
```

### Step 5: Generate doc-map.yaml

Create a `doc-map.yaml` at project root to document the structure:

```yaml
project:
  name: your-project
  description: Brief description
  scale: small|medium|large

authority:
  requirements: context/requirements.md
  architecture: context/architecture.md
  glossary: context/glossary.md

design:
  adr_index: design/adr/README.md
  components: design/components/
  interfaces: design/interfaces/

procedures:
  setup: docs/setup.md
  build: docs/build.md
  testing: docs/testing.md

ai:
  working_area: ai/
  drafts: ai/drafts/
  research: ai/research/
```

### Step 6: Present for Review (do not auto-commit)

Present a summary of what moved, was extracted, archived, and which links were updated. **Leave staging and committing to the user** — do not run `git add`/`git commit` yourself.

If, and only if, the user explicitly asks you to commit, a suitable message would be:

```text
docs: reorganize into 4-layer structure

- Move architecture docs to context/
- Move design docs to design/
- Move procedures to docs/
- Create ai/ working area
- Add doc-map.yaml
- Update cross-references
```

## Special Cases

### Embedded Documentation in Code

**Problem**: README files in source code directories  
**Solution**: Depends on content

```
If src/component/README.md contains:
├─ API documentation → Extract to /design/interfaces/
├─ Component design → Extract to /design/components/
├─ Usage examples → Keep in src/ or link to /docs/
└─ Build instructions → Move to /docs/build.md
```

### Documentation in Wiki or Confluence

**Problem**: External documentation that should be in repo  
**Solution**: Export and import

1. Export markdown from wiki
2. Classify and place in appropriate layer
3. Update doc-map.yaml
4. Add note in wiki pointing to new location

### Multiple README Files

**Problem**: README.md files scattered throughout repo  
**Solution**: Hierarchical approach

```
Keep:
- /README.md (project overview)
- /src/README.md (code overview) - if useful
- /docs/README.md (documentation index) - if complex

Remove/consolidate:
- /random-folder/README.md → Extract to appropriate location
```

## After Migration

### 1. Validate Structure

Check that:
- [ ] All `/context/` files are high-authority
- [ ] `/design/adr/` has decision records
- [ ] `/docs/` has essential procedures
- [ ] `/ai/` exists for future drafts
- [ ] No scattered markdown in root (except README)
- [ ] `doc-map.yaml` is accurate

### 2. Update AI Context

If you have `/context/ai-context.md`, update it:

```markdown
## Documentation Rules

- Do not create random Markdown files in the root folder.
- Put temporary AI drafts in `/ai/drafts/`.
- Put project issues and unresolved implementation questions in `/docs/issues.yaml`.
- Put temporary AI-only clarification notes in `/ai/drafts/` or `/ai/notes/`.
- Update `doc-map.yaml` when adding new authoritative documents.
```

### 3. Communicate Changes

Update project README to explain new structure:

```markdown
## Documentation

This project uses a 4-layer documentation structure:

- `/context/` - High-level architecture and requirements
- `/design/` - Detailed design documentation
- `/docs/` - How-to guides and procedures
- `/ai/` - Temporary AI working area

See `doc-map.yaml` for a guide to authoritative files.
```

## Migration Checklist

- [ ] Read `.gitignore`; run a safe inventory of all markdown files
- [ ] Classify each file by purpose, authority, and action (keep/move/extract/archive)
- [ ] Present a dry-run plan and get user approval
- [ ] Create 4-layer directory structure
- [ ] Move/extract/archive files with plain `mv`/`cp` (never delete; no git unless asked)
- [ ] Update cross-references and internal links; validate referenced files exist
- [ ] Create README files for major directories
- [ ] Generate / update `doc-map.yaml`
- [ ] Update project README
- [ ] Validate structure; report any unresolved broken links
- [ ] Present summary for review (let the user commit)
- [ ] Communicate changes to team
