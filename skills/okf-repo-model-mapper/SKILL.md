---
name: okf-repo-model-mapper
description: >-
  Phase 3 of the OKF suite: build the multi-repository topology later phases cite. Use whenever the
  user wants to map the code repos, trace a cross-repository call path, build symbol/dependency maps,
  generate a contract map from our OpenAPI/AsyncAPI, link OpenAPI operations to the code that implements
  them, reference the SysML v2 model, or preserve mermaid/plantuml/graphviz/draw.io diagram source —
  even if they do not say "OKF". Also triggers on a new repo baseline or a changed contract/model file.
  Consumes okf-corpus-intake output (pinned source manifests and normalized extraction) and feeds
  okf-topic-curation-planner. Deterministic indexing and parsing produce the maps; architecture
  interpretation is AI and gets reviewed. Writes ONLY into analysis/ (repositories, interfaces, models);
  every reference resolves against a pinned baseline or is flagged unresolved — a wrong resolution is
  never acceptable.
---

## Version routing

This task writes analysis artifacts, not portable bundle content. Preserve exact repository/contract/model pins and evidence anchors regardless of the selected bundle version. Route 0.3 authoring to the version-selected orchestrator.

# OKF Repository and Model Mapper

Use this skill to turn a set of **pinned** repositories, contracts, and models into a curated, traceable
**topology**: symbol maps, dependency maps, OpenAPI/AsyncAPI contract maps, and SysML v2 / diagram
references. This is **Phase 3** of the OKF program. Later phases (`okf-topic-curation-planner`,
`okf-drafting-traceability`) cite the anchors you produce here; they do not re-derive them.

**Why this phase exists.** Curated knowledge is only trustworthy if every claim points at a stable,
resolvable location in real evidence. Code, contracts, and models are the hardest evidence to anchor
because they are large, cross-referential, and versioned. This skill does that anchoring **once**, as
data, so no downstream drafter has to guess where a symbol or operation lives. It keeps contracts and
models **native** — it references them by anchor and never dilutes an OpenAPI operation or a SysML
element into prose. Prose is a downstream concern; topology is this skill's only concern.

## Where this fits (inputs and outputs)

- **Consumes** `okf-corpus-intake` output: pinned source manifests (`sources/manifests/*`, giving each
  repo/spec/model its `@COMMIT` / `@VERSION` / `@MODEL_VERSION` baseline) and normalized extraction.
- **Produces** the topology under `analysis/` that `okf-topic-curation-planner` reads to propose
  candidate topics, and that `okf-drafting-traceability` cites when it writes claims.
- **Triggers**: a new repo baseline, a changed contract/model file, or an explicit ask to map repos,
  trace a call path, or link contracts to code.

## Write boundary (hard rule)

This skill **writes ONLY** into:

- `analysis/repositories/*` — symbol indexes and dependency maps
- `analysis/interfaces/*` — OpenAPI/AsyncAPI contract maps
- `analysis/models/*` — SysML v2 element references and preserved diagram sources

Everything else is **read-only** here: `knowledge/*`, `reviews/*`, `sources/*`, `extraction/*`,
`candidates/*`, `project.yaml`, `scope.yaml`. Read `sources/manifests/*` to learn the pinned baselines;
read `extraction/*` for context; never write to them. If you find a problem in a source or extraction,
raise it back to the orchestrator — do not patch another skill's artifacts.

## Defer to the project

When you are working inside a scaffolded knowledge-project, the materialized `_schemas/` and
`_conventions/` directories are the **source of truth** for anchor grammar, the authority matrix, and
field names. Read them first. The `references/` bundled with this skill are the **standalone fallback**
for when you are running outside a scaffolded project. If the two ever differ, the project's
`_conventions/` win.

## The one rule that governs every reference: RESOLVE-OR-FLAG

Every reference you emit must either:

1. **Resolve** against a pinned baseline — the symbol exists at that `@COMMIT`, the operation exists at
   that spec `@VERSION`, the element exists at that `@MODEL_VERSION`; **or**
