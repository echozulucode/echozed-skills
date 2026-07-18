#!/usr/bin/env python3
"""
Scaffold a knowledge-project directory: create the layout, materialize the canonical schemas into
_schemas/, and copy the shared conventions into _conventions/. Standard library only.

The materialized _schemas/ and _conventions/ are the SOURCE OF TRUTH the specialized OKF skills read,
so all six skills stay consistent even when installed separately.

Usage:
    python scaffold_project.py --target path/to/knowledge-project [--force]
"""

import argparse
import shutil
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_SRC = SKILL_ROOT / "assets" / "schemas"
TEMPLATES_SRC = SKILL_ROOT / "assets" / "templates"
REFS_SRC = SKILL_ROOT / "references"

LAYOUT = [
    "_schemas",
    "_conventions",
    "workflow/backlog",
    "workflow/review-queue",
    "sources/manifests",
    "sources/baselines",
    "extraction/normalized",
    "extraction/anchors",
    "extraction/reports",
    "analysis/repositories",
    "analysis/interfaces",
    "analysis/models",
    "analysis/terminology",
    "analysis/contradictions",
    "candidates/topics",
    "candidates/merges",
    "candidates/rejects",
    "knowledge/concepts",
    "knowledge/procedures",
    "knowledge/troubleshooting",
    "knowledge/decisions",
    "knowledge/references",
    "reviews/interviews",
    "reviews/review-records",
    "reviews/corrections",
    "reviews/invalidations",
    "validation/schemas",
    "validation/reports",
    "generated/search",
    "generated/graph",
    "generated/change-impact",
    "generated/traceability",
    "generated/dashboards",
    "generated/onboarding",
]

# reference files copied into _conventions/ (so specialized skills can read the shared contract)
CONVENTIONS = [
    ("process-and-phases.md", REFS_SRC / "process-and-phases.md"),
    ("state-model.md", REFS_SRC / "state-model.md"),
    ("authority-model.md", REFS_SRC / "authority-model.md"),
    ("repository-layout.md", REFS_SRC / "repository-layout.md"),
    ("okf-profile.md", REFS_SRC / "okf-profile.md"),
    ("anchor-formats.md", SCHEMAS_SRC / "anchor-formats.md"),
]

# top-level + placed files copied from templates
PLACED = [
    ("project.yaml", TEMPLATES_SRC / "project.yaml"),
    ("scope.yaml", TEMPLATES_SRC / "scope.yaml"),
    ("workflow/status.yaml", TEMPLATES_SRC / "status.yaml"),
    ("workflow/decisions.md", TEMPLATES_SRC / "decisions.md"),
    ("validation/quality-gates.yaml", TEMPLATES_SRC / "quality-gates.yaml"),
]


def main():
    ap = argparse.ArgumentParser(description="Scaffold an OKF knowledge project.")
    ap.add_argument("--target", required=True, help="Directory to create the project in.")
    ap.add_argument("--force", action="store_true", help="Overwrite existing schema/convention files.")
    args = ap.parse_args()

    target = Path(args.target)
    target.mkdir(parents=True, exist_ok=True)

    for rel in LAYOUT:
        (target / rel).mkdir(parents=True, exist_ok=True)
        # keep empty dirs in git
        keep = target / rel / ".gitkeep"
        if not any((target / rel).iterdir()):
            keep.write_text("", encoding="utf-8")

    # canonical schemas
    for schema in sorted(SCHEMAS_SRC.glob("*.json")):
        dst = target / "_schemas" / schema.name
        if dst.exists() and not args.force:
            continue
        shutil.copyfile(schema, dst)

    # conventions
    for name, src in CONVENTIONS:
        dst = target / "_conventions" / name
        if dst.exists() and not args.force:
            continue
        if src.exists():
            shutil.copyfile(src, dst)

    # placed template files (never overwrite user edits unless --force)
    for rel, src in PLACED:
        dst = target / rel
        if dst.exists() and not args.force:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists():
            shutil.copyfile(src, dst)

    # drop .gitkeep from any directory that ended up with real files
    for keep in target.rglob(".gitkeep"):
        siblings = [p for p in keep.parent.iterdir() if p.name != ".gitkeep"]
        if siblings:
            keep.unlink()

    print("Scaffolded OKF knowledge project at: %s" % target)
    print("  _schemas/      %d schema files" % len(list((target / "_schemas").glob("*.json"))))
    print("  _conventions/  %d convention docs" % len(list((target / "_conventions").glob("*.md"))))
    print("Next: edit project.yaml + scope.yaml, approve the authority matrix, then run Phase 1 (intake).")


if __name__ == "__main__":
    main()
