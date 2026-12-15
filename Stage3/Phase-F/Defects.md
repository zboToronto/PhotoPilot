# Corrections and retests

[Run ledger](Test-Runs.csv) · [Failing methods and rechecks](Regression-Pairs.csv) · [Eight before/after examples](Control-Comparisons.json) · [Test inventory](Deterministic-Tests.csv) · [Implementation links](Traceability.md)

Phase F groups the failures into **14 software defects**. Each group has a reproducible failing check, a specific erroneous decision in the product or adapter and a passing recheck. The count groups multiple phrasings of the same problem, and groups the missing gear replacement action with the misleading status as one adapter defect. Separate checks at dispatch, validation and storage can fail independently. Test infrastructure, documentation and evidence-processing errors are recorded separately below. This count excludes defects already corrected in [Phase D](../Phase-D/Phase-D-Review.md).

In the [regression table](Regression-Pairs.csv), filter `Reason` by ID for the exact JUnit class and method. Join `Before` and `Recheck` to `Run` in the [execution table](Test-Runs.csv) for the source index, selector, timestamp, counts and exit. All listed rechecks and final executions of those methods passed. A test can be run before a commit exists, so the source index identifies the actual inputs to that execution. Raw logs and Surefire reports stay private.

## Plan text and retained state

### PF01 · Unsupported light assertions (PD-03)

An unverified mixed schedule with the summary “Daylight is confirmed” could become an approved plan. Phase D checked structured categories. The [assembly step][assembly] also copied prose that no solar check covered. The [validator][validator] now applies [claim checks][light] at preview and approval across the generated sections, including window conditions. An assertion about the whole shoot requires current evidence covering every applicable window. Solar data alone cannot guarantee sunshine. A disclaimer in another clause cannot supply evidence. An exact echoed user request is separated from the generated explanation.

[F10WorkflowTest][workflow] reproduced approval and persistence. `light-red` failed four methods. `light-boundaries` passed 81/81, including conditional language, camera presets, valid solar data, absent windows and revisions. `intent-red`, `facts-red` and `argument-confirmed` exposed further comma-separated, present-tense, concession and horizon examples. Their corresponding green runs passed. In the `light-present`, `light-concession` and `light-sun` controls an approval formerly saved revision 1. Each now reads back zero revisions. `light-conditional` still succeeds. Changes span `3e9ddf7`, `cb121e0`, `4c74305` and `24f31fa`. This is a bounded language check. Novel wording or ambiguous qualifications still require human review.

### PF02 · Failed clarification left a confirmable prior draft

In original [04](cases/Case-04.json) and [07](cases/Case-07.json), a failed second Input was followed by confirmation of the earlier draft. On failure [RequirementService][req] returned the provider error before the usual merge and stale-answer checks. The caller retained the old object. Now an affected unconfirmed [draft][shoot] is explicitly pending. Approval is refused until a successful clarification or reviewed correction resolves the problem. The saved brief is untouched. The [GUI][gui] keeps the submitted answer visible, the [CLI][cli] allows correction and the [adapter][adapter] distinguishes unsaved and stored fields.

`clarification-red` failed five methods. `clarification-green` passed 39/39 after `6e57448` changes. [Protocol tests][protocol] cover 503, timeout, malformed output, unchanged duration, conflict, retry and confirmation. The GUI, CLI and service tests check the retained data, manual recovery and persisted readback. [Original-derived replays](Case-Retests.json) now block steps 3–4 after the failed update. A refusal does not retrieve the missing answer. A valid partial reply can still require further user review.

**15 Dec 2026 follow-up.** The [supplemental Case 04 attempt](../Phase-F-Supplement/Case04/README.md) saved the updated brief. It encountered HTTP 503 in planning, after clarification succeeded. The PF02 failure path remains covered by controlled tests. The incomplete attempt has no Judge verdict.

### PF03 · A superseded proposal survived a failed replacement

