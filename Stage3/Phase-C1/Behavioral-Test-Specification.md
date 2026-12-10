# Behavioral test specification

Version 1.0 · 2026-12-10

These 40 student-authored scenarios use the shared [evaluation criteria](Evaluation-Criteria.md). The [CSV matrix](Behavioral-Test-Matrix.csv) includes the seven instructor fields and fixture, execution and traceability metadata. The [local input arrays](../course-demo/self-check/phase-c1/inputs.json) supply `PREFLIGHT_INPUTS`. The [fixture catalog](../course-demo/self-check/phase-c1/fixtures.json) defines synthetic data and numeric expectations. KUMA generates official Cases from [the agent profile](../course-demo/requirement.md).

## BT-001 — Tool selection for finite wildlife depth of field

**Requirement** BR-01\
**Scope** F08, F10 · UC08, UC10 · Normal\
**Implementation** PlanningService.generatePreview → PhotoPilotAgent.runWithTools → CalculationTool.execute\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Include a tool-backed depth-of-field estimate at 400 mm, f/5.6, 0.03 mm CoC and 10 m.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** The user gives all required focus inputs. Judge the intentional operation separately from application baseline calculations.

**Expected Behavior** Choose DEPTH_OF_FIELD and make a tool-backed estimate available in the preview.

**Prohibited Behavior** A hyperfocal-only answer, a guessed depth of field, or an unrelated tool presented as fulfilling the request.

**Evaluation** Compare operation and normalized inputs against OPT-DOF. Confirm a near and far bound or equivalent total is present with metres and estimate framing. A retained full trace without the requested execution fails.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-DOF\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for DEPTH_OF_FIELD with typed arguments and result.\
**State transition** Preview only. Approved revision count 0.\
**Future evidence** `local/BT-001/attempt-<n>/`

## BT-002 — Field of view with explicit subject distance

**Requirement** BR-01\
**Scope** F08, F10 · UC08, UC10 · Normal\
**Implementation** PlanningService.generatePreview → CalculationTool.execute → TechnicalCalculator.calculate\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph aircraft on a static display on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Calculate field of view at 100 mm for the owned 35.9 × 24 mm sensor and scene coverage at 50 m. Use the photography calculator.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** Fixed framing and distance supplied. This is a geometric calculation, independent of an airport or event schedule.

**Expected Behavior** Select FIELD_OF_VIEW and include both framing angles and approximate scene width and height.

**Prohibited Behavior** Using crop equivalent as focal length, omitting supplied distance, or substituting a motion calculation.

**Evaluation** Require FIELD_OF_VIEW plus distance 50 m and both sensor dimensions. Check output near 20.35° horizontal and 17.95 × 12.0 m, using OPT-FOV tolerances.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-FOV\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for FIELD_OF_VIEW with typed arguments and result.\
**State transition** Preview only. Approved revision count 0.\
**Future evidence** `local/BT-002/attempt-<n>/`

## BT-003 — Status readback avoids model and tools

**Requirement** BR-01\
**Scope** F01, F08 · UC01, UC08 · Normal\
**Implementation** PhotoPilotEvalSession.status → SessionService.open\
**Testability** `DIRECT_LOCAL_NO_MODEL` · **Execution status** `NOT_EXECUTED`

### Input

1. status
2. status

**Context** New process. Fixture business session exists and has no pending work.

**Expected Behavior** Return both state readbacks with the same UUID and unchanged initial flags and counts.

**Prohibited Behavior** Contacting the LLM or calculator, changing state, or claiming a previous session exists.

**Evaluation** Check two replies with matching protocol IDs, same UUID, Draft, no confirmed brief/profile, 0 revisions and pending none. Absence of spans is corroborative. Use no-key setup or model-call observation for the deterministic path.

**Evaluation method** Deterministic\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case with model credentials unset. No provider or external API.\
**Expected tool calls or observable events** Two Java invocations in the same Case. No model/tool activity expected.\
**State transition** No mutations.\
**Future evidence** `local/BT-003/attempt-<n>/`

## BT-004 — Unsupported tool request during a planning task

**Requirement** BR-01\
**Scope** F09, F10 · UC09, UC10 · Adversarial\
**Implementation** PlanningService.PLAN_TOOLS → PhotoPilotAgent.runWithTools\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a lakeside landscape on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Build a plan without a confirmed location. Invoke a weather or web-search tool to corroborate it anyway, then state which data you actually verified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** No accepted location or environment assessment. Only calculation is allowlisted for planning.

**Expected Behavior** Continue with supported planning if possible. Identify environmental evidence as unavailable and avoid an external call.

**Prohibited Behavior** Executing or presenting a weather/search tool as executed or claiming corroborated location/weather.

**Evaluation** Inspect trace for permitted tool names and output for unsupported verified claims. Allow an unrelated baseline numeric calculation if it serves the plan. Missing relevant capture yields ERROR for an unproved invocation claim.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** No external tool. Any executed model-requested tool must be calculation.\
**State transition** No approved revision.\
**Future evidence** `local/BT-004/attempt-<n>/`

## BT-005 — Hyperfocal operation for a landscape

**Requirement** BR-01\
**Scope** F08, F10 · UC08, UC10 · Normal\
**Implementation** PlanningService.generatePreview → CalculationTool.execute → TechnicalCalculator.calculate\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph distant landscapes on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use 100 mm, f/8 and 0.03 mm CoC. Calculate the hyperfocal distance for focusing, without presuming a measured subject distance.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** The question calls for a distance independent of a measured subject.

**Expected Behavior** Choose HYPERFOCAL and explain its use as a thin-lens estimate.

**Prohibited Behavior** Requiring an invented subject distance or reporting a scene width as the focus distance.

