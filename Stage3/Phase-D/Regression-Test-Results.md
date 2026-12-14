# Regression test results

## Added deterministic coverage

Twelve test methods were added across the existing test suites.

| Suite | Added checks |
| --- | --- |
| RequirementWorkflowTest | Partial and successive updates with preserved requirements and explicit replacement, stale confirmation and recovery, known-field conflict and correction, and a valid update with an optional location left open. |
| PhotoPilotEvalProtocolTest | A 503 followed by the original compound quoted gear command. The command reaches neither parsing nor confirmation. |
| HistoryMemoryTest | English and spaced Chinese topic matching, with unrelated history excluded. |
| ReviewHistoryCitationTest | Exact frozen BT-034 fixture and oracle without assertion changes. The related record remains available, the unrelated night session is excluded, only the current 1/1000 s claim survives, and no review is saved. |
| F10WorkflowTest | Correct EV operation and typed result, withheld custom CoC and a question, authorized sensor policy, invalid/missing arguments, and a repaired arrival with the daylight approval guard. |

The first combined controlled baseline run recorded five failures in 22 tests. The calculation baseline recorded two failures in 11 tests. The arrival isolation recorded one failure in one test. The first arrival correction exposed the advisory-only light defect in one test. The first live BT-031 run with a successful model response exposed the overbroad optional-location guard. Its correction passed the new test. The existing CLI test independently exposed a false stale warning when a manual answer was re-acknowledged, then passed with the final refinement.

Raw reports are in `Evidence/Regression-Red`, `Evidence/Regression-Green` and `Evidence/JUnit`. The historical C2 focused selection was 112/112 with zero errors, failures or skips. The B2 full comparator was 1,012 run, 1,006 passed, six skipped, zero failures and zero errors.

## Commands and environment

JDK 21.0.13.0.2, Maven 3.9.9 and the offline Phase-B2 dependency cache were used on Windows. The normal source and test roots were used through the `kuma-eval` profile and forked compiler. Only the alternate coverage POM selects an isolated build output and adds the JaCoCo agent to Surefire's JVM. The reference `Stage2/pom.xml` stays byte-identical.

```powershell
mvn -B -o -Dmaven.repo.local=<cache> -f Stage2/pom.xml -Pkuma-eval -Dmaven.compiler.fork=true -Dtest=<selected-tests> package
mvn -B -o -Dmaven.repo.local=<cache> -f <coverage-pom> -Pkuma-eval -Dmaven.compiler.fork=true test
java -jar jacococli.jar report coverage.exec --classfiles <classes> --sourcefiles Stage2/src/main/java --sourcefiles Stage2/src/kuma/java --xml coverage.xml --csv coverage.csv
```

The first coverage attempt passed JVM options through the environment. Its child JVM printed that setting into the simulated ExifTool's stderr, causing two process assertions to fail. The follow-up applied the options only to Surefire and retained the first attempt. The child-process regression selection returned 10/10 after the change. The CLI and GUI requirement tests retain their original assertions.



The untouched C2 export reproduced the dropdown rendering test failure (11/12 focused GUI tests passed). The same appearance test passed 7/7 without coverage instrumentation on both the baseline and final candidate. Earlier instrumented full runs observed different hue assertions fail. Those test failures are retained for comparison. These display tests do not exercise the modified PhotoPilot requirement and planning paths.


## Complete candidate run

The final candidate ran 1,024 JUnit tests across 182 nonempty Surefire suites. 1,017 passed, 1 failed, 0 errored and 6 skipped.
The `GUI_SMOKE_OK` marker appeared 2 time(s) during this run. Compared with the 1,012-test B2 full sweep, this run adds 12 tests. Six opt-in live or sample-dependent tests retain their original skips.

- `AppearanceGuiTest.customHueAddsALivePastelThemeBesideThePresetsAndSavesWithoutAButton` reported the background is relit for hue 60 ==> expected: <true> but was: <false>. The final candidate and the unmodified C2 tree each passed 7/7 in isolated, uninstrumented appearances. A failure here is confined to the instrumented full-run condition observed.

Earlier evidence remains archived. The first instrumented run recorded 1,023 tests and 5 failures. The next run recorded 1,024 and 2 failures, one in the previously diagnosed CLI no-change guard and one in AppearanceGuiTest. The separate final candidate CLI/service/adapter check passed 21/21. The baseline GUI comparison ran 12 tests and demonstrated a failure in the unchanged dropdown method.

Raw final reports are under `Evidence/JUnit/Verified-Candidate/surefire-reports`. The Maven log and JaCoCo XML and CSV are adjacent.
