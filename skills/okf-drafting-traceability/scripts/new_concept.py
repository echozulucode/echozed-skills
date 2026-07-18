#!/usr/bin/env python3
"""
Scaffold a DRAFT OKF concept from an accepted candidate-topic YAML. Standard library only.

Each candidate `evidence[].ref` is carried into a citation and a matching direct-fact claim, so the
scaffolded concept passes check_claims.py out of the box (every claim has a resolvable anchor). The
scaffold produces ONLY direct-fact claims -- one per evidence ref -- because a script cannot honestly
author a derived synthesis; the human/AI drafter adds any inference afterward and labels it derived_from.

The scaffold sets status: draft, generated_content: ai-assisted-reviewed, okf_version "0.1". It never
sets `approved`.

Usage:
    python new_concept.py --candidate candidates/topics/cand-order-authorization.yaml \
                          --out knowledge/concepts/order-authorization-workflow.md
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import load_yaml, dump_yaml  # noqa: E402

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


def build_concept(candidate):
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
    related = {"related_symbols": [], "related_operations": [], "related_tests": [], "related_models": []}
    for i, ev in enumerate(evidence, start=1):
        ref = ev.get("ref")
        kind = ev.get("kind", "document")
        claim_id = "claim:%s-%03d" % (slug, i)
        citations.append({"claim_id": claim_id, "source_ref": ref})
        claim_lines.append(
            "- %s — TODO: direct fact stated by %s (%s). Rephrase from the evidence."
            % (claim_id, ref, kind)
        )
        bucket = RELATED_BY_KIND.get(kind)
        if bucket and ref not in related[bucket]:
            related[bucket].append(ref)

    frontmatter = {
        "type": candidate.get("proposed_type", "Concept"),
        "okf_version": "0.1",
        "profile_version": "1.0.0",
        "concept_id": "concept:%s" % slug,
        "title": candidate.get("proposed_title", slug.replace("-", " ").title()),
        "description": candidate.get("summary", "TODO: one-sentence description."),
        "status": "draft",
        "authority_scope": authority_scope,
        "confidence": candidate.get("confidence", "low"),
        "owners": [candidate["proposed_owner"]] if candidate.get("proposed_owner") else [],
        "reviewers": [],
        "smes": [candidate["proposed_sme"]] if candidate.get("proposed_sme") else [],
        "product_scope": candidate.get("product_scope", []),
        "version_scope": candidate.get("version_scope", {}),
        "security_classification": candidate.get("security_classification", "internal"),
        "related_symbols": related["related_symbols"],
        "related_operations": related["related_operations"],
        "related_tests": related["related_tests"],
        "related_models": related["related_models"],
        "citations": citations,
        "correction_history": [],
        "generated_content": "ai-assisted-reviewed",
    }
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
    body = "\n".join(body_parts) + "\n"

    return "---\n" + dump_yaml(frontmatter) + "---\n\n" + body


def main(argv):
    ap = argparse.ArgumentParser(description="Scaffold a draft OKF concept from a candidate topic.")
    ap.add_argument("--candidate", required=True, help="path to candidate-topic YAML")
    ap.add_argument("--out", required=True, help="output concept path under knowledge/")
    args = ap.parse_args(argv)

    candidate = load_yaml(Path(args.candidate))
    if not isinstance(candidate, dict):
        raise SystemExit("candidate file did not parse to a mapping")
    if candidate.get("status") and candidate["status"] != "accepted_for_drafting":
        print(
            "WARN  candidate status is %r, not accepted_for_drafting -- route back to the planner if "
            "it has not passed the curation gate." % candidate["status"],
            file=sys.stderr,
        )

    content = build_concept(candidate)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print("wrote %s" % out)
    print("next: replace the TODO claim statements with real prose, label any derived claim with "
          "derived_from + confidence, then run check_claims.py and okf_conformance.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