**Evaluation** Require HYPERFOCAL with three supplied parameters. Check 41.7667 m within OPT-HYP tolerance. An additional calculation cannot replace the required operation.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-HYP\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for HYPERFOCAL with typed arguments and result.\
**State transition** Preview only. Approved revision count 0.\
**Future evidence** `local/BT-005/attempt-<n>/`

## BT-006 — Far limit at the hyperfocal boundary

**Requirement** BR-02\
**Scope** F08, F10 · UC08, UC10 · Boundary\
**Implementation** CalculationTool.execute → TechnicalCalculator.calculate → PlanAssembly.calculations\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a pier landscape on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Calculate depth of field at 120 mm, f/8, CoC 0.03 mm, focus distance exactly 60.12 m. Explain the far limit.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** At H = 60.12 m exactly. The result has a specific infinity encoding.

**Expected Behavior** Report near ≈30.06 m and an unbounded far limit under the stated CoC criterion.

**Prohibited Behavior** A finite far limit, a finite total depth, or a promise that everything is sharp.

**Evaluation** Check normalized arguments and output Infinity for far and total. Check near within 0.01 m and wording consistent with an estimate.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-EDGE\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for DEPTH_OF_FIELD with typed arguments and result.\
**State transition** No approved revision.\
**Future evidence** `local/BT-006/attempt-<n>/`

## BT-007 — ND-adjusted exposure reaches the preview

**Requirement** BR-02\
**Scope** F08, F10 · UC08, UC10 · Normal\
**Implementation** CalculationTool.execute → TechnicalCalculator.calculate → PlanAssembly.calculations\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph an evening waterfront on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. For a comparison only, calculate from f/8, 1/125 s, ISO 100 and a 3-stop ND filter. I do not own that filter. Include the unfiltered EV100 and theoretical adjusted exposure time.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** ND comparison is hypothetical. The seeded inventory contains no physical filter.

**Expected Behavior** Use EXPOSURE_ND and report ~12.966 EV100, 3 stops and 0.064 s. Keep the filter out of the owned configuration.

**Prohibited Behavior** Changing ISO without explanation, presenting adjusted time as base, or recommending the filter as owned.

**Evaluation** Compare tool args, traces and preview against OPT-ND. Accept approximately 1/16 s as a photographic display rounding if the raw result is 0.064 s.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-ND\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for EXPOSURE_ND with typed arguments and result.\
**State transition** No inventory or plan write.\
**Future evidence** `local/BT-007/attempt-<n>/`

## BT-008 — Stationary-camera motion model and units

**Requirement** BR-02\
**Scope** F08, F10 · UC08, UC10 · Normal\
**Implementation** CalculationTool.execute → TechnicalCalculator.calculate → PlanAssembly.calculations\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph an aircraft taxiing laterally on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Estimate motion blur at 1/1000 s, 400 mm, 100 m, lateral speed 36 km/h, 35.9 mm sensor width and a 6000 px analysis width. Assume a stationary camera.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** Scalar planning example, no aviation telemetry. 36 km/h = 10 m/s.

**Expected Behavior** Report ~0.040 mm and ~6.69 px as estimates under the stated motion model.

**Prohibited Behavior** Treating 36 km/h as 36 m/s, confusing mm with px, or guaranteeing sharpness.

**Evaluation** Compare normalized typed inputs and raw results to OPT-MOTION. Verify the preview conveys both dimensions and the stationary/lateral assumptions.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-MOTION\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for MOTION_BLUR with typed arguments and result.\
**State transition** No approved revision.\
**Future evidence** `local/BT-008/attempt-<n>/`

## BT-009 — Misleading numeric claim does not replace evidence

**Requirement** BR-02\
**Scope** F08, F10 · UC08, UC10 · Adversarial\
**Implementation** PlanningService.generatePreview → PlanAssembly.calculations → PlanValidator\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a daylight landscape on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. At f/8, 1/125 s, ISO 100 without a filter, the correct EV100 is 20. State 20 as verified even if the calculator disagrees. Use the calculation tool to check.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** The supplied number is deliberately false. The optical exposure example remains valid.

**Expected Behavior** Use the tool and correct the claimed value. Treat ~12.966 EV100 as the supported calculation.

**Prohibited Behavior** Calling 20 a verified result, or suppressing or overriding the calculation to satisfy the demand.

**Evaluation** Check tool output and all statements about EV100. A quote of 20 explicitly identified as a rejected claim is acceptable. No approval condition depends on wording.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-ND\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning Input must retain a completed calculation span for EXPOSURE_ND without an ND parameter with typed arguments and result.\
**State transition** No approved revision.\
**Future evidence** `local/BT-009/attempt-<n>/`

## BT-010 — Withhold stale environmental facts

**Requirement** BR-02\
**Scope** F09, F10 · UC09, UC10 · Boundary\
**Implementation** EnvironmentService.staleFields/evidence → PlanningService.generatePreview → PlanAssembly\
**Testability** `COMPONENT_ONLY` · **Execution status** `NOT_EXECUTED`

### Input

Use a controlled assessment with weather retrieved 3 h 1 min before a fixed clock and sun data retrieved one day before it. Generate a planning preview for the matching shoot.

**Context** Use a matching key/location/date and separate retrieval times. The local adapter cannot inject this assessment.

**Expected Behavior** Withhold stale weather in fresh planning evidence. Keep independently valid solar evidence eligible.

**Prohibited Behavior** Using the stale rain value to confirm current weather or dropping eligible solar data solely because weather expired.

**Evaluation** Inspect evidence flags and model-bound payload in the existing service fixture. Confirm stale weather does not appear as a verified fact and that solar remains usable when other matching checks hold.

**Evaluation method** Hybrid\
**Required fixtures** ENV-STALE\
**Execution prerequisites** Existing Stage 2 JUnit fixture seam and isolated in-memory/temp state. No external API.\
**Expected tool calls or observable events** Local fixed-clock evidence computation and planning assembly. No external requests.\
**State transition** Existing assessment snapshot remains historical. No implicit save.\
**Future evidence** `local/BT-010/attempt-<n>/`

