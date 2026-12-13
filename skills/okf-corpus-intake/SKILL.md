---
name: okf-corpus-intake
description: >-
  Phase 1-2 of the OKF knowledge suite: discover, pin, and FAITHFULLY extract a large heterogeneous
  corpus into evidence with stable, resolvable anchors, then hand off to okf-repo-model-mapper and
  okf-topic-curation-planner. Use whenever the user wants to inventory, ingest, hash, baseline, or
  extract sources into a traceable project. Trigger on: "inventory the corpus", "pin the
  sources", "extract the PDFs with anchors", "some scans need OCR", "ingest the /docs share and the
  payments-core repo", "extraction report", "which sources are unsupported". Handles repositories (git
  commit pins), Word/PDF/PPTX/XLSX/CSV/Markdown docs, OpenAPI/AsyncAPI contracts, SysML v2 models,
  Mermaid/PlantUML/draw.io diagrams, and SME interviews. Faithful extraction is NOT curation:
  it mirrors the source and records what it could not extract, never summarizing or interpreting. Writes
  ONLY into sources/ and extraction/. NOT for mapping code topology, proposing topics, drafting
  concepts, or SME review - sibling skills own those.
---

## Version routing

This task writes evidence outside the portable bundle. Preserve original bytes, pins, and classification, and send eligible sources to the version-selected orchestrator. Do not write, migrate or execute material from a 0.3 bundle on the strength of its frontmatter.

# OKF Corpus Intake and Normalization

Use this skill to turn a raw, messy pile of sources into **preserved, pinned, faithfully extracted
evidence** that every later phase can cite. This is Phases 1-2 of the OKF suite: discover and pin
(Phase 1), then extract faithfully and anchor (Phase 2). It produces the ground truth the rest of the
program stands on — and nothing more.

**The one principle that governs everything here: faithful extraction is NOT curation.** Your job is to
*mirror* the source and *record what you could not capture* — never to summarize, interpret, resolve a
contradiction, or decide what matters. A paragraph that reads awkwardly gets extracted awkwardly. A
diagram that carries meaning in its structure gets its textual source preserved, not replaced with a
one-line caption. The moment you start improving the content, you have destroyed the evidence the whole
knowledge base is supposed to trace back to. Topic discovery, synthesis, and concept drafting happen
later, in other skills, against the honest evidence you leave behind.

## Write boundary (hard)

This skill writes **only** into `sources/*` and `extraction/*` of the knowledge-project. Everything
else — `knowledge/*`, `analysis/*`, `candidates/*`, `reviews/*`, `validation/*`, `generated/*`,
`project.yaml`, `scope.yaml`, `workflow/*` — is **read-only** for you. That boundary is not bureaucracy:
it is what keeps *original evidence*, *faithful extraction*, and *curated knowledge* separable and
auditable. If intake could edit knowledge, no diff could ever tell you whether a claim came from a
source or from a well-meaning rewrite. When you need something outside your boundary, hand off to the
owning skill through the orchestrator; do not reach across.

## Defer to the project when one exists

When you run inside a scaffolded knowledge-project, the materialized `_schemas/` and `_conventions/`
directories are the **source of truth** — read the anchor grammar, source-manifest schema, and profile
from there, because the orchestrator copied the canonical versions in and they may be newer than this
skill's bundle. This skill's own `references/` are the **standalone fallback**: use them when no project
has been scaffolded yet (early Phase 1) or when a convention file is missing. If the two ever disagree,
the project's `_conventions/` wins. (This mirrors how polyspace-embedded-cpp defers to a project profile
but still functions standalone.)

## Deterministic vs AI — know which hat you are wearing

Most of intake is mechanical and must be done by the scripts, because a machine hashes, walks, and pins
identically every time and a language model does not. Reserve your own reasoning for the genuine
judgment calls, and label them.

| Do with a script (deterministic, reproducible) | Do with AI judgment (record it, never hide it) |
|---|---|
| Walk the corpus, classify by extension, `sha256` every file | Decide the `authority_scope` of an ambiguous source |
| `git rev-parse HEAD` + remote URL to pin a repo | Judge whether a scanned page's OCR is trustworthy |
| Emit heading/paragraph/cell anchors mechanically | Decide a rich format is truly unsupported vs partially extractable |
| Summarize extraction completeness + list uncertainty | Describe *why* extraction was incomplete, for the report |

The rule: if a result is objectively computable, compute it with a script so it is byte-identical on a
rerun. If it is a judgment, make it explicitly and write it down as uncertainty — never silently.

## Workflow: discover to register

Run these in order. Early steps are cheap and prevent expensive rework; do not jump to extraction before
sources are pinned, because an anchor is only meaningful against a known baseline.

### 1. Discover and inventory (Phase 1)
Walk the corpus root and enumerate every source. Run
`python scripts/inventory_sources.py --root <corpus-root> --out <project>/sources/manifests`. The script
`sha256`-hashes each file, classifies `source_kind` by extension, and — for any directory that is a git
repository — captures `git rev-parse HEAD` and the remote URL via `subprocess`, so repositories pin to a
**commit** while loose files pin to a **content hash**. It writes one manifest per source using the
schema field names (`source_id`, `source_kind`, `repo_url`, `default_branch`, `baseline_commit`,
`content_hash`, `path`, `owners`, `authority_scope`, `products`, `contains`, `status`). Fill `owners`,
`authority_scope`, and `products` yourself — those are judgment, so the script leaves them as
placeholders for you to confirm with the user. **Exit gate: every in-scope source is pinned** (a commit
for repos, a hash for files).

