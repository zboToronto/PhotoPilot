"""Write deterministic and coverage reports with counts derived from the raw Maven runs."""
import argparse
import csv
from pathlib import Path
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("evidence", type=Path)
args = parser.parse_args()
phase = Path(__file__).resolve().parents[1]


def read(name):
    with (phase / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


runs = read("Deterministic-Run-Ledger.csv")
case_rows = read("Final-Deterministic-Cases.csv")
original = {row["Attempt"]: row for row in runs if row["Revision group"] == "Original"}
final = {row["Attempt"]: row for row in runs if row["Revision group"] == "Final"}
summary = []
for label, group in (("Production tests before synchronization", original), ("Final test revision", final)):
    for mode in ("full-uninstrumented", "full-instrumented"):
        r = group[mode]
        summary.append(f"| {label} | {mode.removeprefix('full-')} | {r['Executed']} | {r['PASS']} | {r['FAIL']} | "
                       f"{r['ERROR']} | {r['SKIPPED']} | {r['Wall seconds']} | {r['GUI startup markers']} |")
skips = "\n".join(f"- {r['Class'].split('.')[-1]}.{r['Test']} — {r['Detail']}" for r in case_rows if r["Result"] == "SKIPPED")
regression = read("Phase-D-Regression-Results.csv")
focused = []
for label, group in (("Original", original), ("Corrected", final)):
    for mode in ("plain", "jacoco"):
        attempts = [r for key, r in sorted(group.items()) if key.startswith(f"hue-{mode}-")]
        suite = group[f"appearance-{mode}"]
        details = ", ".join(f"{r['PASS']}/{r['Executed']}" for r in attempts)
        focused.append(f"| {label} | {mode} | {details} | {suite['PASS']}/{suite['Executed']} | "
                       f"{suite['FAIL']} | {suite['ERROR']} | {suite['SKIPPED']} |")
failure_table = []
for r in case_rows:
    if r["Result"] in {"FAIL", "ERROR"}:
        failure_table.append(f"- {r['Class'].split('.')[-1]}.{r['Test']} — {r['Detail']}")
failure_text = "\n".join(failure_table) or "The final uninstrumented run reported zero failures and zero errors."
doc = f"""# Final deterministic test report

Production candidate `{final['full-uninstrumented']['Production']}`. Corrected test revision `{final['full-uninstrumented']['Test revision']}`. Windows 11, Microsoft OpenJDK 21.0.13.0.2, Maven 3.9.9, Surefire 3.5.2 and JavaFX 21.0.6. Both full suites include the optional `kuma-eval` sources and tests.

| Test source | Full suite | Reported tests | Pass | Fail | Error | Skip | Wall seconds | GUI startup markers |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(summary)}

The uninstrumented lane ran `mvn -B -o -Dmaven.repo.local=<cache> -f pom.xml -Pkuma-eval -Dmaven.compiler.fork=true package`. The instrumented lane ran `test` with the same options and a temporary POM that isolates the build output and adds JaCoCo to Surefire. Original and corrected lanes remain independent. Maven exit and scoped test durations are in the [run ledger](Deterministic-Run-Ledger.csv) and per-run private receipts. Passing tests equal reported tests minus failures, errors and skips.

The historical B2 comparator ran 1,012 tests with 1,006 passes and six skips. The archived Phase D instrumented run reported 1,017 passes, one failure, zero errors and six skips out of 1,024. [Historical reconciliation](Historical-Baseline-Results.json)

## Appearance isolation and repetition

| Revision | Mode | Isolated hue attempts scored separately | Related appearance group | Group failures | Errors | Skips |
| --- | --- | --- | --- | ---: | ---: | ---: |
{chr(10).join(focused)}

The [rendering investigation](JUnit-Failure-Investigation.md) includes the separate controlled diagnostic, which is excluded from all full suite denominators. [Final test methods](Final-Deterministic-Cases.csv)

## Phase D regressions

{sum(x['Result']=='PASS' for x in regression)}/{len(regression)} added Phase D checks passed in the final uninstrumented report and {sum(x['Instrumented result']=='PASS' for x in regression)}/{len(regression)} passed in the instrumented report. They exercise partial merge, explicit and stale confirmation, quote handling, EV routing, withheld/authorized/invalid CoC, related history, arrival and the light/persistence boundary. The corrected appearance test retains its original assertion and does not add a method to the standard suite. [Exact methods](Phase-D-Regression-Results.csv)

## Six existing skips

{skips}

## Remaining uninstrumented failures

{failure_text}
"""
(phase / "Final-Deterministic-Test-Report.md").write_text(doc.replace("\\`", "`"), encoding="utf-8")

coverage = read("Final-Coverage-Counters.csv")
target = args.evidence / "Final-Suite/JaCoCo"
tree = ET.parse(target / "coverage.xml").getroot()
totals = {r["Counter"]: r for r in coverage if r["Scope"] == "Project"}
ref = {r.attrib["type"]: (int(r.attrib["covered"]), int(r.attrib["missed"])) for r in
       ET.parse(args.evidence.parents[0].parent / "Phase-D/Evidence/JUnit/Verified-Candidate/coverage.xml").getroot().findall("counter")}
metric_lines = []
for name in ("INSTRUCTION", "LINE", "BRANCH", "METHOD", "CLASS"):
    r = totals[name]
    covered, missed = ref[name]
    metric_lines.append(f"| {name.title()} | {r['Covered']}/{r['Total']} | {r['Percent']}% | {covered}/{covered + missed} |")

selected = {"PhotoPilotEvalSession": {"textRequest", "answer", "status"}, "RequirementService": {"clarify", "parse"},
            "PlanningService": {"approve", "generatePreview"}, "PlanValidator": {"schedule"}}
partial = []
for package in tree.findall("package"):
    for cls in package.findall("class"):
        name = cls.attrib["name"].split("/")[-1]
        for method in cls.findall("method"):
            if method.attrib["name"] not in selected.get(name, set()):
                continue
            for counter in method.findall("counter"):
                if counter.attrib["type"] == "BRANCH" and int(counter.attrib["missed"]):
                    covered, missed = int(counter.attrib["covered"]), int(counter.attrib["missed"])
                    partial.append(f"| {name}.{method.attrib['name']} (line {method.attrib['line']}) | {covered}/{covered + missed} |")

edges = [
    ("com/photopilot/integration", "EnvironmentApiAdapter.java", 188,
     "The public weather check exercised normal F09 transport. The interruption return path had zero covered instructions in JUnit."),
    ("com/photopilot/integration", "ExifToolRuntime.java", 73,
     "Windows bundled ExifTool verification covered working extraction. A missing embedded Perl runtime or script is an unexercised deployment failure."),
    ("com/photopilot/evaluation", "PhotoPilotEvalSession.java", 190,
     "The in-memory evaluation adapter’s successful save is driven by multi-turn setup. It is independently observed in the offline BT-037 replay, outside the JUnit coverage denominator."),
]
scoped = []
for pkg_name, filename, n, explanation in edges:
    entry = tree.find(f"package[@name='{pkg_name}']/sourcefile[@name='{filename}']/line[@nr='{n}']")
    if entry is not None and int(entry.attrib["ci"]) == 0:
        scoped.append(f"- {filename} line {n}. {explanation}")

doc = f"""# Final JaCoCo coverage

The final coverage XML uses JaCoCo 0.8.13 on the JUnit suite with `-Pkuma-eval`. The standalone reporter analyzes all compiled production classes under `src/main/java` and `src/kuma/java`. The report scope and denominator rules match Phase D. Phase D set the agent include filter to com.photopilot.* and added JVM flags for UTF-8 and AWT headless mode. Phase E uses the agent default include filter and preserves the test JVM defaults from the normal project POM. Dependencies instrumented in memory are outside the report because the reporter analyzes only project production class files. The pre-fix and corrected Phase E instrumented runs use the same flags. The agent runs only in Surefire's JVM, so simulated ExifTool child-process logs stay independent. JUnit classes are absent from `--classfiles`. The timing fix affects test synchronization only.

| Metric | Final covered / total | Final share | Phase D covered / total |
| --- | ---: | ---: | ---: |
{chr(10).join(metric_lines)}

[Per-package and ten changed-class counters](Final-Coverage-Counters.csv) give exact numerators and denominators. The archive retains original `coverage.exec` under `full.exec`, `coverage.xml`, `coverage.csv`, report logs and the `html` report under `Final-Suite/JaCoCo`. The XML includes line and method branch details.

## Approval and parsing branch checks

| Method | Branches covered / total |
| --- | ---: |
{chr(10).join(partial)}

The branch counters are bytecode edge counts. Some alternatives depend on unusual invalid or missing typed plan inputs, adapter command shapes or provider failures.

{chr(10).join(scoped)}

The approval method retains unexercised combinations of existing revision, key equality and stale identifiers. The test suite explicitly covers preview/approval refusal, stale confirmation, time, light and the persisted-state guard. The controlled and live-provider ledgers describe which responses were actually observed. By design, live Gemini/KUMA calls, OS rendering differences and physical camera sample availability need evidence beyond the instruction counters.

The retained standalone JaCoCo JARs match Phase D. Agent SHA-256 `47e700ccb0fdb9e27c5241353f8161938f4e53c3561dd35e063c5fe88dc3349b`. CLI SHA-256 `8f748683833d4dc4d72cea5d6b43f49344687b831e0582c97bcb9b984e3de0a3`.
"""
(phase / "Final-Code-Coverage-Report.md").write_text(doc.replace("\\`", "`"), encoding="utf-8")
