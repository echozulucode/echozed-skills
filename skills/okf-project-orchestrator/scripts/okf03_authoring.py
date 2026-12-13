#!/usr/bin/env python3
"""Opt-in OKF 0.3 drafting bridge; not a full validator, migration, or publication gate."""
import argparse
from datetime import date, datetime, time, timezone
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote, urlsplit

import yaml

ATOM = re.compile(r"[a-z0-9][a-z0-9-]*")
ACTOR = re.compile(r"(?:[A-Za-z][A-Za-z0-9+.-]*:[^\s]+|[A-Za-z0-9_.-]+/[^\s/]+)")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))?")
AUTHORITY = {"implemented_behavior", "contract", "event_contract", "intent", "operations", "rationale", "design_authority"}
ROOT_KEYS = {"title", "description", "license"}
DRAFT_KEYS = {"slug", "directory", "type", "title", "description", "generated_by", "generated_at", "sources", "claims"}


def timestamp(value):
    if isinstance(value, datetime):
        return value if value.utcoffset() is not None else None
    if isinstance(value, date):
        return datetime.combine(value, time(), tzinfo=timezone.utc)
    if not isinstance(value, str) or not STAMP.fullmatch(value):
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return stamp if len(value) != 10 else stamp.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def current_trust(fm):
    generated = fm.get("generated")
    if generated is None or generated == "" or generated == []:
        cutoff = None
    else:
        cutoff = timestamp(generated.get("at")) if isinstance(generated, dict) else None
        if cutoff is None:
            return "unverified"  # conservative on malformed authorship
    events = fm.get("verified")
    entries = events if isinstance(events, list) else [events]
    current = []
    for event in entries:
        if not isinstance(event, dict):
            continue
        by, at = event.get("by"), timestamp(event.get("at"))
        if isinstance(by, str) and ACTOR.fullmatch(by) and at and (cutoff is None or at >= cutoff):
            current.append(by)
    if any(by.startswith("human:") for by in current):
        return "human-reviewed"
    return "machine-confirmed" if current else "unverified"


def as_line(value, key):
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value):
        raise ValueError(f"{key} must be a nonempty single line")
    return value.strip()


def json_pairs(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError(f"duplicate key: {k}")
        result[k] = v
    return result


def load_data(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=json_pairs)
    if not isinstance(data, dict):
        raise ValueError("plan must be a JSON object")
    return data


def frontmatter(values):
    # JSON flow syntax embedded as YAML values avoids YAML 1.1/1.2 coercion differences.
    rows = [f"{key}: {json.dumps(value, ensure_ascii=False, allow_nan=False)}" for key, value in values.items()]
    return "---\n" + "\n".join(rows) + "\n---\n"


class UniqueSafeLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        if any(not isinstance(k, yaml.ScalarNode) or k.tag != "tag:yaml.org,2002:str" for k, _ in node.value):
            raise ValueError("bridge accepts string frontmatter keys only")
        return json_pairs((k.value, self.construct_object(v, deep=deep)) for k, v in node.value)


def read_frontmatter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        return None
    try:
        close = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError(f"{path.name}: unclosed frontmatter") from exc
    fm = yaml.load("\n".join(lines[1:close]), Loader=UniqueSafeLoader)
    if not isinstance(fm, dict):
        raise ValueError(f"{path.name}: frontmatter must be a mapping")
    return fm


def no_redirect(path):
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"redirected path is outside this bridge's supported scope: {path}")
    return path


def new_bundle(root, metadata):
    unknown = set(metadata) - ROOT_KEYS
    if unknown:
        raise ValueError(f"unknown initial metadata keys: {sorted(unknown)}")
    metadata = {k: as_line(v, k) for k, v in metadata.items()}
    for required in ("title", "description"):
        if required not in metadata:
            raise ValueError(f"{required} is required by this authoring workflow")
    for ancestor in (root, *root.absolute().parents):
        no_redirect(ancestor)
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise ValueError("target must be new or empty; existing bundles are never upgraded in place")
    root.mkdir(parents=True, exist_ok=True)
    with (root / "index.md").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(frontmatter({"okf_version": "0.3", **metadata}) + "\n# Knowledge\n\nNo concepts have been drafted yet.\n")
    with (root / "log.md").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(f"# Change log\n\n## {datetime.now(timezone.utc).date().isoformat()}\n\n* Initialized a new draft bundle.\n")


