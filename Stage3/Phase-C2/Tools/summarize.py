"""Build the public-safe C2 reports and evidence index from the private workspace."""
import argparse
from collections import Counter
import json
from pathlib import Path

from collect_results import (
    B2, C1, FROZEN, OUTCOMES, TOOLS, attempt_rows, attempt_summary, cases, csv_out,
    digest, file_ref, hosted_records, load, locate_report, model_count, read_steps, rollup, rows, tool_count,
    usage_count,
)


def export_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def raw_item(evidence, path):
    return {"path": file_ref(evidence, path), "sha256": digest(path), "bytes": path.stat().st_size}


def raw_bundle(evidence, folder):
    case_files = sorted(folder.glob("run_*.json"))
    logs = [file for name in ("attempt.tsv", "inputs.json", "run.log", "judge-resume.log", "judge-resume.tsv")
            if (file := folder / name).is_file()]
    retained = [path for path, _ in read_steps(folder)]
    for case in folder.glob("run_*-case.json"):
        report, retrieval = locate_report(folder, case.name.removesuffix("-case.json"))
        if retrieval == "SDK same-operation recovery":
            # The post-run convenience copy was absent in the historical archive.
            case_files = [path for path in case_files if path.name != report.name]
            case_files.append(report)
    return [raw_item(evidence, file) for file in [*case_files, *logs, *retained]]


