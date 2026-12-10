#!/usr/bin/env bash
# Run frozen Phase C1 input arrays through the unchanged Phase B2/C1 runner.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
fixtures="$root/Stage3/course-demo/self-check/phase-c1"
: "${C2_EVIDENCE:?Set the absolute private evidence root}"
: "${C2_IMAGE:?Set the verified evaluation image}"
id=$1
logical_attempt=$2
mode=$3
try_number=${4:-1}
phase=${5:-baseline}
dir="$C2_EVIDENCE/local/$id/attempt-$logical_attempt/try-$try_number"
mkdir -p "$(dirname "$dir")"
mkdir "$dir"
python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1], encoding="utf-8"))[sys.argv[2]]))' "$fixtures/inputs.json" "$id" > "$dir/inputs.json"
export PREFLIGHT_INPUTS="$(cat "$dir/inputs.json")"
unset PREFLIGHT_EXPECTED PREFLIGHT_MOCK_MODEL GEMINI_ENDPOINT PHOTOPILOT_EVAL_ALLOW_LOOPBACK KUMA_API_KEY
export GEMINI_MODEL=gemini-3.5-flash-lite GEMINI_TIMEOUT_SECONDS=10
start=$(date -u +%FT%TZ)
tick=$SECONDS
common=(--rm --mount "type=bind,source=$dir,target=/results")
rc=0
case "$mode" in
  live)
    : "${LLM_API_KEY:?Configure the existing PhotoPilot Gemini key outside Git}"
    docker run "${common[@]}" -e LLM_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS -e PREFLIGHT_INPUTS "$C2_IMAGE" python preflight.py > "$dir/run.log" 2>&1 || rc=$?
    ;;
  fixture)
    docker run "${common[@]}" --network none --mount "type=bind,source=$fixtures,target=/c1,readonly" "$C2_IMAGE" python -B /c1/fixture_preflight.py "$id" > "$dir/run.log" 2>&1 || rc=$?
    ;;
  no-model)
    docker run "${common[@]}" --network none -e PREFLIGHT_INPUTS "$C2_IMAGE" python preflight.py > "$dir/run.log" 2>&1 || rc=$?
    ;;
  *) printf 'Unsupported local channel\n' >&2; exit 2 ;;
esac
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$id" "$logical_attempt" "$try_number" "$mode" "$phase" "$start" "$(date -u +%FT%TZ)" "$((SECONDS-tick))" "$rc" > "$dir/attempt.tsv"
printf '%s attempt=%s try=%s channel=%s exit=%s seconds=%s\n' "$id" "$logical_attempt" "$try_number" "$mode" "$rc" "$((SECONDS-tick))"
exit "$rc"
