#!/usr/bin/env python3
"""
Summarize extraction completeness and collect recorded uncertainty (OKF Phase 2).

Reads a knowledge-project's `extraction/` (and `sources/`) subtree and rolls up:
  - how many normalized extraction files exist and how many anchor lists back them,
  - per-source completeness pulled from any hand-authored reports in `extraction/reports/`,
  - every recorded uncertainty item, grouped by severity,
  - sources still marked `discovered`/`unsupported` in `sources/manifests/`.

The machine-computed roll-up is written to `extraction/reports/_summary.yaml`. Hand-authored per-source
reports (see assets/templates/extraction-report.yaml) are read but never overwritten — honest,
human-recorded uncertainty is the point, and this script only aggregates it.

Standard library only.

Usage:
    python extraction_report.py --project path/to/knowledge-project
    python extraction_report.py --project DIR [--out path/to/summary.yaml]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import load_yaml, dump_yaml  # noqa: E402


def load_reports(reports_dir):
    reports = []
    if not reports_dir.exists():
        return reports
    for p in sorted(reports_dir.glob("*.yaml")):
        if p.name.startswith("_"):
            continue
        try:
            data = load_yaml(p)
        except Exception as exc:  # a malformed report should be surfaced, not crash the roll-up
            reports.append({"_path": p.name, "_error": str(exc)})
            continue
        if isinstance(data, dict):
            data["_path"] = p.name
            reports.append(data)
    return reports


def load_manifests(manifest_dir):
    manifests = []
    if not manifest_dir.exists():
        return manifests
    for p in sorted(manifest_dir.glob("*.yaml")):
        try:
            data = load_yaml(p)
        except Exception:
            continue
        if isinstance(data, dict):
            manifests.append(data)
    return manifests


def main():
    ap = argparse.ArgumentParser(description="Summarize extraction completeness + uncertainty.")
    ap.add_argument("--project", required=True, help="Knowledge-project root (contains extraction/, sources/).")
    ap.add_argument("--out", default=None, help="Output path (default: extraction/reports/_summary.yaml).")
    args = ap.parse_args()

    project = Path(args.project).resolve()
    extraction = project / "extraction"
    normalized = extraction / "normalized"
    anchors = extraction / "anchors"
    reports_dir = extraction / "reports"
    manifest_dir = project / "sources" / "manifests"

    if not extraction.exists():
        ap.error("no extraction/ directory under %s" % project)

    normalized_files = [p for p in normalized.rglob("*") if p.is_file()] if normalized.exists() else []
    anchor_files = [p for p in anchors.rglob("*") if p.is_file()] if anchors.exists() else []
    reports = load_reports(reports_dir)
    manifests = load_manifests(manifest_dir)

    # roll up completeness + uncertainty from hand-authored reports
    severity_counts = {"high": 0, "medium": 0, "low": 0, "unspecified": 0}
    uncertainty_items = []
    completeness = []
    parse_errors = []
    for r in reports:
        if "_error" in r:
            parse_errors.append({"report": r.get("_path"), "error": r["_error"]})
            continue
        comp = r.get("completeness") or {}
        completeness.append({
            "source_id": r.get("source_id"),
            "report": r.get("_path"),
            "percent": comp.get("percent"),
            "units_extracted": comp.get("units_extracted"),
            "units_total": comp.get("units_total"),
            "status": r.get("status"),
        })
        for item in (r.get("uncertainty") or []):
            sev = (item.get("severity") or "unspecified").lower()
            if sev not in severity_counts:
                sev = "unspecified"
            severity_counts[sev] += 1
            uncertainty_items.append({
                "source_id": r.get("source_id"),
                "kind": item.get("kind"),
                "location": item.get("location"),
                "severity": sev,
                "note": item.get("note"),
            })

    # manifests needing attention
    not_extracted = [
        {"source_id": m.get("source_id"), "status": m.get("status"), "path": m.get("path")}
        for m in manifests
        if m.get("status") in ("discovered", "unsupported")
    ]

    percents = [c["percent"] for c in completeness if isinstance(c.get("percent"), (int, float))]
    avg_percent = round(sum(percents) / len(percents), 1) if percents else None

    summary = {
        "project": str(project).replace("\\", "/"),
        "counts": {
            "normalized_files": len(normalized_files),
            "anchor_lists": len(anchor_files),
            "source_manifests": len(manifests),
            "extraction_reports": len([r for r in reports if "_error" not in r]),
        },
        "completeness": {
            "reports_with_percent": len(percents),
            "average_percent": avg_percent,
            "per_source": completeness,
        },
        "uncertainty": {
            "total_items": len(uncertainty_items),
            "by_severity": severity_counts,
            "items": uncertainty_items,
        },
        "needs_attention": {
            "sources_not_extracted": not_extracted,
            "report_parse_errors": parse_errors,
        },
    }

    out = Path(args.out) if args.out else (reports_dir / "_summary.yaml")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(dump_yaml(summary), encoding="utf-8")

    print("Extraction summary written to %s" % out)
    print("  normalized files: %d | anchor lists: %d | reports: %d" % (
        len(normalized_files), len(anchor_files), summary["counts"]["extraction_reports"]))
    print("  average completeness: %s%%" % (avg_percent if avg_percent is not None else "n/a"))
    print("  uncertainty items: %d (high=%d medium=%d low=%d)" % (
        len(uncertainty_items), severity_counts["high"], severity_counts["medium"], severity_counts["low"]))
    if not_extracted:
        print("  %d source(s) still discovered/unsupported — see needs_attention." % len(not_extracted))
    if parse_errors:
        print("  WARNING: %d report(s) failed to parse — see needs_attention.report_parse_errors." % len(parse_errors))


if __name__ == "__main__":
    main()
