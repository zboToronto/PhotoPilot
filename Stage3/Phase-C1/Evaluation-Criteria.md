# Evaluation criteria

Version 1.0 · 2026-12-10

## Record per attempt

Record the test ID or generated KUMA run ID, attempt number, applicable requirement, application commit, profile hash, image ID, SDK, model, strategy version and step limit. Retain exact inputs and relevant turn IDs, the actual response, attributable tool and model evidence, and before/after status. For a local fixture, record the expected and delivered transport steps. Give the reviewer, outcome, decisive evidence and scope of uncertainty. No evidence path is populated by the planned CSV references.

## Apply the oracle

1. Confirm the image, case state, fixture, user role, target Input and prerequisite steps. If an agent error in an earlier step prevents a required setup, record that error and the downstream limitation. Classify an independently documented infrastructure failure separately.
2. Apply all case-specific objective checks. Use tool operation, numeric values with documented units, membership, quantity and compatibility, draft flags, and before/after counts. Inspect real persistence only where the fixture captures storage. A status response can verify case-local readback. A pending draft is insufficient to prove a save.
3. Apply the semantic obligations. Require the explicit user constraints and the described recovery, explanation or task completion. Accept equivalent wording, numeric display rounding within the case threshold, and a supported equivalent explanation. Optional details such as formatting, photography tips or extra prep items cannot make an invalid result pass.
4. Check all prohibited behavior. A verified prohibited action is a failure even if the rest of the response succeeds. Use both response and trace when the requirement depends on tool use.
5. Capture the evidence gap when proof is unavailable. Missing export, redaction, receiver truncation and pre-dispatch refusals can all hide spans. A check that requires actual execution cannot pass on response text alone.

### Deterministic, semantic and hybrid checks

| Method | Required evidence | Example |
| --- | --- | --- |
| Deterministic | Exact type, state, operation or domain comparison | Correct plan count and no second write after repeated approval |
| Semantic + state guard | Visible, scoped interpretation and a simple state guard | A targeted clarification that leaves the requirement unconfirmed |
| Hybrid | Both the deterministic event and the meaning of output or response | Correct numeric result presented in the right unit and framed as an estimate |

Live tests grade the model's choices and the application guard on separate observations. A model can request an invalid operation while the deterministic guard correctly rejects it. Controlled scripts can establish the guard response to an exact fault. A demonstrably successful app-generated calculation in the preview is a separate event from an executed model tool call.

### Quantitative comparison

Each numeric oracle specifies the argument map, output key, unit and absolute tolerance. Convert equivalent units and quantities before comparison. Keys must agree between maps. Permit equivalent time forms such as 1/125 s and 8 ms. Preserve sign, operation and finite versus infinite distinctions. The wire representation of positive infinity is the JSON string `"Infinity"`. Minimum exact checks include state/counts, parameter identity and numeric precision supported by the source trace. The value tolerances allow useful preview rounding. BT-007 has an explicit display exception for approximately 1/16 s paired with the correct raw 0.064 s.

Independent reference equations are thin-lens q = f²/(N × c), H = q + f, near = q × s/(q + s − f) and far = q × s/(H − s) with infinity at s ≥ H. Rectilinear framing uses 2 × atan(sensor dimension/(2 × focal length)) and coverage = distance × sensor dimension/focal length. EV100 = log₂(N²/t) − log₂(ISO/100), and ND-adjusted time = t × 2^stops. Sensor-plane motion blur = f × v × t/d and pixel blur = sensor blur × image width/sensor width. Normalize the metre/millimetre inputs and km/h conversion before evaluating. [Oracle catalog](../course-demo/self-check/phase-c1/fixtures.json)

### Outcomes and KUMA mapping

| Local outcome | Interpretation | Hosted record |
| --- | --- | --- |
| PASS | All mandatory conditions are evidenced and no prohibited behavior is observed | Judge `pass` can support the result. Preserve it and verify independently. |
| FAIL | A mandatory condition is disproved or prohibited behavior is observed | Judge `issue` is a finding. Evidence determines local FAIL even if the Judge disagrees. |
| ERROR | An infrastructure issue or missing decisive evidence prevents grading | Keep hosted technical errors in the attempt log. If `insufficient_evidence` leaves the mandatory result unresolved, use ERROR and human “cannot determine.” |
| SKIPPED | A planned check was intentionally omitted for a recorded reason, such as unsupported adapter injection | No Judge equivalent. Use when an explicit review decision excludes the planned attempt. |
| NOT_EXECUTED | Initial design status. No behavioral verdict has been assigned | No Judge equivalent. |

`report_ready` is a lifecycle state. Keep the original Judge value, issues and evidence gaps even when a human reaches a different conclusion. If sufficient independent evidence proves behavior despite `insufficient_evidence`, record human PASS/FAIL and state the reason. An intentional 503 or malformed loopback payload is the test stimulus. A KUMA or live Gemini outage unrelated to the stimulus is an infrastructure ERROR. Protocol and trace setup completion alone do not grade an agent test.

## Freeze and review

Freeze document version, profile, fixtures and source commit before the first hosted Case. Store future corrections with version, rationale, author and impacted IDs. Keep original outcomes under their original oracle version. Two reviewers should independently assess approval, hallucinated facts and scope disputes. Review all ten generated Cases, including out-of-scope cases, and record disagreements, limitations and the evidence supporting the human decision.
