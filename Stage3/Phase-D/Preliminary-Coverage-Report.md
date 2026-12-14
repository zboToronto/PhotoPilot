# Preliminary JaCoCo coverage

The Phase D coverage build uses standalone JaCoCo 0.8.13. Maven's original project POM has no coverage profile. The temporary POM varies only the output directory and Surefire JVM options. JaCoCo instruments the test JVM, then the standalone report analyzes the final production class files in `src/main/java` and the opt-in `src/kuma/java` build. Test source classes are excluded from the coverage report.

Each metric divides covered by total executable lines, bytecode branches or methods for its named scope. A dash means that JaCoCo reports no units for that scope. Coverage is preliminary and synthetic fixtures exercise tool and approval paths without representing universal model behavior.


| Scope | Lines | Branches | Methods |
| --- | ---: | ---: | ---: |
| PhotoPilot Phase D | 27,150/28,570 (95.0%) | 17,916/23,175 (77.3%) | 7,328/7,981 (91.8%) |
| com.photopilot.agent | 432/457 (94.5%) | 244/333 (73.3%) | 84/94 (89.4%) |
| ↳ HistoryRetriever | 69/69 (100.0%) | 36/44 (81.8%) | 14/15 (93.3%) |
| ↳ PhotoPilotAgent | 108/111 (97.3%) | 79/104 (76.0%) | 12/12 (100.0%) |
| com.photopilot.application | 2,143/2,227 (96.2%) | 1,498/1,810 (82.8%) | 746/792 (94.2%) |
| ↳ RequirementForm | 96/96 (100.0%) | 78/95 (82.1%) | 26/26 (100.0%) |
| com.photopilot.evaluation | 179/346 (51.7%) | 111/277 (40.1%) | 34/61 (55.7%) |
| ↳ PhotoPilotEvalSession | 73/142 (51.4%) | 43/111 (38.7%) | 14/24 (58.3%) |
| com.photopilot.model | 2,035/2,096 (97.1%) | 1,214/1,672 (72.6%) | 830/863 (96.2%) |
| ↳ ShootRequirement | 103/105 (98.1%) | 82/118 (69.5%) | 42/42 (100.0%) |
| com.photopilot.service | 5,246/5,332 (98.4%) | 4,954/6,067 (81.7%) | 1,176/1,234 (95.3%) |
| ↳ PlanAssembly | 375/376 (99.7%) | 206/268 (76.9%) | 96/101 (95.0%) |
| ↳ PlanCalculationRequest | 57/57 (100.0%) | 38/56 (67.9%) | 7/7 (100.0%) |
| ↳ PlanningService | 526/535 (98.3%) | 333/450 (74.0%) | 84/92 (91.3%) |
| ↳ RequirementService | 251/259 (96.9%) | 206/274 (75.2%) | 45/50 (90.0%) |
| com.photopilot.validation | 898/942 (95.3%) | 904/1,156 (78.2%) | 240/248 (96.8%) |
| ↳ PlanValidator | 250/255 (98.0%) | 219/301 (72.8%) | 58/62 (93.5%) |

Source artifact `Evidence/JUnit/Verified-Candidate/coverage.xml`.
