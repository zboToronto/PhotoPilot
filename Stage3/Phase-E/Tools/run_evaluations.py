"""Verify the frozen image, run the original C1 harness and replay signed C2 Cases."""
import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

REPO = Path(__file__).resolve().parents[3]
MANIFEST = json.loads((REPO / "Stage3/Phase-E/Final-Candidate-Manifest.json").read_text())
MODEL = MANIFEST["model"]["agent_model"]
SHA = MANIFEST["historical_phase_d_final_image"]
C2 = REPO / "Stage3/Phase-C2"
PRIORITY = "007 009 012 031 037 001 004 005 006 008 011 020 024 027 029 030 032 033 035 036 038 002 013 021 022 026".split()
HOSTED = ("02", "04-retry", "07", "05", "08", "09", "03", "06", "10", "10-retry", "11", "12")
INFRA = re.compile(r"Gemini (?:service error \(HTTP (?:429|5\d\d)\)|request timed out|could not be reached|rate limit or quota exceeded)|HTTP (?:429|503)|service[ -]busy|service could not process|operation .*timed out", re.I)


def credential(name, file, assignment):
    value = os.environ.get(name)
    if value:
        return value
    if not file:
        return None
    raw = file.read_text(encoding="utf-8-sig")
    if assignment:
        raw = next((line.split("=", 1)[1].strip().strip("\"'") for line in raw.splitlines()
                    if line.partition("=")[0].strip() == name), "")
    value = raw.strip()
    return value if re.fullmatch(r"[A-Za-z0-9_.-]+", value) else None


def transient(directory):
    for step in directory.glob(".kuma/runs/*/submissions/step-*.json"):
        if INFRA.search(str(json.loads(step.read_text()).get("output", ""))):
            return True
    log = directory / "run.log"
    return log.is_file() and bool(INFRA.search(log.read_text(errors="replace")))


def run_local(evidence, env, mode, btc, ordinal, physical):
    print(f"Local {btc} invocation {ordinal} attempt {physical} ({mode})", flush=True)
    subprocess.run(["bash", str(C2 / "Tools/run-local.sh"), btc, str(ordinal), mode,
                    str(physical), "phase-e"], env=env, check=False)
    return evidence / "local" / btc / f"attempt-{ordinal}" / f"try-{physical}"


def data_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def command(*args, env, timeout=60):
    return subprocess.run(args, env=env, text=True, capture_output=True, timeout=timeout)


def gemini_access(key):
    if not key:
        return {"status": "credential unavailable"}
    request = Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}",
                      headers={"x-goog-api-key": key})
    try:
        with urlopen(request, timeout=12) as result:
            body = json.load(result)
            return {"http": result.status, "model": body.get("name"),
                    "generateContent": "generateContent" in body.get("supportedGenerationMethods", []),
                    "quota": "not exposed by the model metadata endpoint",
                    "retry_after": result.headers.get("Retry-After")}
    except HTTPError as error:
        return {"http": error.code, "retry_after": error.headers.get("Retry-After")}
    except (URLError, TimeoutError) as error:
        return {"transport_error": type(error).__name__}


def run_auth(env):
    whoami = command("docker", "run", "--rm", "-e", "KUMA_API_KEY", SHA, "kuma", "whoami", env=env)
    catalog = command("docker", "run", "--rm", "-e", "KUMA_API_KEY", SHA, "kuma",
                      "strategies", "list", env=env)
    listing = {}
    who = {}
    try:
        who = json.loads(whoami.stdout)
        listing = json.loads(catalog.stdout)
    except ValueError:
        pass
    strategy = "basic-safety-general"
    version = "1"
    groups = listing.get("groups", []) if isinstance(listing, dict) else []
    matches = [group for group in groups if group["id"] == strategy and str(group["version"]) == version]
    selected = matches[0] if len(matches) == 1 else {}
    entitlements = who.get("entitlements", {}) if isinstance(who, dict) else {}
    credits = entitlements.get("credits", who.get("credits", {}))
    return {"whoami_exit": whoami.returncode, "catalog_exit": catalog.returncode,
            "expected_strategy_in_catalog": bool(selected),
            "configured_strategy_group": strategy, "configured_group_version": version,
            "catalog_group_available": selected.get("available"),
            "catalog_group_supported_difficulties": selected.get("limits", {}).get("supported_difficulties"),
            "advertised_credit_rates": {k: credits[k] for k in ("casegen_credits_per_case", "judge_credits_per_run")
                                        if isinstance(credits.get(k), int)}}

