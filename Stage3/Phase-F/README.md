# PhotoPilot technical release

**2026-12-14** · [Build, launch and evaluate](../README.md) · [Original official evidence](cases/README.md) · [Current agent profile](../course-demo/requirement.md)

The Stage 3 adapter uses one Java session per Case and the same services, calculator and persistence checks as the desktop. The release covers engineering and technical evidence. Student judgments and the academic report are separate.

| Question | Answer and evidence |
| --- | --- |
| Which version ran? | [Original official agent](../Phase-C2/Baseline-Manifest.json) `ba6a64a` with the [original profile](../Phase-C1/Original-Official-Profile.md). Final [Java and JUnit revision](https://github.com/zboToronto/PhotoPilot/commit/24f31faa77cfcf09db648fb7ab67f2a09db73d20) `24f31fa`. Later documentation and standalone checks have their own commits. |
| What did the original Judge find? | [Ten distinct Cases](cases/README.md), 98 Inputs, one pass, nine issues, zero insufficient-evidence verdicts. The 87 complete and 11 partial traces include one executed calculation, at [08.9](cases/Case-08.json). |
| What is exceptional? | Nine original invocations have the explicit ready line and both files. [04](cases/Case-04.json) has a recovered same-operation Judge report after a service error. Its original exit was 1. The original log lacks the ready line. Course acceptance of this exception is unresolved. |
| What changed? | [Fourteen defect groups](Defects.md), [matched failing and passing checks](Regression-Pairs.csv) and [eight scripted approval comparisons](Control-Comparisons.json). Changes address planning claims, tool authorization, failed requests, stale gear reviews, frame handling and equipment evidence. |
| What passed? | [Clean evaluation package](Verification.md), 1,071 passes of 1,077 reported, six skips, zero failures or errors. A separate coverage build matched every named outcome. [JaCoCo](Coverage.csv) measured 95.69% line and 78.18% branch coverage. [Runtime checks](Runtime-Checks.json) cover the CLI, JAR, Linux image and offline preflight. |
| What did the replays establish? | [95 archive replays and 55 scripted checks](Behavioral.md), 978 local Inputs. All 55 checks passed. Of [40 authored designs](Behavioral-Tests.csv), 13 passed in their specified channels. Live behavior for 26 and exact event retrieval for one remain unverified. No new hosted Judge or live inference ran in Phase F. |
| What happened after the 14 Dec release? | [15 Dec supplemental attempt](../Phase-F-Supplement/Case04/README.md) used the same signed Case 04 and live Gemini. Ten submissions were saved. A KUMA quota error left the Judge operation unaccepted. The attempt is incomplete and excluded from these release counts. |
| Where is the implementation? | [Design changes](Architecture.md), [feature map](Traceability.md) and [method-level matrix](Traceability.csv) link F01–F11, N01–N02, S01–S04 and the evaluation entry point to the original reports, diagrams, source and passing tests. |

## Inspect locally without an account

Run from the repository root using Python 3.10 or newer. No network, SDK, personal data, keys or paid operations are needed for these two inspections.

```bash
python Stage3/Phase-F/tools/verify_cases.py
python Stage3/Phase-F/tools/verify_ledger.py
```

The first command checks the original Case projection, original digest references, trace states and redactions. The second checks [569 build inputs](Release-Files.csv), the [named JUnit inventory](Deterministic-Tests.csv), [build attempts](Test-Runs.csv), [traceability joins](Trace-Links.csv) and [local sessions](Local-Sessions.csv). To reproduce the technical checks, follow the [clean-clone instructions](../README.md#build-and-tests). Run the [component probes](Behavioral.md#reproduce-the-six-component-checks) separately.

## Evidence boundaries

- Original C2 [attempts](../Phase-C2/Official-KUMA-Results.csv) include four incomplete attempts outside the paired ten. Read each [Case](cases/README.md) alongside the [local replay excerpts](Case-Retests.json). A blocked write can leave the user task incomplete.
- [Phase D](../Phase-D/Phase-D-Review.md) includes three separately identified hosted retests of signed Cases. [Phase E](../Phase-E/Phase-E-Review.md) is a historical snapshot. Its unresolved daylight finding led to PF01. Historical terms such as “final” refer to the named phase.
- Raw traces, private archives, authentication records, Maven caches, student review materials and generated binaries are outside this release. The public D evidence index omits three private SDK request filenames. Historical commit references for local D and E evidence can refer to unpublished local snapshots. Public D and E integration commits are `4004d48` and `9a47c55` respectively. The original production revisions remain identifiable.
- The [technical limitations](Defects.md#distinguishing-other-failures) include bounded language recognition, incomplete model evidence, unsupported workflows and platform coverage. No result here establishes a new hosted pass rate.