2. Be **explicitly flagged unresolved** in the artifact's `unresolved` list, with the raw target text
   and the reason it could not be resolved.

An **unresolved edge is an acceptable, visible state.** A **wrong resolution is not** — a confidently
wrong link (pointing a contract operation at the wrong Java method, or resolving an import to a
plausible-but-incorrect module) silently corrupts everything downstream. When in doubt, flag it
unresolved and let a human or a later pass close it. Never invent a commit, an operationId, or an
element ID to make an edge look resolved.

## Deterministic vs AI — keep the split visible

| Do with a script (deterministic) | Do with AI reasoning (then review) |
|---|---|
| Symbol extraction (functions/classes/methods) | Deciding whether a dependency is *architectural intent* or *accidental coupling* |
| Parsing OpenAPI/AsyncAPI into operations + anchors | Narrating a cross-repo call path across the raw edges |
| Import/require/include dependency scanning | Judging whether a contract operation and a code symbol truly implement the same behavior |
| Emitting anchors and resolving them against baselines | Prioritizing which subsystems to map first |
| Collecting unresolved targets | Explaining *why* an edge is unresolved and how to close it |

The scripts produce **facts**; the anchors and edges they emit are objective. Any architecture
*interpretation* layered on top is an **AI candidate for review**, never an approval. Label interpreted
edges (e.g. `interpretation: architectural | incidental | unknown`) so review can see what is machine
fact and what is judgement.

## Workflow

Run these in order. Indexing/parsing steps are deterministic scripts; interpretation is your reasoning
on top of their output.

### 1. Locate repos, contracts, and models
From `sources/manifests/*`, list the in-scope repositories with their pinned `@COMMIT`, the OpenAPI/
AsyncAPI files with their `@VERSION` (from `info.version`), and the SysML v2 models / diagram sources
with their `@MODEL_VERSION`. If a source is not pinned, stop and route back to intake — you cannot
anchor against an unpinned baseline.

### 2. Index symbols (deterministic)
`python scripts/index_symbols.py --repo NAME --root DIR [--commit SHA]` emits a `symbol-index.yaml` with
`repo:NAME@COMMIT#fully.qualified.Symbol` anchors for functions, classes, and methods across common
languages. If `--commit` is omitted it is read from git. This is heuristic/regex extraction; a
Tree-sitter or CodeQL pass would improve fidelity (see `references/code-analysis-tooling.md`), but the
bundled script needs no external tools. Write the result under `analysis/repositories/`.

### 3. Map contracts (deterministic)
- OpenAPI: `python scripts/map_openapi.py <spec-file> --name NAME` enumerates paths×methods into
  operations, emitting **both** the `operationId` anchor and the JSON-Pointer anchor
  (`spec:NAME@VERSION#/paths/~1orders~1authorize/post`). Write to `analysis/interfaces/`.
- AsyncAPI: `python scripts/map_asyncapi.py <spec-file> --name NAME` enumerates channels/messages/
  operations into anchors. Write to `analysis/interfaces/`.

### 4. Link contracts to code (AI, reviewed)
For each contract operation, propose the implementing code symbol as a **contract↔symbol edge**. Keep
their `authority_scope` distinct: the contract operation is authoritative for the **promise**
(`contract` / `event_contract`); the code symbol is authoritative for the **implemented** behavior
(`implemented`). Do not merge them into one claim. If you cannot confidently identify the implementing
symbol, flag the edge `unresolved` — do not guess. See `references/contract-mapping.md`.

### 5. Map models and diagrams (deterministic capture + AI interpretation)
Reference SysML v2 elements by `model:REPO#ELEMENT_ID@MODEL_VERSION` — **reference, do not restate** the
model in prose. Preserve diagram **source text** (mermaid/plantuml/graphviz/draw.io), anchored as
`diagram:PATH#node_or_block_id`; store native source or SVG-with-embedded-XML, never a screenshot as the
only artifact. See `references/model-references.md`. Write to `analysis/models/`.

