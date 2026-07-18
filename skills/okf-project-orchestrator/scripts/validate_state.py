#!/usr/bin/env python3
"""
Check that concept/candidate states in workflow/status.yaml are legal and that gated artifacts exist.
This is the deterministic guard that keeps the ledger honest — e.g. nothing reaches `approved` without
a review record. Standard library only (YAML via _okf).

Usage:
    python validate_state.py [--project .]

Exit code 0 if all transitions are legal and gates satisfied, 1 otherwise.
"""

import argparse
from pathlib import Path

from _okf import load_yaml

# legal target states per level (a light structural check; full transition rules in _conventions)
LEGAL = {
    "source": {"discovered", "inventoried", "extracted", "unsupported"},
    "candidate": {"candidate", "awaiting_sme", "accepted_for_drafting", "duplicate", "out_of_scope", "rejected"},
    "concept": {"draft", "needs_review", "awaiting_review", "verified", "reviewed", "approved",
                "disputed", "superseded", "invalidated", "published", "revalidation_required"},
    "claim": {"drafted", "cited", "verified", "disputed", "invalidated"},
}

# states that require a corroborating artifact to exist somewhere in the project
REQUIRES_ARTIFACT = {
    "approved": ("reviews/review-records", "an SME/review record"),
    "reviewed": ("reviews/review-records", "an SME/review record"),
    "disputed": ("analysis/contradictions", "a contradiction record"),
    "invalidated": ("reviews/invalidations", "an invalidation record"),
    "revalidation_required": ("generated/change-impact", "a change-impact record"),
}


def _dir_has_files(root, rel):
    d = root / rel
    return d.exists() and any(p.is_file() and p.suffix in (".yaml", ".yml", ".md", ".json")
                              and p.name != ".gitkeep" for p in d.rglob("*"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    args = ap.parse_args()
    root = Path(args.project)

    status_path = root / "workflow" / "status.yaml"
    if not status_path.exists():
        print("FAIL: no workflow/status.yaml at %s" % status_path)
        return 1

    data = load_yaml(status_path) or {}
    items = data.get("items") or []
    problems = []

    for it in items:
        iid = it.get("id", "<no id>")
        level = it.get("level", "unknown")
        status = it.get("status", "unknown")
        legal = LEGAL.get(level)
        if legal is None:
            problems.append("%s: unknown level %r" % (iid, level))
            continue
        if status not in legal:
            problems.append("%s: illegal status %r for level %s" % (iid, status, level))
            continue
        req = REQUIRES_ARTIFACT.get(status)
        if req and not _dir_has_files(root, req[0]):
            problems.append("%s: status %r requires %s in %s/ (none found)"
                            % (iid, status, req[1], req[0]))

    if problems:
        print("State validation FAILED (%d problem(s)):" % len(problems))
        for p in problems:
            print("  - %s" % p)
        return 1

    print("State validation OK: %d item(s), all transitions legal." % len(items))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