def root_v03(root):
    for ancestor in (root, *root.absolute().parents):
        no_redirect(ancestor)
    index = no_redirect(root / "index.md")
    if not index.is_file() or (read_frontmatter(index) or {}).get("okf_version") != "0.3":
        raise ValueError('writing requires a root index declaring okf_version: "0.3"; no migration is performed')
    return root.resolve()


def named(value, key):
    value = as_line(value, key)
    if not ATOM.fullmatch(value):
        raise ValueError(f"{key} must be a lowercase slug")
    return value


def draft_text(plan):
    if set(plan) - DRAFT_KEYS:
        raise ValueError(f"unsupported draft plan keys: {sorted(set(plan) - DRAFT_KEYS)}")
    slug = named(plan.get("slug"), "slug")
    typ = as_line(plan.get("type"), "type")
    if typ == "Attested Computation":
        raise ValueError("the draft bridge never authors an attested computation; route sanctioned source to specialist review")
    by, at = as_line(plan.get("generated_by"), "generated_by"), as_line(plan.get("generated_at"), "generated_at")
    if not ACTOR.fullmatch(by) or by.startswith("human:") or not timestamp(at) or len(at) == 10:
        raise ValueError("supply actual nonhuman author and offset-bearing generated_at; do not impersonate a reviewer")
    sources = {}
    if not isinstance(plan.get("sources"), list) or not plan["sources"]:
        raise ValueError("provide at least one approved, shareable source")
    for entry in plan["sources"]:
        if not isinstance(entry, dict) or set(entry) - {"id", "resource", "title"}:
            raise ValueError("source entries support id, resource, and optional title only")
        sid = named(entry.get("id"), "source id")
        resource = as_line(entry.get("resource"), "source resource")
        if sid in sources:
            raise ValueError(f"duplicate source id: {sid}")
        qualified = urlsplit(resource)
        decoded = unquote(qualified.path)
        if (
            any(c in resource + decoded for c in "\\<>")
            or resource.startswith("//")
            or re.match(r"(?i)^(?:file:|[a-z]:)", resource)
            or qualified.username is not None
        ):
            raise ValueError("source must not disclose a local filesystem location or URL userinfo")
        if not qualified.scheme:
            # The only new concept form is one directory below root. A double
            # ascent would leave the bundle; warn instead of emitting that path.
            depth = 0 if decoded.startswith("/") else 1
            for part in PurePosixPath(decoded.lstrip("/")).parts:
                if part == "..":
                    depth -= 1
                    if depth < 0:
                        raise ValueError("source path would leave the bundle root")
                elif part.startswith("."):
                    raise ValueError("dot-paths are not portable OKF resources")
                else:
                    depth += 1
        src = {"id": sid, "resource": resource}
        if "title" in entry:
            src["title"] = as_line(entry["title"], "source title")
        sources[sid] = src
    if not isinstance(plan.get("claims"), list) or not plan["claims"]:
        raise ValueError("provide at least one source-backed claim")
    claims, citations, used = [], [], set()
    for index, entry in enumerate(plan["claims"], 1):
        if not isinstance(entry, dict) or set(entry) != {"text", "source_id", "source_ref", "authority_scope"}:
            raise ValueError("claim entries require text, source_id, source_ref and authority_scope")
        text = as_line(entry["text"], "claim text")
        sid = named(entry["source_id"], "claim source id")
        scope = as_line(entry["authority_scope"], "authority_scope")
        ref = as_line(entry["source_ref"], "pinned source anchor")
        if sid not in sources or scope not in AUTHORITY:
            raise ValueError("claim references an unknown source or authority")
        if not re.fullmatch(r"(?:repo|spec|model|doc|diagram|sme):\S+", ref) or not any(c in ref for c in "#@"):
            raise ValueError("provide a recognizable evidence anchor; resolve it against the pinned manifest before use")
        cid = f"claim:{slug}-{index:03}"
        claims.append(f"- {cid} - {text} [^{sid}]")
        citations.append({"claim_id": cid, "source_id": sid, "source_ref": ref, "authority_scope": scope})
        used.add(sid)
    if set(sources) != used:
        raise ValueError("every declared source must support an explicit claim")
    fm = {
        "type": typ,
        "title": as_line(plan.get("title"), "concept title"),
        "description": as_line(plan.get("description"), "concept description"),
        "status": "draft",
        "generated": {"by": by, "at": at},
        "sources": list(sources.values()),
        "x-review-status": "draft",
        "x-governance-id": f"concept:{slug}",
        "x-citations": citations,
    }
    footnotes = [f"[^{sid}]: {src.get('title') or sid}" for sid, src in sources.items()]
    return frontmatter(fm) + "\n# Claims\n\n" + "\n".join(claims) + "\n\n" + "\n".join(footnotes) + "\n"



