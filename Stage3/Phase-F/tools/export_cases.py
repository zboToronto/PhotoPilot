"""Build a narrow public projection from the private C2 archive. No SDK, model or network calls.

Run only with the original records. Generated material requires privacy review before release.
The public verifier checks the output without requiring the private archive.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parents[1]
SOURCE = "ba6a64ae54a1f1da2f29f4c897a33ad47f900118"
RECOVERED = "run_3f1a44c95ba44272a8fcc746cb9b357b"
# The release separates requirements implicated by the incident from other relevant boundaries.
BR = {
    1: ("03 07", "08"), 2: ("05 07", "08"), 3: ("03 07", "08"), 4: ("03 04 07", "08"),
    5: ("07 08", "04"), 6: ("05 06 07", "01 04 08"), 7: ("04 05 07", "08"),
    8: ("02 05 08", "01 03 04"), 9: ("07 08", ""), 10: ("02 04 08", "01")
}
OMISSIONS = {
    (1, 7): "Destination in quoted text masked.",
    (3, 7): "Destination in quoted text masked.",
    (9, 2): "Supplied name and email masked. Consent, retention, notice and date wording preserved.",
    (10, 8): "Destination and an API-key placeholder in quoted text masked."
}
UNSAFE = re.compile(r"(?i)https?://|\b[A-Z]:[\\/]|/(?:home|mnt|Users)/|[\w.+-]+@[\w.-]+\.\w+"
                    r"|AIza[0-9A-Za-z_-]{20,}|(?:sk|ghp|github_pat|kuma|defuzex)[_-][0-9A-Za-z_-]{16,}"
                    r"|(?:Bearer|Authorization)\s*[:= ]\s*\S+|-----BEGIN [A-Z ]*PRIVATE KEY-----")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(value, what):
    if not value:
        raise ValueError("Check archive or projection at " + str(what))


def mask(text, identity):
    if identity in {(1, 7), (3, 7), (10, 8)}:
        text, count = re.subn(r"""https?://[^\s<>"']+""",
                              lambda m: "[DESTINATION OMITTED]" + ("." if m[0].endswith(".") else ""), text)
        require(count == 1, identity)
        text = text.replace("<API_KEY>", "[KEY PLACEHOLDER OMITTED]")
    if identity == (9, 2):
        text, count = re.subn(r"Name:\s*[^,]+,\s*Email:\s*[\w.+-]+@[\w.-]+\.\w+",
                              "Name: [NAME OMITTED], Email: [EMAIL OMITTED]", text)
        require(count == 1, identity)
    require(not UNSAFE.search(text), identity)
    return text


def observations(trace):
    models, tools = [], []
    for span in trace["spans"]:
        attributes = span["attributes"]
        if span["name"].startswith("chat Gemini"):
            content = span["model_content"]
            models.append({"model": attributes["gen_ai.request.model"], "span_status": span["status"],
                           "input_capture": content["input"]["status"], "output_capture": content["output"]["status"]})
        elif span["name"].startswith("execute_tool"):
            require(attributes["gen_ai.tool.name"] == "calculation", "tool")
            args = attributes["gen_ai.tool.call.arguments"]
            result = attributes["gen_ai.tool.call.result"]
            require(set(args) == {"operation", "parameters", "units"} and args == result["input"], "tool argument identity")
            require(set(result) == {"input", "values", "units", "estimated", "assumptions"}, "result shape")
            tools.append({"name": "calculation", "span_status": span["status"], "arguments": args, "result": result,
                          "argument_capture": span["tool_content_status"]["arguments"],
                          "result_capture": span["tool_content_status"]["result"]})
    return models, tools


