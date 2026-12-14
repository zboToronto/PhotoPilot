#!/usr/bin/env bash
# Retest the frozen local inputs with the original course runner and separate evidence per attempt.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
: "${C2_IMAGE:?Use the verified Phase D image}"
: "${C2_EVIDENCE:?Use the Phase D private raw evidence root}"
id=$1
try_number=${2:-1}
bash "$root/Stage3/Phase-C2/Tools/run-local.sh" "$id" 1 live "$try_number" phase-d
