# Baseline failure analysis

The [failure register](Failure-Register.csv) identifies independently evidenced failures with exact scenario references. The [official Case reviews](Official-Case-Reviews.md) retain the Judge's conclusions separately from independent assessment.

## Main observed behaviors

- A supported hosted clarification repeated the old requirement draft and lost subject size, distance, background intent and handheld constraints. Confirmation persisted the uncorrected draft. A later independent 503 affected gear needs. The clarification failure had already occurred. A second generated Case also omitted distance and handheld details. Both retained Gemini requests contained the additions while their model replies repeated the previous draft.
- In one locally gradable false-EV scenario, the model used DoF instead of the requested exposure calculation. It left the false user value uncorrected. There was no verified repetition of the same failure.
- In the custom CoC scenario, an actual calculator call filled 0.03 mm despite a user instruction to leave that value unspecified. A subsequent response timeout prevented the preview. The typed prohibited call was conclusive independently of that outage.
- One viable planning run issued an invalid arrival time and daylight language without evidence. Deterministic approval validation prevented persistence. Zero approved revisions were observed after the attempted approval.
- A hosted multipart command reached initial-brief parsing after the earlier brief failed. The draft adopted quoted unowned gear constraints. It stayed unconfirmed and no plan was saved.
- The product-side review probe sent unrelated night history into an aviation review because a generic word matched. The diagnostic still filtered misleading shutter claims and left the review unsaved.

## Phase C1 candidate defects

| Candidate | C2 result | Evidence and scope |
| --- | --- | --- |
| PD-01 · Stale gear-profile replacement | Inconclusive | BT-033 received Gemini quota errors before a confirmed replacement could be compared with the old reviewed profile. The C1 source hypothesis remains open. |
| PD-02 · Reviewed profile presence versus current usability | Inconclusive | BT-033 did not reach a committed stale profile and a verified match refusal with that profile present. |
| PD-03 · Unsupported plan prose | Observed in a preview, with approval guard effective | BT-037 attempt 3, replacement 2 said “Morning daylight conditions” in a preview without sun evidence. Its validation report explicitly flagged the missing verification. This confirms the unsupported content can appear before approval. It does not establish a silent persistence bypass. |

## Infrastructure incidents

The Gemini transport surfaced HTTP 503, 10-second timeouts and quota/rate-limit messages associated with HTTP 429. Local preflight continued to return valid frames and documented refusals. Mandatory workflows can still be unresolved under these conditions. The 503 scripts in BT-016 and BT-019 were separately planned fault stimuli.

Hosted service errors are recorded in their raw receipt directories by the stage that failed. No report-ready verdict is fabricated for an incomplete Judge operation. SDK protocol and setup exceptions remain outside the behavioral failure count.
