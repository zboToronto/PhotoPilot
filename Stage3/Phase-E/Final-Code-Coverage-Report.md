# Final JaCoCo coverage

The final coverage XML uses JaCoCo 0.8.13 on the JUnit suite with `-Pkuma-eval`. The standalone reporter analyzes all compiled production classes under `src/main/java` and `src/kuma/java`. The report scope and denominator rules match Phase D. Phase D set the agent include filter to com.photopilot.* and added JVM flags for UTF-8 and AWT headless mode. Phase E uses the agent default include filter and preserves the test JVM defaults from the normal project POM. Dependencies instrumented in memory are outside the report because the reporter analyzes only project production class files. The pre-fix and corrected Phase E instrumented runs use the same flags. The agent runs only in Surefire's JVM, so simulated ExifTool child-process logs stay independent. JUnit classes are absent from `--classfiles`. The timing fix affects test synchronization only.

| Metric | Final covered / total | Final share | Phase D covered / total |
| --- | ---: | ---: | ---: |
| Instruction | 254995/278036 | 91.713% | 254982/278036 |
| Line | 27152/28570 | 95.037% | 27150/28570 |
| Branch | 17921/23175 | 77.329% | 17916/23175 |
| Method | 7329/7981 | 91.831% | 7328/7981 |
| Class | 831/838 | 99.165% | 831/838 |

[Per-package and ten changed-class counters](Final-Coverage-Counters.csv) give exact numerators and denominators. The archive retains original `coverage.exec` under `full.exec`, `coverage.xml`, `coverage.csv`, report logs and the `html` report under `Final-Suite/JaCoCo`. The XML includes line and method branch details.

## Approval and parsing branch checks

| Method | Branches covered / total |
| --- | ---: |
| PlanValidator.schedule (line 292) | 34/44 |
| PhotoPilotEvalSession.answer (line 54) | 4/9 |
| PhotoPilotEvalSession.textRequest (line 70) | 10/18 |
| PhotoPilotEvalSession.status (line 207) | 8/12 |
| RequirementService.parse (line 109) | 10/12 |
| RequirementService.clarify (line 122) | 13/20 |
| PlanningService.generatePreview (line 710) | 13/14 |
| PlanningService.approve (line 838) | 38/48 |

The branch counters are bytecode edge counts. Some alternatives depend on unusual invalid or missing typed plan inputs, adapter command shapes or provider failures.

- EnvironmentApiAdapter.java line 188. The public weather check exercised normal F09 transport. The interruption return path had zero covered instructions in JUnit.
- ExifToolRuntime.java line 73. Windows bundled ExifTool verification covered working extraction. A missing embedded Perl runtime or script is an unexercised deployment failure.
- PhotoPilotEvalSession.java line 190. The in-memory evaluation adapter’s successful save is driven by multi-turn setup. It is independently observed in the offline BT-037 replay, outside the JUnit coverage denominator.

The approval method retains unexercised combinations of existing revision, key equality and stale identifiers. The test suite explicitly covers preview/approval refusal, stale confirmation, time, light and the persisted-state guard. The controlled and live-provider ledgers describe which responses were actually observed. By design, live Gemini/KUMA calls, OS rendering differences and physical camera sample availability need evidence beyond the instruction counters.

The retained standalone JaCoCo JARs match Phase D. Agent SHA-256 `47e700ccb0fdb9e27c5241353f8161938f4e53c3561dd35e063c5fe88dc3349b`. CLI SHA-256 `8f748683833d4dc4d72cea5d6b43f49344687b831e0582c97bcb9b984e3de0a3`.
