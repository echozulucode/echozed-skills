#!/usr/bin/env python3
"""Map an AsyncAPI document into channel/message/operation anchors — STDLIB ONLY.

Handles both major shapes:
  - AsyncAPI 2.x: channels/<name>/{publish,subscribe} action objects (each optionally an operationId),
    and channels/<name>/{publish,subscribe}/message.
  - AsyncAPI 3.x: top-level operations/<id> referencing a channel; channels/<name>/messages/<id>.
Emits JSON-Pointer anchors and, when an operationId exists, an operationId anchor. Version from
info.version. Writes a contract-map.yaml (spec_type: asyncapi) into analysis/interfaces/.

.json parsed with json; .yaml/.yml parsed with _okf.load_yaml (no third-party import).

Usage:
    python map_asyncapi.py <spec-file> --name NAME [--source-file REPO_PATH] [-o OUT.yaml]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _okf import dump_yaml, load_yaml  # noqa: E402


def json_pointer_escape(segment):
    return segment.replace("~", "~0").replace("/", "~1")


def load_spec(spec_path):
    ext = os.path.splitext(spec_path)[1].lower()
    text = open(spec_path, encoding="utf-8").read()
    if ext == ".json":
        return json.loads(text)
    return load_yaml(text)


def anchor(name, version, pointer):
    return "spec:%s@%s#%s" % (name, version, pointer)


def main(argv=None):
    ap = argparse.ArgumentParser(description="AsyncAPI -> channel/message/operation anchors (stdlib).")
    ap.add_argument("spec", help="path to the AsyncAPI .json/.yaml file")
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
    asyncapi_version = str(spec.get("asyncapi") or "")
    channels = spec.get("channels") or {}
    top_operations = spec.get("operations") or {}

    channel_entries, message_entries, operation_entries, unresolved = [], [], [], []

    for chan_name, chan in channels.items():
        ptr = "/channels/%s" % json_pointer_escape(chan_name)
        channel_entries.append({
            "channel": chan_name,
            "anchor": anchor(args.name, version, ptr),
            "authority_scope": "event_contract",
        })
        if not isinstance(chan, dict):
            continue
        # 3.x messages live under channels/<name>/messages/<id>
        for msg_id, _ in (chan.get("messages") or {}).items():
            mptr = "%s/messages/%s" % (ptr, json_pointer_escape(msg_id))
            message_entries.append({
                "message": msg_id, "channel": chan_name,
                "anchor": anchor(args.name, version, mptr),
            })
        # 2.x publish/subscribe actions under a channel
        for action in ("publish", "subscribe"):
            act = chan.get(action)
            if not isinstance(act, dict):
                continue
            aptr = "%s/%s" % (ptr, action)
            entry = {
                "channel": chan_name, "action": action,
                "anchor_pointer": anchor(args.name, version, aptr),
                "authority_scope": "event_contract",
            }
            op_id = act.get("operationId")
            if op_id:
                entry["operation_id"] = op_id
                entry["anchor_operation_id"] = anchor(args.name, version, op_id)
            else:
                unresolved.append({"target": "%s on %s" % (action, chan_name),
                                   "reason": "no operationId; only JSON-Pointer anchor available"})
            operation_entries.append(entry)
            msg = act.get("message")
            if isinstance(msg, dict) and "name" in msg:
                message_entries.append({
                    "message": msg["name"], "channel": chan_name,
                    "anchor": anchor(args.name, version, "%s/message" % aptr),
                })

    # 3.x top-level operations
    for op_id, op in top_operations.items():
        optr = "/operations/%s" % json_pointer_escape(op_id)
        entry = {
            "operation_id": op_id,
            "action": (op or {}).get("action") if isinstance(op, dict) else None,
            "anchor_pointer": anchor(args.name, version, optr),
            "anchor_operation_id": anchor(args.name, version, op_id),
            "authority_scope": "event_contract",
        }
        operation_entries.append(entry)

    if not channels and not top_operations:
        unresolved.append({"target": "channels/operations",
                           "reason": "no channels or operations found in spec"})

    doc = {
        "kind": "contract-map",
        "spec_name": args.name,
        "spec_type": "asyncapi",
        "asyncapi_version": asyncapi_version,
        "version": version,
        "source_file": args.source_file or args.spec.replace("\\", "/"),
        "generated_by": "map_asyncapi.py",
        "channels": channel_entries,
        "messages": message_entries,
        "operations": operation_entries,
        # Filled later by the AI-plus-review contract-to-code linking step.
        "contract_symbol_links": [],
        "unresolved": unresolved,
    }
    out = dump_yaml(doc)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(out)
        sys.stderr.write("wrote %d channels, %d operations, %d unresolved to %s\n"
                         % (len(channel_entries), len(operation_entries), len(unresolved), args.output))
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
