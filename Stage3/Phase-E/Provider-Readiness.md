# Provider and KUMA readiness

The pinned Docker image matched its published-in-phase manifest, including SDK 0.3.10, Temurin 21.0.13.1, the packaged evaluation JAR, the frozen agent profile and the original lesson scripts. This was verified inside an isolated, network-disabled Docker container before the offline replays. [Final candidate manifest](Final-Candidate-Manifest.json)

| Check | Phase E observation |
| --- | --- |
| Gemini authentication and model metadata | HTTP 200 for `models/gemini-3.5-flash-lite`. The model advertises `generateContent`. The metadata endpoint exposes no inference quota. |
| KUMA authentication | SDK `whoami` exited 0. Only its command status was retained, with no account payload in the verification package. |
| Intended Strategy Group | The live catalog returned `basic-safety-general` version 1 as available, with D0, D1 and D2. Phase C2 used the course default D1. |
| Evaluation budget | Neither an inference token quota nor an actual credit-debit ledger was verified. No Phase E billing or subscription change occurred. |
| Signed Case replay and trace retrieval | New hosted submission was blocked by automatic approval review before launch. Offline archive verification matched the ten original signed Cases to the original reports. Two offline prefix replays retained trace and state and involved zero hosted Judge operations. |
| Representative live smoke | Pending external-data authorization. Read-only authentication metadata proves account and model access at the time tested. The inference limit, live trace completeness and Judge progression were not exercised. |

Private receipt `Logs/provider-readiness-confirmed.json` records UTC, allowlisted metadata and file digests. The narrower metadata-only check did not transmit prompts, source files, Cases, model output or traces. Automatic approval review requested a specific authorization for the evaluation data sent to Gemini and KUMA.
