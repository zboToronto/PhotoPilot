# Phase E artifact index

The summary files live in `Stage3/Phase-E` in the isolated checkout. Authentic raw outputs live in the separate local course directory `Project/Stage3/Phase-E/Evidence`. The final pass rehashed all 4,196 indexed files. The exact two configured credential values were absent from the raw archive and the staged package. Use the [path, size and SHA-256 inventory](Runtime-Evidence-Index.json) to resolve their private archive references.

| Area | Summary and derived records | Raw evidence relative to the archive |
| --- | --- | --- |
| Candidate and release | [Manifest](Final-Candidate-Manifest.json), [runtime verification and build hashes](Final-Runtime-Verification.json), [Phase E review](Phase-E-Review.md), [release readiness](Release-Readiness-Assessment.md), [public-safe manifest](Public-Safe-Release-Manifest.md) | `Logs/offline-image.txt`, `Final-Suite/Logs` |
| Rendering and regression | [Rendering investigation](JUnit-Failure-Investigation.md), [deterministic testing](Final-Deterministic-Test-Report.md), [run ledger](Deterministic-Run-Ledger.csv), [test cases](Final-Deterministic-Cases.csv), [Phase D regressions](Phase-D-Regression-Results.csv) | `JUnit`, `Final-Suite/JUnit` including XML, logs and execution receipts |
| Coverage | [Final coverage](Final-Code-Coverage-Report.md), [XML-derived counters](Final-Coverage-Counters.csv) | `Final-Suite/JaCoCo` including original HTML, XML, CSV, execution file and report log |
| Authored behavior | [40-case ledger](Final-Behavioral-Test-Results.csv), [physical attempts](Final-Execution-Attempts.csv), [eight requirements](Final-Requirement-Level-Results.csv), [supplemental offline replays](Final-Controlled-Replay-Results.csv), [provider readiness](Provider-Readiness.md) | `local`, `JUnit/qualified-probes` |
| Hosted comparison | [Matched case ledger](Final-Official-KUMA-Results.csv), [public-safe original Case excerpts](Public-Original-KUMA-Excerpts.json) | `Controlled-Replays` contains offline prefixes. Original signed Cases remain in `Stage3/Phase-C2-Evidence/hosted`. |
| Product side | [Product-side results](Final-Product-Side-Results.csv), [GUI and CLI report](GUI-CLI-Verification.md) | `Product-Side`, `Final-Suite/Screenshots`, targeted Surefire XML |
| Root causes and traceability | [Changes and outcome](Final-Before-After-Comparison.csv), [remaining issues](Final-Failure-Analysis.md), [traceability](Final-Requirements-Test-Traceability.csv) | Original Phase C2 and Phase D indexes, new Phase E evidence paths in ledgers |
| Integrity, cost and report | [Historical checks](Historical-Integrity.json), [resource accounting](Resource-Usage.md), [limitations](Remaining-Limitations.md), [instructions](Reproduction.md), [Phase F handoff](Phase-F-Report-Preparation.md) | `Logs`, historical source archives |

Full private traces can include environment data and raw provider output. Raw paths are relative and the public-safe files omit credentials and account payloads. Phase A, C1 and B2 raw evidence is linked through the historical integrity record and corresponding phase reviews.