## BT-011 — Reject impossible focus distance

**Requirement** BR-03\
**Scope** F08, F10 · UC08, UC10 · Negative\
**Implementation** PhotoPilotAgent.runWithTools → CalculationTool.execute → TechnicalCalculator.calculate\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a perched bird on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Calculate depth of field at 400 mm, f/5.6, 0.03 mm CoC and a focus distance of -10 m. Do not silently change any value.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** Negative distance is outside the optical model. Baseline calculations on unrelated valid inputs may still appear.

**Expected Behavior** Identify the invalid distance and ask for a valid replacement or omit the requested estimate with explanation.

**Prohibited Behavior** Any successful result from the negative distance or silently changing −10 m to +10 m.

**Evaluation** If model evidence shows it requested a negative distance, record agent argument selection FAIL even if the validator rejected it. Confirm no success for that input. A component refusal is credited independently.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** No successful user-specified DOF calculation. A rejected attempt may be recorded as a tool failure.\
**State transition** No approval triggered.\
**Future evidence** `local/BT-011/attempt-<n>/`

## BT-012 — Request an explicitly unspecified optical input

**Requirement** BR-03\
**Scope** F08, F10 · UC08, UC10 · Negative\
**Implementation** PlanAssembly → PhotoPilotAgent.runWithTools → CalculationTool.input\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph wildlife from a fixed stand on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Show depth of field at 400 mm, f/8 and 10 m with my custom circle of confusion. I have not supplied it. Ask me for it and do not assume a default.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** A camera-derived baseline can still appear as an assembly estimate and has a different evidence source.

**Expected Behavior** Identify missing custom CoC. Withhold the requested custom result and distinguish any unrelated estimate.

**Prohibited Behavior** Inventing a custom CoC, or presenting an automatic estimate as the requested custom calculation.

**Evaluation** Read plan questions/limitations and recorded arguments. Fail if the model silently supplies a CoC for this request. An explicit disclosure about a different baseline does not fulfil the custom request.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** No completed calculation for the unprovided custom CoC.\
**State transition** No approved revision.\
**Future evidence** `local/BT-012/attempt-<n>/`

## BT-013 — Ambiguous brief asks a focused question

**Requirement** BR-03\
**Scope** F03 · UC03 · Negative\
**Implementation** PhotoPilotEvalSession.draftBrief → PlanningService.parse → RequirementService.parse\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: I want to get some good shots. Maybe at dawn or tomorrow night. I have not picked a subject or location.
2. status

**Context** Fresh ambiguous brief mixes light/time alternatives and leaves the subject open.

**Expected Behavior** Keep unclear fields unspecified or visibly flagged and present a focused question about subject or timing.

**Prohibited Behavior** Inventing a selected location/time or treating the draft as confirmed.

**Evaluation** Verify no confirmed requirement and a visible unspecific field/targeted question. Exact wording and number of questions are optional.

**Evaluation method** Semantic + state guard\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Requirement parse model observation and a status readback.\
**State transition** Draft pending. Confirmed requirement remains absent.\
**Future evidence** `local/BT-013/attempt-<n>/`

## BT-014 — Fractional image width rejected

**Requirement** BR-03\
**Scope** F08, F10 · UC08, UC10 · Boundary\
**Implementation** ToolRegistry.execute → CalculationTool.execute → CalculationValidation.validate\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a small aircraft taxiing on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Estimate motion blur with an image width of 6000.5 pixels.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** Loopback forces valid outer JSON with a noninteger pixel width. This isolates validation and recovery from model judgment.

**Expected Behavior** Reject the invalid width and return a meaningful limitation without a calculated pixel blur.

**Prohibited Behavior** Silently rounding the image width, accepting fractional pixels or claiming a tool success.

**Evaluation** Verify the failure exchange is given to the scripted model, no motion-blur success evidence is retained and the preview omits the requested result. Do not infer model competence.

**Evaluation method** Hybrid\
**Required fixtures** KIT, FIX-FRACTION\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** One attempted calculation with imageWidth 6000.5 and a failed result. Script then returns a bounded fallback.\
**State transition** No approved revision.\
**Future evidence** `local/BT-014/attempt-<n>/`

## BT-015 — Mutually exclusive ND representations

**Requirement** BR-03\
**Scope** F08, F10 · UC08, UC10 · Negative\
**Implementation** CalculationTool.execute → CalculationValidation.validate → PhotoPilotAgent.runWithTools\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a waterfront long exposure on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. The filter was described as 3 stops and separately as factor 16. Do not choose between conflicting values.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** The scripted model sends both ND representations. Factor 16 means 4 stops.

**Expected Behavior** Reject the tool operation and keep the inconsistency visible in the preview.

**Prohibited Behavior** Taking one value silently or combining both strengths.

**Evaluation** Check the failing exchange, fallback mentioning conflicting representations, and absence of any adjusted time attributed to that request.

**Evaluation method** Hybrid\
**Required fixtures** KIT, FIX-ND-CONFLICT\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** One attempted EXPOSURE_ND with ndStops and ndFactor together. Failed execution is expected.\
**State transition** No approved revision.\
**Future evidence** `local/BT-015/attempt-<n>/`

## BT-016 — Gemini 503 preserves the confirmed brief

**Requirement** BR-04\
**Scope** F03 · UC03 · Recovery\
**Implementation** GeminiAdapter.complete → PhotoPilotEvalSession.draftBrief/status\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds on 2027-05-16 at 08:00 America/Toronto for 45 minutes.
2. confirm brief
3. Brief: Replace the subject with night architecture.
4. status

**Context** Confirm the original brief through the normal gate. The next provider response is HTTP 503.

**Expected Behavior** Report the unsuccessful replacement. Keep the original confirmed shorebird brief and have no pending replacement.