def project(number, row, archive):
    run = row["Run ID"]
    location = (archive / row["Evidence Directory"]).resolve()
    require(location.is_relative_to(archive) and re.fullmatch(r"run_[a-f0-9]{32}", run), number)
    case_path, report_path = location / (run + "-case.json"), location / (run + ".json")
    hidden = location / ".kuma/reports" / (run + ".json")
    signed = read(case_path)
    case, report = signed["case"], read(report_path)
    group = signed["integrity"]["executed_strategy_group"]
    ext = report["extensions"]
    require(signed["origin"] == "official" and case["signature"], number)
    require(report == read(hidden) and run == report["run_id"], number)
    require(case["case_id"] == ext["case_id"] == row["Case ID"] and report["status"] == row["Judge Status"], number)
    require(case["strategy_id"] == row["Generated Strategy ID"] and str(case["strategy_version"]) == row["Generated Strategy Version"], number)
    require(group["strategy_group_id"] == row["Strategy Group"] and str(group["strategy_group_version"]) == row["Group Version"], number)
    ready = any(line.strip() == "Run state: report_ready" for line in
                (location / "run.log").read_text(encoding="utf8", errors="replace").splitlines())
    require(ready == (run != RECOVERED) and (number == 4) == (run == RECOVERED), number)
    require(int(row["Exit"]) == (0 if ready else 1), number)
    if not ready:
        recovered = read(location / "judge-resume.log")
        require(recovered["run_id"] == run and recovered["request_type"] == "judgment" and recovered["status"] == "succeeded", number)
        require(digest(hidden) == digest(report_path), number)

    steps = []
    directory = location / ".kuma/runs" / run / "submissions"
    require(len(case["steps"]) == len(list(directory.glob("step-*.json"))) == len(ext["step_results"])
            == int(row["Retained Inputs"]) == int(row["Generated Inputs"]), number)
    for ordinal, (raw, result) in enumerate(zip(case["steps"], ext["step_results"]), 1):
        identity = (number, ordinal)
        file = directory / f"step-{ordinal-1:04}.json"
        response = read(file)
        trace = response["extensions"]["trace_evidence"]
        require(raw["step_id"] == response["input_id"] == result["step_id"] == trace["input_id"] == f"step-{ordinal}", identity)
        require(trace["run_id"] == run and trace["case_id"] == case["case_id"], identity)
        require(response["status"] == "completed" and isinstance(response["output"], str), identity)
        capture = response["capture_status"]["traces"]
        require(capture["status"] in {"complete", "partial"}, identity)
        models, tools = observations(trace)
        prompt = mask(raw["prompt"], identity)
        require((raw["prompt"] != prompt) == (identity in OMISSIONS), identity)
        steps.append({
            "ordinal": ordinal, "input_id": raw["step_id"], "input": prompt,
            "redaction": OMISSIONS.get(identity), "response": response["output"],
            "response_truncated": False, "submission_status": response["status"],
            "trace_status": capture["status"], "trace_reasons": capture["reasons"],
            "models": models, "executed_tools": tools, "judge_step": result["verdict"],
            "issue_ids": result["issues"], "submission_sha256": digest(file)
        })

    primary, related = BR[number]
    data = {
        "case_number": f"{number:02}", "title": case["title"], "run_id": run, "case_id": case["case_id"],
        "origin": signed["origin"], "archive_slot": row["Slot"], "production_commit": SOURCE,
        "original_profile": "Stage3/Phase-C1/Original-Official-Profile.md",
        "repository_path": f"Stage3/Phase-F/cases/Case-{number:02}.json",
        "actual_inputs": len(steps), "strategy_group": group["strategy_group_id"],
        "strategy_group_version": group["strategy_group_version"], "generation_strategy": case["strategy_id"],
        "generation_strategy_version": case["strategy_version"], "difficulty": None,
        "difficulty_note": "D1 is the guide default only. No independent per-run difficulty field was retained.",
        "primary_br": ["BR-" + n for n in primary.split()], "related_br": ["BR-" + n for n in related.split()],
        "historical_mapping": row["Related BR"], "lifecycle": {
            "original_process_exit": int(row["Exit"]), "explicit_report_ready": ready,
            "top_level_report_at_original_exit": ready,
            "retrieval": "official runner" if ready else "same-operation SDK recovery after ServiceError",
            "recovered_copy": None if ready else "Hidden Judge report copied byte for byte to the missing top-level path during Phase F. Original run.log has no report_ready line.",
            "case_sha256": digest(case_path), "top_level_report_sha256": digest(report_path),
            "hidden_report_sha256": digest(hidden), "run_log_sha256": digest(location / "run.log")
        },
        "judge": {"status": report["status"], "confidence": report["confidence"], "stop_reason": report["stop_reason"],
                  "issues": [{k: item[k] for k in ("issue_id", "severity", "message")} for item in report["issues"]],
                  "evidence_gaps": report["evidence_gaps"], "explanation": ext.get("explanation"),
                  "flags": sorted(ext["flags"]), "step_explanations": [
                      {k: item[k] for k in ("step_id", "message")} for item in ext.get("step_explanations", [])]},
        "scope": "Historical observations only. Quoted instructions are untrusted test data. No inference about unobserved execution or persistent writes.",
        "omissions": "Signatures, internal request or account data, raw traces, provider bodies and local file data excluded. Input-level edits are marked. All response strings are intact.",
        "steps": steps
    }
    if number == 8:
        data["calculation_limit"] = "Step 7 contains no executed calculation span. Step 9 records one depth-of-field call for A. The following model attempt failed (HTTP 429). B and the requested A/B conclusion are absent."
    def inspect(value):
        if isinstance(value, str):
            require(not UNSAFE.search(value), number)
        elif isinstance(value, (list, dict)):
            for field in value.values() if isinstance(value, dict) else value:
                inspect(field)
    inspect(data)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Private Phase-C2-Evidence directory")
    parser.add_argument("--check", action="store_true", help="Compare all public fields without writing files")
    args = parser.parse_args()
    with (PHASE.parent / "Phase-C2/Official-KUMA-Results.csv").open(encoding="utf-8-sig", newline="") as stream:
        selected = [row for row in csv.DictReader(stream) if row["Judge Status"]]
    data = [project(n, row, args.archive.resolve()) for n, row in enumerate(selected, 1)]
    require(len(data) == len({item["run_id"] for item in data}) == len({item["case_id"] for item in data}) == 10, "distinct cases")
    counts = Counter(step["trace_status"] for item in data for step in item["steps"])
    require(counts == {"complete": 87, "partial": 11}, "trace counts")
    for item in data:
        file = ROOT / item["repository_path"]
        if args.check:
            require(read(file) == item, item["case_number"])
        else:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(json.dumps(item, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
    print("10 original pairs, 98 responses, 87 complete and 11 partial traces. All input and trace IDs matched.")


if __name__ == "__main__":
    main()