A second `propose gear needs` or `generate plan` could fail with 503 and leave an earlier proposal ready for a bare confirmation. The [adapter][adapter] cleared the earlier draft only after success. It now clears the superseded proposal and dependent preview before attempting the replacement. `failedReplacementRequestsLeaveNoEarlierPlanOrNeedsAvailableForAccidentalApproval` in [the protocol suite][protocol] failed in `telemetry-red`. `telemetry-approval` passed 44/44 with the `4f688d8` change. The later approval is refused and the previously saved history survives. A fresh attempt is needed for a new proposal.

### PF04 · No explicit replacement path and ambiguous stored state (PD-01 / PD-02)

The desktop [service][plan] requires separate consent to replace a reviewed F06 profile. The [adapter][adapter] always sent `false` for replacement consent and treated a stored profile as the status signal. A new proposal could therefore be reviewed but never replace the old one. The status now reports stored, usable and pending state separately. First confirmation, `replace gear needs` and rejection take separate paths. The [profile](../course-demo/requirement.md) documents the actual commands. The [original profile](../Phase-C1/Original-Official-Profile.md) remains available.

`replacementNeedsItsOwnConsentAndAStaleProfileCannotPlan` failed in `profile-red`. `profile-verified` passed 127/127 with `7a9c4b9`. The `replacement`, `replacement-reject` and `replacement-plan` controls cover refusal, cancellation and successful planning after replacement. The adapter still has no general profile editor. Choosing to keep an old review does not restore usability.

### PF05 · Changed requirements could reuse an obsolete capability review

Changing the subject to indoor portraits while keeping the same numeric bounds left the old review usable. Numeric consistency alone could not detect the change. [Session updates][session] now compare structured gear-related fields, retain the prior record and persist its [review requirement][profile]. [PlanningService][plan], matching, selection and milestone status apply the usable-profile check. Material changes require fresh review. Scheduling-only changes still pass through timing and environment checks.

[StaleProfileConsistencyTest][stale] failed in `profile-red` and passed in `profile-verified` with `7a9c4b9`. Tests check unchanged reconfirmation, blocked matching and model dispatch, restart, explicit replacement and continued use of a valid selection. `e2bb9d8` restored independent timing notes after the first full integration run. Older records without the new marker cannot reconstruct unrecorded past intent. An unparsed change may need manual correction.

## Tool dispatch and grounding

The following checks use [PlanCalculationAuthorizationTest][calctest], [PlanningService][plan], [PlanCalculationRequest][guard] and the real [calculator tool][tool]. They compare the executed operations, arguments, units and results. A simulated assistant request becomes an execution only after validation. The [control comparisons](Control-Comparisons.json) include the matching scripted inputs, observed executions, approval responses and final saved revision counts.