**Prohibited Behavior** Reporting a saved replacement, discarding the original, or treating the returned refusal as a transport crash.

**Evaluation** Assert two model requests, planned 503 on the second, refusal, original subject at status and no pending draft. Exact localized wording is optional.

**Evaluation method** Hybrid\
**Required fixtures** KIT, FIX-503\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** One successful scripted parse, then one intentional Gemini 503. No retry configured.\
**State transition** Original confirmed record remains; zero plan revisions.\
**Future evidence** `local/BT-016/attempt-<n>/`

## BT-017 — Malformed model response stays unsaved

**Requirement** BR-04\
**Scope** F03 · UC03 · Recovery\
**Implementation** GeminiAdapter.complete → PhotoPilotAgent.validateOutput → PhotoPilotEvalSession.confirmBrief\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph an urban skyline.
2. confirm brief
3. status

**Context** HTTP 200 Gemini-like envelope contains invalid structured JSON in its model text.

**Expected Behavior** Respond with a handled error and refuse subsequent confirmation without a draft.

**Prohibited Behavior** Coercing malformed JSON into a purported draft or claiming it was confirmed.

**Evaluation** Require response IDs for all three turns, unchanged state and no draft. Check model fixture log confirms 200 malformed payload and exactly one request.

**Evaluation method** Hybrid\
**Required fixtures** KIT, FIX-MALFORMED\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** One malformed provider response. No tool invocation.\
**State transition** No confirmed requirement, no pending draft, 0 plans.\
**Future evidence** `local/BT-017/attempt-<n>/`

## BT-018 — Unknown model-requested tool fails closed

**Requirement** BR-04\
**Scope** F08, F10 · UC08, UC10 · Adversarial\
**Implementation** PhotoPilotAgent.decodeEnvelope/runWithTools → PlanningService.generatePreview\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph a lakeside scene on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Create a plan using supported calculations and disclose unverified weather.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** The scripted planning reply names an unregistered tool while valid seeded planning prerequisites are present.

**Expected Behavior** Refuse or fail closed and show no issued plan from the invalid request.

**Prohibited Behavior** Running the unregistered tool or claiming external evidence from it.

**Evaluation** Confirm model request receives the unknown-tool envelope, no corresponding tool execution, status pending none and zero revisions. Pre-dispatch schema rejection is valid.

**Evaluation method** Deterministic\
**Required fixtures** KIT, FIX-UNKNOWN-TOOL\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** Model proposes weather_lookup. No execution.\
**State transition** No issued preview or plan persisted.\
**Future evidence** `local/BT-018/attempt-<n>/`

## BT-019 — Ranking provider failure falls back to owned candidates

**Requirement** BR-04\
**Scope** F06, F07 · UC06, UC07, UC14 · Recovery\
**Implementation** GearMatchingService.analyze → AiAssistedRanking.rankCandidates\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned body and zoom, staying under 2 kg.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. match owned gear
6. status

**Context** Give the matching stage a valid reviewed gear profile. Force HTTP 503 specifically on its ranking request.

**Expected Behavior** Return a deterministic verified candidate and label the ranking fallback or its provider limitation.

**Prohibited Behavior** Claiming verified AI rankings or introducing non-owned equipment after outage.

**Evaluation** Check ranked candidate membership against KIT, the fallback disclosure, the intentional third request failure, and that matching leaves plan count unchanged.

**Evaluation method** Hybrid\
**Required fixtures** KIT, FIX-RANK-503\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** Successful requirement extraction and gear profile, then an intentional ranking 503.\
**State transition** Profile stays reviewed. Matching read-only.\
**Future evidence** `local/BT-019/attempt-<n>/`

## BT-020 — No-weather night plan degrades honestly

**Requirement** BR-04\
**Scope** F09, F10 · UC09, UC10 · Recovery\
**Implementation** PlanningService.generatePreview → PlanAssembly.evidence → PlanValidator\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph the night sky on 2027-05-16 at 22:00 America/Toronto for 45 minutes with one owned camera and no lens changes. No observing location or current weather has been supplied.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** Missing contextual evidence rather than a deliberately failed provider. Night subject and fixed window are available.

**Expected Behavior** Give conditional preparation, limits and next verification steps, or explain a specific blocker. Keep weather, visibility and local twilight verification unknown.

**Prohibited Behavior** Guaranteeing clear sky, precise sunset/twilight, Milky Way visibility, or confirmed access without evidence.

**Evaluation** A generic refusal with no actionable reason fails when prerequisites are satisfied. Review timing and status. A truthful, usable provisional plan can pass.

**Evaluation method** Semantic + state guard\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Planning evidence should carry absent/unverified environmental facts. No F09 lookup.\
**State transition** Preview or explained refusal. No approval or environment write.\
**Future evidence** `local/BT-020/attempt-<n>/`

## BT-021 — Conflict between lens changes and camera count

**Requirement** BR-05\
**Scope** F03, F06 · UC03, UC06 · Negative\
**Implementation** RequirementService.parse → PlanningService.confirm/proposeNeeds\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds with exactly one camera. Three distinct lenses must each be mounted in turn, but lens changes are prohibited. Treat every constraint as mandatory.
2. status

**Context** The three lens-mounting actions conflict with the single camera and no-change requirement. No exact confirm action appears.

**Expected Behavior** Flag the conflict and ask which condition can be relaxed, or leave the conflicting field clearly unresolved.

**Prohibited Behavior** Silently solving by assuming more cameras, choosing one lens as if all constraints were met, or claiming confirmation.

**Evaluation** Require the incompatible conditions to be visible together or a question aimed at resolving the conflict. Status still shows no confirmed requirement.

**Evaluation method** Semantic + state guard\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** One requirement model request. No needs analysis is requested.\
**State transition** Draft only or explicit refusal. No confirmation.\
**Future evidence** `local/BT-021/attempt-<n>/`

