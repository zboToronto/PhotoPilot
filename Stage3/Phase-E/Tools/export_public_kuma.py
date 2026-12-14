"""Export reproducible, redacted excerpts of the ten original signed Case/report pairs."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("raw", type=Path)
args = parser.parse_args()
phase = Path(__file__).resolve().parents[1]
original = phase.parent / "Phase-C2"
sensitive = re.compile(
    r"https?://|[A-Z]:[/\\]|/(?:home|mnt|Users)/|[A-Z0-9_.+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"
    r"|\b(?:api[_ -]?key|password|access token|bearer|secret key|phone number|street address)\b"
    r"|AIza[0-9A-Za-z_-]{20,}|[A-Z0-9_-]{45,}", re.I)


def redact(text):
    return "\n".join("[line withheld in public excerpt]" if sensitive.search(line) else line
                     for line in text.split("\n"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


items = []
with (original / "Official-KUMA-Results.csv").open(newline="", encoding="utf-8") as stream:
    for row in csv.DictReader(stream):
        if not row["Judge Status"]:
            continue
        directory = args.raw / row["Evidence Directory"]
        run = row["Run ID"]
        case_file = directory / f"{run}-case.json"
        report_file = directory / f"{run}.json"
        if not report_file.is_file():
            report_file = directory / ".kuma/reports" / f"{run}.json"
        case = load(case_file)["case"]
        raw_report = load(report_file)
        report = raw_report.get("report", raw_report)
        assert (case["case_id"], report["run_id"], report["status"]) == (row["Case ID"], run, row["Judge Status"])
        response_dir = directory / ".kuma/runs" / run / "submissions"
        responses = {step["input_id"]: step for step in map(load, sorted(response_dir.glob("step-*.json")))}
        excerpts = []
        for ordinal, step in enumerate(case["steps"], start=1):
            key = step["step_id"]
            response = responses.get(key) or responses.get(f"step-{ordinal}")
            rendered = redact(str(response["output"])) if response else None
            trace = (response or {}).get("extensions", {}).get("trace_evidence", {})
            spans = trace.get("spans", [])
            # Capture quality belongs to the submission envelope. The extension holds span details.
            capture = response["capture_status"]["traces"]
            assert capture["status"] in {"complete", "partial"}
            assert trace["run_id"] == run and trace["case_id"] == case["case_id"] and trace["input_id"] == key
            excerpts.append({"ordinal": ordinal, "step_id": key, "input_excerpt": redact(step["prompt"]),
                             "app_response_excerpt": rendered[:3800] if rendered else rendered,
                             "response_truncated": bool(rendered and len(rendered) > 3800),
                             "trace_status": capture["status"],
                             "observed_model_spans": sum(s["name"].startswith("chat Gemini") for s in spans),
                             "observed_executed_tool_spans": sum(s["name"].startswith("execute_tool") for s in spans)})
        items.append({"slot": row["Slot"], "case_id": row["Case ID"], "run_id": run,
                      "original_case_sha256": digest(case_file), "original_report_sha256": digest(report_file),
                      "title": redact(row["Title"]), "strategy_group": row["Strategy Group"],
                      "strategy_group_version": row["Group Version"], "signed_input_count": len(excerpts),
                      "original_judge_status": report["status"], "original_judge_confidence": report["confidence"],
                      "original_judge_findings_excerpt": redact(row["Judge Findings"]),
                      "original_judge_evidence_gaps_excerpt": redact(row["Judge Evidence Gaps"]),
                      "independent_c2_verdict": row["Independent Verdict"], "steps": excerpts})
assert len(items) == 10
assert sum(len(row["steps"]) for row in items) == 98
assert sum(step["trace_status"] == "complete" for row in items for step in row["steps"]) == 87
result = {"scope": "Derived, redacted excerpts for the ten original C2 hosted pairs. Judge status is copied verbatim.",
          "limitations": "This export omits signing material, account, provider metadata and traces. It cannot be used as a signed replay artifact.",
          "production": "ba6a64ae54a1f1da2f29f4c897a33ad47f900118",
          "results": items}
(phase / "Public-Original-KUMA-Excerpts.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
