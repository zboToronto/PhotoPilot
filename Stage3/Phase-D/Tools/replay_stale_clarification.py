"""Replay the original first three signed Case Inputs and retained Gemini replies offline."""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

sys.path.insert(0, "/c1")
from fixture_preflight import handler_for, HTTPServer

# The frozen course handler is reused with the archived response text as its emitter.
import fixture_preflight

archive = Path("/baseline")
case = json.loads(next(archive.glob("*-case.json")).read_text(encoding="utf-8"))["case"]
inputs = [item["prompt"] for item in case["steps"][:3]]
assert inputs[1].startswith("Clarify:") and inputs[2].lower().strip() == "confirm brief"
replies = {}
for step in range(2):
    submission, = archive.glob(f".kuma/runs/*/submissions/step-{step:04}.json")
    saved = json.loads(submission.read_text(encoding="utf-8"))
    contents = [span["model_content"]["output"]["value"]
                for span in saved["extensions"]["trace_evidence"]["spans"]
                if span.get("model_content", {}).get("output", {}).get("status") == "present"]
    retained, = [message["content"] for messages in contents for message in messages
                 if message.get("role") == "assistant"]
    json.loads(retained)
    replies[f"retained-{step + 1}"] = retained

fixture_preflight.reply_text = lambda step, script, request: replies[step]
observed, errors = [], []
script = {"steps": list(replies)}
with HTTPServer(("127.0.0.1", 0), handler_for(script, observed, errors)) as server:
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GEMINI_", "KUMA_", "DEFUZEX_", "PREFLIGHT_"))}
    env.update(PREFLIGHT_INPUTS=json.dumps(inputs + ["status"]),
               LLM_API_KEY="offline-photopilot-transport-fixture",
               GEMINI_MODEL=fixture_preflight.FIXTURE_MODEL,
               GEMINI_ENDPOINT=f"http://127.0.0.1:{server.server_port}/v1beta",
               PHOTOPILOT_EVAL_ALLOW_LOOPBACK="1")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        result = subprocess.run([sys.executable, "-B", "/lesson/preflight.py"], cwd="/lesson", env=env)
    finally:
        server.shutdown()
        thread.join()
if errors or observed != script["steps"]:
    raise SystemExit("Archived model replies were not delivered in order")
raise SystemExit(result.returncode)
