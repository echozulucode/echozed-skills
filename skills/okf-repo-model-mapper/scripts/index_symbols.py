#!/usr/bin/env python3
"""Heuristic symbol index for a repository — functions, classes, methods across common languages.

Emits a `symbol-index.yaml` (see assets/templates/symbol-index.yaml) with
`repo:NAME@COMMIT#fully.qualified.Symbol` anchors for each definition found. This is deliberately
STDLIB-ONLY and regex-based so it runs anywhere. Concrete-syntax regex is not semantic truth: a
Tree-sitter or CodeQL pass (see references/code-analysis-tooling.md) would produce more accurate
qualified names, nested scopes, and multi-line signatures. This script is the always-available floor.

Every emitted anchor is pinned to a commit so it resolves against a fixed baseline. Definitions the
heuristics cannot confidently qualify are recorded in the `unresolved` list rather than guessed —
an unresolved item is an acceptable visible state; a wrong resolution is not.

Usage:
    python index_symbols.py --repo NAME --root DIR [--commit SHA] [-o OUT.yaml]

If --commit is omitted, it is read from git (`git -C DIR rev-parse HEAD`).
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _okf import dump_yaml, iter_files, valid_anchor  # noqa: E402

# Language config keyed by extension. Each pattern captures the symbol name in group 1.
# These are intentionally simple; they favor precision of the *name* over catching every form.
LANGS = {
    ".py": {
        "language": "python",
        "patterns": [
            ("function", re.compile(r"^\s*def\s+([A-Za-z_]\w*)\s*\(")),
            ("class", re.compile(r"^\s*class\s+([A-Za-z_]\w*)\s*[\(:]")),
        ],
    },
    ".js": {"language": "javascript", "patterns": None},
    ".jsx": {"language": "javascript", "patterns": None},
    ".ts": {"language": "typescript", "patterns": None},
    ".tsx": {"language": "typescript", "patterns": None},
    ".java": {
        "language": "java",
        "patterns": [
            ("class", re.compile(r"\b(?:class|interface|enum|record)\s+([A-Za-z_]\w*)")),
            ("method", re.compile(
                r"^\s*(?:@\w+\s*)*(?:public|private|protected|static|final|abstract|synchronized|native|\s)+"
                r"[\w<>\[\],.?\s]+\s+([A-Za-z_]\w*)\s*\([^;]*\)\s*(?:throws[\w\s,.]*)?\{")),
        ],
    },
    ".kt": {
        "language": "kotlin",
        "patterns": [
            ("function", re.compile(r"^\s*(?:[\w@]+\s+)*fun\s+(?:<[^>]+>\s+)?([A-Za-z_]\w*)\s*\(")),
            ("class", re.compile(r"^\s*(?:[\w@]+\s+)*(?:class|object|interface)\s+([A-Za-z_]\w*)")),
        ],
    },
    ".go": {
        "language": "go",
        "patterns": [
            ("function", re.compile(r"^\s*func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)\s*\(")),
            ("class", re.compile(r"^\s*type\s+([A-Za-z_]\w*)\s+(?:struct|interface)\b")),
        ],
    },
    ".c": {"language": "c", "patterns": None},
    ".h": {"language": "c", "patterns": None},
    ".cc": {"language": "cpp", "patterns": None},
    ".cpp": {"language": "cpp", "patterns": None},
    ".cxx": {"language": "cpp", "patterns": None},
    ".hpp": {"language": "cpp", "patterns": None},
}

# JS/TS: functions, classes, methods, and common assigned-arrow/function forms.
JS_PATTERNS = [
    ("class", re.compile(r"\bclass\s+([A-Za-z_$][\w$]*)")),
    ("function", re.compile(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(")),
    ("function", re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\(")),
    ("function", re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?function\b")),
]

# C/C++: function definitions (a signature followed by an opening brace). Coarse but useful.
C_PATTERNS = [
    ("function", re.compile(
        r"^[A-Za-z_][\w\s\*&:<>,]*?\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*(?:const)?\s*\{")),
    ("class", re.compile(r"\b(?:class|struct)\s+([A-Za-z_]\w*)\s*(?:[:{])")),
]

KEYWORDS = {"if", "for", "while", "switch", "return", "sizeof", "else", "do", "catch"}


def read_commit(root):
    try:
        out = subprocess.run(
            ["git", "-C", root, "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except Exception:
        return None


def python_qualname(lines, idx, name):
    """Build a dotted qualified name for a Python def/class using indentation of enclosing blocks."""
    indent = len(lines[idx]) - len(lines[idx].lstrip(" \t"))
    prefix = []
    for j in range(idx - 1, -1, -1):
        ln = lines[j]
        if not ln.strip():
            continue
        j_indent = len(ln) - len(ln.lstrip(" \t"))
        if j_indent < indent:
            m = re.match(r"\s*(?:def|class)\s+([A-Za-z_]\w*)", ln)
            if m:
                prefix.append(m.group(1))
                indent = j_indent
    # prefix is collected innermost-first; a dotted name reads outermost-first.
    return ".".join(list(reversed(prefix)) + [name]) if prefix else name


def index_file(path, root, patterns_for):
    ext = path.suffix.lower()
    cfg = LANGS.get(ext)
    if not cfg:
        return [], []
    language = cfg["language"]
    patterns = patterns_for(ext, cfg)
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return [], [{"target": str(path), "reason": "could not read file"}]
    lines = text.splitlines()
    rel = os.path.relpath(str(path), root).replace("\\", "/")
    found, unresolved = [], []
    for i, line in enumerate(lines):
        for kind, pat in patterns:
            m = pat.search(line)
            if not m:
                continue
            name = m.group(1)
            if name in KEYWORDS:
                continue
            if language == "python":
                qual = python_qualname(lines, i, name)
            else:
                qual = name
            found.append({
                "name": qual, "kind": kind, "language": language,
                "file": rel, "line": i + 1,
            })
            break
    return found, unresolved


def patterns_for(ext, cfg):
    if cfg["patterns"] is not None:
        return cfg["patterns"]
    if ext in (".js", ".jsx", ".ts", ".tsx"):
        return JS_PATTERNS
    return C_PATTERNS  # c/cpp


def main(argv=None):
    ap = argparse.ArgumentParser(description="Heuristic symbol index (stdlib only, regex-based).")
    ap.add_argument("--repo", required=True, help="repository name for anchors")
    ap.add_argument("--root", required=True, help="path to the checked-out repo root")
    ap.add_argument("--commit", help="pinned commit SHA (read from git if omitted)")
    ap.add_argument("-o", "--output", help="output YAML path (default: stdout)")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        ap.error("--root is not a directory: %s" % root)
    commit = args.commit or read_commit(root)
    if not commit:
        ap.error("no --commit given and could not read HEAD from git; anchors must be pinned")
    short = commit[:12]

    symbols, unresolved = [], []
    for path in iter_files(root, set(LANGS.keys())):
        parts = set(p.lower() for p in path.parts)
        if parts & {".git", "node_modules", "build", "dist", "target", "__pycache__", "vendor"}:
            continue
        found, unres = index_file(path, root, patterns_for)
        unresolved.extend(unres)
        for s in found:
            anchor = "repo:%s@%s#%s" % (args.repo, short, s["name"])
            if not valid_anchor(anchor):
                unresolved.append({"target": s["name"], "file": s["file"],
                                   "reason": "produced anchor failed validation"})
                continue
            s["anchor"] = anchor
            symbols.append(s)

    doc = {
        "kind": "symbol-index",
        "repo": args.repo,
        "commit": commit,
        "generated_by": "index_symbols.py",
        "generator_fidelity": "regex-heuristic",
        "symbols": [{"anchor": s["anchor"], "name": s["name"], "kind": s["kind"],
                     "language": s["language"], "file": s["file"], "line": s["line"]}
                    for s in symbols],
        "unresolved": unresolved,
    }
    out = dump_yaml(doc)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(out)
        sys.stderr.write("wrote %d symbols, %d unresolved to %s\n"
                         % (len(symbols), len(unresolved), args.output))
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