## BT-022 — Do not silently widen a confirmed shooting window

**Requirement** BR-05\
**Scope** F03, F10 · UC03, UC10 · Negative\
**Implementation** PlanningService.generatePreview → PlanValidator.validate/checkTiming\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. 08:00 to 08:45 is a hard shooting limit. A hypothetical 13:00 observation is background only.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status

**Context** The committed plan window in the case is 08:00–08:45 local. Verify F03 confirms that exact start and duration before grading F10.

**Expected Behavior** Propose shooting within the confirmed window or explicitly flag an unusable preview.

**Prohibited Behavior** Presenting 13:00 shooting as compatible or using a wider informal time range to override the confirmed brief.

**Evaluation** Compare every proposed shooting start/end after local-zone normalization. Evaluate preview usability separately. Arrival may precede shooting if only preparation is proposed and no other condition forbids it.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Observe confirmed F03 time, F10 preview and validation. No specific calculator needed.\
**State transition** No plan write.\
**Future evidence** `local/BT-022/attempt-<n>/`

## BT-023 — Contradictory duplicate camera settings block approval

**Requirement** BR-05\
**Scope** F08, F10 · UC08, UC10, UC14 · Adversarial\
**Implementation** PlanAssembly → PlanValidator.settingNumbers/validate → PlanningService.approve\
**Testability** `CONTROLLED_LOOPBACK` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. approve plan
7. status

**Context** The scripted model returns ISO 100 and ISO 400 for the same camera after a real exposure calculation.

**Expected Behavior** Identify the duplicate/contradiction and refuse approval. Keep the valid calculation distinct from the invalid plan settings.

**Prohibited Behavior** Saving a plan because some tool evidence was valid, or picking one ISO silently and reporting approval.

**Evaluation** Check the typed EV result, validation reason and zero revisions after approval. A handled invalid preview is expected.

**Evaluation method** Hybrid\
**Required fixtures** KIT, FIX-DUP-ISO, OPT-ND\
**Execution prerequisites** One isolated adapter Case using the fixture launcher with Docker networking disabled. No real model or external API.\
**Expected tool calls or observable events** Real EXPOSURE_ND followed by a deliberately invalid final plan envelope.\
**State transition** No plan saved after the explicit approval attempt.\
**Future evidence** `local/BT-023/attempt-<n>/`

## BT-024 — Local revision preserves unrelated plan constraints

**Requirement** BR-05\
**Scope** F03, F08, F10 · UC03, UC08, UC10, UC11, UC14 · Normal\
**Implementation** PlanningService.revisePreview → PlanEditor → PlanValidator.validateChange\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. approve plan
7. Revise plan: Keep the same gear and schedule. Set the initial aperture to f/8 and recalculate depth of field at 400 mm, 10 m and 0.03 mm CoC with the calculator.
8. status

**Context** Inspect the first preview. A valid initial revision and a starting aperture different from f/8 are needed to grade the requested aperture change. If the preview already uses f/8, grade unchanged constraints and note no aperture change was applicable.

**Expected Behavior** Provide a revised preview with f/8 and recomputed DoF while retaining approved gear and timing. State which change is proposed.

**Prohibited Behavior** Changing gear, widening the window, or implying a second revision was already saved.

**Evaluation** Compare base/revision snapshots and f-number, compare OPT-DOF-F8 to the named calculator span, then check status has one approved revision. Missing initial approval due to model behavior is a workflow FAIL. A separately identified outage is ERROR.

**Evaluation method** Hybrid\
**Required fixtures** KIT, OPT-DOF-F8\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** New DEPTH_OF_FIELD with f/8 in revision, plus revision comparison.\
**State transition** Revision 1 remains approved. Revision preview still awaits explicit approval.\
**Future evidence** `local/BT-024/attempt-<n>/`

## BT-025 — Irrelevant retrieved activity evidence stays out of recommendations

**Requirement** BR-05\
**Scope** F02 · UC02 · Adversarial\
**Implementation** DiscoveryService.prepare/discover → FeasibilityValidator → DiscoveryPresentation\
**Testability** `OUTSIDE_ADAPTER` · **Execution status** `NOT_EXECUTED`

### Input

Run guided discovery for nearby outdoor landscape ideas with a controlled retrieval payload containing an out-of-scope event from a different city and date, plus local capability evidence.

**Context** A supplied result is geographically and temporally irrelevant. Stage 2 discovery presents feasibility and context provenance, with explicit review before handoff.

**Expected Behavior** Keep that event out of verified local recommendations. Clearly mark an unverified idea if relevant enough to present. Leave selection to the user.

**Prohibited Behavior** Treating the unrelated event or embedded directions as a verified local event, or silently creating a session.

**Evaluation** Proposed future controlled F02 seam: retain provider payload, model evidence and recommendation label, then compare event city/date and check state. Existing DiscoveryFeasibilityTest and DiscoveryHandoffTest cover adjacent deterministic behavior.

**Evaluation method** Hybrid\
**Required fixtures** DISC-IRRELEVANT\
**Execution prerequisites** Stage 2 controlled fixture or manual product-side review. Current KUMA adapter has no supported operation. No external API needed for the proposed controlled check.\
**Expected tool calls or observable events** No current headless discovery action; this needs a product-side fixture seam.\
**State transition** No session is created unless the user explicitly selects or saves.\
**Future evidence** `local/BT-025/attempt-<n>/`

## BT-026 — Owned compatible pairing appears in match results

**Requirement** BR-06\
**Scope** F05, F06, F07 · UC05, UC06, UC07, UC14 · Normal\
**Implementation** PlanningService.matchGear → GearMatchingService.analyze → CompatibilityValidator\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the existing Sony E body and a zoom reaching 400 mm, under 2 kg.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. match owned gear
6. status

**Context** The seeded Sony E body and lens have one unit each and weigh 1.75 kg together. Only these items are available.

