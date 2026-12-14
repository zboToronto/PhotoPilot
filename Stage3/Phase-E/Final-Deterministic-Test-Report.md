# Final deterministic test report

Production candidate `d4f51d7fa794719ac56ed041fb1f5bf72475cb81`. Corrected test revision `d3e7b15d75cc683f9a30a95e7c8e2f0c9a090edc`. Windows 11, Microsoft OpenJDK 21.0.13.0.2, Maven 3.9.9, Surefire 3.5.2 and JavaFX 21.0.6. Both full suites include the optional `kuma-eval` sources and tests.

| Test source | Full suite | Reported tests | Pass | Fail | Error | Skip | Wall seconds | GUI startup markers |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Production tests before synchronization | uninstrumented | 1024 | 1018 | 0 | 0 | 6 | 519.080 | 2 |
| Production tests before synchronization | instrumented | 1024 | 1017 | 1 | 0 | 6 | 597.501 | 2 |
| Final test revision | uninstrumented | 1024 | 1018 | 0 | 0 | 6 | 517.262 | 2 |
| Final test revision | instrumented | 1024 | 1018 | 0 | 0 | 6 | 607.728 | 2 |

The uninstrumented lane ran `mvn -B -o -Dmaven.repo.local=<cache> -f pom.xml -Pkuma-eval -Dmaven.compiler.fork=true package`. The instrumented lane ran `test` with the same options and a temporary POM that isolates the build output and adds JaCoCo to Surefire. Original and corrected lanes remain independent. Maven exit and scoped test durations are in the [run ledger](Deterministic-Run-Ledger.csv) and per-run private receipts. Passing tests equal reported tests minus failures, errors and skips.

The historical B2 comparator ran 1,012 tests with 1,006 passes and six skips. The archived Phase D instrumented run reported 1,017 passes, one failure, zero errors and six skips out of 1,024. [Historical reconciliation](Historical-Baseline-Results.json)

## Appearance isolation and repetition

| Revision | Mode | Isolated hue attempts scored separately | Related appearance group | Group failures | Errors | Skips |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Original | plain | 1/1, 1/1, 1/1 | 17/17 | 0 | 0 | 0 |
| Original | jacoco | 1/1, 1/1, 1/1 | 16/17 | 1 | 0 | 0 |
| Corrected | plain | 1/1, 1/1, 1/1 | 17/17 | 0 | 0 | 0 |
| Corrected | jacoco | 1/1, 1/1, 1/1 | 17/17 | 0 | 0 | 0 |

The [rendering investigation](JUnit-Failure-Investigation.md) includes the separate controlled diagnostic, which is excluded from all full suite denominators. [Final test methods](Final-Deterministic-Cases.csv)

## Phase D regressions

12/12 added Phase D checks passed in the final uninstrumented report and 12/12 passed in the instrumented report. They exercise partial merge, explicit and stale confirmation, quote handling, EV routing, withheld/authorized/invalid CoC, related history, arrival and the light/persistence boundary. The corrected appearance test retains its original assertion and does not add a method to the standard suite. [Exact methods](Phase-D-Regression-Results.csv)

## Six existing skips

- LiveGeminiCapabilitySmokeTest.liveAcceptanceRequestYieldsAValidCapabilityOnlyProfileThatF07Consumes — Environment variable [PHOTOPILOT_LIVE_GEMINI] does not exist
- ShutterCountRealSampleTest.realPhotoMatchesTheIndependentReference — org.opentest4j.TestAbortedException: Assumption failed: real sample not configured
- LiveGeminiPlanSmokeTest.liveAirshowPlanIsGeneratedValidatedApprovedAndRevised — Environment variable [PHOTOPILOT_LIVE_GEMINI] does not exist
- LiveGeminiReviewSmokeTest.liveReviewInterpretsVerifiedStatisticsAndIsSavedOnlyOnConfirmation — Environment variable [PHOTOPILOT_LIVE_GEMINI] does not exist
- RawExifToolIntegrationTest.aRealRawPhotographWhenConfigured — org.opentest4j.TestAbortedException: Assumption failed: real RAW sample not configured
- LiveGeminiMiniAiSmokeTest.liveAnswersAreShortFollowUpAwareAndInTheUsersLanguage — Environment variable [PHOTOPILOT_LIVE_GEMINI] does not exist

## Remaining uninstrumented failures

The final uninstrumented run reported zero failures and zero errors.
