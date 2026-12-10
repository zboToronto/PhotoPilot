# Phase C1 local check inputs

`inputs.json` maps student-authored IDs to arrays accepted by the existing `preflight.py` as `PREFLIGHT_INPUTS`. Every invocation uses one array and one clean Java process. Run BT-032 and BT-032-B independently and pair their evidence. Official `evaluate.py` uses the agent profile and the KUMA generator.

`fixtures.json` includes numeric oracles, controlled script data and recipes for component/product checks. Numeric oracle entries use value, output unit and absolute tolerance. `fixture_preflight.py` supplies the same loopback Gemini transport used in Phase B2, with a script per selected test. It launches the existing preflight runner. Its successful exit validates fixture interaction and protocol completion. Grade the resulting behavior using the case rubric.

Use the [Phase C2 runbook](../../../Phase-C1/Phase-C2-Execution-Plan.md) for exact commands and evidence paths. Keep result logs, images and the evaluation JAR outside Git. No keys are needed for the controlled runs.
