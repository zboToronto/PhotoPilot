"""Loopback-only transport for local KUMA SDK checks inside the course container.

The caller supplies a local responder for each (one-based step, one-based request).
Each run has a separate SDK store, receiver and Java process. No hosted Judge.
"""
from datetime import datetime, timezone
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import sys
from threading import Thread
import time

sys.path.insert(0, "/lesson")
from java_session import JavaSession
from kuma import create_run, to_json
from kuma.otlp import OtlpTraceReceiver


def check(condition, message):
    if not condition:
        raise ValueError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(raw):
    return sha256(raw).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


def run_local(name, inputs, responder, origin, root=Path("/results")):
    check(re.fullmatch("[a-z0-9-]{1,65}", name), "scenario name")
    check(1 <= len(inputs) <= 10 and all(isinstance(x, str) and x.strip() for x in inputs), "input shape")
    check(not any(os.environ.get(k) for k in ("LLM_API_KEY", "GEMINI_API_KEY", "KUMA_API_KEY",
                                             "DEFUZEX_API_KEY", "OPENAI_API_KEY")), "omit credentials")
    home = root / name
    home.mkdir()
    ident = "local-" + name
    rows, failed = [], []
    diary = dict(scenario=name, origin=origin, start_utc=now(), judge=False, transport="loopback",
                 jar_sha256=digest(Path("/workspace/my-agent.jar").read_bytes()), steps=rows)
    save(home / "inputs.json", inputs)
    save(home / "summary.json", diary)

    class LocalCase:
        agent_profile_required = False

        def generate_case(self, _context):
            return {"case_id": ident, "input_type": "text",
                    "inputs": [{"input_id": f"step-{i}", "payload_type": "text", "payload": q}
                               for i, q in enumerate(inputs, 1)]}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            try:
                check(self.path == "/v1beta/models/fixture-model:generateContent", "request path")
                length = int(self.headers.get("Content-Length", "0"))
                check(0 < length <= 1_048_576, "request size")
                raw = self.rfile.read(length)
                row = rows[-1]
                calls = row["loopback_requests"]
                record = {"request_sha256": digest(raw)}
                calls.append(record)
                answer = responder(row["ordinal"], len(calls), json.loads(raw))
                if answer == "timeout":
                    record["delivery"] = "timeout"
                    # A loopback socket stays open past the real 10 s client timeout.
                    time.sleep(11.5)
                    return
                if isinstance(answer, int):
                    check(answer in (429, 503), "unexpected simulated HTTP status")
                    record["delivery"] = str(answer)
                    self.send_error(answer)
                    return
                check(isinstance(answer, str), "response type")
                record.update(delivery="200", response_sha256=digest(answer.encode("utf8")))
                body = json.dumps({"candidates": [{"content": {"parts": [{"text": answer}]}}]}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except Exception as error:
                failed.append((len(rows), type(error).__name__))
                self.send_error(500)

    env_names = ("LLM_API_KEY", "GEMINI_MODEL", "GEMINI_ENDPOINT", "PHOTOPILOT_EVAL_ALLOW_LOOPBACK",
                 "GEMINI_TIMEOUT_SECONDS")
    old = {k: os.environ.get(k) for k in env_names}
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, OtlpTraceReceiver() as receiver:
        os.environ.update(LLM_API_KEY="local-fixture-only", GEMINI_MODEL="fixture-model",
                          GEMINI_ENDPOINT=f"http://127.0.0.1:{server.server_port}/v1beta",
                          PHOTOPILOT_EVAL_ALLOW_LOOPBACK="1", GEMINI_TIMEOUT_SECONDS="10")
        thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        run = None
        try:
            run = create_run(repo_path="/workspace", storage_path=home, case_provider=LocalCase(),
                             max_steps=len(inputs), judge=False, track_files=False, save_local=True,
                             trace_evidence=receiver.capture)
            diary.update(run_id=run.run_id, case_id=ident)
            with JavaSession() as agent:
                while (question := run.get_input(full=True)) is not None:
                    i = len(rows) + 1
                    sid = f"step-{i}"
                    check(question.payload == inputs[i - 1], "input text mismatch")
                    row = dict(ordinal=i, input_id=sid, loopback_requests=[])
                    rows.append(row)
                    with receiver.step() as settings:
                        output = agent.ask(question.payload, settings)
                    check(type(output) is str and output.strip(), "empty or non-text response")
                    run.submit(output)
                    item = to_json(run.history[-1].submission)
                    trace = item["extensions"]["trace_evidence"]
                    check(item["status"] == "completed" and item["output"] == output, "submission mismatch")
                    check(trace["run_id"] == run.run_id and trace["case_id"] == ident
                          and trace["input_id"] == item["input_id"] == sid, "trace binding")
                    spans = trace["spans"]
                    check(sum(a["name"] == "invoke_agent PhotoPilot" for a in spans) == 1, "root span")
                    models = [a for a in spans if a["name"].startswith("chat Gemini")]
                    tools = [a for a in spans if a["name"].startswith("execute_tool")]
                    check(not failed, f"loopback mismatch at {failed}")
                    calls = row["loopback_requests"]
                    check(len(models) == len(calls), "request/span count")
                    for model, call in zip(models, calls):
                        check(model["attributes"]["gen_ai.request.model"] == "fixture-model", "model")
                        check(model["status"] == ("ok" if call["delivery"] == "200" else "error"), "model status")
                    row.update(output=output, trace_status=item["capture_status"]["traces"]["status"],
                               trace_reasons=trace["reasons"], model_status=[a["status"] for a in models], tools=[])
                    for tool in tools:
                        attrs = tool["attributes"]
                        row["tools"].append({"name": attrs["gen_ai.tool.name"], "status": tool["status"],
                                             "arguments": attrs.get("gen_ai.tool.call.arguments"),
                                             "result": attrs.get("gen_ai.tool.call.result")})
                    save(home / "summary.json", diary)
            check(len(rows) == len(inputs), "missing input")
            paths = sorted((home / ".kuma/runs" / run.run_id / "submissions").glob("step-*.json"))
            check(len(paths) == len(rows), "stored submission count")
            for row, file in zip(rows, paths):
                raw = file.read_bytes()
                saved = json.loads(raw)
                trace = saved["extensions"]["trace_evidence"]
                check(saved["output"] == row["output"] and trace["run_id"] == run.run_id
                      and trace["case_id"] == ident and saved["input_id"] == trace["input_id"] == row["input_id"],
                      "stored submission identity")
                row["submission_sha256"] = digest(raw)
            diary.update(end_utc=now(), transport_exit=0)
            save(home / "summary.json", diary)
            return diary
        finally:
            if run is not None and run.state in {"ready", "input_delivered"}:
                run.cancel()
            server.shutdown()
            thread.join()
            for key, value in old.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
