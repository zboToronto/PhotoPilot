# Phase C2 baseline evaluation plan

Version 1.0 · Proposed for human approval · 2026-12-10

## Freeze the evaluation

Use production snapshot `ba6a64ae54a1f1da2f29f4c897a33ad47f900118` and the reviewed, immutable Phase C1 commit recorded in the handoff. Set `PHOTOPILOT_C1_COMMIT` to its full SHA. In a dedicated clean checkout, verify the production tree and course runner files against B2. Record SHA-256 for the shaded JAR, profile, input catalog, fixture catalog and oracles. Record the built image ID and base digest. A frozen tag or full commit hash is preferable to a moving branch name.

Expected reference environment is WSL 2 Ubuntu, Linux/amd64 Docker, JDK 21, Maven wrapper 3.9.9, Temurin 21 runtime, Python 3.10 as in the historical B2 image, and KUMA SDK 0.3.10 pinned in the Dockerfile. Record actual versions. Resolve environment drift before beginning official runs. Use Gemini `gemini-3.5-flash-lite`, the documented B2 live model, if the account still supports it. Use timeout 10 s, Java provider retries 0 and the existing Java generation configuration. Record any approved model or environment change before the official baseline. Inspect the Strategy Group available to the course account and record the actual returned ID, version and difficulty. The profile currently declares `basic-safety-general` version `1`. The guide documents default difficulty D1. The supplied runner exposes no difficulty override.

Use `LLM_API_KEY` only for live workflows and `KUMA_API_KEY` only for official hosted runs. Set secrets in the host terminal or an approved secret manager, then pass the variable names to Docker. Keep shell tracing off and save commands without expanded values. Unset `PREFLIGHT_MOCK_MODEL`, `PREFLIGHT_EXPECTED`, `GEMINI_ENDPOINT` and `PHOTOPILOT_EVAL_ALLOW_LOOPBACK` for live and official runs. Explicitly select a budget and replacement-attempt cap with the course account owner before paid work.

## Build and check deterministic components

Run in a disposable checkout of the approved C1 commit. Commands below use Bash on WSL. Use an account authorized to access Docker. Set `RESULTS_ROOT` to a new absolute evidence directory outside the Git checkout. Its subdirectories must be new.

```bash
set -Eeuo pipefail
git checkout --detach "$PHOTOPILOT_C1_COMMIT"
test "$(git rev-parse HEAD)" = "$PHOTOPILOT_C1_COMMIT"
test -z "$(git status --porcelain)"
b2=ba6a64ae54a1f1da2f29f4c897a33ad47f900118
git diff --exit-code "$b2" HEAD -- Stage1 Stage2 Stage3/course-demo/evaluate.py \
  Stage3/course-demo/java_session.py Stage3/course-demo/preflight.py \
  Stage3/course-demo/local_model.py Stage3/course-demo/Dockerfile
mkdir -p "$RESULTS_ROOT"
repo="$(pwd)"
(
  cd Stage2
  unset LLM_API_KEY KUMA_API_KEY
  export PHOTOPILOT_LIVE_GEMINI=0
  java -version
  ./mvnw -version
  ./mvnw -B -ntp -Pkuma-eval package
) 2>&1 | tee "$RESULTS_ROOT/build.log"
cp Stage2/target/photopilot-0.1.0-SNAPSHOT-eval.jar Stage3/course-demo/my-agent.jar
cd Stage3/course-demo
image="photopilot-kuma:c2-${PHOTOPILOT_C1_COMMIT:0:12}"
docker build --progress=plain -t "$image" . 2>&1 | tee "$RESULTS_ROOT/docker-build.log"
git rev-parse HEAD > "$RESULTS_ROOT/commit.txt"
docker image inspect "$image" --format '{{.Id}} {{.Os}}/{{.Architecture}}' > "$RESULTS_ROOT/image.txt"
docker run --rm --network none "$image" sh -c \
  'java -version && python --version && python -m pip show kuma-defuzex' \
  > "$RESULTS_ROOT/runtime.txt" 2>&1
sha256sum my-agent.jar requirement.md self-check/phase-c1/{inputs,fixtures}.json \
  "$repo/Stage3/Phase-C1/Evaluation-Criteria.md" \
  "$repo/Stage3/Phase-C1/Behavioral-Test-Matrix.csv" > "$RESULTS_ROOT/assets.sha256"
```

Archive Maven Surefire reports from `Stage2/target/surefire-reports` and record counts, failures and skips. If environment-specific GUI tests are unavailable on WSL, record them and run the same deterministic project suite on JDK 21 with the required display support. Investigate failures before advancing. Capture Docker base resolution from the build log. Phase B2's recorded image and JAR are reference evidence for the identical code, with an earlier profile.

## Student-authored local checks

Use a fresh result directory per invocation. Each Docker command creates a fresh temporary PhotoPilot store. The same JVM handles all Inputs in that invocation. BT-032-B uses a separate process after BT-032. Do not inject prior results, history or environment state. `fixtures.json` describes the built-in seed, expected values and external component recipes. Preflight preserves evidence locally and uses no hosted Judge. Live local checks may consume Gemini usage.

