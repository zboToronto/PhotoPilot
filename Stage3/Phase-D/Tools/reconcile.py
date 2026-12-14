import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description="Reconcile the archived Phase C2 ledgers and original evidence.")
parser.add_argument("repository", type=Path)
parser.add_argument("baseline_evidence", type=Path)
args = parser.parse_args()
c2 = args.repository / "Stage3" / "Phase-C2"
root = args.baseline_evidence


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def ledger(name):
    with (c2 / f"{name}.csv").open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


index = read_json(c2 / "Runtime-Evidence-Index.json")
refs = [entry for grouped in ("local", "hosted") for run in index[grouped] for entry in run["files"]]
refs.extend(run["evidence"] for run in index["product"] if run.get("evidence"))
refs.extend(index["build_and_infrastructure"])
mismatches = []
for entry in refs:
    path = root / entry["path"]
    if not path.is_file() or path.stat().st_size != entry["bytes"]:
        mismatches.append(entry["path"])
    elif hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        mismatches.append(entry["path"])

cases = ledger("Behavioral-Test-Results")
attempts = ledger("Execution-Attempts")
local_ids = {(row["Test ID"], row["Planned Invocation"]) for row in attempts}
official = ledger("Official-KUMA-Results")
matched = []
for row in official:
    if not row["Judge Status"]:
        continue
    directory = root / row["Evidence Directory"]
    stem = row["Run ID"]
    report = directory / f"{stem}.json"
    if not report.is_file():
        report = directory / ".kuma" / "reports" / f"{stem}.json"
    raw = read_json(report)
    report_body = raw.get("report", raw)
    raw_case = read_json(directory / f"{stem}-case.json")["case"]
    assert report_body["status"].lower() == row["Judge Status"].lower(), (stem, raw.keys())
    assert report_body["run_id"] == stem
    assert raw_case["case_id"] == row["Case ID"]
    matched.append({
        "slot": row["Slot"], "case": row["Case ID"], "run": stem,
        "original_judge": report_body["status"], "independent": row["Independent Verdict"],
        "original_report": report.relative_to(root).as_posix(),
    })

reports = [ET.parse(path).getroot() for path in
           (root / "Environment" / "focused-surefire").glob("TEST-*.xml")]
summary = {
    "baseline_evidence_references": len(refs),
    "verified_references": len(refs) - len(mismatches),
    "mismatches": mismatches,
    "authored": dict(collections.Counter(row["Result"] for row in cases)),
    "behavioral_requirements": sorted({row["BR"] for row in cases}),
    "local_logical_attempts": len(local_ids),
    "local_physical_attempts": len(attempts),
    "local_replacements": sum(row["Physical Try"] != "1" for row in attempts),
    "local_verdicts": dict(collections.Counter(row["Verdict"] for row in attempts)),
    "hosted_attempts": len(official),
    "hosted_matches": matched,
    "product_and_component_ledger": ledger("Product-Side-Results"),
    "focused_classes": len(reports),
    "focused_junit": {key: sum(int(report.attrib[key]) for report in reports)
                      for key in ("tests", "failures", "errors", "skipped")},
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
if mismatches:
    raise SystemExit(1)
