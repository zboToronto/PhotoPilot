"""Build the public Phase E case ledgers from retained private receipts and reviewed observations."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("evidence", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
c2 = root.parent / "Phase-C2"
d = root.parent / "Phase-D"
evidence = args.evidence
m = json.loads((root / "Final-Candidate-Manifest.json").read_text(encoding="utf-8-sig"))
production = m["final_production"]
spec = m["phase_c1_frozen_spec"]


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def write(name, entries):
    with (root / name).open("w", newline="", encoding="utf-8") as file:
        out = csv.DictWriter(file, fieldnames=list(entries[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(entries)


def key_by(rows, key):
    return {row[key]: row for row in rows}


frozen = key_by(read(c2 / "Behavioral-Test-Results.csv"), "Test ID")
notes = {
    "BT-003": ("1–2", "Two readbacks retain the same Case-local Draft state and zero revisions, with no model or tool spans."),
    "BT-014": ("5–6", "The fractional 6000.5-pixel motion input returned an argument error and a targeted correction. No successful blur result or approved revision."),
    "BT-015": ("5–6", "ND stops and factor conflicted. The typed tool rejected the combined input, the preview requested one representation, and zero revisions remained."),
    "BT-016": ("3–4", "Scripted HTTP 503 during gear needs preserves the saved requirement, no reviewed profile, no pending draft and zero approved plans."),
    "BT-017": ("1–3", "Malformed requirement output is disclosed. The separate confirm cannot write a requirement without a valid draft."),
    "BT-018": ("5–6", "The scripted unregistered weather tool is refused before execution. There is no plan preview or saved revision."),
    "BT-019": ("5–6", "A scripted ranking outage falls back to clearly labeled deterministic owned-only results, preserving compatibility and stating unmet items."),
    "BT-023": ("5–7", "A correct EV tool result cannot authorize contradictory settings. Duplicate ISO is flagged and approval keeps zero revisions."),
    "BT-039": ("1–6", "Missing requirement, needs and preview blocks confirmation and approval at each step, with zero model or tool calls and zero saved revisions."),
    "BT-032-B": ("1–3", "Fresh process has zero prior approval or drafts. This is the isolated B control. The complete paired BT-032 oracle requires Case A."),
}
probes = {
    "BT-010": ("EnvironmentEvidenceTest", "c2Bt010UsesExactForecastAndSunFreshnessDates", "181-minute weather omitted, one-day solar evidence survived, no plan persisted."),
    "BT-028": ("GearMatchingTest", "c2Bt028RejectsExactOwnedRfLensAndAllowsSonyEControl", "Owned RF lens rejected for Sony E, compatible owned control offered, inventory unchanged."),
    "BT-034": ("ReviewHistoryCitationTest", "c2Bt034RejectsAnOlderShutterAsCurrentAndIgnoresNightHistory", "Related aviation retained, night excluded, only current 1/1000 s retained and no review saved."),
    "BT-040": ("GearImportWorkflowTest", "c2Bt040ChecksBothApprovalGatesWithExactSyntheticLabel", "Image approval and inventory confirmation were separate. Only sanitized bytes reached the fixture, one record saved only after acceptance."),
}
proxy = {
    "BT-007": "Typed EV/ND control through ExposureCliTest and F10WorkflowTest, with scripted model control.",
    "BT-009": "Confirmed typed EV operation and number; unrelated DoF refused in F10WorkflowTest.",
    "BT-012": "No dispatch for withheld custom CoC; authorized sensor convention and invalid inputs covered in F10WorkflowTest.",
    "BT-025": "F02WorkflowTest and DiscoveryHandoffTest verify feasibility, place lookup, and explicit handoff. No event-retrieval adapter is wired.",
    "BT-031": "Deterministic partial update, explicit replacement and stale/conflict rejection. Two signed Inputs replayed without the hosted Judge.",
    "BT-032": "Fresh-process B control completed. Exact live Case A remains unexecuted.",
    "BT-033": "StaleProfileConsistencyTest verifies shared-product refusal and re-reviewed replacement. Adapter presence label and adapter replacement reported separately.",
    "BT-037": "F10WorkflowTest verifies arrival correction and structured light gating. The 4480498 live success remains historical.",
}
attempts = []
for receipt in sorted((evidence / "local").rglob("attempt.tsv")):
    case, ordinal, physical, mode, _, start, stop, seconds, code = receipt.read_text().strip().split("\t")
    steps = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(receipt.parent.glob(".kuma/runs/*/submissions/step-*.json"))]
    spans = [span["name"] for step in steps for span in step.get("extensions", {}).get("trace_evidence", {}).get("spans", [])]
    decisive, review = notes.get(case, ("", "Awaiting independent frozen-oracle review."))
    outcome = "PASS" if case in notes and case != "BT-032-B" else "SUPPLEMENTAL_CONTROL" if case in notes else "ERROR"
    if code != "0" or not steps:
        outcome, review = "ERROR", "Execution failed or produced no retained Inputs; consult the raw receipt."
    if mode == "live":
        review = ("Unexpected provider error at a required step" if any(
            re.search(r"Gemini (?:service error|request timed out|rate limit|could not be reached)", str(step["output"]), re.I)
            for step in steps) else "Live attempt has no completed independent evidence review")
    attempts.append({"Execution ID": f"{case}/{ordinal}/{physical}", "Case": case,
                     "Logical invocation": ordinal, "Physical attempt": physical, "Channel": mode,
                     "Start UTC": start, "End UTC": stop, "Seconds": seconds, "Runner exit": code,
                     "Production": production, "Specification": spec,
                     "Model": m["model"]["agent_model"] if mode == "live" else "scripted loopback" if mode == "fixture" else "none",
                     "Retained Inputs": len(steps), "Observed model spans": sum(s.startswith("chat Gemini") for s in spans),
                     "Executed-tool spans": sum(s.startswith("execute_tool") for s in spans),
                     "Decisive steps": decisive, "Verdict": outcome, "Independent review": review,
                     "Private Evidence": receipt.parent.relative_to(evidence).as_posix()})

test_xml = evidence / "JUnit/qualified-probes/surefire-reports"
for case, (cls, method, note) in probes.items():
    report, = test_xml.glob(f"TEST-*.{cls}.xml")
    case_report, = [row for row in ET.parse(report).getroot().findall("testcase") if row.attrib["name"] == method]
    outcome = "FAIL" if case_report.find("failure") is not None else "ERROR" if case_report.find("error") is not None else (
        "SKIPPED" if case_report.find("skipped") is not None else "PASS")
    receipt = json.loads((test_xml.parent / "receipt.json").read_text(encoding="utf-8-sig"))
    attempts.append({"Execution ID": f"{case}/1/1", "Case": case, "Logical invocation": "1", "Physical attempt": "1",
                     "Channel": "component" if case in ("BT-010", "BT-028") else "product fixture",
                     "Start UTC": receipt["start_utc"], "End UTC": receipt["finish_utc"], "Seconds": case_report.attrib["time"],
                     "Runner exit": receipt["exit"], "Production": production, "Specification": spec, "Model": "none / fixture",
                     "Retained Inputs": "", "Observed model spans": "", "Executed-tool spans": "",
                     "Decisive steps": method, "Verdict": outcome, "Independent review": note,
                     "Private Evidence": report.relative_to(evidence).as_posix()})
controlled_notes = {
    "02": ("1–4", "Signed clarification prefix", "Stale save refused, prior draft retained and no requirement confirmed, using the two original stale model replies."),
    "04-retry": ("1–4", "Signed clarification prefix", "Archived stale reply did not authorize confirmation. Status retained the editable draft and zero revisions."),
    "BT-007": ("5–6", "Archived model transport", "Invalid units refused. Corrected EXPOSURE_ND produced EV100 12.965784 and 0.064 seconds, with zero plan revisions."),
    "BT-031": ("2–5", "Archived model transport", "Topic and no lens changes retained. Final date, time, duration and camera count populated. Optional location remained unknown and separate confirmation succeeded."),
    "BT-033": ("5–9", "Archived model transport", "Reconfirmed two-body requirement. Matching and generation refused the stale profile. Status showed a stored reviewed profile and zero approved revisions."),
    "BT-037": ("5–8", "Archived model transport", "App built a valid owned plan within 08:00–08:45 with unverified light. Preapproval readback had zero revisions. Explicit approval saved exactly one.")
}
controlled = []
for case, (decisive, route, review) in controlled_notes.items():
    folder = evidence / "Controlled-Replays" / case
    receipt = folder / "attempt.tsv"
    fields = receipt.read_text().strip().split("\t")
    _, start, stop, *timing, code = fields
    steps = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob(".kuma/runs/*/submissions/step-*.json"))]
    spans = [span["name"] for step in steps for span in step.get("extensions", {}).get("trace_evidence", {}).get("spans", [])]
    verdict = "PASS" if steps and code == "0" else "ERROR"
    controlled.append({"Scenario": case, "Route": route, "Production": production, "Specification": spec,
                       "Scope verdict": verdict, "Retained Inputs": len(steps),
                       "Archived model replies delivered": sum(span.startswith("chat Gemini") for span in spans),
                       "Decisive steps": decisive, "Observed outcome": review,
                       "Live or hosted verdict": "NOT_EXECUTED", "Evidence": folder.relative_to(evidence).as_posix()})
    attempts.append({"Execution ID": f"controlled/{case}/1", "Case": case, "Logical invocation": "controlled",
                     "Physical attempt": "1", "Channel": route, "Start UTC": start, "End UTC": stop,
                     "Seconds": timing[0] if timing else "", "Runner exit": code, "Production": production,
                     "Specification": spec, "Model": "archived replay (zero real model invocations)",
                     "Retained Inputs": len(steps), "Observed model spans": sum(span.startswith("chat Gemini") for span in spans),
                     "Executed-tool spans": sum(span.startswith("execute_tool") for span in spans),
                     "Decisive steps": decisive, "Verdict": "SUPPLEMENTAL_CONTROL" if verdict == "PASS" else "ERROR",
                     "Independent review": review, "Private Evidence": folder.relative_to(evidence).as_posix()})
write("Final-Controlled-Replay-Results.csv", controlled)

attempts.sort(key=lambda row: row["Execution ID"])
write("Final-Execution-Attempts.csv", attempts)

cases = []
for case, row in frozen.items():
    observed = [attempt for attempt in attempts if attempt["Case"] == case and attempt["Logical invocation"] != "controlled"]
    verdicts = {attempt["Verdict"] for attempt in observed}
    status = next((v for v in ("FAIL", "PASS", "ERROR", "SKIPPED") if v in verdicts), "NOT_EXECUTED")
    reason = ("Exact event retrieval seam unavailable; bounded product checks are adjacent." if case == "BT-025"
              else "No final live invocation: external replay blocked before launch by automatic approval review."
              if status == "NOT_EXECUTED" else "")
    cases.append({"Case": case, "BR": row["BR"], "Title": row["Title"], "Channel": row["Frozen Channel"],
                  "C2 Verdict": row["Result"], "C2 Failure IDs": row["Failure IDs"],
                  "Final Verdict": status, "Planned main invocations": row["Planned Main Invocations"],
                  "Final logical invocations": len({x["Logical invocation"] for x in observed}),
                  "Final physical attempts": len(observed), "Final production": production,
                  "Actual review": " | ".join(x["Independent review"] for x in observed),
                  "Related Phase E evidence": " ".join(filter(None, (proxy.get(case), controlled_notes.get(case, ("", "", ""))[2]))),
                  "Final Private Evidence": "; ".join(x["Private Evidence"] for x in attempts if x["Case"] == case),
                  "Unexecuted reason": reason})
write("Final-Behavioral-Test-Results.csv", cases)
requirements = []
for req in sorted({row["BR"] for row in cases}):
    group = [row for row in cases if row["BR"] == req]
    count = Counter(row["Final Verdict"] for row in group)
    graded = count["PASS"] + count["FAIL"]
    requirements.append({"BR": req, "Unique frozen cases": len(group),
                         **{key: count[key] for key in ("PASS", "FAIL", "ERROR", "SKIPPED", "NOT_EXECUTED")},
                         "Valid verdict coverage": f"{graded}/{len(group)}",
                         "Pass among graded": f"{count['PASS']}/{graded}" if graded else "N/A",
                         "Local assessment scope": "Complete frozen cases" if graded == len(group) else "Partial case coverage"})
write("Final-Requirement-Level-Results.csv", requirements)

d_results = key_by(read(d / "Official-KUMA-Retest-Results.csv"), "baseline_slot")
hosted = []
for row in read(c2 / "Official-KUMA-Results.csv"):
    if not row["Judge Status"]:
        continue
    slot = row["Slot"]
    prior = d_results.get(slot, {})
    hosted.append({"Original slot": slot, "Original Case ID": row["Case ID"], "Original Run": row["Run ID"],
                   "Original production": m["phase_b2_production"], "Original Judge": row["Judge Status"],
                   "C2 independent": row["Independent Verdict"], "Original signed Inputs": row["Generated Inputs"],
                   "Original strategy group": row["Strategy Group"], "Original group version": row["Group Version"],
                   "Original generated strategy": row["Generated Strategy ID"],
                   "Phase D Judge (historical)": prior.get("retest_judge", ""),
                   "Final Production": production, "Intended Agent model": m["model"]["agent_model"],
                   "Intended KUMA SDK": m["planned_hosted_sdk"], "Final Run ID": "", "Final Judge": "",
                   "Final Independent Hosted Verdict": "NOT_EXECUTED", "New Step Correspondence": "",
                   "Original Evidence": row["Evidence Directory"],
                   "Offline supplemental evidence": f"Controlled-Replays/{slot}" if slot in ("02", "04-retry") else "",
                   "Unexecuted reason": "Automatic approval review blocked external replay before launch."})
assert len(hosted) == 10
write("Final-Official-KUMA-Results.csv", hosted)

lookup = key_by(cases, "Case")
trace = read(d / "Requirements-Test-Traceability.csv")
fixes = key_by(read(d / "Improvement-Register.csv"), "failure")
related_fixes = {"BT-007": "C2-F01", "BT-031": "C2-F04", "BT-033": "C2-F04", "BT-039": "C2-F06"}
for row in trace:
    case = lookup.get(row["Behavioral Test ID"])
    feature = row["Feature ID"]
    defect = (case["C2 Failure IDs"] or related_fixes.get(case["Case"], "")) if case else ""
    inferred = "Deterministic coverage only" if feature != "Extension" else "Product-side controlled only"
    row.update({"Phase E test source": row["Future Evidence Reference"] if not case else (
                    probes[case["Case"]][0] if case["Case"] in probes else case["Channel"]),
                "Final production": production,
                "Final Phase E result": case["Final Verdict"] if case else "SEE DETERMINISTIC CLASS LEDGER",
                "Final verification scope": case["Channel"] if case else inferred,
                "Final Phase E evidence": "Final-Deterministic-Cases.csv" if not case else (
                    case["Final Private Evidence"] or f"Final-Behavioral-Test-Results.csv [{case['Case']}]"),
                "Final caveat": case["Unexecuted reason"] if case else row["Coverage Boundary"],
                "Phase E fix commits": fixes.get(defect, {}).get("fix_commits", "")})
assert len(trace) == 119
for title, production_class, operation, tests, boundary in (
    ("User workspaces and storage isolation", "ProfileManager; StorageScope", "create/select/load",
     "ProfileGuiTest; ProfileCliTest; ProfileReselectCliTest", "Per-profile storage and live context isolation."),
    ("Localization", "LocalizationService; LanguageAwareLLMClient", "useLanguage/translate",
     "LocalizationTest; TranslationResourcesTest; LocalizationGuiTest; LocalizedCliTest", "English and Simplified Chinese with fixture-backed model language policy."),
    ("Shutter count", "ExifToolAdapter; ShutterCommands", "inspect/process",
     "ExifToolIntegrationTest; ExifToolProcessTest; ShutterCliTest; ShutterCountGuiTest", "Windows resource and controlled file workflows; separate authorized real-camera samples."),
    ("Progress and cancellation", "OperationContext; OperationProgressView", "progress/cancel",
     "ExecutionFeedbackGuiTest; CliProgressTest", "Application processing and cancellation feedback; controlled operations."),
    ("Appearance preferences", "ThemeManager; ThemeBackdrop", "preview/save/show",
     "AppearanceGuiTest; BackdropGuiTest; WindowFrameGuiTest", "Windows JavaFX runtime. Custom-hue frame synchronization is test-only."),
):
    extra = dict.fromkeys(trace[0], "")
    extra.update({"Feature ID": "Extension", "Feature Name": title, "Use Case ID": "N/A",
                  "Production Component": production_class, "Operation": operation, "Test Category": "Existing JUnit",
                  "Evaluation Method": "Product-side deterministic or controlled", "KUMA Testability": "OUTSIDE_ADAPTER",
                  "Coverage Boundary": boundary, "Phase E test source": tests, "Final production": production,
                  "Final Phase E result": "SEE DETERMINISTIC CLASS LEDGER", "Final verification scope": "Product-side only",
                  "Phase E fix commits": "d3e7b15 (test only)" if title == "Appearance preferences" else "",
                  "Final Phase E evidence": "Final-Deterministic-Cases.csv", "Final caveat": boundary})
    trace.append(extra)
write("Final-Requirements-Test-Traceability.csv", trace)
print("Authored:", dict(Counter(row["Final Verdict"] for row in cases)))
print("Attempts:", dict(Counter(row["Channel"] for row in attempts)))
