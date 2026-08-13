#!/usr/bin/env python3
"""
Freshness sweep over an OKF knowledge bundle.

Walk knowledge/**/*.md and flag every concept that is stale. OKF v0.2 5.5 defines staleness as
`today >= stale_after`, using an ABSOLUTE date rather than a relative TTL precisely so the decision is a
plain date comparison with no reference to when the concept was read. `stale_after` is read first; the
profile's legacy `review_due` is the fallback for documents that have not been migrated.

Note the boundary difference: v0.2 says stale ON the date (`>=`), where `review_due` was historically
read as overdue only AFTER it (`<`). This script follows the spec -- a concept is stale on its
`stale_after` day.

Stale concepts should become SME review packets rather than being served as current truth. Freshness is
an axis of its own: a concept can be `status: stable`, human-reviewed, and stale at the same time.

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
        # v0.2 `stale_after` wins; `review_due` is the pre-migration fallback.
        source_key = "stale_after" if fm.get("stale_after") is not None else "review_due"
        due_raw = fm.get(source_key)
        due = _parse_date(due_raw)
        if due is None:
            undated.append((concept_id, str(path), due_raw))
            continue
        # v0.2 5.5: stale ON the date, not after it.
        if (today >= due) if source_key == "stale_after" else (due < today):
            stale.append((concept_id, str(path), due))
        else:
            ok += 1
    return stale, undated, ok


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Flag OKF concepts that are stale per `stale_after` (v0.2 5.5), falling back to "
                    "the legacy `review_due`.")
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
        print("\nSTALE (stale_after reached, or legacy review_due past) -- open an SME review packet "
              "for each:")
        for cid, path, due in sorted(stale, key=lambda r: r[2]):
            print("  [%s] %s  (due %s)  %s" % ("STALE", cid, due.isoformat(), path))
    if undated:
        print("\nNO stale_after / review_due (cannot assess freshness):")
        for cid, path, raw in undated:
            print("  [%s] %s  (stale_after/review_due=%r)  %s" % ("UNDATED", cid, raw, path))
    if not stale and not undated:
        print("\nAll concepts are within their review window.")

    # Exit non-zero when there is freshness debt, so it can gate a publish sweep.
    return 1 if stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
