#!/usr/bin/env python3
"""
Roll up workflow/status.yaml into a dashboard: counts by level and status, plus risk flags
(stalled reviews, failed gates, freshness debt). Writes generated/dashboards/status.md and prints a
summary. Standard library only (YAML via _okf).

Usage:
    python status_report.py [--project .]
"""

import argparse
from collections import Counter
from pathlib import Path

from _okf import load_yaml


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".", help="Path to the knowledge-project root.")
    args = ap.parse_args()
    root = Path(args.project)

    status_path = root / "workflow" / "status.yaml"
    if not status_path.exists():
        print("No workflow/status.yaml found at %s" % status_path)
        return 1

    data = load_yaml(status_path) or {}
    items = data.get("items") or []

    by_level = Counter(i.get("level", "unknown") for i in items)
    by_status = Counter(i.get("status", "unknown") for i in items)

    # risk flags
    stalled = [i for i in items if i.get("status") in ("awaiting_review", "awaiting_sme")]
    disputed = [i for i in items if i.get("status") == "disputed"]
    invalidated = [i for i in items if i.get("status") == "invalidated"]

    lines = []
    lines.append("# Project status dashboard")
    lines.append("")
    lines.append("Project: %s  |  Phase: %s  |  Baseline: %s"
                 % (data.get("project_id", "?"), data.get("current_phase", "?"), data.get("baseline")))
    lines.append("")
    lines.append("## Counts by level")
    for lvl, n in sorted(by_level.items()):
        lines.append("- %s: %d" % (lvl, n))
    lines.append("")
    lines.append("## Counts by status")
    for st, n in sorted(by_status.items()):
        lines.append("- %s: %d" % (st, n))
    lines.append("")
    lines.append("## Risk flags")
    lines.append("- Awaiting review/SME: %d" % len(stalled))
    lines.append("- Disputed: %d" % len(disputed))
    lines.append("- Invalidated (filtered from baseline): %d" % len(invalidated))

    out = root / "generated" / "dashboards" / "status.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines))
    print("\nWrote %s" % out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
