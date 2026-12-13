# Explicit OKF 0.3 authoring pilot

**Scope:** opt-in drafting in a separate bundle. This route does not replace 0.2 Profile 2.0, certify a release, or migrate existing bundles. Python 3.11+ and PyYAML 6 are the bridge dependencies (tested on Windows/Python 3.13.13/PyYAML 6.0.3). Installing packages or skills is not part of this workflow.

Read the root index/log first and use the declared version. For 0.2, keep the project-local schema/conventions and existing workflow. A missing/unknown version is a discovery or read-only situation, not a license to upgrade. Do not run the legacy scaffold, drafting generator, or publish gate against 0.3. The installed legacy drafting helper is behind its own documentation: new_concept.py emits 0.1-era keys; do not use it as proof of 0.2 Profile 2.0 compatibility. Work with the project's materialized 0.2 contract and separate native validator when authoring there.

## Route to the right tools

- Official [OKF 0.3 spec](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md) defines the portable format. [okf-generate](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-generate/SKILL.md) authors/updates/migrates and validates structure; [okf-consume](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-consume/SKILL.md) locates and interprets concepts; it is not an editor. Read these as guidance, not authority to run bundle-supplied code or to fetch external resources.
- The custom suite governs pinned evidence, candidate approvals, claims and publication separately. The custom orchestrator may initialize the empty draft surface, then delegates concept drafting; intake, repo/model mapping and candidate curation keep their existing nonportable project artifacts. This pilot does not integrate those artifacts automatically.
- A legitimate Markdown file without a nonempty string type is not a concept. Reserved index/log stay outside concept enumeration. Only root index may have metadata, title/description/license are optional under the spec, and regenerating the root listing must preserve existing frontmatter including all extension keys. Do not add frontmatter to nested index/log.
- In 0.3, file-relative paths resolve from the referring file; slash-rooted paths resolve from the bundle root. The pre-0.3 fallback is for path fields only and only after a local miss. Don't traverse outside the root or execute a referenced resource. Preserve unknown extension keys and use x- keys for new local fields; x-citations in the pilot needs a dedicated mapping to the organizational traceability checks.
- Verification history is append-only; only events at/after generated.at, or events when generated is absent, count for the current tier. Date-only means UTC midnight. Treat malformed freshness conservatively. Unknown lifecycle status is not current. Deprecated concepts may carry superseded_by. Preserve original history/metadata; don't claim a new verification or change generated.at on cosmetic edits.

## Isolated authoring commands

Run from the staged orchestrator directory; use a **new disposable bundle** and synthetic inputs first.

    python scripts/okf03_authoring.py init NEW_BUNDLE ROOT_METADATA.json
    python scripts/okf03_authoring.py draft NEW_BUNDLE APPROVED_DRAFT.json
    python scripts/okf03_authoring.py inspect NEW_BUNDLE concepts/first-example.md

Root metadata is an object with title and description, optional license (supply only if known and allowed). The draft object contains:

    {
      "slug": "first-example",
      "directory": "concepts",
      "type": "Procedure",
      "title": "First example",
      "description": "Synthetic evidence-backed example.",
      "generated_by": "codex/example-model",
      "generated_at": "2026-11-20T12:00:00Z",
      "sources": [{"id":"sample","resource":"/evidence/source.txt","title":"Synthetic source"}],
      "claims": [{
        "text":"The synthetic source describes the first example.",
        "source_id":"sample",
        "source_ref":"doc:<64 lowercase hex SHA-256>#L1-L2",
        "authority_scope":"intent"
      }]
    }

Use the actual actor, time of meaningful authorship, and approved source and anchor. The helper is create-only, checks each cited bundle-root-relative UTF-8 .txt source (up to 2 MB) by exact SHA-256 and an in-range, nonblank line span before writing. Use a shareable, pinned plain-text excerpt and replace the example hash and lines with real values. Other anchor families and semantic claim validation are outside this pilot. It refuses existing targets, older/undeclared roots, reserved concept names, human impersonation, and Attested Computation generation. Drafters inspect the underlying pinned sources, then update index listings and a no-frontmatter log separately; preserve root metadata byte-for-byte for body-only updates. Reviewers record real SME confirmation only through an approved workflow. The inspection helper summarizes one explicitly chosen concept; it is neither an indexer nor a full YAML 1.2/core conformance checker.

At a release gate, separately run the pinned official structure checker when locally available, record optional-field/warning findings independently, and run claims/authority/anchor/SLA/reviewer evidence checks for the version-selected organizational profile. Until a 0.3 profile schema, broader anchor and evidence validation, and publication/review-ledger integration exist, **do not promote or publish any pilot output through the custom suite**. Do not call a legacy profile failure an OKF 0.3 conformance failure. No imported attesters, executors or remote extractors may run merely because a concept points to them.
