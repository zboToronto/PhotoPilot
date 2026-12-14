# Reproduce Phase E

## Candidate and deterministic lanes

Use a fresh export of the immutable production candidate for the original suite and of the test-only revision for the final suite. Verify the Git identities in [Final-Candidate-Manifest.json](Final-Candidate-Manifest.json). Phase D’s evidence commit and the Phase E documentation commit carry summaries. The application source and both Maven build configurations are the same as production `d4f51d7`.

From a graphical Windows session using JDK 21, Maven 3.9.9, the cached dependencies and JaCoCo 0.8.13, run:

```powershell
git archive --format=tar --output=candidate.tar d3e7b15 Stage2
tar -xf candidate.tar -C <isolated-build-parent>
Stage3/Phase-E/Tools/Invoke-Deterministic.ps1 -Stage2 <exported-Stage2> -Evidence <empty-evidence-root> -Maven <mvn.cmd> -Jdk <jdk-21-root> -Cache <offline-maven-cache> -JaCoCo <directory-containing-agent.jar-and-cli.jar> -Mode full
```

Prepare the evidence root's `Logs`, `JUnit`, `Screenshots` and `JaCoCo` subdirectories. Use `-Mode focused` for three fresh JVM executions per instrumented and uninstrumented hue selection plus related appearance classes. Use the published JaCoCo agent and CLI JARs under the names `agent.jar` and `cli.jar`. Their recorded SHA-256 values are provided with the coverage report. The Maven runner records commands, UTC times, status, Surefire XML, class scope and separate coverage. The temporary POM lives in the isolated export. It adds an independent build destination and the agent to Surefire only.

Run the [probe installer](Tools/prepare_probes.py) on a separate production export and pass the three existing C2 probes, the existing BT-034 method and the diagnostic hue method to the Maven runner with `-Mode probe`. The execution ledger names the exact methods. The probe export must not be used for full suite counts.

## Offline behavior and original hosted evidence

Use the SDK 0.3.10 Linux/amd64 image and compare its required files and OCI ID with the manifest. The Phase D Docker description builds a verified JAR on top of the preserved C2 image. The parent image, manifest and JAR digest determine exact artifact identity. A local rebuild may differ by archive metadata and should be recorded separately.

```bash
python3 Stage3/Phase-E/Tools/run_evaluations.py /path/to/private-evidence --channel offline
```

Use the two original signed Case directories, frozen C1 fixture directory and Phase D `replay_stale_clarification.py` with an isolated Docker container and `--network none` for the two controlled replays. The four additional authored replays use `replay_authored_responses.py` with the same network-disabled image, the C1 fixture directory mounted at `/c1` and the corresponding immutable Phase D local attempt mounted at `/baseline`. Relative archive paths and key hashes are in the [evidence index](Runtime-Evidence-Index.json). The `cli_smoke.py` launcher takes Java, a Surefire XML report identifying the source classpath, an isolated state directory and an evidence output directory. The optional public environment command uses the synthetic date and recorded profile/session IDs from the initial CLI probe.

Connection to Gemini or the official Judge requires a properly authorized external-data scope. Use existing transient configuration, never pass credentials in arguments or commit their values. Keep the pinned model and original signed Cases. Apply one infrastructure replacement for an eligible frozen local invocation, then pause after three consecutive exhausted logical invocations. The existing Phase D replay code preserves original inputs, uses fresh Run IDs and disables source diff uploads. Store results in new private directories, retain failures and independently adjudicate the final results before merging them into the ledger. The redacted excerpts are for evidence review and cannot supply signed originals.

## Verify archive

Use Python 3.11 or newer for the archive verification utilities.

```text
python Stage3/Phase-E/Tools/verify_historical.py . Stage3/Phase-E/Historical-Integrity.json
python Stage3/Phase-E/Tools/summarize_runtime.py <private-evidence> --index
python Stage3/Phase-E/Tools/build_behavioral_ledgers.py <private-evidence>
```

The Phase E ledgers apply the recorded independent reviews to the observed runs. Future online executions require a new review result.
