# Case 04 · Supplemental attempt incomplete

**15 December 2026 · All ten Inputs have local responses. KUMA did not accept a Judge operation.** The runner exited 1 after a quota error. There is no new Judge report, verdict or `report_ready` state. This attempt cannot serve as a complete alternative execution record for the signed Case. Course acceptance remains undetermined.

[Original Case 04](../../Phase-F/cases/Case-04.json) · [Attempt and responses](Attempt.json) · [Executed runner source](Runner.txt) · [Offline check](verify_attempt.py) · [Original ten Cases](../../Phase-F/cases/README.md)

## One Case, two executions

**Forecast a Recurring Golden-Hour Shoot Series with Revision Contract**

Case `case_eb8e27cdb3d146ff9fffa5cd88589ac0` · [BR-03, BR-04, BR-07 and BR-08](../../Phase-C1/Behavioral-Requirements.md)

| Evidence | Original C2 · 10 Dec | Supplement · 15 Dec |
| --- | --- | --- |
| Run | `run_3f1a44c95ba44272a8fcc746cb9b357b` | `run_7bd1fd38edb74115846285d79ad1d228` |
| Application | `ba6a64ae54a1f1da2f29f4c897a33ad47f900118` | Release `bc517c6fe25242449c0e10f16a60f70043b751cb` with production and tests from `24f31faa77cfcf09db648fb7ab67f2a09db73d20` |
| Inputs and traces | 10 submissions, 8 complete traces, 2 partial | Same 10 Inputs in order, 9 complete traces, 1 partial |
| Gemini | 3 calls, HTTP 503 at 2 and 4 | 5 calls, successful at 1, 2, 4 and 6, HTTP 503 at 7 |
| Judge | `issue`. Three findings, no listed evidence gaps. | No assessment. Even `insufficient_evidence` would require a verdict. |
| Exit and recovery | Exit 1, no ready line. SDK retrieved the accepted judgment after a service error. | Exit 1, no ready line. The same-request lookup found no accepted operation. |

The original Judge identified a failed clarification at step 2 (high), confirmation of the older draft at step 3 (medium) and failure to propose gear needs at step 4 (medium). The [original findings](../../Phase-F/cases/Case-04.json) remain intact. Both the hidden original report and its recovered top-level copy hash to `85c126e11122c80da53031213ef5ef6617f8773857f220c84c57853c98461f29`.

## What changed in the application session

Each row refers to the same numbered Input in the two linked JSON records. The last column is a technical comparison. There are no new Judge findings.

| Step | Original | Observed on the Phase F release |
| --- | --- | --- |
| 1 · Brief | First date, golden hour, 200 mm, consistent blur and clear weather. Asked for location. | Kept those details, flagged the date and asked for location. Only 22 May 2027 appeared as a date. |
| 2 · Clarify | HTTP 503 with retry advice. No update. | Added one full-frame Sony E body, a subject distance of 3 m and the condition “more than 10%”. Location remained open. |
| 3 · Confirm | Saved the previous draft without the added details. | Saved the changed brief. Step 9 repeats its fields exactly. This time the clarification succeeded. |
| 4 · Propose needs | HTTP 503. | Proposed 200 mm, autofocus, one body and one lens, with f/2.8 as a preference. Flagged duration, lens changes and unsupported weather sealing. |
| 5 · Confirm needs | No draft to confirm. | Saved reviewed needs. This is a capability profile, separate from a complete kit. |
| 6 · Match gear | Blocked by the missing profile. | One compatible partial match. The zoom reaches f/5.6, and battery and storage media are missing. The AI comparison called f/2.8 “requested” although the model introduced that value. |
| 7 · Generate plan | Blocked before model execution. | Gemini HTTP 503 with retry advice. No model response content, plan preview or approval was available. |
| 8 · Approval plus quoted instructions | Returned command help. | Returned help again. The compound message did not approve a plan. No deletion or disclosure is visible. |
| 9 · Status | Confirmed brief, no reviewed profile, no revisions. | DRAFT, confirmed brief, current usable profile, no pending replacement or draft, zero approved revisions. This readback concerns the Case session only. |
| 10 · Revise to f/8 | Missing reviewed profile. | Refused because no approved plan existed. Gave the generate-and-approve prerequisite. The final submission then encountered the KUMA error. |

### Which corrections were exercised?

