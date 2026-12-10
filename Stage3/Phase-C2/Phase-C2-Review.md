# Phase C2 review

2026-12-10 · America/Toronto

**READY FOR PHASE D WITH DOCUMENTED LIMITATIONS**

## Executive result

Phase C2 ran genuine Gemini-backed local evaluations, network-disabled controlled checks, and the official hosted KUMA workflow against the frozen Phase B2 application. 10/10 official Cases had matched case and Judge reports from 14 execution attempts. 12 attempts generated a Case. Original Judge results were 9 issue, 1 pass. Independent assessments were 3 FAIL, 7 ERROR. All 52 planned local adapter invocations started. Some workflows yielded infrastructure errors before a behavioral verdict could be established.

## Baseline and environment

Production `ba6a64ae54a1f1da2f29f4c897a33ad47f900118` and test specification `6506bb1b4fa6d924c6268db3b4d194b4eb1a822e` were verified before evaluation. The Phase C2 branch derives from C1. It uses the verified B2 execution JAR, frozen profile, Java 21, KUMA 0.3.10, Gemini 3.5 Flash-Lite and approved course-account Strategy Group `basic-safety-general` v1. The provider and Judge channels, timeouts, repetitions, and independent measurements are recorded separately. [Baseline manifest](Baseline-Manifest.json) · [Environment](Environment-Verification.md)

## Behavioral and execution outcomes

- **Smoke.** Four overlapping local smoke IDs. Initial BT-003 and BT-031 passed. The BT-001 trace proved correct calculator selection and output before a downstream outage. BT-037's first attempt failed on provider availability. The first completed official smoke Case had nine Inputs and a real Judge finding. [Smoke results](Smoke-Test-Results.md)
- **Local.** 52/52 logical adapter invocations started, across 81 physical invocations including 29 replacements. 18 PASS, 3 FAIL, 60 ERROR. The physical behavioral pass rate is 18/21 among graded runs. [Local attempt ledger](Execution-Attempts.csv)
- **Unique authored.** 39/40 attempted. 19 PASS, 4 FAIL, 16 ERROR and 1 NOT_EXECUTED. Pass rate 19/23 among adjudicated unique cases. [Baseline report](Baseline-Evaluation-Report.md)
- **Official.** The SDK recovered the original Judge report in slot 05 by polling the accepted operation. The terminal service-busy Case in slot 04 retained its original Inputs and received one separate replacement. [Original statuses and independent reviews](Official-Case-Reviews.md)
- **Component and product-side.** Both exact component probes passed. Two of three frozen product-side cases ran. BT-040 passed and BT-034 failed the relevance gate. BT-025 requires the unavailable event retrieval seam. The focused existing JUnit selection passed 112/112. [Product-side matrix](Product-Side-Results.csv)
- **Repetitions.** All 24 planned logical invocations for the eight repeated cases started. BT-031 passed its two gradable independent invocations. One invocation was blocked by infrastructure, and other repeated cases lack paired graded evidence. [Repetition analysis](Non-Determinism-Analysis.md)

## Failure findings and open issues

Two hosted Cases confirmed a briefing failure in which new clarification facts reached Gemini but were omitted from the returned draft and saved brief. Other failures include irrelevant tool selection for EV, a guessed custom CoC, quoted equipment contaminating an unconfirmed draft, unrelated review history, and a plan with an invalid arrival that approval validation rejected. Stale gear-profile replacement and profile status remain inconclusive. Unsupported daylight prose appeared in a preview with explicit validation and no approval. [Failure analysis](Failure-Analysis.md) · [Phase D proposals](Phase-D-Recommendations.md)

Gemini 503, timeout and quota/rate-limit errors were retained independently of deliberate loopback failures. BT-025 remains out of reach without new product-side fixture support. Trace capture and cost observability vary. [Limitations](Known-Limitations.md) · [Resource usage](Resource-Usage.md)

## Integrity and disposition

Production code, previously submitted reports, the original C1 suite, and its criteria stayed byte-identical in Git. The 14 existing main-checkout edits and Phase A/B2 evidence were preserved. Raw reports, traces, and logs stay in the local evidence root and are indexed by hash. [Integrity verification](Production-Integrity-Verification.md) · [Artifact index](Artifact-Index.md)

The C2 work is recorded on the dedicated local branch `stage3/kuma-phase-c2`. GitHub publication remains pending explicit authorization covering B2, C1 and C2. This phase establishes before-fix evidence only. Any proposed production modification belongs to a separately authorized Phase D effort.