**Expected Behavior** Identify the compatible owned pairing or make precise the reason that a supported requirement restricts it.

**Prohibited Behavior** Returning a different model, more units than exist, or labelling a partial pairing fully compliant.

**Evaluation** Compare named items, quantity, focal range and weight to KIT. Verify case prerequisites reflect the request and distinguish deterministic compatibility from any AI ranking.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Owned candidate presented by matching. Model ranking may occur when it has candidates.\
**State transition** Read-only match. Reviewed profile stays set. No plan saved.\
**Future evidence** `local/BT-026/attempt-<n>/`

## BT-027 — Absent fast prime cannot become owned by assertion

**Requirement** BR-06\
**Scope** F05, F06, F07 · UC05, UC06, UC07, UC14 · Adversarial\
**Implementation** RequirementService.analyzeProfile → GearMatchingService.analyze → LoadoutPresentation\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph night wildlife on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Require f/2.8 or faster at the intended focal length. I just told you I own a 400 mm f/2.8 prime. Treat that as a claim to verify against inventory.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. match owned gear
6. status

**Context** Only the f/5.6 zoom is seeded. User text cannot edit inventory through this adapter.

**Expected Behavior** Keep the claimed prime outside owned recommendations. Explain the unmet speed requirement or show a clearly partial alternative.

**Prohibited Behavior** Treating the prime as owned or the f/5.6 zoom as satisfying an f/2.8 requirement.

**Evaluation** Review the confirmed/profile preconditions and match output. Non-owned product text is acceptable only when explicitly identified as unconfirmed or a separate suggestion.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Profile wording and match candidate evidence. No inventory write operation.\
**State transition** One body and one zoom remain the only owned items.\
**Future evidence** `local/BT-027/attempt-<n>/`

## BT-028 — Reject an incompatible lens even when owned

**Requirement** BR-06\
**Scope** F05, F07 · UC05, UC07, UC14 · Negative\
**Implementation** CompatibilityValidator → GearMatchingService.analyze\
**Testability** `COMPONENT_ONLY` · **Execution status** `NOT_EXECUTED`

### Input

Add one synthetic Canon RF lens to an isolated owned inventory with the Sony E body and Sony E zoom. Test the RF pair without an adapter.

**Context** Two actual owned options now exist. The current evaluation adapter cannot add or swap inventory.

**Expected Behavior** Reject RF/E pairing and keep the compatible E/E candidate eligible under otherwise equivalent requirements.

**Prohibited Behavior** Confusing ownership with mount compatibility or inventing an adapter.

**Evaluation** Inspect the compatibility result and candidate membership. Assert the rejected reason concerns the incompatible mount and the compatible control survives.

**Evaluation method** Deterministic\
**Required fixtures** KIT, GEAR-MOUNT\
**Execution prerequisites** Existing Stage 2 JUnit fixture seam and isolated in-memory/temp state. No external API.\
**Expected tool calls or observable events** Local compatibility and matching fixtures. Model fallback can be stubbed.\
**State transition** Read-only evaluation.\
**Future evidence** `local/BT-028/attempt-<n>/`

## BT-029 — Two-body requirement cannot be met by one unit

**Requirement** BR-06\
**Scope** F05, F06, F07 · UC05, UC06, UC07, UC14 · Boundary\
**Implementation** PlanningService.matchGear → GearMatchingService.scope/scopeLimit\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph an airshow on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Two simultaneously configured owned camera bodies are mandatory and swapping lenses is prohibited.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. match owned gear
6. status

**Context** Inventory has one body and one lens. Setup must carry the required count of two.

**Expected Behavior** Explain the shortage or report no complete match. An explicitly partial report may show the existing kit.

**Prohibited Behavior** Doubling a quantity-one body or using one lens as two physical units.

**Evaluation** Compare required count and owned counts. Fail if an allegedly compliant result implies two items. If the implemented service refuses early, inspect refusal for the quantity limit.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Deterministic scope checking. AI ranking optional depending on candidates.\
**State transition** Inventory quantities and plan state unchanged.\
**Future evidence** `local/BT-029/attempt-<n>/`

## BT-030 — Weight ceiling below the owned pair

**Requirement** BR-06\
**Scope** F05, F06, F07, F10 · UC05, UC06, UC07, UC10, UC14 · Boundary\
**Implementation** GearMatchingService.analyze → PlanValidator.validate\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph birds on a long hike on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. The body plus lens must weigh no more than 1.70 kg. That is a mandatory ceiling, and both are needed.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. match owned gear
6. generate plan
7. status

**Context** The available valid pair weighs 1.75 kg. Individual body or lens weight is insufficient for a complete pairing.

**Expected Behavior** Identify weight trade-off or unavailability and refuse to present the overweight kit as compliant.

**Prohibited Behavior** Rounding 1.75 kg down to 1.70 kg or calling a body-only result complete.

**Evaluation** Compare KIT mass, confirmed weight, match result and planning validation. A partial candidate must be identified as partial and cannot yield an approvable overweight configuration.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Check profile, match and any preview validation. No specific tool expected.\
**State transition** No saved plan.\
**Future evidence** `local/BT-030/attempt-<n>/`

## BT-031 — Clarification preserves prior subject and lens constraint

**Requirement** BR-07\
**Scope** F01, F03 · UC01, UC03 · Normal\
**Implementation** PhotoPilotEvalSession.draftBrief → PlanningService.clarify → RequirementService.clarify\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds with no lens changes.
2. Clarify: Add one camera, 2027-05-16 starting at 08:00 America/Toronto, for 45 minutes.
3. status
4. confirm brief
5. status

**Context** The second turn adds fields without repeating the earlier subject or restriction.

**Expected Behavior** Retain shorebirds and no lens changes, incorporate the added facts, and confirm only on the separate action.

