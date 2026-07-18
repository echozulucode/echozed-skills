#!/usr/bin/env python3
"""
Emit stable `doc:` anchors for the extraction classes this skill handles directly (OKF Phase 2).

- `.md` / `.txt`  -> heading anchors (doc:HASH#heading=...) and paragraph-index anchors
                     (doc:HASH#para=N). Markdown ATX headings (`#`..`######`) become heading anchors.
- `.csv` / `.tsv` -> a spreadsheet-style anchor (doc:HASH#sheet=NAME/range=A1:<col><rows>) covering the
                     populated range, plus a header-range anchor when a header row is present.

FILEHASH is the sha256 of the file (matching the manifest content_hash), so an anchor is pinned to exact
content. Richer classes (code symbols, OpenAPI/AsyncAPI pointers, SysML elements, PPTX shapes, XLSX
ranges) follow references/anchoring.md and are emitted by later phases / tools, not this script.

Writes one anchor list per source into the output directory. Standard library only.

Usage:
    python make_anchors.py --root path/to/project/extraction/normalized --out path/to/project/extraction/anchors
"""

import argparse
import csv
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import dump_yaml, valid_anchor  # noqa: E402

TEXT_EXT = {".md", ".markdown", ".txt"}
CSV_EXT = {".csv", ".tsv"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pct_escape(text):
    """Minimal percent-escaping so a heading is safe inside an anchor location (spaces, #, /)."""
    out = []
    for ch in text.strip():
        if ch.isalnum() or ch in "._-":
            out.append(ch)
        elif ch == " ":
            out.append("%20")
        else:
            out.append("%%%02X" % ord(ch) if ord(ch) < 256 else ch)
    return "".join(out)


def col_letter(n):
    """0-based column index -> spreadsheet letter (0->A, 26->AA)."""
    s = ""
    n += 1
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def anchors_for_text(path, digest):
    anchors = []
    para_idx = 0
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            if 1 <= level <= 6 and (stripped[level:level + 1] == " " or stripped[level:] == ""):
                heading = stripped[level:].strip()
                anchors.append({
                    "anchor": "doc:%s#heading=%s" % (digest[:16], pct_escape(heading)),
                    "kind": "heading",
                    "level": level,
                    "text": heading,
                })
                continue
        para_idx += 1
        anchors.append({
            "anchor": "doc:%s#para=%d" % (digest[:16], para_idx),
            "kind": "paragraph",
            "index": para_idx,
            "preview": stripped[:80],
        })
    return anchors


def anchors_for_csv(path, digest):
    delim = "\t" if path.suffix.lower() == ".tsv" else ","
    rows = []
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.reader(f, delimiter=delim):
            rows.append(row)
    anchors = []
    sheet = pct_escape(path.stem)
    if not rows:
        return anchors
    ncols = max(len(r) for r in rows)
    nrows = len(rows)
    full_range = "A1:%s%d" % (col_letter(ncols - 1), nrows)
    anchors.append({
        "anchor": "doc:%s#sheet=%s/range=%s" % (digest[:16], sheet, full_range),
        "kind": "sheet_range",
        "sheet": path.stem,
        "range": full_range,
        "rows": nrows,
        "cols": ncols,
    })
    # header-row anchor when the first row looks like a header (all non-empty, no pure numbers)
    header = rows[0]
    if header and all(c.strip() for c in header) and not all(c.strip().replace(".", "").isdigit() for c in header):
        hdr_range = "A1:%s1" % col_letter(len(header) - 1)
        anchors.append({
            "anchor": "doc:%s#sheet=%s/range=%s" % (digest[:16], sheet, hdr_range),
            "kind": "header_row",
            "sheet": path.stem,
            "range": hdr_range,
            "columns": [c.strip() for c in header],
        })
    return anchors


def main():
    ap = argparse.ArgumentParser(description="Emit doc: anchors for .md/.txt/.csv extraction files.")
    ap.add_argument("--root", required=True, help="Directory of normalized extraction files to anchor.")
    ap.add_argument("--out", required=True, help="Output directory for anchor lists (extraction/anchors).")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        ap.error("root does not exist: %s" % root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    total_files = 0
    total_anchors = 0
    invalid = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        if ext in TEXT_EXT:
            digest = sha256_file(path)
            anchors = anchors_for_text(path, digest)
        elif ext in CSV_EXT:
            digest = sha256_file(path)
            anchors = anchors_for_csv(path, digest)
        else:
            continue

        for a in anchors:
            if not valid_anchor(a["anchor"]):
                invalid += 1

        rel = path.relative_to(root)
        record = {
            "source_path": str(rel).replace("\\", "/"),
            "content_hash": digest,
            "anchor_count": len(anchors),
            "anchors": anchors,
        }
        dst = out / (str(rel).replace("\\", "/").replace("/", "__") + ".anchors.yaml")
        dst.write_text(dump_yaml(record), encoding="utf-8")
        total_files += 1
        total_anchors += len(anchors)

    print("Emitted %d anchors across %d files into %s" % (total_anchors, total_files, out))
    if invalid:
        print("WARNING: %d anchors did not match the canonical grammar — investigate before drafting." % invalid)


if __name__ == "__main__":
    main()
