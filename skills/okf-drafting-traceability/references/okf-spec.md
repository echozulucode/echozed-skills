# OKF v0.1 — the facts this skill relies on

Verified against the live `GoogleCloudPlatform/knowledge-catalog` OKF v0.1 specification. Inside a
scaffolded project, `_conventions/` and `_schemas/` are the source of truth; this file is the standalone
fallback and the "why" behind the checks.

## What an OKF bundle is

OKF v0.1 is **a directory of Markdown files with YAML frontmatter**. That is the whole data model. There
is no database, no required index, no schema server — a bundle is portable and you could tar it up and
ship it. The `knowledge/` subtree of the knowledge project *is* the OKF bundle; everything outside it is
project machinery around the bundle.

## The only required field: `type`

The **only** frontmatter field OKF v0.1 requires is `type` — a non-empty string naming the kind of
concept (e.g. `Concept`, `Procedure`, `Troubleshooting`, `Decision`, `Reference`). Everything else is
optional.

## Recommended frontmatter (priority order)

Use these whenever they apply; they are recommended, not required:

1. `title`
2. `description` — a single sentence.
3. `resource` — a URI of the underlying asset.
4. `tags` — a list.
5. `timestamp` — ISO 8601 of the last meaningful change.

## The extension hook (why the org profile is legal)

Producers **MAY** add custom frontmatter keys. Consumers **SHOULD preserve unknown keys** and **SHOULD
NOT reject** documents that carry unrecognized fields. This is the exact hook the organizational profile
uses: it adds governance and traceability keys (`status`, `authority_scope`, `concept_id`, `citations`,
`related_*`, …) as extra frontmatter. A bundle using the profile is still a conformant OKF v0.1 bundle,
and a plain OKF reader that ignores those keys still works.

## Reserved filenames

Two filenames are reserved and are **not** concept documents:

- `index.md` — a directory listing, used for progressive disclosure / navigation.
- `log.md` — a chronological history for the directory.

**Every other `.md` file is a concept document** and must carry conformant frontmatter.

## Concept ID

A concept's identity in bare OKF is its **file path within the bundle, minus the `.md` suffix** — e.g.
`concepts/order-authorization`. Keep this idea distinct from the profile's `concept_id` frontmatter
field (`concept:order-authorization-workflow`), which gives **path-independent** identity so a concept
can be moved or renamed without breaking references. Both exist; do not conflate them.

## Conformance

A bundle is conformant when **every non-reserved `.md` file has parseable YAML frontmatter with a
non-empty `type`**. Beyond that, consumers must be tolerant: they must **not** break on

- missing optional fields,
- unknown `type` values,
- broken cross-links,
- a missing `index.md`.

Tolerance is a feature — it is what keeps a large, partially-curated bundle usable while work is in
progress. `okf_conformance.py` checks exactly this: non-empty `type` on every non-reserved `.md`, and it
reports the reserved files rather than flagging them.

## Cross-linking

Concepts relate to each other with **normal Markdown links**. There is no special relationship syntax.

- **Bundle-absolute** links begin with `/` (recommended) — e.g. `[authorization](/concepts/order-authorization)`.
- A link from concept A to concept B **asserts a relationship**, and the *surrounding prose* conveys what
  that relationship is (depends on, supersedes, refines, contradicts, …). See `relationships.md`.

Because links can break without breaking conformance, broken links are a *quality* signal handled in
validation/review — not a hard conformance failure.
