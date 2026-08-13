# Repository layout and write boundaries

The knowledge project is a single Git-reviewable tree. Every phase is resumable because every artifact is
a file in a predictable place. `scripts/scaffold_project.py` creates this layout and materializes the
shared contract into `_schemas/` and `_conventions/`.

```text
knowledge-project/
├── project.yaml                # scope, products, authority matrix, review defaults, pilot
├── scope.yaml                  # in/out-of-scope sources, products, versions
├── _schemas/                   # canonical schemas copied from the orchestrator (source of truth)
├── _conventions/               # anchor grammar, authority matrix, state model (copied)
├── workflow/
│   ├── status.yaml             # the state ledger (orchestrator writes)
│   ├── backlog/                # work items by phase/skill
│   ├── review-queue/           # items awaiting SME review
│   └── decisions.md            # scope/authority/triage decisions, append-only
├── sources/
│   ├── manifests/              # one manifest per source, pinned by hash/commit
│   ├── baselines/              # baseline manifests per release/tag
│   ├── unsupported-sources.yaml
│   └── access-policies.yaml
├── extraction/
│   ├── normalized/             # faithful extracted text
│   ├── anchors/                # stable anchors per source
│   └── reports/                # extraction completeness + uncertainty
├── analysis/
│   ├── repositories/           # dependency + symbol maps
│   ├── interfaces/             # OpenAPI/AsyncAPI contract maps
│   ├── models/                 # SysML v2 / diagram references
│   ├── terminology/            # recurring entities/terms
│   └── contradictions/         # cross-source contradiction records
├── candidates/
│   ├── topics/                 # candidate topic records
│   ├── merges/                 # duplicate clusters
│   └── rejects/                # out-of-scope / rejected
├── knowledge/                  # the OKF bundle (curated concepts)
│   ├── index.md                # OKF reserved: directory listing
│   ├── concepts/
│   ├── procedures/
│   ├── troubleshooting/
│   ├── decisions/
│   └── references/
├── reviews/
│   ├── interviews/             # SME packets + transcripts
│   ├── review-records/         # decisions
│   ├── corrections/            # correction records
│   └── invalidations/          # invalidation records
├── validation/
│   ├── schemas/                # schema run outputs
│   ├── reports/                # link/orphan/staleness reports
│   └── quality-gates.yaml
└── generated/                  # DERIVED — safe to delete and rebuild
    ├── search/
    ├── graph/
    ├── change-impact/
    ├── traceability/
    ├── dashboards/
    └── onboarding/
```

## Write boundaries (who may write where)

Boundaries are the mechanism that keeps the three separations honest. Each skill writes only its own
directories; the orchestrator reads everything but writes only `workflow/*` and `generated/dashboards/*`.

| Directory | May write | Read-only for |
|---|---|---|
| `project.yaml`, `scope.yaml`, `workflow/*`, `generated/dashboards/*` | orchestrator | all others |
| `sources/*`, `extraction/*` | okf-corpus-intake | all others |
| `analysis/*` | okf-repo-model-mapper | all others |
| `candidates/*`, `workflow/backlog/*` | okf-topic-curation-planner | all others (approved knowledge off-limits) |
| `knowledge/*`, `generated/traceability/*` | okf-drafting-traceability | others read; review may change only `status` |
| `reviews/*`, concept `status` fields, `generated/change-impact/*` | okf-review-maintenance | may not edit sources/extraction |
| `generated/search|graph|onboarding/*` | derived builders (orchestrator-invoked) | rebuilt from `knowledge/*`, never authored by hand |

## The `knowledge/` subtree is the OKF bundle

`knowledge/` is the portable OKF bundle — the thing you could tar up and ship. It follows OKF v0.2 (see
`references/okf-profile.md`): every non-reserved `.md` has YAML frontmatter with a non-empty `type`,
`index.md` and `log.md` are reserved, and concepts cross-link with normal markdown links using
bundle-absolute paths (`/concepts/…`). Everything outside `knowledge/` is project machinery around the
bundle: evidence, analysis, candidates, reviews, validation, and derived products.

Two v0.2 rules bear on the layout itself:

- **Only the bundle-root `index.md` may carry frontmatter, and only `okf_version`** (§8). Directory
  `index.md` files and every `log.md` are frontmatter-free. v0.1 was self-contradictory here; v0.2
  resolved it, and published validators enforce it.
- **`knowledge/references/`** is the conventional home for mirrored external material, executor run
  instructions, and attester code (§6.3) — the things `sources[].resource`, `executor.resource`, and
  `attester.resource` point at.

Note that `status` inside the bundle means the OKF v0.2 lifecycle (`draft`/`stable`/`deprecated`), while
`status` on `workflow/status.yaml` items means the workflow state. Governance state on a concept is
`review_status`. See `references/state-model.md`.

## Derived is derived

Anything under `generated/` is rebuildable from canonical artifacts and must never be a source of truth.
Search indexes, graph indexes, dashboards, and onboarding pages are outputs. If they disagree with
`knowledge/`, `knowledge/` wins and the derived product is rebuilt.
