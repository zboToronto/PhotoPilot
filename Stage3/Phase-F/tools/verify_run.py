"""Inspect one mounted results directory offline. No SDK imports, provider requests or body logging."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


def check(value, message):
    if not value:
        raise SystemExit("Incomplete evidence. " + message)


def read(path):
    check(path.is_file(), "Missing " + path.name)
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--preflight", type=int, choices=range(1, 11), metavar="INPUT_COUNT")
    group.add_argument("--official", action="store_true")
    parser.add_argument("--run", help="Optional run ID if a store contains several runs")
    parser.add_argument("--exit-code", type=int, help="Original runner exit code, required with --official")
    parser.add_argument("--state-only", action="store_true", help="Check the documented status / approve plan / status exercise")
    args = parser.parse_args()
    check(not args.state_only or args.preflight == 3, "Use --state-only only with --preflight 3.")
    root = args.directory.resolve()
    runs = root / ".kuma/runs"
    ids = [p.name for p in runs.glob("run_*") if p.is_dir()]
    if not args.run:
        check(len(ids) == 1, "Expected a single local SDK run or an explicit --run.")
    run = args.run or ids[0]
    check(re.fullmatch(r"run_[a-f0-9]{32}", run) and run in ids, "No matching SDK run.")
    check((runs / run).resolve().is_relative_to(root), "Unexpected store location.")
    if args.official:
        check(args.exit_code is not None, "Supply the original --exit-code.")
        case_file = read(root / (run + "-case.json"))
        case = case_file["case"]
        report = read(root / (run + ".json"))
        check(case_file["origin"] == "official" and case.get("signature"), "Expected signed official origin.")
        check(report["run_id"] == run and report["extensions"]["case_id"] == case["case_id"], "Pair IDs.")
        check(report["status"] in {"pass", "issue", "insufficient_evidence"}, "Unexpected Judge status.")
        expected = [q["step_id"] for q in case["steps"]]
        label = case["case_id"]
        check(expected == [v["step_id"] for v in report["extensions"]["step_results"]], "Judge steps.")
        log = root / "run.log"
        check(log.is_file(), "Missing original run.log.")
        lines = log.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        clean = [x.strip() for x in lines]
        ready = clean.count("Run state: report_ready") == 1
        if ready:
            check([x for x in clean if x.startswith("Report:")] == [f"Report: {run}.json"],
                  "Original log does not identify this report uniquely.")
            for key, value in (("Status", report["status"]), ("Issues", len(report["issues"])),
                               ("Evidence gaps", len(report["evidence_gaps"]))):
                check(clean.count(f"{key}: {value}") == 1, f"Log / report mismatch for {key}.")
        print(f"Pair {run}  {label}  Judge {report['status']}  explicit ready {ready}")
    else:
        expected = [f"step-{n + 1}" for n in range(args.preflight)]
        label = "java-course-preflight"
    paths = sorted((runs / run / "submissions").glob("step-*.json"))
    check(len(set(expected)) == len(expected) == len(paths) and 1 <= len(paths) <= 10, "Step count.")
    counters = Counter()
    outputs = []
    for i, (path, step) in enumerate(zip(paths, expected)):
        check(path.name == f"step-{i:04}.json", "Step file order.")
        saved = read(path)
        check(saved["input_id"] == step and saved["status"] == "completed", "Submission identity or state.")
        check(isinstance(saved["output"], str) and saved["output"].strip(), "Missing text response.")
        outputs.append(saved["output"])
        trace = saved["extensions"].get("trace_evidence", {})
        check((trace.get("input_id"), trace.get("case_id"), trace.get("run_id")) == (step, label, run),
              "Missing or mismatched trace IDs.")
        status = saved["capture_status"]["traces"]["status"]
        check(status in {"complete", "partial"}, "Insufficient trace evidence for structural verification.")
        counters[status] += 1
        check(sum(span["name"] == "invoke_agent PhotoPilot" for span in trace["spans"]) == 1, "Root span.")
        counters["models"] += sum(span["name"].startswith("chat Gemini") for span in trace["spans"])
        counters["tools"] += sum(span["name"].startswith("execute_tool") for span in trace["spans"])
    print(f"{len(paths)} linked submissions. {dict(counters)}")
    if args.official:
        check(args.exit_code == 0 and ready, "Original exit and report_ready are both required.")
    if args.state_only:
        check(outputs[0] == outputs[2] and outputs[0].startswith("Session ")
              and "Approved plan revisions: 0." in outputs[0] and "Pending draft: none." in outputs[0]
              and outputs[1] == "There is no issued plan preview to approve.",
              "Unexpected preflight rejection or state change.")
        check(counters["complete"] == 3 and not counters["models"] and not counters["tools"],
              "Unexpected spans or incomplete trace in state-only preflight.")
        print("Premature approval rejected. Same session, no pending draft, zero approved revisions.")
    print("Structural checks passed. Read the responses and trace limitations before assessing behavior.")


if __name__ == "__main__":
    main()
