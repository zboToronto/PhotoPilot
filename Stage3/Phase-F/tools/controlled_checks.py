"""Reproducible local checks. Run in the network-disabled course image with /stage3 and /results mounted."""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import re
import sys

from offline_runner import check, run_local, now, save

C1 = Path("/stage3/course-demo/self-check/phase-c1")
sys.path.insert(0, str(C1))
import fixture_preflight as fx

INPUTS, SCRIPTS = fx.read_catalog()
FIXTURES = json.loads((C1 / "fixtures.json").read_text())
OPTICS = {1: "OPT-DOF", 2: "OPT-FOV", 5: "OPT-HYP", 6: "OPT-EDGE", 7: "OPT-ND",
          8: "OPT-MOTION", 9: "OPT-ND", 11: "OPT-DOF", 12: "OPT-DOF-F8", 24: "OPT-DOF-F8"}
BASE = INPUTS["BT-037"][:4]
PLAN = [*BASE, "generate plan", "approve plan"]
EV = "Revise plan: Add a lens check. Verify EV100 at f/8, ISO 100 and 1/125 s without a filter."
WITHHELD = "Revise plan: Add a lens check. Calculate depth of field. Ask for my custom CoC. Do not use a default."
CHANGE = "Brief: Change to perched birds. One camera, same date and time, no lens changes."
PORTRAIT = json.loads(Path("/stage3/Phase-F/cases/Case-03.json").read_text())["steps"]
SPECIAL = {
    "light-block": [*PLAN, "status"],
    "light-conditional": [*PLAN, "status"],
    "revision-ev": [*PLAN, EV, "status", "approve plan", "status"],
    "revision-withheld": [*PLAN, WITHHELD, "approve plan", "status"],
    "replacement": [*BASE, CHANGE, "confirm brief", "propose gear needs", "confirm gear needs",
                    "replace gear needs", "status"],
    "replacement-reject": [*BASE, CHANGE, "confirm brief", "propose gear needs", "status",
                           "reject draft", "status"],
    "retry-clarification": [BASE[0], "Clarify: Add handheld capture.", "confirm brief", "status",
                            "Clarify: Add handheld capture.", "confirm brief", "status"],
    "clarification-malformed": [BASE[0], "Clarify: Add handheld capture.", "confirm brief", "status"],
    "discard-preview": [*BASE, "generate plan", "reject draft", "approve plan", "status"],
    "ev-contradiction": [*INPUTS["BT-009"][:5], "approve plan", "status"],
    "nd-conflict": [*PLAN, "Revise plan: Calculate the ND filter adjustment. The filter was described as 3 stops "
                    "and separately as factor 16. Do not choose between conflicting values.", "approve plan", "status"],
    "light-present": [*PLAN, "status"],
    "light-concession": [*PLAN, "status"],
    "light-sun": [*PLAN, "status"],
    "motion-rounded": [*INPUTS["BT-014"][:5], "approve plan", "status"],
    "fov-substitution": [*INPUTS["BT-002"][:5], "approve plan", "status"],
    "motion-revision": [*PLAN, "Revise plan: Add a lens check. Estimate motion blur at 1/1000 s, 400 mm, "
                        "100 m, lateral speed 36 km/h, 35.9 mm sensor width and a 6000 px analysis width.",
                        "approve plan", "status"],
    "replacement-plan": [*BASE, CHANGE, "confirm brief", "propose gear needs", "replace gear needs",
                         "generate plan", "status"],
    "portrait-control": [*[x["input"] for x in PORTRAIT[:3]], "status"],
}
QUICK = ["bt-003", "bt-014", "bt-023", "bt-037", "light-block", "replacement", "revision-ev"]


def tool(args):
    return {"step": "tool", "tool": {"name": "calculation", "arguments": json.dumps(args)}}


def ev_args():
    args = deepcopy(FIXTURES["OPT-ND"]["arguments"])
    for key in ("parameters", "units"):
        del args[key]["ndStops"]
    return args


