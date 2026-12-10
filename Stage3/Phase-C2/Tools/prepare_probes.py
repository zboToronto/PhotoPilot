"""Add C2 fixture probes to the copied test sources. Leaves the frozen checkout intact."""
import argparse
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
STAGE2 = TOOLS.parents[2] / "Stage2"
PROBES = {
    "BT-010": "environment/EnvironmentEvidenceTest.java",
    "BT-028": "matching/GearMatchingTest.java",
    "BT-034": "service/ReviewHistoryCitationTest.java",
    "BT-040": "gearimport/GearImportWorkflowTest.java",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("isolated_copy", type=Path)
    dst = parser.parse_args().isolated_copy.resolve(strict=True)
    if dst == STAGE2.resolve() or ".git" in {item.name for item in dst.iterdir()}:
        raise SystemExit("Point the probe installer at an isolated Maven source copy.")
    for case, name in PROBES.items():
        relative = Path("src/test/java/com/photopilot") / name
        source = (STAGE2 / relative).read_text(encoding="utf-8").rstrip()
        target = dst / relative
        if target.read_text(encoding="utf-8").rstrip() != source:
            raise SystemExit(f"Expected frozen source copy in {name}")
        if not source.endswith("}"):
            raise SystemExit(f"Cannot locate closing class brace in {name}")
        additions = (TOOLS / "probes" / f"{case}.java.inc").read_text(encoding="utf-8").rstrip()
        target.write_text(source[:-1] + "\n" + additions + "\n}\n", encoding="utf-8")
        print(f"{case} appended to isolated {name}")


if __name__ == "__main__":
    main()