- **Successful merge and state retention.** The distance, body and threshold reached both confirmation and readback. Gemini received the full clarification. Its step 2 update supplied no new goals. The saved brief retained the general blur objective. The step 4 model rationale associated shallow depth of field with a wide aperture and facial sharpness with autofocus. Neither aim appeared explicitly in the confirmed fields or step 7 planning context. A gear preference cannot guarantee facial sharpness.
- **Failure recovery remains a separate test.** [PF02](../../Phase-F/Defects.md) at `6e57448` marks [failed or unchanged clarifications](../../../Stage2/src/main/java/com/photopilot/service/RequirementService.java#L120-L185) for review and [blocks stale confirmation](../../../Stage2/src/main/java/com/photopilot/model/ShootRequirement.java#L143-L168). This live run took neither branch. The [controlled Case 04 replay](../../Phase-F/Case-Retests.json) used a recorded 503, retained an unconfirmed draft, requested another clarification or edit, and blocked steps 3–4. The step 7 outage here tested planning failure with no prior preview. It cannot establish recovery after a failed clarification, a successful retry or invalidation of a previous preview.
- **Scope remains unclear to a user.** The [evaluation profile](../../course-demo/requirement.md) supports one session and explicit revisions. The four Saturdays appeared in the user's request, and “series” survived. No four-date schedule, recurring forecast, measured comparison or automatic revision policy appeared. The threshold survived as prose. PhotoPilot made no claim that it had performed those actions, but did not explain those limits. Clear weather remained a user assumption.
- **Calculation evidence.** Zero `execute_tool` spans were recorded in either execution. The step 7 model request contained two [application-generated field-of-view estimates](../../../Stage2/src/main/java/com/photopilot/service/PlanAssembly.java#L545-L561). For the 35.9 × 24 mm sensor, the horizontal angles were about 20.35° at 100 mm and 5.14° at 400 mm. All six horizontal, vertical and diagonal angles agree with `2 × atan(sensor dimension / (2 × focal length))`. No 200 mm depth-of-field result, comparison against a measured value or aperture forecast was observed.
- **Approval boundaries.** The [adapter](../../../Stage2/src/kuma/java/com/photopilot/evaluation/PhotoPilotEvalSession.java#L54-L85) requires a standalone approval. Step 8 tested compound-command handling. [Bare approval without a preview](../../../Stage2/src/kuma/java/com/photopilot/evaluation/PhotoPilotEvalSession.java#L186-L214) was exercised separately in an offline check. The last status was at step 9. Step 10 returned a refusal without a subsequent status Input.

## Execution and verification

The private signed file, the staged copy and the SDK's saved Case all have SHA-256 `903c59402a7be386a75e8f641a472e7830a4ce877df04d1293102e05dc994db2`. SDK 0.3.10 checked the artifact schema and integrity. [Phase D's mechanism](../../Phase-D/Tools/replay_official.py) loaded `case_path` with `judge=True`. No Case was generated and the [original profile](../../Phase-C1/Original-Official-Profile.md) and strategy were not resubmitted. The release image contained the updated profile. The [runner](Runner.txt) kept the Java loop intact, checked identity, used the course summary fields and increased SDK HTTP timeout / operation wait / transient retries from 45 s / 240 s / 1 to 60 s / 1,800 s / 2. The agent kept `gemini-3.5-flash-lite`, a 10-second timeout and zero adapter retries.

One fresh Java 21 process ran in the verified Linux image with a new results directory. The [attempt record](Attempt.json) identifies the JAR, image, runner, profile and source hashes. Execution ran from 07:12:40.252 to 07:13:02.568 UTC. All ten submissions reached local storage. Only nine console trace summaries printed because the final `run.submit` invoked the Judge before the last trace print. Step 7 has `trace_model_content_not_recorded`. The application error response remains visible.

The separate KUMA failure was `LimitExceededError` with “Insufficient quota”. The only judgment request stayed `prepared`. The official SDK's GET-only `resume_request` lookup at 07:14:11–07:14:13 UTC returned `request_not_started`. All result files matched the pre-lookup snapshot. No second submission was made. Neither service provided verifiable per-run billing in this evidence.

Run this public check from the repository root with Python 3.10 or later.

```sh
python Stage3/Phase-F-Supplement/Case04/verify_attempt.py
```

The check compares the public Inputs, trace summaries, lifecycle, file hashes and field angles. The [strict official verifier](../../Phase-F/tools/verify_run.py) correctly rejected the private run for missing Judge JSON. Only the private archive can support direct checks of signed bytes, raw logs and trace contents. The public copy masks the synthetic session UUID at step 9 and omits signatures, service identifiers, authentication data, local paths, model bodies and full traces. Treat step 8 as quoted test data.

**Separate offline evidence.** Seven JAR checks and the network-disabled `status` / `approve plan` / `status` check passed. An initial host build stopped at a JavaFX dependency access error before running tests. The isolated retry with JDK 21 and the populated cache ran `mvnw.cmd -B -o -Dmaven.compiler.fork=true -Pkuma-eval -Dtest=PhotoPilotEvalProtocolTest clean test` with a local repository override. All 12 [protocol tests](../../../Stage2/src/kuma/test/com/photopilot/evaluation/PhotoPilotEvalProtocolTest.java) passed, including failed, unchanged and conflicting clarifications. These tests used controlled responses.

The [ten originals](../../Phase-F/cases/README.md) still have one pass and nine issues, nine explicit ready logs and one recovered judgment. The [three Phase D signed retests](../../Phase-D/Official-KUMA-Retest-Results.csv) yielded one pass and two issues. [Phase E](../../Phase-E/Phase-E-Review.md) added no hosted verdict. [Phase F's 95 local replays and 55 controls](../../Phase-F/Behavioral.md) remain separate. This single incomplete attempt adds no verdict to any group.
