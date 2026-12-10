"""Supply controlled Gemini replies to the unchanged local KUMA preflight runner."""

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
from threading import Thread


HERE = Path(__file__).resolve().parent
FIXTURE_MODEL = "fixture-model"


def read_catalog():
    inputs = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    fixtures = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
    scripts = {value["case_id"]: value for value in fixtures.values()
               if value["kind"] == "Gemini loopback script"}
    return inputs, scripts


def brief(script):
    return {
        "subject": script["subject"],
        "goals": ["Capture the stated subject clearly"],
        "lensChangesAllowed": False,
        "date": "2027-05-16", "startTime": "08:00", "durationMinutes": 45,
        "cameraCount": 1, "clarificationQuestions": [],
    }


def needs():
    return {
        "needs": [{"capability": "cameraCount", "minimum": 1, "maximum": 1,
                   "priority": 1, "mandatory": True, "rationale": "The brief fixes one camera."}],
        "tradeOffs": [], "unsupportedNeeds": [], "clarificationQuestions": [],
    }


def plan(script, request):
    parts = [part.get("text", "") for part in request["contents"][0]["parts"]]
    marker = "\n" + script["exchange"] + " (application data"
    if not any(text.startswith("Tool call ") and marker in text for text in parts):
        raise ValueError("Expected calculator exchange was not delivered")
    evidence = next(json.loads(text.split("\n", 1)[1]) for text in parts
                    if text.startswith("Application evidence"))
    candidate = next(item for item in evidence["candidates"]
                     if {"CAMERA", "LENS"} <= {gear["type"] for gear in item["gear"]})
    camera = next(gear["label"] for gear in candidate["gear"] if gear["type"] == "CAMERA")
    lens = next(gear["label"] for gear in candidate["gear"] if gear["type"] == "LENS")
    settings = [{"setting": name, "value": value, "camera": camera}
                for name, value in [("shutterSpeed", "1/125 s"), ("aperture", "f/8"), ("iso", "100")]]
    if script.get("duplicateIso"):
        settings.append({"setting": "iso", "value": "400", "camera": camera})
    return {"step": "final", "result": {
        "summary": "Use the owned zoom for the confirmed subject.",
        "loadout": candidate["label"],
        "mounts": [{"camera": camera, "lens": lens, "role": "frame the subject"}],
        "settings": settings,
        "equipmentNotes": ["Keep the zoom mounted."],
        "strategy": {"approach": "Use an allowed viewpoint.", "technical": script["planNote"],
                     "autofocus": "Check continuous tracking.", "exposure": "Check highlights.",
                     "composition": "Leave space in the direction of movement when relevant."},
        "schedule": [{"label": "Confirmed session", "start": "2027-05-16T08:00",
                      "end": "2027-05-16T08:45", "arrival": "2027-05-16T08:00", "light": "mixed",
                      "conditions": "Weather and lighting are unverified.", "evidence": []}],
        "preparation": ["Charge the battery."], "checklist": ["Camera and mounted zoom"],
        "shotPriorities": [], "limitations": [script["planNote"]], "questions": [],
    }}


def reply_text(step, script, request):
    if step == "malformed":
        return "{invalid structured JSON"
    if step == "brief":
        result = brief(script)
    elif step == "needs":
        result = needs()
    elif step == "tool":
        result = {"step": "tool", "tool": {"name": "calculation",
                                           "arguments": json.dumps(script["arguments"])}}
    elif step == "unknown_tool":
        result = {"step": "tool", "tool": {"name": "weather_lookup", "arguments": "{}"}}
    elif step == "plan":
        result = plan(script, request)
    else:
        raise ValueError("Unexpected fixture step")
    return json.dumps(result)


def handler_for(script, observations, errors):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                if self.path != f"/v1beta/models/{FIXTURE_MODEL}:generateContent":
                    raise ValueError("Unexpected request path")
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1_048_576:
                    raise ValueError("Unexpected request size")
                request = json.loads(self.rfile.read(size))
                step = script["steps"][len(observations)]
                observations.append(step)
                if step == "http503":
                    print(f"Fixture request {len(observations)}: deliberate HTTP 503", flush=True)
                    self.send_error(503)
                    return
                text = reply_text(step, script, request)
                response = {"candidates": [{"content": {"parts": [{"text": text}]}}]}
                encoded = json.dumps(response).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
                print(f"Fixture request {len(observations)}: {step} HTTP 200", flush=True)
            except (KeyError, IndexError, StopIteration, TypeError, ValueError) as error:
                errors.append(type(error).__name__)
                print(f"Fixture mismatch: {errors[-1]}", file=sys.stderr, flush=True)
                self.send_error(500)

        def log_message(self, *_):
            pass

    return Handler


def main():
    inputs, scripts = read_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id", choices=sorted(scripts))
    case_id = parser.parse_args().case_id
    script = scripts[case_id]
    observations, errors = [], []
    with HTTPServer(("127.0.0.1", 0), handler_for(script, observations, errors)) as server:
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(("GEMINI_", "KUMA_", "DEFUZEX_", "PREFLIGHT_"))}
        env.update({
            "PREFLIGHT_INPUTS": json.dumps(inputs[case_id]),
            "LLM_API_KEY": "offline-photopilot-transport-fixture",
            "GEMINI_MODEL": FIXTURE_MODEL,
            "GEMINI_ENDPOINT": f"http://127.0.0.1:{server.server_port}/v1beta",
            "PHOTOPILOT_EVAL_ALLOW_LOOPBACK": "1",
        })
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            preflight = subprocess.run([sys.executable, "-B", "preflight.py"], env=env, check=False)
        finally:
            server.shutdown()
            thread.join()
    if errors or observations != script["steps"]:
        raise SystemExit(f"Fixture evidence incomplete for {case_id}. Observed steps: {observations}")
    raise SystemExit(preflight.returncode)


if __name__ == "__main__":
    main()
