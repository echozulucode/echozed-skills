#!/usr/bin/env python3
"""
Diff-driven change-impact pipeline.

DETERMINISTIC: compute the files changed between two pinned baselines of a source repo (via `git diff`),
then resolve those changes through OKF citation anchors to the exact impacted claims and concepts. Emit a
change-impact.yaml matching change-impact.schema.json. AI narration and the human review gate come after.

Steps:
  1. Changed files:  `git diff --name-only OLD NEW` run in --repo-path (subprocess). Git is a normal tool,
     not a Python package. If git is unavailable or --repo-path is omitted, pass --changed-files instead.
  2. Anchor resolution: scan knowledge/**/*.md frontmatter `citations[].source_ref` and `related_*`
     anchors for any `repo:NAME@...` whose fragment references a changed file/path/symbol.
  3. Emit change-impact.yaml: changed_sources, impacted_claims, impacted_concepts, impact_reason,
     recommended_actions, priority.

Usage:
    python diff_pipeline.py --repo partner-api --old 9d0132f --new 2fa113b \
        --knowledge path/to/knowledge --repo-path path/to/checkout [--out impact.yaml]
    python diff_pipeline.py --repo partner-api --new 2fa113b \
        --knowledge path/to/knowledge --changed-files src/Auth.java,openapi.yaml

Stdlib only. Imports the shared helper _okf.
"""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import read_frontmatter, dump_yaml, iter_files  # noqa: E402

RESERVED = {"index.md", "log.md"}


def git_changed_files(repo_path, old, new):
    """Return (files, error). Empty error means success. Degrades gracefully on any failure."""
    if not repo_path:
        return None, "no --repo-path given"
    if not old:
        return None, "git diff needs --old (a base SHA)"
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_path), "diff", "--name-only", old, new],
            capture_output=True, text=True,
        )
    except (OSError, FileNotFoundError) as exc:
        return None, "git not available: %s" % exc
    if proc.returncode != 0:
        return None, "git diff failed: %s" % proc.stderr.strip()
    files = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    return files, ""


def _file_tokens(path):
    """Tokens that might appear inside an anchor fragment for this changed file."""
    p = path.replace("\\", "/")
    stem = Path(p).stem
    toks = {p, p.lstrip("./"), Path(p).name}
    if len(stem) > 2:
        toks.add(stem)
    return {t for t in toks if t}


def _anchor_fragment(anchor):
    return anchor.split("#", 1)[1] if "#" in anchor else ""


def _repo_of(anchor):
    # repo:NAME@COMMIT#...
    body = anchor[len("repo:"):]
    return body.split("@", 1)[0] if "@" in body else body.split("#", 1)[0]


def _iter_concept_anchors(fm):
    """Yield (claim_id_or_None, anchor) for citations and related_* anchors."""
    cites = fm.get("citations") or []
    if isinstance(cites, dict):
        cites = [cites]
    for c in cites:
        if not isinstance(c, dict):
            continue
        claim_id = c.get("claim_id")
        refs = c.get("source_ref")
        if isinstance(refs, str):
            refs = [refs]
        elif not isinstance(refs, list):
            refs = []
        for r in refs:
            if isinstance(r, str):
                yield claim_id, r
    for key, val in fm.items():
        if not (isinstance(key, str) and key.startswith("related_")):
            continue
        vals = val if isinstance(val, list) else [val]
        for v in vals:
            if isinstance(v, str):
                yield None, v


