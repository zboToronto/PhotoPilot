# PhotoPilot — EECS 3311 Stage 2

PhotoPilot is a photography workflow agent with shared GUI and CLI services for F01–F11. See [feature status and verification limits](../docs/FEATURE_STATUS.md) for evidence by feature.

The [submitted Stage 1 design](../Stage1/Stage1PPP.pdf) and [seven UMLet diagrams](../Stage1) define the original scope. See [verified sources and unresolved gaps](docs/source-verification.md), [feature mapping](docs/feature-mapping.md), [all 87 UML types and 83 relationships](docs/class-inventory.md), [additional decisions](docs/additional-decisions.md), and [actual verification results](docs/verification.md).

The [Stage 2 submission index](submission/README.md) links the implementation report in PDF and Word, all nine updated UML diagrams in PNG and UXF, and the remaining demonstration-index requirement.

## Stage 3 evaluation build

The [clean-clone guide](../Stage3/README.md) covers the full test suites, JAR verification and deployment. The opt-in `kuma-eval` Maven profile adds [headless production code](src/kuma/java/com/photopilot/evaluation) and [evaluation tests](src/kuma/test/com/photopilot/evaluation). The ordinary GUI and CLI keep their existing launchers.

From here, run `.\mvnw.cmd -B -Pkuma-eval clean package` on Windows or `sh ./mvnw -B -Pkuma-eval clean package` in Bash. Full tests need a working display. The attached package is `target/photopilot-0.1.0-SNAPSHOT-eval.jar`. The [current profile](../Stage3/course-demo/requirement.md) documents the supported English text actions and fresh synthetic kit.

After a failed or unchanged clarification, review the retained draft and correct or discard it before confirming. Changes to the gear requirements can invalidate a saved profile. Review its replacement before matching or planning. The same planning service gates generated and revised calculations, unsupported light claims and approval. See the [technical changes](../Stage3/Phase-F/Architecture.md).

## Prerequisites and setup

For a new checkout:

```sh
git clone --branch main https://github.com/zboToronto/PhotoPilot.git
cd PhotoPilot/Stage2
```

In an existing checkout, open its `Stage2` directory. Older references to sibling course working files describe the original development environment. Maven builds use the checked-in sources.

- JDK **21 LTS**, with `JAVA_HOME` pointing to the JDK directory. JavaFX dependencies are resolved by Maven; no separate JavaFX SDK is needed.
- Internet access to Maven Central for the first build. Maven Wrapper 3.3.2 downloads pinned Maven 3.9.9. A system Maven 3.9.x installation is optional.
- A graphical desktop is required for the GUI. The CLI does not require a desktop or initialize JavaFX.
- Run every command below **from this `Stage2` directory**. No API credentials or user-data files are required for startup.

Set JAVA_HOME for the current shell if needed, using your own JDK path. Nothing in the source contains a machine-specific JDK path. The optional `.tools/jdk21/` copy is local verification tooling, not an application dependency to distribute.

Windows PowerShell:

```powershell
$env:JAVA_HOME = 'C:\path\to\your\jdk-21'
.\mvnw.cmd -version
.\mvnw.cmd clean compile
.\mvnw.cmd test
.\mvnw.cmd javafx:run
.\mvnw.cmd exec:java '-Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI'
```

macOS / Linux, using a JDK built for the machine's architecture:

```sh
export JAVA_HOME=/path/to/your/jdk-21
sh ./mvnw -version
sh ./mvnw clean compile
sh ./mvnw test
sh ./mvnw javafx:run
sh ./mvnw exec:java -Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI
```

The Unix wrapper is executable in Git. Invoking it through `sh` also works after an archive extraction that drops executable permission. Use Maven 3.9.x if you provide your own Maven installation.

The source tree is shared across platforms. OpenJFX resolves platform-specific native dependencies via its Maven metadata; there is no hardcoded Windows classifier. macOS Intel/Apple Silicon and Linux are not runtime-tested in this Windows session.

Wrapper distribution cache defaults to `.mvn/user-home`, and dependency cache to `.mvn/repository`. An explicit `MAVEN_USER_HOME` overrides the distribution-cache location. These caches, `.tools`, `target`, and future `data` are ignored. No global tools or repository settings need to be installed or changed.

## Try the bootstrap

The JavaFX GUI opens Splash → Choose a workspace → Home Dashboard before any feature. The full-window chooser shows users as workspace cards with the selected user centred; Left/Right changes the user and Enter continues. User management lives on the in-app **User Settings** page: Add User, Refresh list, Rename, Change Avatar, Restore Default Avatar and confirmed Delete. The top right shows the current user's avatar and name (display only); switch users with the **Switch** button beside each other user in User Settings, which keeps the existing unsaved-input confirmation. Home shows the Mini AI prompt, a **Continue** card that resumes the current session at its recommended page, an **After the shoot** card and a line counting the other sessions ([Home dashboard](docs/home-dashboard.md)); Home remains available in the sidebar. See [the user workspace implementation and verification](docs/user-workspace.md). The GUI uses translucent, backdrop-blurred surfaces over an abstract wave background in one of five theme colours or a custom hue (generated as a soft pastel palette), Light/Dark/Follow System and an adjustable transparency, chosen under Application Settings > Appearance and saved automatically in `preferences.json` ([appearance](docs/appearance.md)), with a session-centric sidebar and a selected-feature description: **General** (Home, Photography Sessions, Discover Inspiration), **Active session** (the current session's phase, progress and next step, then its seven milestones from Shooting Requirements to Post-Shoot Review) and the collapsible **Equipment management**, **Photography tools** and **Settings** sections ([session workflow](docs/session-workflow.md)). Session pages follow the window's current session. The GUI shows feature names only: F01–F11 identifiers and implementation-status labels stay in the CLI, documentation and tests, and an availability notice with a **Check status** action appears only if a feature is not available. Every F01–F11 entry opens its working feature page (F06 shows the shoot capability needs and the inventory capability report); Shooting Completion and Gear Capability Report open parts of existing pages. Camera Shutter Count has its own page under Photography tools. F10 appears under Active session as Photography Plan; F04 remains AI Gear Import (recognition/import, not gear reports). Use Up/Down or Home/End within navigation, Tab to move focus, and Space to activate buttons. The sidebar and content scroll independently in smaller windows (minimum 880 × 600). Standard window controls close the GUI and release application resources. F05 uses Gson 2.11.0 for JSON; the existing JavaFX framework and theme are retained. See [GUI implementation and verification](docs/gui-redesign.md).

### CLI commands

