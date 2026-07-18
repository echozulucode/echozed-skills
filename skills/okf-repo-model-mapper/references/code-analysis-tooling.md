# Code-analysis tooling: recommended upgrades and the bundled fallback

The bundled scripts (`index_symbols.py`, `repo_topology.py`) are **stdlib-only, regex/heuristic**. They
run anywhere with just Python and produce anchors that resolve against a pinned commit. They are
deliberately the floor, not the ceiling. Each external tool below raises fidelity for a cost; none is
**required**, and every one degrades gracefully to the bundled fallback.

The governing caution: a symbol index or dependency graph is **evidence for later claims**. A confident
wrong edge is worse than a missing one (see the resolve-or-flag rule). Better tooling narrows the gap
between "what the regex guessed" and "what the compiler knows" — but even the best tool's output is
machine fact about *syntax/semantics*, not about *architectural intent*. Intent is an AI-plus-human call.

## Tree-sitter

- **What**: fast, incremental parser generating concrete syntax trees for many languages. Excellent for
  robust symbol extraction (functions, classes, methods, nesting) without a build.
- **When to use**: replace the regex in `index_symbols.py` when you need accurate qualified names,
  nested scopes, decorators/annotations, or multi-line signatures the regex mishandles. Ideal for a
  polyglot corpus because one tool covers most languages.
- **Caveat**: concrete syntax is **not semantic truth**. A Tree-sitter tree tells you a call token
  `foo(` exists; it does not resolve which `foo` across imports/overloads. Do not treat CST node
  presence as a resolved cross-repo edge.
- **Bundled fallback**: per-language regex for `def`/`class`/`function`/`func`/`fn`/`public … (`
  signatures, plus brace/indent heuristics for qualified names. Comment in `index_symbols.py` notes
  where Tree-sitter would slot in.

## Semgrep

- **What**: rule-based pattern matching across a broad language set, syntax-aware (matches on structure,
  not raw text).
- **When to use**: to find specific patterns that become edges or annotations — e.g. every HTTP handler
  registration, every message-publish call, every place a given client library is invoked. Good for
  contract↔code linking heuristics (find the route that maps to an OpenAPI path).
- **Caveat**: **rule quality determines value.** A weak rule set produces noisy or empty results and a
  false sense of coverage. Rules are per-pattern, so absence of a match is not absence of the pattern.
- **Bundled fallback**: `repo_topology.py` uses regex for `import`/`require`/`include`/`use` statements;
  a Semgrep rule set would find dynamic/programmatic imports the regex cannot.

## CodeQL

- **What**: builds a **semantic, build-aware database** and answers queries with real name/type
  resolution, data flow, and call graphs.
- **When to use**: when you need *true* cross-repo call paths, precise callee resolution, or data-flow
  reachability (e.g. "does the authorization token actually flow from this operation into that service")
  — the highest-fidelity option for the call-path use cases this skill is asked about.
- **Caveat**: **setup cost.** It needs a working build (or extractor) per language and per repo, plus
  query authoring. Not every repo in a heterogeneous corpus will build cleanly. Budget accordingly;
  reserve it for the subsystems where call-path precision actually matters.
- **Bundled fallback**: heuristic import edges + AI-narrated call path across them, with every uncertain
  hop flagged unresolved rather than asserted.

## Sourcegraph (or equivalent multi-repo code intelligence)

- **What**: cross-repository search, references, and navigation over the whole corpus at once.
- **When to use**: interactively, to *find* where a symbol is defined/used across repos before you
  encode an edge, and to sanity-check that a proposed contract↔symbol link points at the real
  implementation. Great for the human/AI review step.
- **Caveat**: platform/hosting choice depends on self-hosting and security needs; indexing freshness and
  repo coverage bound what it can answer. It is a navigation aid, not a source of pinned anchors — always
  re-pin any edge you accept to the manifest's `@COMMIT`.
- **Bundled fallback**: `Grep`/`Glob` across the checked-out repos plus the per-repo `symbol-index.yaml`.

## ctags

- **What**: classic tag index of definitions; near-universal, tiny dependency.
- **When to use**: a cheap upgrade over regex for definition locations when Tree-sitter is unavailable.
- **Caveat**: definitions only, no call graph, coarse qualified names.
- **Bundled fallback**: the regex extractor already covers the same ground for the common languages.

## Rule of thumb

Start with the bundled scripts to get a resolved-or-flagged baseline for the whole corpus quickly. Then
spend tool budget (Tree-sitter → Semgrep → CodeQL) only on the subsystems where a downstream concept
needs call-path precision. Record which tool produced an edge so review knows the fidelity behind it.