### 6. Build topology and dependency edges (deterministic)
`python scripts/repo_topology.py --repo NAME --root DIR [--commit SHA]` does a best-effort import/
require/include scan into dependency edges between files/modules, and **explicitly collects unresolved
targets** into an `unresolved` list. Cross-repo edges (a symbol in one repo calling into another) are
where the interesting call paths live — assemble them from the per-repo indexes plus the contract links.

### 7. Flag unresolved and hand off
Every map has an `unresolved` list. Make sure each unresolved item names the raw target and a reason.
The map, with its resolved edges and its visible unresolved list, is the deliverable that
`okf-topic-curation-planner` consumes.

## Anchor grammar (this skill emits these)

| Kind | Shape |
|---|---|
| Code symbol | `repo:NAME@COMMIT#fully.qualified.Symbol` or `repo:NAME@COMMIT#path/file.ext:START-END` |
| Contract op | `spec:NAME@VERSION#/paths/~1orders~1authorize/post` or `spec:NAME@VERSION#operationId` |
| Model element | `model:REPO#ELEMENT_ID@MODEL_VERSION` |
| Diagram node | `diagram:PATH#node_or_block_id` |

JSON Pointer escaping: `/` → `~1`, `~` → `~0`. Prefer symbol/element anchors over line spans — lines
drift under refactors, symbols and element IDs are more stable. Always pin the baseline. The bundled
`scripts/_okf.py` `valid_anchor()` is the authority on what matches; keep emitted anchors passing it.

## Failure modes and recovery

- **Build-graph ambiguity / generated code confusion**: scope down to package-level mapping rather than
  emitting confident wrong file-level edges. Mark ambiguous edges unresolved.
- **Symbol drift**: an anchor that resolved at one commit may not at another — anchors are pinned to
  `@COMMIT` for exactly this reason. Do not rewrite old anchors in place; a changed baseline is a new
  mapping pass.
- **Missing external tool**: every bundled script falls back to regex/heuristics. Tree-sitter, Semgrep,
  CodeQL, and Sourcegraph are recommended upgrades, never requirements.

## Bundled resources — load on demand

References (read when the workflow points to them):

- `references/code-analysis-tooling.md` — Tree-sitter, Semgrep, CodeQL, Sourcegraph: when to use each,
  its caveat, and the regex/ctags fallback the bundled scripts use instead.
- `references/contract-mapping.md` — OpenAPI/AsyncAPI operation anchoring and how to link a contract
  operation to its implementing code symbol while keeping `authority_scope` distinct.
- `references/model-references.md` — SysML v2 element-ID + model-version anchors and diagram source
  preservation for mermaid/plantuml/graphviz/draw.io.
- `references/shared-contract.md` — compact standalone fallback: write boundary, anchor grammar,
  resolve-or-flag rule.

Assets (templates emitted into `analysis/`):

- `assets/templates/symbol-index.yaml` — per-repo symbol anchors.
- `assets/templates/repo-map.yaml` — dependency edges + `unresolved` list.
- `assets/templates/contract-map.yaml` — operations + contract↔symbol edges + `unresolved` list.
- `assets/templates/model-map.yaml` — model element refs + preserved diagram sources + `unresolved` list.

Scripts (stdlib Python only — no third-party packages; run any with `--help`):

- `scripts/index_symbols.py --repo NAME --root DIR [--commit SHA]` — heuristic symbol extraction.
- `scripts/map_openapi.py <spec> --name NAME` — OpenAPI → operation anchors.
- `scripts/map_asyncapi.py <spec> --name NAME` — AsyncAPI → channel/message/operation anchors.
- `scripts/repo_topology.py --repo NAME --root DIR [--commit SHA]` — dependency edges + unresolved list.
- `scripts/_okf.py` — shared helper (verbatim copy from the orchestrator): `load_yaml`, `dump_yaml`,
  `valid_anchor`, `iter_files`.
