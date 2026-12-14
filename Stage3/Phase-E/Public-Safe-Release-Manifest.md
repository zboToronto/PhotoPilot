# Public-safe release manifest

## Required source and evidence

| Include after publication authorization | Location and check |
| --- | --- |
| Existing Stage 1 and Stage 2 submissions | `Stage1/` and `Stage2/submission/`, verified unchanged against the Phase D evidence baseline. |
| Application and normal build | `Stage2/pom.xml`, `Stage2/src/main/`, `Stage2/src/test/`, resources, build wrapper and README. Windows JDK 21 and Maven 3.9.9 were used for verification. |
| Opt-in agent integration | `Stage2/src/kuma/`, `Stage3/course-demo/` and frozen C1 definitions. The KUMA path uses the actual shared business services with per-case isolation. |
| Evaluation records | Phase C2 original Judge status and individual Case reviews, Phase D matched-subset evidence, Phase E ledgers, traceability, commands and private archive index. |
| Shareable original signed Case and Judge evidence | Use the [redacted original Case and Judge excerpts](Public-Original-KUMA-Excerpts.json). The export preserves each original verdict, stable Run and Case identifiers, observed response excerpts and source hashes. Full signed originals, signing material and raw trace payloads stay in the private archive. |
| Final course report | Phase F will produce the instructor-specified `stage3-report` Word or PDF with the student's own review. It is pending. |

The artifact index distinguishes public summaries from local raw outputs. Full Surefire and KUMA runtime archives include tool or environment metadata and should remain private. Image exports require visual review. Generated build archives, local credential files, private account payloads and unsigned traces are excluded from the tracked Phase E package. Existing Phase D and Phase C2 tracked presence is verified by Git identity. The local stage branch spans unpublished B2 through Phase E work. Publication of those commits on the existing course repository requires explicit authorization and a check of the final Phase F artifacts and instructor access.