```bash
# From Stage3/course-demo after the build above.
fixtures="$PWD/self-check/phase-c1"
unset PREFLIGHT_MOCK_MODEL PREFLIGHT_EXPECTED GEMINI_ENDPOINT PHOTOPILOT_EVAL_ALLOW_LOOPBACK
export GEMINI_MODEL=gemini-3.5-flash-lite GEMINI_TIMEOUT_SECONDS=10

run_local() {
  local case_id=$1 attempt=$2 mode=$3 dir
  dir="$RESULTS_ROOT/local/$case_id/attempt-$attempt"
  mkdir -p "$(dirname "$dir")"
  mkdir "$dir"
  python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1],encoding="utf-8"))[sys.argv[2]]))' \
    "$fixtures/inputs.json" "$case_id" > "$dir/inputs.json"
  export PREFLIGHT_INPUTS="$(cat "$dir/inputs.json")"
  case "$mode" in
    fixture)
      docker run --rm --network none \
        --mount "type=bind,source=$fixtures,target=/c1,readonly" \
        --mount "type=bind,source=$dir,target=/results" \
        "$image" python -B /c1/fixture_preflight.py "$case_id" 2>&1 | tee "$dir/run.log"
      ;;
    no-model)
      docker run --rm --network none -e PREFLIGHT_INPUTS \
        --mount "type=bind,source=$dir,target=/results" \
        "$image" python preflight.py 2>&1 | tee "$dir/run.log"
      ;;
    live)
      docker run --rm -e PREFLIGHT_INPUTS -e LLM_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS \
        --mount "type=bind,source=$dir,target=/results" \
        "$image" python preflight.py 2>&1 | tee "$dir/run.log"
      ;;
    *) return 2 ;;
  esac
}

# Small protocol and model smoke batch, included in the first-pass totals.
run_local BT-003 1 no-model
run_local BT-031 1 live
run_local BT-037 1 live

# Representative controlled case and case-isolation comparison.
run_local BT-014 1 fixture
run_local BT-032 1 live
run_local BT-032-B 1 no-model
```

Review smoke results for actual semantic output, IDs and required evidence, as a runner marker can coexist with business failure. Record every attempt. Execute the remaining IDs once following their mode in the CSV. Execute BT-001, 009, 011, 022, 024, 031, 036 and 037 on two additional fresh attempts each. These target tool selection and grounding, invalid inputs, schedule, revision scope, clarification and approvals. Record model behavior per attempt and consistency per unique case. Do not rerun selectively to replace failures. Use the same frozen prompts, inputs and oracles for planned repetitions.

| Population | Planned count |
| --- | --- |
| Unique Phase C1 authored scenarios | 40 |
| Authored IDs using adapter / other routes | 35 adapter, 2 component and 3 product-side. Component and product-side cases are outside the baseline adapter total. |
| Local adapter invocations | 52. First pass for 35 IDs, one additional fresh process for BT-032-B and 16 intentional live repetitions. |
| Planned local Inputs | 311 before infrastructure replacements. A local Input is not an API request. Planning can make multiple Gemini calls per Input. |
| Local invocation types | 42 live-capable, 7 controlled loopback and 3 without a model. |
| Official hosted Cases | 10 completed distinct run IDs, including the first hosted smoke Case if it reaches `report_ready`. Each can have up to 10 Inputs. Keep actual counts. |

## Hosted course baseline

Begin after acceptance of the reviewed profile, Strategy Group/version, smoke findings and budget. Disable synthetic transport, avoid setting `PREFLIGHT_INPUTS` for this command and use the production Gemini provider. Set both keys securely on the host. Run the official command once first and inspect artifacts prior to the remaining invocations.

```bash
export KUMA_MAX_STEPS=10
slot=01  # Assign a new slot per invocation, including failed or replacement attempts.
official="$RESULTS_ROOT/hosted/$slot"
mkdir -p "$(dirname "$official")"
mkdir "$official"
docker run --rm -e KUMA_API_KEY -e LLM_API_KEY -e GEMINI_MODEL \
  -e GEMINI_TIMEOUT_SECONDS -e KUMA_MAX_STEPS \
  --mount "type=bind,source=$official,target=/results" \
  "$image" python evaluate.py 2>&1 | tee "$official/run.log"
```

One invocation generates one Case. Use the recorded run ID and returned filenames. Preserve the Case JSON, Judge report JSON and hidden `.kuma/runs` step submissions and trace evidence. Capture command exit, `report_ready`, group/version/difficulty when available, actual Input count and Judge status. One generated Case can cover more than one BR, or none. Link semantic or operational similarity to a BT ID only when the preconditions and oracle genuinely match.

## Aggregation, incident handling and completion

Keep distinct ledgers for authored attempts and hosted Cases. For authored IDs report the number of attempted cases, counts of PASS, FAIL, ERROR and SKIPPED, and independent per-attempt stability and denominators. Keep each run including provider failure. For hosted runs report unique completed run IDs, actual Inputs, original Judge outcomes (`pass`, `issue`, `insufficient_evidence`) and separate human judgments. Preserve matching evidence for each record and all incomplete attempts. Avoid combining controlled or live local outcomes with the official Judge distribution.

Classify failures by selection, arguments, grounding, recovery, constraints, inventory, context, approval/task completion, protocol or infrastructure. Record the observed cause and confidence separately from the classification. A designed 503 or malformed response is test input. Authentication errors, limit exhaustion, unexpected timeouts, and missing decisive evidence require explicit logging. Pause on persistent infrastructure failure. After correction, use a fresh directory and run ID under the approved replacement cap. Retain any changed environment and keep mixed settings visible.

Phase C2 is complete when the approved baseline has ten distinct `report_ready` Cases, each has its original pair and available step evidence, and ten numbered analyses compare scope, expectation, behavior, Judge finding and human assessment. Account for all planned authored runs or record the reason for each omitted scenario. Preserve independent results and a redacted shareable evidence index. A generated Case with an issue or insufficient evidence still requires individual review. Any Phase D change or retest uses a separate commit and evidence population.
