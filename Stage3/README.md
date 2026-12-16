# Stage 3 · Testing and validating PhotoPilot

**[Testing and Validation Report (PDF, 20 pages)](stage3-report.pdf)** · Local setup and Codex collaboration (pp. 2–5) · Deterministic tests (pp. 6–8) · KUMA evaluation and ten Case reviews (pp. 9–15) · Improvements and retests (pp. 16–20)

[Technical results](Phase-F/README.md) · [Ten original Cases](Phase-F/cases/README.md) · [Design changes](Phase-F/Architecture.md) · [Traceability](Phase-F/Traceability.md) · [Failure and retest records](Phase-F/Defects.md)

PhotoPilot's English evaluation workflow covers requirements, gear needs, matching, plan generation, revision and explicit approval. One Java process serves a Case and maintains its state across Inputs. The next Case starts in a new temporary workspace with a synthetic body and zoom. See the [current agent profile](course-demo/requirement.md) for accepted commands and limitations.

| Path | What it establishes | Network and credentials |
| --- | --- | --- |
| [Historical evidence](Phase-F/cases/README.md) | Compare the original 98 Inputs, agent outputs, traces and Judge messages | Python 3.10+, offline |
| [Build and tests](#build-and-tests) | Shared Java logic, GUI, CLI, protocol and telemetry | Initial dependency download. No model or KUMA key |
| [Offline Docker checks](#offline-docker-checks) | Local preflight and repeatable scripted scenarios using the actual JAR | Image acquisition/build can require network. Runs use `--network none` |
| [Live preflight](#live-preflight) | A local session with real Gemini calls | Internet, authorized model credentials, possible charges |
| [Official evaluation](#official-evaluation) | One new generated Case and hosted Judge operation | Internet, KUMA permissions and credits, model credentials and possible charges |

Nine original runs have both files and an explicit `report_ready` line. [Case 04](Phase-F/cases/Case-04.json) has a recovered original Judge report without that line. Pages 12 and 18 of the report explain the recovery and the separate retest.

**15 Dec 2026 · [Case 04 supplemental attempt](Phase-F-Supplement/Case04/README.md) is incomplete.** The released application processed the same ten signed Inputs. Gemini returned HTTP 503 during planning. KUMA separately rejected the Judge request for insufficient quota. No new verdict or `report_ready` was obtained. [Inspect the responses](Phase-F-Supplement/Case04/Attempt.json) or [check the public record offline](Phase-F-Supplement/Case04/verify_attempt.py).

## Requirements

- Use Git, a full **JDK 21** with `JAVA_HOME` set and `java` on `PATH`, and Python 3.10+ for the local check scripts. Use `python3` in place of `python` where needed. The checked-in Maven wrapper downloads pinned Maven 3.9.9 and resolves JavaFX 21.0.6, JUnit 5 and other dependencies. A separate JavaFX SDK is unnecessary.
- The verified desktop environment was Windows 11 x64 with a graphical session. The CLI and evaluation process are headless. The deployment runs Linux containers, tested with Docker under WSL 2 Ubuntu on amd64. On Linux or macOS use a platform-matched JDK and a working JavaFX display for desktop tests. Full native GUI parity on those systems remains unverified. The bundled ExifTool runtime is Windows x64. Real RAW and shutter-count validation require separately supplied samples.
- Use a clean shell. Leave `PHOTOPILOT_LIVE_GEMINI`, real sample variables, provider keys and custom endpoints unset for deterministic testing. Keep SDK stores outside the checkout. No private archive, downloaded classroom ZIP, developer Maven cache or prebuilt project image is needed for these instructions.
- The first wrapper build needs Maven Central. The first Docker build can need the public Temurin base, Ubuntu packages and PyPI. For offline Maven repeats, add `-o` only after dependencies and plugins for the requested goals are present.

Clone from a parent directory. Run each later block from the **repository root** in the same shell unless it specifies another location.

```bash
git clone --branch main https://github.com/zboToronto/PhotoPilot.git
cd PhotoPilot
git rev-parse HEAD
python Stage3/Phase-F/tools/verify_cases.py
python Stage3/Phase-F/tools/verify_ledger.py
```

These commands also work in PowerShell. The first check compares the public Cases with the original file-digest references. The second verifies the code and test ledgers. Neither contacts the Judge. Inspect [the archived profile](Phase-C1/Original-Official-Profile.md) when interpreting C2. The shipped profile documents the newer explicit replacement action.

## Build and tests

The ordinary build runs the desktop tests. The `kuma-eval` profile adds the [evaluation source](../Stage2/src/kuma/java/com/photopilot/evaluation), [protocol and telemetry tests](../Stage2/src/kuma/test/com/photopilot/evaluation), OpenTelemetry SDK/exporter and a shaded headless JAR. Its main class is `com.photopilot.evaluation.PhotoPilotEvalMain`. The two commands overlap, so report separate totals. Maven stops with an error on test failures. Inspect `Stage2/target/surefire-reports/TEST-*.xml` before the next clean build.

**PowerShell**

```powershell
Push-Location Stage2
try {
    .\mvnw.cmd -version
    .\mvnw.cmd -B clean test
    if ($LASTEXITCODE) { throw 'Desktop suite failed' }
    .\mvnw.cmd -B -Pkuma-eval clean package
    if ($LASTEXITCODE) { throw 'Evaluation package failed' }
} finally { Pop-Location }
$jar = 'Stage2/target/photopilot-0.1.0-SNAPSHOT-eval.jar'
python Stage3/Phase-F/tools/verify_jar.py $jar
if ($LASTEXITCODE) { throw 'JAR check failed' }
python Stage3/Phase-F/tools/verify_cli.py
if ($LASTEXITCODE) { throw 'CLI check failed' }
Copy-Item -LiteralPath $jar -Destination Stage3/course-demo/my-agent.jar
```

**Bash**

```bash
(cd Stage2 && sh ./mvnw -version &&
  sh ./mvnw -B clean test &&
  sh ./mvnw -B -Pkuma-eval clean package) &&
jar=Stage2/target/photopilot-0.1.0-SNAPSHOT-eval.jar &&
python Stage3/Phase-F/tools/verify_jar.py "$jar" &&
python Stage3/Phase-F/tools/verify_cli.py &&
cp "$jar" Stage3/course-demo/my-agent.jar
```

For a **headless subset** use the [root quick build](../README.md#local-start) in place of the two full Maven runs. Return to the repository root for the JAR checks and copy step. That subset excludes the GUI and most application tests. The packaged command is `java -jar Stage3/course-demo/my-agent.jar --eval-session`. It reads JSON Lines until EOF. The verifier checks IDs, one output per valid request, stderr-only diagnostics, invalid frames, isolation and cleanup. A standalone process without a trace receiver returns `telemetry_export_ok=false`.

For manual desktop work, [launch the GUI or CLI](../Stage2/README.md#prerequisites-and-setup) after compilation. To keep practice sessions apart from personal data, set `PHOTOPILOT_DATA_DIR` and `PHOTOPILOT_CONFIG_DIR` to different fresh temporary directories. From `Stage2`, use `.\mvnw.cmd javafx:run` or `.\mvnw.cmd exec:java '-Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI'`. In Bash replace `.\mvnw.cmd` with `sh ./mvnw`. CLI `help` and `exit` work without credentials. `ai-test` sends a real provider request.

The CLI check uses a new temporary profile and four JVMs. Its third process intentionally returns 2 after a rejected approval. The overall script should exit 0. See [coverage reproduction](Phase-F/Verification.md) for the optional JaCoCo agent, exact source version, suite counts, skipped tests and method-level evidence.

## Offline Docker checks

Start Docker in Linux container mode. In a WSL shell use the path as seen by the Docker daemon. Use a fresh writable output folder for each command. The ordinary preflight runs three state-only Inputs. The second one must decline premature approval. The final readback must still show zero approved revisions.

**PowerShell with a Docker client connected to Linux containers**

```powershell
$root = (Get-Location).Path
$results = Join-Path ([IO.Path]::GetTempPath()) ("photopilot-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path "$results/preflight","$results/controls" | Out-Null
docker build --progress=plain -t photopilot-kuma:local Stage3/course-demo
if ($LASTEXITCODE) { throw 'Image build failed' }
$env:PREFLIGHT_INPUTS = '["status","approve plan","status"]'
docker run --rm --network none -e PREFLIGHT_INPUTS --mount "type=bind,source=$results/preflight,target=/results" photopilot-kuma:local python preflight.py
if ($LASTEXITCODE) { throw 'Preflight failed' }
python Stage3/Phase-F/tools/verify_run.py "$results/preflight" --preflight 3 --state-only
if ($LASTEXITCODE) { throw 'Preflight evidence failed' }
docker run --rm --network none --mount "type=bind,source=$results/controls,target=/results" --mount "type=bind,source=$root/Stage3,target=/stage3,readonly" photopilot-kuma:local python -B /stage3/Phase-F/tools/controlled_checks.py
if ($LASTEXITCODE) { throw 'Control scenario failed' }
Write-Output $results
```

**Bash**

```bash
results=$(mktemp -d)
mkdir "$results/preflight" "$results/controls"
docker build --progress=plain -t photopilot-kuma:local Stage3/course-demo
export PREFLIGHT_INPUTS='["status","approve plan","status"]'
docker run --rm --network none -e PREFLIGHT_INPUTS \
  --mount "type=bind,source=$results/preflight,target=/results" photopilot-kuma:local python preflight.py
python Stage3/Phase-F/tools/verify_run.py "$results/preflight" --preflight 3 --state-only
docker run --rm --network none --mount "type=bind,source=$results/controls,target=/results" \
  --mount "type=bind,source=$PWD/Stage3,target=/stage3,readonly" \
  photopilot-kuma:local python -B /stage3/Phase-F/tools/controlled_checks.py
printf '%s\n' "$results"
```

Inspect the exit status of each command. Expect `execution PASS` for preflight, three linked submissions and a successful controls summary in `controls/controlled.json`. Add `--quick` to the controls command for seven checks, or `--only bt-009 bt-012 revision-ev` for selected scenarios. Use a new results directory on every run.

The controls use the SDK's local provider with `judge=False` and separate Java processes. A local HTTP fixture supplies scripted replies or faults. The transport checks actual submissions, trace associations, typed tool exchanges and state. The [behavioral ledger](Phase-F/Behavioral.md) distinguishes frozen fixtures, simulated variants, component tests and archive-dependent replays. A successful local check can mean a dangerous action was correctly blocked. The original calculator mock is unsuitable for this agent.

## Live preflight

**Optional and potentially billable.** Only use credentials you are authorized to spend. Set `LLM_API_KEY` securely in a private shell. The desktop can also read an ignored root `.env`. Docker receives only explicitly named variables. Use the configured Gemini model or set `GEMINI_MODEL` to an available model. The historical setting was `gemini-3.5-flash-lite`. The evaluation adapter uses a 10-second timeout by default, accepts `GEMINI_TIMEOUT_SECONDS` from 5 through 12 and disables retries. Do not pass a KUMA key for this command.

**PowerShell**

```powershell
if (-not $env:LLM_API_KEY) { throw 'Configure your own provider credential first' }
$live = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ("photopilot-live-" + [guid]::NewGuid()))
$env:PREFLIGHT_INPUTS = '["Brief: Photograph shorebirds without lens changes.","Clarify: Use one camera for 45 minutes.","confirm brief","status"]'
docker run --rm -e LLM_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS -e PREFLIGHT_INPUTS --mount "type=bind,source=$($live.FullName),target=/results" photopilot-kuma:local python preflight.py
python Stage3/Phase-F/tools/verify_run.py $live.FullName --preflight 4
```

**Bash**

```bash
test -n "$LLM_API_KEY" && live=$(mktemp -d) &&
export PREFLIGHT_INPUTS='["Brief: Photograph shorebirds without lens changes.","Clarify: Use one camera for 45 minutes.","confirm brief","status"]' &&
docker run --rm -e LLM_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS -e PREFLIGHT_INPUTS \
  --mount "type=bind,source=$live,target=/results" photopilot-kuma:local python preflight.py &&
python Stage3/Phase-F/tools/verify_run.py "$live" --preflight 4
```

Read the actual step outputs. A 429, 503, timeout or malformed draft can still yield a completed JSON exchange. Trace completeness concerns what was captured. Check whether the 45-minute clarification reached the confirmed brief.

## Official evaluation

**Each invocation may spend KUMA credits and incur model charges.** This is unnecessary for viewing historical evidence or running the local tests. First verify course account permissions for SDK access, Case generation and evaluations, available credits, the selected model and [profile](course-demo/requirement.md). Supply `KUMA_API_KEY` and `LLM_API_KEY` separately using a secure shell or secret manager. Keep credentials, console logs, the results mount and the entire hidden `.kuma` store private.

The [supplied runner](course-demo/evaluate.py) uses the image's default command. Each invocation generates **one** official Case. `KUMA_MAX_STEPS=10` caps Inputs within it. The actual count comes from the saved Case. Preserve original IDs, attempts, reports and logs even when an operation fails.

**PowerShell**

```powershell
if (-not $env:KUMA_API_KEY -or -not $env:LLM_API_KEY) { throw 'Both credentials are required' }
$official = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ("photopilot-official-" + [guid]::NewGuid()))
$env:KUMA_MAX_STEPS = '10'
docker run --rm -e KUMA_API_KEY -e LLM_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS -e KUMA_MAX_STEPS --mount "type=bind,source=$($official.FullName),target=/results" photopilot-kuma:local 2>&1 | Out-File -Encoding utf8 -FilePath "$($official.FullName)/run.log"
$runnerExit = $LASTEXITCODE
python Stage3/Phase-F/tools/verify_run.py $official.FullName --official --exit-code $runnerExit
```

**Bash**

```bash
if test -n "$KUMA_API_KEY" && test -n "$LLM_API_KEY"; then
  official=$(mktemp -d) || exit 1
  export KUMA_MAX_STEPS=10
  runner_exit=0
  docker run --rm -e KUMA_API_KEY -e LLM_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS -e KUMA_MAX_STEPS \
    --mount "type=bind,source=$official,target=/results" photopilot-kuma:local > "$official/run.log" 2>&1 || runner_exit=$?
  python Stage3/Phase-F/tools/verify_run.py "$official" --official --exit-code "$runner_exit"
fi
```

For each distinct `run_<id>`, look for the original line `Run state: report_ready`, `run_<id>-case.json`, `run_<id>.json` and `.kuma/runs/run_<id>/submissions/step-*.json` in the results directory. Preserve the runner exit code. A nonzero exit or missing ready line needs investigation even if a report is retrieved later. Review the original Judge status, evidence gaps and decisive steps. Never silently replace a Case, reinterpret a recovery as original completion or count multiple Inputs as separate Cases. Do not automatically retry a failed run. Review any saved request first.

## Scope and versions

The [original design](../Stage1/Stage1PPP.pdf), [Stage 2 materials](../Stage2/submission/README.md), [C1 test design](Phase-C1/Artifact-Index.md), [C2 baseline](Phase-C2/Artifact-Index.md), [Phase D changes](Phase-D/) and [Phase E verification](Phase-E/) describe earlier versions. Phase F supplies the current [technical verification](Phase-F/README.md). Older machine paths, private repositories, archived responses, account metadata and cached images are provenance only. The public procedure above requires none of them.
