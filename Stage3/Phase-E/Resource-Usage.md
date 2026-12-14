# Resource usage

## Phase E execution accounting

| Channel | Scope | Resource evidence |
| --- | --- | --- |
| Frozen local adapter | 10 physical runs for 10 logical invocations, including the supplemental BT-032-B control. Seven controlled loopbacks and three no-model runs. | Per-attempt timestamps, seconds and retained Input counts are in the [attempt ledger](Final-Execution-Attempts.csv). The runs retained 49 Inputs overall, 21 scripted model spans, three executed-tool spans and 15 cumulative runner-seconds. These are local tests with network disabled. |
| Frozen components and product fixture | Four additional authored cases, one physical probe per case. The rendering experiment was another method in the same five-test Maven invocation. Separate fixture-only product probes covered explicit quote handling, geographically irrelevant Discovery proposals and a residual free-form lighting issue. They are supplemental and outside the 40-case and full-suite totals. | Method durations and the shared Maven receipt are in the qualified-probes archive. Do not sum the overlapping receipt durations. |
| Supplemental archived replays | Six physical runs with 36 retained Inputs and 17 archived model replies delivered. Two used signed Case prefixes, four used exact authored arrays. | [Controlled replay ledger](Final-Controlled-Replay-Results.csv). Zero real model requests and zero hosted Judge requests. |
| Live Gemini and official KUMA | Zero Phase E live Gemini invocations, zero hosted Case requests and zero final Judge runs at the approved execution boundary. | The online launcher was rejected before launch by automatic approval review. Read-only metadata checks confirmed both credentials and the exact strategy group. No inference latency, usable inference quota or hosted Judge progression was observed. Historical C2 and D telemetry remains separate. |
| External F09 facts | One actual product-side assessment using public coordinates. The CLI reported 1.5 seconds and weather, sun events and computed phases. | Private `Product-Side/cli-public-environment.txt`. Gemini was intentionally unconfigured for this command. |
| Deterministic verification | Wall time and exit status are recorded once per independent run. | [Deterministic run ledger](Deterministic-Run-Ledger.csv). |

Scripted Gemini-shaped observations are synthetic and incur no LLM provider calls. SDK usage, Judge model or token counts, historic platform billing totals and actual monetary charges were not independently available. No billable evaluation was initiated in Phase E and no billing configuration or subscription was changed.
