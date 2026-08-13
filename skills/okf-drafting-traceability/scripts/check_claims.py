#!/usr/bin/env python3
"""
Claim / citation / profile check for a single OKF concept. Standard library only.

Enforces the iron rule -- NO CLAIM WITHOUT A RESOLVABLE ANCHOR -- and the profile's drafting invariants:

  1. Required profile keys present: type, review_status, authority_scope, concept_id.
  2. review_status is a draft state (this skill never emits `approved`), and the OKF v0.2 `status`
     agrees with it under the documented mapping.
  3. Every `- claim:<id>` line under `# Claims` has a matching `citations` entry.
  4. Each cited `source_ref` is a VALID anchor (per the shared anchor grammar via _okf.valid_anchor).
  5. Inference claims are labeled: a claim whose body statement is marked derived MUST carry a
     non-empty `derived_from` list of valid anchors on its citation; and any citation that declares
     `derived_from` must have it non-empty and all-valid.
  6. OKF v0.2 provenance agrees with the profile's citations, in BOTH directions:
       - every distinct citation anchor appears once in `sources`, with the derived id;
       - every markdown footnote label in the body resolves to a `sources[].id`;
       - every `sources[].id` is reachable from at least one claim footnote.
     Footnotes are how v0.2 attributes an individual claim (§5.1), so a label that does not resolve
     is a silently broken attribution, not a cosmetic issue.
  7. `generated.by` follows the actor convention, and `verified` is absent -- drafting never
     confirms its own output; `verified` is written by okf-review-maintenance.

Usage:
    python check_claims.py knowledge/concepts/order-authorization-workflow.md

Exit code is nonzero on any violation.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import (  # noqa: E402
    derive_status,
    normalize_verified,
    read_frontmatter,
    source_id,
    valid_actor,
    valid_anchor,
)

REQUIRED_KEYS = ["type", "review_status", "authority_scope", "concept_id"]
DRAFT_STATES = {"draft", "needs_review"}
CLAIM_ID_RE = re.compile(r"claim:[a-z0-9][a-z0-9-]*")
# A claim body line, e.g.  "- claim:auth-seq-001 — The service validates ..."
CLAIM_LINE_RE = re.compile(r"^\s*-\s*(claim:[a-z0-9][a-z0-9-]*)\b(.*)$")
# A footnote reference `[^label]` -- but NOT a footnote definition `[^label]:` at line start.
FOOTNOTE_REF_RE = re.compile(r"\[\^([A-Za-z0-9][A-Za-z0-9._-]*)\]")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^([A-Za-z0-9][A-Za-z0-9._-]*)\]:", re.MULTILINE)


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

    # 2. draft review_status, and the derived v0.2 status agreeing with it
    review_status = fm.get("review_status")
    if review_status == "approved":
        errors.append("review_status is `approved` -- drafting must never approve; approval is a "
                      "human review gate")
    elif review_status is not None and review_status not in DRAFT_STATES:
        errors.append("review_status %r is not a drafting state (expected draft or needs_review)"
                      % review_status)
    if "status" in fm and review_status is not None:
        expected = derive_status(review_status)
        if fm["status"] != expected:
            errors.append("status is %r but review_status %r derives %r (v0.2 §5.4; `status` is "
                          "derived, never hand-set)" % (fm["status"], review_status, expected))
    if fm.get("timestamp") is not None and fm.get("generated") is None:
        errors.append("legacy `timestamp` with no `generated`; v0.2 supersedes it with "
                      "`generated: {by, at}` (§13.1)")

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

    # 6. v0.2 provenance: sources <-> citations <-> footnotes, both directions
    errors.extend(_check_provenance(fm, body, cite_by_id))

    # 7. trust fields
    generated = fm.get("generated")
    if generated is None:
        errors.append("missing `generated: {by, at}` (v0.2 §5.2) -- a consumer cannot tell who "
                      "produced this content or when")
    elif not isinstance(generated, dict):
        errors.append("`generated` must be a mapping {by, at}, got %r" % type(generated).__name__)
    else:
        by = generated.get("by")
        if not by:
            errors.append("`generated.by` is required within `generated` (§5.2)")
        elif not valid_actor(by):
            errors.append("`generated.by` %r does not follow the actor convention "
                          "(human:<id> | process:<id> | <producer>/<version>, §7)" % by)
        if not generated.get("at"):
            errors.append("`generated.at` is absent")
    try:
        if normalize_verified(fm):
            errors.append("`verified` is set -- drafting never confirms its own output; `verified` "
                          "is written by okf-review-maintenance (§5.2)")
    except ValueError as exc:
        errors.append(str(exc))

    return errors


def _check_provenance(fm, body, cite_by_id):
    """Cross-check frontmatter `sources` against `citations` and the body's footnotes."""
    errors = []

    # Every distinct anchor used by a citation, in first-seen order.
    anchors = []
    for c in cite_by_id.values():
        for anchor in [c.get("source_ref"), *(c.get("derived_from") or [])]:
            if isinstance(anchor, str) and anchor and anchor not in anchors:
                anchors.append(anchor)

    sources = fm.get("sources")
    if sources is None:
        if anchors:
            errors.append("missing `sources` (v0.2 §5.1) -- %d distinct citation anchor(s) have no "
                          "document-level provenance entry" % len(anchors))
        return errors
    if not isinstance(sources, list):
        errors.append("`sources` must be a list")
        return errors

    by_id = {}
    for i, entry in enumerate(sources):
        if not isinstance(entry, dict):
            errors.append("`sources[%d]` must be a mapping" % i)
            continue
        resource = entry.get("resource")
        if not resource:
            errors.append("`sources[%d].resource` is required within an entry (§5.1)" % i)
            continue
        sid = entry.get("id")
        if not sid:
            errors.append("`sources[%d]` has no `id`; an id is required for per-claim attribution "
                          "because it is the footnote label (§5.1)" % i)
            continue
        expected = source_id(str(resource))
        if sid != expected:
            errors.append("`sources[%d].id` is %r but %r derives %r" % (i, sid, resource, expected))
        if sid in by_id:
            errors.append("duplicate `sources` id %r" % sid)
        by_id[sid] = resource

    resources = set(by_id.values())
    for anchor in anchors:
        if anchor not in resources:
            errors.append("citation anchor %r has no `sources` entry" % anchor)

    # Footnotes: every reference resolves to a sources id, every definition matches a reference,
    # and every sources id is actually attributed somewhere.
    definitions = set(FOOTNOTE_DEF_RE.findall(body))
    # Strip the definition LINES before scanning for references -- a label legitimately appears in
    # both roles, so subtracting the definition set would erase every real reference.
    body_without_defs = "\n".join(
        line for line in body.splitlines() if not FOOTNOTE_DEF_RE.match(line)
    )
    references = set(FOOTNOTE_REF_RE.findall(body_without_defs))
    for label in sorted(references):
        if label not in by_id:
            errors.append("footnote [^%s] does not resolve to a `sources[].id`" % label)
    for label in sorted(definitions - references):
        errors.append("footnote definition [^%s] is never referenced" % label)
    for label in sorted(references - definitions):
        errors.append("footnote [^%s] is referenced but never defined" % label)

    # A `sources` entry is legitimately reachable two ways: directly, as the anchor a claim
    # footnotes, or indirectly, as one of the supporting anchors in an inference's `derived_from`.
    # Only the first gets a footnote -- a derived claim footnotes its primary `source_ref`, not the
    # whole supporting set -- so requiring a footnote for every entry would reject correctly-labeled
    # synthesis. What must not exist is an entry nothing references at all.
    supporting = {
        source_id(a)
        for c in cite_by_id.values()
        for a in (c.get("derived_from") or [])
        if isinstance(a, str)
    }
    for sid in sorted(set(by_id) - references - supporting):
        errors.append("`sources` id %r is unreachable: no claim footnotes it and no citation lists "
                      "it in derived_from; add [^%s] to the claim it supports or drop the entry"
                      % (sid, sid))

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
