#!/usr/bin/env python3
"""
Assemble an evidence-led SME review packet from a curated OKF concept.

For each claim in the concept's frontmatter `citations`, pull its source_ref anchor(s) and any
contradiction reference, then scaffold ONE focused question and a desired-output slot. The reviewer fills
the decision; the packet is the artifact that a review/correction/invalidation record is built from.

Deterministic: this script only reads the concept and lays out evidence. The focused question and the
decision are for AI drafting + a human SME respectively.

Usage:
    python sme_packet.py --concept path/to/concept.md [--out sme-packet.md]

Stdlib only. Imports the shared helper _okf (kept in sync across the OKF suite).
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import derive_status, read_frontmatter, trust_tier, valid_anchor  # noqa: E402


# Topic -> (question, desired output) from the first-release SME question set.
QUESTION_SET = {
    "service_ownership": (
        "Which team owns runtime behavior vs API contract changes?",
        "Owner split with rationale",
    ),
    "api_behavior": (
        "Does the published contract fully match deployed behavior for release X?",
        "`validated`, `partially_validated`, or `drift_detected`",
    ),
    "troubleshooting_sequence": (
        "Is this still the correct operator sequence for the current deployment?",
        "Updated procedure or invalidation",
    ),
    "architecture_relation": (
        "Is this dependency architectural intent or accidental implementation coupling?",
        "Relationship type + confidence",
    ),
    "version_applicability": (
        "Does this concept apply to all supported releases or only after version Y?",
        "Version constraints (version_scope)",
    ),
}


def _suggest_topic(anchor):
    """Guess a question-set topic from the citation anchor prefix (advisory only)."""
    if not isinstance(anchor, str):
        return "api_behavior"
    if anchor.startswith("spec:"):
        return "api_behavior"
    if anchor.startswith("model:") or anchor.startswith("diagram:"):
        return "architecture_relation"
    if anchor.startswith("doc:"):
        return "troubleshooting_sequence"
    return "api_behavior"


def _citations(fm):
    """Return a list of (claim_id, [anchors]) from frontmatter citations."""
    out = []
    cites = fm.get("citations") or []
    if isinstance(cites, dict):
        cites = [cites]
    for c in cites:
        if not isinstance(c, dict):
            continue
        claim_id = c.get("claim_id") or "claim:UNKNOWN"
        refs = c.get("source_ref")
        if isinstance(refs, str):
            refs = [refs]
        elif not isinstance(refs, list):
            refs = []
        out.append((claim_id, refs))
    return out


def _related_anchors(fm):
    anchors = []
    for key, val in fm.items():
        if not (isinstance(key, str) and key.startswith("related_")):
            continue
        if isinstance(val, list):
            anchors.extend([v for v in val if isinstance(v, str)])
        elif isinstance(val, str):
            anchors.append(val)
    return anchors


def build_packet(concept_path):
    text = Path(concept_path).read_text(encoding="utf-8")
    fm, _body = read_frontmatter(text)
    if not fm:
        raise SystemExit("No YAML frontmatter found in %s" % concept_path)

    concept_id = fm.get("concept_id") or "concept:UNKNOWN"
    title = fm.get("title") or concept_id
    smes = fm.get("smes") or fm.get("reviewers") or []
    if isinstance(smes, str):
        smes = [smes]
    # v0.2 `stale_after` first; `review_due` is the pre-migration fallback.
    due = fm.get("stale_after") or fm.get("review_due") or "<YYYY-MM-DD>"
    review_status = fm.get("review_status") or fm.get("status") or "<unset>"
    tier = trust_tier(fm)

    lines = []
    lines.append("# SME review packet — %s" % title)
    lines.append("")
    lines.append("- concept_id: %s" % concept_id)
    lines.append("- reviewer (SME): %s" % (", ".join(str(s) for s in smes) if smes else "<name>"))
    lines.append("- review_status: %s   (OKF v0.2 status: %s)"
                 % (review_status, fm.get("status") or derive_status(review_status) or "<unset>"))
    lines.append("- trust tier now: %s" % tier)
    lines.append("- needed_by / stale_after: %s" % due)
    lines.append("- prepared_by: okf-review-maintenance (sme_packet.py)")
    lines.append("")
    lines.append("One claim, one question, one decidable output. Each answer becomes a typed record "
                 "(review / correction / invalidation). High-risk claims REQUIRE a named reviewer.")
    lines.append("")
    if tier == "unverified":
        lines.append("This concept carries no `verified` event yet. Recording a decision here writes "
                     "`verified: {by: human:<id>, at: <ISO 8601>}` alongside the `review_status` "
                     "change — the `human:` prefix is what raises the derived trust tier to "
                     "**human-reviewed** (OKF v0.2 5.3). Never write the event without a review record.")
        lines.append("")

    citations = _citations(fm)
    related = _related_anchors(fm)
    if not citations:
        lines.append("_No `citations` in frontmatter. Add claim citations before review._")
        if related:
            lines.append("")
            lines.append("Related anchors found: %s" % ", ".join(related))
        return "\n".join(lines) + "\n"

    for claim_id, refs in citations:
        topic = _suggest_topic(refs[0] if refs else None)
        question, desired = QUESTION_SET[topic]
        lines.append("---")
        lines.append("")
        lines.append("## %s   (from %s)" % (claim_id, concept_id))
        lines.append("")
        lines.append("**Claim as written:** <copy the sentence from the concept body>")
        lines.append("")
        lines.append("**authority_scope:** %s" % (fm.get("authority_scope") or "<scope>"))
        lines.append("")
        lines.append("**Current evidence:**")
        if refs:
            for r in refs:
                flag = "" if valid_anchor(r) else "   # WARNING: anchor does not match grammar"
                lines.append("- %s%s" % (r, flag))
        else:
            lines.append("- <no anchor on this citation — REQUIRED before review>")
        lines.append("")
        lines.append("**Contradiction (if any):** none   # replace with contradiction record ref if one exists")
        lines.append("")
        lines.append("**Question for SME (%s):** %s" % (topic, question))
        lines.append("")
        lines.append("**Desired output:** %s" % desired)
        lines.append("")
        lines.append("**SME decision:** <confirmed | correction | invalidation | disputed>")
        lines.append("**Answer / notes:** <SME fills>")
        lines.append("**reviewed_by:** <named reviewer — required for high-risk; use the "
                     "`human:<id>` actor form>")
        lines.append("**follow-up record:** <corr-... | inv-... | review-record ref | none>")
        lines.append("")

    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Assemble an evidence-led SME review packet from a concept.")
    ap.add_argument("--concept", required=True, help="Path to the OKF concept .md file.")
    ap.add_argument("--out", help="Write the packet here (default: stdout).")
    args = ap.parse_args(argv)

    packet = build_packet(args.concept)
    if args.out:
        Path(args.out).write_text(packet, encoding="utf-8")
        print("Wrote packet to %s" % args.out)
    else:
        sys.stdout.write(packet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
