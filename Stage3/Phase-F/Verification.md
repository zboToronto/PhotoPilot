# Deterministic verification

[Build and tests](../README.md#build-and-tests) · [Test inventory](Deterministic-Tests.csv) · [All build attempts](Test-Runs.csv) · [Failing checks and rechecks](Regression-Pairs.csv) · [Coverage](Coverage.csv) · [Failure analysis](Defects.md)

## Supplemental protocol checks on 2026-12-15

On release `bc517c6`, seven offline JAR checks passed and a network-disabled three-Input preflight refused premature approval without changing status. After a local dependency access failure before test execution, an isolated offline build passed all 12 `PhotoPilotEvalProtocolTest` methods. The [execution record](../Phase-F-Supplement/Case04/README.md) keeps these checks separate from the full builds below. The official verifier rejected the supplemental attempt for missing Judge JSON after the KUMA quota error.

## Results on 2026-12-14

| Independent Maven build | Classes | Reported | Executed | Passed | Failures | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `release-plain` · evaluation profile, clean package | 185 | 1,077 | 1,071 | 1,071 | 0 | 0 | 6 |
| `release-jacoco` · evaluation profile, instrumented clean package | 185 | 1,077 | 1,071 | 1,071 | 0 | 0 | 6 |
| `release-default` · ordinary clean test | 183 | 1,060 | 1,054 | 1,054 | 0 | 0 | 6 |

Use the first row for the deterministic result. Each evaluation suite independently includes **162 GUI tests across 44 classes**, 12 evaluation protocol tests and five telemetry tests. The default suite includes the GUI tests. Its build profile omits the 17 opt-in evaluation tests. No cases were filtered out within either full profile. All 12 [Phase D regressions](../Phase-E/Phase-D-Regression-Results.csv) passed in both evaluation builds. All three builds exited zero. The ledger comparison matched the named outcomes in each Surefire report set.

**Skipped in each build.** The capability, plan, review and Mini AI live tests require `PHOTOPILOT_LIVE_GEMINI`. A separate check requires `PHOTOPILOT_RAW_SAMPLE`. A shutter check needs `PHOTOPILOT_SHUTTER_SAMPLE`, `PHOTOPILOT_SHUTTER_REFERENCE` and `PHOTOPILOT_SHUTTER_REFERENCE_MODEL`. These variables were absent. Synthetic images and the Windows ExifTool runtime were still exercised. The live and private sample tests contributed no passes.

**Change since Phase E.** The [historical inventory](../Phase-E/Final-Deterministic-Cases.csv) reports 1,024, with 1,018 passes and the same six skips. Matching class and method names, with two documented Bootstrap renames, yields **53 additions and seven strengthened checks**. There were 19 new calculation-authorization tests, ten plan workflow tests, seven protocol tests, five telemetry tests, four equipment catalogue tests, two discovery handoff tests and six more on duplicate import, compatibility, stale reviews and clarification in the GUI, CLI and service.

- Bootstrap now verifies precise errors, persisted empty state, failed-command exit and no write after exit. The CLI help suite checks unique alias lines, real execution and output equality. This keeps the alias assertions in one place.
- Clarification checks assert the exact duration with units, camera count and lens-change field. Gear import spans a GUI save, CLI rejection of zero quantity, a valid update and preserved provenance. The milestone check explicitly blocks planning on stale needs. Fixture-only edits are excluded from the seven.
- [Six component checks](Behavioral.md#reproduce-the-six-component-checks) and [two additional desktop checks](Behavioral.md#additional-desktop-checks) ran separately in disposable copies and each succeeded. They are outside the three counts. The earlier focused, failed and superseded builds remain in the ledger. The 56 failing observations include repeats, fixture problems and an integration regression.

## Reproduce the checks

Production code and JUnit tests are at `24f31faa77cfcf09db648fb7ab67f2a09db73d20`. Use the published release for the guide, evidence and inspection scripts. The [source manifest](Release-Files.csv) covers the POM, sources, tests, resources, wrapper and deployment inputs. It normalizes CRLF to LF in text files so that the same checks work across Git line-ending configurations. The exact byte index used during the final builds has SHA-256 `7fd6ce52a0a103987cb6340b0ab60495372cb3b6d9a6af9b78f0cc3c7a8feebe`. It covers the 558 POM and `src` files in the Windows build.

Run the [clean build](../README.md#build-and-tests) on a desktop with a graphical display. To compare a fresh evaluation suite, run the following from the root **before any later clean**. Use `--default` only for a full build without the evaluation profile.

```bash
python Stage3/Phase-F/tools/verify_ledger.py --reports Stage2/target/surefire-reports
```

Without `--reports` the [offline verifier](tools/verify_ledger.py) checks the published tables, source file hashes, method references, aggregate totals and before/after relationships. It does not execute JUnit. A local comparison checks each class, method and status. Differences in platform, enabled live tests or configured samples can change the result. The [Case verifier](tools/verify_cases.py) separately checks historical KUMA evidence.

## Execution conditions

The desktop runs used Windows 11 x64, Microsoft JDK 21.0.13.0.2+1, Maven Wrapper 3.3.2 with Maven 3.9.9, compiler 3.13.0, Surefire 3.5.2, JUnit 5.11.4 and JavaFX 21.0.6. Temporary profiles, local fixtures and loopback HTTP servers kept the runs independent of personal data and provider credentials. No external AI or Judge call was enabled. The initial network acquisition of dependencies is separate from an offline repeat.

The actual Maven command prefix in `Stage2` was `.\mvnw.cmd -B -o "-Dmaven.repo.local=$cache" -Dmaven.compiler.fork=true`. Here `$cache` denotes a populated, isolated Maven repository. A separate `MAVEN_USER_HOME` held the pinned wrapper distribution. The [wrapper settings](../../Stage2/.mvn/wrapper/maven-wrapper.properties) include its checksum. Maven used UTF-8 with startup scripts disabled. We unset the provider variables, sample paths and optional live-test switch. No display filter or test selector was applied to the three main runs.

[Every build receipt](Test-Runs.csv) includes the starting commit, actual input digest, UTC start and finish, directory, goals, profile, selector, count breakdown, exit and private log digest. Append `-Pkuma-eval` where the profile is listed, `-Dtest=<Selection>` for a restricted run, the agent argument for an instrumented run, then the listed goals. `all` means no explicit selector. A focused selection excludes all other tests. Empty counts for the initial compilation failure represent zero tests run. The component copy has five extra test fragments and its own source index.

A source index uses SHA-256 of each file, the POM first and the files in `Stage2/src` in Windows path order, with repository-relative forward-slash keys. Its aggregate is the digest of Python `json.dumps(index, indent=2)` written as UTF-8 with Windows line endings and no final newline. Test-led corrections can have different snapshots at the same base commit. The private evidence contains the complete indexes, Maven logs, XML reports, timing and local paths. Public records retain the outcomes and digests without publishing environment properties.

## Coverage

The report uses the six top-level counters from a single JaCoCo XML document per version. The [package table](Coverage.csv) keeps the numerators, misses and denominators. Values below use `covered / (covered + missed)`. Changes use unrounded percentages in percentage points. Production code changed between versions.

| Counter | Phase E covered / total | E | Phase F covered / total | F | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Instructions | 254,995 / 278,036 | 91.71% | 258,330 / 280,113 | 92.22% | +0.51 |
| Lines | 27,152 / 28,570 | 95.04% | 27,602 / 28,844 | 95.69% | +0.66 |
| Branches | 17,921 / 23,175 | 77.33% | 18,367 / 23,494 | 78.18% | +0.85 |
| Methods | 7,329 / 7,981 | 91.83% | 7,421 / 8,038 | 92.32% | +0.49 |
| Classes | 831 / 838 | 99.16% | 836 / 841 | 99.41% | +0.24 |
| Complexity | 14,510 / 19,868 | 73.03% | 14,830 / 20,086 | 73.83% | +0.80 |

The test JVM ran JaCoCo 0.8.13 through the [Surefire argument](../../Stage2/pom.xml) while retaining the native access option. The CLI analyzed `target/classes` including the headless code. No application packages were filtered out. Test classes, third-party dependencies, Python code and subsequent external JVM runs are outside that denominator. The original execution data, HTML, CSV and XML reports are retained privately. Coverage cannot establish correct interpretation by an external model.

### What changed inside the totals

The [focused XML counters](Coverage-Focus.csv) distinguish a class from its nested classes and list the method start lines for each version. Blank branch counts mean JaCoCo reported no such counter. The totals above come directly from the report root. The selected class and method rows overlap.

| Class or method | Phase E branches | Phase F branches | What the checks exercise |
| --- | ---: | ---: | --- |
| `PhotoPilotEvalSession` | 43/111 | 129/152 | Successful needs and plan paths, replacement refusal, retry, rejection, approval, status |
| `PhotoPilotEvalMain` | 52/80 | 65/88 | JSON shape, Unicode and size limits, diagnostics and one reply per complete request |
| `EvalTelemetry` | 12/62 | 49/62 | Real HTTP/protobuf delivery, privacy filters, missing or malformed settings |
| `EvalTelemetry.loopback` | 1/18 | 17/18 | Per-Input receiver suitability |
| `EvalTelemetry$Turn.delivered` | 1/8 | 6/8 | End-of-turn export, failed receiver and bounded wait |
| `EquipmentCatalogAdapter.lookup` | 0/16 | 16/18 | Distinct empty, failed and usable camera or lens responses |
| `PlanCalculationRequest` | 38/56 | 132/160 | Authorization, required operations and agreement with explicit inputs |
| `PlanLightClaims` | New | 41/46 | Conditions, unsupported claims, multiple windows and legitimate evidence |

Five class records received no hits in this run. They are `SessionRepository`, `EquipmentSpecificationProvider`, `EnvironmentProvider`, `SpecificationTool` and `PhotoPilotGUI$1`. Implementations and interfaces have different counters. The Java process entry method runs in an external JVM. Its independent protocol results are outside the test JVM's counters. Tests exercise force-flush and timeout handling, but the exporter's own delegated `flush()` line was unhit. `CalculationTool.execute` covered 3/4 branches compared to 4/4 previously. `EnvironmentPane.deviceLocation` remained at 0/10. The regular suite reached 2/10 branches of the duplicate-choice renderer and 13/30 of the wizard preferences menu. Separate desktop checks do not change these percentages.

### Generating a fresh coverage report

From `Stage2`, obtain the two versioned artifacts from Maven Central using either block. Keep them in a fresh directory under ignored local tooling. Use a directory with no spaces for the Java agent. The first download and any missing build dependencies require network access. For an offline repeat, use the existing verified artifacts and append `-o` to the Maven options. Use a fresh destination for the execution data to avoid accidental appending.

**PowerShell**

```powershell
$dir = ".tools/coverage-$([guid]::NewGuid())"
New-Item -ItemType Directory -Path $dir | Out-Null
$base = 'https://repo.maven.apache.org/maven2/org/jacoco'
Invoke-WebRequest -UseBasicParsing "$base/org.jacoco.agent/0.8.13/org.jacoco.agent-0.8.13-runtime.jar" -OutFile "$dir/agent.jar"
Invoke-WebRequest -UseBasicParsing "$base/org.jacoco.cli/0.8.13/org.jacoco.cli-0.8.13-nodeps.jar" -OutFile "$dir/cli.jar"
if ((Get-FileHash "$dir/agent.jar").Hash -ne '47e700ccb0fdb9e27c5241353f8161938f4e53c3561dd35e063c5fe88dc3349b') { throw 'agent checksum' }
if ((Get-FileHash "$dir/cli.jar").Hash -ne '8f748683833d4dc4d72cea5d6b43f49344687b831e0582c97bcb9b984e3de0a3') { throw 'CLI checksum' }
.\mvnw.cmd -B -Pkuma-eval "-DcoverageArg=-javaagent:$dir/agent.jar=destfile=$dir/coverage.exec" clean package
if ($LASTEXITCODE) { throw 'Test build failed' }
java -jar "$dir/cli.jar" report "$dir/coverage.exec" --classfiles target/classes --sourcefiles src/main/java --sourcefiles src/kuma/java --html "$dir/html" --xml "$dir/coverage.xml" --csv "$dir/coverage.csv"
if ($LASTEXITCODE) { throw 'Coverage report failed' }
Write-Output "$dir/html/index.html"
```

**Bash**

```bash
set -e
mkdir -p .tools
dir=$(mktemp -d .tools/coverage-XXXXXXXX)
base=https://repo.maven.apache.org/maven2/org/jacoco
curl -fsSL "$base/org.jacoco.agent/0.8.13/org.jacoco.agent-0.8.13-runtime.jar" -o "$dir/agent.jar"
curl -fsSL "$base/org.jacoco.cli/0.8.13/org.jacoco.cli-0.8.13-nodeps.jar" -o "$dir/cli.jar"
python - "$dir" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
for name, expected in [
    ("agent.jar", "47e700ccb0fdb9e27c5241353f8161938f4e53c3561dd35e063c5fe88dc3349b"),
    ("cli.jar", "8f748683833d4dc4d72cea5d6b43f49344687b831e0582c97bcb9b984e3de0a3")
]:
    if sha256((Path(sys.argv[1]) / name).read_bytes()).hexdigest() != expected:
        raise SystemExit(name + " checksum mismatch")
PY
sh ./mvnw -B -Pkuma-eval "-DcoverageArg=-javaagent:$dir/agent.jar=destfile=$dir/coverage.exec" clean package
java -jar "$dir/cli.jar" report "$dir/coverage.exec" --classfiles target/classes \
  --sourcefiles src/main/java --sourcefiles src/kuma/java \
  --html "$dir/html" --xml "$dir/coverage.xml" --csv "$dir/coverage.csv"
printf '%s\n' "$dir/html/index.html"
```

## Packaged application

[Runtime records](Runtime-Checks.json) give the UTC intervals, result codes, JAR and image identities, log digests, CLI outcomes and SDK state-only runs. The three Java packages used the same source index. SHA-256 checks across all 4,051 extracted entries, including 3,993 class files, found no content differences. Whole-JAR digests differed. Use the digest of the actual local artifact when checking deployment.

- [JAR protocol](tools/verify_jar.py) passed seven checks. Two valid processes exercised matching IDs, unchanged state after refused approval and fresh session identity. An invalid shape after one valid response, an unterminated frame, an oversized frame and invalid UTF-8 exited 1 with diagnostics on stderr. Wrong invocation exited 2. All seven invocations cleaned up their temporary session directories.
- [CLI](tools/verify_cli.py) passed using `target/classes` and the shaded dependencies. It creates a profile and session, saves a confirmed manual requirement and synthetic body, calculates 8.192 s and 12.965784 EV100, attempts approval without a preview and restarts. The four process exits were 0, 0, 2 and 0. Restart returned the requirement and gear with no approved plan or review. The separate transcript harness using the Surefire application classpath produced the same results.
- [Container](../course-demo/Dockerfile) built on WSL 2 Ubuntu, Docker 29.10.1, Linux amd64, Temurin 21.0.13.1+2, Python 3.10.12 and `kuma-defuzex` 0.3.10. Public base and dependency layers were cached. The in-image profile and JAR hashes matched. The full package's JAR was `934cb8466038719b5a2c010f82c4093914bb204c16979929cef69621c401248d`. The local image ID was `sha256:fd93c6b2b36bdcfcad9aa9f45ca8351b38bdfa5a3fded31280e1bf4228884ebc`.
- **Preflight** passed the [offline sequence](../README.md#offline-docker-checks) on both the focused package and the independent full package. All three Inputs in each run shared one session and had complete root traces, with no model or calculation expected. The SDK printed generic capture notes about absent model and tool records. The [structural verifier](tools/verify_run.py) checked the actual trace IDs, refusal and unchanged zero-revision state. Seven quick controls passed on the full package. These repeat checks do not increase the [150-session behavioral population](Behavioral.md).
- **Build limits.** JavaFX warned about the unnamed module in the classpath-based tests. Maven Shade reported overlapping dependency manifests and Java 9 module descriptors. Both builds and the independent Java and Linux process checks succeeded. No independent macOS or native Linux desktop suite was run. The container uses a public base tag and dependencies can change over time.