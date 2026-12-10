"""Run the remaining nine official slots after one smoke Case is report_ready."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import time

TOOLS = Path(__file__).resolve().parent
TRANSIENT = re.compile(r"kuma\.errors\.(?:ServiceError|ServiceBusyError|TransportError|TimeoutError|KumaTimeoutError)\b")


def complete(folder):
    log_file = folder / "run.log"
    if not log_file.is_file():
        return None
    log = log_file.read_text(encoding="utf-8", errors="replace")
    if "Run state: report_ready" not in log:
        return None
    for case in folder.glob("run_*-case.json"):
        run_id = case.name.removesuffix("-case.json")
        report = folder / f"{run_id}.json"
        if report.is_file() and json.loads(report.read_text(encoding="utf-8")).get("run_id") == run_id:
            return run_id
    return None


def run_slot(hosted, slot):
    for label in (slot, f"{slot}-retry"):
        folder = hosted / label
        if not folder.exists():
            subprocess.run(["bash", str(TOOLS / "run-hosted.sh"), label], check=False)
        run_id = complete(folder)
        if run_id:
            return run_id
        log = folder / "run.log"
        if not log.exists() or not TRANSIENT.search(log.read_text(encoding="utf-8", errors="replace")):
            return None
        time.sleep(3)
    return None


def main():
    hosted = Path(os.environ["C2_EVIDENCE"]) / "hosted"
    smoke = complete(hosted / "02") or complete(hosted / "01")
    if not smoke:
        raise SystemExit("Official smoke has not reached report_ready.")
    done = {smoke}
    slots = [f"{slot:02d}" for slot in range(3, 12)]
    with ThreadPoolExecutor(max_workers=3) as executor:
        for index in range(0, len(slots), 3):
            batch = slots[index:index + 3]
            runs = list(executor.map(lambda slot: run_slot(hosted, slot), batch))
            done.update(run_id for run_id in runs if run_id)
            print(f"Completed distinct official Cases: {len(done)}/10", flush=True)
            if not any(runs):
                raise SystemExit("Paused after one batch without any completed official Case.")
    if len(done) != 10:
        raise SystemExit("Some official slots did not reach report_ready within the retry limit.")


if __name__ == "__main__":
    main()