### 2. Pin baselines
Confirm the pins are real. A repository manifest without a `baseline_commit`, or a file manifest without
a `content_hash`, is not inventoried — it is a to-do. Repositories with a dirty working tree should be
recorded as such (the pin is the commit, but note uncommitted drift). Baselines per release/tag live in
`sources/baselines/` and are set when the orchestrator publishes, not here — you just pin the current
state.

### 3. Extract faithfully (Phase 2)
Produce normalized text that **mirrors** each source into `extraction/normalized/`, preserving structure
(headings, lists, tables, slide/sheet boundaries) without rewriting content. Prefer the source-of-truth
form: for a diagram with textual source (Mermaid, PlantUML, DOT, draw.io XML) preserve that source; do
**not** reduce a diagram to a screenshot or a caption. Recommended external tools (Tika, Pandoc,
Tesseract, GROBID) speed this up but are **never required** — every one has a stdlib fallback, and
Pandoc in particular is lossy from rich formats to Markdown (see `references/extraction-tooling.md`).
When a tool is absent, extract what the standard library can and record the rest as uncertainty.

### 4. Anchor
Emit stable, resolvable anchors so later claims can point at exact locations. Run
`python scripts/make_anchors.py --root <project>/extraction/normalized --out <project>/extraction/anchors`
for the formats it handles directly (`.md`/`.txt` → heading and paragraph-index `doc:` anchors; `.csv` →
`doc:...#sheet=.../range=...` anchors). For richer classes (code symbols, OpenAPI/AsyncAPI pointers,
SysML elements, PPTX shapes, XLSX ranges), follow the per-class grammar in `references/anchoring.md` and
prefer symbol/element anchors over line spans, because lines drift under refactors and symbols do not.
Every anchor must match the canonical regexes or a downstream validator rejects any claim citing it.

### 5. Report uncertainty honestly
Extraction is never perfect, and hiding that is the one unforgivable failure. Record every gap: OCR
confidence, skipped pages, tables that flattened, formulas lost, embedded objects not extracted,
encodings guessed. Run `python scripts/extraction_report.py --project <project>` to summarize
`extraction/normalized/` completeness and collect recorded uncertainty into `extraction/reports/`. Use
`assets/templates/extraction-report.yaml` as the shape. An honest "we got 60% of this scanned PDF and
here is exactly what we missed" is worth far more than a confident, wrong 100%.

### 6. Register what you cannot handle
When a format has no faithful extraction path (a proprietary CAD binary, a password-protected archive, a
video), do not fake it and do not silently drop it. Record it in `sources/unsupported-sources.yaml`
(shape in `assets/templates/unsupported-sources.yaml`) with the reason, what a human would need to do,
and set the manifest `status: unsupported`. A known, registered gap is a managed risk; an invisible one
is a landmine under every downstream claim.

## Hand-off

When Phases 1-2 are done — sources pinned, extraction normalized and anchored, uncertainty and
unsupported formats registered — the corpus is ready for the next phases:

- **`okf-repo-model-mapper`** reads your `sources/*` and `extraction/*` to build code/contract/model
  topology into `analysis/*`.
- **`okf-topic-curation-planner`** reads your extraction and anchors to propose candidate topics into
  `candidates/*`.

Signal completion through the orchestrator's `workflow/status.yaml` (the orchestrator writes it; you do
not). Your deliverable is honest evidence, not conclusions.

## Bundled resources — load on demand

References (read when the workflow points to them):

- `references/extraction-tooling.md` — Tika, Pandoc (with its lossy-to-Markdown caveat), Tesseract OCR,
  and GROBID: when to use each, the caveat, and the stdlib fallback when the tool is absent.
- `references/anchoring.md` — per-source-class anchor formats with worked examples (code, OpenAPI,
  AsyncAPI, SysML, docx/pdf, pptx, xlsx, diagrams, SME).
- `references/unsupported-and-uncertainty.md` — how to register an unsupported format, how to record
  extraction/OCR uncertainty, and the shape of an extraction report.
- `references/shared-contract.md` — compact standalone restatement of the write boundary, anchor
  grammar, and source-manifest fields, so the skill works before any project is scaffolded.

Assets (templates you fill in and write into the project):

- `assets/templates/source-manifest.yaml` — one pinned source (schema field names).
- `assets/templates/extraction-report.yaml` — per-source extraction completeness + uncertainty.
- `assets/templates/unsupported-sources.yaml` — the unsupported-format register.

Scripts (stdlib Python, run directly — no third-party packages, no external tools required):

- `scripts/inventory_sources.py --root DIR --out DIR` — walk a corpus, hash files, pin git repos,
  classify kind, emit one manifest per source.
- `scripts/make_anchors.py --root DIR --out DIR` — emit `doc:` anchors for `.md`/`.txt`/`.csv`.
- `scripts/extraction_report.py --project DIR` — summarize extraction completeness + uncertainty.
- `scripts/_okf.py` — shared helper (YAML/anchor/frontmatter), copied verbatim from the orchestrator so
  handling is identical across the suite.
