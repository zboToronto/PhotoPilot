"""Verify archived SHA-256 records, with separate counts for each evidence source."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repo", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
repo = args.repo.resolve()
stage = repo.parent
project = stage.parent
a = stage / "Phase-A-Evidence"
b = stage / "Phase-B2-Evidence"
groups = {}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verify(group, root, refs):
    references = list(refs)
    problems = []
    for name, expected in references:
        normalized = name.replace("\\", "/")
        file = root / normalized
        status = ("missing" if not file.is_file() else
                  "matched" if sha256(file.read_bytes()).hexdigest() == expected.lower() else "mismatch")
        if status != "matched":
            problems.append({"reference": normalized, "status": status})
    groups[group] = {"recorded_hashes": len(references), "matched": len(references) - len(problems),
                     "problems": problems}


verify("A original course template", project / "KUMA-Java",
       ((x["relativePath"], x["sha256"]) for x in load(a / "template-sha256.json")))
verify("A Docker run submissions", a,
       ((x["raw_submission"], x["raw_sha256"]) for x in load(a / "docker-evidence-verification.json")))
verify("A test working-copy template", a / "KUMA-Java",
       ((x["relativePath"], x["sha256"]) for x in load(a / "template-sha256.json")))
java_a_paths = ("KUMA-Java/course-demo/java-example/target/my-agent.jar", "KUMA-Java/course-demo/my-agent.jar")
java_a_expected = "00F67C219FAC1D131A67A13D11799A38AAF14BCB47E08A16287EBEF00F9C773C"
verify("A calculator packages", a, ((path, java_a_expected) for path in java_a_paths))
java_b_paths = ("Phase-B2-Final-Build/target/photopilot-0.1.0-SNAPSHOT-eval.jar",
                "Phase-B2-Checkout/Stage3/course-demo/my-agent.jar")
java_b_expected = "CD375DD0DFC73F55E8633C18EF103183A787B814C1E6A9D35B729D0240F1DB5D"
verify("B2 Windows and Docker input packages", stage, ((path, java_b_expected) for path in java_b_paths))
references = (a / "course-reference-sha256.log").read_text(encoding="utf-8-sig")
hashes = re.findall(r"^Hash\s*:\s*([A-F0-9]{64})", references, re.M)
files = ("Stage3-Instruction.pdf", "KUMA-Java/course-demo/KUMA-Guide.pdf",
         "KUMA-Java/course-demo/READ-ME-FIRST.txt")
assert len(hashes) == len(files)
verify("A instructor and KUMA references", project, zip(files, hashes))
verify("B2 runtime submissions", b,
       ((x["file"], x["sha256"]) for x in load(b / "Runtime-Evidence-Index.json")))
manifest = load(repo / "Stage3/Phase-C2/Baseline-Manifest.json")
verify("C1 assets frozen by C2", repo, manifest["frozen_artifact_sha256"].items())

d = repo / "Stage3/Phase-D"
didx = load(d / "Runtime-Evidence-Index.json")
verify("D runtime files", stage / "Phase-D/Evidence", ((x["path"], x["sha256"]) for x in didx["files"]))
c = repo / "Stage3/Phase-C2"
cidx = load(c / "Runtime-Evidence-Index.json")
refs = [entry for channel in ("local", "hosted") for run in cidx[channel] for entry in run["files"]]
refs += [run["evidence"] for run in cidx["product"] if run.get("evidence")] + cidx["build_and_infrastructure"]
verify("C2 runtime files", stage / "Phase-C2-Evidence", ((x["path"], x["sha256"]) for x in refs))
snapshot = (stage / "Phase-B1-Evidence/Repository-Snapshot.txt").read_text(encoding="utf-8-sig")
working = re.findall(r"^([A-F0-9]{64})  ((?:Stage2|docs)/.+)$", snapshot, re.M)
assert len(working) == 14
verify("Separate ProjectGit tracked user edits", project.parent / "ProjectGit",
       ((name, expected) for expected, name in working))
args.output.write_text(json.dumps(groups, indent=2) + "\n", encoding="utf-8")
for name, outcome in groups.items():
    print(f"{name}: {outcome['matched']}/{outcome['recorded_hashes']}")
raise SystemExit(any(outcome["problems"] for outcome in groups.values()))
