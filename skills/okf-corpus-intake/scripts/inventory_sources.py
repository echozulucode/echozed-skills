#!/usr/bin/env python3
"""
Discover and pin sources in a corpus (OKF Phase 1).

Walks a corpus root, sha256-hashes every file, and classifies each source's `source_kind` by extension.
For any directory that is a git repository it captures `git rev-parse HEAD` (via
subprocess), so repositories pin to a COMMIT while loose files pin to a content HASH. Emits one manifest
per source using the source-manifest schema field names.

Judgment fields (owners, authority_scope, products) are left as placeholders for a human to confirm —
they are not objectively computable, so the script does not guess them.

Standard library only. No third-party packages, no external extraction tools required (git is used when
present; its absence is handled gracefully).

Usage:
    python inventory_sources.py --root path/to/corpus --out path/to/project/sources/manifests
    python inventory_sources.py --root path/to/corpus --out OUT [--max-bytes N] [--follow-repos]
"""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _okf import dump_yaml  # noqa: E402

# Extension -> (source_kind, contains-bucket). contains-bucket is one of languages/contracts/diagrams
# or None when the file does not slot into the `contains` summary.
EXT_KIND = {
    # documents
    ".pdf": ("document", None),
    ".docx": ("document", None),
    ".doc": ("document", None),
    ".rtf": ("document", None),
    ".txt": ("document", None),
    ".md": ("document", None),
    ".markdown": ("document", None),
    # presentations
    ".pptx": ("presentation", None),
    ".ppt": ("presentation", None),
    # spreadsheets
    ".xlsx": ("spreadsheet", None),
    ".xls": ("spreadsheet", None),
    ".csv": ("spreadsheet", None),
    ".tsv": ("spreadsheet", None),
    # contracts
    ".yaml": ("other", None),   # refined below by filename heuristics
    ".yml": ("other", None),
    ".json": ("other", None),
    # models
    ".sysml": ("sysml", None),
    ".kerml": ("sysml", None),
    ".mdzip": ("sysml", None),
    # diagrams (text-source preferred)
    ".mmd": ("diagram", "diagrams"),
    ".mermaid": ("diagram", "diagrams"),
    ".puml": ("diagram", "diagrams"),
    ".plantuml": ("diagram", "diagrams"),
    ".dot": ("diagram", "diagrams"),
    ".gv": ("diagram", "diagrams"),
    ".drawio": ("diagram", "diagrams"),
}

# Code extensions -> language name for the `contains.languages` bucket.
CODE_LANG = {
    ".py": "python", ".java": "java", ".kt": "kotlin", ".kts": "kotlin",
    ".js": "javascript", ".ts": "typescript", ".tsx": "typescript", ".jsx": "javascript",
    ".go": "go", ".rs": "rust", ".rb": "ruby", ".c": "c", ".h": "c",
    ".cc": "cpp", ".cpp": "cpp", ".hpp": "cpp", ".cs": "csharp",
    ".php": "php", ".scala": "scala", ".swift": "swift", ".m": "objc",
    ".sh": "shell", ".sql": "sql",
}

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".idea", ".vscode", "dist", "build"}


def sha256_file(path, max_bytes=None):
    h = hashlib.sha256()
    read = 0
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            if max_bytes is not None and read + len(chunk) > max_bytes:
                h.update(chunk[: max_bytes - read])
                break
            h.update(chunk)
            read += len(chunk)
    return h.hexdigest()


def is_git_repo(path):
    return (path / ".git").exists()


def git_head(repo):
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def git_branch(repo):
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def git_dirty(repo):
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            capture_output=True, text=True, timeout=30,
        )
        return bool(out.stdout.strip()) if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def classify_file(path):
    """Return (source_kind, contains_bucket, detail) for a single file."""
    ext = path.suffix.lower()
    if ext in CODE_LANG:
        return "repository", "languages", CODE_LANG[ext]
    if ext in EXT_KIND:
        kind, bucket = EXT_KIND[ext]
        # refine contract files by name
        name = path.name.lower()
        if ext in (".yaml", ".yml", ".json"):
            if "openapi" in name or "swagger" in name:
                return "openapi", "contracts", "openapi"
            if "asyncapi" in name:
                return "asyncapi", "contracts", "asyncapi"
            return "other", None, None
        return kind, bucket, path.suffix.lstrip(".").lower() if bucket else None
    return "other", None, None


