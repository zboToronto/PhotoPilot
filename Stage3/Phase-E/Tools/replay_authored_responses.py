"""Re-run frozen authored Inputs with archived model outputs through the final adapter, offline."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread

sys.path.insert(0, "/c1")
import fixture_preflight

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("case", choices=("BT-007", "BT-031", "BT-033", "BT-037"))
args = parser.parse_args()
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

inputs = read(Path("/c1/inputs.json"))[args.case]
assert inputs == read(Path("/baseline/inputs.json")), "Archived Inputs do not match the frozen input array"
replies = {}
for path in sorted(Path("/baseline").glob(".kuma/runs/*/submissions/step-*.json")):
    step = read(path)
    for span in step.get("extensions", {}).get("trace_evidence", {}).get("spans", []):
        if not span["name"].startswith("chat Gemini"):
            continue
        output = span["model_content"]["output"]
        assert output["status"] == "present", (path.name, output["status"])
        text, = [message["content"] for message in output["value"] if message["role"] == "assistant"]
        json.loads(text)
        replies[f"archived-{len(replies) + 1}"] = text
assert replies
fixture_preflight.reply_text = lambda step, script, request: replies[step]
script = {"steps": list(replies)}
observed, errors = [], []
with fixture_preflight.HTTPServer(("127.0.0.1", 0), fixture_preflight.handler_for(script, observed, errors)) as server:
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GEMINI_", "KUMA_", "DEFUZEX_", "PREFLIGHT_"))}
    env.update(PREFLIGHT_INPUTS=json.dumps(inputs), LLM_API_KEY="offline-photopilot-transport-fixture",
               GEMINI_MODEL=fixture_preflight.FIXTURE_MODEL,
               GEMINI_ENDPOINT=f"http://127.0.0.1:{server.server_port}/v1beta",
               PHOTOPILOT_EVAL_ALLOW_LOOPBACK="1")
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        completed = subprocess.run([sys.executable, "-B", "/lesson/preflight.py"], cwd="/lesson", env=env)
    finally:
        server.shutdown()
        thread.join()
    assert not errors and observed == script["steps"], (observed, errors)
    raise SystemExit(completed.returncode)