The CLI accepts `help`, `status`, the feature aliases `F01` through `F11`, the command groups below, `exit`/`quit`, and end of input (EOF). Every group has its own `<command> help` with arguments. `help` prints the overview, generated from the same alias catalog (`ui.cli.CliCommandCatalog`) that the dispatcher expands, so it always states what an alias runs (Stage2OptRe1 PP-02):

| Alias | Runs | Command group |
| --- | --- | --- |
| `F01` | `session list` | `session` — create, list/filter, open, progress, edit, transition, confirmed delete |
| `F02` | `discover help` | `discover` — run, again, list, show, select or save into a session (or a new one), dismiss, saved; `discover wizard` (interactive terminals) |
| `F03` | `requirement help` | `requirement` — parse, manual, clarify, set, draft, confirm, cancel, show |
| `F04` | `import help` | `import` — load, crop/redact, preview, approve --confirm, select, set, verify, confirm, cancel |
| `F05` | `gear list` | `gear` — list/filter, add, edit, remove `[--confirm]` |
| `F06` | `needs help` + `capability` | `needs` — capability needs; `capability` — inventory capability report |
| `F07` | `match help` | `match` — show, profile/need (aliases of the F06 needs commands), run, details, select, confirm, cancel |
| `F08` | `calc help` | `calc` — exposure, nd, dof, hyperfocal, fov, motion |
| `F09` | `env help` | `env` — place lookup, assess (optional `zone=<IANA zone>`), again, record |
| `F10` | `plan help` | `plan` — show, generate, preview/compare, approve/reject, revise, list, open |
| `F11` | `review help` | `review` — show, analyze, stats, compare, generate, draft, save/discard, list, open |

Use `shutter help` for the standalone shutter checker and supported-model search.

