#!/usr/bin/env python3
"""
Deterministic lexical dedup for candidate topics. Standard library only.

Reads candidate topic records from a directory (candidates/topics/*.y{,a}ml), computes a word-shingle
Jaccard similarity over each candidate's title + summary + evidence refs, and emits one duplicate-cluster
record per connected group whose pairwise similarity is at or above --threshold.

This is the DETERMINISTIC half of dedup: it produces SUGGESTIONS. It never merges candidates and never
edits them. A human (or the planner, then a human) picks the canonical candidate and marks the rest
`duplicate` with a duplicate-cluster ref. See references/review-planning.md.

Usage:
    python cluster_candidates.py --dir candidates/topics --out candidates/merges [--threshold 0.5]
                                 [--shingle 2]
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import load_yaml, dump_yaml  # noqa: E402

_WORD_RE = re.compile(r"[a-z0-9]+")


def _text_for(cand):
    """Concatenate the fields dedup compares: title + summary + evidence refs."""
    parts = []
    for key in ("proposed_title", "summary"):
        v = cand.get(key)
        if isinstance(v, str):
            parts.append(v)
    for ev in cand.get("evidence") or []:
        if isinstance(ev, dict):
            ref = ev.get("ref")
            if isinstance(ref, str):
                parts.append(ref)
    return " ".join(parts)


def _shingles(text, n):
    """Word n-gram shingle set. Falls back to unigrams when there are fewer than n words."""
    words = _WORD_RE.findall(text.lower())
    if not words:
        return set()
    if len(words) < n:
        return set(words)
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def _jaccard(a, b):
    if not a and not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def _load_candidates(dir_path):
    out = []
    for p in sorted(dir_path.iterdir()):
        if p.is_file() and p.suffix.lower() in (".yaml", ".yml"):
            data = load_yaml(p)
            if isinstance(data, dict) and data.get("candidate_id"):
                out.append((p, data))
    return out


def _connected_components(n, edges):
    """Union-find over pairs that met the threshold."""
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j, _ in edges:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return [g for g in groups.values() if len(g) > 1]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Cluster duplicate/overlapping candidate topics (lexical).")
    ap.add_argument("--dir", required=True, help="directory of candidate topic YAMLs")
    ap.add_argument("--out", required=True, help="directory to write duplicate-cluster records into")
    ap.add_argument("--threshold", type=float, default=0.5, help="Jaccard threshold (default 0.5)")
    ap.add_argument("--shingle", type=int, default=2, help="word-shingle size n (default 2)")
    args = ap.parse_args(argv)

    dir_path = Path(args.dir)
    if not dir_path.is_dir():
        print("error: --dir is not a directory: %s" % dir_path, file=sys.stderr)
        return 2
    out_path = Path(args.out)

    cands = _load_candidates(dir_path)
    if not cands:
        print("no candidate topics found in %s" % dir_path)
        return 0

    ids = [c["candidate_id"] for _, c in cands]
    sets = [_shingles(_text_for(c), args.shingle) for _, c in cands]

    edges = []
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            sim = _jaccard(sets[i], sets[j])
            if sim >= args.threshold:
                edges.append((i, j, sim))

    components = _connected_components(len(cands), edges)
    if not components:
        print("no clusters at threshold %.2f (compared %d candidates)" % (args.threshold, len(cands)))
        return 0

    out_path.mkdir(parents=True, exist_ok=True)
    pair_sim = {(i, j): s for i, j, s in edges}
    written = 0
    for idx, comp in enumerate(sorted(components, key=lambda g: min(g)), start=1):
        comp = sorted(comp)
        # Propose the most-evidenced candidate as canonical; ties break on id order.
        canonical_local = max(comp, key=lambda k: (len(cands[k][1].get("evidence") or []), -k))
        members = []
        for k in comp:
            if k == canonical_local:
                sim = 1.0
            else:
                a, b = min(k, canonical_local), max(k, canonical_local)
                sim = round(pair_sim.get((a, b), 0.0), 4)
            members.append({"candidate_id": ids[k], "similarity": sim})
        record = {
            "cluster_id": "merge-%04d" % idx,
            "method": "word_shingle_jaccard",
            "threshold": args.threshold,
            "shingle": args.shingle,
            "proposed_canonical": ids[canonical_local],
            "members": members,
            "resolution": "proposed",
            "recorded_by": "okf-topic-curation-planner",
        }
        dest = out_path / ("%s.yaml" % record["cluster_id"])
        dest.write_text(dump_yaml(record), encoding="utf-8")
        written += 1
        print("cluster %s: %s (canonical=%s)"
              % (record["cluster_id"], ", ".join(ids[k] for k in comp), ids[canonical_local]))

    print("wrote %d cluster record(s) to %s" % (written, out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
