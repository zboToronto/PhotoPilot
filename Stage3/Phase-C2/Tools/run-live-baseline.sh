#!/usr/bin/env bash
# Follow the frozen live routes and repeat list. One replacement for a clear outage.
set -euo pipefail
tools=$(cd "$(dirname "$0")" && pwd)
matrix="$tools/../../Phase-C1/Behavioral-Test-Matrix.csv"
: "${C2_EVIDENCE:?Set the absolute private evidence root}"
: "${LLM_API_KEY:?Configure the existing PhotoPilot Gemini key outside Git}"

transient() {
    python3 - "$1" <<'PY'
import json
import pathlib
import re
import sys

folder = pathlib.Path(sys.argv[1])
for path in folder.glob(".kuma/runs/*/submissions/step-*.json"):
    data = json.loads(path.read_text(encoding="utf-8"))
    output = str(data.get("output") or "")
    if re.search(r"Request could not be completed\. (?:The )?Gemini (?:service error \(HTTP (?:429|5\d\d)\)|request timed out|could not be reached|rate limit or quota exceeded)", output, flags=re.I):
        sys.exit(0)
sys.exit(1)
PY
}

repeat_ids=" BT-001 BT-009 BT-011 BT-022 BT-024 BT-031 BT-036 BT-037 "
mapfile -t ids < <(python3 -c 'import csv,sys; print("\n".join(x["Test ID"] for x in csv.DictReader(open(sys.argv[1], encoding="utf-8", newline="")) if x["KUMA Testability"]=="DIRECT_LOCAL_LLM"))' "$matrix")
if (( ${#ids[@]} != 26 )); then
    echo "Unexpected live case count" >&2
    exit 2
fi

consecutive_outages=0
for id in "${ids[@]}"; do
    attempts=1
    [[ $repeat_ids == *" $id "* ]] && attempts=3
    for ((number=1; number<=attempts; number++)); do
        phase=baseline
        if [[ $number == 1 && $id =~ ^BT-(001|031|037)$ ]]; then phase=smoke; fi
        attempt="$C2_EVIDENCE/local/$id/attempt-$number"
        worked=false
        if [[ ! -d "$attempt/try-1" ]]; then
            worked=true
            bash "$tools/run-local.sh" "$id" "$number" live 1 "$phase" || true
        fi
        last="$attempt/try-1"
        if transient "$last"; then
            if [[ ! -d "$attempt/try-2" ]]; then
                worked=true
                sleep 2
                bash "$tools/run-local.sh" "$id" "$number" live 2 "$phase" || true
            fi
            last="$attempt/try-2"
        fi
        if [[ $worked == false ]]; then continue; fi
        if transient "$last"; then
            consecutive_outages=$((consecutive_outages+1))
            if (( consecutive_outages >= 3 )); then
                echo "Paused after three consecutive exhausted provider outages." >&2
                exit 3
            fi
        else
            consecutive_outages=0
        fi
    done
    if [[ $id == BT-032 && ! -d "$C2_EVIDENCE/local/BT-032-B/attempt-1/try-1" ]]; then
        bash "$tools/run-local.sh" BT-032-B 1 no-model 1 baseline
    fi
done