def grouped_repetitions(attempts):
    groups = {}
    for row in attempts:
        groups.setdefault(row["Test ID"], []).append(row)
    repeat = ("BT-001", "BT-009", "BT-011", "BT-022", "BT-024", "BT-031", "BT-036", "BT-037")
    result = []
    for case in repeat:
        sample = groups.get(case, [])
        grades = {row["Verdict"] for row in sample if row["Verdict"] in {"PASS", "FAIL"}}
        logical = len({row["Planned Invocation"] for row in sample})
        completed_ordinals = {row["Planned Invocation"] for row in sample if row["Verdict"] in {"PASS", "FAIL"}}
        if len(grades) == 2:
            interpretation = "Mixed graded outcomes"
        elif len(completed_ordinals) < 2:
            interpretation = "Insufficient graded independent runs"
        else:
            interpretation = "Consistent among graded runs only"
        result.append({
            "Case": case, "Planned independent invocations": 3,
            "Started independent invocations": logical, "Physical attempts": len(sample),
            "Outcomes by invocation.try": "; ".join(
                f"{row['Planned Invocation']}.{row['Physical Try']} {row['Verdict']}" for row in sample),
            "Graded independent invocations": len(completed_ordinals), "Interpretation": interpretation,
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--output", type=Path, default=TOOLS.parent)
    args = parser.parse_args()
    evidence = args.evidence.resolve(strict=True)
    target = args.output
    matrix = rows(C1 / "Behavioral-Test-Matrix.csv")
    by_id = {row["Test ID"]: row for row in matrix}
    product = load(TOOLS / "product-reviews.json")
    official = load(TOOLS / "official-reviews.json")
    judge = load(TOOLS / "reviews.json")
    actual = list(attempt_rows(evidence))
    attempts = [attempt_summary(row, judge, evidence, by_id[row["case"].removesuffix("-B")]) for row in actual]
    hosted = hosted_records(evidence, official)
    results = cases(matrix, attempts, product)
    result_by_id = {row["Test ID"]: row for row in results}
    assert len(results) == len(result_by_id) == 40
    assert {row["Result"] for row in results} <= set(OUTCOMES)
    assert set(judge) <= {row["Execution ID"] for row in attempts}
    csv_out(target / "Execution-Attempts.csv", attempts)
    csv_out(target / "Behavioral-Test-Results.csv", results)
    csv_out(target / "Requirement-Level-Results.csv", rollup(results, "BR"))
    csv_out(target / "Category-Level-Results.csv", rollup(results, "Category"))
    csv_out(target / "Channel-Level-Results.csv", rollup(results, "Frozen Channel"))
    csv_out(target / "Repetition-Results.csv", grouped_repetitions(attempts))
    csv_out(target / "Official-KUMA-Results.csv", hosted)
    csv_out(target / "Product-Side-Results.csv", product)
    traces = rows(C1 / "Requirements-Test-Traceability.csv")
    for reference in traces:
        result = result_by_id.get(reference["Behavioral Test ID"])
        reference["Phase C2 Outcome"] = result["Result"] if result else "REFERENCE_ONLY"
        reference["Phase C2 Runtime Evidence"] = result["Runtime Evidence"] if result else ""
        reference["Phase C2 Failure IDs"] = result["Failure IDs"] if result else ""
    csv_out(target / "Requirements-Test-Traceability-Results.csv", traces)
    actual_hosted = [(row, evidence / row["Evidence Directory"]) for row in hosted]
    export_json(target / "Runtime-Evidence-Index.json", {
        "evidence_root_local_to_course_workspace": "Project/Stage3/Phase-C2-Evidence",
        "production_commit": B2, "test_specification_commit": FROZEN,
        "artifact_policy": "Raw private evidence remains outside Git. References, hashes and reviewed summaries are retained here.",
        "local": [{
            "execution_id": summary["Execution ID"], "mode": summary["Channel"],
            "verdict": summary["Verdict"], "files": raw_bundle(evidence, row["folder"]),
        } for row, summary in zip(actual, attempts)],
        "hosted": [{
            "slot": row["Slot"], "run_id": row["Run ID"], "lifecycle": row["Lifecycle"],
            "judge": row["Judge Status"], "files": raw_bundle(evidence, folder),
        } for row, folder in actual_hosted],
        "product": [{
            "behavior": row["case"], "verdict": row["status"],
            "evidence": raw_item(evidence, evidence / row["file"]),
        } for row in product],
        "build_and_infrastructure": [
            raw_item(evidence, file) for file in sorted((evidence / "Environment").iterdir())
            if file.is_file() and file.suffix in {".txt", ".log", ".json"}
        ],
    })
    local_counts = Counter(row["Verdict"] for row in attempts)
    unique_counts = Counter(row["Result"] for row in results)
    hosted_counts = Counter(row["Judge Status"] for row in hosted if row["Lifecycle"] != "Incomplete")
    model_rows = [row for row in actual if row["mode"] == "live"]
    local_steps = [pair for row in model_rows for pair in row["steps"]]
    hosted_steps = [pair for _, folder in actual_hosted for pair in read_steps(folder)]
    stats = {
        "unique": dict(unique_counts), "local_physical": dict(local_counts),
        "local_channel": dict(Counter(row["Channel"] for row in attempts)),
        "local_started_by_channel": {
            mode: len({(row["Test ID"], row["Planned Invocation"]) for row in attempts if row["Channel"] == mode})
            for mode in ("live", "fixture", "no-model")
        },
        "local_logical_started": len({(row["Test ID"], row["Planned Invocation"]) for row in attempts}),
        "local_physical_replacements": sum(row["Physical Try"] > 1 for row in attempts),
        "local_inputs_retained": sum(row["Input Submissions"] for row in attempts),
        "local_duration_attempt_seconds": sum(row["Seconds"] for row in attempts),
        "unexpected_provider_error_attempts": sum(row["Unexpected Provider Error"] == "yes" for row in attempts),
        "live_model_spans": model_count(local_steps), "live_tool_spans": tool_count(local_steps),
        "live_tokens": usage_count(local_steps), "hosted_model_spans": model_count(hosted_steps),
        "hosted_tokens": usage_count(hosted_steps),
        "hosted_inputs_retained": len(hosted_steps),
        "hosted_duration_attempt_seconds": sum(row["Seconds"] for row in hosted),
        "hosted_attempts": len(hosted), "hosted_generated": sum(bool(row["Run ID"]) for row in hosted),
        "hosted_judge": dict(hosted_counts), "hosted_complete": sum(hosted_counts.values()),
        "hosted_explicit_report_ready": sum(row["Lifecycle"] == "report_ready" for row in hosted),
        "hosted_independent": dict(Counter(row["Independent Verdict"] for row in hosted if row["Lifecycle"] != "Incomplete")),
    }
    assert sum(unique_counts.values()) == 40 and sum(local_counts.values()) == len(attempts)
    assert stats["local_logical_started"] <= 52
    export_json(target / "Evaluation-Counts.json", stats)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
