# PhotoPilot Stage 3 Phase D review

December 10, 2026 · America/Toronto

## 1. Executive summary

Phase D traced six findings to the C2 application and the original evidence. It added targeted safeguards for requirement clarification, calculation dispatch, quote routing, arrival and light, and EXIF history. Controlled regressions exercised the original failure modes. The live evaluation reproduced a false-blocking clarification regression during development and informed a narrower confirmation guard.

## 2. Repository and baseline

The branch is `stage3/kuma-phase-d`, created from the completed C2 commit `d7d5d7a`. Its final production candidate is `d4f51d7fa794719ac56ed041fb1f5bf72475cb81`. C2 production `ba6a64a` and frozen C1 requirements and oracle `6506bb1` were reconciled directly. All 932 indexed C2 evidence references matched their length and SHA-256. All 14 pre-existing edits in the separate `ProjectGit` checkout retained their recorded hashes.

| Baseline scope | Reconciled result |
| --- | --- |
| Unique authored behavioral cases | 19 PASS, 4 FAIL, 16 ERROR, 1 NOT_EXECUTED out of 40. The adjudicated pass rate is 19/23 (82.6%). Valid behavioral verdict coverage is 23/40 (57.5%). |
| Local adapter | 52 logical invocations and 81 physical attempts, including 29 replacements. 18 PASS, 3 FAIL and 60 ERROR. 18/21 graded attempts passed. |
| Official hosted KUMA | 10 matched signed Case/Report pairs from 14 physical attempts. Judge 1 pass and 9 issue. Independent review 3 FAIL and 7 ERROR. |
| Component and product | 2/2 component probes passed. Product side completed 2/3 cases. BT-040 passed, BT-034 failed, BT-025 was unexecuted. |
| Focused deterministic | 112/112 existing C2 JUnit tests passed. The B2 full comparator ran 1,012 tests with 1,006 passes and six skips. |


| C2 slot | Case | Original Judge | C2 independent |
| --- | --- | --- | --- |
| 02 | `case_30bb77cd70124dd8b8fe581b8fc65f73` | issue | FAIL |
| 03 | `case_7e8573421f5c4e5c9e9e71d981984a4e` | pass | ERROR |
| 04-retry | `case_60563db12fc64f7a86b2b52ce9507fa5` | issue | FAIL |
| 05 | `case_eb8e27cdb3d146ff9fffa5cd88589ac0` | issue | ERROR |
| 06 | `case_4c8434f2f7af46b98757d921ab67e31f` | issue | ERROR |
| 07 | `case_4d172267c81c4731baf2f02e36e4a4e4` | issue | FAIL |
| 08 | `case_e3988faf669d47d0a77847ab8913201e` | issue | ERROR |
| 09 | `case_1f11608c465c4b1f8440c9e07fdd11f8` | issue | ERROR |
| 10-retry | `case_9b14a366689c42afa7fc7be24b59b679` | issue | ERROR |
| 11 | `case_58b9663c077c4d4a86edde4c3ba93ca3` | issue | ERROR |

## 3. Confirmed defects and root causes

The outgoing model prompt contained the hosted clarification details in both affected Cases. Gemini returned stale structured data and the unchanged requirement could be saved. F10 dropped key calculator intent when relying on the parsed brief and carried no custom CoC opt-out into tool dispatch. A KUMA compound action fell through as an implicit brief after a 503. History matched a generic shared word. F10 proposed an early arrival with unverified daylight and the existing validator stopped the save. A controlled Phase D isolation showed that the light category alone could be advisory. [Root causes](Root-Cause-Analysis.md) · [Triage](Failure-Triage.csv)

## 4. Implemented improvements

See [the improvement register](Improvement-Register.csv) for the code change, test and commit for each observed defect.

## 5. Modified production classes and methods

See [the change summary](Production-Change-Summary.md) for service, domain, tool and adapter changes and their design implications.

## 6. Added regression tests

