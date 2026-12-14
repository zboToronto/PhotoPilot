# Stage 3 design changes

[Feature and method map](Traceability.md) · [Failure evidence](Defects.md) · [Current agent profile](../course-demo/requirement.md) · [Stage 2 diagrams](../../Stage2/submission/uml/)

The [Stage 1 design](../../Stage1/Stage1PPP.pdf) specifies a shared Facade, Strategy for ranking, provider Adapters, Command for plan edits and State for the session lifecycle. The [Stage 2 report](../../Stage2/submission/report/stage2-report.pdf) documents the implementation, including profile isolation and approval checks. These supplemental diagrams describe the changes since those submissions. The earlier diagrams keep their original meaning.

## Evaluation entry point

```mermaid
classDiagram
    class JavaSession {
        ask(payload, settings)
    }
    class PhotoPilotEvalMain {
        run(input, output, settings)
        decode(line)
    }
    class PhotoPilotEvalSession {
        sessionId
        pendingBrief
        pendingNeeds
        issuedPreview
        answer(input)
        status()
    }
    class PlanningService {
        confirm()
        usableProfile()
        generatePreview()
        revisePreview()
        approve()
    }
    JavaSession --> PhotoPilotEvalMain : JSON Lines
    PhotoPilotEvalMain *-- PhotoPilotEvalSession : one per process
    PhotoPilotEvalMain *-- ApplicationBootstrap
    PhotoPilotEvalMain *-- EvalTelemetry
    ApplicationBootstrap --> PhotoPilotFacade
    PhotoPilotEvalSession --> PhotoPilotFacade
    PhotoPilotFacade --> PlanningService
    PlanningService --> RequirementService
    PlanningService --> PhotoPilotAgent
    PlanningService --> PlanAssembly
    PlanningService --> PlanValidator
    PlanningService --> PlanCalculationRequest
    PlanningService --> SessionRepository
    PlanValidator --> PlanLightClaims
    PhotoPilotAgent --> ToolRegistry
    ToolRegistry --> CalculationTool
    PhotoPilotAgent --> GeminiAdapter : model port
    EvalTelemetry ..|> ExecutionObserver
```

- **B2.** Maven profile `kuma-eval` adds a [Java main](../../Stage2/src/kuma/java/com/photopilot/evaluation/PhotoPilotEvalMain.java), [stateful adapter](../../Stage2/src/kuma/java/com/photopilot/evaluation/PhotoPilotEvalSession.java) and [telemetry observer](../../Stage2/src/kuma/java/com/photopilot/evaluation/EvalTelemetry.java). The [course runner](../course-demo/evaluate.py) launches one [Java process](../course-demo/java_session.py) for a Case. It creates a fresh directory for data and configuration, one session dated 2027-05-16, and one synthetic body and zoom. All Inputs in the Case reach this instance. Cleanup runs on normal EOF or a handled exception. A forced process kill can interrupt cleanup.
- **D and F.** The adapter distinguishes plain initial briefs, requests with explicit prefixes and standalone actions. A recognized standalone command followed by a quoted multiline payload returns help. An explicit desktop parse can still produce an editable draft containing quoted gear. No quoted reference establishes ownership. A new request retires superseded dependent previews before invoking the provider, so an error cannot authorize an older proposal by accident.
- **Wire contract.** Each complete UTF-8 line has a nonblank string `id` of up to 256 Java characters, string `input` and flat string dictionary `otlp`. The input bound is 65,536 Java characters before LF. The reply contains the matching `id`, a string `output` and boolean `telemetry_export_ok`. Invalid UTF-8, incomplete lines, duplicate fields, extra fields and malformed shapes stop the stream with a diagnostic on stderr. No substitute ID is generated. [Process checks](tools/verify_jar.py) exercise the packaged main class.
- **Observability.** The Java ID is a transport sequence. The SDK binds its own run, Case and Input IDs to each step's receiver. Java exports through a bounded HTTP/protobuf loopback endpoint using that turn's settings. It ends the root span, forces a flush and checks actual export results. Missing settings, refusal and timeout cannot establish successful delivery. Only executed tools have execution spans. A rejected proposal can still be present in the conversation. Partial or absent observations stay missing. Compare [receiver tests](../../Stage2/src/kuma/test/com/photopilot/evaluation/EvalTelemetryTest.java) with [SDK session checks](tools/offline_runner.py).

## Clarification and profile review

This state view shows the pending work that controls approval. The persisted session can retain earlier confirmed records while a new draft is under review.

```mermaid
stateDiagram-v2
    [*] --> BriefDraft : Parse succeeds
    BriefDraft --> ReviewNeeded : Failure, no change or conflict
    ReviewNeeded --> ReviewNeeded : Confirmation refused
    ReviewNeeded --> BriefDraft : Successful retry or reviewed correction
    BriefDraft --> Confirmed : Confirm brief
    Confirmed --> NeedsDraft : First proposal
    NeedsDraft --> Current : Confirm gear needs
    Current --> Stale : Confirm a material change
    Stale --> Replacement : Propose new needs
    Current --> Replacement : Propose replacement
    Replacement --> Replacement : Ordinary confirmation refused
    Replacement --> Current : Replace gear needs
    Replacement --> Stored : Reject draft
    Stored --> Stale : Prior review unusable
    Stored --> Current : Prior review still valid
    Current --> Preview : Generate or revise
    Preview --> Current : Reject or discard
    Preview --> Approved : Explicit approval and validation
    Approved --> Preview : Request a change
```

