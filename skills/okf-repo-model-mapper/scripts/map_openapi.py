#!/usr/bin/env python3
"""Map an OpenAPI document into operation anchors — STDLIB ONLY.

Enumerates every paths x method into an operation and emits BOTH anchor forms:
  - operationId form:  spec:NAME@VERSION#authorizeOrder
  - JSON-Pointer form: spec:NAME@VERSION#/paths/~1orders~1authorize/post
JSON Pointer escaping: '/' -> '~1', '~' -> '~0'. Version comes from info.version.

Writes a contract-map.yaml (see assets/templates/contract-map.yaml) into analysis/interfaces/.
Contract-to-code links are NOT invented here — they are AI interpretation added later; this script
only produces the deterministic operation anchors that those links attach to.

.json specs are parsed with json; .yaml/.yml specs with _okf.load_yaml (no third-party import).

Usage:
    python map_openapi.py <spec-file> --name NAME [--source-file REPO_PATH] [-o OUT.yaml]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _okf import dump_yaml, load_yaml  # noqa: E402

HTTP_METHODS = ["get", "put", "post", "delete", "options", "head", "patch", "trace"]


def json_pointer_escape(segment):
    """Escape a single JSON Pointer reference token: '~' -> '~0', '/' -> '~1' (order matters)."""
    return segment.replace("~", "~0").replace("/", "~1")


def path_pointer(path, method):
    # /paths/<escaped-path>/<method>
    return "/paths/%s/%s" % (json_pointer_escape(path), method.lower())


def load_spec(spec_path):
    ext = os.path.splitext(spec_path)[1].lower()
    text = open(spec_path, encoding="utf-8").read()
    if ext == ".json":
        return json.loads(text)
    return load_yaml(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description="OpenAPI -> operation anchors (stdlib only).")
    ap.add_argument("spec", help="path to the OpenAPI .json/.yaml file")
    ap.add_argument("--name", required=True, help="spec NAME used in anchors")
    ap.add_argument("--source-file", help="in-repo path recorded in the map (default: spec path)")
    ap.add_argument("-o", "--output", help="output YAML path (default: stdout)")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.spec):
        ap.error("spec file not found: %s" % args.spec)
    spec = load_spec(args.spec)
    if not isinstance(spec, dict):
        ap.error("spec did not parse into a mapping: %s" % args.spec)

    info = spec.get("info") or {}
    version = str(info.get("version") or "unversioned")
    paths = spec.get("paths") or {}

    operations, unresolved = [], []
    if not paths:
        unresolved.append({"target": "paths", "reason": "no paths object found in spec"})

    for path, item in paths.items():
        if not isinstance(item, dict):
            unresolved.append({"target": path, "reason": "path item is not a mapping"})
            continue
        for method in HTTP_METHODS:
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            pointer = path_pointer(path, method)
            anchor_pointer = "spec:%s@%s#%s" % (args.name, version, pointer)
            entry = {
                "method": method,
                "path": path,
                "anchor_pointer": anchor_pointer,
                "authority_scope": "contract",
            }
            op_id = op.get("operationId")
            if op_id:
                entry["operation_id"] = op_id
                entry["anchor_operation_id"] = "spec:%s@%s#%s" % (args.name, version, op_id)
            else:
                unresolved.append({
                    "target": "%s %s" % (method.upper(), path),
                    "reason": "no operationId; only the JSON-Pointer anchor is available",
                })
            if op.get("summary"):
                entry["summary"] = op["summary"]
            operations.append(entry)

    doc = {
        "kind": "contract-map",
        "spec_name": args.name,
        "spec_type": "openapi",
        "version": version,
        "source_file": args.source_file or args.spec.replace("\\", "/"),
        "generated_by": "map_openapi.py",
        "operations": operations,
        # Filled later by the AI-plus-review contract-to-code linking step.
        "contract_symbol_links": [],
        "unresolved": unresolved,
    }
    out = dump_yaml(doc)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(out)
        sys.stderr.write("wrote %d operations, %d unresolved to %s\n"
                         % (len(operations), len(unresolved), args.output))
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