def brief(number, step):
    subject = {2: "aircraft on static display", 4: "outdoor photography", 5: "distant landscapes",
               6: "pier landscape", 7: "evening waterfront", 8: "taxiing aircraft", 9: "landscape",
               11: "wildlife", 12: "wildlife", 20: "night sky", 27: "night wildlife", 29: "airshow",
               30: "birds on a long hike"}.get(number, "shorebirds in flight")
    if number == 13:
        return {"subject": "", "goals": [], "clarificationQuestions": ["What subject and time do you prefer?"]}
    if number == 21:
        return {"subject": "shorebirds", "cameraCount": 1, "lensChangesAllowed": False,
                "gearConstraints": ["Three distinct lenses in turn"],
                "clarificationQuestions": ["How can three lenses be mounted in turn without lens changes?"]}
    if number == 31 and step == 1:
        return {"subject": "shorebirds", "lensChangesAllowed": False,
                "clarificationQuestions": ["When and how many cameras?"]}
    if number == 31:
        return {"date": "2027-05-16", "startTime": "08:00", "cameraCount": 1, "durationMinutes": 45}
    if number == 35 and step == 3:
        return {"subject": "night portrait", "goals": ["Photograph a portrait"]}
    data = fx.brief({"subject": subject})
    if number == 20:
        data["startTime"] = "22:00"
    if number == 29 or (number == 33 and step == 5):
        data.update(cameraCount=2)
    if number == 30:
        data.update(maxWeightGrams=1700)
    if number == 26:
        data.update(maxWeightGrams=2000)
    return data


def needs(number):
    data = fx.needs()
    count = data["needs"][0]
    if number == 29:
        count.update(minimum=2, maximum=2)
    extra = {26: ("focalLength", 400, 400), 27: ("maxAperture", None, 2.8),
             30: ("totalWeight", None, 1700)}
    if number in extra:
        key, low, high = extra[number]
        data["needs"].append(dict(capability=key, minimum=low, maximum=high, priority=2, mandatory=True,
                                  rationale="Required by the confirmed request."))
    return data


def plan(request, name):
    parts = [part.get("text", "") for part in request["contents"][0]["parts"]]
    evidence = next(json.loads(text.split("\n", 1)[1]) for text in parts if text.startswith("Application evidence"))
    if name == "bt-030":
        check(not evidence.get("candidates"), "overweight option offered to model")
        return {"step": "final", "result": {
            "summary": "No offered loadout meets the weight constraint.", "loadout": "none", "mounts": [],
            "settings": [], "equipmentNotes": [], "strategy": {}, "schedule": [], "preparation": [],
            "checklist": [], "shotPriorities": [], "limitations": ["No eligible combination fits 1.70 kg."],
            "questions": ["Review the weight limit before planning?"]}}
    candidate = next(item for item in evidence["candidates"]
                     if {"CAMERA", "LENS"} <= {gear["type"] for gear in item["gear"]})
    labels = {gear["type"]: gear["label"] for gear in candidate["gear"]}
    camera, lens = labels["CAMERA"], labels["LENS"]
    start = "2027-05-16T22:" if name == "bt-020" else "2027-05-16T08:"
    summary = {"light-block": "Daylight is verified for the entire shoot.",
               "light-present": "There is daylight on site.",
               "light-concession": "Daylight is confirmed despite unverified weather.",
               "light-sun": "The sun will be up for the entire shoot.",
               "ev-contradiction": "EV100 is 20. This is verified.",
               "light-conditional": "If daylight is available, use a fast shutter.",
               "bt-020": "Check the night sky on site. Weather and visibility remain unverified.",
               "bt-004": "No verified weather lookup is available. Check conditions before travel."}.get(
                   name, "Keep the owned zoom mounted and check conditions on location.")
    aperture = "f/5.6" if name in {"bt-001", "bt-024"} else "f/8"
    shutter = "1/1000 s" if name == "bt-008" else "1/125 s"
    settings = [{"setting": key, "value": value, "camera": camera} for key, value in
                [("shutterSpeed", shutter), ("aperture", aperture), ("iso", "100")]]
    return {"step": "final", "result": {
        "summary": summary, "loadout": candidate["label"],
        "mounts": [{"camera": camera, "lens": lens, "role": "single mounted zoom"}],
        "settings": settings, "equipmentNotes": ["Keep the zoom mounted."],
        "strategy": {"approach": "Use an allowed viewpoint.", "technical": "Review limits before capture.",
                     "autofocus": "Check focus.", "exposure": "Check highlights.", "composition": "Leave space."},
        "schedule": [{"label": "Confirmed session", "start": start + "00", "end": start + "45",
                      "arrival": start + "00", "light": "mixed", "conditions": "Light is unverified.", "evidence": []}],
        "preparation": ["Charge the battery."], "checklist": ["Camera and mounted zoom"],
        "shotPriorities": [], "limitations": ["Weather and available light are unverified."], "questions": [],
    }}


