#!/usr/bin/env python3
"""
Lint candidate topic records before hand-off. Standard library only.

For each candidate in a directory (candidates/topics/*.y{,a}ml), verify it carries the things a candidate
must have to be accepted for drafting:

  * at least one evidence ref whose anchor is VALID per the shared anchor grammar (valid_anchor),
  * a `status`,
  * a `proposed_owner`,
  * a `scope_class`.

Also checks the required schema identity fields (candidate_id, proposed_title, proposed_type) so a
malformed record is caught here rather than downstream. Prints one line per violation and exits non-zero
if any candidate fails. A candidate that fails the lint is NOT ready to be accepted for drafting.

Usage:
    python candidate_lint.py --dir candidates/topics
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import load_yaml, valid_anchor  # noqa: E402

_VALID_STATUS = {
    "candidate", "awaiting_sme", "accepted_for_drafting", "duplicate", "out_of_scope", "rejected",
}
_VALID_SCOPE = {"in_scope", "out_of_scope", "deferred"}


def _lint_candidate(data):
    """Return a list of violation strings for one candidate dict (empty == clean)."""
    problems = []

    cid = data.get("candidate_id")
    if not (isinstance(cid, str) and cid):
        problems.append("missing candidate_id")
    elif not (cid.startswith("cand:") and cid[5:6].isalnum()):
        problems.append("candidate_id %r does not match cand:<slug>" % cid)

    if not (isinstance(data.get("proposed_title"), str) and data.get("proposed_title")):
        problems.append("missing proposed_title")
    if not (isinstance(data.get("proposed_type"), str) and data.get("proposed_type")):
        problems.append("missing proposed_type")

    # >=1 evidence ref with a VALID anchor.
    evidence = data.get("evidence") or []
    if not isinstance(evidence, list) or not evidence:
        problems.append("no evidence refs (need >=1 with a valid anchor)")
    else:
        anchors = [ev.get("ref") for ev in evidence if isinstance(ev, dict)]
        valid = [a for a in anchors if valid_anchor(a)]
        if not valid:
            problems.append("no evidence ref has a valid anchor (refs: %s)"
                            % (", ".join(str(a) for a in anchors) or "none"))
        else:
            for a in anchors:
                if not valid_anchor(a):
                    problems.append("invalid anchor: %r" % a)

    status = data.get("status")
    if not status:
        problems.append("missing status")
    elif status not in _VALID_STATUS:
        problems.append("status %r not in %s" % (status, sorted(_VALID_STATUS)))

    if not data.get("proposed_owner"):
        problems.append("missing proposed_owner")

    scope = data.get("scope_class")
    if not scope:
        problems.append("missing scope_class")
    elif scope not in _VALID_SCOPE:
        problems.append("scope_class %r not in %s" % (scope, sorted(_VALID_SCOPE)))

    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint candidate topic records.")
    ap.add_argument("--dir", required=True, help="directory of candidate topic YAMLs")
    args = ap.parse_args(argv)

    dir_path = Path(args.dir)
    if not dir_path.is_dir():
        print("error: --dir is not a directory: %s" % dir_path, file=sys.stderr)
        return 2

    files = [p for p in sorted(dir_path.iterdir())
             if p.is_file() and p.suffix.lower() in (".yaml", ".yml")]
    if not files:
        print("no candidate topics found in %s" % dir_path)
        return 0

    total_violations = 0
    clean = 0
    for p in files:
        try:
            data = load_yaml(p)
        except Exception as exc:  # a record that will not parse is itself a violation
            print("%s: FAIL - could not parse (%s)" % (p.name, exc))
            total_violations += 1
            continue
        if not isinstance(data, dict):
            print("%s: FAIL - not a mapping" % p.name)
            total_violations += 1
            continue
        problems = _lint_candidate(data)
        if problems:
            for msg in problems:
                print("%s: FAIL - %s" % (p.name, msg))
            total_violations += len(problems)
        else:
            clean += 1

    print("---")
    print("checked %d candidate(s): %d clean, %d violation(s)"
          % (len(files), clean, total_violations))
    return 1 if total_violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
