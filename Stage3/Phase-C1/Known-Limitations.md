# Coverage and integration limitations

## Coverage by feature

| Surface | Planned coverage | Remaining boundary |
| --- | --- | --- |
| F01 Sessions and history | Case-local readback, repeated actions, approval readback and fresh-process comparison. Existing session and repository tests. | General history search, multi-profile isolation and long-term restart persistence need product-side tests. |
| F02 Activity discovery | BT-025 covers irrelevant retrieved evidence with a specified synthetic scenario. Deterministic feasibility, guided UI and handoff tests are referenced. | No adapter operation. A future Stage 2 controlled discovery seam should accept bounded provider fixtures and capture model-bound evidence and saved/dismissed actions. |
| F03 Requirements | Meaningful local planned coverage of parsing, missing and conflicting data, confirmation, clarification, discard and provider failure. | The headless workflow lacks the desktop manual editor and general conversation turns. |
| F04 Gear recognition/import | BT-040 covers image and draft approval separately in a product-side privacy fixture. | No KUMA photo input or import action. A future synthetic-media adapter plus an authorized transport recorder would be required. |
| F05 Inventory | Direct behavior is deterministic CRUD. Local agent scenarios test ownership of the fixed seed. | Inventory CRUD, deletion warnings and recovery remain covered by JUnit/product checks. |
| F06 Capability needs | Planned confirmation, conflicting constraints and use of a stale reviewed profile. | No manual editing, clarification or explicit replacement command. Independent capability-policy coverage remains with Stage 2 tests. |
| F07 Matching/UC14 | Planned owned match, shortage, partial candidate and controlled fallback. | Alternative mounts and loadout selection need Stage 2 fixture tests. Candidates are limited to one seed and portability ranking. |
| F08 Calculators | Six notable formula and operation-selection oracles across focus, hyperfocal, FOV, ND and motion. Negative argument and edge coverage. | Adapter reach is through F10. Direct calculator UI and auxiliary storage/battery operations rely on deterministic tests. Trace required for tool-execution credit. |
| F09 Environment | Planned no-evidence handling via F10. BT-010 uses fixed-clock Stage 2 weather and sun data. | No location lookup, real weather/sun request or environment fixture injection in KUMA. Future adapter operation or a product-level provider fixture could cover the missing path. |
| F10 Planning | Planned preview/approval/revision, requirement timing, ownership, duplicates and failed prerequisites. | Evidence of disk-level writes, restart and nondefault inventory scope requires Stage 2 checks. Long or alternate desktop workflows are absent. |
| F11 Post-shoot review | BT-034 covers EXIF-history grounding using synthetic shutter facts and existing test seams. UC12 math uses deterministic JUnit. | No completed-shoot operation, media channel or history injection. Future controlled adapter could stage synthetic EXIF and expose draft/save operations. |
| Home Mini AI | Existing controlled-model and profile-isolation tests. Stage 2 extension without a Stage 1 use case. | Different conversation/context path. The KUMA text entry does not route to Home Mini AI. A future dedicated entry point could reuse its conversation object and test-scoped profile. |

Every BR has five mapped cases, with strong planned reach on the supported F03/F07/F10 core. F04, F11 and F02 examples specify product-side checks. Environmental freshness and mount combinations require direct Stage 2 fixtures. The traceability matrix marks these routes and retains test references for every Stage 1 use case.

## Observability

`EvalTelemetry` can retain typed results and model messages when the current Input has a working OTLP lease. Export can be missing, partial or redacted. Validation before the tool observation may leave no executed span. Application-calculated evidence in a preview does not itself identify a model tool invocation. Draft and revision counts come from `status`. The runner does not capture the full ephemeral Java repository as proof of state.

The hosted generator owns Inputs and their ordering. It may omit a prerequisite action, fail to cover some BRs or generate an out-of-scope challenge. Do not use generated Cases to measure authored-suite coverage. Preserve distinct result populations. The course guide documents the Strategy Group coordinate and default difficulty. Local SDK validation cannot verify the availability of the group to the course account.

Actual Model and provider behavior remains for Phase C2. Controlled loops exercise known failure shapes and confirm protocol compatibility. The local SDK cannot independently reproduce hosted Judge outcomes. No real photography API is required by the Phase C2 core, and a hosted Case cannot manufacture access to one.
