"""Validate the release ledgers offline. Optionally compare a fresh local Surefire report set."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

F = Path(__file__).resolve().parents[1]
ROOT = F.parent.parent
PRODUCTION = "24f31faa77cfcf09db648fb7ab67f2a09db73d20"


def check(ok, detail):
    if not ok:
        raise ValueError("Ledger mismatch at " + str(detail))


def rows(path):
    with (F / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read(path):
    return json.loads((F / path).read_text(encoding="utf-8-sig"))


def file(ref):
    p = (ROOT / ref).resolve()
    check(p.is_relative_to(ROOT) and p.is_file() and p.relative_to(ROOT).as_posix() == ref, ref)
    return p


def unique(entries, key):
    items = {row[key]: row for row in entries}
    check(len(entries) == len(items), key)
    return items


def sources():
    manifest = unique(rows("Release-Files.csv"), "File")
    check(Counter(v["Kind"] for v in manifest.values()) == {"source": 558, "wrapper": 4, "deployment": 7},
          "build inputs")
    for name, row in manifest.items():
        raw = file(name).read_bytes()
        check(row["Normalization"] in {"binary", "LF"}, name)
        if row["Normalization"] == "LF":
            raw = raw.replace(b"\r\n", b"\n")
        check(sha256(raw).hexdigest() == row["SHA256"], name)
    print("569 source, wrapper and deployment files matched.")


def executions():
    tests = rows("Deterministic-Tests.csv")
    results = {(t["Class"], t["Method"]): t["Result"] for t in tests}
    check(len(tests) == len(results) == 1077, "test IDs")
    check(Counter(results.values()) == {"PASS": 1071, "SKIPPED": 6}, "evaluation suite")
    check(Counter(t["Change"] for t in tests) == {"Added": 53, "Strengthened": 7, "Retained": 1017},
          "test changes")
    previous = {(t["Class"], t["Test"]): t["Result"] for t in rows("../Phase-E/Final-Deterministic-Cases.csv")}
    earlier = {(t["Class"], t["FormerName"] or t["Method"]): t["Result"] for t in tests if t["Change"] != "Added"}
    check(earlier == previous and len(earlier) == 1024, "Phase E / F comparison")
    regression = {(t["Class"], t["Method"]) for t in tests if t["PhaseDRegression"] == "Y"}
    check(regression == {(t["Class"], t["Test"]) for t in rows("../Phase-E/Phase-D-Regression-Results.csv")}
          and len(regression) == 12 and all(results[t] == "PASS" for t in regression), "Phase D regressions")
    for t in tests:
        file(t["TestSource"])
        profile = t["Class"].startswith("com.photopilot.evaluation.")
        check(t["Result"] == t["JaCoCoResult"] and bool(t["SkipReason"]) == (t["Result"] == "SKIPPED"),
              t["Method"])
        check(t["DefaultResult"] == ("PROFILE_ONLY" if profile else t["Result"]), t["Method"])
    runs = unique(rows("Test-Runs.csv"), "Run")
    for name, row in runs.items():
        check(int(row["Reported"]) == int(row["Executed"]) + int(row["Skipped"])
              and int(row["Executed"]) == sum(int(row[k]) for k in ("Passed", "Errors", "Failures")), name)
    for name in ("release-default", "release-jacoco", "release-plain"):
        run = runs[name]
        expected = {t: v for t, v in results.items() if name != "release-default" or ".evaluation." not in t[0]}
        check(run["Head"] == PRODUCTION and run["Exit"] == "0" and run["Selection"] == "all", name)
        check(run["ActualSourceIndexSHA256"] == runs["argument-green"]["ActualSourceIndexSHA256"], name)
        check(int(run["Classes"]) == len({c for c, m in expected}) and int(run["Reported"]) == len(expected)
              and int(run["Passed"]) == list(expected.values()).count("PASS") and int(run["Skipped"]) == 6, name)
        for group, pattern in (("GuiPackage", ".ui.gui."), ("EvalPackage", ".evaluation.")):
            check(int(run[group]) == sum(pattern in c and v == "PASS" for (c, m), v in expected.items()), name)
    pairs = rows("Regression-Pairs.csv")
    check(Counter(p["Before"] for p in pairs)
          == Counter({n: int(z["Failures"]) + int(z["Errors"]) for n, z in runs.items()}), "failure records")
    check({p["Reason"] for p in pairs if p["Reason"].startswith("PF")} == {f"PF{n:02}" for n in range(1, 15)},
          "defect IDs")
    for p in pairs:
        key = p["Class"], p["Method"]
        check(runs[p["Before"]]["Exit"] != "0" and runs[p["Recheck"]]["Exit"] == "0"
              and results[key] == p["RecheckResult"] == p["ReleaseResult"] == "PASS", key)
    print(f"{len(runs)} build records, {len(pairs)} failure observations, 12 prior regressions.")
    print("Evaluation profile 1071 passed, 6 skipped. Default 1054 passed, 6 skipped.")
    return results


def coverage():
    ledger = rows("Coverage.csv")
    for suite in ("Phase E", "Phase F"):
        data = [row for row in ledger if row["Suite"] == suite]
        totals = unique([row for row in data if row["Package"] == "TOTAL"], "Counter")
        check(len(totals) == 6, suite)
        for row in data:
            covered, missed, total = [int(row[k]) for k in ("Covered", "Missed", "Total")]
            check(covered + missed == total and row["Percent"] == (f"{100 * covered / total:.2f}" if total else "n/a"),
                  row["Package"])
        for label, row in totals.items():
            for name in ("Covered", "Missed"):
                check(int(row[name]) == sum(int(v[name]) for v in data
                                            if v["Counter"] == label and v["Package"] != "TOTAL"), label)
        print(suite, " ".join(k + "=" + row["Percent"] + "%" for k, row in totals.items()))

def behavior():
    scenarios = unique(rows("Local-Sessions.csv"), "Scenario")
    check(len(scenarios) == len({v["LocalRun"] for v in scenarios.values()}) == 150, "local runs")
    for name, row in scenarios.items():
        check(row["Production"] == PRODUCTION and int(row["Inputs"]) == int(row["Complete"]) + int(row["Partial"]),
              name)
        check(int(row["ModelSpans"]) == sum(int(row[k]) for k in ("HTTP200", "HTTP503", "HTTP429", "Timeout")), name)
    for label, counts in (("transport and linkage", (95, 625, 553, 72)), ("scenario assertions", (55, 353, 346, 7))):
        bucket = [v for v in scenarios.values() if v["Check"] == label]
        check((len(bucket), *(sum(int(v[k]) for v in bucket) for k in ("Inputs", "Complete", "Partial"))) == counts,
              label)
    comparisons = read("Control-Comparisons.json")["comparisons"]
    check(len(comparisons) == 8, "control examples")
    for item in comparisons:
        current = item["after"]
        run = scenarios[item["scenario"]]
        check(current["production"] == PRODUCTION and current["summary_sha256"] == run["SummarySHA256"]
              and current["local_run"] == run["LocalRun"] and len(item["local_scripted_inputs"]) == int(run["Inputs"])
              and item["before"]["revision_count_from_status"] == current["revision_count_from_status"] + 1,
              item["scenario"])
    replays = read("Case-Retests.json")["runs"]
    check(len(replays) == 10 and sum(v["inputs"] for v in replays) == 98, "original-derived replays")
    for i, item in enumerate(replays, 1):
        ref = item["original_record"]
        original = read(file(ref))
        local = scenarios[item["scenario"]]
        check(original["case_number"] == f"{i:02}" and original["run_id"] == item["original_run"]
              and item["local_run"] == local["LocalRun"] != item["original_run"], ref)
        check(original["actual_inputs"] == item["inputs"] == len(item["steps"]) == int(local["Inputs"]), ref)
        check(sum(v["trace"] == "partial" for v in item["steps"]) == int(local["Partial"]), ref)
    designs = unique(rows("Behavioral-Tests.csv"), "Test")
    matrix = unique(rows("../Phase-C1/Behavioral-Test-Matrix.csv"), "Test ID")
    check(set(designs) == set(matrix) and len(designs) == 40, "authored designs")
    check(Counter(x["F_DesignChannel"] for x in designs.values()) == {"PASS": 13, "NOT_EXECUTED": 27}, "channels")
    for name, row in designs.items():
        original = matrix[name]
        check((row["BR"], row["Features"], row["UseCases"], row["DesignChannel"], row["Version"])
              == (original["Requirement"], original["Feature IDs"], original["Use Case IDs"],
                  original["KUMA Testability"], PRODUCTION), name)
    print("40 authored designs, 13 designated passes, 27 unexecuted in their specified channels.")
    print("95 archive replays and 55 controls, 978 local submissions.")
    return designs


def traceability(results, designs):
    features = unique(rows("Traceability.csv"), "ID")
    check(set(features) == {f"F{i:02}" for i in range(1, 12)} | {"S01", "S02", "S03", "S04", "N01", "N02", "EVAL"},
          "feature IDs")
    for feature, row in features.items():
        check(row["Version"] == PRODUCTION and row["Boundary"] and row["Strategy"], feature)
        for col in ("OriginalSequences", "Stage2Sequences", "OfficialContext", "Evidence"):
            for path in row[col].split(" | "):
                if path.startswith("Stage"):
                    file(path)
        for col in ("SourceMethods", "PassingExamples"):
            for spec in row[col].split(" | "):
                name, ref = spec[:-1].split(" (")
                path, line = ref.split("#L")
                cls, method = name.split(".")
                src = file(path)
                decl = src.read_text(encoding="utf-8-sig").splitlines()[int(line) - 1]
                check(src.stem == cls and re.search(r"\b" + re.escape(method) + r"\s*\(", decl), name)
                if col == "PassingExamples":
                    check(any(c.endswith("." + cls) and m == method and v == "PASS"
                              for (c, m), v in results.items()), name)
    rels = rows("Trace-Links.csv")
    previous = rows("../Phase-E/Final-Requirements-Test-Traceability.csv")
    check(len(previous) == 124 and len(rels) == 127, "relationship counts")
    for n, rel in enumerate(rels, 1):
        check(rel["ID"] in features and (F / rel["CurrentEvidence"]).is_file(), n)
        if n <= len(previous):
            x = previous[n - 1]
            check(rel["PhaseEDataRow"] == str(n) and x["Feature ID"] in (rel["ID"], "Extension")
                  and (rel["BR"], rel["BehavioralTest"], rel["UseCase"])
                  == (x["Behavioral Requirement ID"], x["Behavioral Test ID"], x["Use Case ID"]), n)
        if rel["BehavioralTest"]:
            authored = designs[rel["BehavioralTest"]]
            check(rel["BR"] == authored["BR"] and rel["ID"] in authored["Features"].split(" | ")
                  and rel["UseCase"] in authored["UseCases"].split(" | "), n)
    print("18 feature / entry-point records, 127 cross-stage relationships.")


def compare_reports(folder, results, default):
    actual = {}
    for path in sorted(folder.glob("TEST-*.xml")):
        for node in ET.parse(path).getroot().findall("testcase"):
            key = node.get("classname"), node.get("name")
            check(key not in actual, "duplicate result " + str(key))
            actual[key] = next((t.upper() for t in ("skipped", "error", "failure") if node.find(t) is not None), "PASS")
    expected = {k: v for k, v in results.items() if not default or ".evaluation." not in k[0]}
    differences = sorted(k for k in expected.keys() | actual.keys() if expected.get(k) != actual.get(k))
    for key in differences[:12]:
        print(*key, "reference", expected.get(key), "local", actual.get(key))
    check(not differences, f"{len(differences)} differences. Check profile, platform, samples and skips.")
    print(f"Fresh Surefire reports match all {len(actual)} named outcomes.")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--reports", type=Path, help="Surefire directory from a clean full build")
    args.add_argument("--default", action="store_true", help="Compare a default-profile build instead of kuma-eval")
    opt = args.parse_args()
    sources()
    tests = executions()
    coverage()
    traceability(tests, behavior())
    if opt.reports:
        compare_reports(opt.reports, tests, opt.default)


if __name__ == "__main__":
    main()