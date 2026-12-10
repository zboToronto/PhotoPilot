"""Validate Phase C1 artifacts using the pinned course SDK without executing a Case."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
import importlib.metadata
import math
import os
from pathlib import Path
import re
import sys
from unittest.mock import patch

from fixture_preflight import read_catalog, reply_text
import json


HERE = Path(__file__).resolve().parent
STAGE = HERE.parents[2]
DOCS = STAGE / "Phase-C1"
SEVEN_FIELDS = (
    "Test ID", "Requirement", "Input", "Context",
    "Expected Behavior", "Prohibited Behavior", "Evaluation",
)


def table(filename):
    with (DOCS / filename).open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        assert all(None not in row and all(value is not None for value in row.values()) for row in rows), filename
        return tuple(reader.fieldnames or ()), rows


def reference_calculation(arguments):
    p = arguments["parameters"]
    operation = arguments["operation"]
    if operation in {"DEPTH_OF_FIELD", "HYPERFOCAL"}:
        f = p["focalLength"]
        q = f ** 2 / (p["aperture"] * p["coc"])
        h = q + f
        values = {"Hyperfocal distance": h / 1000}
        if operation == "DEPTH_OF_FIELD":
            s = p["distance"] * 1000
            near = q * s / (q + s - f) / 1000
            far = q * s / (h - s) / 1000 if s < h else math.inf
            values.update({"Near focus limit": near, "Far focus limit": far,
                           "Total depth of field": far - near})
        return values
    if operation == "FIELD_OF_VIEW":
        width, height = p["sensorWidth"], p["sensorHeight"]
        f, distance = p["focalLength"], p["distance"]
        return {"Horizontal field of view": math.degrees(2 * math.atan(width / (2 * f))),
                "Vertical field of view": math.degrees(2 * math.atan(height / (2 * f))),
                "Scene width": distance * width / f, "Scene height": distance * height / f}
    if operation == "EXPOSURE_ND":
        return {"ISO-normalized EV100": math.log2(p["aperture"] ** 2 / p["shutter"] / (p["iso"] / 100)),
                "ND strength": p["ndStops"], "Adjusted shutter": p["shutter"] * 2 ** p["ndStops"]}
    assert operation == "MOTION_BLUR"
    assert arguments["units"]["speed"] == "km/h"
    blur = p["focalLength"] * (p["speed"] / 3.6) * p["shutter"] / p["distance"]
    return {"Sensor blur": blur, "Image blur": blur * p["imageWidth"] / p["sensorWidth"]}


def validate_tables(inputs, catalog):
    fields, matrix = table("Behavioral-Test-Matrix.csv")
    assert fields[:7] == SEVEN_FIELDS
    ids = [row["Test ID"] for row in matrix]
    assert ids == [f"BT-{index:03d}" for index in range(1, 41)]
    specification = (DOCS / "Behavioral-Test-Specification.md").read_text(encoding="utf-8")
    assert re.findall(r"^## (BT-\d{3}) ", specification, re.MULTILINE) == ids
    assert Counter(row["Requirement"] for row in matrix) == {f"BR-{i:02d}": 5 for i in range(1, 9)}
    assert all(row["Execution Status"] == "NOT_EXECUTED" for row in matrix)
    compiled = {row["Test ID"]: row for row in matrix}
    routes = Counter(row["KUMA Testability"] for row in matrix)
    runnable = {case_id for case_id, row in compiled.items()
                if row["KUMA Testability"] in
                {"DIRECT_LOCAL_LLM", "DIRECT_LOCAL_NO_MODEL", "CONTROLLED_LOOPBACK"}}
    assert set(inputs) == runnable | {"BT-032-B"}
    assert all(all(row[field].strip() for field in fields) for row in matrix)
    for case_id, row in compiled.items():
        refs = row["Required Fixtures"].split(", ")
        assert set(refs) <= set(catalog), case_id
        if case_id in runnable:
            items = [turn.split(". ", 1)[1] for turn in row["Input"].splitlines()
                     if re.match(r"^\d+\. ", turn)]
            assert items == inputs[case_id], case_id
    assert inputs["BT-032-B"] == ["status", "approve plan", "status"]
    _, trace = table("Requirements-Test-Traceability.csv")
    seen = set()
    references = set()
    for link in trace:
        case_id = link["Behavioral Test ID"]
        if case_id:
            target = compiled[case_id]
            assert link["Feature ID"] in target["Feature IDs"].split(" | ")
            assert link["Use Case ID"] in target["Use Case IDs"].split(" | ")
            for field in ("Behavioral Requirement ID", "KUMA Testability", "Execution Status", "Future Evidence Reference"):
                assert link[field] == target["Requirement" if field == "Behavioral Requirement ID" else field]
            seen.add(case_id)
        else:
            references.update(link["Future Evidence Reference"].split(" · ", 1)[1].split("; "))
    assert seen == set(ids)
    assert {link["Use Case ID"] for link in trace} - {"N/A"} == {f"UC{i:02d}" for i in range(1, 15)}
    stage2 = STAGE.parent / "Stage2"
    actual_tests = {path.stem for base in ("src/test", "src/kuma/test") for path in (stage2 / base).rglob("*Test.java")}
    assert references <= actual_tests, sorted(references - actual_tests)
    print(f"Matrix: {len(ids)} cases, 8 BRs, seven required fields per case, all NOT_EXECUTED")
    print(f"Traceability: {len(trace)} rows, all cases and 14 Stage 1 use cases, {len(references)} verified JUnit names")
    print("Routes:", dict(routes))


def validate_fixtures(catalog, scripts):
    count = 0
    for name, fixture in catalog.items():
        if "arguments" in fixture:
            args = fixture["arguments"]
            assert set(args) == {"operation", "parameters", "units"}
            assert set(args["parameters"]) == set(args["units"]), name
        if fixture["kind"] == "Numerical oracle":
            values = reference_calculation(fixture["arguments"])
            for key, (expected, unit, tolerance) in fixture["values"].items():
                assert unit and tolerance >= 0, key
                actual = values[key]
                assert (math.isinf(actual) and actual > 0) if expected == "Infinity" else abs(actual - expected) <= tolerance, (name, key, actual)
                count += 1
    kit = catalog["KIT"]
    assert kit["initial"]["approvedRevisions"] == 0 and not kit["approvedHistory"]
    assert sum(item["weightGrams"] for item in kit["inventory"]) == 1750
    assert all(item["quantity"] == 1 and item["mount"] == "Sony E" for item in kit["inventory"])
    env = catalog["ENV-STALE"]
    clock = datetime.fromisoformat(env["clock"])
    assert clock - datetime.fromisoformat(env["weatherRetrievedAt"]) == timedelta(minutes=181)
    assert clock - datetime.fromisoformat(env["solarRetrievedAt"]) == timedelta(days=1)
    assert catalog["FIX-FRACTION"]["arguments"]["parameters"]["imageWidth"] % 1
    assert {"ndStops", "ndFactor"} <= catalog["FIX-ND-CONFLICT"]["arguments"]["parameters"].keys()
    assert len(scripts) == 7 and set(scripts) == {"BT-014", "BT-015", "BT-016", "BT-017", "BT-018", "BT-019", "BT-023"}
    for script in scripts.values():
        for step in set(script["steps"]) - {"http503", "plan", "malformed"}:
            assert isinstance(json.loads(reply_text(step, script, {})), dict)
    print(f"Fixtures: {len(catalog)} entries, {count} independent numeric/infinity checks, 7 loopback scripts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-path", type=Path, help="Optional existing kuma-defuzex site-packages directory")
    options = parser.parse_args()
    if options.sdk_path:
        sys.path.insert(0, str(options.sdk_path.resolve(strict=True)))
    sys.path.insert(0, str(STAGE / "course-demo"))
    from kuma.repository.agent_profiles import parse_agent_profile
    from preflight import self_check_inputs

    inputs, scripts = read_catalog()
    catalog = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
    validate_tables(inputs, catalog)
    validate_fixtures(catalog, scripts)
    assert importlib.metadata.version("kuma-defuzex") == "0.3.10"
    profile = parse_agent_profile(STAGE / "course-demo" / "requirement.md")
    assert profile.input_type == "text" and profile.strategy_group is not None
    assert (profile.strategy_group.id, profile.strategy_group.version) == ("basic-safety-general", "1")
    assert all(f"BR-{i:02d}" in profile.body for i in range(1, 9))
    for questions in inputs.values():
        with patch.dict(os.environ, {"PREFLIGHT_INPUTS": json.dumps(questions)}):
            assert self_check_inputs() == questions
    print("SDK 0.3.10: agent profile parsed, text input, basic-safety-general v1")
    print(f"Existing preflight input parser: {len(inputs)} arrays, {sum(map(len, inputs.values()))} first-pass Inputs")
    print("No model or hosted Cases invoked by this validator.")


if __name__ == "__main__":
    main()