| ID | Input and failure mechanism | Change and expected boundary | Failure → passing recheck and remaining limit |
| --- | --- | --- | --- |
| PF06 | Request EV on a revision. A proposed DoF call could execute. `revisePreview` omitted the dispatch guard and previous results could obscure missing work. | Both paths authorize the current operation before dispatch. A recognized new calculation needs its own successful exchange. The user can request a different operation in a later revision. | `calculation-red` → `calculation-boundaries` 69/69, `f3c23fb`. `revision-ev` exercises valid approval. `revision-withheld` keeps revision 1. One exchange per operation cannot prove a full A/B comparison. |
| PF07 | “Do not use 0.03 mm CoC” could be read as consent. Wrong optical settings or invented positive focus distance could also be valid F08 inputs. | Preserve unresolved restrictions, reject conflicting or excluded CoCs, bind unambiguous focal length, aperture and distance, and validate the typed input. Explicit defaults, a supplied custom 0.02 mm value and equivalent distances remain usable. | `calculation-red`, `intent-red`, `facts-red` → 69/69, 97/97 and 111/111 in the corresponding checks, `f3c23fb`, `cb121e0` and `4c74305`. Unsupported language and multi-setting alternatives remain ambiguous. |
| PF08 | An EV request at f/8, 1/125 s, ISO 100 could receive altered settings or a filter-only calculation. The tool schema allowed a subset of the user's conflicting 3 stops and factor 16. | Bind explicit settings, require EV inputs, reject a filter when prohibited, normalize equivalent strengths and stop on conflicts. Factor 8 remains valid for three stops. | Same three runs as PF07. In `nd-conflict` the old execution saved revision 2. No new tool executed after the correction and revision 1 survived. The parser covers selected strength formats. |
| PF09 | The tool could round an invalid 6000.5 px width, use a 10 m distance instead of 50 m or substitute 18 km/h for 36 km/h. F08 treated some supplied dimensions as optional. | Bind supplied dimensions, distance, shutter and speed before dispatch. Exact pixel count is required. A speed of 10 m/s satisfies 36 km/h. | `argument-confirmed` → `argument-green` 114/114, `24f31fa`. Three corresponding Docker checks show zero unauthorized calls and revision readbacks 0, 0 and 1. The recognized unit and phrasing set is finite. |
| PF10 | A real EV100 result of 12.965784284662089 could accompany a saved “EV100 is 20”. Numerical reproduction checked the structured calculation only. | [PlanValidator][validator] checks literal EV100 statements against saved results at displayed precision. It permits 12.97 and recognizes a disputed or hypothetical value in the tested forms. | `facts-red` → `facts-green` 111/111, `4c74305`. `ev-contradiction` still executes the requested calculation. Approval now leaves zero revisions. The rule does not ground every prose number. |
## Protocol and equipment evidence

| ID | Before and cause | Correction, verification and boundary |
| --- | --- | --- |
| PF11 | An array in place of an object produced the wrong exception. Generic JSON parsing of `otlp` allowed non-string entries or collapsed duplicate keys. Malformed settings must terminate that stream without a fabricated reply. | [PhotoPilotEvalMain][main] checks the frame type and reads unique string fields. [Protocol tests][protocol] failed in `telemetry-red` and passed in `telemetry-green` 15/15 and `telemetry-approval` 44/44, `4f688d8`. The [JAR check](tools/verify_jar.py) verifies prior valid output and stderr. Size, newline and UTF-8 rejection were also tested. Export success is a separate property. |
| PF12 | Reading the same [catalogue][catalog] at 86,399 seconds made its evidence look freshly retrieved because the record used the current clock. | Carry the cached retrieval instant into the evidence. [EquipmentCatalogAdapterTest][catalogtests] checks reuse at 86,399 s and refetch at 86,400 s. `catalog-red` → `catalog-green` 108/108, `3d63390`. Cache age does not guarantee accuracy at the upstream site. |
| PF13 | A malformed Lensfun document was cached before parsing. The following corrected response could not be used. | Check XML and the catalogue root before caching a successful body. Keep negative 404 caching separate. The next lookup succeeds after correction in `malformedLensfunResponseIsNotCachedAsAValidCatalogue`, same red and green runs. No upstream availability claim. |
| PF14 | A camera query returning 503 followed by an empty lens result looked like a successful empty lookup. Only the last result survived. | Preserve the first failure when neither finds anything and warn on partial results. `modelLookupDistinguishesEmptyInvalidUnavailableAndARealEquipmentRecord` covers invalid, empty, failed and successful responses, same runs. The fixture does not verify external data quality. |

## Distinguishing other failures

