"""Run four real CLI processes with a fresh synthetic profile after a kuma-eval package build."""
import argparse
from datetime import date, timedelta
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


def check(ok, label):
    if not ok:
        raise RuntimeError("CLI check failed at " + label)


def identifier(output, label):
    found = {match for line in output.splitlines() if label in line
             for match in re.findall(r"\b[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\b", line)}
    check(len(found) == 1, label)
    return found.pop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--java", default="java")
    parser.add_argument("--day", type=date.fromisoformat, default=date.today() + timedelta(days=1))
    args = parser.parse_args()
    target = Path(__file__).resolve().parents[3] / "Stage2/target"
    classes = target / "classes"
    jar = target / "photopilot-0.1.0-SNAPSHOT-eval.jar"
    check(jar.is_file() and (classes / "com/photopilot/ui/cli/PhotoPilotCLI.class").is_file(), "build")
    # The CLI lives in target/classes. The shaded archive supplies the runtime dependencies.
    base = [args.java, "-Duser.language=en", "-Duser.country=CA", "-Dfile.encoding=UTF-8", "-cp",
            os.pathsep.join((str(classes), str(jar))), "com.photopilot.ui.cli.PhotoPilotCLI"]
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "TEMP", "TMP", "PATH", "JAVA_HOME", "LANG", "LC_ALL", "WINDIR"}}

    def run(label, lines, profile=None, expected=0):
        command = base + (["--profile", profile] if profile else [])
        p = subprocess.run(command, input="\n".join([*lines, "exit", ""]), capture_output=True,
                           encoding="utf-8", errors="replace", cwd=temp, env=env, timeout=90)
        check(p.returncode == expected, f"{label} exit {p.returncode} (expected {expected})")
        print(f"{label} exit {p.returncode}")
        return p.stdout

    with TemporaryDirectory() as temp:
        env["PHOTOPILOT_DATA_DIR"] = str(Path(temp) / "data")
        env["PHOTOPILOT_CONFIG_DIR"] = str(Path(temp) / "config")
        user = identifier(run("profile", ['profile create "Phase F Synthetic"', "profile list"]),
                          "Phase F Synthetic")
        session = identifier(run("session", ["profile current",
                             f'session create title="Phase F waterfront" date={args.day}'], user), "Phase F waterfront")
        output = run("calculations and premature approval", [
            f"requirement manual {session}",
            f'requirement set subject="Waterfront landscape" goals="Frame the waterfront" date={args.day}',
            "requirement draft", "requirement confirm",
            'gear add camera brand="Training" model="Phase F body" mount="Sony E" quantity=1',
            "gear list type=camera", "calc nd shutter=1/125 ndStops=10", "calc exposure aperture=8 shutter=1/125 iso=100",
            "plan approve", f"review show {session}", f"session progress {session}"], user, expected=2)
        check("Adjusted shutter: 8.192 s" in output and "ISO-normalized EV100: 12.965784 EV100" in output,
              "calculator values and units")
        check("No pending plan preview." in output, "approval without a preview")
        readback = run("restart", [f"session open {session}", f"requirement show {session}", "gear list"], user)
        check(all(t in readback for t in ("Phase F waterfront", "Waterfront landscape", "Phase F body",
                                         "requirements: 1, plans: 0, reviews: 0")), "durable state")
        print("Verified 8.192 s and 12.965784 EV100. One requirement, no plan or review after restart.")


if __name__ == "__main__":
    main()