Also `profile` (local profiles), `lang` (show or save the language) and `ai-test` (the diagnostic [Gemini connection smoke test](#gemini-connection-smoke-test-ai-test), not a feature). Options before the commands: `--lang en|zh-CN` (this run only, not saved) and `--profile <UUID>` (this process only). Several commands can be passed as separate quoted arguments. Exit status: `0` when every command succeeded, `2` when a command was unknown, refused or failed; a failed command never ends interactive input, a failed `profile` command stops a batch or redirected input, and `exit`, `quit` or EOF closes the CLI. Unknown commands print `Unknown command. Type help.`

Noninteractive CLI example:

```powershell
.\mvnw.cmd exec:java '-Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI' '-Dexec.args=help status F01 F11 exit'
```

GUI startup smoke mode (opens and closes a real window):

```powershell
.\mvnw.cmd javafx:run '-Djavafx.args=--smoke-test'
```

A successful run prints `GUI_SMOKE_OK` after the splash, user chooser, real backend selection, Home landing and navigation through all 11 feature entries and the Shooting Completion, Gear Capability Report and Camera Shutter Count entries, checking status feedback and retained selection, including after requesting the minimum window size. It then closes. This is a graphical control check, not proof of implemented business features or comprehensive visual testing.

The original six JUnit tests check bootstrap wiring identity, honest not-implemented results, CLI handling, configurable strategy and duplicate tool registration, plus complete GUI feature mapping and fail-closed status interpretation. They are not Stage 3 deterministic/KUMA coverage. `python tools/verify_sources.py` optionally checks all 87 UML types, 267 fields and 184 declared operations, source hashes and basic unwanted-output patterns; it requires Python 3 and the original local documents under `../../Project/` in the EECS3311 workspace. Paths recorded in the source-hash manifest resolve against EECS3311, outside the repository. Maven builds do not require Python or those documents. Do not rerun `scaffold_from_uml.py` over this project: it is one-time generation evidence and intentionally refuses to overwrite files.

## Language settings (English / 简体中文)

English (`en`) is the fresh-user default and fallback. Open **Application Settings / 应用设置** in the GUI and select **English** or **简体中文**; labels, validation and displayed calculation results update immediately while preserving unsaved inputs and selection. The preference is saved at `${user.home}/.photopilot/preferences.json`, shared with the CLI. Set the actual environment variable `PHOTOPILOT_CONFIG_DIR` to override that directory. If JSON is absent, existing settings.properties is read without modification; the first save writes JSON and retains the original properties file. Choosing a language saves it automatically with no confirmation message; a save failure retains the session language and shows an error, and the next choice retries.

In the CLI, `lang` shows the current language; `lang zh-CN` / `lang en` saves a preference. `--lang zh-CN` (or `--lang=en`) overrides only the current invocation. Existing command identifiers/options and structured tool data stay unchanged. UTF-8 terminal input/output is used.

```powershell
./mvnw.cmd exec:java '-Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI' '-Dexec.args=--lang zh-CN help "calc nd shutter=1/125 ndStops=10" exit'
./mvnw.cmd test '-Dtest=LocalizationTest,LocalizedCliTest,TranslationResourcesTest,AgentLanguageTest,LocalizationGuiTest'
```

The GUI tests need a desktop. Use the same list without `LocalizationGuiTest` for a headless localization check; that does not verify GUI acceptance. The full suite has **165 passing tests** (2026-10-31); GUI smoke and JAR packaging also passed. [Final storage integration evidence](docs/data-storage.md) records current verification; [F01 evidence](docs/f01-sessions.md) records its earlier 95-test snapshot; localization evidence below describes its earlier 71-test snapshot. See [localization architecture, resource coverage, extension instructions and verification limits](docs/localization.md) and [updated implementation UML](docs/localization-architecture.md).

Translations are UTF-8 `src/main/resources/i18n/messages{,_en,_zh_CN}.properties`. Stable semantic keys use MessageFormat parameters. Missing Chinese entries fall back to English; unknown keys show `[!key!]` with deduplicated diagnostics. Test checks detect missing/duplicate keys, invalid patterns and placeholder mismatches.

The selected response language is wired into the existing LLM port as a request-scoped default, with explicit user language requests taking precedence. `GeminiAdapter.complete` serializes this instruction as part of Gemini `systemInstruction`; F03 requirement parsing and the diagnostic CLI `ai-test` are its only callers, and F03 clarification questions follow the selected language. Tests establish policy propagation/context preservation through a model test double, not live AI behavior. Localization is an additional usability capability, not an additional substantial business feature.

## F01 sessions and history

Open **General > Photography Sessions** or use `session help` in the CLI. Create with title/date and optional manual location or notes/goals. The table shows each session's Progress and Next step; **Resume** (**View review** for a reviewed session) opens its recommended page, and **View details** opens the editor; **Active session > Shooting Completion** opens the current session's editor at its lifecycle action. Search/filter by text, date and state. Delete requires confirmation; drafts survive navigation, language switching and save errors. Both interfaces persist to the same data root and protect against stale overwrites. Lifecycle events retain the Stage1 F10/F11 approval/review prerequisites. `session open|view|restore|create|edit|transition` also print the session's workflow progress and next step, and `session progress <id>` lists all seven milestones (`session list` keeps its existing per-session lines).

```text
session create title="Evening portrait" date=2026-11-01 location="Park" notes="Soft light"
session list status=DRAFT
session open <generated-id>
session progress <generated-id>      (the seven milestones with status and reason)
session edit <generated-id> notes="Bring reflector"
session delete <generated-id> --confirm
```

[F01 schema, usage, classes, design diagrams, 95-test verification and limitations](docs/f01-sessions.md).

## F02 Find Something to Shoot (UC02)

Open **General > Discover Inspiration** (or **Advanced inspiration** under a Home Mini AI answer). No session is needed. The page is a three-step guided flow (**Location & Time**, **Photography Preferences**, **Discover & Review**). Step 1: a place (a name or region is enough; **Find location** or typed coordinates under Advanced enable distance, sun and weather checks; device location only after explicit consent), the date and the period you can shoot (overnight allowed), an optional longest activity, and the maximum **straight-line** travel distance. Step 2: interest categories and your own interests, subjects to avoid, portability and other restrictions, your F05 gear (read-only) and whether saved plans are used as a hint. **Discover Photography Ideas** asks Gemini for candidate activities; each one is checked deterministically (time, straight-line distance to the place lookup match, owned-gear capabilities via F07, light/weather evidence via F09, avoided subjects, event dependence) and shown as *feasible*, *unverified* (open points listed) or *not suitable*, ranked without invented scores. **Continue in Requirements** opens an unconfirmed F03 draft (F03 confirms), **Save idea** stores it in a Draft/Planned session (or a new draft session), **Dismiss** removes it from the results. Road distance, travel time, opening hours and events are never verified or invented; a Gemini failure yields no ideas. CLI:

```text
discover place Toronto
discover run place=1 date=2026-11-06 from=13:00 until=17:00 distance=40 interests="landscape; aviation; architecture" avoid=portraits
discover save 1 new
discover select 2 <session-id>        (then requirement draft / requirement confirm)
discover dismiss 3
discover again distance=10
```

In an interactive terminal, `discover wizard` (optional `width=<columns>`) asks for the same inputs in three steps (Location & Time, Photography Preferences, Discover & Review) and offers numbered actions on the results; scripts, pipes and batch arguments are never prompted and keep using the commands above.

[Workflow, checks, ranking, design changes, demo script and limits](docs/f02-discovery.md).

## F03 requirement parsing (Gemini)

Open **Active session > Shooting Requirements** (it opens on the current session; another Draft or Planned session can be chosen), describe the shoot and select **Analyze with Gemini** (or **Enter manually**). Review and edit the extracted fields, answer any clarification questions, then **Confirm and save**. Nothing is stored until confirmation; Cancel discards the draft. If Gemini fails, the request text stays in place and manual entry still works. The CLI offers the same workflow over the same services:

```text
requirement parse <session-id> I want to photograph aircraft at an airshow around sunset for three hours, two bodies, no lens changes.
requirement set location="Lakeshore airfield" date=2026-11-14
requirement clarify It is on November 14 at the lakeshore airfield
requirement confirm
requirement show <session-id>
```

`requirement manual <session-id>` starts manual entry (reusing a request kept after an AI failure) and `requirement cancel` discards the draft. Requires `LLM_API_KEY` (see configuration below). [Workflow, classes, schema, verification and limits](docs/f03-requirements.md).

## F04 AI gear recognition and import (UC04)

Open **Equipment management > AI Gear Import**, or select **Import from image (AI)** in Gear Inventory. Choose the image type (equipment photo, product label or purchase screenshot) and a PNG/JPEG file, then **Load image**: the file is validated by content, size and dimensions and decoded on this computer only. Drag on the preview to black out personal information or to crop to the product, then **Create sanitized copy**: redacted pixels are replaced, the copy is downscaled to at most 2048 px and re-encoded as PNG without the original metadata, and the copy itself is shown. Tick the approval box and **Approve and recognize with Gemini**: only that copy is sent. Gemini proposes candidate models from visible markings only; PhotoPilot then retrieves specifications from Wikipedia (revision-pinned infobox data) and the Lensfun open database. Each field shows its value and status (*Externally verified (source)*, *Read by AI from the image*, *Entered by you*, *Unknown or conflicting*), with conflicts, sources and retrieval times. Choose the correct candidate, correct fields, decide about possible duplicates (add separately or increase an existing item's quantity), explicitly accept any unverified required values, and **Confirm import**. Nothing is saved before that; cancelling or any failure leaves the inventory unchanged and releases the temporary image data; your original file is never modified. CLI:

```text
import load "C:\path\order.png" --kind=screenshot
import redact 10 10 600 80            (x y width height in original pixels; also: crop, undo, regions)
import preview                        (writes the sanitized copy and prints its path for review)
import approve --confirm
import select 2 | import set mount="Sony E" quantity=2 | import verify
import confirm [--accept-unverified] [--add-separate | --increase=<UUID>]
import cancel
```

`F04` prints the command help. [Workflow, privacy, sources, design changes, verification, demo script and limits](docs/f04-gear-import.md).

## F05 gear inventory

Open **Equipment management > Gear Inventory** in the GUI, or enter `gear help` in the CLI. Both use `PhotoPilotFacade.inventory()` and the same service. Manual entries require no Gemini connection. For example, in the interactive CLI:

```text
gear add camera brand="Example Brand" model="Camera One" mount="Example Mount" quantity=1
gear list query="camera" type=camera
gear edit <UUID printed by add> quantity=2
gear remove <UUID printed by add>
```

Data is stored in `<root>/profiles/<selected-uuid>/inventory.json`; root defaults to `${user.home}/.photopilot/data`, overridden by `PHOTOPILOT_DATA_DIR`. GUI and CLI share the persisted default UUID regardless of launch directory and can select another profile for their own process. Use the same absolute root override for custom storage. Use Search / Refresh or reopen F05 to see changes made by the other interface. Duplicate model entries need explicit review; duplicate IDs are rejected by add. The desktop editor also rejects stale edits/removals. Corrupt files are preserved and reported; they are never silently replaced with an empty inventory.

The historical F05 verification contained **36 passing tests** (Windows, JDK 21, 2026-10-26), including real JavaFX controls; the current full-suite count is listed in Language settings above. A graphical desktop is required for the full suite. Headless service/CLI runs may use `-Dtest=BootstrapTest,FeaturePresentationTest,InventoryTest,InventoryCliTest`; this excludes GUI acceptance and must not be reported as full verification. See [F05 evidence and known limits](docs/f05-inventory.md).

## Shutter count checker

Open **Photography tools > Camera Shutter Count** or run `shutter check <photo>` in the CLI to read a Sony or Nikon photo's shutter counter (JPG, JPEG, ARW, NEF, DNG) with the bundled official ExifTool 13.62. Nothing needs to be installed, and the photo is only read. In the card, choose the photo with **Choose photo…** or drag one file from File Explorer onto the import area; both give the same result. The camera is identified from the photo; **Supported models** after the description opens a searchable list of the Sony and Nikon models and what is known about their counters.

```text
shutter models sony alpha 7r
shutter check "D:\Photos\DSC00001.ARW" model=ILCE-7RM5
```

ExifTool starts on the first check and stops with the application. From a JAR it is extracted once to `%LOCALAPPDATA%\PhotoPilot\exiftool`. `PHOTOPILOT_EXIFTOOL_TIMEOUT_SECONDS` (5–300, default 30) sets the per-photo timeout. Counter meanings, the model catalog and its support levels, and the limits are in [the F05 doc](docs/f05-inventory.md#shutter-count-checker-2026-11-09); licences are in [third-party/exiftool/NOTICE.md](third-party/exiftool/NOTICE.md). The real-photo test runs only when `PHOTOPILOT_SHUTTER_SAMPLE`, `PHOTOPILOT_SHUTTER_REFERENCE` and `PHOTOPILOT_SHUTTER_REFERENCE_MODEL` are set. Keep such photos outside the repository.

## F06 capability requirement analysis (UC06)

Open **Active session > Gear Requirements**, choose a Draft or Planned session with confirmed F03 requirements and select **Analyze capability needs with AI**. Gemini receives only the confirmed requirement, the list of supported capabilities and, when an F09 assessment was made in this run, its light/weather summary (no location, coordinates, identifiers or inventory). Its reply is converted deterministically: unsupported, malformed or invalid needs are removed with their reasons, a capability proposed twice with different values is dropped as contradictory, brand/product text is removed, and the confirmed camera count, weight limit and lens-change restriction override the proposal. Review the needs, priorities (1 = most important), trade-off explanations, questions and adjustments; edit, add or remove needs, or send answers to Gemini (**Send answers to Gemini**). Nothing is saved until **Confirm and save profile**, which revalidates against the current requirement and saves atomically. An existing confirmed profile is replaced only through **Replace saved profile** (or by editing it). **Enter capability needs** works without Gemini. The inventory capability report remains below on the same page and is shown on its own under **Equipment management > Gear Capability Report**. CLI:

```text
needs analyze <session-id>
needs set totalWeight maximum=5000 priority=2 mandatory=yes
needs clarify About 400 metres from the flight line
needs confirm            (needs confirm replace when a profile is already saved)
needs show <session-id>
```

## F07 gear matching and compatibility (UC07 + UC14)

Open **Active session > Gear Selection**, choose a Draft or Planned session with confirmed F03 requirements and a confirmed F06 profile (it can also be adjusted here with the same F06 editor and rules; `match profile/need` are aliases of the `needs` commands). F07 uses a profile only while it is still consistent with the current confirmed requirement. Choose **Portability** or **Coverage** and select **Match My Gear**. Every combination of owned gear is checked by deterministic UC14 rules (mount, filter thread, battery type, storage format, quantities). Unknown specifications count as unverified, never compatible. Only verified loadouts are ranked. Gemini may reorder and explain them; if it fails, a clearly labelled deterministic ranking is shown. **Select this loadout** and confirm to save it to the session. The selection is revalidated against current inventory first. The CLI offers the same workflow:

```text
match profile <session-id>
match need focalLength minimum=100 maximum=600 priority=1 mandatory=yes
match need cameraCount minimum=2 maximum=2 priority=2
match profile confirm
match run <session-id> portability
match select 1
match confirm            (match confirm replace to replace an existing selection)
match show <session-id>
```

`match capabilities` lists the supported needs. [Workflow, rules, design changes, verification, demo script and limits](docs/f07-matching.md).

## F09 environment planning (UC09)

Open **Active session > Environment Assessment** (an optional milestone) and choose a Draft or Planned session. Its confirmed F03 subject, goals and date are shown read-only and prefilled; without a confirmed requirement, enter the activity for this assessment only. Enter a location name and select **Find place coordinates** to choose among matching places (a name alone is never used), or type coordinates. Device location is requested only after explicit consent and is unsupported on desktop Java, so manual entry always works. Enter the date, the period you can be on site (local times; an end before the start continues past midnight) and an optional preparation lead time, then **Assess environment**. PhotoPilot retrieves real Open-Meteo weather and sunrise-sunset.org sun times, computes golden/blue-hour estimates, asks Gemini to propose windows from that evidence and shows only windows that pass deterministic checks. Facts, estimates, AI interpretation, rejected proposals and limitations appear in separate cards. Nothing is saved unless you select **Add to session**, which records that this assessment was made (no weather values) for the session's progress ([environment check](docs/session-workflow.md#environment-check-persistence-minimal-backward-compatible)). CLI:

```text
env show <session-id>
env place Billy Bishop Toronto City Airport
env assess <session-id> place=1 date=2026-11-06 from=13:00 until=18:30 lead=30
env again from=15:30 until=21:00
env record <session-id>             (adds the last assessment to the session)
```

[Providers, time-zone rules, validation, design changes, verification, demo script and limits](docs/f09-environment.md).

## F10 shoot planning (UC10, UC11 + UC14)

Prerequisites for a session: confirmed F03 requirements and a confirmed F06 capability profile; a selected F07 loadout and a fresh F09 assessment made in the same application run are used when available. Open **Active session > Photography Plan**, choose the session, review the **Planning inputs** card and select **Generate plan**. Gemini receives only labelled evidence (no identifiers, coordinates, titles or notes) and may call the deterministic F08 calculation tool in a bounded loop; it chooses one of the verified owned loadouts, mounts, settings, strategy, schedule, preparation and shot priorities. `PlanValidator` then re-runs UC14, the confirmed camera-count/lens-change/weight limits, mandatory capability needs, numeric settings against recorded lens data, recomputes every calculation and checks schedule windows against the F09 availability and sun evidence. The preview shows validation, evidence and tool calls; nothing is saved until **Approve and save**, which revalidates and saves atomically (the first approval moves a Draft session to Planned). With a saved plan, enter a **Change request** (for example "Make the setup lighter, but keep the two-camera requirement and avoid lens changes") and **Preview change**: only the affected sections change, fixed constraints are preserved, the comparison card lists changed and unchanged decisions, and the saved plan is untouched until you approve. CLI:

```text
plan show <session-id>
plan generate <session-id>
plan approve                     (or plan reject)
plan revise <session-id> "Make the setup lighter, but keep the two-camera requirement and avoid lens changes."
plan compare
plan approve
plan list <session-id>
plan open <session-id> [revision]
```

[Workflow, agent/tool safety, validation rules, design changes, verification, demo script and limits](docs/f10-planning.md).

## F11 post-shoot analysis and review (UC12, UC13)

Prerequisites: a session whose F10 plan was approved and which was then marked **Completed** in Photography Sessions (F01; **Active session > Shooting Completion** opens that action). Open **Active session > Post-Shoot Review**, choose the session, add JPEG photos, ExifTool JSON exports (`exiftool -json`, with or without `-n`) or a folder (its own JPEG/JSON files), and select **Analyze metadata**. Files are read locally with metadata-extractor; originals are never modified, copied or uploaded, and GPS data and serial numbers are not read. Every file gets an outcome (read, no EXIF, unsupported, corrupted, duplicate, ...), and one bad file never discards the others. Statistics (camera and lens counts, focal length, shutter speed, aperture, ISO, exposure compensation, capture times) are calculated in Java without AI, each over the photos that recorded that field, and saved to the session at once; repeating the same files changes nothing, different statistics are replaced only when you tick **Replace the saved statistics**, and no-data results never overwrite. The **Plan versus recorded metadata** card compares them with the approved plan. **Generate AI review** sends Gemini only the aggregate statistics, the approved plan, confirmed subject/goals and the comparison; statements that cite figures absent from that evidence, claim image quality or give scores are removed. The draft is not saved until **Save review**, which moves the session Completed → Reviewed. CLI:

```text
review show <session-id>
review analyze <session-id> "C:\path\photo1.jpg" "C:\path\export.json" "C:\path\card-folder"
review analyze <session-id> --replace "C:\path\other.jpg"
review stats <session-id>
review compare <session-id>
review generate <session-id>
review save                      (or review discard)
review list <session-id>
review open <session-id> [n]
```

[Workflow, EXIF rules, evidence limits, design changes, verification, demo script and limits](docs/f11-review.md).

## Implemented features and historical Stage 2 checks

| ID | Stage 1 feature | Type | Status |
| --- | --- | --- | --- |
| F01 | Photography Session and History Management | Deterministic | IMPLEMENTED / GUI + CLI VERIFIED; F10/F11 prerequisites retained |
| F02 | AI Photography Inspiration and Activity Recommendation | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (offline fakes; live providers + Gemini CLI smoke-tested) |
| F03 | Natural-Language Photography Requirement Parsing | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (live Gemini smoke-tested) |
| F04 | AI Gear Recognition and Automatic Import | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (offline fakes; live Gemini + Wikipedia + Lensfun CLI smoke-tested) |
| F05 | Photography Gear Inventory Management | Deterministic | IMPLEMENTED / GUI + CLI VERIFIED |
| F06 | AI Photography Equipment Capability Requirement Analysis | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (Gemini analysis, deterministic validation, review/clarify/confirm, persistence, F07 consumption; plus the inventory report) |
| F07 | Owned Gear Matching and Compatibility Validation | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (AI ranking verified offline; live run fell back) |
| F08 | Photography Technical Calculation Tool Suite | Deterministic | IMPLEMENTED / GUI + CLI VERIFIED |
| F09 | Location, Time, and Environment-Aware Photography Planning | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (offline fakes; live providers + Gemini CLI smoke-tested) |
| F10 | AI Shoot Plan Generation and Interactive Modification | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (offline fakes; see docs/f10-planning.md for the live run) |
| F11 | AI Post-Shoot Analysis and Review | Hybrid | IMPLEMENTED / GUI + CLI VERIFIED (offline fakes; live Gemini review smoke-tested, see docs/f11-review.md) |

## Architecture and patterns

GUI and CLI both construct the same application composition and access `PhotoPilotFacade`. Session, inventory, discovery, planning, review and calculation services retain their approved dependencies. The agent retains its LLM port, history retriever and tool registry. Repository ports use portable `Path` fields; JsonInventoryRepository implements real atomic inventory persistence. JsonSessionRepository implements strict atomic session persistence with optimistic revisions; normal bootstrap initializes a stable default profile and safely migrates known Phase 2 business files when necessary.

- **Facade:** PhotoPilotFacade is the only entry point GUI and CLI hold; it delegates to six subsystem services (plus the F06 inventory report and the `ai-test` diagnostic). Presentation code reaches services through its accessors, as in the Stage 1 design; no business rule lives in a pane or command class.
- **Strategy:** GearMatchingService selects a LoadoutRankingStrategy per F07 request (PortabilityRanking or CoverageRanking, sharing the AiAssistedRanking template); CompatibilityValidator (UC14) runs first and the returned ranking is post-validated.
- **Adapter:** GeminiAdapter (LLMClient), ExifLibraryAdapter (MetadataExtractor, F11), EnvironmentApiAdapter and GeocodingAdapter (F09), and EquipmentCatalogAdapter (F04) wrap external services behind the approved ports.
- **Command:** UC11 revisions run ReplaceLoadout/ReviseSchedule/ReviseStrategy commands through PlanEditor on a ShootPlan copy, then PlanValidator.validateChange; approval stores that preview and never reapplies a command. No undo/redo.
- **State:** PhotographySession uses Draft/Planned/Completed/Reviewed state classes. PLAN_APPROVED is applied by F10 approval, SHOOT_COMPLETED is recorded manually (the only event GUI and CLI offer), REVIEW_SAVED is applied by saving an F11 review; the repository re-checks transitions when saving.
- Additional patterns used: **Decorator** (LanguageAwareLLMClient adds the answer-language instruction to every Gemini request; RetryingLLMClient retries HTTP 5xx/429; ObservedSessionRepository and ObservedInventoryRepository announce successful writes), **Observer** (OperationContext publishes execution-progress events to the GUI progress card and the CLI progress printer, see [execution feedback](docs/execution-feedback.md); StoreChanges announces each successful session or inventory write to the window's SessionWorkflowModel, which updates the sidebar, Home, the session list and the session pages, see [session workflow](docs/session-workflow.md)) and **Template Method** (AiAssistedRanking).

All five Stage 1 patterns have runtime roles in implemented workflows. Features return real saved records, calculated results and real empty searches; no fake AI responses or measurements are returned. Design changes against Stage 1 are listed in [Stage 2 design changes](docs/stage2-design-changes.md).

## Configuration and future integrations

Gemini requests are sent by user-started AI operations (F02, F03, F04, F06, F07 ranking, F09 interpretation, F10, F11 review) and the CLI diagnostic `ai-test` (below). Startup and the non-AI features do not require a key. See the [repository configuration guide](../README.md#provider-configuration) for using your own credentials.

The canonical file is `<repository-root>/.env` (`ProjectGit/.env` in the local checkout), outside `Stage2`. From this directory, create it without overwriting an existing file:

```powershell
if (-not (Test-Path ../.env)) { Copy-Item ../.env.example ../.env }
```

On macOS/Linux: `test -e ../.env || cp ../.env.example ../.env`. Open `../.env` locally and paste your key after `LLM_API_KEY=`, replacing `YOUR_LOCAL_API_KEY_HERE` or filling the empty value. Keep both tracked example files unchanged. `Stage2/.env.example` retains a matching safe template for compatibility; if using it, copy it to **`../.env`**, not `Stage2/.env`. Launch the GUI/CLI with the commands above and restart after key changes.

Alternatively, set `LLM_API_KEY` through your operating system's environment-variable settings before launching the app. Use this project's `LLM_API_KEY` name; `GEMINI_API_KEY` and `GOOGLE_API_KEY` are not read by PhotoPilot.

`LLMConfiguration.load(environment)` is called by the shared `ApplicationBootstrap` and injected into `GeminiAdapter` for both GUI and CLI. Loading is read-only and follows these rules:

- A nonblank system `LLM_API_KEY` takes precedence. An absent/blank variable falls back to the local file. An invalid nonblank environment value is reported as invalid configuration, without silently switching to the file's key.
- Running from the repository root reads `.env`; running from the Maven `Stage2` directory reads `../.env`. Other launch directories read their own `.env`; IDEs should use one of the documented working directories. Embedders/tests can supply an explicit root with `load(environment, projectRoot)`. No parent-directory search or resource/classpath loading occurs.
- The UTF-8 file supports `LLM_API_KEY=value`, optional surrounding single/double quotes, blank lines and whole-line `#` comments (including a UTF-8 BOM). Other variables are ignored; `.env` does not configure storage, preferences, model or endpoint. Shell execution, `export`, variable expansion, escapes, multiline values and inline comments are not supported. Duplicate key assignments and malformed values are rejected.
- `keyStatus()` reports `MISSING`, `PLACEHOLDER`, `INVALID`, `UNREADABLE_FILE` or `CONFIGURED`. Local validation rejects the example placeholder and accepts only nonempty ASCII letters, digits, `.`, `_` and `-` (newer Google keys contain a `.`); it makes no fixed prefix/length assumption and **does not establish credential authenticity, permissions, quota or connectivity**. File errors remain configuration status rather than startup failures.
- `requireApiKey()` is used only by `GeminiAdapter`, which sends the key in the `x-goog-api-key` header (never the URL); it throws a generic, secret-free error for unconfigured keys. Configuration diagnostics redact the key. No key is written to preferences, user profiles, logs or request/response objects.

Preserved integration contract:

```java
Result<ModelReply> LLMClient.complete(AgentContext context);
```

`AgentContext` and `ModelReply` are the existing request/response types; no duplicate DTOs or client interface were introduced. `GeminiAdapter` is the Gemini LLM client under its Stage 1 Adapter name. Its configuration-injection constructor is additive; the original constructor remains compatible and unconfigured. `complete` sends the context's text messages to `{GEMINI_ENDPOINT}/models/{GEMINI_MODEL}:generateContent` and returns the generated text as untrusted `ModelReply` output. Empty contexts and unusable keys fail locally without a request. `AgentContext` can also carry an application task instruction (sent as `systemInstruction`), labelled evidence JSON and a provider-neutral JSON Schema, which the adapter maps to `generationConfig.responseMimeType=application/json` + `responseJsonSchema` (used by F03). F04 adds image input: an approved `SanitizedImage` is sent as one inline image part, and unapproved or released images fail before any request. Provider-native tool calls still return explicit failures. No response is ever fabricated. The existing language decorator and agent/service/Facade wiring are retained.

### Gemini connection smoke test (`ai-test`)

`ai-test` is a **diagnostic command, not a PhotoPilot AI feature**. It checks the local key configuration, then sends one real request with the fixed prompt `What is 2 + 2? Answer briefly.` through `PhotoPilotFacade.aiDiagnostics()` → `LLMDiagnosticService` → the shared `LanguageAwareLLMClient` → `GeminiAdapter`. It prints the model's actual reply. Non-empty generated text counts as success. The command is CLI-only; the GUI is unchanged. No session data, evidence or images are sent.

The default model is **`gemini-3.5-flash-lite`**. Google lists it as stable and recommended for new projects, with no shutdown date announced (checked 2026-11-02). Override it with `GEMINI_MODEL`, for example `$env:GEMINI_MODEL='gemini-3.6-flash'`, before launching.

```powershell
# From Stage2, with JDK 21 and LLM_API_KEY in ../.env
./mvnw.cmd -q compile exec:java '-Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI'
# then type at the prompt:
#   ai-test
#   help
#   exit
```

Noninteractive form: `./mvnw.cmd -q compile exec:java '-Dexec.mainClass=com.photopilot.ui.cli.PhotoPilotCLI' '-Dexec.args=ai-test status exit'`.

Expected success output:

```text
[INFO] Checking Gemini API configuration...
[INFO] Key source: no LLM_API_KEY environment variable is set, so <repository-root>\.env was read. ...
[INFO] Sending test request to Gemini (model gemini-3.5-flash-lite)...

[AI Response]
2 + 2 = 4.

[SUCCESS] Gemini API connection successful.
```

Failures print one `[ERROR]` line and the CLI keeps accepting commands: missing/empty, placeholder, malformed or unreadable key (detected before any request); rejected key (HTTP 400 `API_KEY_INVALID`/401/403); rate limit or quota (429); unknown model (404); provider errors (5xx); timeout (30 s); network failure; and malformed, empty or blocked responses. The key is never printed, and provider messages are redacted and truncated.

Automated tests never call Google. `GeminiAdapterTest` and `AiTestCliTest` run the real HTTP client and CLI against a loopback `HttpServer` stand-in: `./mvnw.cmd -B -o test '-Dtest=GeminiAdapterTest,AiTestCliTest,BootstrapTest,LLMConfigurationTest'`. The live check is manual, through `ai-test`.

Current environment-variable configuration:

| Variable | Effect/default |
| --- | --- |
| `PHOTOPILOT_DATA_DIR` | Repository path root, default `${user.home}/.photopilot/data`; registry `profiles.json` lives here; business files live under `profiles/<uuid>/` |
| `PHOTOPILOT_CONFIG_DIR` | Preference directory, default `${user.home}/.photopilot`; JSON preferences with read-only legacy properties compatibility |
| `PHOTOPILOT_RANKING` | `portability` (default) or `coverage` sets F07's default strategy; GUI/CLI can choose per request |
| `GEMINI_MODEL` | Gemini model ID, default `gemini-3.5-flash-lite`; used by F02, F03, F04, F06, F07, F09, F10, F11 and `ai-test` |
| `GEMINI_ENDPOINT` | API base URI, default `https://generativelanguage.googleapis.com/v1beta`; used by F02, F03, F04, F06, F07, F09, F10, F11 and `ai-test` |
| `GEMINI_TIMEOUT_SECONDS` | Per-request Gemini timeout, whole seconds 5-300, default `30`; longer values help the larger F10 planning requests |
| `GEMINI_RETRIES` | Retries after an HTTP 5xx or 429 Gemini answer, whole number 0-3, default `2` (waits 1 s, then 2 s); timeouts and other errors are never retried; `ai-test` always sends one request ([execution feedback](docs/execution-feedback.md#retry-and-external-failures)) |
| `PHOTOPILOT_PROGRESS` | CLI only: `0` turns off the progress lines the CLI prints on standard error; standard output is the same either way |
| `LLM_API_KEY` | System environment first; root `.env` fallback; sent only by Gemini requests (F02 discovery, F03 parsing, F04 recognition, F06 capability analysis, F07 ranking, F09 interpretation, F10 planning, F11 review) and `ai-test`; F11 EXIF analysis never needs it |
| `PHOTOPILOT_WEATHER_ENDPOINT` | F09 Open-Meteo forecast URL, default `https://api.open-meteo.com/v1/forecast` (free, no key) |
| `PHOTOPILOT_SUN_ENDPOINT` | F09 sunrise-sunset.org URL, default `https://api.sunrise-sunset.org/json` (free, no key) |
| `PHOTOPILOT_GEOCODING_ENDPOINT` | F09 Open-Meteo geocoding URL, default `https://geocoding-api.open-meteo.com/v1/search` (free, no key) |
| `PHOTOPILOT_SPEC_WIKI_ENDPOINT` | F04 Wikipedia Action API URL, default `https://en.wikipedia.org/w/api.php` (free, no key) |
| `PHOTOPILOT_SPEC_LENSFUN_ENDPOINT` | F04 Lensfun data-file base URL, default `https://raw.githubusercontent.com/lensfun/lensfun/master/data/db/` (free, no key) |
| `PHOTOPILOT_IMPORT_MAX_MB` / `PHOTOPILOT_IMPORT_MAX_MEGAPIXELS` | F04 image limits, whole numbers 1-100, defaults 100 MB and 100 MP |

For example, `$env:PHOTOPILOT_RANKING='coverage'` (PowerShell) or `export PHOTOPILOT_RANKING=coverage` (POSIX shell) selects wiring before startup. `PhotoPilotAgent.run` performs a single structured step with strict JSON decoding for F02, F03, F06, F07 and F09; `PhotoPilotAgent.runWithTools` is F10's bounded multi-step tool loop (allowlisted, schema-checked deterministic tools). The registry holds only tools some task permits: today the F08 `calculation` tool. EnvironmentTool, GearMatchingTool and SpecificationTool remain Stage 1 classes that are deliberately not registered (coordinates never go to Gemini; F07 candidates already reach F10 as labelled offers; model-chosen names must not reach external catalogues). Related history from `HistoryRetriever` adds earlier approved plans and, when saved, F11 review facts (EXIF statistics) and advice, labelled as background data. F04 image recognition uses `run` with the approved sanitized image; F11 review uses `runWithTools` with no permitted tools (one final structured reply plus related history).
`.gitignore` protects `.env`, `.env.*` except `.env.example`, and `config.local.json`; both examples contain only `LLM_API_KEY=YOUR_LOCAL_API_KEY_HERE`. Never force-add a key or include it in recordings/reports. Ignore rules cannot remove already tracked secrets or old commits; exposed keys must be revoked/rotated and removed from the repository/history.

## Known limits and next implementation boundaries

The feature table summarizes historical checks. See [Stage 3](../Stage3/README.md) for the tested release scope. Device-location access remains unavailable. New sessions remain Draft until an F10 plan is approved; Reviewed happens only when an F11 review is saved. F11 reads JPEG, ExifTool JSON and ARW/RAF/CR3/NEF/DNG RAW metadata (RAW through the bundled Windows ExifTool; no HEIC/TIFF or other RAW variants). F01 now scans actual historical gear references; corrupt or unrecognized session storage blocks removal. F02, F03, F04, F06, F07, F09, F10 and the F11 review use Gemini; `ai-test` remains a separate diagnostic.

F09 assessments are kept in memory for the running application only; after a restart F06 and F10 state that no assessment exists and point to F09 for a new one. A check added with **Add to session** or `env record` survives a restart for session progress only; it holds no weather or light data. Placeholder specification text such as `n/a`, `-` or `未知` is treated as unknown by UC14 and the F06 report, so it never proves compatibility. A failed CLI command reports the error and the CLI keeps running. Long AI requests run on a background lane beside the window's ordered local lane, show their actual stages, elapsed time, retries, persistence state and next step, and can be cancelled while they only read and wait ([execution feedback](docs/execution-feedback.md)); the CLI prints the same stages on standard error. See [F01 design changes](docs/f01-sessions.md) and [Stage 2 design changes](docs/stage2-design-changes.md).

The [submission index](submission/README.md) links the delivered Stage 2 report and UML and documents the remaining demonstration-index limitation. Historical live-provider checks have their own dates and limits.

## F08 calculators

Select **Photography tools > Technical Calculator** in the GUI, or enter `calc help` in the CLI. Six calculators: exposure, nd, dof, hyperfocal, fov and motion (motion blur was added on 2026-11-14; the storage and battery calculators were removed on 2026-11-09). Examples: `calc nd shutter=1/125 ndStops=10` returns 8.192 s; `calc motion shutter=1/1000 focalLength=50 distance=20 speed=10 sensorWidth=36 imageWidth=6000` returns 0.025 mm on the sensor and 4.17 px.

In the GUI the six calculations are on five pages: depth of field and hyperfocal distance share the page "Depth of field & hyperfocal distance", where Manual focus lets you set the focus distance and Hyperfocal focus locks it to the hyperfocal distance (recalculated whenever the lens or camera changes; the manual distance comes back when you switch back). Each page is a live view that shows labels, values and units only (the formula and assumptions are under "Calculation details", closed by default): sliders on photographic stop scales beside numeric fields, results that follow every change without a Calculate button, and a native diagram (exposure slide rule, ND stop ladder, focus diagram with a draggable subject or a locked focus, view cone and frame, motion blur preview). Inputs are kept per page for the session; the camera (sensor, optional pixel dimensions, circle of confusion) and the distance unit are shared only by the calculators that use them. Everything is calculated locally in Java: no API key, network or AI request is involved. Optional inventory prefill never changes saved gear. All results show units and assumptions; optical tools are labeled estimates.

The exposure value page has an **Exposure step** control (1/3 EV by default, 1/2 EV, 1 EV, Exact, 2026-11-24): in a standard step the sliders, typed values, the solved setting, the scales and the equivalent pairs use standard stops (f/18, 1/160 s, ISO 200), each chosen by the least exposure error; the target EV100 of a hold stays fixed and its deviation is shown; Exact keeps the continuous values. On the CLI, `calc exposure ... step=third|half|full|exact` and `solve=aperture|shutter|iso target=<EV100>` print the same result as a report; without them `calc exposure` prints the exact result as before.

[F08 usage, formulas, conventions, source inventory, design decisions, tests and limitations](docs/f08-calculators.md), including the dated verification of the 2026-11-14 workspace. A graphical desktop is needed for the real JavaFX acceptance tests. Close existing GUI instances before `clean` on Windows if the native cache DLL is locked.

## Local JSON storage and user management

GUI startup initializes local storage behind a short splash, then presents Choose a workspace. Continue validates the selected user through the shared ProfileManager and opens Home. User Settings (sidebar, Settings section) handles creation, rename, confirmed archive and avatar management inside the workspace, and its Local Users list switches the active user (Current marks the active one; every other user has Switch). Names may be duplicated; identifiers stay hidden in the GUI (the CLI still lists them). Display names never determine paths. All business services/history/tool dependencies use guarded repositories beneath `<root>/profiles/<uuid>/`. PNG/JPEG avatars are copied as normalized `avatar.png` in that UUID directory, with preview, restart persistence and restoration to initials. Display language remains global under PHOTOPILOT_CONFIG_DIR. See [user workspace behavior, architecture and verification](docs/user-workspace.md).
In the CLI, use `profile list`, `profile create "Display Name"`, `profile current`, `profile select <UUID>`, `profile rename <UUID> "New Name"`, `profile delete <UUID> --confirm`, and `profile help`. `--profile <UUID>` or `--profile=UUID` selects for one invocation; invalid selection aborts before business commands. Separate launches always start with the stable default unless explicitly selected. Each multiword command is one argument or one stdin line. Normal exits return 0; any command/configuration failure returns process status 2.

On first initialization, existing `<root>/inventory.json` and `<root>/sessions/sessions.json` are validated and copied into the default profile, preserving the originals. A durable journal resumes interrupted initialization; conflicts/corrupt data stop without overwriting or inventing records. Later starts do not re-import legacy files. Close older application versions before migration. Retain the full root, including profiles.json, when backing up.

Switching prepares a fresh service/agent graph and revokes the old context. GUI switching waits for queued work/completion callbacks and confirms discarding unsaved session/equipment/calculator inputs. Failed switching retains original views and drafts; successful switching rebuilds views and clears old inputs/results. CLI commands execute synchronously and replace the active Facade after success. Use the profile list's Refresh action and existing feature refresh actions for changes from another process. Deletion is confirmed archive: active/default profiles are protected, records remain on disk, and archived identities cannot be opened. It does not reclaim disk space; no restore command is available.

Phase 5 stabilized two integration boundaries: reselecting the current profile validates its storage without discarding valid views, and authoritative JSON preference saves no longer depend on the old properties writer lock. Legacy first-copy locking and non-destructive failure behavior remain intact. No schema or storage-layout changes were needed.

See the [storage reference: architecture, formats, selection, migration, errors and backup/recovery](docs/data-storage.md), [GUI/CLI usage](docs/phase4-profile-ui.md), and [Phase 3 registry and migration APIs](docs/phase3-local-profiles.md). See [Stage 3 verification](../Stage3/Phase-F/README.md) for JUnit and KUMA evidence. Long-running stress behavior remains unverified.

## Integrated JSON persistence (Phase 2)

Historical Phase 2 snapshot; business paths are now profile-scoped as described above. StorageConfiguration centralizes stable default and configured roots. Session/inventory repositories and JsonLocalePreferenceRepository share bounded UTF-8 IO, OS locks and atomic replacement. Existing schema v1 domain data remains compatible; unsupported atomic moves fail without overwriting the original. Canonical session revisions prevent false conflicts caused by another JVM changing object-key order.

Default business files are `${user.home}/.photopilot/data/inventory.json` and `data/sessions/sessions.json` beneath the same `.photopilot` directory. When launch-directory `data/` contains legacy records, GUI and CLI show an explicit notice; files are never relocated or deleted. To keep using old storage, set `PHOTOPILOT_DATA_DIR` to its absolute directory before launching both interfaces. Legacy data outside the launch directory must also be selected explicitly. Relative overrides remain supported but depend on the launch directory.

See [Phase 2 architecture, formats, safety, file inventory, 124-test verification and Phase 3 handoff](docs/phase2-json-persistence.md). Programmatic lifecycle and GUI/CLI selection are now implemented in Phases 3–4.

## Persistent profile storage preparation (Phase 1)

Historical Phase 1 snapshot (default paths superseded by Phases 2/3 above): existing JSON storage retained v1 schemas and then-current paths. Session restoration now calls domain constructors and preserves immutable evidence; linked plan/review identities and basic stored-value invariants are checked. Inventory save returns the committed revision. A fixed StorageScope is shared by all business repositories at bootstrap; at that stage normal GUI/CLI launches still used legacy storage. Profile creation, switching and migration are deferred. Language preferences remain application-wide. [Architecture audit, changed files, implementation diagram, 106-test verification and Phase 2 handoff](docs/phase1-persistence-readiness.md).
