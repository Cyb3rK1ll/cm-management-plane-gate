#!/usr/bin/env python3
"""Offline, read-only management-plane policy gate. Never connects to any host."""
import argparse
import json
from pathlib import Path
import sys

FIELDS = {"id", "reachability", "patch_status", "patch_evidence", "logging_review"}
REACHABILITY = {"internet", "trusted_management", "unverified"}
PATCH = {"affected", "verified_fixed", "unknown"}
LOGGING = {"reviewed", "pending", "unknown"}
# 1 and 2 are taken: Python uses them for a crash, a missing script or a bad command line.
EXIT_PASS, EXIT_INVALID, EXIT_BLOCKED = 0, 3, 10

def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"Duplicate JSON key: {k}")
        result[k] = v
    return result

def read_json(path):
    p = Path(path)
    if p.stat().st_size > 200_000:
        raise ValueError("Input exceeds 200 KB")
    return json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)

def audit(inventory):
    if not isinstance(inventory, dict) or set(inventory) != {"schema_version","assets"} or type(inventory["schema_version"]) is not int or inventory["schema_version"] != 1:
        raise ValueError("Invalid inventory envelope")
    assets = inventory["assets"]
    if not isinstance(assets, list) or not 1 <= len(assets) <= 2000:
        raise ValueError("Expected 1–2000 assets")
    rows = []
    ids = set()
    for asset in assets:
        if not isinstance(asset, dict) or set(asset) != FIELDS:
            raise ValueError("Invalid asset keys")
        aid = asset["id"]
        if not isinstance(aid, str) or not aid.strip() or len(aid)>100 or aid in ids:
            raise ValueError("Asset ID must be unique and non-empty")
        ids.add(aid)
        if asset["reachability"] not in REACHABILITY or asset["patch_status"] not in PATCH or asset["logging_review"] not in LOGGING:
            raise ValueError(f"Invalid assessment vocabulary: {aid}")
        evidence = asset["patch_evidence"]
        if evidence is not None and (not isinstance(evidence, str) or not evidence.strip() or len(evidence)>300):
            raise ValueError(f"Invalid evidence reference: {aid}")
        reasons=[]
        if asset["reachability"] == "internet":
            reasons.append("PUBLIC_MANAGEMENT_PATH")
        elif asset["reachability"] != "trusted_management":
            reasons.append("REACHABILITY_UNVERIFIED")
        if asset["patch_status"] != "verified_fixed":
            reasons.append("PATCH_NOT_VERIFIED_FIXED")
        elif not evidence:
            reasons.append("MISSING_PATCH_EVIDENCE")
        if asset["logging_review"] != "reviewed":
            reasons.append("LOG_REVIEW_PENDING")
        rows.append({"id":aid,"reachability":asset["reachability"],"patch_status":asset["patch_status"],"logging_review":asset["logging_review"],"decision":"BLOCK" if reasons else "PASS","reasons":reasons})
    passed = sum(r["decision"] == "PASS" for r in rows)
    return {"schema_version":1,"total":len(rows),"passed":passed,"blocked":len(rows)-passed,"decision":"BLOCK" if passed!=len(rows) else "PASS","assets":rows}

class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(EXIT_INVALID, f"INVALID USAGE: {message}\n")

def main():
    parser=Parser(description=__doc__)
    parser.add_argument("inventory", help="Normalized inventory JSON, synthetic by default in this lab")
    parser.add_argument("--output",help="Write a JSON report instead of stdout")
    args=parser.parse_args()
    try:
        report=audit(read_json(args.inventory))
        data=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
        if args.output: Path(args.output).write_text(data,encoding="utf-8")
        else: print(data,end="")
        return EXIT_BLOCKED if report["blocked"] else EXIT_PASS
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
        print(f"INVALID INPUT: {exc}",file=sys.stderr)
        return EXIT_INVALID

if __name__=="__main__":
    raise SystemExit(main())
