"""Prepare a disposable test-only build of the C2/E or extra desktop probes. Run from a clean checkout."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import shutil


ROOT = Path(__file__).resolve().parents[3]
PROBES = {
    "environment/EnvironmentEvidenceTest": "Phase-C2/Tools/probes/BT-010",
    "matching/GearMatchingTest": "Phase-C2/Tools/probes/BT-028",
    "gearimport/GearImportWorkflowTest": "Phase-C2/Tools/probes/BT-040",
    "discovery/F02WorkflowTest": "Phase-E/Tools/Discovery-Misplaced-Model-Proposal",
    "requirement/RequirementWorkflowTest": "Phase-E/Tools/Explicit-Quoted-Product-Brief",
}
DESKTOP = {
    "discovery/DiscoveryWizardCliTest": "Phase-F/probes/Wizard-Review",
    "ui/gui/GearImportGuiTest": "Phase-F/probes/Duplicate-Consent",
}


def prepare(destination, desktop=False):
    if destination.is_relative_to(ROOT) or destination.exists():
        raise SystemExit("Supply a new directory outside the checkout.")
    source = ROOT / "Stage2"
    destination.mkdir(parents=True)
    for folder in ("src", "third-party/exiftool", ".mvn/wrapper"):
        shutil.copytree(source / folder, destination / folder)
    for path in ("pom.xml", "mvnw", "mvnw.cmd", ".mvn/maven.config"):
        shutil.copy2(source / path, destination / path)
    tests = destination / "src/test/java/com/photopilot"
    selection = [] if desktop else ["ReviewHistoryCitationTest#c2Bt034RejectsAnOlderShutterAsCurrentAndIgnoresNightHistory"]
    for test, fragment in (DESKTOP if desktop else PROBES).items():
        target = tests / (test + ".java")
        text = target.read_text(encoding="utf-8").rstrip()
        addition = (ROOT / "Stage3" / (fragment + ".java.inc")).read_text(encoding="utf-8").rstrip()
        methods = re.findall(r"@Test\s+void\s+(\w+)\(", addition)
        if len(methods) != 1 or methods[0] in text or not text.endswith("}"):
            raise SystemExit("Unrecognized test layout in " + test)
        target.write_text(text[:-1] + "\n" + addition + "\n}\n", encoding="utf-8", newline="\n")
        selection.append(target.stem + "#" + methods[0])
    for folder in ("src/main", "src/kuma/java"):
        for path in (source / folder).rglob("*"):
            if path.is_file() and sha256(path.read_bytes()).digest() != sha256(
                    (destination / path.relative_to(source)).read_bytes()).digest():
                raise SystemExit("Production source mismatch.")
    return "-Dtest=" + ",".join(selection)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--desktop", action="store_true", help="Select two supplemental GUI/CLI checks instead")
    args = parser.parse_args()
    print(prepare(args.destination.resolve(), args.desktop))
