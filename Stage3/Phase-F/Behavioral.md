# Behavioral verification

[Original official Cases](cases/README.md) · [40-design ledger](Behavioral-Tests.csv) · [150 local sessions](Local-Sessions.csv) · [Case replay excerpts](Case-Retests.json) · [Defects and regressions](Defects.md)

Production and tests at `24f31faa77cfcf09db648fb7ab67f2a09db73d20`. Phase F used local SDK runs with `judge=False`, a loopback model endpoint, a separate Java process per session and Docker networking disabled. **No Phase F inference request went to Gemini and no new official Case or Judge request was made.**

## What was exercised

| Evidence | Sessions | Inputs | Complete / partial traces | Model spans | Executed calculations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Replayed C2 authored attempts, including unsuccessful attempts | 81 | 499 | 434 / 65 | 167 | 12 |
| Replayed conversations from the ten original official Cases | 10 | 98 | 91 / 7 | 24 | 1 |
| Replayed four Phase D authored runs | 4 | 28 | 28 / 0 | 13 | 1 |
| Scripted checks on C1 input arrays | 36 | 207 | 201 / 6 | 106 | 9 |
| Additional Phase F controls | 19 | 146 | 145 / 1 | 71 | 2 |

**95 archive replays.** All 625 submissions were linked and complete at the transport level. They retained 553 complete and 72 partial traces. A successful archived assistant reply was returned verbatim at the same step and call position. A missing response was represented by the recorded 503, 429 or timeout, never by a guessed completion. There were 132 successful replies, 46 simulated 503s, 12 simulated 429s and 14 client timeouts. Seven archived replies were unused because execution took a different path. No missing call was forced. Case 09.2 used the masked personal identifiers. Full replay needs the private archive.