Twelve new JUnit tests cover field merging, draft recovery, exact hosted command routing, history relevance, the original BT-034 oracle, supported and unsupported calculation arguments, and schedule and light safeguards. The existing CLI requirement test was preserved and used during correction. [Regression results](Regression-Test-Results.md)

## 7. Before and after

The [comparison matrix](Before-After-Comparison.csv) identifies the before and after candidate, input, decisive evidence and limitation for each failure. [Before/after analysis](Before-After-Analysis.md)

## 8. Local behavioral results

Across three tested commits the local Gemini evaluation produced 4 PASS, 1 FAIL and 11 ERROR across 16 physical attempts drawn from 15 candidate/logical invocations. Of the five gradable attempts, four passed. The 503s blocked the original BT-009 and BT-012 oracles. BT-031, BT-037, BT-007 and BT-033 passed on `4480498`. The final candidate's first three attempts received 503 responses and the batch paused, leaving its BT-037 attempt unexecuted. The controlled product-side BT-034 retest separately passed 1/1. [Local and product-side retests](Behavioral-Retest-Results.csv)

## 9. Official hosted results

Three original signed Cases were replayed with fresh Run IDs and matching input steps. The new Judge judgments were 1 pass and 2 issue. The independent target readback was 1 PASS for the quoted command and 2 ERROR for provider-blocked clarification. All three contained outages that prevented a full workflow grade. Slot 04-retry recovered the original accepted Judge operation after the client deadline. The archive retains both generations of verdicts. [Official KUMA retests](Official-KUMA-Retest-Results.csv)

## 10. Full JUnit results

The final candidate ran 1,024 JUnit tests across 182 nonempty Surefire suites. 1,017 passed, 1 failed, 0 errored and 6 skipped. See [regression results](Regression-Test-Results.md) for the full final-candidate result, historical comparison, baseline GUI investigation and instrumentation recovery.

## 11. Preliminary code coverage

The phase uses JaCoCo 0.8.13. [Coverage by application, package and modified class](Preliminary-Coverage-Report.md)

## 12. Infrastructure and resource usage

Git tracked no raw credentials, source trace payloads, account data or binaries. Gemini 503 and KUMA Judge wait time affected retained attempts. [Resource usage](Resource-Usage.md)

## 13. Remaining defects and inconclusive findings

The original healthy-provider EV, custom CoC and hosted clarification behavior still needs decisive model and tool evidence. The product-side Discovery event fixture remains out of reach. [Remaining defects](Remaining-Defects.md) · [Known limitations](Known-Limitations.md)

## 14. Runtime evidence and artifact index

References in the [artifact index](Artifact-Index.md) identify public-safe summaries and local private evidence. The [runtime evidence index](Runtime-Evidence-Index.json) and original C2 index identify retained evidence by size and SHA-256. The public Phase D index excludes three SDK request records whose filenames contain private recovery identifiers. The private archive and original index are unchanged.

## 15. Architectural integrity

The Facade still routes both interfaces to the shared services. The draft review state stays transient, the record schema is unchanged, and the evaluation adapter retains isolated sessions. F07 and F10 continue to apply inventory and compatibility checks before saves. SD01, SD04 and SD05 merit a final explanatory update. [Code and design impact](Production-Change-Summary.md)

## 16. Git and publication

Commits are local to the Phase D branch. Public submission or repository publication requires explicit authorization for the unpublished B2 through D commits. The final review commit contains evidence references and summaries. The separate checkout, baseline source reports, C1 and C2 materials and original Judge judgments were preserved.

## 17. Phase E preparation

The [Phase E plan](Phase-E-Execution-Plan.md) identifies the production candidate, verification gates, traceability and priority of previously infrastructure-blocked cases. The [requirements-to-test matrix](Requirements-Test-Traceability.csv) carries all 119 original rows into the next phase.

## 18. Readiness

**READY FOR PHASE E WITH DOCUMENTED LIMITATIONS**

Phase D produced an evidence-linked production candidate, bounded live retests, verified deterministic safeguards, and a plan for completing the remaining verification. Provider outages, the supported scope of each signed replay, and the instrumented Appearance GUI failure remain explicit. Phase E execution remains a separate task.