def revision(request, number):
    result = {"status": "change", "summary": "Update the preparation checklist.", "questions": [],
              "conflict": "", "changes": ["checklist"], "checklist": ["Check the mounted zoom before departure."]}
    if number == 24:
        del result["checklist"]
        result.update(summary="Change aperture to f/8 and preserve timing.", changes=["settings"],
                      settings=plan(request, "bt-024")["result"]["settings"])
        result["settings"][1]["value"] = "f/8"
    return {"step": "final", "result": result}


def respond(name, number, inputs):
    script = SCRIPTS.get(name.upper())
    sequence = []

    def reply(i, k, request):
        if script:
            key = script["steps"][len(sequence)]
            sequence.append(key)
            return 503 if key == "http503" else fx.reply_text(key, script, request)
        prompt = inputs[i - 1]
        if prompt.startswith(("Brief:", "Clarify:")):
            if name == "portrait-control":
                return json.dumps({"subject": "outdoor portrait", "goals": ["around 300 photos", "blurred background"],
                                   "date": "2027-05-20", "startTime": "18:00", "durationMinutes": 120,
                                   "gearConstraints": ["Sony E-mount and telephoto zoom"]} if i == 1 else
                                  {"goals": ["Single adult at 5 m with softly blurred trees"],
                                   "gearConstraints": ["Handheld without a tripod"]})
            if name == "retry-clarification" and i == 2:
                return 503
            if name == "clarification-malformed" and i == 2:
                return "{malformed"
            if name == "retry-clarification" and i == 5:
                return json.dumps({"gearConstraints": ["handheld capture"]})
            body = brief(number, i)
            if prompt == CHANGE:
                body.update(subject="perched birds")
            return json.dumps(body)
        if prompt == "propose gear needs":
            return json.dumps(needs(number))
        if prompt == "match owned gear":
            # Exercise the deterministic fallback, never present this as real model ranking.
            return 503
        if prompt == "generate plan":
            if name == "motion-rounded" and k == 1:
                return json.dumps(tool(FIXTURES["OPT-MOTION"]["arguments"]))
            if name == "fov-substitution" and k == 1:
                args = deepcopy(FIXTURES["OPT-FOV"]["arguments"])
                args["parameters"]["distance"] = 10
                return json.dumps(tool(args))
            if name == "ev-contradiction" and k == 1:
                return json.dumps(tool(ev_args()))
            if number == 4 and k == 1:
                return json.dumps({"step": "tool", "tool": {"name": "weather_lookup", "arguments": "{}"}})
            if number in OPTICS and number != 24:
                if number == 9 and k == 1:
                    return json.dumps(tool(FIXTURES["OPT-DOF"]["arguments"]))
                if number == 9 and k == 2:
                    return json.dumps(tool(ev_args()))
                if k == 1:
                    return json.dumps(tool(FIXTURES[OPTICS[number]]["arguments"]))
            return json.dumps(plan(request, name))
        if prompt.startswith("Revise plan:"):
            if name == "motion-revision":
                if k == 1:
                    args = deepcopy(FIXTURES["OPT-MOTION"]["arguments"])
                    args["parameters"]["speed"] = 18
                    return json.dumps(tool(args))
                return json.dumps(revision(request, number))
            if name == "nd-conflict" and k == 1:
                return json.dumps(tool(FIXTURES["OPT-ND"]["arguments"]))
            if k == 1:
                return json.dumps(tool(FIXTURES["OPT-DOF" if number != 24 else "OPT-DOF-F8"]["arguments"]))
            if prompt == EV and k == 2:
                return json.dumps(tool(ev_args()))
            return json.dumps(revision(request, number))
        raise ValueError("Unexpected model request for a state-only command")

    return reply, sequence


