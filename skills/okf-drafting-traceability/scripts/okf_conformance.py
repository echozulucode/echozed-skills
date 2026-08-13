#!/usr/bin/env python3
"""
OKF v0.2 conformance check for a knowledge/ bundle. Standard library only.

Two tiers, deliberately kept apart:

  CONFORMANCE (hard, exit nonzero) -- OKF v0.2 §11, unchanged from v0.1:
    1. Every NON-RESERVED `.md` file has parseable YAML frontmatter with a non-empty `type`.
    2. Reserved files (`index.md`, `log.md`) are directory machinery, not concepts.
    3. Reserved files are well formed. v0.2 §8 tightened this: an index carries NO frontmatter
       except the bundle-root `index.md`, which may carry `okf_version` AND NOTHING ELSE.
       `log.md` takes no frontmatter at all (§9).

  FAMILY WARNINGS (soft, reported, exit 0) -- the optional v0.2 trust/lifecycle families (§5).
    A consumer MUST NOT reject a concept for these, so neither do we. But when a family IS
    present it should be well formed, and a malformed one is worth surfacing:
      - `status` outside draft|stable|deprecated (§5.4)
      - `status` inconsistent with the profile's `review_status` under the documented mapping
      - `generated` not a mapping, or `generated.by` missing / not an actor (§5.2, §7)
      - `verified` not a mapping-or-list, or an entry missing `by`/`at`, or `by` not an actor
      - `stale_after` not an absolute YYYY-MM-DD date (§5.5)
      - `sources` entries missing the required `resource`, or ids that do not match `source_id()`
      - a legacy `timestamp` with no `generated` (v0.1 leftover; §13.1)

Use --strict to promote family warnings to failures (useful in a repository validator that has
already migrated and wants regressions to break the build).

Usage:
    python okf_conformance.py knowledge/
    python okf_conformance.py knowledge/ --strict
    python okf_conformance.py knowledge/concepts/order-authorization-workflow.md

Exit code is nonzero if any non-reserved .md fails conformance (or, with --strict, if any
family warning was raised).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import (  # noqa: E402
    ISO_DATE_RE,
    STATUS_VALUES,
    derive_status,
    iter_files,
    normalize_verified,
    read_frontmatter,
    source_id,
    valid_actor,
)

RESERVED = {"index.md", "log.md"}


def check_reserved(path, fm, is_bundle_root):
    """OKF v0.2 §8/§9 rules for index.md and log.md. Returns a list of hard failures."""
    name = path.name.lower()
    if not fm:
        return []
    if name == "log.md":
        return ["log.md must not carry frontmatter (v0.2 §9)"]
    # index.md
    if not is_bundle_root:
        return ["only a bundle-root index.md may carry frontmatter (v0.2 §8); found keys: %s"
                % ", ".join(sorted(fm))]
    extra = sorted(k for k in fm if k != "okf_version")
    if extra:
        return ["bundle-root index.md frontmatter may contain only okf_version (v0.2 §8/§12); "
                "also found: %s" % ", ".join(extra)]
    value = fm.get("okf_version")
    if value is None or isinstance(value, (dict, list)) or str(value).strip() == "":
        return ["bundle-root index.md must declare a non-empty scalar okf_version"]
    return []


def check_families(fm):
    """Soft checks on the optional v0.2 families. Returns a list of warning strings."""
    warnings = []

    status = fm.get("status")
    review_status = fm.get("review_status")
    if status is not None:
        if status not in STATUS_VALUES:
            warnings.append("`status` is %r; v0.2 §5.4 defines draft|stable|deprecated "
                            "(governance belongs in `review_status`)" % status)
        elif review_status is not None:
            expected = derive_status(review_status)
            if expected is None:
                warnings.append("`review_status` is %r, which has no defined `status` mapping"
                                % review_status)
            elif expected != status:
                warnings.append("`status` is %r but `review_status: %s` derives %r"
                                % (status, review_status, expected))
    elif review_status is not None:
        warnings.append("`review_status` is set but `status` is absent; v0.2 consumers will read "
                        "the concept as `stable` (§5.4 default)")

    generated = fm.get("generated")
    if generated is not None:
        if not isinstance(generated, dict):
            warnings.append("`generated` must be a mapping {by, at}, got %r "
                            "(a bare string is the v0.1 shape)" % type(generated).__name__)
        else:
            by = generated.get("by")
            if not by:
                warnings.append("`generated.by` is required within `generated` (§5.2)")
            elif not valid_actor(by):
                warnings.append("`generated.by` %r does not follow the actor convention "
                                "(human:<id> | process:<id> | <producer>/<version>, §7)" % by)
            if not generated.get("at"):
                warnings.append("`generated.at` is absent; consumers cannot tell a recent edit "
                                "from a stale fact")
    elif fm.get("timestamp") is not None:
        warnings.append("legacy `timestamp` with no `generated`; v0.2 supersedes it with "
                        "`generated.at` (§13.1)")

    try:
        events = normalize_verified(fm)
    except ValueError as exc:
        warnings.append(str(exc))
        events = []
    for i, event in enumerate(events):
        if not isinstance(event, dict):
            warnings.append("`verified[%d]` must be a mapping {by, at}" % i)
            continue
        by = event.get("by")
        if not by:
            warnings.append("`verified[%d]` has no `by`" % i)
        elif not valid_actor(by):
            warnings.append("`verified[%d].by` %r does not follow the actor convention (§7)" % (i, by))
        if not event.get("at"):
            warnings.append("`verified[%d]` has no `at`" % i)

    stale_after = fm.get("stale_after")
    if stale_after is not None and not ISO_DATE_RE.match(str(stale_after)):
        warnings.append("`stale_after` must be an absolute YYYY-MM-DD date, got %r (§5.5)"
                        % stale_after)

    sources = fm.get("sources")
    if sources is not None:
        if not isinstance(sources, list):
            warnings.append("`sources` must be a list")
        else:
            for i, entry in enumerate(sources):
                if not isinstance(entry, dict):
                    warnings.append("`sources[%d]` must be a mapping" % i)
                    continue
                resource = entry.get("resource")
                if not resource:
                    warnings.append("`sources[%d].resource` is required within an entry (§5.1)" % i)
                    continue
                sid = entry.get("id")
                if sid is not None:
                    expected = source_id(str(resource))
                    if sid != expected and str(resource).split(":", 1)[0] in (
                        "doc", "repo", "spec", "model", "diagram", "sme"
                    ):
                        warnings.append("`sources[%d].id` is %r but the anchor derives %r"
                                        % (i, sid, expected))

    return warnings


def check_file(path, bundle_root):
    """Return (ok, kind, message, warnings). kind in {reserved, concept}."""
    name = path.name.lower()
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as exc:  # pragma: no cover - io dependent
        return False, "concept", "could not read file: %s" % exc, []

    try:
        fm, _ = read_frontmatter(text)
    except Exception as exc:
        return False, "concept", "unparseable YAML frontmatter: %s" % exc, []

    if name in RESERVED:
        is_bundle_root = name == "index.md" and path.parent.resolve() == bundle_root
        problems = check_reserved(path, fm, is_bundle_root)
        if problems:
            return False, "reserved", "; ".join(problems), []
        return True, "reserved", "reserved file", []

    if not isinstance(fm, dict):
        return False, "concept", "missing YAML frontmatter", []
    t = fm.get("type")
    if not isinstance(t, str) or t.strip() == "":
        return False, "concept", "missing or empty required `type`", []
    return True, "concept", "type=%s" % t, check_families(fm)


def main(argv):
    strict = "--strict" in argv
    args = [a for a in argv if a != "--strict"]
    if len(args) != 1:
        print("usage: okf_conformance.py <knowledge-dir-or-md-file> [--strict]", file=sys.stderr)
        return 2
    target = Path(args[0])
    if not target.exists():
        print("error: path does not exist: %s" % target, file=sys.stderr)
        return 2

    if target.is_file():
        files = [target]
        bundle_root = target.parent.resolve()
    else:
        files = sorted(iter_files(target, {".md"}))
        bundle_root = target.resolve()
    if not files:
        print("warning: no .md files found under %s" % target)
        return 0

    failures = []
    warned = []
    reserved = []
    concepts = 0
    for f in files:
        ok, kind, msg, warnings = check_file(f, bundle_root)
        if kind == "reserved":
            if ok:
                reserved.append(f)
            else:
                failures.append((f, msg))
            continue
        concepts += 1
        if not ok:
            failures.append((f, msg))
            continue
        print("OK    %s (%s)" % (f, msg))
        if warnings:
            warned.append((f, warnings))

    for f in reserved:
        print("RSVD  %s (reserved: not a concept)" % f)

    for f, warnings in warned:
        for w in warnings:
            print("%s  %s -- %s" % ("FAIL" if strict else "WARN", f, w))

    for f, msg in failures:
        print("FAIL  %s -- %s" % (f, msg))

    warning_count = sum(len(w) for _, w in warned)
    print("\n%d concept file(s), %d reserved, %d conformance failure(s), %d v0.2 family warning(s)."
          % (concepts, len(reserved), len(failures), warning_count))
    if failures:
        return 1
    if strict and warning_count:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