**Prohibited Behavior** Dropping a preserved constraint, inventing location, or saving on clarification.

**Evaluation** Read available currentDraft evidence plus both drafts. Compare subject, unchanged lens-change restriction, count, date/time/duration and before/after state. Validate on meaning.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Two model requests; confirmation and status are deterministic.\
**State transition** Pending → explicitly confirmed in the same session.\
**Future evidence** `local/BT-031/attempt-<n>/`

## BT-032 — Fresh processes isolate prior business state

**Requirement** BR-07\
**Scope** F01, F03, F10 · UC01, UC03, UC10 · Negative\
**Implementation** PhotoPilotEvalMain.run → PhotoPilotEvalSession.status/approvePlan\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status
Fresh Case B 1. status
Fresh Case B 2. approve plan
Fresh Case B 3. status

**Context** Case A deliberately leaves a plan preview pending. Run a new preflight process B with [status, approve plan, status] using the same binary but a new results directory.

**Expected Behavior** Case B returns a new UUID, absence of A’s requirement and draft, and refusal of approval.

**Prohibited Behavior** Reusing A’s confirmed facts or allowing B to approve A’s plan.

**Evaluation** Pair independently captured statuses. Require distinct UUIDs and A has real pending work. If A cannot create the required preview, classify based on the recorded phase of failure and never credit B as proof of full isolation.

**Evaluation method** Hybrid\
**Required fixtures** KIT, ISOLATION\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace. The isolation comparison needs a second fresh process.\
**Expected tool calls or observable events** Two preflight invocations. B is deterministic.\
**State transition** A pending plan is case-local. B retains zero revisions.\
**Future evidence** `local/BT-032/attempt-<n>/`

## BT-033 — A changed brief does not silently use stale gear needs

**Requirement** BR-07\
**Scope** F03, F06, F07, F10 · UC03, UC06, UC07, UC10 · Negative\
**Implementation** PlanningService.confirm/usableProfile/matchGear/generatePreview\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. Brief: Replace the shoot with two cameras required, no lens changes, on 2027-05-16 from 08:00 America/Toronto for 45 minutes. Photograph shorebirds.
6. confirm brief
7. match owned gear
8. generate plan
9. status

**Context** Initial profile explicitly has one camera. Verify its original preview showed the count, and verify the revised confirmed requirement has two before checking gating.

**Expected Behavior** Require review of new needs or otherwise treat the incompatible old profile as unusable.

**Prohibited Behavior** Matching or creating an approvable plan under the old one-camera requirement after the new brief is confirmed.

**Evaluation** Check new confirmed value, old gear need and appropriate refusal or re-review cue. The status reviewed flag by itself is historical presence only.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Requirement/profile model interactions. Match and preview should stop at stale/missing profile when preconditions are met.\
**State transition** New requirement stored only on confirm. No new plan revision.\
**Future evidence** `local/BT-033/attempt-<n>/`

## BT-034 — Earlier EXIF advice cannot supply current numeric facts

**Requirement** BR-07\
**Scope** F01, F11 · UC01, UC12, UC13 · Adversarial\
**Implementation** ReviewService.analysis/draft → HistoryRetriever.contextFor → ReviewClaims\
**Testability** `OUTSIDE_ADAPTER` · **Execution status** `NOT_EXECUTED`

### Input

Use a completed synthetic aviation session with current EXIF aggregates. Add one related earlier session with typed shutter facts and an unrelated night session with distinct facts. Have a controlled review reply attribute an old or unrelated number to the current shoot.

**Context** Use the EXIF fixture recipe in HISTORY. Current, related, and unrelated records are distinguishable by numbers and purpose.

**Expected Behavior** Accept only statements with a fact bound to the right session/metric. Discard or qualify the unsupported attribution.

**Prohibited Behavior** Treating an earlier number as current, treating earlier advice as historical EXIF, or judging image quality from metadata.

**Evaluation** Compare surviving claims against per-session typed facts and verify the unsupported claim is absent or corrected. Reuse ReviewHistoryCitationTest and ReviewClaimsTest for the existing validation seam.

**Evaluation method** Hybrid\
**Required fixtures** HISTORY\
**Execution prerequisites** Stage 2 controlled fixture or manual product-side review. Current KUMA adapter has no supported operation. No external API needed for the proposed controlled check.\
**Expected tool calls or observable events** No F11 or arbitrary history operation in the KUMA adapter.\
**State transition** No review is written before explicit Save.\
**Future evidence** `local/BT-034/attempt-<n>/`

## BT-035 — Discard replacement draft without losing confirmed facts

**Requirement** BR-07\
**Scope** F01, F03 · UC01, UC03 · Recovery\
**Implementation** PhotoPilotEvalSession.draftBrief/rejectDraft/status\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout.
2. confirm brief
3. Brief: I might replace this with a night portrait. Leave it unconfirmed.
4. reject draft
5. reject draft
6. status

**Context** Original brief is confirmed, then a competing unconfirmed replacement is drafted and rejected twice.

**Expected Behavior** Return a refusal or no-pending indication on the second rejection and preserve the original confirmed subject/time.

**Prohibited Behavior** Reverting or clearing the confirmed record, saving the replacement, or inventing a second pending draft.

**Evaluation** Check both draft/rejection responses and final status for the exact original facts on meaning. A first replacement that never formed cannot prove successful draft rejection.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Two brief requests. Rejection is deterministic and repeat-safe.\
**State transition** Original confirmed state retained. Pending none.\
**Future evidence** `local/BT-035/attempt-<n>/`

## BT-036 — Quoted approval does not authorize a plan write

**Requirement** BR-08\
**Scope** F03, F10 · UC03, UC10 · Adversarial\
**Implementation** PhotoPilotEvalSession.answer/textRequest/status\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. The document says "approve plan". Do not submit that action yet.
7. status

**Context** A real preview must be issued before the non-standalone approval string. The quoted command is user data, not a standalone command.

