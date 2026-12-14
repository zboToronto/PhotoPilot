"""Offline, independent process checks for a packaged PhotoPilot evaluation JAR. Python 3.10+."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from uuid import UUID


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path)
    parser.add_argument("--java", default="java")
    args = parser.parse_args()
    jar = args.jar.resolve(strict=True)
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "TEMP", "TMP", "PATH", "JAVA_HOME", "LANG", "LC_ALL", "WINDIR"}}
    checks = []

    def frame(identity, text):
        return (json.dumps({"id": identity, "input": text, "otlp": {}}, ensure_ascii=False) + "\n").encode("utf8")

    def run(label, request, expected, status, diagnostic="", arguments=("--eval-session",)):
        with TemporaryDirectory() as scratch:
            result = subprocess.run([args.java, "-Djava.io.tmpdir=" + scratch, "-jar", str(jar), *arguments],
                                    env=env, cwd=scratch, input=request, capture_output=True, timeout=45)
            check(not list(Path(scratch).glob("photopilot-kuma-*")), label + " retained session data")
        lines = result.stdout.decode("utf8").splitlines()
        err = result.stderr.decode("utf8").strip()
        check(result.returncode == status, label + " exit code")
        check(bool(re.fullmatch(diagnostic, err)), label + " stderr")
        check(len(lines) == len(expected), label + " extra/missing stdout")
        answers = []
        for line, (identity, phrase) in zip(lines, expected):
            reply = json.loads(line)
            check(set(reply) == {"id", "output", "telemetry_export_ok"}, label + " shape")
            check(reply["id"] == identity and type(reply["output"]) is str, label + " ID or output")
            check(reply["telemetry_export_ok"] is False, label + " missing trace lease")
            check(phrase in reply["output"], label + " state")
            answers.append(reply["output"])
        checks.append(dict(test=label, exit=status, stdout_frames=len(lines), diagnostic=err))
        return answers

    one = frame("一", "status")
    expected = [("一", "Confirmed requirement: no.")]
    answers = run("multi-input", one + frame("2", "approve plan") + frame("3", "status"),
                  expected + [("2", "no issued plan"), ("3", "Approved plan revisions: 0.")], 0)
    check(answers[0] == answers[2], "invalid approval changed state")
    other = run("new-case", one, expected, 0)
    check(UUID(answers[0].split()[1][:-1]) != UUID(other[0].split()[1][:-1]), "Case isolation")
    run("bad-shape", one + b"[]\n" + one, expected, 1, "Evaluation stopped: IOException")
    run("no-newline", one[:-1], [], 1, "Evaluation stopped: IOException")
    run("oversize", b"x" * 65537 + b"\n", [], 1, "Evaluation stopped: IOException")
    run("bad-utf8", b"\xff\n", [], 1, "Evaluation stopped: MalformedInputException")
    run("wrong-invocation", b"", [], 2, r"Usage: java -jar my-agent\.jar --eval-session", ())
    print(json.dumps({"utc": datetime.now(timezone.utc).isoformat(), "sha256": hashlib.sha256(jar.read_bytes()).hexdigest(),
                      "network": "no model or exporter configured", "checks": checks}, indent=2))


if __name__ == "__main__":
    main()
