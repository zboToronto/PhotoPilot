#!/usr/bin/env bash
# One official invocation. Each invocation receives its own result directory.
set -euo pipefail
: "${C2_EVIDENCE:?Set the absolute private evidence root}"
: "${C2_IMAGE:?Set the verified evaluation image}"
: "${LLM_API_KEY:?Configure the existing PhotoPilot Gemini key outside Git}"
: "${KUMA_API_KEY:?Configure the authorized course key outside Git}"
slot=$1
dir="$C2_EVIDENCE/hosted/$slot"
mkdir -p "$(dirname "$dir")"
mkdir "$dir"
export GEMINI_MODEL=gemini-3.5-flash-lite GEMINI_TIMEOUT_SECONDS=10 KUMA_MAX_STEPS=10
unset PREFLIGHT_INPUTS PREFLIGHT_MOCK_MODEL PREFLIGHT_EXPECTED GEMINI_ENDPOINT PHOTOPILOT_EVAL_ALLOW_LOOPBACK
start=$(date -u +%FT%TZ)
tick=$SECONDS
rc=0
docker run --rm -e LLM_API_KEY -e KUMA_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS -e KUMA_MAX_STEPS \
    --mount "type=bind,source=$dir,target=/results" "$C2_IMAGE" python evaluate.py > "$dir/run.log" 2>&1 || rc=$?
printf '%s\t%s\t%s\t%s\t%s\n' "$slot" "$start" "$(date -u +%FT%TZ)" "$((SECONDS-tick))" "$rc" > "$dir/attempt.tsv"
printf 'Hosted slot=%s exit=%s seconds=%s\n' "$slot" "$rc" "$((SECONDS-tick))"
exit "$rc"
