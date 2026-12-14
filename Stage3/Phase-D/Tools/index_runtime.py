"""Write or verify SHA-256 references to private Phase D runtime evidence."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("evidence", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--candidate")
parser.add_argument("--verify", action="store_true")
args = parser.parse_args()


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open("rb") as contents:
        for chunk in iter(lambda: contents.read(1024 * 1024), b""):
            digest.update(chunk)
    sha256 = digest.hexdigest()
    return {"path": path.relative_to(args.evidence).as_posix(),
            "bytes": path.stat().st_size, "sha256": sha256}


if args.verify:
    index = json.loads(args.output.read_text(encoding="utf-8"))
    for entry in index["files"]:
        path = args.evidence / entry["path"]
        if not path.is_file() or fingerprint(path) != entry:
            raise SystemExit(f"Mismatch: {entry['path']}")
    print(f"{len(index['files'])} Phase D evidence references verified")
else:
    if not args.candidate:
        parser.error("a production candidate is required when writing the index")
    files = [fingerprint(path) for path in sorted(args.evidence.rglob("*"))
             if path.is_file() and not path.name.endswith(".lock")
             and "/.kuma/requests/" not in "/" + path.relative_to(args.evidence).as_posix()]
    data = {
        "production_candidate": args.candidate,
        "evidence_root_local_to_course_workspace": "Stage3/Phase-D/Evidence",
        "archive_scope": "Private raw outputs and reports. SDK locks and request records are excluded.",
        "original_c2_evidence": "../Phase-C2/Runtime-Evidence-Index.json",
        "fingerprint_algorithm": "SHA-256",
        "files": files,
    }
    args.output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(files)} Phase D evidence references indexed")