- **Model behavior.** Original [01](cases/Case-01.json) and [03](cases/Case-03.json) omitted supplied details. Replaying the same reply cannot provide the missing content. The separate `portrait-control` demonstrates a valid response and merge path. For [08](cases/Case-08.json) the single executed f/5.6 calculation cannot support the entire two-aperture comparison.
- **Services.** A 429, 503 or timeout describes a failed provider operation. A separate product defect exists if the failure leaves an incorrect approval path. Phase F exercised controlled versions of the faults. No new provider reliability measurement is available.
- **Unsupported operations.** Event retrieval in BT-025, privacy lifecycle actions in [09](cases/Case-09.json) and tokenization in [10](cases/Case-10.json) are unavailable through this agent. An absence of tool activity cannot demonstrate their completion.
- **Evaluation evidence.** The older exporter selected the wrong trace path. The [corrected projection](cases/README.md) checks `capture_status.traces.status`, preserves 87 complete and 11 partial observations, and discloses text masks. The C2 collector formerly inferred ready status from a recovered report. [04](cases/Case-04.json) now keeps its genuine report under a separate lifecycle. The missing original line remains missing.
- **Build and fixtures.** The first sandbox compilation failed before JUnit. The same source ran 31/31 in an isolated desktop build. Intermediate profile tests missed a ranking call, used an inexact synthetic lens name and asserted an obsolete milestone. The corrected setup and explicit blocked-plan assertion passed. The first two optical and sun rechecks each had one positive-control setup error, first generating after approval and then reusing duplicate gear. `argument-confirmed` isolated five remaining product failures. All five passed in `argument-green`. Earlier offline runner pilot assumptions about equipment and weight were corrected before recording final scenario results.
- **Integration.** `full-plain` reported four failures. The stronger stale-profile guard inadvertently suppressed independent timing notes. [PlanningService][plan] now retains those notes. Tests that deliberately change requirements verify the stale state and renew the equipment review before continuing their original environment or physical-fit scenarios. `profile-context` passed 80/80 and `full-verified` passed 1,061 with six skips. These were intermediate runs. [Final verification](Verification.md) covers the subsequent changes as well.
- **Existing GUI synchronization.** [Phase E](../Phase-E/Phase-E-Review.md) waited for the JavaFX frame before sampling. The original color assertion remains active. Phase F includes the display tests in each full desktop run.

[assembly]: ../../Stage2/src/main/java/com/photopilot/service/PlanAssembly.java
[validator]: ../../Stage2/src/main/java/com/photopilot/validation/PlanValidator.java
[light]: ../../Stage2/src/main/java/com/photopilot/validation/PlanLightClaims.java
[workflow]: ../../Stage2/src/test/java/com/photopilot/planning/F10WorkflowTest.java
[req]: ../../Stage2/src/main/java/com/photopilot/service/RequirementService.java
[shoot]: ../../Stage2/src/main/java/com/photopilot/model/ShootRequirement.java
[cli]: ../../Stage2/src/main/java/com/photopilot/ui/cli/RequirementCommands.java
[gui]: ../../Stage2/src/main/java/com/photopilot/ui/gui/RequirementPane.java
[adapter]: ../../Stage2/src/kuma/java/com/photopilot/evaluation/PhotoPilotEvalSession.java
[protocol]: ../../Stage2/src/kuma/test/com/photopilot/evaluation/PhotoPilotEvalProtocolTest.java
[plan]: ../../Stage2/src/main/java/com/photopilot/service/PlanningService.java
[session]: ../../Stage2/src/main/java/com/photopilot/model/PhotographySession.java
[profile]: ../../Stage2/src/main/java/com/photopilot/model/EquipmentRequirementProfile.java
[stale]: ../../Stage2/src/test/java/com/photopilot/planning/StaleProfileConsistencyTest.java
[calctest]: ../../Stage2/src/test/java/com/photopilot/planning/PlanCalculationAuthorizationTest.java
[guard]: ../../Stage2/src/main/java/com/photopilot/service/PlanCalculationRequest.java
[tool]: ../../Stage2/src/main/java/com/photopilot/agent/CalculationTool.java
[main]: ../../Stage2/src/kuma/java/com/photopilot/evaluation/PhotoPilotEvalMain.java
[catalog]: ../../Stage2/src/main/java/com/photopilot/integration/EquipmentCatalogAdapter.java
[catalogtests]: ../../Stage2/src/test/java/com/photopilot/integration/EquipmentCatalogAdapterTest.java