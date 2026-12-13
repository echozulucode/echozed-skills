"""Plan and stage conservative OKF format migrations without modifying the source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
import stat
import sys
import tempfile
from urllib.parse import unquote, urlsplit, urlunsplit

import yaml

from okf03_authoring import UniqueSafeLoader, current_trust, no_redirect, timestamp

ROUTES = {("0.1", "0.2"), ("0.1", "0.3"), ("0.2", "0.3")}
RULESET = "okf-stage/1"
LEGACY_STATUS = {
    "needs_review": "draft", "reviewed": "draft", "approved": "draft",
    "published": "draft", "superseded": "deprecated", "invalidated": "deprecated",
    "disputed": "draft",
}
class Loader(UniqueSafeLoader):
    pass

Loader.yaml_implicit_resolvers = {
    k: [(t, r) for t, r in v if t != "tag:yaml.org,2002:timestamp"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    for p in (root, *root.absolute().parents):
        no_redirect(p)
    if not root.is_dir():
        raise ValueError("expected an existing bundle folder")
    result, folded = {}, set()
    def walk(folder):
        for path in sorted(folder.iterdir()):
            if path.name.startswith("."):
                continue
            no_redirect(path)
            rel = path.relative_to(root).as_posix()
            if rel.casefold() in folded:
                raise ValueError(f"case-colliding path: {rel}")
            folded.add(rel.casefold())
            if path.is_dir():
                walk(path)
            elif path.is_file():
                result[rel] = path.read_bytes()
            else:
                raise ValueError(f"unsupported filesystem item: {rel}")
    walk(root)
    return result


def manifest(files):
    return {name: digest(raw) for name, raw in sorted(files.items())}


def split_md(raw):
    lead = re.match(br"\A---(?:\r\n|\n)", raw)
    if not lead:
        return None, raw, b"\r\n" if b"\r\n" in raw else b"\n"
    close = re.search(br"(?m)^---(?:\r?\n|\Z)", raw[lead.end():])
    if not close:
        raise ValueError("unclosed frontmatter")
    end = lead.end()
    fm = yaml.load(raw[end:end+close.start()].decode("utf-8"), Loader=Loader)
    if not isinstance(fm, dict):
        raise ValueError("frontmatter must be a mapping")
    # Limit the supported subset to lossless YAML values (no typed custom objects).
    def supported(v):
        if isinstance(v, dict):
            return all(isinstance(k, str) and supported(x) for k, x in v.items())
        if isinstance(v, list):
            return all(supported(x) for x in v)
        return v is None or type(v) in (str, bool, int, float)
    if not supported(fm):
        raise ValueError("unsupported frontmatter type")
    return fm, raw[end+close.end():], b"\r\n" if lead.group().endswith(b"\r\n") else b"\n"


def render(fm, body, newline):
    # Preserve the Markdown payload exactly; YAML is semantically reserialized.
    rows = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).encode("utf-8")
    return b"---"+newline+rows.replace(b"\n",newline)+b"---"+newline+body


def path_report(value, owner, paths):
    if not isinstance(value, str):
        raise ValueError(f"{owner}: non-string path field requires review")
    parsed = urlsplit(value)
    if parsed.scheme.lower()=="file" or value.startswith("//") or re.match(r"^[A-Za-z]:", value):
        raise ValueError(f"{owner}: absolute filesystem reference requires review")
    if parsed.scheme or not parsed.path:
        return value, None
    ref = unquote(parsed.path)
    if "\\" in ref or "\x00" in ref or not ref.strip():
        raise ValueError(f"{owner}: ambiguous local path {value!r}")
    loc = posixpath.normpath(posixpath.join(posixpath.dirname(owner), ref))
    root = posixpath.normpath(ref.lstrip("/"))
    legacy = root in paths
    if ref.startswith("/"):
        if not legacy:
            raise ValueError(f"{owner}: unresolved path field {value!r}")
        return value, root
    sibling = loc in paths
    if sibling and legacy and loc != root:
        raise ValueError(f"{owner}: ambiguous sibling and legacy root targets for {value!r}")
    if sibling:
        return value, loc
    if legacy and not ref.startswith((".", "/")):
        return urlunsplit(("", "", "/"+parsed.path, parsed.query, parsed.fragment)), root
    raise ValueError(f"{owner}: unresolved path field {value!r}")


def path_fields(fm):
    for k in ("resource", "computation", "superseded_by"):
        if k in fm:
            yield fm,k,k
    for wrapper in ("executor", "attester"):
        if isinstance(fm.get(wrapper),dict) and "resource" in fm[wrapper]:
            yield fm[wrapper],"resource",wrapper+".resource"
    for i, src in enumerate(fm.get("sources") or []):
        if isinstance(src,dict) and "resource" in src:
            yield src,"resource",f"sources[{i}].resource"


def preserve(fm, old, new, name):
    if old in fm:
        if new in fm and fm[new]!=fm[old]:
            raise ValueError(f"{name}: conflicting {old}/{new}")
        fm[new]=fm.pop(old)


def plan_files(files, target):
    fm, _, _ = split_md(files.get("index.md",b""))
    source = fm.get("okf_version") if fm else None
    if (source,target) not in ROUTES:
        raise ValueError(f"unsupported migration route: {source!r} -> {target!r}")
    output, changes, mappings, trust, manual = dict(files), [], [], [], []
    for name, raw in sorted(files.items()):
        if not name.endswith(".md"):
            continue
        fm, body, nl = split_md(raw)
        if fm is None:
            if name=="index.md":
                raise ValueError("missing bundle declaration")
            continue
        baseline = json.dumps(fm, ensure_ascii=False, sort_keys=True, allow_nan=False)
        base = posixpath.basename(name)
        if name=="index.md":
            fm["okf_version"]=target
            if target=="0.2" and set(fm)!={"okf_version"}:
                raise ValueError("0.2 root metadata requires a project-specific mapping")
        elif base in ("index.md","log.md"):
            raise ValueError(f"{name}: reserved-file metadata requires explicit handling")
        elif not isinstance(fm.get("type"),str) or not fm["type"].strip():
            continue
        else:
            if fm.get("type")=="Attested Computation":
                raise ValueError(f"{name}: attested computations require separate review")
            before = fm.get("verified")
            events = before if isinstance(before,list) else [before] if before else []
            if re.search(br"(?mi)^#{1,6}[ \t]+Citations[ \t]*\r?$",body):
                raise ValueError(f"{name}: legacy Citations need manual claim-to-source mapping")
            if "timestamp" in fm:
                preserve(fm,"timestamp","x-legacy-timestamp",name)
                manual.append(f"{name}: retained legacy timestamp; no author inferred")
            if "okf_version" in fm:
                preserve(fm,"okf_version","x-legacy-okf-version",name)
            oldstatus=fm.get("status")
            if oldstatus in LEGACY_STATUS:
                if "x-review-status" in fm and fm["x-review-status"]!=oldstatus:
                    raise ValueError(f"{name}: conflicting legacy review status")
                fm["x-review-status"]=oldstatus
                fm["status"]=LEGACY_STATUS[oldstatus]
            elif oldstatus is not None and oldstatus not in ("draft","stable","deprecated"):
                raise ValueError(f"{name}: unknown lifecycle status")
            if isinstance(fm.get("tags"),str):
                fm["tags"]=[s.strip() for s in fm["tags"].split(",") if s.strip()]
            for event in [*events, fm.get("generated")]:
                if event is not None and (not isinstance(event,dict) or timestamp(event.get("at")) is None):
                    raise ValueError(f"{name}: missing or ambiguous evidence timestamp")
            for owner, key, label in path_fields(fm):
                before_ref=owner[key]
                after_ref, resolved=path_report(before_ref,name,files)
                if resolved is not None:
                    mappings.append({"file":name,"field":label,"target":resolved,"before":before_ref,"after":after_ref if target=="0.3" else before_ref})
                if target=="0.3":
                    owner[key]=after_ref
            if target=="0.3" and events:
                previous=current_trust({"verified":before})
                after=current_trust(fm)
                if previous!=after:
                    trust.append({"file":name,"previous_all_events":previous,"current_events":after})
        if json.dumps(fm,ensure_ascii=False,sort_keys=True,allow_nan=False)!=baseline:
            output[name]=render(fm,body,nl)
            changes.append(name)
    return {"ruleset":RULESET,"source":source,"target":target,"input":manifest(files),
            "output":manifest(output),"changed":changes,"structured_targets":mappings,
            "trust_changes":trust,"review_notes":manual}, output


def independent_destination(source, dest):
    # A Windows 8.3 spelling is the same directory, not a redirect.
    # Inspect the input path before canonicalizing the existing parent.
    dest = dest.absolute()
    if not dest.name or ".." in dest.parts or not dest.parent.is_dir():
        raise ValueError("destination must be a new independent folder with an existing parent")
    if os.name == "nt" and (
        dest.name.endswith((" ", ".")) or ":" in dest.name
        or (os.path.isreserved(dest.name) if hasattr(os.path, "isreserved") else dest.is_reserved())
    ):
        raise ValueError("destination has an invalid Windows name")
    for ancestor in dest.parents:
        attrs = getattr(ancestor.lstat(), "st_file_attributes", 0)
        # Path.is_junction is unavailable on Python 3.11. This also
        # rejects other Windows reparse points rather than following them.
        if attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"redirected destination ancestor: {ancestor}")
        no_redirect(ancestor)
    final = dest.parent.resolve(strict=True) / dest.name
    src = source.resolve(strict=True)
    # lstat also detects dangling links and junctions without following them.
    try:
        final.lstat()
    except FileNotFoundError:
        pass
    else:
        raise ValueError("destination must be a new independent folder with an existing parent")
    if final.is_relative_to(src) or src.is_relative_to(final):
        raise ValueError("destination must be a new independent folder with an existing parent")
    return final


def stage(source, dest, expected):
    if not isinstance(expected,dict) or "target" not in expected:
        raise ValueError("expected a valid plan receipt")
    files=snapshot(source)
    receipt,output=plan_files(files,expected["target"])
    if receipt!=expected:
        raise ValueError("input or plan changed; regenerate and review the plan")
    final = independent_destination(source, dest)
    with tempfile.TemporaryDirectory(prefix=".okf-stage-",dir=final.parent) as scratch:
        work=Path(scratch)/"bundle"
        work.mkdir()
        for name,raw in output.items():
            p=work/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(raw)
        if manifest(snapshot(work))!=receipt["output"] or manifest(snapshot(source))!=receipt["input"]:
            raise ValueError("staged bytes or source changed")
        if independent_destination(source, dest) != final:
            raise ValueError("destination parent changed during staging")
        # Windows rename is no-clobber. On POSIX reserve an empty destination
        # first, then replace only that reservation with the complete tree.
        if os.name != "nt":
            dest.mkdir()
        try:
            work.rename(dest)
        except OSError as exc:
            raise ValueError(f"staging could not finalize: {dest}") from exc
    return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__)
    cmds=p.add_subparsers(dest="command",required=True)
    for command in ("plan","stage"):
        cmd=cmds.add_parser(command)
        cmd.add_argument("source",type=Path)
        if command=="plan":
            cmd.add_argument("--to",required=True,choices=("0.2","0.3"))
        else:
            cmd.add_argument("destination",type=Path)
            cmd.add_argument("--plan",type=Path,required=True)
    a=p.parse_args()
    try:
        if a.command=="plan":
            result,_=plan_files(snapshot(a.source),a.to)
        else:
            result=stage(a.source,a.destination,json.loads(a.plan.read_text(encoding="utf-8")))
        print(json.dumps(result,indent=2,ensure_ascii=True))
    except (OSError,ValueError,TypeError,yaml.YAMLError) as exc:
        p.exit(2,f"{exc}\n")

if __name__=="__main__":
    main()
