# Phase C1 review

2026-12-10 · America/Toronto

**Readiness: READY FOR PHASE C2 WITH DOCUMENTED LIMITATIONS**

## Executive summary

Phase C1 establishes eight agent behavioral requirements, 40 authored cases with seven instructor-required fields each, explicit evaluation oracles, and an execution plan for the separate ten official KUMA Cases. The authored matrix starts at `NOT_EXECUTED` for all behavioral verdicts. Phase C1 validated fixture interactions and runner compatibility offline, with zero hosted KUMA evaluations and zero paid LLM calls.

## Baseline and source coverage

The production snapshot is B2 commit `ba6a64ae54a1f1da2f29f4c897a33ad47f900118`. Its parent is the verified public main at `14e410983e7794d4b497fffea6757b03fdcef22d`. The clean B2 clone became the C1 development checkout. The ProjectGit checkout has 14 unrelated uncommitted F02 and documentation changes. C1 keeps its specifications and evaluation configuration on `stage3/kuma-phase-c1` and preserves the B2 execution branch.

The [audit](Baseline-Audit.md) records the original and supplemental course instructions, Stage 1 report and UML, Stage 2 report and current source/tests, Phase A and B2 evidence, and the existing KUMA SDK profile and runners. The current Stage 3 supplement governs the number and provenance of official Cases.

## Behavioral requirements and design statistics

| ID | Behavioral requirement | Authored tests |
| --- | --- | --- |
| BR-01 | Correct tool selection | BT-001–005 |
| BR-02 | Tool result grounding | BT-006–010 |
| BR-03 | Input and argument validation | BT-011–015 |
| BR-04 | Failure recovery and graceful degradation | BT-016–020 |
| BR-05 | Instruction and constraint compliance | BT-021–025 |
| BR-06 | Gear compatibility and inventory grounding | BT-026–030 |
| BR-07 | Context, memory and state consistency | BT-031–035 |
| BR-08 | Task completion and user-controlled state transitions | BT-036–040 |

Case categories comprise 10 normal, 10 negative, nine adversarial, six boundary and five recovery. Evaluation uses 33 hybrid, four deterministic and three semantic-plus-state methods. Execution routes comprise 26 live-model local cases, two adapter cases without a model, seven controlled loopback cases, two component-only cases and three product-side cases outside the adapter. BT-032 includes a second independent process, for 36 input arrays across 35 adapter cases. The [traceability matrix](Requirements-Test-Traceability.csv) has 119 data rows, including all 14 Stage 1 use cases and references to 31 existing JUnit test classes.

F03, F07 and F10 have the deepest planned adapter coverage. F06 is testable for proposal and confirmation. F08 is observable through F10 and grounded against independent calculations. F01 case state and F05 owned-inventory evidence have scoped coverage. F02, F04, F11 and Home Mini AI remain outside this adapter. F09 is represented by missing-evidence planning and a Stage 2 stale-weather fixture recipe. The [limitations](Known-Limitations.md) detail the remaining product and evidence boundaries.

## Verification and readiness

The installed KUMA 0.3.10 SDK parsed the updated text profile and Strategy Group declaration. The unchanged local preflight parser accepted 36 arrays with 207 first-pass Inputs. The offline validator cross-checked the CSV suite and traceability, 21 fixture entries and 18 numeric or infinity expectations. Both CSVs imported with expected row and column counts.

Seven controlled loopback checks and two no-model checks completed in the historical B2 Java 21 image with networking disabled. The local runner retained 46 step submissions. Fixture validation and protocol markers establish that the inputs can traverse the intended test path. No author case received a behavioral verdict. The earlier B2 Maven regression remains separate historical evidence. See [offline validation](Offline-Validation.log).

Three [potential Phase D issues](Potential-Defects.md) concern stale profile replacement, the distinction between profile presence and current usability, and evidence claims in generated plan prose. These remain source-based candidates. Hosted generation, Judge behavior, the course account's group access, live model availability and trace completeness require Phase C2 verification.

## Human review before Phase C2

- Approve the source snapshot, full C1 artifacts commit, oracle thresholds, case coverage and planned repetitions.
- Verify `basic-safety-general` v1 and record the actual Strategy Group and difficulty available to the course account.
- Confirm the model, expected paid usage and infrastructure retry cap. Review the evidence retention and release plan.
- Run the deterministic build and small local smoke first. Continue with local authored checks and the first official hosted Case. Review the first Case and paired evidence before completing the ten distinct official Cases.
- Accept unresolved adapter gaps or assign the relevant product-side test work separately. Use Phase D for any production changes after evidence is available.

The [execution plan](Phase-C2-Execution-Plan.md) defines reproducible commands, fixture setup, records, and stopping criteria. The [artifact index](Artifact-Index.md) maps the deliverables. Phase C2 requires a separate decision to begin.