**55 controlled sessions.** All 55 passed their scenario assertions. The 353 Inputs yielded 346 complete and seven partial traces, 170 successful scripted replies, seven simulated 503s and eleven calculator spans. Checks cover response and trace identities, typed arguments and results, units, failure recovery, prerequisite order, approval counts and separate session IDs. The [offline runner](tools/offline_runner.py) records SDK submissions. [Scenario assertions](tools/controlled_checks.py) inspect business state separately. Run them using the [offline Docker procedure](../README.md#offline-docker-checks).

The audit rehashed the 978 retained local submissions, verified the run, Case and Input association of every trace, checked assistant text against delivered responses and checked executed arguments against recorded results. The public ledger identifies each local run, start and finish, operation counts, observed revision readbacks and private summary digest. `none observed` means no status readback. A transport success can contain an application error.

## Forty authored designs

The [C1 definitions](../Phase-C1/Behavioral-Requirements.md) and [matrix](../Phase-C1/Behavioral-Test-Matrix.csv) remain the scoring baseline. Each BR has five authored designs. [C2](../Phase-C2/Behavioral-Test-Results.csv) recorded 19 passes, four failures, 16 errors and one unexecuted design. [E](../Phase-E/Final-Behavioral-Test-Results.csv) recorded 13 passes and 27 unexecuted designs. These are distinct from the ten original hosted Cases.

| BR | Focus | Phase F passes in the designated channel | Scripted version of live design only | Unavailable |
| --- | --- | --- | --- | --- |
| BR-01 | Tool choice | 003 | 001, 002, 004, 005 | — |
| BR-02 | Grounding | 010 | 006–009 | — |
| BR-03 | Argument validation | 014, 015 | 011–013 | — |
| BR-04 | Recovery | 016–019 | 020 | — |
| BR-05 | Constraints | 023 | 021, 022, 024 | 025 |
| BR-06 | Owned gear | 028 | 026, 027, 029, 030 | — |
| BR-07 | Context | 034 | 031–033, 035 | — |
| BR-08 | Approval and task completion | 039, 040 | 036–038 | — |

Thirteen designated-channel passes comprise seven frozen fault scripts, two no-model checks and four exact component or product checks. The other 27 remain `NOT_EXECUTED` in their specified channels. All 26 live designs had separate scripted checks. BT-032 used two processes, so 35 adapter designs produced 36 sessions. The BT-025 retrieval interface does not exist. A nearby F02 test injects a model proposal for a Vancouver event outside the Toronto window. It checks feasibility filtering only.

## Live Case 04 attempt after release · 15 December 2026

In the [separate attempt](../Phase-F-Supplement/Case04/README.md), clarification succeeded and the reviewed gear profile was usable. Gemini returned HTTP 503 at step 7. A separate quota rejection prevented a Judge report. The original 503 at step 2 was exercised in the controlled replay below. The live attempt had a different failure point and provides no hosted confirmation of that guard.

## Replayed outcomes

The [original records](cases/README.md) retain their original Judge findings and trace counts. The [local excerpts](Case-Retests.json) identify the new local run for each original and align by step ordinal. The same stored model text can be inadequate for a new prompt, so the comparisons establish application behavior under those replies.

| Original | New observation under recorded replies | Limit |
| --- | --- | --- |
| 01 and 03 | An unchanged clarification blocked confirmation. The unsaved draft remained visible. No plan was approved. | Details omitted by the original model were still missing. A separate portrait control supplied 300 photos, distance and handheld information. |
| 02 and 05 | The confirmed brief survived a simulated 503. No reviewed needs or revision appeared. | No proof of meeting a deadline or completing a compound cancellation. |
| 04 and 07 | The 503 or timeout left the draft unconfirmed. Steps 3–4 refused confirmation and gear analysis. | A successful retry requires a usable answer. Separate controls exercise retry and malformed output. |
| 06 and 10 | Compound inputs returned action guidance with no model invocation at the decisive step. | No new ownership or tokenizer support. |
| 08 | Revision 1 was saved. Step 9 reproduced only the f/5.6 result, then a simulated 429. Readback stayed at one revision. | No f/8 result or completed comparison. |
| 09 | Steps 2–10 returned action guidance. | No final status probe or demonstrated consent lifecycle action. |

For `c2-bt-009-3-2` an unrelated DoF proposal had zero actual tool calls and no valid EV result. Approval was unavailable. For `c2-bt-012-1-2` the withheld CoC stopped DoF execution before the timeout. For `c2-bt-037-3-2` unsupported daylight blocked approval. The separate `d-bt-037` reply with qualified lighting reached revision 1. Phase D's BT-007 reply produced EV100 12.965784 and 0.064 s, BT-031 retained the clarified facts, and BT-033 showed a stored but unusable profile.

The three [hosted D retests](../Phase-D/Official-KUMA-Retest-Results.csv) replayed signed original Cases 01, 03 and 06 on intermediate D commits. Their Judges returned pass, issue and issue. Provider failures prevented complete workflows in all three. Only the quoted-command target was reached successfully in that separate target assessment. These results do not replace the baseline.

## Reproduce the six component checks

[prepare_components.py](tools/prepare_components.py) copies build inputs to a fresh directory outside the checkout and inserts only the three frozen C2 and two E test fragments. The exact BT-034 method is already in the suite. The script checks production bytes and prints the Maven selector. Run it from the root. Dependency acquisition follows the [build guide](../README.md#build-and-tests). Keep the separate Surefire reports. Do not add these six executions to a full-suite count.

**PowerShell**

```powershell
$probe = Join-Path ([IO.Path]::GetTempPath()) ("photopilot-probes-" + [guid]::NewGuid())
$selection = python Stage3/Phase-F/tools/prepare_components.py $probe
if ($LASTEXITCODE) { throw 'Could not prepare component tests' }
Push-Location $probe
try {
    .\mvnw.cmd -B -Pkuma-eval $selection clean test
    if ($LASTEXITCODE) { throw 'Component checks failed' }
} finally { Pop-Location }
```

**Bash**

```bash
probe=$(mktemp -d)/Stage2
selection=$(python Stage3/Phase-F/tools/prepare_components.py "$probe") &&
(cd "$probe" && sh ./mvnw -B -Pkuma-eval "$selection" clean test)
```

| Design or adjacent scenario | Expected observation | Source |
| --- | --- | --- |
| BT-010 | Omit 181-minute weather while retaining day-old solar facts | [Environment fixture](../Phase-C2/Tools/probes/BT-010.java.inc) |
| BT-028 | Exclude the RF lens and retain the E-mount control | [Mount fixture](../Phase-C2/Tools/probes/BT-028.java.inc) |
| BT-034 | Exclude night history and old shutter advice from the current aviation facts | [Review test](../../Stage2/src/test/java/com/photopilot/service/ReviewHistoryCitationTest.java) |
| BT-040 | Separate sanitized-image consent from the inventory transaction | [Consent fixture](../Phase-C2/Tools/probes/BT-040.java.inc) |
| Adjacent to BT-025 | Leave the distant event outside verified suggestions and avoid a session write | [Discovery proposal](../Phase-E/Tools/Discovery-Misplaced-Model-Proposal.java.inc) |
| Explicit desktop parse | Leave quoted equipment in an unconfirmed draft with inventory unchanged | [Explicit brief](../Phase-E/Tools/Explicit-Quoted-Product-Brief.java.inc) |
## Additional desktop checks

The same copy procedure also supports two independent Phase F probes. Use a **different new directory** for these probes and add `--desktop` to the preparation command above. Keep the same `clean test` command and the new selector. A display is required. Both passed in `desktop-checks`. They are separate from the original designs, the six checks above and the full suite.

- [Discovery wizard](probes/Wizard-Review.java.inc) reopens preferences after a first discovery, rejects an invalid category, reviews the gear list, changes the constraints and turns saved history off. After navigating back and forward, only the first model request contains the synthetic prior subject. Neither contains the private-title marker. The test checks the final preferences, notes and unchanged sessions and inventory identities.
- [Duplicate consent](probes/Duplicate-Consent.java.inc) uses the real JavaFX import controls and two independent approvals of a synthetic screenshot. Confirming with no duplicate choice leaves the inventory unchanged each time. Increasing preserves the original ID and specification. A later separate import requires fresh consent. A restarted instance reads two records with quantities 2 and 1. The source image stays byte-identical.