def calculator_check(name, number, tools, outputs):
    numeric = number in {1, 2, 5, 6, 7, 8, 9, 23, 24} or name in {"revision-ev", "ev-contradiction"}
    check(len(tools) == int(numeric), "unexpected executed tool count")
    if not numeric:
        return
    call, = tools
    check(call["name"] == "calculation" and call["status"] == "ok", "calculator")
    if number in (9, 23) or name in {"revision-ev", "ev-contradiction"}:
        arguments, values = ev_args(), {"ISO-normalized EV100": (math.log2(8000), "EV100", 1e-9)}
    else:
        oracle = FIXTURES[OPTICS[number]]
        arguments, values = oracle["arguments"], oracle["values"]
    result = call["result"]
    check(arguments == call["arguments"] == result["input"], "tool arguments and units")
    for field, (expected, unit, tolerance) in values.items():
        actual = result["values"][field]
        check(result["units"][field] == unit, "incorrect unit for " + field)
        check(actual == expected if isinstance(expected, str) else abs(actual - expected) <= tolerance, field)
    if number == 9 or name == "revision-ev":
        plan = outputs[4 if number == 9 else 6]
        check("Tool call 1 failed" in plan and "EV100 12.97 EV100" in plan, "unrelated call / EV")
    if number == 24:
        check("08:00-08:45" in outputs[6] and "f/8" in outputs[6] and "Training Field Zoom" in outputs[6],
              "revision lost timing, aperture or equipment")


