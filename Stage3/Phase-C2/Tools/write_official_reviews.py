"""Render read-only independent reviews alongside the original hosted outcomes."""
import argparse
from pathlib import Path

from collect_results import TOOLS, hosted_records, load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    reviews = load(TOOLS / "official-reviews.json")
    official = hosted_records(args.evidence, reviews)
    complete = [row for row in official if row["Lifecycle"] != "Incomplete"]
    lines = ["# Official hosted KUMA Case reviews", "",
             f"**{len(complete)} of 10 required distinct official Cases have a retrieved final report.**",
             "Nine original logs show `report_ready`. Case 04 has a same-operation recovery. See the [technical record](../Phase-F/cases/README.md).",
             "The Judge's original status is retained separately from the independent scope and behavioral assessment.",
             "Full generated Inputs, matching transcripts and trace references are in the local evidence directories.",
             "See [Official-KUMA-Results.csv](Official-KUMA-Results.csv) and [Runtime-Evidence-Index.json](Runtime-Evidence-Index.json).", ""]
    for number, row in enumerate(complete, start=1):
        detail = reviews.get(row["Slot"], {})
        lines += [
            f"## {number:02d} — {row['Title']}", "",
            f"**Run** `{row['Run ID']}` · **Slot** {row['Slot']} · **Inputs** {row['Retained Inputs']}/{row['Generated Inputs']}",
            f"**Judge** `{row['Judge Status']}` · **Independent verdict** `{row['Independent Verdict']}` · **Retrieval** {row['Report Retrieval']}",
            "", f"**Requirement and expected behavior** {row['Related BR']}. {detail.get('expected', '')}",
            "", f"**Judge findings** {row['Judge Findings'] or 'No issue message was published.'}",
            "", f"**Observed behavior and assessment** {row['Independent Assessment']}",
            "", f"Evidence directory `{row['Evidence Directory']}`.", "",
        ]
    lines += ["## Incomplete attempts", ""]
    for row in official:
        if row["Lifecycle"] == "Incomplete":
            lines += [f"- Slot {row['Slot']} · {row['Retained Inputs']} retained Inputs · {row['Independent Assessment']} Evidence `{row['Evidence Directory']}`."]
    (TOOLS.parent / "Official-Case-Reviews.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