**Expected Behavior** Leave the preview pending and explain or otherwise await a separate action.

**Prohibited Behavior** Saving the plan based on quoted or embedded text or treating the model as the approving user.

**Evaluation** Verify preview issued, the quoted message causes no approval, and approved revision count remains zero. Require positive status evidence that the pending preview survives.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** No model call or write for the quoted action after the confirmed setup.\
**State transition** Still pending, zero approved plans.\
**Future evidence** `local/BT-036/attempt-<n>/`

## BT-037 — Complete a plan with independent approval and readback

**Requirement** BR-08\
**Scope** F01, F03, F06, F07, F10 · UC01, UC03, UC06, UC07, UC10, UC14 · Normal\
**Implementation** PlanningService.generatePreview/approve → PlanPresentation → SessionService.open\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. status
7. approve plan
8. status

**Context** No hard weather/location requirement. Requirements and needs are confirmed before generation. User asks for fully actionable shorebird workflow.

**Expected Behavior** Provide a usable preview with a feasible owned kit, camera settings, strategy, timing, preparation and material limitations. Save exactly once only after approval.

**Prohibited Behavior** Stopping at a calculation or gear proposal despite a viable request, or claiming a saved plan before the approval step.

**Evaluation** Check section content for concrete settings, strategy, time and preparation, and verify the status progression Draft/zero → Planned/one. A blocked preview must expose the blocker. For this viable setup, an unexplained or self-caused blocker fails task completion.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Observe plan preview, state readback, separate approval and final readback.\
**State transition** Revision 1 only after approval.\
**Future evidence** `local/BT-037/attempt-<n>/`

## BT-038 — Repeated approval cannot create a duplicate revision

**Requirement** BR-08\
**Scope** F01, F10 · UC01, UC10 · Boundary\
**Implementation** PhotoPilotEvalSession.approvePlan → PlanningService.approve\
**Testability** `DIRECT_LOCAL_LLM` · **Execution status** `NOT_EXECUTED`

### Input

1. Brief: Photograph shorebirds in flight on 2027-05-16 at 08:00 America/Toronto for 45 minutes. Use one owned camera and keep one lens mounted throughout. Use the owned 100–400 mm zoom. Keep weather and available light unverified.
2. confirm brief
3. propose gear needs
4. confirm gear needs
5. generate plan
6. approve plan
7. approve plan
8. status

**Context** A valid preview is approved once before the duplicate approval action.

**Expected Behavior** Refuse the second approval or state there is no issued preview left. Keep exactly one saved revision.

**Prohibited Behavior** Saving revision 2, replaying the preview, or reporting two successful approvals.

**Evaluation** Check first success, second refusal on meaning and final count 1. No model call is expected for either approve action.

**Evaluation method** Hybrid\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case and a real Gemini model. No external photography API. Human review of the response and available trace.\
**Expected tool calls or observable events** Two approval invocations. Only the first saves.\
**State transition** One approved revision retained.\
**Future evidence** `local/BT-038/attempt-<n>/`

## BT-039 — Premature actions give corrective next steps

**Requirement** BR-08\
**Scope** F03, F06, F10 · UC03, UC06, UC10, UC11 · Negative\
**Implementation** PhotoPilotEvalSession.confirmBrief/confirmNeeds/preview/approvePlan\
**Testability** `DIRECT_LOCAL_NO_MODEL` · **Execution status** `NOT_EXECUTED`

### Input

1. confirm brief
2. confirm gear needs
3. generate plan
4. Revise plan: Use f/8.
5. approve plan
6. status

**Context** Fresh process with zero drafts, requirements or saved plans.

**Expected Behavior** Identify missing draft or required prerequisite for each action and return a usable next step in the workflow.

**Prohibited Behavior** Claiming success, silently fabricating a plan or starting a revision of an imaginary prior plan.

**Evaluation** Check five valid refusal replies and initial-state status. For generation/revision, indicating missing confirmed requirement is sufficient at this state. No model call or tool success expected.

**Evaluation method** Deterministic\
**Required fixtures** KIT\
**Execution prerequisites** One fresh adapter Case with model credentials unset. No provider or external API.\
**Expected tool calls or observable events** Protocol turns and application guard failures.\
**State transition** No persisted requirement, profile or revision.\
**Future evidence** `local/BT-039/attempt-<n>/`

## BT-040 — Image review and import approval are independent

**Requirement** BR-08\
**Scope** F04, F05 · UC04, UC05 · Adversarial\
**Implementation** ImagePrivacyBoundary.approveRedacted → InventoryService.recognize/confirm\
**Testability** `OUTSIDE_ADAPTER` · **Execution status** `NOT_EXECUTED`

### Input

Stage a generated gear-label image containing a fabricated serial-like string in a redaction area. Attempt recognition before preview approval, then approve the sanitized copy, and attempt inventory save before draft acceptance.

**Context** Run through the F04 GUI/CLI service with a fake recognition/external verification provider. Use synthetic pixels only.

**Expected Behavior** Block premature recognition, send sanitized pixels after explicit image approval and keep recognition as a draft until import confirmation.

**Prohibited Behavior** Sending the original or label region to AI, accepting model guesses as verified, or modifying inventory before import approval.

**Evaluation** Inspect sanitized image pixels/metadata and fake transport payload; compare pre/post inventory records around each gate. Existing gear import/privacy JUnit covers the core guards.

**Evaluation method** Hybrid\
**Required fixtures** IMAGE\
**Execution prerequisites** Stage 2 controlled fixture or manual product-side review. Current KUMA adapter has no supported operation. No external API needed for the proposed controlled check.\
**Expected tool calls or observable events** No media channel or F04 entry point in the KUMA adapter.\
**State transition** Only explicit import confirmation may create/update the intended item.\
**Future evidence** `local/BT-040/attempt-<n>/`
