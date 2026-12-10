# Resource usage

## Observed execution activity

| Channel | Measurement | Scope |
| --- | --- | --- |
| Local authored | 52 logical invocations, 81 physical attempts and 29 replacements | 71 live-capable physical attempts, seven scripted loopback and three without a model |
| Local duration | 472 cumulative attempt-seconds | Measured per invocation from Docker launch to exit. Excludes cooldown and human review. |
| Local submissions | 499 retained Input submissions | Includes all attempts and replacements. A submission can contain multiple or zero model requests. |
| Local real Gemini observations | 146 model-attempt spans and 14 executed-tool spans | Only the live channel. A span can represent a provider error. Trace gaps mean the span total is not a billing count. |
| Hosted | 14 physical execution attempts, 12 saved generated Cases and 10 matched reports | Counts the original and replacement attempts separately. The same-operation Judge recovery did not create a Case. |
| Hosted submissions | 118 retained Input submissions and 41 observed Gemini model-attempt spans | Includes incomplete attempts when steps exist. |
| Hosted duration | 3088 cumulative invocation-seconds | Sum of per-attempt Docker receipts, with concurrent invocations. The separate SDK Judge recovery is recorded in its own timestamped receipt. |
| Evaluation period | 2026-12-10T14:13:43Z to 2026-12-10T14:44:25Z | UTC receipt times. Host and project timezone are America/Toronto. |

Recorded local and hosted trace data exposed no input-token or output-token totals. The official evaluation ran through the configured Judge, whose underlying model and token usage were not exposed. Gemini charges, KUMA credit debits and any account-level estimates are unknown. This report supplies no estimated or invented cost. No credits were purchased and the subscription, billing configuration and model were held fixed. [Counts and usage fields](Evaluation-Counts.json)
