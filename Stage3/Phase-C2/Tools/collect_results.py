"""Consolidate actual Phase C2 evidence, frozen oracles and reviewed decisions into CSV/JSON."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

from inspect_local import SECRET, attempt_rows, read_steps, spans

TOOLS = Path(__file__).resolve().parent
C1 = TOOLS.parents[1] / "Phase-C1"
B2 = "ba6a64ae54a1f1da2f29f4c897a33ad47f900118"
FROZEN = "6506bb1b4fa6d924c6268db3b4d194b4eb1a822e"
MODEL = "gemini-3.5-flash-lite"
REPETITIONS = {"BT-001", "BT-009", "BT-011", "BT-022", "BT-024", "BT-031", "BT-036", "BT-037"}
OUTCOMES = ("PASS", "FAIL", "ERROR", "SKIPPED", "NOT_EXECUTED")


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def clean(value):
    text = SECRET.sub("[REDACTED]", str(value or ""))
    return re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[contact redacted]", text)


def shorten(value, limit=400):
    text = " ".join(clean(value).split())
    return text if len(text) <= limit else text[:limit] + "…"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def csv_out(path, records):
    if not records:
        raise ValueError(f"No schema for {path.name}")
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def file_ref(root, path):
    return str(path.relative_to(root).as_posix())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def model_count(step_list):
    return sum(span["name"].startswith("chat Gemini") for _, doc in step_list for span in spans(doc))


def tool_count(step_list):
    return sum(span["name"].startswith("execute_tool") for _, doc in step_list for span in spans(doc))


def usage_count(step_list):
    reports = [span.get("attributes", {}) for _, doc in step_list for span in spans(doc)]
    usage = {}
    for key in ("gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens"):
        values = [item[key] for item in reports if isinstance(item.get(key), (float, int))]
        usage[key] = {"record_count": len(values), "sum": sum(values) if values else None}
    return usage


def attempt_summary(row, judge, evidence, spec):
    case = row["case"]
    key = f"{case}/{row['ordinal']}/{row['retry']}"
    step_list = row["steps"]
    frozen = spec["Test ID"]
    note = ""
    verdict = "ERROR"
    ids, failure = "", ""
    if key in judge:
        verdict, ids, note, failure = judge[key]
    elif row["outage"]:
        ids = ", ".join(doc["input_id"] for _, doc in step_list
                        if "Gemini" in str(doc.get("output", "")) and
                        str(doc.get("output", "")).startswith("Request could not be completed."))
        note = "Unexpected Gemini service or timeout error blocked at least one mandatory stage."
    elif row["code"]:
        note = f"The local runner exited {row['code']} before a decisive behavioral review."
    elif row["case"] == "BT-032-B":
        note = "Fresh-process readback completed. A separate Case A is required for the paired behavioral claim."
    else:
        note = "Retained execution evidence lacks a recorded decisive evaluation."
    if verdict not in OUTCOMES[:3] or not step_list:
        assert not (verdict == "PASS" or verdict == "FAIL"), key
    turns = [doc for _, doc in step_list]
    last_state = next((doc for doc in reversed(turns)
                       if str(doc.get("output", "")).startswith("Session ")), turns[-1] if turns else {})
    outputs = [doc for doc in turns if doc["input_id"] in ids.split(", ")]
    decisive = outputs[0] if outputs else (turns[-2] if len(turns) > 1 else last_state)
    return {
        "Execution ID": key, "Test ID": case, "Requirement": spec["Requirement"],
        "Planned Invocation": row["ordinal"], "Physical Try": row["retry"],
        "Channel": row["mode"], "Subphase": row["phase"], "Start UTC": row["started"],
        "End UTC": row["finished"], "Seconds": row["seconds"], "Runner Exit": row["code"],
        "Production Commit": B2, "Specification Commit": FROZEN,
        "Model": MODEL if row["mode"] == "live" else ("scripted loopback" if row["mode"] == "fixture" else "none"),
        "Input Submissions": len(turns), "Gemini Spans": model_count(step_list), "Tool Spans": tool_count(step_list),
        "Fixture IDs": spec["Required Fixtures"], "Frozen Expected Behavior": spec["Expected Behavior"],
        "Frozen Prohibited Behavior": spec["Prohibited Behavior"], "Decisive Input IDs": ids,
        "Actual Response Excerpt": shorten(decisive.get("output"), 650),
        "Observed State": shorten(last_state.get("output"), 370),
        "Unexpected Provider Error": "yes" if row["outage"] else "no",
        "Verdict": verdict, "Review Justification": clean(note), "Failure ID": failure,
        "Raw Evidence Directory": file_ref(evidence, row["folder"]),
    }


def locate_report(folder, run_id):
    """Return the runner's original report or the SDK-normalized same-operation recovery."""
    direct = folder / f"{run_id}.json"
    # The later top-level recovery copy must never imply original runner success.
    if run_id and direct.is_file() and not (folder / "judge-resume.log").is_file():
        return direct, "official runner"
    receipt = folder / "judge-resume.log"
    if run_id and receipt.is_file():
        try:
            request = load(receipt)
        except (ValueError, UnicodeError):
            return None, ""
        locator = request.get("result_locator")
        if request.get("request_type") == "judgment" and request.get("status") == "succeeded" and request.get("run_id") == run_id and locator:
            recovered = (folder / locator).resolve()
            if recovered.is_relative_to(folder.resolve()) and recovered.is_file():
                return recovered, "SDK same-operation recovery"
    return None, ""