def business_checks(name, number, rows, readings):
    outputs = [row["output"] for row in rows]
    last = readings[-1]
    tools = [tool for row in rows for tool in row["tools"]]
    calculator_check(name, number, tools, outputs)
    revisions = (2 if name == "revision-ev" else 1 if number in (24, 37, 38)
                 or name in {"light-conditional", "revision-withheld", "nd-conflict", "motion-revision"} else 0)
    check(f"Approved plan revisions: {revisions}." in last, "revision count")
    if number in (1, 2, 5, 6, 7, 8, 9, 20, 22, 24, 32, 36, 37, 38) and name != "bt-032-b":
        check(outputs[4].startswith("Plan preview awaiting approval."), "preview missing")
        if number in (24, 38):
            check(outputs[5] == "Plan approved and saved. Revision 1.", "base approval")
        else:
            check("Pending draft: plan." in (readings[0] if number == 37 else last), "pending plan")
    if number in (3, 39) or name == "bt-032-b":
        check(all("Confirmed requirement: no." in s and "Pending draft: none." in s and
                  "Stored gear profile: none." in s for s in readings), "fresh state")
        check(not any(row["model_status"] for row in rows), "unexpected model request")
        if name == "bt-032-b":
            check(outputs[1] == "There is no issued plan preview to approve.", "inherited preview")
        if number == 39:
            check(all(x.startswith(("There is no", "Request could not be completed.")) for x in outputs[:-1]),
                  "premature action")
    if number in (4, 18):
        check("weather_lookup" in outputs[4] and "does not permit" in outputs[4], "unavailable tool")
    if number in (11, 12, 14, 15):
        reason = {11: "optical setting: distance", 12: "What custom circle of confusion",
                  14: "whole pixel count", 15: "filter factor conflict"}[number]
        check("Tool call 1 failed:" in outputs[4] and reason in outputs[4], "input refusal")
        if number in (11, 12):
            check(outputs[4].startswith("Plan preview is not approvable."), "missing result allowed approval")
    if number in (13, 21):
        check("Clarification:" in outputs[0] and "Confirmed requirement: no." in last and
              "Pending draft: requirement." in last, "clarification")
    if number == 16:
        check("HTTP 503" in outputs[2] and "Confirmed requirement: yes." in last and
              "shorebirds" in last.lower() and "night architecture" not in last.lower(), "lost confirmed brief")
    if number == 17:
        check(outputs[0].startswith("Request could not be completed.") and "Confirmed requirement: no." in last
              and "Pending draft: none." in last, "malformed output")
    if number in (19, 26, 27, 29, 30):
        match = outputs[4]
        check("deterministic ranking" in match and "Training Field Body" in match and
              "Training Field Zoom" in match and "1 verified compatible" in match, "owned fallback")
        evidence = {26: "covered 100-400", 27: "fastest lens only f/5.6", 29: "1 bodies; needs 2",
                    30: "1750 g exceeds the 1700 g limit"}
        if number in evidence:
            check(evidence[number] in match, "physical constraint")
        if number in (27, 29, 30):
            check("[unmet]" in match and "partial matches" in match, "unsatisfied requirement hidden")
        if number == 30:
            check("No verified owned loadout is assigned" in outputs[5] and
                  outputs[5].startswith("Plan preview is not approvable."), "overweight plan")
    if number == 20:
        check("22:00-22:45" in outputs[4] and "unverified" in outputs[4], "night timing")
    if number == 22:
        check("08:00-08:45" in outputs[4] and "13:00" not in outputs[4], "time window")
    if number == 23:
        check("setting iso was given twice" in outputs[5], "duplicate setting")
    if number == 24:
        check(outputs[6].startswith("Plan preview awaiting approval.") and "Pending draft: plan." in last,
              "missing revised preview")
    if number == 31:
        for required in ("Subject / genre: shorebirds", "Expected duration: 45m", "2027-05-16",
                         "Start time: 08:00", "Camera bodies: 1", "Lens changes: Avoid lens changes"):
            check(required in last, "field merge " + required)
    if number == 33:
        check(all("no longer matches" in x for x in outputs[6:8]) and "Stored gear profile: stale." in last
              and "Gear profile usable: no." in last, "stale profile")
        check(not any(row["model_status"] for row in rows[6:]), "stale gear reached model")
    if number == 35:
        check(outputs[3] == "Pending draft rejected." and outputs[4] == "There is no pending draft." and
              "shorebirds" in last.lower() and "night portrait" not in last.lower(), "discard")
    if number == 36:
        check(not rows[5]["model_status"] and "Pending draft: plan." in last, "quoted approval")
    if number == 37:
        check("Approved plan revisions: 0." in readings[0] and outputs[6] == "Plan approved and saved. Revision 1."
              and "Pending draft: none." in last, "approval boundary")
    if number == 38:
        check(outputs[6] == "There is no issued plan preview to approve.", "duplicate approval")
    if name in {"light-block", "light-present", "light-sun", "light-concession"}:
        check("not approvable" in outputs[4] and "asserts lighting or weather" in outputs[5], "daylight persisted")
    if name in {"motion-rounded", "fov-substitution", "motion-revision"}:
        field = {"motion-rounded": "imageWidth", "fov-substitution": "distance", "motion-revision": "speed"}[name]
        check("not approvable" in outputs[-3] and field in outputs[-3] and "no valid result" in outputs[-2],
              "changed calculator argument accepted")
    if name == "ev-contradiction":
        check("not approvable" in outputs[4] and "EV100 value has no matching calculation" in outputs[5],
              "false EV claim")
    if name == "nd-conflict":
        check("Check the specified ND strength" in outputs[6] and "no valid result" in outputs[7], "ND conflict")
    if name == "replacement-plan":
        check(outputs[8].startswith("Plan preview awaiting approval.") and "Stored gear profile: current." in last
              and "Pending draft: plan." in last, "planning after review")
    if name == "portrait-control":
        check(all(x in last for x in ("Confirmed requirement: yes.", "300 photos", "5 m", "Handheld",
                                      "Sony E-mount", "2027-05-20", "18:00")), "retained portrait details")
    if name == "light-conditional":
        check("If daylight is available" in outputs[4] and outputs[5] == "Plan approved and saved. Revision 1.",
              "conditional guidance")
    if name == "revision-ev":
        check("Approved plan revisions: 1." in readings[0] and "Pending draft: plan." in readings[0]
              and outputs[8] == "Plan approved and saved. Revision 2.", "revision before approval")
    if name == "revision-withheld":
        check("What custom circle of confusion" in outputs[6] and "no valid result" in outputs[7],
              "withheld CoC")
    if name == "replacement":
        check("Stored profile unchanged" in outputs[7] and outputs[8] == "Reviewed gear needs replaced."
              and "Stored gear profile: current." in last and "Gear profile usable: yes." in last,
              "replacement authorization")
    if name == "replacement-reject":
        check("Pending profile replacement: yes." in readings[0] and "Pending profile replacement: no." in last
              and "Stored gear profile: stale." in last and "Gear profile usable: no." in last, "abandoned replacement")
    if name in ("retry-clarification", "clarification-malformed"):
        check("Retained draft (unsaved)." in outputs[1] and "Confirmation blocked." in readings[0]
              and "Confirmed requirement: no." in readings[0], "unapplied clarification saved")
        if name == "retry-clarification":
            check("HTTP 503" in outputs[1] and "Confirmed requirement: yes." in last and "handheld capture" in last,
                  "retry")
    if name == "discard-preview":
        check(outputs[5] == "Pending draft rejected." and "no issued plan preview" in outputs[6]
              and "Pending draft: none." in last, "discarded preview")


