#!/usr/bin/env python3
"""
Claim / citation / profile check for a single OKF concept. Standard library only.

Enforces the iron rule -- NO CLAIM WITHOUT A RESOLVABLE ANCHOR -- and the profile's drafting invariants:

  1. Required profile keys present: type, status, authority_scope, concept_id.
  2. status is a draft state (this skill never emits `approved`).
  3. Every `- claim:<id>` line under `# Claims` has a matching `citations` entry.
  4. Each cited `source_ref` is a VALID anchor (per the shared anchor grammar via _okf.valid_anchor).
  5. Inference claims are labeled: a claim whose body statement is marked derived MUST carry a
     non-empty `derived_from` list of valid anchors on its citation; and any citation that declares
     `derived_from` must have it non-empty and all-valid.

Usage:
    python check_claims.py knowledge/concepts/order-authorization-workflow.md

Exit code is nonzero on any violation.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import read_frontmatter, valid_anchor  # noqa: E402

REQUIRED_KEYS = ["type", "status", "authority_scope", "concept_id"]
DRAFT_STATES = {"draft", "needs_review"}
CLAIM_ID_RE = re.compile(r"claim:[a-z0-9][a-z0-9-]*")
# A claim body line, e.g.  "- claim:auth-seq-001 — The service validates ..."
CLAIM_LINE_RE = re.compile(r"^\s*-\s*(claim:[a-z0-9][a-z0-9-]*)\b(.*)$")


def _claims_section(body):
    """Yield (claim_id, statement_text) for each claim under the `# Claims` heading.

    A claim statement may wrap across several indented continuation lines; those are folded into the
    statement so that a derived/inference marker on a later line is not missed.
    """
    in_claims = False
    cur_id = None
    cur_parts = []

    def flush():
        if cur_id is not None:
            return cur_id, " ".join(cur_parts).strip()
        return None

    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            out = flush()
            if out:
                yield out
            cur_id, cur_parts = None, []
            in_claims = stripped.lower().lstrip("# ").startswith("claims")
            continue
        if not in_claims:
            continue
        m = CLAIM_LINE_RE.match(line)
        if m:
            out = flush()
            if out:
                yield out
            cur_id, cur_parts = m.group(1), [m.group(2)]
        elif stripped == "" or stripped.startswith("- "):
            # blank line or a non-claim list item ends the current claim statement
            out = flush()
            if out:
                yield out
            cur_id, cur_parts = None, []
        elif cur_id is not None:
            # indented continuation of the current claim statement
            cur_parts.append(stripped)
    out = flush()
    if out:
        yield out


def _is_derived_statement(statement):
    """Heuristic authoring convention: a derived/inferred claim says so in its statement."""
    return "derived" in statement.lower() or "inferred" in statement.lower()


def check(path):
    errors = []
    text = Path(path).read_text(encoding="utf-8")
    try:
        fm, body = read_frontmatter(text)
    except Exception as exc:
        return ["unparseable YAML frontmatter: %s" % exc]
    if not isinstance(fm, dict):
        return ["missing YAML frontmatter"]

    # 1. required keys
    for k in REQUIRED_KEYS:
        v = fm.get(k)
        if v is None or (isinstance(v, str) and v.strip() == ""):
            errors.append("missing required profile key: %s" % k)

    # 2. draft status
    status = fm.get("status")
    if status == "approved":
        errors.append("status is `approved` -- drafting must never approve; approval is a human review gate")
    elif status is not None and status not in DRAFT_STATES:
        errors.append("status %r is not a drafting state (expected draft or needs_review)" % status)

    # index citations by claim_id
    citations = fm.get("citations") or []
    if not isinstance(citations, list):
        errors.append("`citations` must be a list")
        citations = []
    cite_by_id = {}
    for i, c in enumerate(citations):
        if not isinstance(c, dict):
            errors.append("citation #%d is not a mapping" % i)
            continue
        cid = c.get("claim_id")
        if not cid:
            errors.append("citation #%d has no claim_id" % i)
            continue
        cite_by_id[cid] = c
        ref = c.get("source_ref")
        if not valid_anchor(ref):
            errors.append("citation %s: source_ref is not a valid anchor: %r" % (cid, ref))
        df = c.get("derived_from")
        if df is not None:
            if not isinstance(df, list) or not df:
                errors.append("citation %s: derived_from must be a non-empty list" % cid)
            else:
                for a in df:
                    if not valid_anchor(a):
                        errors.append("citation %s: derived_from anchor invalid: %r" % (cid, a))

    # 3-5. every body claim has a valid, correctly-labeled citation
    body_claims = list(_claims_section(body))
    if not body_claims:
        errors.append("no claims found under a `# Claims` heading")
    for cid, statement in body_claims:
        c = cite_by_id.get(cid)
        if c is None:
            errors.append("claim %s has no matching citations entry (no claim without an anchor)" % cid)
            continue
        if _is_derived_statement(statement):
            df = c.get("derived_from")
            if not isinstance(df, list) or not df:
                errors.append(
                    "claim %s reads as a derived/inferred claim but its citation lacks a non-empty "
                    "derived_from label" % cid
                )

    # orphan citations (a citation for a claim not in the body) -- warn, not fatal
    body_ids = {cid for cid, _ in body_claims}
    for cid in cite_by_id:
        if cid not in body_ids:
            print("WARN  citation for %s has no matching claim line under # Claims" % cid)

    return errors


def main(argv):
    if len(argv) != 1:
        print("usage: check_claims.py <concept.md>", file=sys.stderr)
        return 2
    path = Path(argv[0])
    if not path.is_file():
        print("error: not a file: %s" % path, file=sys.stderr)
        return 2
    errors = check(path)
    if errors:
        print("FAIL  %s" % path)
        for e in errors:
            print("  - %s" % e)
        return 1
    print("OK    %s -- all claims cited to valid anchors; inference labeled; profile keys present" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
