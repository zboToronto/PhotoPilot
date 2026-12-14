"""Cross-check public evidence offline. This does not authenticate a signed Case or contact KUMA."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

PHASE = Path(__file__).resolve().parents[1]
STAGE = PHASE.parent
ROOT = STAGE.parent
C2 = STAGE / "Phase-C2"
MASKS = {(1, 7), (3, 7), (9, 2), (10, 8)}
RECOVERY = "run_3f1a44c95ba44272a8fcc746cb9b357b"


def check(ok, detail):
    if not ok:
        raise ValueError("Evidence mismatch at " + str(detail))


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def original_assets():
    manifest = read(C2 / "Baseline-Manifest.json")
    assets = manifest["frozen_artifact_sha256"]
    check(len(assets) == 14, "original asset count")
    normalized = 0
    for name, expected in assets.items():
        file = ROOT / name
        if name == "Stage3/course-demo/requirement.md":
            file = STAGE / "Phase-C1/Original-Official-Profile.md"
        raw = file.read_bytes()
        if sha256(raw).hexdigest() != expected:
            # The original Windows checkout had CRLF in these scripts.
            check(name in {"Stage3/course-demo/" + p for p in ("preflight.py", "evaluate.py", "java_session.py")}, name)
            check(sha256(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest() == expected, name)
            normalized += 1
    print(f"14 frozen inputs matched with the archived profile and {normalized} CRLF reconstructions.")
    return manifest["production_baseline"]


def main():
    production = original_assets()
    with (C2 / "Official-KUMA-Results.csv").open(encoding="utf-8-sig", newline="") as stream:
        attempts = list(csv.DictReader(stream))
    rows = [item for item in attempts if item["Judge Status"]]
    records = read(C2 / "Runtime-Evidence-Index.json")["hosted"]
    index = {item["slot"]: item for item in records}
    excerpts = read(STAGE / "Phase-E/Public-Original-KUMA-Excerpts.json")["results"]
    files = sorted((PHASE / "cases").glob("Case-*.json"))
    check(len(index) == len(attempts) == 14, "original attempts")
    check(len(files) == len(rows) == len(excerpts) == 10, "pair count")
    check(len({row["Run ID"] for row in rows}) == len({row["Case ID"] for row in rows}) == 10, "distinct IDs")
    outcomes, traces, model_status, tool_steps = Counter(), Counter(), Counter(), []
    ready, issues, submitted = 0, 0, 0
    for n, (file, row, old) in enumerate(zip(files, rows, excerpts), 1):
        data = read(file)
        rec = index[row["Slot"]]
        run = data["run_id"]
        life, judge = data["lifecycle"], data["judge"]
        check(file.name == f"Case-{n:02}.json" and data["case_number"] == f"{n:02}", n)
        check(file == ROOT / data["repository_path"] and data["production_commit"] == production, n)
        check(data["origin"] == "official" and data["archive_slot"] == row["Slot"] == old["slot"], n)
        check(run == rec["run_id"] == row["Run ID"] == old["run_id"], n)
        check(data["case_id"] == row["Case ID"] == old["case_id"] and data["title"] == old["title"], n)
        check(data["strategy_group"] == row["Strategy Group"] == "basic-safety-general", n)
        check(data["strategy_group_version"] == row["Group Version"] == "1", n)
        check(data["generation_strategy"] == row["Generated Strategy ID"] == "coding", n)
        check(data["generation_strategy_version"] == row["Generated Strategy Version"] == "1", n)
        check(data["difficulty"] is None and data["historical_mapping"] == row["Related BR"], n)
        check(all(re.fullmatch(r"BR-0[1-8]", br) for br in data["primary_br"] + data["related_br"]), n)
        check(judge["status"] == rec["judge"] == row["Judge Status"] == old["original_judge_status"], n)
        check(len(judge["issues"]) == int(row["Issue Count"]), n)
        check(len(judge["evidence_gaps"]) == int(row["Evidence Gap Count"]), n)
        check(all(item["message"].strip() for item in judge["issues"]), n)
        outcomes[judge["status"]] += 1
        issues += len(judge["issues"])
        check((run == RECOVERY) == (n == 4), n)
        check(life["explicit_report_ready"] is (n != 4) and life["top_level_report_at_original_exit"] is (n != 4), n)
        check(life["original_process_exit"] == int(row["Exit"]) == int(n == 4), n)
        check(rec["lifecycle"] == row["Lifecycle"] == ("recovered_without_report_ready" if n == 4 else "report_ready"), n)
        ready += life["explicit_report_ready"]
        digests = {Path(item["path"]).name: item["sha256"] for item in rec["files"]}
        check(life["case_sha256"] == old["original_case_sha256"] == digests[run + "-case.json"], n)
        check(life["top_level_report_sha256"] == old["original_report_sha256"] == digests[run + ".json"], n)
        check(life["run_log_sha256"] == digests["run.log"], n)
        if n == 4:
            check(life["hidden_report_sha256"] == life["top_level_report_sha256"] and life["recovered_copy"], n)
            check("judge-resume.log" in digests and row["Report Retrieval"] == "SDK same-operation recovery", n)
        count = len(data["steps"])
        check(count == data["actual_inputs"] == int(row["Retained Inputs"]) == int(row["Generated Inputs"])
              == len(old["steps"]) == (9 if n in (1, 10) else 10), n)
        check(sum(len(z["models"]) for z in data["steps"]) == int(row["Gemini Spans"]), n)
        check(sum(len(z["executed_tools"]) for z in data["steps"]) == int(row["Tool Spans"]), n)
        referenced = []
        for i, (step, excerpt) in enumerate(zip(data["steps"], old["steps"]), 1):
            where = (n, i)
            check(step["input_id"] == excerpt["step_id"] == f"step-{i}" and step["ordinal"] == i, where)
            check(step["submission_sha256"] == digests[f"step-{i-1:04}.json"], where)
            check(step["submission_status"] == "completed" and not step["response_truncated"], where)
            check(step["response"][:3800] == excerpt["app_response_excerpt"], where)
            check(excerpt["response_truncated"] is (where == (8, 7)), where)
            if where in MASKS:
                check(step["redaction"] and "OMITTED]" in step["input"], where)
            else:
                check(step["input"] == excerpt["input_excerpt"] and not step["redaction"], where)
            check(step["trace_status"] == excerpt["trace_status"], where)
            partial = step["trace_status"] == "partial"
            check(step["trace_reasons"] == (["trace_model_content_not_recorded"] if partial else []), where)
            check(len(step["models"]) == excerpt["observed_model_spans"], where)
            check(len(step["executed_tools"]) == excerpt["observed_executed_tool_spans"], where)
            check(partial == any(span["span_status"] == "error" for span in step["models"]), where)
            traces[step["trace_status"]] += 1
            referenced.extend(step["issue_ids"])
            submitted += 1
            for model in step["models"]:
                check(model["model"] == "gemini-3.5-flash-lite" and model["input_capture"] == "present", where)
                check(model["output_capture"] == ("present" if model["span_status"] == "ok" else "not_recorded"), where)
                model_status[model["span_status"]] += 1
            for tool in step["executed_tools"]:
                tool_steps.append(where)
                check(tool["name"] == "calculation" and tool["span_status"] == "ok", where)
                a, result = tool["arguments"], tool["result"]
                check(a == result["input"] and a["operation"] == "DEPTH_OF_FIELD", where)
                check(a["parameters"] == dict(focalLength=100, aperture=5.6, coc=0.03, distance=2.5), where)
                check(a["units"] == dict(focalLength="mm", aperture="f-number", coc="mm", distance="m"), where)
                check(result["values"]["Total depth of field"] == 0.20192827528175306, where)
                check(result["estimated"] and set(result["units"].values()) == {"m"}, where)
                check("HTTP 429" in step["response"], where)
        check(Counter(referenced) == Counter(item["issue_id"] for item in judge["issues"]), n)
        print(f"{n:02}  {count:2} Inputs  {judge['status']:5}  {rec['lifecycle']}")
    check(ready == 9 and outcomes == {"pass": 1, "issue": 9} and issues == 24, "outcomes")
    check(traces == {"complete": 87, "partial": 11} and submitted == 98, "traces")
    check(model_status == {"ok": 20, "error": 11} and tool_steps == [(8, 9)], "spans")
    print("10 official pairs, 9 explicit ready, 1 recovered. Judge 1 pass / 9 issue / 0 insufficient_evidence.")
    print("98 submissions, 87 complete / 11 partial. 31 model spans, one executed tool at 08.9.")


if __name__ == "__main__":
    main()
