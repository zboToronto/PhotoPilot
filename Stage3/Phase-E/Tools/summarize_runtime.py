"""Summarize Surefire and JaCoCo using per-execution reports, and index private runtime evidence."""
import argparse
import csv
from datetime import datetime
from hashlib import file_digest
import json
from pathlib import Path
import re
from subprocess import check_output
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("evidence", type=Path)
parser.add_argument("--index", action="store_true")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
evidence = args.evidence.resolve()
final = evidence / "Final-Suite"
manifest = json.loads((root / "Final-Candidate-Manifest.json").read_text(encoding="utf-8-sig"))
candidate = manifest["final_production"]
revision = (final / "Logs/test-revision.txt").read_text(encoding="utf-8-sig").strip()
compare = manifest["phase_c2_evidence"]


def write_csv(name, rows):
    if not rows:
        return
    with (root / name).open("w", newline="", encoding="utf-8") as file:
        out = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def status(entry):
    for tag, verdict in (("error", "ERROR"), ("failure", "FAIL"), ("skipped", "SKIPPED")):
        node = entry.find(tag)
        if node is not None:
            detail = node.attrib.get("message", "") or (node.text or "").strip().split("\n")[0]
            detail = re.sub(r"(?:[A-Za-z]:[/\\]|/mnt/[a-z]/)[^\s,;]+", "[local path]", detail)
            return verdict, detail.replace("\n", " ")
    return "PASS", ""


attempt_rows = []
final_cases = {}
for relative, tag in ((evidence / "JUnit", "Original"), (final / "JUnit", "Final")):
    for receipt_file in sorted(relative.glob("*/receipt.json")):
        receipt = json.loads(receipt_file.read_text(encoding="utf-8-sig"))
        location = receipt_file.parent
        case_rows = []
        for path in sorted((location / "surefire-reports").glob("TEST-*.xml")):
            for entry in ET.parse(path).getroot().findall("testcase"):
                verdict, detail = status(entry)
                case_rows.append({"Class": entry.attrib["classname"], "Test": entry.attrib["name"],
                                  "Result": verdict, "Detail": detail, "Test seconds": entry.attrib["time"],
                                  "Report": path.relative_to(evidence).as_posix()})
        by_outcome = {name: sum(row["Result"] == name for row in case_rows) for name in ("PASS", "FAIL", "ERROR", "SKIPPED")}
        log = (location / "maven.log").read_text(encoding="utf-8", errors="replace")
        seconds = (datetime.fromisoformat(receipt["finish_utc"]) - datetime.fromisoformat(receipt["start_utc"])).total_seconds()
        attempt_rows.append({"Revision group": "Supplemental probes" if receipt["label"].startswith(("qualified-probes", "product-guards", "discovery-model", "free-form-light")) else tag,
                             "Attempt": receipt["label"], "Production": candidate,
                             "Test revision": revision if tag == "Final" else candidate,
                             "JaCoCo": receipt["instrumentation"], "Executed": len(case_rows), **by_outcome,
                             "Maven exit": receipt["exit"], "Wall seconds": f"{seconds:.3f}",
                             "GUI startup markers": log.count("GUI_SMOKE_OK"),
                             "Evidence": location.relative_to(evidence).as_posix()})
        if tag == "Final" and receipt["label"].startswith("full-"):
            final_cases[receipt["label"]] = case_rows

plain = final_cases.get("full-uninstrumented", [])
instrumented = {(row["Class"], row["Test"]): row for row in final_cases.get("full-instrumented", [])}
if plain:
    write_csv("Final-Deterministic-Cases.csv", plain)
    repo = root.parents[1]
    changed = check_output(["git", "diff", "--name-only", compare, candidate, "--",
                            "Stage2/src/test", "Stage2/src/kuma/test"], cwd=repo, text=True, encoding="utf-8")
    new_methods = set()
    for file in changed.splitlines():
        before, after = [check_output(["git", "show", f"{sha}:{file}"], cwd=repo, text=True, encoding="utf-8")
                         for sha in (compare, candidate)]
        test = r"@Test\s+void\s+(\w+)"
        new_methods |= set(re.findall(test, after)) - set(re.findall(test, before))
    assert len(new_methods) == 12, new_methods
    matched = [row for row in plain if row["Test"] in new_methods]
    assert len(matched) == 12, (len(matched), new_methods)
    for row in matched:
        with_agent = instrumented.get((row["Class"], row["Test"]), {})
        row["Instrumented result"] = with_agent.get("Result", "")
        row["Instrumented report"] = with_agent.get("Report", "")
    write_csv("Phase-D-Regression-Results.csv", matched)
write_csv("Deterministic-Run-Ledger.csv", attempt_rows)

coverage = final / "JaCoCo/coverage.xml"
if coverage.is_file():
    data = ET.parse(coverage).getroot()
    changed = {"HistoryRetriever", "PhotoPilotAgent", "RequirementForm", "PhotoPilotEvalSession",
               "ShootRequirement", "PlanAssembly", "PlanCalculationRequest", "PlanningService",
               "RequirementService", "PlanValidator"}
    groups = [("Project", "PhotoPilot", data)]
    groups.extend(("Package", pkg.attrib["name"].replace("/", "."), pkg) for pkg in data.findall("package"))
    groups.extend(("Phase D class", cls.attrib["name"].replace("/", "."), cls) for p in data.findall("package")
                  for cls in p.findall("class") if cls.attrib["name"].split("/")[-1] in changed)
    assert sum(kind == "Phase D class" for kind, _, _ in groups) == len(changed)
    write_csv("Final-Coverage-Counters.csv",
              [{"Scope": kind, "Name": name, "Counter": counter.attrib["type"],
                "Covered": int(counter.attrib["covered"]), "Total": int(counter.attrib["covered"]) + int(counter.attrib["missed"]),
                "Percent": f"{100 * int(counter.attrib['covered']) / (int(counter.attrib['covered']) + int(counter.attrib['missed'])):.3f}"}
               for kind, name, element in groups for counter in element.findall("counter")])

if args.index:
    files = []
    for file in sorted(evidence.rglob("*")):
        if not file.is_file() or file.name.endswith(".lock"):
            continue
        with file.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        files.append({"path": file.relative_to(evidence).as_posix(), "bytes": file.stat().st_size, "sha256": digest})
    index = {"archive_scope": "Private raw outputs. SDK lock files are transient.",
             "evidence_root_relative_to_project": "Stage3/Phase-E/Evidence",
             "production_candidate": candidate, "final_deterministic_test_revision": revision,
             "algorithm": "SHA-256", "references": len(files), "files": files}
    (root / "Runtime-Evidence-Index.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    for item in files:
        file = evidence / item["path"]
        with file.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        assert digest == item["sha256"] and file.stat().st_size == item["bytes"], item["path"]
    print(f"Verified {len(files)} Phase E files")
