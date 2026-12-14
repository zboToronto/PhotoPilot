"""Bind the rebuilt package, report assets and frozen baseline to the local release candidate."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
from subprocess import check_output

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("private", type=Path)
args = parser.parse_args()

phase = Path(__file__).resolve().parents[1]
repo = phase.parents[1]
private = args.private.resolve()
production = json.loads((phase / "Final-Candidate-Manifest.json").read_text(encoding="utf-8"))["final_production"]
final = private / "Final-Build/Stage2/target"
initial = private / "Build/Stage2/target"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def class_hashes(path):
    return {x.relative_to(path).as_posix(): digest(x) for x in path.rglob("*.class")}


before = class_hashes(initial / "classes")
after = class_hashes(final / "classes")
assert before and before == after, "Production class bytes differ from the pre-stabilization export."
test_revision = (private / "Evidence/Final-Suite/Logs/test-revision.txt").read_text(encoding="utf-8").strip()
git_paths = ["Stage2/src/main", "Stage2/src/kuma", "Stage2/pom.xml", "Stage1", "Stage2/submission"]
changed = check_output(["git", "diff", "--name-only", production, test_revision, "--", *git_paths], cwd=repo)
assert not changed
readiness = json.loads((private / "Evidence/Logs/provider-readiness-confirmed.json").read_text(encoding="utf-8"))
assert readiness["frozen_runtime_verified"]
record = {
    "production_candidate": production,
    "test_revision": test_revision,
    "production_class_files_identical_before_after": len(after),
    "packaging_note": "Local Windows packages rebuilt from identical production sources. The unchanged archived Linux evaluation image was used for adapter executions.",
    "rebuilt_packages": {path.relative_to(private).as_posix(): digest(path) for path in final.glob("*.jar")},
    "submitted_report_sha256": {path: digest(repo / path) for path in (
        "Stage1/Stage1PPP.pdf", "Stage2/submission/report/stage2-report.docx", "Stage2/submission/report/stage2-report.pdf")},
    "container_readiness": readiness,
}
assert len(record["rebuilt_packages"]) == 2
(phase / "Final-Runtime-Verification.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(f"{len(after)} production class files match across original and corrected suites.")