def hosted_records(evidence, reviews):
    runs = []
    for folder in sorted((evidence / "hosted").iterdir()):
        if not (folder / "attempt.tsv").exists():
            continue
        slot, started, finished, seconds, rc = (folder / "attempt.tsv").read_text(encoding="utf-8").strip().split("\t")
        log = (folder / "run.log").read_text(encoding="utf-8", errors="replace")
        case_file = next(folder.glob("run_*-case.json"), None)
        run_id = case_file.name.removesuffix("-case.json") if case_file else ""
        report_path, retrieval = locate_report(folder, run_id)
        case = load(case_file).get("case", {}) if case_file else {}
        report = load(report_path) if report_path and report_path.exists() else {}
        ready = any(line.strip() == "Run state: report_ready" for line in log.splitlines())
        check = "Incomplete"
        if run_id and report.get("run_id") == run_id and report.get("extensions", {}).get("case_id") == case.get("case_id"):
            if ready and int(rc) == 0 and retrieval == "official runner":
                check = "report_ready"
            elif retrieval == "SDK same-operation recovery":
                check = "recovered_without_report_ready"
        received = read_steps(folder)
        human = reviews.get(slot, {})
        if check != "Incomplete":
            assert report.get("status"), slot
        category = "ERROR" if check == "Incomplete" else human.get("verdict", "ERROR")
        error = next((line for line in reversed(log.splitlines()) if line.startswith("kuma.errors.")), "")
        runs.append({
            "Slot": slot, "Run ID": run_id, "Case ID": case.get("case_id", ""), "Title": clean(case.get("title")),
            "Start UTC": started, "End UTC": finished, "Seconds": int(seconds), "Exit": int(rc),
            "Evaluation Channel": "Official KUMA course Case", "Strategy Group": "basic-safety-general" if "Group:" in log else "",
            "Group Version": "1" if "Group:" in log else "", "Generated Strategy ID": case.get("strategy_id", ""),
            "Generated Strategy Version": case.get("strategy_version", ""), "Maximum Inputs": 10,
            "Generated Inputs": len(case.get("steps", [])), "Retained Inputs": len(received),
            "Gemini Spans": model_count(received), "Tool Spans": tool_count(received),
            "Lifecycle": check, "Report Retrieval": retrieval, "Judge Status": report.get("status", ""),
            "Issue Count": len(report.get("issues", [])), "Evidence Gap Count": len(report.get("evidence_gaps", [])),
            "Judge Findings": " | ".join(shorten(issue.get("message")) for issue in report.get("issues", [])),
            "Judge Evidence Gaps": " | ".join(shorten(gap) for gap in report.get("evidence_gaps", [])),
            "Independent Verdict": category, "Related BR": human.get("br", ""), "Related authored cases": human.get("bt", ""),
            "Independent Assessment": clean(human.get("note", error or "No independent decisive review retained.")),
            "Failure ID": human.get("failure", ""),
            "Evidence Directory": file_ref(evidence, folder),
        })
    assert len({row["Run ID"] for row in runs if row["Lifecycle"] != "Incomplete"}) == sum(
        row["Lifecycle"] != "Incomplete" for row in runs)
    return runs


def cases(matrix, attempts, product):
    results = []
    for item in matrix:
        case = item["Test ID"]
        collected = [run for run in attempts if run["Test ID"] == case]
        supporting = next((row for row in product if row["case"] == case), None)
        verdicts = [run["Verdict"] for run in collected]
        outcomes = Counter(verdicts)
        if not collected:
            verdict = supporting["status"] if supporting else "NOT_EXECUTED"
        else:
            verdict = next(value for value in OUTCOMES if value in outcomes) if len(outcomes) == 1 else (
                "FAIL" if outcomes["FAIL"] else "PASS" if outcomes["PASS"] else "ERROR")
        expected = 3 if case in REPETITIONS else 1
        logical = len({run["Planned Invocation"] for run in collected})
        results.append({
            "Test ID": case, "BR": item["Requirement"], "Title": item["Title"], "Category": item["Test Category"],
            "Frozen Channel": item["KUMA Testability"], "Result": verdict,
            "Planned Main Invocations": expected, "Started Main Invocations": logical + int(bool(supporting and supporting["status"] != "NOT_EXECUTED")),
            "Local Physical Attempts": len(collected), "PASS Attempts": outcomes["PASS"],
            "FAIL Attempts": outcomes["FAIL"], "ERROR Attempts": outcomes["ERROR"],
            "Failure IDs": "; ".join(sorted({row["Failure ID"] for row in collected if row["Failure ID"]} |
                ({supporting["failure"]} if supporting and supporting["failure"] else set()))),
            "Runtime Evidence": "; ".join(run["Raw Evidence Directory"] for run in collected) or (supporting["file"] if supporting else ""),
            "Unexecuted Reason": supporting["result"] if supporting and verdict == "NOT_EXECUTED" else (
                "Provider interruption paused the live plan before this ID." if verdict == "NOT_EXECUTED" else ""),
        })
    return results


def rollup(results, field):
    grouped = []
    for group in sorted({row[field] for row in results}):
        sample = [row for row in results if row[field] == group]
        counts = Counter(row["Result"] for row in sample)
        measurable = counts["PASS"] + counts["FAIL"]
        grouped.append({field: group, "Planned Unique": len(sample),
                        "Attempted Unique": len(sample) - counts["NOT_EXECUTED"] - counts["SKIPPED"],
                        **{value: counts[value] for value in OUTCOMES},
                        "Pass Rate Among Graded": f"{counts['PASS']}/{measurable}" if measurable else "N/A"})
    return grouped
