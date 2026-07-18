#!/usr/bin/env python3
"""
OKF v0.1 conformance check for a knowledge/ bundle. Standard library only.

Conformance rule (OKF v0.1): every NON-RESERVED `.md` file has parseable YAML frontmatter with a
non-empty `type`. Reserved files (`index.md`, `log.md`) are directory machinery, not concepts, and are
reported but not required to be concepts. Consumers must tolerate missing optional fields, unknown
`type` values, broken links, and missing index files -- so this check is deliberately narrow.

Usage:
    python okf_conformance.py knowledge/
    python okf_conformance.py knowledge/concepts/order-authorization-workflow.md

Exit code is nonzero if any non-reserved .md fails conformance.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import read_frontmatter, iter_files  # noqa: E402

RESERVED = {"index.md", "log.md"}


def check_file(path):
    """Return (ok, kind, message). kind in {reserved, concept}."""
    name = path.name.lower()
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as exc:  # pragma: no cover - io dependent
        return False, "concept", "could not read file: %s" % exc

    try:
        fm, _ = read_frontmatter(text)
    except Exception as exc:
        return False, "concept", "unparseable YAML frontmatter: %s" % exc

    if name in RESERVED:
        return True, "reserved", "reserved file"

    if not isinstance(fm, dict):
        return False, "concept", "missing YAML frontmatter"
    t = fm.get("type")
    if not isinstance(t, str) or t.strip() == "":
        return False, "concept", "missing or empty required `type`"
    return True, "concept", "type=%s" % t


def main(argv):
    if len(argv) != 1:
        print("usage: okf_conformance.py <knowledge-dir-or-md-file>", file=sys.stderr)
        return 2
    target = Path(argv[0])
    if not target.exists():
        print("error: path does not exist: %s" % target, file=sys.stderr)
        return 2

    files = [target] if target.is_file() else sorted(iter_files(target, {".md"}))
    if not files:
        print("warning: no .md files found under %s" % target)
        return 0

    failures = []
    reserved = []
    concepts = 0
    for f in files:
        ok, kind, msg = check_file(f)
        if kind == "reserved":
            reserved.append(f)
            continue
        concepts += 1
        if not ok:
            failures.append((f, msg))
        else:
            print("OK    %s (%s)" % (f, msg))

    for f in reserved:
        print("RSVD  %s (reserved: not a concept)" % f)

    for f, msg in failures:
        print("FAIL  %s -- %s" % (f, msg))

    print("\n%d concept file(s), %d reserved, %d failure(s)." % (concepts, len(reserved), len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