def safe_id(text):
    return "".join(c if (c.isalnum() or c in "._-") else "-" for c in text).strip("-")


def repo_manifest(repo, root):
    rel = repo.relative_to(root) if repo != root else Path(repo.name)
    name = safe_id(repo.name)
    commit = git_head(repo)
    contains = {"languages": [], "contracts": [], "diagrams": []}
    for p in repo.rglob("*"):
        if p.is_dir():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        kind, bucket, detail = classify_file(p)
        if bucket and detail and detail not in contains[bucket]:
            contains[bucket].append(detail)
    dirty = git_dirty(repo)
    manifest = {
        "source_id": "repo:%s" % name,
        "source_kind": "repository",
        "repo_url": None,
        "default_branch": git_branch(repo),
        "baseline_commit": commit,
        "content_hash": None,
        "path": str(rel).replace("\\", "/"),
        "owners": [],                       # judgment: confirm with the user
        "authority_scope": "implemented_behavior",
        "products": [],                     # judgment: confirm with the user
        "contains": contains,
        "status": "inventoried" if commit else "discovered",
    }
    if dirty:
        manifest["working_tree_dirty"] = True
    return manifest, name


def file_manifest(path, root, max_bytes=None):
    rel = path.relative_to(root)
    digest = sha256_file(path, max_bytes=max_bytes)
    kind, bucket, detail = classify_file(path)
    contains = {"languages": [], "contracts": [], "diagrams": []}
    if bucket and detail:
        contains[bucket].append(detail)
    manifest = {
        "source_id": "doc:%s" % digest[:16],
        "source_kind": kind,
        "repo_url": None,
        "default_branch": None,
        "baseline_commit": None,
        "content_hash": digest,
        "path": str(rel).replace("\\", "/"),
        "owners": [],                       # judgment: confirm with the user
        "authority_scope": "intent",        # placeholder; confirm with the user
        "products": [],                     # judgment: confirm with the user
        "contains": contains,
        "status": "inventoried",
    }
    return manifest, safe_id(rel.stem) + "-" + digest[:8]


def main():
    ap = argparse.ArgumentParser(description="Discover and pin corpus sources into per-source manifests.")
    ap.add_argument("--root", required=True, help="Corpus root to walk.")
    ap.add_argument("--out", required=True, help="Output directory for manifests (e.g. project/sources/manifests).")
    ap.add_argument("--max-bytes", type=int, default=None,
                    help="Optional cap on bytes hashed per file (for very large files).")
    ap.add_argument("--follow-repos", action="store_true",
                    help="Also inventory files inside git repos individually (default: repo is one source).")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        ap.error("root does not exist: %s" % root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    written = []
    handled_repo_dirs = []

    # First pass: find git repositories (a repo is one source, pinned by commit).
    repos = [p for p in root.rglob("*") if p.is_dir() and is_git_repo(p)]
    if is_git_repo(root):
        repos.append(root)
    for repo in repos:
        manifest, name = repo_manifest(repo, root)
        dst = out / ("repo-%s.yaml" % name)
        dst.write_text(dump_yaml(manifest), encoding="utf-8")
        written.append(dst.name)
        handled_repo_dirs.append(repo)

    def inside_handled_repo(p):
        for repo in handled_repo_dirs:
            try:
                p.relative_to(repo)
                return True
            except ValueError:
                continue
        return False

    # Second pass: loose files not inside an already-pinned repo (unless --follow-repos).
    for p in root.rglob("*"):
        if p.is_dir():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if not args.follow_repos and inside_handled_repo(p):
            continue
        manifest, name = file_manifest(p, root, max_bytes=args.max_bytes)
        dst = out / ("doc-%s.yaml" % name)
        dst.write_text(dump_yaml(manifest), encoding="utf-8")
        written.append(dst.name)

    print("Inventoried %d sources into %s" % (len(written), out))
    print("  repositories pinned by commit: %d" % len(handled_repo_dirs))
    print("  file sources pinned by sha256: %d" % (len(written) - len(handled_repo_dirs)))
    print("Next: confirm owners / authority_scope / products (judgment fields), then extract (Phase 2).")


if __name__ == "__main__":
    main()
