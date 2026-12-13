"""Evaluate a trusted CI release receipt. Never approves, writes, or publishes a bundle."""
import argparse
import json
from pathlib import Path
import re
import sys

import yaml

from okf_migrate import digest, manifest, snapshot, split_md

CHECKS = {"capture", "conformance", "evidence", "ledger"}
ACTOR = re.compile(r"(?:human|process|agent|service):[A-Za-z0-9_.-]+")
DIGEST = re.compile(r"[0-9a-f]{64}")


def exact(value, keys):
    return isinstance(value,dict) and set(value)==keys


def read_json(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:
                raise ValueError(f"duplicate JSON field: {k}")
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v: (_ for _ in ()).throw(ValueError(f"invalid constant {v}")))


def bundle_digest(files):
    return digest(json.dumps(manifest(files),sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii"))


def evaluate(files, destination, policy_raw, receipt_raw, approved_policy_sha, trusted_receipt_sha):
    def refuse(why): return {"eligible":False,"reason":why}
    if (not DIGEST.fullmatch(approved_policy_sha or "") or digest(policy_raw)!=approved_policy_sha or
        not DIGEST.fullmatch(trusted_receipt_sha or "") or digest(receipt_raw)!=trusted_receipt_sha):
        return refuse("trusted policy and receipt digests must match exact bytes")
    policy, receipt = read_json(policy_raw), read_json(receipt_raw)
    if not exact(policy,{"version","destinations"}) or policy["version"]!="okf-release-policy/1" or not isinstance(policy["destinations"],dict):
        return refuse("unsupported release policy")
    mode=policy["destinations"].get(destination)
    if mode not in ("internal-machine","human-required"):
        return refuse("destination is not authorized by policy")
    fm,_,_=split_md(files.get("index.md",b""))
    if not fm or fm.get("okf_version")!="0.3":
        return refuse("this gate only evaluates explicit OKF 0.3")
    keys={"bundle_sha256","policy_sha256","destination","classification","risk","maintainer","checker","checks","approval"}
    if not exact(receipt,keys):
        return refuse("incomplete release receipt")
    if (receipt["bundle_sha256"]!=bundle_digest(files) or receipt["policy_sha256"]!=approved_policy_sha
            or receipt["destination"]!=destination):
        return refuse("receipt does not match bundle, policy, and destination")
    m,c=receipt["maintainer"],receipt["checker"]
    if not all(isinstance(v,str) and ACTOR.fullmatch(v) for v in (m,c)) or m==c or not c.startswith("process:"):
        return refuse("a separate CI checker is required")
    checks=receipt["checks"]
    if not exact(checks,CHECKS) or any(checks[k]!="pass" for k in CHECKS):
        return refuse("capture, conformance, evidence, and ledger must all pass")
    classification,risk=receipt["classification"],receipt["risk"]
    if classification not in ("internal","public","sensitive") or risk not in ("low","high"):
        return refuse("classification and risk must be known")
    if not any(name.endswith(".md") and Path(name).name not in ("index.md","log.md") and
               (md:=split_md(raw)[0]) and isinstance(md.get("type"),str) and md["type"].strip()
               and md.get("status","stable")=="stable" for name,raw in files.items()):
        return refuse("no stable concept is present")
    approval=receipt["approval"]
    human=exact(approval,{"by","decision"}) and isinstance(approval["by"],str) and ACTOR.fullmatch(approval["by"]) and approval["by"].startswith("human:") and approval["by"] not in (m,c) and approval["decision"]=="approve"
    if mode=="internal-machine":
        if classification!="internal" or risk!="low":
            return refuse("machine-only destinations are restricted to low-risk internal bundles")
        if approval is not None:
            return refuse("use the human-required route for human-approved releases")
        return {"eligible":True,"reason":"authorized low-risk internal policy; no human review inferred"}
    if not human:
        return refuse("independent human approval is required")
    return {"eligible":True,"reason":"independent human approval is recorded in the trusted receipt"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("--destination",required=True)
    p.add_argument("--policy",required=True,type=Path)
    p.add_argument("--receipt",required=True,type=Path)
    p.add_argument("--approved-policy-sha256",required=True)
    p.add_argument("--trusted-receipt-sha256",required=True)
    a=p.parse_args()
    try:
        result=evaluate(snapshot(a.bundle),a.destination,a.policy.read_bytes(),a.receipt.read_bytes(),a.approved_policy_sha256,a.trusted_receipt_sha256)
    except (ValueError,OSError,TypeError,yaml.YAMLError) as exc:
        result={"eligible":False,"reason":str(exc)}
    print(json.dumps(result))
    return 0 if result["eligible"] else 1


if __name__=="__main__":
    sys.exit(main())
