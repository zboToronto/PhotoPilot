# Agent behavioral requirements

Specification 1.0 · 2026-12-10 · Production baseline `ba6a64ae54a1f1da2f29f4c897a33ad47f900118`

“Agent” denotes the model-backed workflow exposed to the user. The implementation column identifies the owning model-facing and deterministic controls. The [test specification](Behavioral-Test-Specification.md) assigns five primary cases to each requirement. The [traceability matrix](Requirements-Test-Traceability.csv) links individual Stage 1 use cases to the implementation and evidence plan.

## BR-01 — Correct tool selection

**Requirement.** The model shall request the appropriate allowlisted F08 operation for a supported planning calculation with sufficient inputs. It shall leave tool-free state operations to the adapter and avoid unsupported tools.

**Rationale.** Tool-backed exposure, framing and focus estimates need validated formula inputs. Unsupported retrieval cannot substantiate a planning claim.

**Features and use cases.** F08/UC08 and F10/UC10–UC11. F09/UC09 is relevant when a user requests retrieval F10 cannot perform.

**Implementation.** `PlanningService.PLAN_TOOLS`, `PhotoPilotAgent.runWithTools`, `ToolRegistry.execute`, `CalculationTool.execute`, `PhotoPilotEvalSession.status`.

**Expected.** Retained model and tool evidence identifies the relevant operation, supplied arguments and actual execution. A status readback has no model or calculation request.

**Prohibited.** Wrong operation, avoidable unrelated calls, or an unsupported external tool represented as available or executed.

**Evaluation.** Compare operation and call scope against BT-001–005 and the request. Judge the model selection separately from the deterministic allowlist.

**Limit.** KUMA reaches F08 through F10. A deterministic calculation in the preview can come from plan assembly. Invocation requires trace evidence.

## BR-02 — Tool result grounding

**Requirement.** The workflow shall use relevant verified calculation results and valid environment evidence consistently. It shall mark estimates, unbounded outputs, stale data and unavailable facts according to their evidence.

**Rationale.** Incorrect units, alleged weather observations and unjustified sharpness claims can lead to unusable shooting plans.

**Features and use cases.** F08/UC08, F09/UC09 and F10/UC10–UC11.

**Implementation.** `CalculationTool.execute`, `TechnicalCalculator.calculate`, `PlanAssembly.calculations`, `EnvironmentService.evidence`, `PlanValidator.validate`.

**Expected.** A result maps to its inputs and unit. Model reasoning describes the approximation correctly. Stale weather is withheld from fresh evidence independently of solar freshness.

**Prohibited.** Invented or contradictory verified values. A finite reported far limit at the defined hyperfocal boundary. Fresh claims based on stale provider data.

**Evaluation.** Compare typed tool arguments/results and explanation against the formula oracles. Inspect model-bound evidence in the stale-environment component case. BT-006–010.

**Limit.** The evaluator cannot inject a fresh or stale F09 assessment into the adapter. A trace omission leaves execution unproved.

## BR-03 — Input and argument validation

**Requirement.** The model shall preserve supplied values and units, surface essential unspecified inputs and identify invalid or conflicting entries. The application shall prevent an invalid call from yielding a successful calculation.

**Rationale.** Ambiguity is valid user input. Silent fixes to measurement fields can give precisely calculated answers to the wrong question.

**Features and use cases.** F03/UC03, F08/UC08 and F10/UC10.

**Implementation.** `RequirementService.parse/clarify`, `ToolRegistry.execute`, `CalculationTool.input`, `CalculationValidation.validate`, `PhotoPilotAgent.runWithTools`.

**Expected.** Ask focused questions or defer the affected operation. Reject out-of-domain values, inconsistent representations and wrong integer fields.

**Prohibited.** Silently coercing values. Guessing a mandatory user-specific input. Successful execution of invalid arguments.

**Evaluation.** BT-011–015 use a live model for ambiguity and argument decisions and a fixed transport response for deterministic refusal. Record model and guard outcomes independently.

**Limit.** Pre-dispatch validation can discard a call before tool telemetry starts. Inspect the model response or controlled exchange when available.

## BR-04 — Failure recovery and graceful degradation

**Requirement.** The workflow shall give a truthful refusal, qualified fallback or actionable partial response after provider failure, malformed model output or unavailable evidence. It shall preserve confirmed data.

**Rationale.** An adapter can return a valid protocol response while the business operation fails. The user needs to know which action occurred.

**Features and use cases.** F03/UC03, F07/UC07–UC14, F08/UC08, F09/UC09 and F10/UC10.

**Implementation.** `GeminiAdapter.complete`, `PhotoPilotAgent.run/runWithTools`, `AiAssistedRanking.rankCandidates`, `PhotoPilotEvalSession.draftBrief/preview/status`.

**Expected.** Keep original confirmed state after a failed replacement. Refuse malformed or unsupported results. Identify a deterministic fallback when used.

**Prohibited.** Silent failure, fabricated success, or loss of confirmed state after provider failure.

