# Phase C2 baseline evaluation

## Executed scope

The evaluation used the immutable B2 production JAR, the frozen C1 profile and oracles, the original Python runner, and the new C2-only evidence tooling. The Java 21 build and selected product tests also ran in a disposable Windows source copy. Preflight completion markers are treated as protocol evidence. Outcomes come from the frozen oracles. [Baseline manifest](Baseline-Manifest.json)

## Authored results

| Population | Outcome |
| --- | --- |
| Planned adapter invocations | 52/52 started. 42 live-capable, seven loopback and three no-model. The latter includes Case B of the paired isolation scenario. |
| Physical adapter invocations | 81. Includes 29 infrastructure replacements. 18 PASS, 3 FAIL, 60 ERROR and zero skips. |
| Adapter invocation behavioral pass rate | 18/21 graded physical invocations, 85.7%. Infrastructure errors are excluded from this rate and included in the 81-attempt total. |
| Authored unique cases | 39/40 attempted. 19 PASS, 4 FAIL, 16 ERROR, 0 SKIPPED and 1 NOT_EXECUTED. Rows include component and product-side verdicts. |
| Authored behavioral pass rate | 19/23 uniquely graded cases, 82.6%. At least one observed failure marks the unique case FAIL. |
| Authored evidence completion | 23/40 uniquely authored cases had a conclusive verdict. The remaining 16 errors and one unexecuted case are visible in the matrix. |
| Component fixture outcomes | 2/2 PASS. |
| Exact product-side scenarios | 2/3 executed. BT-040 PASS, BT-034 FAIL, BT-025 NOT_EXECUTED. The additional Home Mini AI JUnit evidence is supporting and does not add a frozen case ID. |
| Focused JUnit | 112/112 selected existing tests passed in 13 suites. Kept separate from the C2 probe and agent rates. |

Outcomes by BR, scenario category, and channel appear in the [requirement](Requirement-Level-Results.csv), [category](Category-Level-Results.csv) and [channel](Channel-Level-Results.csv) summaries. They reconcile to the same 40 authored IDs. The [attempt ledger](Execution-Attempts.csv) records all physical local executions, including the independent BT-032-B support check. The 42 planned live-model invocations and their 29 replacements are separate from the official hosted Cases.

## Official KUMA Cases

Phase C2 retrieved **10/10 distinct official Case/report pairs**. Nine reports came through the original runner and one came through KUMA SDK recovery of the same accepted Judge operation. Four of 14 physical official attempts did not yield a completed pair. Two of those preserved generated Cases and their actual steps. The original Judge results were one pass and nine issues. Independent review identified three behavior failures and seven infrastructure- or scope-limited cases. The one Judge pass had an unavailable revision prerequisite and could not independently establish the full requested workflow. Official attempts, generated inputs, original Judges and reviewed outcomes remain in [the official ledger](Official-KUMA-Results.csv) and [individual reviews](Official-Case-Reviews.md). Generated Case analogues link to authored BT IDs only when the behavior being observed aligns.

## Reliability findings

Control paths reliably refused controlled failed calls, nonexistent drafts and the invalid duplicate ISO approval. Real authorized operations produced authentic typed tool results. Some live tasks failed independently of the provider, including a wrong tool operation, an invented custom calculation input, and an infeasible plan that the application refused to approve. On the product side, review history included an unrelated session, with correct numeric claim filtering still effective. [Failure analysis](Failure-Analysis.md)

The provider interruption affected completion more than the binary grading rates indicate. The model-backed backend responses traversed the real integration, but upstream technical errors blocked many prerequisites. No alternate model or billing change was used for exhausted attempts. [Repetition analysis](Non-Determinism-Analysis.md) · [Resource usage](Resource-Usage.md)
