# OKF v0.2 — the facts this skill relies on

Verified against the `GoogleCloudPlatform/knowledge-catalog` OKF **v0.2** specification. Inside a
scaffolded project, `_conventions/` and `_schemas/` are the source of truth; this file is the standalone
fallback and the "why" behind the checks. For what changed from v0.1 and why the profile had to move,
use the matching upstream OKF spec and the project profile.

## What an OKF bundle is

OKF v0.2 is **a directory of Markdown files with YAML frontmatter**. That is still the whole data model.
There is no database, no required index, no schema server — a bundle is portable and you could tar it up
and ship it. The `knowledge/` subtree of the knowledge project *is* the OKF bundle; everything outside it
is project machinery around the bundle.

What v0.2 adds is not structure but **trust**: where a concept came from, who wrote it, who confirmed it,
whether it is still current, and — for computed values — whether the number was produced the sanctioned
way. All of it optional, all of it plain frontmatter.

## The only required field: `type`

The **only** frontmatter field OKF v0.2 requires is `type` — a non-empty string naming the kind of
concept (e.g. `Concept`, `Procedure`, `Troubleshooting`, `Decision`, `Reference`,
`Attested Computation`). The spec says so explicitly: *"a concept carrying just `type` is fully
conformant."* Everything else is optional, including everything below.

## Recommended frontmatter

Use these whenever they apply; they are recommended, not required:

1. `title`
2. `description` — a single sentence.
3. `resource` — a URI of the underlying asset.
4. `tags` — a list.

Note what is **not** here: `timestamp` was dropped in v0.2. A concept's last content change is now
`generated.at`.

## The trust families (v0.2 §5) — optional, but meaningful when absent

Absence carries meaning: an unverified concept is distinguishable from a verified one. It is never
*rejected* for it.

### `sources` — provenance (§5.1)

The materials a concept derives from, external or internal to the bundle.

```yaml
sources:
  - id: d37824a1d6e8e8af-gltf-meshes         # stable key; the footnote label
    resource: doc:d37824a1d6e8e8af#gltf-meshes
    title: Knight glTF mesh listing
    author: publisher:kaylousberg            # credibility signal (actor convention)
    last_modified: 2026-07-16                # credibility signal
usage_window: { from: 2026-06-01, to: 2026-06-30 }   # SIBLING of sources, not an entry key
```

- `resource` is **required within an entry**. It is either a concrete artifact a consumer can follow
  (absolute URL, bundle-relative path, path into `references/`) **or** a population/scope descriptor it
  cannot (e.g. `all queries in BigQuery project X`).
- `id` is optional but **SHOULD** be present when the body cites the source, because it is the join key.
- The credibility signals are `author`, `usage_count`, and `last_modified`. OKF records **signals, not a
  verdict** — it deliberately refuses to store a credibility score, because a score is subjective,
  unportable across consumers, and goes stale.

**Per-claim attribution is a markdown footnote whose label is a `sources[].id`:**

```markdown
- claim:rig-canonical-joints — Every rigged character shares 23 deform joints.[^d37824a1d6e8e8af-gltf-meshes]

[^d37824a1d6e8e8af-gltf-meshes]: Knight glTF mesh listing
```

Consumers resolve attribution through the matching `sources` entry, **not** by parsing the footnote
prose. Labels are keyed rather than positional (`sources[0]`) on purpose: agents constantly rewrite these
documents, and a positional index misattributes silently the moment the list is reordered.

### `generated` and `verified` — trust (§5.2)

```yaml
generated: { by: okf-drafting-traceability/1.0, at: 2026-08-12T00:00:00Z }
verified:  { by: human:eric-zimmerman, at: 2026-08-20T09:00:00Z }
```

Kept distinct because **who wrote a concept need not be who confirmed it**.

- `generated.by` is required within `generated`; `generated.at` marks the last meaningful content change.
- `verified` is a **list** of `{ by, at }` verification events (independent checks — a human sign-off
  plus a nightly process, say). "How recently" is the latest `at`.
- A single verifier MAY be written as a bare mapping without the list dash. **Consumers MUST treat a bare
  mapping as a one-element list.**
- **This skill never writes `verified`.** It is a review outcome, owned by `okf-review-maintenance`.

### Trust tiers (§5.3) — derived, never stored

| `verified` state | Tier |
|---|---|
| key absent | **unverified** |
| present, non-`human:` actors only | **machine-confirmed** |
| present, at least one `human:<id>` actor | **human-reviewed** |

Tiers are advisory signals, not access control.

### `status` and `stale_after` — lifecycle (§5.4, §5.5)

```yaml
status: draft            # draft | stable | deprecated;  absent ⇒ stable
stale_after: 2027-08-08  # absolute date; stale when today >= stale_after
```

`stale_after` is an absolute date rather than a relative TTL on purpose: it keeps the staleness decision
a plain date comparison with no reference to when the concept was read.

**`status` is the one place the profile collides with v0.2** — see `profile-and-frontmatter.md`.
Governance lives in `review_status`; `status` carries only the three v0.2 values and is derived.

## The actor convention (§7)

Every identity field (`generated.by`, `verified[].by`, `sources[].author`) uses one convention:

| Form | Use |
|---|---|
| `<producer>/<version>` | agents and tools — `okf-drafting-traceability/1.0` |
| `human:<id>` | a person — `human:eric-zimmerman` |
| `process:<id>` | an automated process — `process:generate-okf-asset-bundle` |

