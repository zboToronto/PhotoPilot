# Phase C1 artifact index

Start with the [Phase C1 review](Phase-C1-Review.md). All Phase C1 artifacts are versioned on the C1 development branch in the existing isolated B2 clone. The repository path `Stage3/Phase-C1` is the canonical deliverable directory.

| Artifact | Purpose |
| --- | --- |
| [Phase-C1-Review.md](Phase-C1-Review.md) | Review, counts and decisions to approve |
| [Baseline-Audit.md](Baseline-Audit.md) | Git state, evidence sources and execution boundaries |
| [Behavioral-Requirements.md](Behavioral-Requirements.md) | Eight source-grounded behavioral requirements |
| [Behavioral-Test-Specification.md](Behavioral-Test-Specification.md) | Human-readable cases with the seven course fields and expected events |
| [Behavioral-Test-Matrix.csv](Behavioral-Test-Matrix.csv) | Filterable 40-case data and initial statuses |
| [Requirements-Test-Traceability.csv](Requirements-Test-Traceability.csv) | Stage 1 features/use cases, Stage 2 components, Stage 3 checks and future evidence |
| [Evaluation-Criteria.md](Evaluation-Criteria.md) | Oracle, Judge mapping and evaluation change control |
| [Known-Limitations.md](Known-Limitations.md) | Feature, execution and observability boundaries |
| [Potential-Defects.md](Potential-Defects.md) | Source-based candidates for Phase D |
| [Phase-C2-Execution-Plan.md](Phase-C2-Execution-Plan.md) | Immutable baseline, reproducible commands, counts and completion criteria |
| [Offline-Validation.log](Offline-Validation.log) | Observed SDK, definition, fixture and integrity validation |
| [Original official generator profile](Original-Official-Profile.md) | Frozen C2 profile aligned with BR-01–08. The [current profile](../course-demo/requirement.md) also describes explicit replacement. |
| [Local fixture and input catalog](../course-demo/self-check/phase-c1/README.md) | Inputs, numeric fixtures, seven loopback scripts and offline validator |

The checked-in Python helper starts a local Gemini-shaped endpoint for the existing preflight only. The build, official runner, preflight runner and Java production code remain at the B2 snapshot. Stage 2 report files and the Stage 1 submission were preserved. The two project tracking documents link to the C1 evidence.

Raw local validation working files reside in the EECS3311 workspace under `tmp/phase-c1-references/fixture-checks`. Course Phase A/B2 artifacts are held separately in `Project/Stage3`. C2 evidence paths in this package are planned destinations. See the [baseline plan](Phase-C2-Execution-Plan.md) for what to retain and publish.