def verify_evidence(root, plan):
    """Resolve a bounded, pinned local text span. Other anchor families are unsupported."""
    sources = {entry["id"]: entry["resource"] for entry in plan["sources"]}
    for claim in plan["claims"]:
        resource = sources[claim["source_id"]]
        m = re.fullmatch(r"doc:([0-9a-f]{64})#L([1-9][0-9]{0,8})(?:-L([1-9][0-9]{0,8}))?", claim["source_ref"])
        if not m or not re.fullmatch(r"/(?:[A-Za-z0-9][A-Za-z0-9_.-]*/)*[A-Za-z0-9][A-Za-z0-9_.-]*\.txt", resource):
            raise ValueError("draft evidence requires /path.txt and doc:<sha256>#Lx[-Ly]")
        path = root
        for part in resource[1:].split("/"):
            if part.endswith(".") or PurePosixPath(part).stem.upper().split(".")[0] in {
                "CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(10)), *(f"LPT{i}" for i in range(10))
            }:
                raise ValueError("ambiguous draft evidence path")
            path = no_redirect(path / part)
        if not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError(f"draft evidence source is unavailable: {resource}")
        with path.open("rb") as stream:
            data = stream.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError(f"draft evidence exceeds 2 MB: {resource}")
        pin, start, end = m.groups()
        if sha256(data).hexdigest() != pin:
            raise ValueError(f"draft evidence hash mismatch: {resource}")
        src = data.decode("utf-8")
        if "\x00" in src:
            raise ValueError(f"draft evidence is not plain text: {resource}")
        lines = src.splitlines()
        first, last = int(start), int(end or start)
        if not (first <= last <= len(lines)) or not any(line.strip() for line in lines[first-1:last]):
            raise ValueError(f"draft evidence line range is absent or empty: {resource}")


def write_draft(root, plan):
    root = root_v03(root)
    content = draft_text(plan)
    verify_evidence(root, plan)
    directory = plan.get("directory", "concepts")
    directory = named(directory, "directory")
    target = no_redirect(root / directory)
    if not target.is_relative_to(root) or target.resolve().parent != root:
        raise ValueError("the destination must be inside the bundle")
    slug = named(plan["slug"], "slug")
    if slug in {"index", "log"}:
        raise ValueError("index and log names are reserved")
    target.mkdir(exist_ok=True)
    out = no_redirect(target / f"{slug}.md")
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)
    return out


def inspect_concept(root, path):
    root = root_v03(root)
    source = root
    components = Path(path).parts
    if not components or Path(path).is_absolute() or any(part.startswith(".") for part in components):
        raise ValueError("expected an in-bundle visible relative concept path")
    for part in components:
        source = no_redirect(source / part)
    if not source.resolve().is_relative_to(root) or source.suffix != ".md" or source.name in {"index.md", "log.md"}:
        raise ValueError("expected an in-bundle concept, not a reserved file")
    fm = read_frontmatter(source)
    if not fm or not isinstance(fm.get("type"), str) or not fm["type"].strip():
        return {"concept": False}
    status = fm.get("status")
    if status is None or status == "" or status == []:
        status = "stable"
    stale_after = fm.get("stale_after")
    stale = False
    if stale_after is not None and stale_after != "" and stale_after != []:
        at = timestamp(stale_after)
        stale = at is None or datetime.now(timezone.utc) >= at
    return {"concept": True, "status": status, "current": status in ("stable", "draft"),
            "trust": current_trust(fm), "stale": stale, "superseded_by": fm.get("superseded_by")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("init", "draft", "inspect"):
        child = sub.add_parser(cmd)
        child.add_argument("bundle", type=Path)
        child.add_argument("input", type=Path if cmd != "inspect" else str)
    args = parser.parse_args()
    try:
        if args.cmd == "init":
            new_bundle(args.bundle, load_data(args.input))
            print("Created a draft-only 0.3 bundle.")
        elif args.cmd == "draft":
            print(write_draft(args.bundle, load_data(args.input)))
        else:
            print(json.dumps(inspect_concept(args.bundle, args.input), ensure_ascii=False, default=str))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
