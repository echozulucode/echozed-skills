#!/usr/bin/env python3
"""
Freshness / review-due sweep over an OKF knowledge bundle.

Walk knowledge/**/*.md, read each concept's frontmatter `review_due`, and flag every concept whose
review_due is strictly before --today (default: today's date). Stale concepts should become SME review
packets rather than being served as current truth.

Usage:
    python freshness_scan.py --knowledge path/to/knowledge [--today YYYY-MM-DD]

Stdlib only. Imports the shared helper _okf.
"""

import argparse
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import read_frontmatter, iter_files  # noqa: E402

RESERVED = {"index.md", "log.md"}


def _parse_date(value):
    """Parse an ISO YYYY-MM-DD date from a string or date object; return datetime.date or None."""
    if isinstance(value, datetime.date):
        return value
    if not isinstance(value, str):
        return None
    s = value.strip().strip('"').strip("'")
    if not s:
        return None
    try:
        return datetime.date.fromisoformat(s[:10])
    except ValueError:
        return None


def scan(knowledge_dir, today):
    stale, undated, ok = [], [], 0
    for path in iter_files(knowledge_dir, {".md"}):
        if path.name.lower() in RESERVED:
            continue
        fm, _ = read_frontmatter(path.read_text(encoding="utf-8"))
        if not fm:
            continue
        concept_id = fm.get("concept_id") or str(path)
        due_raw = fm.get("review_due")
        due = _parse_date(due_raw)
        if due is None:
            undated.append((concept_id, str(path), due_raw))
            continue
        if due < today:
            stale.append((concept_id, str(path), due))
        else:
            ok += 1
    return stale, undated, ok


def main(argv=None):
    ap = argparse.ArgumentParser(description="Flag OKF concepts past their review_due date.")
    ap.add_argument("--knowledge", required=True, help="Path to the knowledge/ bundle.")
    ap.add_argument("--today", help="Reference date YYYY-MM-DD (default: system today).")
    args = ap.parse_args(argv)

    today = _parse_date(args.today) if args.today else datetime.date.today()
    if today is None:
        ap.error("--today must be YYYY-MM-DD")

    root = Path(args.knowledge)
    if not root.exists():
        ap.error("knowledge dir not found: %s" % root)

    stale, undated, ok = scan(root, today)

    print("Freshness sweep as of %s  (root: %s)" % (today.isoformat(), root))
    print("  up-to-date: %d   stale: %d   undated: %d" % (ok, len(stale), len(undated)))
    if stale:
        print("\nOVERDUE (review_due in the past) — open an SME review packet for each:")
        for cid, path, due in sorted(stale, key=lambda r: r[2]):
            print("  [%s] %s  (due %s)  %s" % ("STALE", cid, due.isoformat(), path))
    if undated:
        print("\nNO review_due (cannot assess freshness):")
        for cid, path, raw in undated:
            print("  [%s] %s  (review_due=%r)  %s" % ("UNDATED", cid, raw, path))
    if not stale and not undated:
        print("\nAll concepts are within their review window.")

    # Exit non-zero when there is freshness debt, so it can gate a publish sweep.
    return 1 if stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
