"""Cross-check the public Case 04 attempt offline. Never load the runner or contact a provider."""
from datetime import datetime
from hashlib import sha256
import json
from math import atan, degrees, hypot, isclose
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STAGE = HERE.parents[1]


def check(value, field):
    if not value:
        raise SystemExit("Inconsistent supplemental record at " + field)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main():
    attempt = read(HERE / "Attempt.json")
    original = read(STAGE / "Phase-F/cases/Case-04.json")
    check(attempt["case_id"] == original["case_id"] == "case_eb8e27cdb3d146ff9fffa5cd88589ac0", "Case ID")
    check(attempt["original_run_id"] == original["run_id"] == "run_3f1a44c95ba44272a8fcc746cb9b357b", "original run")
    check(attempt["run_id"] == "run_7bd1fd38edb74115846285d79ad1d228"
          and attempt["run_id"] != original["run_id"], "new run")
    check(attempt["evaluated_commit"] == "bc517c6fe25242449c0e10f16a60f70043b751cb"
          and attempt["production_commit"] == "24f31faa77cfcf09db648fb7ab67f2a09db73d20", "version")
    for key in ("title", "primary_br", "related_br", "strategy_group", "strategy_group_version",
                "generation_strategy", "generation_strategy_version", "origin", "actual_inputs"):
        check(attempt[key] == original[key], key)
    prior = attempt["original"]
    check(prior["judge_status"] == original["judge"]["status"] == "issue"
          and prior["issues"] == original["judge"]["issues"], "historical findings")
    check(prior["production_commit"] == original["production_commit"] and
          prior["recovered_judge_sha256"] == original["lifecycle"]["hidden_report_sha256"]
          == original["lifecycle"]["top_level_report_sha256"], "original provenance")
    life = attempt["lifecycle"]
    check(life["input_sha256"] == life["saved_case_sha256"] == prior["case_sha256"]
          == original["lifecycle"]["case_sha256"], "recorded signed digests")
    check(attempt["evaluation_complete"] is False and life["complete_alternative_record"] is False
          and life["runner_exit"] == 1 and life["explicit_report_ready"] is False
          and life["top_level_judge_json"] is False and life["hidden_judge_json"] is False, "incomplete runner")
    recovery = life["recovery"]
    check(life["sdk_request_status"] == "prepared" and "Insufficient quota" in life["error_line"]
          and recovery["sdk_code"] == "request_not_started" and recovery["same_request"] is True
          and recovery["operation_found"] is False and recovery["new_submission"] is False
          and life["accepted_operation_found"] is False, "Judge lookup")
    check(all(attempt["judge"][k] is None for k in ("status", "issues", "evidence_gaps")), "no verdict")
    check(datetime.fromisoformat(life["start_utc"]) < datetime.fromisoformat(life["finish_utc"])
          < datetime.fromisoformat(recovery["started_utc"]) < datetime.fromisoformat(recovery["finished_utc"]),
          "timeline")
    check(life["stdout_trace_summaries"] == 9 and recovery["results_unchanged"] is True
          and recovery["exit"] == 1 and attempt["judge"]["requested"] is True, "retained evidence")
    check(attempt["billing"]["verified_kuma_credits"] is None
          and attempt["billing"]["verified_gemini_cost"] is None, "billing boundary")
    env = attempt["environment"]
    check(env["new_case_generation"] is False and env["kuma_defuzex"] == "0.3.10"
          and env["gemini_adapter_retries"] == 0 and env["gemini_timeout_seconds"] == 10, "configuration")
    for path, recorded in (
        (HERE / "Runner.txt", env["executed_runner_sha256_lf"]),
        (STAGE / "Phase-D/Tools/replay_official.py", env["phase_d_runner_sha256_lf"]),
        (STAGE / "course-demo/requirement.md", env["profile_sha256_lf"]),
        (STAGE / "Phase-F/Release-Files.csv", attempt["release_manifest_sha256_lf"]),
    ):
        check(digest(path) == recorded, path.name)

    steps = attempt["steps"]
    check(len(steps) == len(original["steps"]) == attempt["actual_inputs"] == life["saved_local_submissions"] == 10,
          "input count")
    check(len({s["submission_sha256"] for s in steps}) == 10, "distinct submission digests")
    for n, (row, source) in enumerate(zip(steps, original["steps"]), 1):
        label = f"step-{n}"
        check(row["input_id"] == source["input_id"] == label and row["ordinal"] == n
              and row["input"] == source["input"], label + " Input")
        check(row["submission_status"] == "completed" and row["response"].strip()
              and not row["response_truncated"] and bool(row["redaction"]) == (n == 9)
              and re.fullmatch("[0-9a-f]{64}", row["submission_sha256"]), label + " submission")
        check(row["judge_step"] is None and row["issue_ids"] is None and row["executed_tools"] == [], label)
        check(row["trace_status"] == ("partial" if n == 7 else "complete")
              and row["trace_reasons"] == (["trace_model_content_not_recorded"] if n == 7 else []), label + " trace")
        check(len(row["models"]) == int(n in (1, 2, 4, 6, 7)), label + " model count")
        for model in row["models"]:
            check(model["model"] == env["model"] == "gemini-3.5-flash-lite"
                  and model["span_status"] == ("error" if n == 7 else "ok")
                  and model["input_capture"] == "present"
                  and model["output_capture"] == ("not_recorded" if n == 7 else "present"), label + " model")
        check(("HTTP 503" in row["response"]) == (n == 7), label + " error")
    check(attempt["trace_totals"] == dict(complete=9, partial=1, model_spans=5, ok=4, error=1,
                                          execute_tool_spans=0), "trace totals")
    status = steps[8]["response"]
    check(steps[2]["response"].split("\n", 1)[1] == status.split("Pending draft: none.\n", 1)[-1],
          "confirmed brief readback")
    for term in ("3 meters", "full-frame Sony E body", "more than 10%", "Gear profile usable: yes.",
                 "Approved plan revisions: 0.", "Pending draft: none."):
        check(term in status, "status readback " + term)
    check("no approved plan to revise" in steps[9]["response"], "revision refusal")

    estimates = attempt["trace_observations"]["baseline_calculations_step_7"]
    check(len(estimates) == 2, "field-of-view count")
    for item, focal in zip(estimates, (100, 400)):
        check(item["operation"] == "FIELD_OF_VIEW" and item["estimated"] is True
              and item["inputs"] == {"focalLength": f"{focal}.0 mm", "sensorWidth": "35.9 mm",
                                     "sensorHeight": "24.0 mm"}, "field-of-view inputs")
        for axis, size in (("Horizontal", 35.9), ("Vertical", 24), ("Diagonal", hypot(35.9, 24))):
            value, unit = item["values"][axis + " field of view"].split()
            expected = degrees(2 * atan(size / (2 * focal)))
            check(unit == "degrees" and isclose(float(value), expected, rel_tol=1e-12), axis)
    check(digest(HERE / "Attempt.json") == "cf6357786b3d163e2f2c25b43d648f92691ad4c189a4061ce015fb005647dfbb",
          "complete public projection (LF-normalized)")
    print("Public records agree on 10 Inputs, 5 model spans, 0 executed tools and 6 baseline angles.")
    print("Evaluation INCOMPLETE. No accepted Judge operation, verdict or report_ready.")
    print("This offline check cannot authenticate the omitted private artifacts or independently query KUMA.")


if __name__ == "__main__":
    main()