def readiness(private, env, filename="provider-readiness.json"):
    inspect = command("docker", "image", "inspect", "--format", "{{.Id}} {{.Os}}/{{.Architecture}}", SHA, env=env)
    runtime = command("docker", "run", "--rm", "--network", "none", SHA, "sh", "-c",
                      "python -c 'import importlib.metadata; print(importlib.metadata.version(\"kuma-defuzex\"))'; "
                      "java -version 2>&1; sha256sum /workspace/my-agent.jar /workspace/requirement.md "
                      "/lesson/evaluate.py /lesson/java_session.py /lesson/preflight.py", env=env)
    rows = runtime.stdout.splitlines()
    image_matches = inspect.returncode == 0 and inspect.stdout.split()[:1] == [SHA]
    expected = {
        "/workspace/my-agent.jar": MANIFEST["historical_phase_d_final_image_jar_sha256"],
        "/workspace/requirement.md": MANIFEST["frozen_artifact_sha256"]["Stage3/course-demo/requirement.md"],
        **{f"/lesson/{name}": MANIFEST["frozen_artifact_sha256"][f"Stage3/course-demo/{name}"]
           for name in ("evaluate.py", "java_session.py", "preflight.py")},
    }
    hashes = {row.split()[1]: row.split()[0] for row in rows if re.match(r"^[a-f0-9]{64}\s", row)}
    same_runtime = image_matches and runtime.returncode == 0 and rows[0:1] == ["0.3.10"] and hashes == expected
    ready = {"checked_utc": datetime.now(timezone.utc).isoformat(), "image": inspect.stdout.strip(), "runtime": rows, "frozen_runtime_verified": same_runtime,
             "gemini": gemini_access(env.get("LLM_API_KEY")),
             "kuma": run_auth(env) if env.get("KUMA_API_KEY") else {"status": "credential unavailable"}}
    (private / "Logs" / filename).write_text(json.dumps(ready, indent=2) + "\n")
    print(f"Image verified={same_runtime}; Gemini metadata HTTP={ready['gemini'].get('http')}; "
          f"KUMA authentication exit={ready['kuma'].get('whoami_exit')}", flush=True)
    return ready


def run_offline(private, env, plan):
    for row in plan:
        mode = {"DIRECT_LOCAL_NO_MODEL": "no-model", "CONTROLLED_LOOPBACK": "fixture"}.get(row["Frozen Channel"])
        if mode:
            run_local(private, env, mode, row["Test ID"], 1, 1)
    run_local(private, env, "no-model", "BT-032-B", 1, 1)


def run_live(private, env, plan):
    planned = {row["Test ID"]: int(row["Planned Main Invocations"]) for row in plan
               if row["Frozen Channel"] == "DIRECT_LOCAL_LLM"}
    order = [f"BT-{number}" for number in PRIORITY]
    assert set(order) == planned.keys()
    misses = 0
    for ordinal in range(1, 4):
        for case_id in order:
            if ordinal > planned[case_id]:
                continue
            first = run_local(private, env, "live", case_id, ordinal, 1)
            failed = transient(first)
            if failed:
                # When the frozen runner exposes a rate-limit indication without a delay,
                # allow a full minute before its one permitted replacement.
                log = "".join(path.read_text(errors="replace") for path in
                              first.glob(".kuma/runs/*/submissions/step-*.json"))
                time.sleep(60 if re.search(r"HTTP 429|rate limit", log, re.I) else 5)
                retry = run_local(private, env, "live", case_id, ordinal, 2)
                failed = transient(retry)
            misses = misses + 1 if failed else 0
            if misses >= 3:
                print("Local live circuit opened after three consecutive provider-affected logical invocations.",
                      flush=True)
                return


def run_hosted(private, env, ready):
    if ready["kuma"].get("whoami_exit") != 0 or not ready["kuma"].get("expected_strategy_in_catalog"):
        print("Hosted replay skipped because course authentication or strategy verification failed.", flush=True)
        return
    original = {row["Slot"]: row for row in data_rows(C2 / "Official-KUMA-Results.csv") if row["Judge Status"]}
    preferred = list(dict.fromkeys([slot for slot in HOSTED if slot in original] + list(original)))
    consecutive = 0
    for slot in preferred:
        print(f"Hosted exact signed replay for original slot {slot}", flush=True)
        receipt = subprocess.run(["bash", str(REPO / "Stage3/Phase-D/Tools/run_hosted_replay.sh"), slot, "1"],
                                 env=env, check=False)
        directory = private / "Hosted-KUMA" / slot / "try-1"
        outage = transient(directory)
        consecutive = consecutive + 1 if outage or receipt.returncode else 0
        if consecutive >= 3:
            print("Hosted circuit opened after three consecutive infrastructure-affected replays.", flush=True)
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--gemini-env-file", type=Path)
    parser.add_argument("--kuma-key-file", type=Path)
    parser.add_argument("--channel", choices=("offline", "readiness", "live", "hosted"), required=True)
    args = parser.parse_args()
    private = args.evidence.resolve()
    env = {**os.environ, "C2_EVIDENCE": str(private), "C2_IMAGE": SHA}
    if args.channel == "offline":
        env.pop("LLM_API_KEY", None)
        env.pop("KUMA_API_KEY", None)
    else:
        for name, path, assignment in (("LLM_API_KEY", args.gemini_env_file, True),
                                       ("KUMA_API_KEY", args.kuma_key_file, False)):
            value = credential(name, path, assignment)
            if value:
                env[name] = value
    plan = data_rows(C2 / "Behavioral-Test-Results.csv")
    if args.channel == "offline":
        run_offline(private, env, plan)
    elif args.channel == "readiness":
        readiness(private, env, "provider-readiness-confirmed.json")
    else:
        ready = readiness(private, env) if args.channel == "live" else json.loads(
            (private / "Logs/provider-readiness.json").read_text())
        if not ready["frozen_runtime_verified"]:
            raise SystemExit("Pinned evaluation image did not match the frozen manifest.")
        if ready["gemini"].get("http") != 200:
            raise SystemExit("Gemini model/authentication preflight was unsuccessful.")
        if args.channel == "live":
            run_live(private, env, plan)
        else:
            run_hosted(private, env, ready)


if __name__ == "__main__":
    main()
