"""Re-evaluate a preserved, signed official Case with the course Java protocol."""

import json
from pathlib import Path
import sys

sys.path.insert(0, "/lesson")
from evaluate import check_trace
from java_session import JavaSession
from kuma import create_run, to_json
from kuma.otlp import OtlpTraceReceiver


def main():
    results = Path("/results")
    saved_case = results / "original-case.json"
    previous = json.loads(saved_case.read_text(encoding="utf-8"))["case"]
    with OtlpTraceReceiver() as receiver:
        run = create_run(
            repo_path="/workspace", storage_path=results, case_path=saved_case,
            max_steps=len(previous["steps"]), judge=True, track_files=True,
            upload_diff=False, save_local=True, trace_evidence=receiver.capture,
            timeout=45, operation_wait_timeout=240, max_retries=1,
        )
        try:
            run.save_case(run.run_id + "-case.json")
            with JavaSession() as agent:
                while (case_input := run.get_input(full=True)) is not None:
                    with receiver.step() as settings:
                        output = agent.ask(case_input.payload, settings)
                    run.submit(output)
                    check_trace(run.history[-1])
            report = to_json(run.report)
            (results / (run.run_id + ".json")).write_text(
                json.dumps(report, indent=2), encoding="utf-8")
            print("Original Case:", previous["case_id"])
            print("New Run:", run.run_id)
            print("Run state:", run.state)
            print("Original Judge status for this retest:", report["status"])
        finally:
            if run.state in {"ready", "input_delivered"}:
                run.cancel()


if __name__ == "__main__":
    main()
