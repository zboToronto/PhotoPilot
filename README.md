# PhotoPilot

PhotoPilot is a Java 21 photography planner for the EECS 3311 course project. The JavaFX desktop and command line share application services for session history, equipment, technical calculations, reviewed plans and post-shoot analysis. English and Simplified Chinese are available in the desktop and CLI.

## Stage 3 testing and validation

**[Start with the Stage 3 build and verification guide](Stage3/README.md).** It covers the headless Java entry point, deterministic tests, Docker preflight, controlled replays and a separate credit-consuming evaluation workflow. The technical release precedes the student's personal Case reviews and academic report.

| Inspect | Where to start |
| --- | --- |
| Original official evaluation | [Ten Case and Judge records](Stage3/Phase-F/cases/README.md) · [Original agent profile](Stage3/Phase-C1/Original-Official-Profile.md) |
| Supplemental Case 04 attempt | [Ten live Inputs, no accepted Judge operation](Stage3/Phase-F-Supplement/Case04/README.md) · 15 Dec 2026, incomplete |
| Current agent | [Evaluation source](Stage2/src/kuma/java/com/photopilot/evaluation) · [Profile](Stage3/course-demo/requirement.md) · [Build](Stage2/pom.xml) |
| Tests and evidence | [Technical results](Stage3/Phase-F/README.md) · [JUnit](Stage2/src/test/java/com/photopilot) · [Protocol tests](Stage2/src/kuma/test/com/photopilot/evaluation) |
| Design and implementation | [Cross-stage traceability](Stage3/Phase-F/Traceability.md) · [Architecture changes](Stage3/Phase-F/Architecture.md) |
| Earlier submissions | [Stage 1 design](Stage1/Stage1PPP.pdf) · [Stage 1 UML](Stage1) · [Stage 2 submission index](Stage2/submission/README.md) · [Implementation report](Stage2/submission/report/stage2-report.pdf) |

The original Judge returned one pass and nine issues. Nine original logs show `report_ready`. [Case 04](Stage3/Phase-F/cases/Case-04.json) has a genuine recovered report and lacks that original line. All ten original outcomes remain visible.

## Local start

Install JDK 21 and set `JAVA_HOME`. The checked-in Maven wrapper downloads Maven 3.9.9 and dependencies on first use. For a small offline-behavior check after dependencies are available, run from a clean checkout with no keys.

**PowerShell**

```powershell
Set-Location Stage2
.\mvnw.cmd -B -Pkuma-eval '-Dtest=BootstrapTest,PhotoPilotEvalProtocolTest,EvalTelemetryTest' clean package
```

**Bash**

```bash
cd Stage2
sh ./mvnw -B -Pkuma-eval '-Dtest=BootstrapTest,PhotoPilotEvalProtocolTest,EvalTelemetryTest' clean package
```

These commands select a subset and build `target/photopilot-0.1.0-SNAPSHOT-eval.jar`. For the full desktop tests, launch commands and storage options, see [Stage 2](Stage2/README.md) and the [Stage 3 guide](Stage3/README.md). The desktop uses a graphical display. The evaluation JAR runs headlessly.

## Provider configuration

Local session management, inventory, calculations, controlled fixtures and historical inspection work without model credentials. Live interpretation, planning and ranking use Gemini through `PhotoPilotAgent`. External lookups can use network services independently of Gemini.

For your own authorized live work, set `LLM_API_KEY` in a private shell or use a local ignored `.env` based on [the placeholder example](.env.example). The application checks the environment first, then the repository-level file when launched from `Stage2`. Restart after changing configuration. The [connection diagnostic](Stage2/README.md#gemini-connection-smoke-test-ai-test) sends a real model request. The evaluation container takes variables explicitly. Reserve `KUMA_API_KEY` for the official runner. Keep keys, private photos, personal profiles and raw SDK result directories out of Git.

See the [feature ledger](docs/FEATURE_STATUS.md) for historical checks and scope limits, including the earlier demonstration index.