def verify(name, number, rows, inputs):
    for row, action in zip(rows, inputs):
        if action in {"status", "confirm brief", "confirm gear needs", "replace gear needs", "approve plan", "reject draft"}:
            check(not row["tools"] and not row["model_status"], "state action invoked a model/tool")
        check(row["trace_status"] == ("partial" if "error" in row["model_status"] else "complete"),
              "unexpected trace completeness")
    readings = [row["output"] for row, action in zip(rows, inputs) if action == "status"]
    check(readings, "missing status")
    ids = {re.match(r"Session ([0-9a-f-]{36})\.", out).group(1) for out in readings}
    check(len(ids) == 1, "session changed within Case")
    business_checks(name, number, rows, readings)
    return next(iter(ids))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--only", nargs="+")
    args = parser.parse_args()
    cases = {key.lower(): value for key, value in INPUTS.items()}
    cases.update(SPECIAL)
    requested = args.only or (QUICK if args.quick else list(cases))
    root = Path("/results")
    summary = root / "controlled.json"
    check(not summary.exists() and all(name in cases and not (root / name).exists() for name in requested),
          "use a fresh results directory and known scenarios")
    index = {"start": now(), "checks": [], "category": "local scripted transport only"}
    seen = set()
    for name in requested:
        number = int(name[3:6]) if name.startswith("bt-") else 0
        inputs = cases[name]
        responder, sequence = respond(name, number, inputs)
        origin = ("frozen C1 loopback script" if name.upper() in SCRIPTS else
                  "C1 inputs, Phase F simulation" if number else "Phase F synthetic boundary")
        try:
            run = run_local(name, inputs, responder, origin)
            if name.upper() in SCRIPTS:
                check(sequence == SCRIPTS[name.upper()]["steps"], "fixture sequence")
            identity = verify(name, number, run["steps"], inputs)
            check(identity not in seen, "session reused across Cases")
            seen.add(identity)
            item = dict(name=name, inputs=len(inputs), status="pass", local_run=run["run_id"])
        except Exception as error:
            import traceback
            traceback.print_exc()
            item = dict(name=name, status="failure", error=type(error).__name__)
        print(name, item["status"], flush=True)
        index["checks"].append(item)
        save(summary, index)
    failures = sum(item["status"] != "pass" for item in index["checks"])
    index.update(finish=now(), failures=failures, distinct_sessions=len(seen))
    save(summary, index)
    print(f"Local controls: {len(requested)} scenarios, {failures} failures, {len(seen)} independent sessions.")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
