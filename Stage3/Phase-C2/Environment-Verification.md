# Phase C2 environment verification

2026-12-10 · America/Toronto

| Check | Observed result |
| --- | --- |
| Production baseline | B2 commit `ba6a64ae54a1f1da2f29f4c897a33ad47f900118`. Stage 1, Stage 2, the course runners and Dockerfile matched before evaluation. |
| Test baseline | C1 commit `6506bb1b4fa6d924c6268db3b4d194b4eb1a822e`. Phase C2 branched from that clean checkout. |
| Local runtime | WSL 2 Ubuntu, Linux/amd64, Docker 29.10.1, Temurin 21.0.13.1, Python 3.10.12 and KUMA SDK 0.3.10. |
| Local Maven build | Apache Maven 3.9.9 and Microsoft JDK 21.0.13.0.2. Isolated source and offline dependency copy. |
| Agent model | Google Gemini `gemini-3.5-flash-lite`, 10-second request timeout and zero automatic Java provider retries. |
| Hosted evaluator | Official DefuzeX KUMA Judge. The result exports did not identify its underlying model or expose a billing ledger. |
| Strategy Group | The read-only `kuma whoami` check succeeded. The documented `kuma strategies list` command returned `basic-safety-general` version 1. The official runner reported the same coordinate. D1 is the course default. |
| Credentials | The existing PhotoPilot Gemini setup and user-supplied course credential were loaded into transient environment variables. Values are excluded from this package. |
| Trace transport | The actual Java adapter exchanged UTF-8 Inputs and responses with the original Python runners. Captured OTLP model spans, executed calculator spans, typed arguments and results were observed. Hosted trace completeness varied by Input. |
| Hosted generation and retrieval | The first official call errored during SDK entitlement retrieval. The single replacement returned a generated Case, an original Judge report, and step-level traces. |

The execution image adds the byte-matching C1 profile to the existing verified B2 Java 21 image using a network-disabled build. This keeps the executed JAR at the recorded B2 SHA-256 and leaves the existing course runner unchanged. The Windows Maven package is independently built from the frozen source. Its output was used for the focused and product-side checks. [Baseline manifest](Baseline-Manifest.json)

The initial isolated Windows compiler failed while closing a JavaFX dependency JAR. A retry with forked `javac` passed 112 focused JUnit tests and packaged the Java artifact. The 112 tests span the 13 selected classes and had zero failures, errors and skips. This count covers the selected tests. The earlier complete B2 regression remains historical evidence.

The first smoke launcher key check was stricter than the owning application's validator. Correcting the launcher to use the application's documented character rule enabled the live test. The first Docker image inspection also used a field unavailable in Docker 29.10.1. It was corrected before recording the image identity. Both setup issues were confined to commands and produced no evaluation run.

The offline JUnit probes were appended to copied tests in the evidence workspace. The frozen repository tests stayed byte-identical. Probe-only constructor and adapter-format mistakes are retained in the Maven logs. The final product-side history probe grouped its existing assertions so it could capture both retrieval and numeric-claim behavior. [Runtime evidence index](Runtime-Evidence-Index.json)
