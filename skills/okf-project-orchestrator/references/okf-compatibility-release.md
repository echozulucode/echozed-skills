# OKF compatibility, migration, and release decisions

## Work packages

- **OKF-SK-1.1 Â· Format migration:** Plan and stage the supported subset of explicit 0.1 â†’ 0.2, 0.1 â†’ 0.3, and 0.2 â†’ 0.3 bundles. Do not mutate a source or reuse an existing destination. The receipt binds all visible file paths and SHA-256 hashes to both sides and identifies structured reference targets and verification-tier changes.
- **OKF-SK-1.2 Â· Compatibility regression:** Keep synthetic fixtures that exercise the converter. No automatic format detection, downgrade, or in-place migration.
- **OKF-SK-2.1 Â· Release eligibility:** Evaluate trusted exact-bundle receipts for two explicit policies: low-risk internal machine checks, and independent human approval. This is a dry gate only; deployment, protected receipt issuance, and evidence-checker integration remain disabled/unconfigured.

## Operating model

The agent is the day-to-day maintainer: it owns the backlog, coordinates mapping and curation, maintains drafts, runs migration tests, and records the result with its service identity and model/run ID. Keep intake, authoring, and review as separate write boundaries. Mapping and curation can run together for small bundles. The maintainer does not select the trusted CI identity or control the release policy. A model run is not a human reviewer. A release decision is not a new OKF verification event.

## Run locally

From the orchestrator folder:

    python -B -m unittest discover -s tests -v
    python scripts/okf_migrate.py plan SOURCE --to 0.3 > reviewed-plan.json
    python scripts/okf_migrate.py stage SOURCE NEW_DESTINATION --plan reviewed-plan.json

Use Python 3.11+ and PyYAML. On PowerShell use PowerShell 7 UTF-8 redirection, not Windows PowerShell UTF-16 output. Keep the plan outside the source. Inspect the exact receipt before staging. Preserve original source snapshots, including hidden material that OKF does not ingest. The script preserves paths, Markdown body bytes, non-Markdown bytes and unknown supported YAML values, but can normalize frontmatter layout and comments. It does not interpret custom extension relationships or prove semantic validity of existing body links. For this scope, preserving body bytes and file paths preserves standard relative link destinations; named anchors and custom fields still need validation. Colliding root/sibling links, missing known path field targets, legacy body citations, reserved-file metadata, unsupported date formats and attested computations stop for review. Legacy timestamps are retained without inventing a producer. Drafting or migration is not approval.

Set OKF03_CHECKER to the pinned upstream validate.py (CI sets it) for strict 0.3 validation of the synthetic migration outputs. Set OKF02_CHECKER to the legacy validate_okf.py for a local base-only 0.2 check. The latter is not Profile 2.0 publication and is not required by CI because that checker is currently installed-only. The fixture tests still run route and preservation checks without either external checker.

## Release eligibility only

The 0.3 evaluator verifies the digest and exact scope of the bundle, trusted policy file and trusted CI receipt passed by an external caller. The release job must protect and supply those expected digests independently of the maintainer, generate its own capture/conformance/evidence/ledger statuses and scope, verify reviewer identity externally, package only the exact visible paths from that receipt, and bind the destination. A hash is not a signature, and an arbitrary CLI user supplying both a JSON file and its digest is not a trusted approver. The reference checker does not assert truth and must not be the only evidence behind a receipt. The human-required path also requires a human different from the maintainer. Public/sensitive/high-risk releases retain explicit approval, and internal-machine never admits them. Unknown evidence, drafts-only bundles, a changed snapshot or an unconfigured destination are blocked.

The legacy 0.2 publication path is unchanged. For 0.3, do not treat an eligible synthetic verdict as enabling publication or execute any push, upload, or tagging step. Before production, wire a protected policy/receipt issuer and independently verify access control, expiry/revocation, and release artifact identity. No production credentials or publish integration is supplied.
