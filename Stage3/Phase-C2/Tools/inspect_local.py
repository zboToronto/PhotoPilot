"""Read actual C2 submissions for oracle review. Leaves private evidence unchanged."""
import argparse
import json
from pathlib import Path
import re

OUTAGE = re.compile(
    r"Request could not be completed\. (?:The )?Gemini (?:service error \(HTTP (?:429|5\d\d)\)|request timed out|could not be reached|rate limit or quota exceeded)",
    re.I,
)
SECRET = re.compile(r"AIza[A-Za-z0-9_-]{35}|github_pat_[A-Za-z0-9_]+|sk-(?:proj-)?[A-Za-z0-9_-]{20,}")


def read_steps(folder):
    return [(path, json.loads(path.read_text(encoding="utf-8")))
            for path in sorted(folder.glob(".kuma/runs/*/submissions/step-*.json"))]


def spans(step):
    return step.get("extensions", {}).get("trace_evidence", {}).get("spans", [])


def attempt_rows(evidence):
    for file in sorted(evidence.glob("local/*/attempt-*/try-*/attempt.tsv")):
        case, ordinal, retry, mode, phase, started, finished, seconds, code = (
            file.read_text(encoding="utf-8").strip().split("\t")
        )
        folder = file.parent
        steps = read_steps(folder)
        yield {
            "case": case, "ordinal": int(ordinal), "retry": int(retry),
            "mode": mode, "phase": phase, "started": started, "finished": finished,
            "seconds": int(seconds), "code": int(code), "folder": folder, "steps": steps,
            "outage": mode == "live" and any(OUTAGE.search(str(doc.get("output", ""))) for _, doc in steps),
        }


def concise(step):
    out = SECRET.sub("[REDACTED]", str(step.get("output", "")))
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    marker = re.compile(
        r"\b(confirmed requirement:|reviewed gear profile:|approved plan revisions:|pending draft:|"
        r"depth of field|hyperfocal|scene width|field of view|shutter|ISO.normalized|"
        r"whole pixel|fallback|conflict|unverified|limitation|camera count|lens changes|"
        r"duration|start time|location|weight|cameraCount|lensCount|focalLength|aperture|"
        r"availability|weather|settings|strategy|limitations|no complete loadout)\b", re.I)
    keep = lines[:2] + [line for line in lines[2:] if marker.search(line)]
    return " | ".join(keep)


def print_row(row, full=False):
    role = "upstream outage" if row["outage"] else f"exit {row['code']}"
    print(f"=== {row['case']} {row['ordinal']}.{row['retry']} {row['mode']} ({role}) ===")
    for _, step in row["steps"]:
        out = SECRET.sub("[REDACTED]", str(step.get("output", ""))) if full else concise(step)
        print(step["input_id"], out)
        for span in spans(step):
            if span.get("name", "").startswith("execute_tool "):
                attrs = span.get("attributes", {})
                details = {k: v for k, v in attrs.items() if re.search(r"argument|result|error", k, re.I)}
                print("  ", span["name"], span.get("tool_content_status"),
                      SECRET.sub("[REDACTED]", json.dumps(details, ensure_ascii=False))[:1600])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    for row in attempt_rows(args.evidence):
        if not args.ids or row["case"] in args.ids:
            print_row(row, args.full)


if __name__ == "__main__":
    main()
