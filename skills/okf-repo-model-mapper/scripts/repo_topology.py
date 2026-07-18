#!/usr/bin/env python3
"""Best-effort dependency topology for a repository — STDLIB ONLY.

Scans source files for import/require/include/use statements and records dependency edges between
files/modules. Targets that resolve to a file inside the repo become resolved edges; targets that do
not (external packages, unresolved relative paths, dynamic imports) are collected EXPLICITLY into an
`unresolved` list. That is the point: an unresolved edge is an acceptable, visible state; a wrong
resolution is not. This regex scan cannot see programmatic/dynamic imports — a Semgrep rule or CodeQL
pass would (see references/code-analysis-tooling.md).

Writes a repo-map.yaml (see assets/templates/repo-map.yaml) into analysis/repositories/.

Usage:
    python repo_topology.py --repo NAME --root DIR [--commit SHA] [-o OUT.yaml]
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _okf import dump_yaml, iter_files  # noqa: E402

# (extension set) -> list of (regex capturing the imported target in group 1, kind)
IMPORT_RULES = {
    (".py",): [
        (re.compile(r"^\s*from\s+([\w.]+)\s+import\b"), "import"),
        (re.compile(r"^\s*import\s+([\w.]+)"), "import"),
    ],
    (".js", ".jsx", ".ts", ".tsx"): [
        (re.compile(r"""^\s*import\s+.*?from\s+['"]([^'"]+)['"]"""), "import"),
        (re.compile(r"""^\s*import\s+['"]([^'"]+)['"]"""), "import"),
        (re.compile(r"""\brequire\(\s*['"]([^'"]+)['"]\s*\)"""), "require"),
    ],
    (".java", ".kt"): [
        (re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+)"), "import"),
    ],
    (".go",): [
        (re.compile(r"""^\s*(?:[\w.]+\s+)?"([^"]+)"\s*$"""), "import"),  # inside import ( ... )
    ],
    (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp"): [
        (re.compile(r'^\s*#\s*include\s+["<]([^">]+)[">]'), "include"),
    ],
}

SKIP_DIRS = {".git", "node_modules", "build", "dist", "target", "__pycache__", "vendor"}
ALL_EXTS = {e for exts in IMPORT_RULES for e in exts}


def rules_for(ext):
    for exts, rules in IMPORT_RULES.items():
        if ext in exts:
            return rules
    return []


def read_commit(root):
    try:
        out = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except Exception:
        return None


def build_module_index(root):
    """Map dotted/relative module hints -> repo-relative file path, to resolve import targets."""
    by_module, by_basename = {}, {}
    for path in iter_files(root, ALL_EXTS):
        if SKIP_DIRS & set(p.lower() for p in path.parts):
            continue
        rel = os.path.relpath(str(path), root).replace("\\", "/")
        stem = os.path.splitext(rel)[0]
        dotted = stem.replace("/", ".")
        by_module[dotted] = rel
        base = os.path.basename(stem)
        by_basename.setdefault(base, []).append(rel)
    return by_module, by_basename


def resolve_target(target, by_module, by_basename):
    """Return a resolved repo-relative path or None."""
    t = target.strip()
    # dotted module (python/java/kotlin)
    if t in by_module:
        return by_module[t]
    # try last segment as a basename match, but only if unambiguous
    tail = re.split(r"[./]", t)[-1]
    candidates = by_basename.get(tail)
    if candidates and len(candidates) == 1:
        return candidates[0]
    # relative path (js/ts/c includes)
    for cand in (t, t + ".js", t + ".ts", t.lstrip("./")):
        norm = cand.replace("\\", "/").lstrip("./")
        if norm in by_module.values():
            return norm
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Best-effort import/require/include topology (stdlib).")
    ap.add_argument("--repo", required=True, help="repository name")
    ap.add_argument("--root", required=True, help="path to the checked-out repo root")
    ap.add_argument("--commit", help="pinned commit SHA (read from git if omitted)")
    ap.add_argument("-o", "--output", help="output YAML path (default: stdout)")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        ap.error("--root is not a directory: %s" % root)
    commit = args.commit or read_commit(root)
    if not commit:
        ap.error("no --commit given and could not read HEAD from git; baselines must be pinned")

    by_module, by_basename = build_module_index(root)
    edges, unresolved, seen = [], [], set()

    for path in iter_files(root, ALL_EXTS):
        if SKIP_DIRS & set(p.lower() for p in path.parts):
            continue
        rules = rules_for(path.suffix.lower())
        if not rules:
            continue
        rel = os.path.relpath(str(path), root).replace("\\", "/")
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            unresolved.append({"from": rel, "target": "(file)", "reason": "could not read file"})
            continue
        for line in lines:
            for pat, kind in rules:
                m = pat.search(line)
                if not m:
                    continue
                target = m.group(1)
                resolved = resolve_target(target, by_module, by_basename)
                key = (rel, target)
                if key in seen:
                    break
                seen.add(key)
                if resolved:
                    edges.append({
                        "from": rel, "to": resolved, "kind": kind,
                        "interpretation": "unknown", "confidence": "low",
                    })
                else:
                    unresolved.append({
                        "from": rel, "target": target,
                        "reason": "target not found in this repo baseline (external or dynamic)",
                    })
                break

    doc = {
        "kind": "repo-map",
        "repo": args.repo,
        "commit": commit,
        "generated_by": "repo_topology.py",
        "edges": edges,
        "unresolved": unresolved,
    }
    out = dump_yaml(doc)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(out)
        sys.stderr.write("wrote %d edges, %d unresolved to %s\n"
                         % (len(edges), len(unresolved), args.output))
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
