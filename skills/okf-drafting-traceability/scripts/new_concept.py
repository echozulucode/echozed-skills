#!/usr/bin/env python3
"""
Scaffold a DRAFT OKF concept from an accepted candidate-topic YAML. Standard library only.

Each candidate `evidence[].ref` is carried into a citation and a matching direct-fact claim, so the
scaffolded concept passes check_claims.py out of the box (every claim has a resolvable anchor). The
scaffold produces ONLY direct-fact claims -- one per evidence ref -- because a script cannot honestly
author a derived synthesis; the human/AI drafter adds any inference afterward and labels it derived_from.

The scaffold targets OKF v0.2 / profile 2.0.0. It sets `review_status: draft` with the derived
`status: draft`, `generated: {by, at}`, `generated_content: ai-assisted-reviewed`, and
`okf_version "0.2"`. It emits a `sources` entry and a claim footnote per distinct anchor, so the
scaffold satisfies the v0.2 provenance cross-check as well. It never sets `approved`, and it never
sets `verified` -- that is review's field.

Usage:
    python new_concept.py --candidate candidates/topics/cand-order-authorization.yaml \
                          --out knowledge/concepts/order-authorization-workflow.md \
                          [--at 2026-08-12T00:00:00Z]
"""

import argparse
import datetime as _dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import derive_status, dump_yaml, load_yaml, source_id  # noqa: E402

PRODUCER = "okf-drafting-traceability/1.0"

# evidence kind -> authority_scope
AUTHORITY_BY_KIND = {
    "code_symbol": "implemented_behavior",
    "openapi_operation": "contract",
    "asyncapi_operation": "event_contract",
    "sysml_element": "design_authority",
    "document": "intent",
    "diagram": "intent",
    "sme_statement": "rationale",
}

# evidence kind -> which related_* array the ref belongs in
RELATED_BY_KIND = {
    "code_symbol": "related_symbols",
    "openapi_operation": "related_operations",
    "asyncapi_operation": "related_operations",
    "sysml_element": "related_models",
}


def slug_from_candidate_id(cand_id):
    # cand:order-authorization -> order-authorization
    return cand_id.split(":", 1)[1] if ":" in cand_id else cand_id