Trust classification keys off the `human:` prefix, so producers **MUST** use it for hand-authored or
human-confirmed content. A hand-authored concept whose `generated.by` says `eric-zimmerman` instead of
`human:eric-zimmerman` is silently misclassified as machine output.

## The extension hook (why the org profile is legal)

Producers **MAY** add custom frontmatter keys. Consumers **SHOULD preserve unknown keys** and — promoted
from SHOULD in v0.1 — **MUST NOT reject** documents that carry unrecognized fields. This is the exact
hook the organizational profile uses: it adds governance and traceability keys (`review_status`,
`authority_scope`, `concept_id`, `citations`, `related_*`, …) as extra frontmatter. A bundle using the
profile is still a conformant OKF v0.2 bundle, and a plain OKF reader that ignores those keys still works.

## Reserved filenames

Two filenames are reserved and are **not** concept documents:

- `index.md` — a directory listing, used for progressive disclosure / navigation.
- `log.md` — a chronological history for the directory.

**Every other `.md` file is a concept document** and must carry conformant frontmatter.

**v0.2 tightened the index rule.** Index files contain no frontmatter, *with one exception*: a
**bundle-root** `index.md` MAY carry an `okf_version` key, and nothing else. v0.1 was self-contradictory
here (§6 said "no frontmatter", §11 permitted `okf_version`); v0.2 resolves it. Directory `index.md`
files carrying `type`/`title`/`description`/`timestamp` are non-conforming, and at least one published
validator (`@mfdaves/okf-mcp`) rejects a bundle-root index with any key other than `okf_version`.
`log.md` takes no frontmatter at all.

## Concept ID

A concept's identity in bare OKF is its **file path within the bundle, minus the `.md` suffix** — e.g.
`concepts/order-authorization`. Keep this idea distinct from the profile's `concept_id` frontmatter
field (`concept:order-authorization-workflow`), which gives **path-independent** identity so a concept
can be moved or renamed without breaking references. Both exist; do not conflate them.

## Attested Computation (§10)

A new concept type for when a value must be *computed* a sanctioned way, not just *defined*. Provenance
answers "where did this claim come from"; attestation answers "was this number produced the way we said
it must be."

A sanctioned computation is a **standalone concept**, never a field on the concept that uses it —
because `runtime` defines what `parameters` mean, one computation serves many consumers, and trust state
is per computation. Concepts that need the value link to it with a normal markdown link.

```yaml
type: Attested Computation
runtime: python                                  # REQUIRED for this type
parameters:
  - { name: pack, type: string, required: false }
computation: /analysis/tools/map_uv_regions.py   # or an inline `# Computation` fence
executor:
  resource: /references/executors/run-python.md
  receipt: [argv, stdout_digest, result]
attester:
  resource: /references/attesters/uv-regions.py  # deterministic, NO LLM
```

The critical constraint: **the agent MAY only supply values for the declared `parameters`; it MUST NOT
author or edit the computation.** The attester compares the expanded artifact the receipt carries against
an independently re-derived binding, so a rewritten computation, a swapped file, or a mutated dependency
all fail the check.

Receipts and verdicts are **runtime artifacts and are not stored in the bundle**.

`verified` and attestation are not substitutes: `verified` confirms the *definition* still matches policy
(doc-level, slow, stored); attestation confirms a single *run* produced the value the sanctioned way
(per-call, runtime, not stored).

## Conformance

A bundle is conformant when **every non-reserved `.md` file has parseable YAML frontmatter with a
non-empty `type`**. That rule is unchanged from v0.1. Beyond that, consumers must be tolerant: they must
**not** break on

- missing optional fields (including every trust family above),
- unknown `type` values,
- unknown additional frontmatter keys,
- broken cross-links,
- a missing `index.md`.

When the families *are* present, v0.2 adds consumer rules: MUST treat a bare `verified` mapping as a
one-element list; MUST NOT reject a concept for missing any optional family; SHOULD derive trust tiers
and staleness only from the specified fields; SHOULD surface, not silently drop, a failing attestation.

Tolerance is a feature — it is what keeps a large, partially-curated bundle usable while work is in
progress. `okf_conformance.py` checks the hard rule (non-empty `type` on every non-reserved `.md`) and
additionally reports v0.2 family violations, which are quality signals rather than conformance failures.

## Cross-linking

Concepts relate to each other with **normal Markdown links**. There is no special relationship syntax.

- **Bundle-absolute** links begin with `/` (recommended) — e.g. `[authorization](/concepts/order-authorization)`.
- A link from concept A to concept B **asserts a relationship**, and the *surrounding prose* conveys what
  that relationship is (depends on, supersedes, refines, contradicts, …). See `relationships.md`.

Because links can break without breaking conformance, broken links are a *quality* signal handled in
validation/review — not a hard conformance failure.

**Path-valued fields** (§6.2) are `resource`, `sources[].resource`, `computation`, `executor.resource`,
and `attester.resource`. Each accepts an absolute URL, a bundle-relative path beginning with `/`, or a
relative path. A `sources[].resource` may instead be a scope descriptor, in which case it is not a path.

## The `references/` convention (§6.3)

A `references/` subdirectory conventionally mirrors external material, run instructions, or code as
first-class concepts within the bundle. Sources, executors, and attesters commonly point into it
(`references/attesters/uv-regions.py`). It is a naming convention, not a requirement.
