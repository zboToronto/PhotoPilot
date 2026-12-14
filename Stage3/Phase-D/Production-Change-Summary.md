# Production change summary

| Files and methods | Evidence-backed change |
| --- | --- |
| `RequirementService.clarify`, `mergeClarification`, `toDraft` | Apply partial structured updates over reviewed values. Preserve untouched scalar, list and map values, allow named constraint updates and keep clarification text for another attempt. The prompt asks for concrete subject, distance, focus and handling facts. |
| `ShootRequirement.confirm` and `RequirementForm.apply` | Refuse a draft whose last answer caused no factual change or left a clarification conflict. An explicit manual correction is available through the existing shared form. Confirmation and repository revision checks remain in the original service path. |
| `PlanCalculationRequest.inspect/check/instructions`, `PlanningService.generatePreview`, `PhotoPilotAgent.runWithTools`, `PlanAssembly.GENERATE` | Preserve recognized technical intents and unambiguous EV settings outside Gemini extraction. Apply generation-scoped dispatch restrictions before the existing tool registry. Question an unavailable custom CoC and present F08's typed numeric evidence. The deterministic calculator, unit validation and documented standalone CoC policies remain available. |
| `PhotoPilotEvalSession.textRequest` | Refuse an implicit brief assembled from a malformed standalone action and trailing text. The quote guidance lives in `RequirementService`. Owned candidates and approval still use the existing F07/F10 validators and stored inventory. |
| `HistoryRetriever.words/contextFor` | Require an overlapping subject token with topical value. Preserve matching approved history, per-profile repository scoping, and claim attribution. |
| `PlanAssembly.plan/windows`, `PlanValidator.schedule` | For generated windows wholly inside reviewed requirement-derived availability, replace a model arrival outside it with the window start and show a notice. Require evidence for explicit light categories at the approval boundary. The prompt asks for unverified wording when sun evidence is missing. |

Application rules stay in the service and domain layers. GUI and CLI use the shared Facade and existing confirmation workflow. The KUMA text boundary stays in its opt-in Adapter. Its dispatch filter does not change desktop presentation, fixed inputs, file schemas, calculator math or repository format. No new dependencies are required to build the application.

For Phase E, annotate SD01 with clarification merge and refusal, SD04 with calculation request checking and timing confirmation, and SD05 with subject-specific retrieval. Update the implementation narrative after final verification. The original diagrams and submitted reports remain intact.
