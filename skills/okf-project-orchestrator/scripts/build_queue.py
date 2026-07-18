#!/usr/bin/env python3
"""
Derive the next work items from source manifests + workflow/status.yaml, grouped by the owning skill
and phase. This is a planning aid: it turns "where is everything" into "what to do next" without
recomputing the whole corpus. Standard library only (YAML via _okf).

Usage:
    python build_queue.py [--project .]

Writes workflow/backlog/next-queue.md and prints it.
"""

import argparse
from pathlib import Path

from _okf import load_yaml

# which skill/phase handles moving an item out of a given status
NEXT_ACTION = {
    "discovered": ("okf-corpus-intake", "Phase 1: pin + inventory this source"),
    "inventoried": ("okf-corpus-intake", "Phase 2: extract faithful text + anchors"),
    "extracted": ("okf-repo-model-mapper / okf-topic-curation-planner",
                  "Phase 3/4: map topology, then discover candidate topics"),
    "candidate": ("okf-topic-curation-planner", "Phase 4/5: triage, dedup, plan batch"),
    "awaiting_sme": ("okf-review-maintenance", "Phase 7: prepare SME packet"),
    "accepted_for_drafting": ("okf-drafting-traceability", "Phase 6: draft concept with claims+citations"),
    "draft": ("okf-drafting-traceability", "Phase 6: complete claims/citations, then submit for review"),
    "needs_review": ("okf-review-maintenance", "Phase 7: SME review"),
    "awaiting_review": ("okf-review-maintenance", "Phase 7: SME review"),
    "disputed": ("okf-review-maintenance", "Phase 7: resolve contradiction or mark disputed"),
    "verified": ("okf-project-orchestrator", "Phase 8/9: validate + approve + publish"),
    "revalidation_required": ("okf-review-maintenance", "Phase 10: revalidate impacted claims"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    args = ap.parse_args()
    root = Path(args.project)

    status = load_yaml(root / "workflow" / "status.yaml") or {}
    items = status.get("items") or []

    # include sources from manifests that are not yet in the ledger
    manifest_dir = root / "sources" / "manifests"
    known_ids = {i.get("id") for i in items}
    if manifest_dir.exists():
        for m in manifest_dir.glob("*.y*ml"):
            man = load_yaml(m) or {}
            sid = man.get("source_id")
            if sid and sid not in known_ids:
                items.append({"id": sid, "level": "source",
                              "status": man.get("status", "discovered")})

    buckets = {}
    for it in items:
        status_val = it.get("status", "unknown")
        action = NEXT_ACTION.get(status_val)
        if not action:
            continue  # terminal / no queued action (approved, published, out_of_scope, duplicate, invalidated)
        skill, desc = action
        buckets.setdefault(skill, []).append((it.get("id", "?"), status_val, desc))

    lines = ["# Next work queue", ""]
    if not buckets:
        lines.append("_Nothing queued — all items are in terminal or awaiting-human states._")
    for skill in sorted(buckets):
        lines.append("## %s" % skill)
        for iid, st, desc in sorted(buckets[skill]):
            lines.append("- **%s** (%s) — %s" % (iid, st, desc))
        lines.append("")

    out = root / "workflow" / "backlog" / "next-queue.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("Wrote %s" % out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
