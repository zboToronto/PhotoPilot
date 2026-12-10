# Phase C2 artifact index

| Document or data | Contents |
| --- | --- |
| [Phase-C2-Review.md](Phase-C2-Review.md) | Completion, outcomes, blockers and recommendations |
| [Baseline-Manifest.json](Baseline-Manifest.json) | Frozen commits, source trees, hashes and execution image |
| [Environment-Verification.md](Environment-Verification.md) | Runtime versions, authentication, build and infrastructure observations |
| [Smoke-Test-Results.md](Smoke-Test-Results.md) | Local and official gate evidence |
| [Baseline-Evaluation-Report.md](Baseline-Evaluation-Report.md) | Counts, denominators and conclusions |
| [Behavioral-Test-Results.csv](Behavioral-Test-Results.csv) | Verdicts for all 40 frozen authored IDs |
| [Execution-Attempts.csv](Execution-Attempts.csv) | One row per actual local invocation, including replacements |
| [Requirement-Level-Results.csv](Requirement-Level-Results.csv), [Category-Level-Results.csv](Category-Level-Results.csv), [Channel-Level-Results.csv](Channel-Level-Results.csv) | Unique authored cases by requirement, category, and route |
| [Official-KUMA-Results.csv](Official-KUMA-Results.csv), [Official-Case-Reviews.md](Official-Case-Reviews.md) | Official attempts, original Judge results and independent assessments |
| [Product-Side-Results.csv](Product-Side-Results.csv) | Exact probes, supported checks and the F02 gap |
| [Requirements-Test-Traceability-Results.csv](Requirements-Test-Traceability-Results.csv) | Phase C1 traceability augmented with results, evidence and failure IDs |
| [Failure-Register.csv](Failure-Register.csv), [Failure-Analysis.md](Failure-Analysis.md) | Decisive evidence, likely causes and confidence |
| [Non-Determinism-Analysis.md](Non-Determinism-Analysis.md), [Repetition-Results.csv](Repetition-Results.csv) | Independent repetitions and replacement attempts |
| [Resource-Usage.md](Resource-Usage.md), [Evaluation-Counts.json](Evaluation-Counts.json) | Measured durations, observable calls and unavailable metrics |
| [Known-Limitations.md](Known-Limitations.md), [Production-Integrity-Verification.md](Production-Integrity-Verification.md) | Scope, provenance and protected baselines |
| [Phase-D-Recommendations.md](Phase-D-Recommendations.md) | Prioritized future investigations, without production changes |
| [Runtime-Evidence-Index.json](Runtime-Evidence-Index.json) | Original evidence paths, SHA-256 values and sizes |
| [Tools](Tools) | Bounded execution helpers, synthetic test probes, reviewed verdicts and report extraction |

The local raw evidence root is `Project/Stage3/Phase-C2-Evidence`, next to the Stage 3 checkout. It contains `local`, `hosted` and `Environment` rather than duplicating logs into a tracked Evidence directory. Original Phase A, B2 and C1 evidence resides in its existing locations.
