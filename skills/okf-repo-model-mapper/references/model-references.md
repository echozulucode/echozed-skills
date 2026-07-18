# Model and diagram references

Models and diagrams are **design authority** artifacts. Like contracts, they stay native: this skill
**references** SysML v2 elements and **preserves** diagram source text. It does not restate a model in
prose and does not reduce a diagram to a screenshot.

## SysML v2 element anchoring

Anchor a model element by its element ID and the model version — never by prose description:

```
model:REPO#ELEMENT_ID@MODEL_VERSION
```

- `REPO` — the model repository/project identifier (matches the manifest).
- `ELEMENT_ID` — the stable element identifier (the SysML v2 element UUID/qualified ID). Prefer the
  stable ID over a human name; names get refactored, IDs persist. If you only have a qualified name +
  package path, record it as the fallback but mark the anchor lower-confidence.
- `MODEL_VERSION` — the pinned model version/commit from the manifest.

Example: `model:avionics-arch#a7f3e2c1-part-AuthGateway@2026-Q2`.

**Reference, do not restate.** A model-map entry captures the anchor, the element kind (part def, port,
requirement, connection, action, state, verification case…), and a short human label for navigation —
not a paraphrase of the model's semantics. The model file at `@MODEL_VERSION` remains the authority.

### authority_scope for model elements

A SysML v2 element is authoritative for **architecture, requirements structure, and verification
relations within MBSE scope** (`design_authority`, `model_element_reference`). It is **not**
authoritative for software implementation details that were never synced into the model. When you link a
model element to a code symbol (design intent ↔ implementation), keep the two scopes distinct exactly as
with contracts: the model says what was *designed*, the code says what is *implemented*. Disagreement is
a finding to route to review, not something to reconcile silently.

If Cameo / the SysML v2 API or the `sysmlv2-*` MCP tools are available in the session, use them to
resolve element IDs and versions authoritatively rather than hand-typing IDs. They are an optional
upgrade; when absent, take IDs from the exported model text/JSON in the manifest.

## Diagram source preservation

The rule: **preserve textual/source form when it exists.** A rendered PNG alone is a dead end — you
cannot anchor into it, diff it, or re-render it. Store the source and anchor into it:

```
diagram:PATH#node_or_block_id
```

| Format | What to preserve | Anchor target |
|---|---|---|
| **Mermaid** | the ```mermaid fenced source (renders natively in GitHub/Markdown surfaces) | node/subgraph id |
| **PlantUML** | the `.puml` / `@startuml…@enduml` source | element alias / id |
| **Graphviz DOT** | the `.dot` source | node/cluster id |
| **draw.io / diagrams.net** | the native `.drawio` XML, **or** SVG **with embedded XML metadata** — never a flattened screenshot | mxCell/element id (from the embedded XML) |

Store the native source (or SVG-with-XML) under `analysis/models/` alongside the model-map entry. If
only a screenshot exists, that is an **unresolved** diagram reference: record the image, flag it, and ask
intake/SME for the source — do not fabricate node IDs from what the picture looks like.

```
unresolved:
  - target: diagram source for "auth-sequence.png"
    reason: "only a rasterized screenshot exists; no mermaid/plantuml/drawio source found"
```

## Model/diagram → code and → contract edges

Architecture-to-implementation edges are AI interpretation and get reviewed. Typical questions review
will ask (do not answer them yourself as fact): *is this dependency architectural intent or accidental
implementation coupling?* Record the edge with `interpretation: architectural | incidental | unknown`
and a confidence, and keep both endpoints pinned to their baselines. An edge you cannot substantiate is
unresolved, not asserted.