**SD01 / F03.** [RequirementService](../../Stage2/src/main/java/com/photopilot/service/RequirementService.java) merges supplied fields, preserves earlier constraints and distinguishes optional questions from unresolved conflicts. After a model failure it marks only the retained unconfirmed draft as pending. [ShootRequirement](../../Stage2/src/main/java/com/photopilot/model/ShootRequirement.java) refuses its confirmation. An unchanged answer such as 180 minutes for three hours does not count as new information. The [GUI](../../Stage2/src/main/java/com/photopilot/ui/gui/RequirementPane.java) and [CLI](../../Stage2/src/main/java/com/photopilot/ui/cli/RequirementCommands.java) preserve a path to reviewed manual correction. Evaluation exposes retry, rejection and separate readback of pending and confirmed fields.

**SD02–03 / F06–07.** Reconfirming material subject, goal, location, duration or equipment constraints can invalidate a review even when camera count and weight still fit. [PhotographySession](../../Stage2/src/main/java/com/photopilot/model/PhotographySession.java) retains the previous profile. A stale marker survives reload. Older records without the optional marker still undergo ordinary consistency checks. They cannot reveal unrecorded past intent. Scheduling-only edits remain subject to timing and environment checks. A stale review blocks matching, using a selection and planning. It does not suppress timing guidance. The first proposal requires `confirm gear needs`. A replacement requires `replace gear needs`. Discard keeps the prior stored state.

## Generation and revision

```mermaid
sequenceDiagram
    participant U as User via adapter
    participant P as PlanningService
    participant A as PhotoPilotAgent
    participant G as PlanCalculationRequest
    participant T as CalculationTool
    participant V as PlanValidator
    participant S as Session repository
    U->>P: Generate or request a revision
    P->>S: Load confirmed inputs and latest plan
    P->>A: Send bounded evidence and calculation intent
    loop Model requests an operation
        A->>G: Check operation, arguments, units and intent
        alt Authorized calculation
            A->>T: Execute through registry
            T-->>A: Typed result or error
        else Refused
            G-->>A: Explain rejection without dispatch
        end
    end
    A-->>P: Structured proposal and exchanges
    P->>V: Check assembled plan or proposed change
    P-->>U: Preview with blockers or questions
    U->>P: Approve the issued preview
    P->>S: Reload current state
    P->>V: Revalidate current evidence and change
    alt Eligible and unchanged
        P->>S: Append reviewed copy and save atomically
        P-->>U: Confirm saved revision
    else Blocked or stale
        P-->>U: Explain refusal and keep saved history
    end
```

**SD04 / F08–10.** Both paths use [PlanCalculationRequest](../../Stage2/src/main/java/com/photopilot/service/PlanCalculationRequest.java) before registry dispatch. A revision can change operations. An unresolved custom circle of confusion carries forward unless clarified. The guard checks a bounded set of explicit settings in canonical units, including EV inputs, ND strength, distances, motion, pixel width and sensor dimensions. Only a successful exchange on the current turn satisfies a recognized new operation. A saved calculation or an application-generated baseline value cannot substitute for it. One result per requested operation does not establish both alternatives of an A/B comparison.

[PlanAssembly](../../Stage2/src/main/java/com/photopilot/service/PlanAssembly.java) creates the candidate. [PlanValidator](../../Stage2/src/main/java/com/photopilot/validation/PlanValidator.java) checks declared windows and reproduced calculations. [PlanLightClaims](../../Stage2/src/main/java/com/photopilot/validation/PlanLightClaims.java) also checks generated prose and window conditions. A schedule-wide statement needs applicable evidence for every window. Solar times can establish daylight, while clear skies and direct sunlight remain uncertain. Conditional advice and the daylight camera preset are allowed. Literal EV100 claims are checked against retained results at the displayed precision. The exact echoed revision request is excluded from generated prose. These checks recognize selected wording and units. They cannot prove general natural-language consistency.

[PlanningService.approve](../../Stage2/src/main/java/com/photopilot/service/PlanningService.java) requires the original object, unchanged content and an eligible issued report for this session. It reloads current state, validates the expected revision, checks constraints and revalidates evidence. A confirmed change appends a reviewed copy. First approval can move a Draft session to Planned. Repeated or stale approval cannot append another copy. The previous approved plan stays in history.

**SD05 / F11.** [HistoryRetriever](../../Stage2/src/main/java/com/photopilot/agent/HistoryRetriever.java) excludes the current session and requires meaningful subject overlap before offering bounded prior records from the same profile. It separates earlier advice from EXIF facts. [ReviewClaims](../../Stage2/src/main/java/com/photopilot/service/ReviewClaims.java) checks numerical claims against their relevant metric. Token overlap is a heuristic. No evaluation command imports photographs or requests F11 analysis.

**SD02 / F04.** [EquipmentCatalogAdapter](../../Stage2/src/main/java/com/photopilot/integration/EquipmentCatalogAdapter.java) preserves original retrieval age, rejects malformed catalogue responses before caching and retains an upstream failure when the other search has no results. Neither lookup nor recognition can bypass the two image and inventory approvals.