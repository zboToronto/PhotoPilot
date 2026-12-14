#!/usr/bin/env bash
# The results directory is fresh; the baseline artifact is passed through byte-for-byte.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
: "${C2_IMAGE:?Use the verified Phase D image}"
: "${C2_EVIDENCE:?Use the Phase D private raw evidence root}"
: "${LLM_API_KEY:?Configure existing Gemini credentials outside Git}"
: "${KUMA_API_KEY:?Configure existing KUMA credentials outside Git}"
slot=$1
try_number=${2:-1}
dir="$C2_EVIDENCE/Hosted-KUMA/$slot/try-$try_number"
mkdir -p "$(dirname "$dir")"
mkdir "$dir"
baseline="$root/../Phase-C2-Evidence/hosted/$slot"
receipt=$(find "$baseline" -maxdepth 1 -type f -name '*-case.json')
cp -- "$receipt" "$dir/original-case.json"
export GEMINI_MODEL=gemini-3.5-flash-lite GEMINI_TIMEOUT_SECONDS=10
start=$(date -u +%FT%TZ)
tick=$SECONDS
rc=0
docker run --rm -e LLM_API_KEY -e KUMA_API_KEY -e GEMINI_MODEL -e GEMINI_TIMEOUT_SECONDS \
  --mount "type=bind,source=$dir,target=/results" \
  --mount "type=bind,source=$root/Stage3/Phase-D/Tools/replay_official.py,target=/lesson/replay_official.py,readonly" \
  "$C2_IMAGE" python -B /lesson/replay_official.py > "$dir/run.log" 2>&1 || rc=$?
printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$slot" "$try_number" "$start" "$(date -u +%FT%TZ)" "$((SECONDS-tick))" "$rc" > "$dir/attempt.tsv"
printf 'Hosted slot=%s try=%s exit=%s duration=%ss\n' "$slot" "$try_number" "$rc" "$((SECONDS-tick))"
exit "$rc"
