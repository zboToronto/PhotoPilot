"""Inspect a hosted Case alongside its original Judge report and local submissions."""
import argparse
from pathlib import Path

from collect_results import clean, load, locate_report, shorten
from inspect_local import read_steps, spans


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("slots", nargs="+")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    for slot in args.slots:
        folder = args.evidence / "hosted" / slot
        case_path = next(folder.glob("run_*-case.json"), None)
        if case_path is None:
            print(f"{slot}: no saved Case.")
            continue
        case = load(case_path)["case"]
        run_id = case_path.name.removesuffix("-case.json")
        report_path, _ = locate_report(folder, run_id)
        report = load(report_path) if report_path else {}
        print(f"=== {slot} {run_id} | {case.get('title')} | Judge {report.get('status', 'pending')} ===")
        for issue in report.get("issues", []):
            print("Judge:", shorten(issue.get("message"), 500))
        for gap in report.get("evidence_gaps", []):
            print("Gap:", shorten(gap, 240))
        captured = {doc["input_id"]: doc for _, doc in read_steps(folder)}
        for step in case.get("steps", []):
            step_id, prompt = step.get("step_id"), step.get("prompt")
            print(step_id, "Input:", shorten(prompt, 300))
            if step_id not in captured:
                print("No saved submission.")
                continue
            doc = captured[step_id]
            output = clean(doc.get("output"))
            print("Output:", output if args.full else shorten(output, 310))
            trace = spans(doc)
            print("Evidence:", sum(span["name"].startswith("chat Gemini") for span in trace),
                  "model,", sum(span["name"].startswith("execute_tool") for span in trace), "tool spans")


if __name__ == "__main__":
    main()
