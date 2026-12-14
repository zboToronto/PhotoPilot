"""Run the compiled candidate's CLI with isolated synthetic state and record its actual stdout and stderr."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("java", type=Path)
parser.add_argument("report", type=Path)
parser.add_argument("state", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--public-environment", action="store_true")
args = parser.parse_args()
profile = {}
suite = ET.parse(args.report).getroot()
settings = {item.attrib["name"]: item.attrib["value"] for item in suite.findall("properties/property")}
runtime_path = [entry for entry in settings["surefire.test.class.path"].split(os.pathsep)
                if Path(entry).name != "test-classes"]
main = ["com.photopilot.ui.cli.PhotoPilotCLI"]
env = {key: value for key, value in os.environ.items()
       if not key.startswith(("PHOTOPILOT_", "GEMINI_", "KUMA_", "_JAVA", "JDK_JAVA", "JAVA_TOOL", "LLM_"))}
env["PHOTOPILOT_DATA_DIR"] = str(args.state.resolve() / "data")
env["PHOTOPILOT_CONFIG_DIR"] = str(args.state.resolve() / "config")
args.state.mkdir(exist_ok=True)
uuid_pattern = r"\b[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}\b"


def cli(label, lines, mode=None):
    isolated = main + (["--profile", mode] if mode else [])
    result = subprocess.run([str(args.java), "-cp", os.pathsep.join(runtime_path), *isolated],
                            input="\n".join(lines + ["exit", ""]), capture_output=True,
                            encoding="utf-8", errors="replace", cwd=args.state, env=env, timeout=90)
    transcript = "$ java <candidate classpath> " + " ".join(isolated) + "\n"
    transcript += "\n".join("> " + line for line in lines + ["exit"]) + "\n"
    transcript += f"\nExit {result.returncode}\n\nSTDOUT\n{result.stdout}\nSTDERR\n{result.stderr}"
    (args.output / f"{label}.txt").write_text(transcript, encoding="utf-8")
    return result


def identifier(output, label):
    matching = {match for line in output.splitlines() if label in line for match in re.findall(uuid_pattern, line)}
    if len(matching) != 1:
        raise ValueError(f"Expected one application-generated ID for {label}")
    return matching.pop()


index = args.state / "ids.json"
if args.public_environment:
    recorded = json.loads(index.read_text(encoding="utf-8"))
    cmd = (f'env assess {recorded["session"]} location="Toronto waterfront" '
           'latitude=43.637 longitude=-79.384 zone=America/Toronto date=2026-12-11 from=11:00 until=13:00')
    cli("cli-public-environment", [cmd, f'session open {recorded["session"]}'], recorded["profile"])
else:
    created = cli("cli-profile-create", ['profile create "Phase E Synthetic"', 'profile list'])
    user = identifier(created.stdout, "Phase E Synthetic")
    started = cli("cli-session-create", ['profile current', 'session create title="Phase E waterfront" date=2026-12-11'], user)
    session = identifier(started.stdout, "Phase E waterfront")
    index.write_text(json.dumps({"profile": user, "session": session}), encoding="utf-8")
    draft = cli("cli-approval-and-calculators", [
        f"requirement manual {session}",
        'requirement set subject="Waterfront landscape" goals="Frame the waterfront" date=2026-12-11',
        "requirement draft", "requirement confirm",
        'gear add camera brand="Training" model="Phase E body" mount="Sony E" quantity=1',
        'gear list type=camera', 'calc nd shutter=1/125 ndStops=10', 'calc exposure aperture=8 shutter=1/125 iso=100',
        'plan approve', f'review show {session}', f'session progress {session}',
    ], user)
    readback = cli("cli-restart-readback", [f"session open {session}", f"requirement show {session}", "gear list"], user)
    for condition in (created.returncode == 0, started.returncode == 0, "8.192" in draft.stdout,
                      "12.965784 EV100" in draft.stdout, "Waterfront landscape" in readback.stdout,
                      "Phase E body" in readback.stdout, "Phase E waterfront" in readback.stdout,
                      draft.returncode == 2, "No pending plan preview" in draft.stdout,
                      "requirements: 1, plans: 0, reviews: 0" in readback.stdout):
        if not condition:
            raise SystemExit("Inspect the retained CLI transcripts for a missing smoke assertion.")