def resolve_impact(knowledge_dir, repo, changed_files):
    """Return (impacted_claims, impacted_concepts, reasons)."""
    file_token_map = {f: _file_tokens(f) for f in changed_files}
    impacted_claims, impacted_concepts, reasons = [], [], []

    for path in iter_files(knowledge_dir, {".md"}):
        if path.name.lower() in RESERVED:
            continue
        fm, _ = read_frontmatter(path.read_text(encoding="utf-8"))
        if not fm:
            continue
        concept_id = fm.get("concept_id") or str(path)
        hit_this_concept = False

        for claim_id, anchor in _iter_concept_anchors(fm):
            if not anchor.startswith("repo:"):
                continue
            if _repo_of(anchor) != repo:
                continue
            frag = _anchor_fragment(anchor)
            for changed, tokens in file_token_map.items():
                if any(tok in frag for tok in tokens):
                    hit_this_concept = True
                    if claim_id and claim_id not in impacted_claims:
                        impacted_claims.append(claim_id)
                    reasons.append(
                        "%s cited by %s changed (anchor %s)"
                        % (changed, claim_id or concept_id, anchor)
                    )
                    break

        if hit_this_concept and concept_id not in impacted_concepts:
            impacted_concepts.append(concept_id)

    return impacted_claims, impacted_concepts, reasons


def build_record(repo, new, changed_files, impacted_claims, impacted_concepts, reasons, priority):
    change_set_id = "cs-%s-%s" % (repo, (new or "unknown")[:12])
    changed_sources = ["repo:%s@%s" % (repo, new)] if new else ["repo:%s@unknown" % repo]
    if impacted_claims or impacted_concepts:
        actions = ["reopen_sme_question_set", "open_review_packet", "block_publish_until_review"]
        prio = priority or "high"
    else:
        actions = ["no_impact_detected"]
        prio = priority or "low"
    record = {
        "change_set_id": change_set_id,
        "changed_sources": changed_sources,
        "changed_files": list(changed_files),
        "impacted_claims": impacted_claims,
        "impacted_concepts": impacted_concepts,
        "impact_reason": reasons or ["no_curated_claim_cites_a_changed_file"],
        "recommended_actions": actions,
        "priority": prio,
    }
    return record


def main(argv=None):
    ap = argparse.ArgumentParser(description="Diff-driven change-impact for an OKF knowledge base.")
    ap.add_argument("--repo", required=True, help="Source repo NAME as used in repo: anchors.")
    ap.add_argument("--old", help="Base SHA for git diff.")
    ap.add_argument("--new", required=True, help="New SHA (recorded in the changed_sources anchor).")
    ap.add_argument("--knowledge", required=True, help="Path to the knowledge/ bundle.")
    ap.add_argument("--repo-path", help="Path to a checkout of the source repo (for git diff).")
    ap.add_argument("--changed-files", help="Comma-separated changed files (git fallback).")
    ap.add_argument("--priority", choices=["low", "medium", "high"], help="Override computed priority.")
    ap.add_argument("--out", help="Write the change-impact.yaml here (default: stdout).")
    args = ap.parse_args(argv)

    knowledge = Path(args.knowledge)
    if not knowledge.exists():
        ap.error("knowledge dir not found: %s" % knowledge)

    changed_files, note = None, ""
    if args.changed_files:
        changed_files = [f.strip() for f in args.changed_files.split(",") if f.strip()]
        note = "changed files supplied via --changed-files"
    else:
        changed_files, err = git_changed_files(args.repo_path, args.old, args.new)
        if changed_files is None:
            ap.error("%s. Re-run with --changed-files to proceed without git." % err)
        note = "changed files computed via git diff --name-only %s %s" % (args.old, args.new)

    sys.stderr.write("[diff_pipeline] %s: %d file(s)\n" % (note, len(changed_files)))

    impacted_claims, impacted_concepts, reasons = resolve_impact(knowledge, args.repo, changed_files)
    record = build_record(
        args.repo, args.new, changed_files,
        impacted_claims, impacted_concepts, reasons, args.priority,
    )

    out_text = "# generated/change-impact/%s.yaml (derived — regenerate with diff_pipeline.py)\n" % record["change_set_id"]
    out_text += dump_yaml(record)

    if args.out:
        Path(args.out).write_text(out_text, encoding="utf-8")
        print("Wrote change-impact to %s (impacted: %d claims, %d concepts)"
              % (args.out, len(impacted_claims), len(impacted_concepts)))
    else:
        sys.stdout.write(out_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
