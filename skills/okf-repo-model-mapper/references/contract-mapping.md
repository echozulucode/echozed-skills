# Contract mapping: anchoring OpenAPI/AsyncAPI and linking to code

Contracts (OpenAPI, AsyncAPI) are **native machine-readable specifications**. Keep them native: this
skill references operations by anchor, it never rewrites a contract into prose. Downstream drafting may
*describe* a contract, but the authoritative artifact stays the spec file at its pinned `@VERSION`.

## OpenAPI operation anchoring

Version comes from `info.version` in the spec → that is the `@VERSION` in the anchor. Enumerate every
`paths` entry × HTTP method into an operation. Emit **both** anchor forms for each operation:

- **operationId form** (preferred when present, stable across path edits):
  `spec:partner-api@2026-06-01#authorizeOrder`
- **JSON-Pointer form** (always available, derived from the path):
  `spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post`

JSON Pointer escaping is mandatory: `/` → `~1`, `~` → `~0`. So `POST /orders/authorize` becomes
`/paths/~1orders~1authorize/post`. `scripts/map_openapi.py` emits both automatically; prefer the
operationId form in downstream citations and keep the pointer form as the fallback that survives a
missing/renamed operationId.

Schemas may also be anchored (`spec:NAME@VERSION#/components/schemas/Order`) when a claim is about a
data shape rather than an operation.

## AsyncAPI channel/message/operation anchoring

AsyncAPI describes event-driven contracts. Version again from `info.version`. Enumerate:

- **channels** — `spec:orders-events@1.4.0#/channels/~1orders~1authorized`
- **operations** (AsyncAPI 3.x `operations`, or the `publish`/`subscribe` actions under a channel in
  2.x) — anchor by operationId when present, else JSON Pointer.
- **messages** — `spec:orders-events@1.4.0#/components/messages/OrderAuthorized`

`scripts/map_asyncapi.py` handles both the 2.x (publish/subscribe under channels) and 3.x (top-level
`operations` referencing channels) shapes, and writes to `analysis/interfaces/`.

## Linking a contract operation to the implementing code symbol

This is the high-value, AI-plus-review step. You are creating a **contract↔symbol edge**:

```
- operation_anchor: spec:partner-api@2026-06-01#authorizeOrder
  implemented_by: repo:partner-api@a1b2c3d#com.acme.partner.OrderController.authorize
  interpretation: implements        # implements | partial | candidate | unknown
  confidence: medium
  evidence: "route @PostMapping(\"/orders/authorize\") on OrderController.authorize"
```

### Keep authority_scope distinct — this is the whole point

The contract and the code are **two different authorities about two different things**:

| Side | Authoritative for | authority_scope tag |
|---|---|---|
| OpenAPI/AsyncAPI operation | the **promise** — the contract surface the org publishes | `contract` / `event_contract` |
| Code symbol | the **implemented** behavior actually present at the commit | `implemented` |

Never collapse "what the API promises" and "what the service does" into one claim. They can *disagree*
— that is contract drift, and it is a finding, not an error to smooth over. Record both anchors with
their own scope so a later contradiction/review step can ask an SME "does the published contract match
deployed behavior for release X?" and answer `validated` / `partially_validated` / `drift_detected`.

### When you cannot resolve the link

If you cannot confidently name the implementing symbol — no obvious route annotation, generated
dispatch, framework magic, or the symbol index did not cover that repo — **flag it unresolved**:

```
unresolved:
  - operation_anchor: spec:partner-api@2026-06-01#authorizeOrder
    target: implementing code symbol
    reason: "no route-to-handler mapping found by regex; needs Semgrep route rule or CodeQL"
```

A visible unresolved contract↔symbol edge is correct and useful. A **guessed** link that points at the
wrong handler is a silent corruption that every downstream claim inherits. Do not guess.

## Cross-repo authorization call paths

The common ask ("map the cross-repo authorization call path between payments-core and partner-api and
link the OpenAPI operations to the implementing Java symbols") is assembled from three deterministic
inputs plus one AI narration:

1. per-repo `symbol-index.yaml` for each repo (from `index_symbols.py`),
2. per-repo dependency edges (from `repo_topology.py`),
3. the OpenAPI/AsyncAPI contract maps (from `map_openapi.py` / `map_asyncapi.py`),
4. your narration stitching operation → controller symbol → downstream client call → the other repo's
   operation, with **each hop either resolved to an anchor or flagged unresolved.**

Label the narration as interpretation (reviewed), and keep every hop's anchor pinned to its baseline.

## Anchors produced here feed three downstream layers

A `repo:` or `spec:` anchor emitted by this skill is consumed in three different places, and they are
not substitutes for one another:

| Layer | What the anchor becomes | Granularity |
|---|---|---|
| `citations[].source_ref` | the evidence backing one claim | per claim |
| `sources[]` (OKF v0.2 5.1) | document-level provenance, id from `_okf.source_id()` | per document |
| `related_operations` / `related_symbols` | the reverse index the diff pipeline walks | per concept |

`sources` is derived mechanically from `citations`, so it never contains an anchor no claim cites. The
`related_*` arrays legitimately do — a test that exercises the behavior, an operation in the
neighborhood — and dropping them in favor of `sources` would silently shrink the reverse index that
change-impact depends on. Emit anchors that are valid under `_okf.valid_anchor` and pinned
(`@COMMIT`, `@VERSION`); everything downstream assumes both.