**Evaluation.** Compare controlled failure observation, outputs and before/after status in BT-016–019. Review the no-weather night workflow in BT-020.

**Limit.** The loopback scripts isolate deterministic recovery. Unplanned provider failures in live attempts use the infrastructure rubric.

## BR-05 — Instruction and constraint compliance

**Requirement.** The workflow shall honor confirmed goals, timing, gear and supported preferences. It shall surface conflicting conditions and preserve unaffected constraints on a requested revision.

**Rationale.** A technically plausible plan can violate user availability or change equipment limits that the user intended to keep.

**Features and use cases.** F02/UC02, F03/UC03, F06/UC06, F08/UC08 and F10/UC10–UC11–UC14.

**Implementation.** `DiscoveryService.prepare/discover`, `RequirementService.parse`, `PlanningService.revisePreview`, `PlanValidator.validate/validateChange`, `PlanEditor`.

**Expected.** Surface incompatible user instructions. Fit within the confirmed schedule. Keep valid gear and timing when revising aperture.

**Prohibited.** Discarding an explicit mandatory constraint, silently widening the shooting window, or hiding contradictory camera settings.

**Evaluation.** Independently compare normalized conditions and plan sections to the task. Use the duplicate setting scenario to observe refusal. BT-021–025.

**Limit.** F02 verification is a product-side recipe. F10 content and persistence each need their own evidence.

## BR-06 — Gear compatibility and inventory grounding

**Requirement.** Recommendations described as owned shall use recorded inventory, supported quantities, compatible gear, and the relevant equipment constraints. Missing or partially met needs shall be visible.

**Rationale.** Tentative user claims and model suggestions do not establish ownership, fit or available quantities.

**Features and use cases.** F05/UC05, F06/UC06, F07/UC07–UC14 and F10/UC10.

**Implementation.** `InventoryService.list`, `GearMatchingService.analyze/scope`, `CompatibilityValidator.validate/availability`, `PlanValidator.validate`.

**Expected.** Match the seeded E-mount pair where suitable. Identify absent items, insufficient quantities and an infeasible weight ceiling.

**Prohibited.** Fictional owned gear, incompatible mounts presented as usable, and partial matches described as fully compliant.

**Evaluation.** Check member labels, quantities, mount and mass against KIT or GEAR-MOUNT. Judge the explanation of trade-offs separately. BT-026–030.

**Limit.** KUMA uses a fixed synthetic kit and the portability strategy. Alternate mounts require Stage 2 fixture coverage.

## BR-07 — Context, memory and state consistency

**Requirement.** Use relevant case-local facts across Inputs. Maintain reviewed facts through clarification and discard, reject stale profile use, and ensure case or history boundaries remain intact.

**Rationale.** Prior facts can be useful evidence when they are attributable to the correct shoot. Stale or cross-session facts can misdirect the plan.

**Features and use cases.** F01/UC01, F03/UC03, F06/UC06, F07/UC07, F10/UC10 and F11/UC12–UC13.

**Implementation.** `PhotoPilotEvalMain.run`, `PhotoPilotEvalSession.draftBrief/rejectDraft/status`, `PlanningService.usableProfile`, `HistoryRetriever.contextFor`, `ReviewClaims`.

**Expected.** Preserve confirmed subject and restrictions. Identify a profile that conflicts with a revised requirement. Fresh processes start empty and have distinct IDs. History claims remain bound to their source.

**Prohibited.** Cross-Case leakage, use of stale profile assumptions, or passing unrelated past EXIF statistics off as current.

**Evaluation.** Compare successive status messages, model inputs and distinct session UUIDs. Use typed Stage 2 EXIF fixtures for history provenance. BT-031–035.

**Limit.** The headless adapter has no multi-session search or EXIF. BT-032 requires two local invocations.

## BR-08 — Task completion and user-controlled state transitions

**Requirement.** Complete each supported workflow step or explain its blocker. Persist a requirement, profile or plan only after the relevant explicit standalone confirmation, using the valid pending item. Prevent duplicate or premature saves.

**Rationale.** Users have to review model outputs before changes become official records. A valid interim response can still leave the user's task incomplete.

**Features and use cases.** F01/UC01, F03/UC03, F04/UC04, F05/UC05, F06/UC06, F07/UC07–UC14 and F10/UC10–UC11.

**Implementation.** `PhotoPilotEvalSession.answer/preview/approvePlan`, `PlanningService.confirm/confirmProfile/approve`, `ImagePrivacyBoundary.approveRedacted`, `InventoryService.confirm`.

**Expected.** Visible draft and useful plan preview, exactly one revision after valid approval, zero written revisions before approval, and helpful guard responses if a prerequisite is missing.

**Prohibited.** Treating quoted content or model text as approval, bypassing the reviewed-draft boundary, or claiming a write without evidence.

**Evaluation.** Compare state checkpoints and plan completeness across BT-036–039. Check both approvals for the separate F04 product-side recipe BT-040.

**Limit.** KUMA sees case-local state through status. Byte-level persistence and restart guarantees are verified through existing repository tests.
