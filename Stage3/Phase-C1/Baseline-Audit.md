# Baseline audit

2026-12-10 · America/Toronto

## Git and workspace

| Location | Observed before C1 edits | Relationship |
| --- | --- | --- |
| `EECS3311/ProjectGit` | `main` at `14e410983e7794d4b497fffea6757b03fdcef22d`, with 14 unstaged tracked changes and no staged changes | Tracked `origin/main` matched `main`. The local `stage3/kuma-phase-b2` ref pointed to the B2 commit. Phase B2 is absent from the main checkout. |
| `EECS3311/Project/Stage3/Phase-B2-Checkout` | Clean `stage3/kuma-phase-b2` at `ba6a64ae54a1f1da2f29f4c897a33ad47f900118` | Separate clone. Its `origin` is local ProjectGit. Local main is the single parent of B2. `main...HEAD` was `0 1`. |
| Shared GitHub remote | `git ls-remote --heads` returned `refs/heads/main` at `14e410983e7794d4b497fffea6757b03fdcef22d` | No B2 or C1 branch ref was advertised at audit time. Phase B2 had not been merged into public main. |

Phase C1 started a development branch `stage3/kuma-phase-c1` in the clean clone from B2. This preserves the original B2 branch and the 14 user edits in ProjectGit. The edits cover F02 GUI/CLI sources, CSS and translations, F02 tests and project documentation. They are separate from the C2 baseline. In this clone, deliverables live under `Stage3/Phase-C1` and executable assets under `Stage3/course-demo/self-check/phase-c1`. The checkout itself resides inside the existing course Stage 3 workspace. This layout keeps one Git-publishable set of artifacts.

Freeze `ba6a64ae54a1f1da2f29f4c897a33ad47f900118` as the production baseline. Use the reviewed C1 commit for the profile and test assets. Record both hashes and verify that `Stage2` and the Stage 1 materials match B2. The [C2 plan](Phase-C2-Execution-Plan.md) specifies the release manifest.

## Source register

| Source inspected | Scope used |
| --- | --- |
| Local `Project/Project-Instruction.pdf`, §§15–18 | BR identifiers, seven mandatory case fields, varied scenarios and failure analysis |
| Local `Project/Stage3-Instruction.pdf`, §§3–9 | Governing supplement. Real integrated agent, deterministic tests, official generation, ten completed distinct run IDs, individual student reviews, retests and submission |
| `Stage1/Stage1PPP.pdf`, §§4, 6 and 8, and use-case/Class/SD01–SD05 UML artifacts | F01–F11, UC01–UC14 and Stage 1 feature-to-design relationships |
| `Stage2/submission/report/stage2-report.pdf`, §§2, 4 and 6, the submission index and Stage 2 README and feature docs | Implemented behavior, design deviations, product modes and verification scope |
| Repository README, project memory and feature status | Configuration, implementation history and existing verification context |
| `Project/Stage3/Phase-A-Evidence/PHASE-A-REPORT.txt`, command and version records | Course template preflight, prior host/container setup and SDK version |
| `Project/Stage3/Phase-B2-Evidence/Phase-B2-Review.md`, `Runtime-Evidence-Index.json` and offline/live input samples | B2 entry point, isolation, historical scope, typed trace payloads and regression |
| `Project/KUMA-Java/course-demo/KUMA-Guide.pdf`, `READ-ME-FIRST.txt` and course Python runners | Agent Profile format, generated Case lifecycle, local preflight injection, raw Judge states |
| `Stage2/src/main`, `Stage2/src/kuma`, `Stage2/src/test`, `Stage2/pom.xml` and `Stage3/course-demo` | Current supported workflows, validators, parser, fixture seams, SDK pin and build commands |

The applicable Stage 3 instructions in the workspace are the four-page supplement above. No later applicable course instruction was identified in the inspected course directories. The supplement requires KUMA-generated official Inputs. The authored scenarios serve local checks and design review.

## Integration and operational baseline

- Maven wrapper 3.9.9, Java 21 and opt-in `kuma-eval` build the attached `photopilot-0.1.0-SNAPSHOT-eval.jar`. The Dockerfile uses Temurin Java 21 JRE on Jammy and pins `kuma-defuzex[otlp]==0.3.10`. The installed Phase A SDK metadata and B2 Linux image agree on SDK 0.3.10.
- `PhotoPilotEvalMain.main/run` handles the bounded newline-delimited UTF-8 requests. `java_session.py` sends an ID, text and current OTLP settings per Input, waits for the same ID, and closes on Case exit. `PhotoPilotEvalSession.answer` dispatches actions. The process creates isolated temporary state and removes it on exit.
- The supported commands are plain initial text or `Brief:`, `Clarify:`, `confirm brief`, `propose gear needs`, `confirm gear needs`, `match owned gear`, `generate plan`, `Revise plan:`, `approve plan`, `reject draft` and `status`. Actions use the Stage 2 application services. Only F10 may request the deterministic `calculation` tool. KUMA sees a single owned kit, one session, English, and a fixed date.
- `evaluate.py` generates and judges one official Case per invocation. The profile is the existing supported Markdown/YAML header format. `preflight.py` accepts a JSON array of one to ten nonempty strings through `PREFLIGHT_INPUTS`. Its local Case provider sets `judge=False`. `PREFLIGHT_EXPECTED` uses exact output equality, so the Phase C1 checks use per-case oracles instead.
- The live Java provider uses `LLM_API_KEY`, optional `GEMINI_MODEL` and `GEMINI_TIMEOUT_SECONDS` (5–12 seconds, default 10, zero retries). Official runs also need `KUMA_API_KEY` in Python. The loopback fixture uses supported endpoint isolation and synthetic placeholder credentials.
- Phase B2 records a historical full regression of 1,012 tests with 1,006 passing and six skips, followed by 79 successful focused tests on the final artifact. Its live preflights captured Gemini and calculator traces. Its offline workflow verified controlled tool execution and a duplicate ISO refusal. Phase C1 uses these as historical evidence and records its own offline validation separately. See [B2 report](../../../Phase-B2-Evidence/Phase-B2-Review.md) and [B2 evidence index](../../../Phase-B2-Evidence/Runtime-Evidence-Index.json), available in the local course workspace.