def build_concept(candidate, generated_at):
    cand_id = candidate.get("candidate_id", "cand:untitled")
    slug = slug_from_candidate_id(cand_id)
    evidence = candidate.get("evidence") or []
    if not evidence:
        raise SystemExit("candidate has no evidence[]; cannot mint anchored claims")

    # authority scope from the first evidence kind (drafter should confirm)
    first_kind = evidence[0].get("kind", "document")
    authority_scope = AUTHORITY_BY_KIND.get(first_kind, "intent")

    citations = []
    claim_lines = []
    sources = []
    seen_sources = set()
    footnotes = []
    related = {"related_symbols": [], "related_operations": [], "related_tests": [], "related_models": []}
    for i, ev in enumerate(evidence, start=1):
        ref = ev.get("ref")
        kind = ev.get("kind", "document")
        claim_id = "claim:%s-%03d" % (slug, i)
        citations.append({"claim_id": claim_id, "source_ref": ref})
        # v0.2 §5.1: one `sources` entry per DISTINCT anchor, keyed by the derived id, which is
        # also the footnote label that attributes the claim.
        sid = source_id(ref)
        if sid not in seen_sources:
            seen_sources.add(sid)
            entry = {"id": sid, "resource": ref}
            if ev.get("title"):
                entry["title"] = ev["title"]
            if ev.get("author"):
                entry["author"] = ev["author"]
            if ev.get("last_modified"):
                entry["last_modified"] = ev["last_modified"]
            sources.append(entry)
            footnotes.append("[^%s]: %s" % (sid, ev.get("title") or ref))
        claim_lines.append(
            "- %s — TODO: direct fact stated by %s (%s). Rephrase from the evidence.[^%s]"
            % (claim_id, ref, kind, sid)
        )
        bucket = RELATED_BY_KIND.get(kind)
        if bucket and ref not in related[bucket]:
            related[bucket].append(ref)

    frontmatter = {
        "type": candidate.get("proposed_type", "Concept"),
        "okf_version": "0.2",
        "profile_version": "2.0.0",
        "concept_id": "concept:%s" % slug,
        "title": candidate.get("proposed_title", slug.replace("-", " ").title()),
        "description": candidate.get("summary", "TODO: one-sentence description."),
        "generated": {"by": PRODUCER, "at": generated_at},
        # `status` is DERIVED from `review_status` (v0.2 §5.4) -- never hand-set either one apart.
        "status": derive_status("draft"),
        "review_status": "draft",
        "authority_scope": authority_scope,
        "confidence": candidate.get("confidence", "low"),
        "owners": [candidate["proposed_owner"]] if candidate.get("proposed_owner") else [],
        "reviewers": [],
        "smes": [candidate["proposed_sme"]] if candidate.get("proposed_sme") else [],
        "product_scope": candidate.get("product_scope", []),
        "version_scope": candidate.get("version_scope", {}),
        "security_classification": candidate.get("security_classification", "internal"),
        "sources": sources,
        "related_symbols": related["related_symbols"],
        "related_operations": related["related_operations"],
        "related_tests": related["related_tests"],
        "related_models": related["related_models"],
        "citations": citations,
        "correction_history": [],
        "generated_content": "ai-assisted-reviewed",
    }
    if candidate.get("review_due"):
        frontmatter["stale_after"] = candidate["review_due"]
        frontmatter["review_due"] = candidate["review_due"]
    # drop empty collection keys so the emitted YAML stays clean and round-trips
    frontmatter = {k: v for k, v in frontmatter.items() if not (isinstance(v, (list, dict)) and not v)}

    open_qs = candidate.get("open_questions") or ["TODO: capture open questions before review."]
    contradictions = candidate.get("contradictions") or []

    body_parts = [
        "# Overview",
        "",
        "TODO: describe the concept. Context prose drawn from the cited evidence. Cross-link related "
        "concepts with bundle-absolute markdown links (e.g. [x](/concepts/x)); the prose states the "
        "relationship type.",
        "",
        "# Claims",
        "",
    ]
    body_parts.extend(claim_lines)
    body_parts.append("")
    body_parts.append("# Open questions")
    body_parts.append("")
    for q in open_qs:
        body_parts.append("- %s" % q)
    for c in contradictions:
        ref = c.get("ref") if isinstance(c, dict) else c
        body_parts.append("- CONTRADICTION (route to review, do not resolve here): %s" % ref)
    # v0.2 §5.1 footnote definitions -- the labels are the `sources[].id` values.
    body_parts.append("")
    body_parts.extend(footnotes)
    body = "\n".join(body_parts) + "\n"

    return "---\n" + dump_yaml(frontmatter) + "---\n\n" + body


def main(argv):
    ap = argparse.ArgumentParser(description="Scaffold a draft OKF concept from a candidate topic.")
    ap.add_argument("--candidate", required=True, help="path to candidate-topic YAML")
    ap.add_argument("--out", required=True, help="output concept path under knowledge/")
    ap.add_argument("--at", default=None,
                    help="ISO 8601 value for generated.at (default: now, UTC). Pass an explicit "
                         "value when the scaffold must be reproducible.")
    args = ap.parse_args(argv)
    generated_at = args.at or _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    candidate = load_yaml(Path(args.candidate))
    if not isinstance(candidate, dict):
        raise SystemExit("candidate file did not parse to a mapping")
    if candidate.get("status") and candidate["status"] != "accepted_for_drafting":
        print(
            "WARN  candidate status is %r, not accepted_for_drafting -- route back to the planner if "
            "it has not passed the curation gate." % candidate["status"],
            file=sys.stderr,
        )

    content = build_concept(candidate, generated_at)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print("wrote %s" % out)
    print("next: replace the TODO claim statements with real prose, label any derived claim with "
          "derived_from + confidence, then run check_claims.py and okf_conformance.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
