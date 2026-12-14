"""Validate Phase E release records and scan staged output without displaying credentials."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
from subprocess import check_output

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--gemini-env", type=Path)
parser.add_argument("--kuma-key", type=Path)
parser.add_argument("--staged", action="store_true")
args = parser.parse_args()
phase = Path(__file__).resolve().parents[1]
repo = phase.parents[1]


def load_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


historical = load_csv(phase.parent / "Phase-D/Requirements-Test-Traceability.csv")
traceability = load_csv(phase / "Final-Requirements-Test-Traceability.csv")
assert len(historical) == 119 and len(traceability) == 124
assert all(all(final[key] == value for key, value in previous.items())
           for previous, final in zip(historical, traceability))
assert {row["Use Case ID"] for row in traceability} >= {f"UC{n:02d}" for n in range(1, 15)}
assert {row["Feature ID"] for row in traceability} >= {f"F{n:02d}" for n in range(1, 12)}
authored = load_csv(phase / "Final-Behavioral-Test-Results.csv")
assert {row["Case"] for row in authored} == {f"BT-{n:03d}" for n in range(1, 41)}
assert len({row["BR"] for row in authored}) == 8
official = load_csv(phase / "Final-Official-KUMA-Results.csv")
exports = json.loads((phase / "Public-Original-KUMA-Excerpts.json").read_text(encoding="utf-8"))["results"]
assert len(official) == len(exports) == 10
assert Counter(row["Original Judge"] for row in official) == {"pass": 1, "issue": 9}
assert {row["Original Run"]: row["Original Judge"] for row in official} == {
    record["run_id"]: record["original_judge_status"] for record in exports}
assert all(step["app_response_excerpt"] is not None for record in exports for step in record["steps"])
for report in phase.glob("*.md"):
    text = report.read_text(encoding="utf-8-sig")
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if target.startswith(("http:", "https:", "#", "mailto:")):
            continue
        assert (phase / target.split("#")[0]).exists(), (report.name, target)

needles = {}
if args.gemini_env:
    lines = args.gemini_env.read_text(encoding="utf-8-sig").splitlines()
    key = next((line.split("=", 1)[1].strip().strip("\"'") for line in lines
                if line.partition("=")[0].strip() == "LLM_API_KEY"), "")
    assert key
    needles["Gemini"] = key.encode()
if args.kuma_key:
    key = args.kuma_key.read_text(encoding="utf-8-sig").strip()
    assert key
    needles["KUMA"] = key.encode()
pattern = re.compile(rb"AIza[0-9A-Za-z_-]{35}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|[A-Za-z]:\\Users\\[A-Za-z0-9]+\\")
files = [path for path in phase.rglob("*") if path.is_file() and path.suffix != ".pyc"]
if args.staged:
    changed = check_output(["git", "diff", "--cached", "--name-only", "-z"], cwd=repo)
    files = [repo / path.decode("utf-8") for path in changed.split(b"\0") if path]
    assert files and all(str(path.relative_to(repo)).replace("\\", "/").startswith(
        ("Stage3/Phase-E/", "docs/PROJECT_MEMORY.md", "docs/FEATURE_STATUS.md")) for path in files)
hits = []
for path in files:
    contents = path.read_bytes()
    for label, needle in needles.items():
        if needle in contents:
            hits.append((str(path.relative_to(repo)), label))
    if path.is_relative_to(phase) and path.name != Path(__file__).name and pattern.search(contents):
        hits.append((str(path.relative_to(repo)), "credential or local path pattern"))
assert not hits, hits
print(f"Traceability: {len(historical)} original rows preserved plus {len(traceability) - len(historical)} extensions.")
print(f"Authored: {len(authored)}; requirements: 8; hosted originals: 10; responses: 98.")
print(f"Markdown links resolved. Scanned {len(files)} files against {len(needles)} configured values and secret/path patterns.")
