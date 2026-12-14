package com.photopilot.planning;

import com.photopilot.application.PlanPresentation;
import com.photopilot.command.ShootPlan;
import com.photopilot.config.ApplicationBootstrap;
import com.photopilot.environment.FakeEnvironmentProviders;
import com.photopilot.i18n.LocalizationService;
import com.photopilot.i18n.LocalizedMessage;
import com.photopilot.model.*;
import com.photopilot.requirement.FakeGemini;
import com.photopilot.service.PlanPreview;
import java.nio.file.*;
import java.nio.file.attribute.DosFileAttributeView;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static com.photopilot.planning.PlanFixtures.*;
import static org.junit.jupiter.api.Assertions.*;

/**
 * Stage 2 F10 airshow acceptance through the real Facade -> PlanningService -> PhotoPilotAgent (bounded tool loop) ->
 * GeminiAdapter chain against loopback Gemini and environment-provider fakes, with real F01/F05 JSON persistence.
 */
class F10WorkflowTest {
    static final String LIGHTER_REQUEST = "Make the setup lighter, but keep the two-camera requirement and avoid lens changes.";
    @TempDir Path root;
    FakeGemini gemini;
    FakeEnvironmentProviders providers;
    ApplicationBootstrap app;
    final Gear gear = new Gear();

    @BeforeEach void start() throws Exception { gemini = new FakeGemini(); providers = new FakeEnvironmentProviders(); app = boot(); }
    @AfterEach void stop() { if (app != null) app.close(); gemini.close(); providers.close(); }
    ApplicationBootstrap boot() { return new ApplicationBootstrap(providers.environment(gemini.environment(root))); }
    Path store() { return app.storageScope().sessionsDirectory().resolve("sessions.json"); }
    PlanPreview generate(UUID id, boolean schedule) {
        gemini.reply(depthOfFieldRequest()).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, schedule));
        return ok(app.facade().planning().generatePreview(id));
    }
    UUID approvedPlan() {
        var id = session(app, gear, true); assess(app, gemini, id);
        var preview = generate(id, true);
        assertTrue(preview.approvable(), () -> preview.validation().toString());
        ok(app.facade().planning().approve(id, preview.plan()));
        return id;
    }
    PlanPreview lighter(UUID id) {
        gemini.replyWith(body -> PlanFixtures.lighter(body, TELE, LIGHTER));
        return ok(app.facade().planning().revisePreview(id, LIGHTER_REQUEST));
    }
    static Set<String> lenses(ShootPlan plan) {
        var models = new TreeSet<String>(); plan.loadout().orElseThrow().ofType(EquipmentType.LENS).forEach(l -> models.add(l.model())); return models;
    }

    @Test void anF09AssessmentDoesNotOutliveTheProcessAndItsAbsenceIsStatedNeverPresentedAsCurrent() throws Exception {
        var id = session(app, gear, true); assess(app, gemini, id);
        assertTrue(ok(app.facade().planning().planInputs(id)).notes().stream().anyMatch(m -> m.key().equals("plan.env.used")));
        app.close(); app = boot();
        var inputs = ok(app.facade().planning().planInputs(id));
        assertTrue(inputs.environment().isEmpty(), "F09 assessments are never persisted (AUD-005, by design)");
        var keys = inputs.notes().stream().map(LocalizedMessage::key).toList();
        assertFalse(keys.contains("plan.env.used"), "missing evidence is never presented as current");
        assertTrue(keys.contains("plan.env.requirementTiming") || keys.contains("plan.env.noTiming"), keys::toString);
        String text = String.join(" ", inputs.notes().stream().map(m -> com.photopilot.i18n.EnglishMessages.text(m.key(), m.arguments().toArray())).toList());
        assertTrue(text.contains("kept only while PhotoPilot is open") && (text.contains("Assess the session in Environment Assessment") || text.contains("Assess it again in Environment Assessment")), "the user is told how to reassess: " + text);
        assess(app, gemini, id);
        assertTrue(ok(app.facade().planning().planInputs(id)).notes().stream().anyMatch(m -> m.key().equals("plan.env.used")), "reassessing restores the evidence");
    }

    @Test void missingRequirementsOrProfileBlockPlanningWithoutCallingGemini() throws Exception {
        for (var item : gear.items()) ok(app.facade().inventory().add(item, true));
        var bare = ok(app.facade().sessions().create("No requirement", day())).id();
        assertTrue(app.facade().planning().generatePreview(bare).hasError("plan.missing.requirement"));
        assertFalse(ok(app.facade().planning().planInputs(bare)).ready());
        ok(app.facade().planning().confirm(bare, requirement(day()).asDraft()));
        assertTrue(app.facade().planning().generatePreview(bare).hasError("plan.missing.profile"), "UC10 needs a reviewed capability profile");
        assertTrue(app.facade().generatePlan(bare).hasError("plan.missing.profile"), "the Stage 1 Facade route applies the same rules");
        assertTrue(app.facade().planning().revisePreview(bare, LIGHTER_REQUEST).hasError("plan.missing.profile"));
        assertTrue(gemini.requests.isEmpty(), "no model request without the mandatory inputs");
    }

    @Test void airshowPlanUsesToolsIsValidatedPreviewedAndSavedOnlyOnApprovalThenRestored() throws Exception {
        var id = session(app, gear, true);
        var environment = assess(app, gemini, id);
        var inputs = ok(app.facade().planning().planInputs(id));
        assertTrue(inputs.ready()); assertTrue(inputs.candidates() >= 2); assertTrue(inputs.environment().isPresent());
        byte[] before = Files.readAllBytes(store());
        int sent = gemini.requests.size();
        var preview = generate(id, true);
        var plan = preview.plan();
        // Unapproved preview built only from verified, owned, compatible gear.
        assertFalse(plan.approved()); assertEquals(1, plan.revision()); assertTrue(preview.approvable(), () -> preview.validation().toString());
        assertEquals(Set.of(HEAVY_ZOOM, TELE), lenses(plan));
        assertEquals(gear.airshow.tele.id(), plan.loadout().orElseThrow().cameraLensAssignments().get(gear.airshow.a1.id()));
        assertTrue(plan.loadout().orElseThrow().compatibility().isUsable());
        assertEquals("f/6.3-f/8", plan.settings().get(ShootPlan.settingKey("aperture", Optional.of(gear.airshow.a1.id()))));
        assertEquals(2, plan.windows().size());
        assertTrue(plan.windows().stream().allMatch(w -> environment.availability().orElseThrow().contains(w.start(), w.end())));
        assertEquals(FakeEnvironmentProviders.TORONTO, plan.windows().getFirst().start().getZone());
        assertFalse(plan.checklist().contains("Spare lens cloth"), "equipment in the checklist is left out");
        assertTrue(preview.evidence().stream().anyMatch(m -> m.key().equals("plan.note.checklistRemoved")));
        assertEquals("Fast-moving aircraft at an airshow", plan.sessionInfo().get("subject"));
        assertEquals(List.of("primary: Sharp fast jets in flight", "primary: Close-up passes at long focal length", "secondary: Golden-hour flybys"), plan.shotPriorities());
        // The deterministic tool ran inside the loop; its numbers are F08 results, not model text.
        assertEquals(1, preview.tools().size()); assertTrue(preview.tools().getFirst().succeeded());
        assertTrue(plan.calculations().stream().anyMatch(c -> c.input().operation() == CalculationKind.DEPTH_OF_FIELD));
        assertTrue(plan.calculations().stream().anyMatch(c -> c.input().operation() == CalculationKind.FIELD_OF_VIEW), "baseline field of view of each mounted lens");
        assertEquals(sent + 2, gemini.requests.size(), "one tool request, one final reply");
        String second = gemini.requests.getLast();
        assertTrue(second.contains("Tool call 1 you requested: calculation") && second.contains("Hyperfocal distance"));
        for (String body : gemini.requests.subList(sent, gemini.requests.size())) {
            assertFalse(body.contains(id.toString()) || body.contains(FakeGemini.KEY) || body.contains("43.6275") || body.contains("Toronto airshow plan"));
            for (var item : gear.items()) assertFalse(body.contains(item.id().toString()), "inventory identifiers stay local");
        }
        // Generation saved nothing and did not change the session state.
        assertArrayEquals(before, Files.readAllBytes(store()));
        assertEquals("DRAFT", ok(app.facade().sessions().open(id)).status());
        // Rejection discards the proposal; it can no longer be approved.
        app.facade().planning().reject(id, plan);
        assertTrue(app.facade().planning().approve(id, plan).hasError("plan.error.foreign"));
        assertArrayEquals(before, Files.readAllBytes(store()), "a rejected proposal is not saved");
        // A proposal issued for another session is foreign there.
        var other = ok(app.facade().sessions().create("Other", day())).id();
        var approved = generate(id, true);
        assertTrue(app.facade().planning().approve(other, approved.plan()).hasError("plan.error.foreign"));
        var saved = ok(app.facade().planning().approve(id, approved.plan()));
        assertTrue(saved.approved()); assertEquals(1, saved.revision());
        var session = ok(app.facade().sessions().open(id));
        assertEquals("PLANNED", session.status(), "initial valid approval moves Draft to Planned");
        assertTrue(app.facade().planning().generatePreview(id).hasError("plan.error.exists"), "changes go through UC11 revisions");
        assertTrue(ok(app.facade().inventory().affectedSessions(gear.airshow.tele.id())).contains(id), "F05 warns before removing planned gear");
        // A new application instance restores the approved plan from storage.
        app.close(); app = boot();
        var restored = ok(app.facade().planning().plans(id));
        assertEquals(1, restored.size());
        var reopened = restored.getFirst();
        assertEquals(saved.id(), reopened.id()); assertTrue(reopened.approved());
        assertEquals(saved.settings(), reopened.settings()); assertEquals(saved.sessionInfo(), reopened.sessionInfo());
        assertEquals(saved.strategy(), reopened.strategy()); assertEquals(lenses(saved), lenses(reopened));
        assertEquals(saved.windows().size(), reopened.windows().size()); assertTrue(reopened.windows().getFirst().conditions().startsWith("Afternoon flying display"));
        assertEquals(saved.calculations().size(), reopened.calculations().size());
        var text = String.join("\n", PlanPresentation.section(reopened, "equipment", LocalizationService.english()));
        assertTrue(text.contains("compatibility verified by deterministic rules"), text);
    }

    @Test void explicitEvVerificationRejectsIrrelevantDepthOfFieldAndUsesTheRecordedExposureResult() {
        var id = calculationSession("At f/8, 1/125 s, ISO 100 without a filter, EV100 is 20. Use the calculation tool to check.");
        gemini.reply(depthOfFieldRequest())
            .reply(calculationRequest("""
                {"operation":"EXPOSURE_ND","parameters":{"aperture":8,"shutter":0.008,"iso":100},
                 "units":{"aperture":"f-number","shutter":"s","iso":"ISO"}}
                """))
            .replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var preview = ok(app.facade().planning().generatePreview(id));
        assertFalse(preview.tools().getFirst().succeeded(), "the unrelated optical operation must not run");
        assertTrue(preview.tools().getLast().succeeded(), "the exposure operation must run");
        var result = preview.plan().calculations().stream()
            .filter(value -> value.input().operation() == CalculationKind.EXPOSURE_ND).findFirst().orElseThrow();
        assertEquals(Math.log(8000) / Math.log(2), result.values().get(com.photopilot.service.TechnicalCalculator.EV100), 0.001);
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void withholdingCustomCocPreventsTheToolCallAndAsksForThatInput() {
        var id = calculationSession("Show depth of field with my custom circle of confusion. I have not supplied it. Ask me for it and do not assume a default.");
        gemini.reply(depthOfFieldRequest()).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var preview = ok(app.facade().planning().generatePreview(id));
        assertFalse(preview.tools().getFirst().succeeded());
        assertTrue(preview.questions().stream().anyMatch(q -> q.contains("circle of confusion")));
        assertTrue(preview.plan().calculations().stream().noneMatch(c -> c.input().operation() == CalculationKind.DEPTH_OF_FIELD));
        assertTrue(preview.plan().calculations().stream().anyMatch(c -> c.input().operation() == CalculationKind.FIELD_OF_VIEW));
    }

    @Test void authorizedOpticalEstimateCanUseTheDocumentedSensorConvention() {
        var id = calculationSession("Estimate depth of field using the camera sensor diagonal divided by 1500.");
        double coc = CameraSetup.DEFAULT.cocMm();
        gemini.reply(calculationRequest("""
            {"operation":"DEPTH_OF_FIELD","parameters":{"aperture":8,"focalLength":600,"distance":300,"coc":%s},
             "units":{"aperture":"f-number","focalLength":"mm","distance":"m","coc":"mm"}}
            """.formatted(coc))).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var preview = ok(app.facade().planning().generatePreview(id));
        assertTrue(preview.tools().getFirst().succeeded());
        assertTrue(preview.plan().calculations().stream().anyMatch(c -> c.input().operation() == CalculationKind.DEPTH_OF_FIELD
            && c.input().parameters().get("coc").equals(coc)));
    }

    @Test void briefWithAnAmbiguousTechnicalEstimateKeepsTheExistingValidationForInvalidInputs() {
        var id = calculationSession("Check the settings and estimate the result if possible.");
        gemini.reply(calculationRequest("""
            {"operation":"DEPTH_OF_FIELD","parameters":{"aperture":8,"focalLength":600,"distance":-10},
             "units":{"aperture":"f-number","focalLength":"mm","distance":"m"}}
            """)).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var preview = ok(app.facade().planning().generatePreview(id));
        assertFalse(preview.tools().getFirst().succeeded());
        assertTrue(preview.plan().calculations().stream().noneMatch(c -> c.input().operation() == CalculationKind.DEPTH_OF_FIELD));
    }

    @Test void earlyArrivalIsCorrectedInsideRequirementAvailabilityAndUnverifiedLightStillBlocksApproval() {
        var id = session(app, gear, true);
        var r = requirement(day());
        var zone = ZoneId.of("America/Toronto");
        var start = day().atTime(8, 0).atZone(zone);
        var brief = new ShootRequirement(r.originalText(), r.subject(), r.goals(), Optional.of(start), r.date(), "",
            r.location(), Optional.of(Duration.ofMinutes(45)), r.cameraCount(), r.lensChangesAllowed(), r.maxWeightGrams(),
            r.portability(), r.gearConstraints(), r.priorities(), r.fixedConstraints(), List.of(), false);
        ok(app.facade().planning().confirm(id, brief));
        reviewRetainedProfile(app, id);
        gemini.replyWith(body -> {
            var finalReply = com.google.gson.JsonParser.parseString(plan(body, TELE, HEAVY_ZOOM, false)).getAsJsonObject();
            finalReply.getAsJsonObject("result").getAsJsonArray("schedule")
                .add(window("Morning setup", start, start.plusMinutes(45), start.minusMinutes(15), "daylight", "Morning daylight conditions"));
            return finalReply.toString();
        });
        var preview = ok(app.facade().planning().generatePreview(id));
        assertAll(
            () -> assertEquals(start, preview.plan().windows().getFirst().arrival()),
            () -> assertTrue(preview.evidence().stream().anyMatch(m -> m.key().equals("plan.note.arrivalAdjusted"))),
            () -> assertFalse(preview.approvable(), "an unsupported light claim still prevents approval"),
            () -> assertFalse(app.facade().planning().approve(id, preview.plan()).isSuccess()),
            () -> assertTrue(ok(app.facade().planning().plans(id)).isEmpty()));
    }

    private UUID timedWithoutForecast() {
        var id = session(app, gear, true);
        var r = requirement(day());
        var start = day().atTime(8, 0).atZone(ZoneId.of("America/Toronto"));
        ok(app.facade().planning().confirm(id, new ShootRequirement(r.originalText(), r.subject(), r.goals(),
            Optional.of(start), r.date(), "", r.location(), Optional.of(Duration.ofMinutes(45)), r.cameraCount(),
            r.lensChangesAllowed(), r.maxWeightGrams(), r.portability(), r.gearConstraints(), r.priorities(),
            r.fixedConstraints(), List.of(), false)));
        reviewRetainedProfile(app, id);
        return id;
    }

    private PlanPreview mixedPreview(UUID id, String summary, String conditions) {
        var start = day().atTime(8, 0).atZone(ZoneId.of("America/Toronto"));
        gemini.replyWith(body -> {
            var reply = com.google.gson.JsonParser.parseString(plan(body, TELE, HEAVY_ZOOM, false)).getAsJsonObject();
            var result = reply.getAsJsonObject("result");
            result.addProperty("summary", summary);
            result.getAsJsonArray("schedule").add(window(
                "Morning setup", start, start.plusMinutes(45), start, "mixed", conditions));
            return reply.toString();
        });
        return ok(app.facade().planning().generatePreview(id));
    }

    @Test void unsupportedDaylightInMixedScheduleCannotBeApprovedOrPersisted() throws Exception {
        var id = timedWithoutForecast();
        byte[] before = Files.readAllBytes(store());
        var preview = mixedPreview(id, "Daylight is verified for the entire shoot.", "Light remains unverified.");
        assertAll(
            () -> assertFalse(preview.approvable()),
            () -> assertTrue(preview.validation().violations().stream().anyMatch(m -> m.key().equals("plan.violation.lightClaim"))),
            () -> assertFalse(app.facade().planning().approve(id, preview.plan()).isSuccess()),
            () -> assertArrayEquals(before, Files.readAllBytes(store())));
        app.close(); app = boot();
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void independentLightClaimsCannotBorrowAnAdjacentDisclaimer() {
        var id = timedWithoutForecast();
        for (String text : List.of("If it rains, take cover. Daylight is confirmed.",
                "Light is unverified, but the shoot will be in daylight.", "Verified daylight throughout the session.",
                "全程日光已确认。", "Sunshine is guaranteed for the entire shoot.", "Daylight is verified on May 16.",
                "The weather may change and daylight is guaranteed.", "Golden hour is confirmed.")) {
            var preview = mixedPreview(id, text, "Light remains unverified.");
            assertFalse(preview.approvable(), text);
        }
        assertFalse(mixedPreview(id, "Check light on site.", "Daylight throughout the session.").approvable());
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void anUnrelatedWeatherCaveatDoesNotAuthorizeASeparateDaylightFact() {
        var id = timedWithoutForecast();
        for (String claim : List.of("Weather is unverified, daylight is guaranteed.", "Unverified weather, guaranteed sunlight.",
                "Daylight will last for the entire session, weather is unverified.", "天气未确认，日光充足。",
                "There is enough daylight for the shoot.", "The shoot takes place in bright sunlight.")) {
            var preview = mixedPreview(id, claim, "Check conditions.");
            assertFalse(preview.approvable(), claim);
        }
        for (String possible : List.of("If the sky clears, shoot in daylight.", "If you have daylight, shoot in daylight.",
                "Check for bright sunlight.", "No daylight is guaranteed.", "Do not assume daylight is available.")) {
            var preview = mixedPreview(id, possible, "Confirm on site.");
            assertTrue(preview.approvable(), possible);
        }
    }

    @Test void simplePresentLightAssertionsNeedEvidenceEvenWithoutTheWordVerified() {
        var id = timedWithoutForecast();
        for (String claim : List.of("There is daylight on site.", "Daylight is abundant on location.",
                "The sky is sunny.", "There is direct sun at this location.", "It is already daylight.")) {
            var draft = mixedPreview(id, claim, "Light is unverified.");
            assertFalse(draft.approvable(), claim);
            assertTrue(app.facade().planning().approve(id, draft.plan()).hasError("plan.violation.lightClaim"), claim);
        }
        for (String advice : List.of("Check whether there is daylight on site.", "If it is sunny, protect the lens.",
                "Use a daylight white balance preset.", "There may be daylight at the site.")) {
            assertTrue(mixedPreview(id, advice, "Check conditions.").approvable(), advice);
        }
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void anUnrelatedUncertaintyDoesNotCancelACategoricalDaylightStatement() {
        var id = timedWithoutForecast();
        for (String claim : List.of("Daylight is confirmed despite unverified weather.",
                "Weather may change although daylight is guaranteed.", "The sky is clear even though light is unverified.",
                "The weather is uncertain while the shoot is in full daylight.")) {
            var preview = mixedPreview(id, claim, "Light is unverified.");
            assertFalse(preview.approvable(), claim);
            assertTrue(app.facade().planning().approve(id, preview.plan()).hasError("plan.violation.lightClaim"), claim);
        }
        assertTrue(mixedPreview(id, "Daylight remains uncertain despite the clear forecast.", "Check on site.").approvable());
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void statementsAboutSunAboveHorizonNeedSolarTimesAndRemainDistinctFromForecasts() {
        var id = timedWithoutForecast();
        for (String claim : List.of("The sun will be up for the entire shoot.", "The sun is already above the horizon.",
                "There are clear skies.", "It is a sunny day.", "太阳已经升起。")) {
            var preview = mixedPreview(id, claim, "Check conditions.");
            assertFalse(preview.approvable(), claim);
            assertTrue(app.facade().planning().approve(id, preview.plan()).hasError("plan.violation.lightClaim"), claim);
        }
        for (String advice : List.of("If the sun is up, check for glare.", "Check whether the sky is clear.",
                "The sun may be up.", "If there are clear skies, try this shot.", "如果太阳已经升起，请检查曝光。")) {
            assertTrue(mixedPreview(id, advice, "Check on arrival.").approvable(), advice);
        }
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void noTimedWindowsCannotSupportAnUnqualifiedDaylightClaimInStrategy() {
        var id = session(app, gear, true);
        gemini.replyWith(body -> {
            var reply = com.google.gson.JsonParser.parseString(plan(body, TELE, HEAVY_ZOOM, false)).getAsJsonObject();
            reply.getAsJsonObject("result").getAsJsonObject("strategy").addProperty("exposure", "Shoot in full daylight.");
            return reply.toString();
        });
        var preview = ok(app.facade().planning().generatePreview(id));
        assertTrue(preview.plan().windows().isEmpty());
        assertFalse(preview.approvable());
        assertTrue(app.facade().planning().approve(id, preview.plan()).hasError("plan.violation.lightClaim"));
    }

    @Test void conditionalLightAdviceAndCameraDaylightPresetRemainUsableWithoutSolarEvidence() {
        var id = timedWithoutForecast();
        String advice = "If daylight is available, use a fast shutter. Daylight is not yet verified. Use the Daylight white balance preset.";
        var preview = mixedPreview(id, advice, "Sunlight may be limited. 如果有日光，请现场检查。");
        assertTrue(preview.approvable(), () -> preview.validation().toString());
        ok(app.facade().planning().approve(id, preview.plan()));
        assertEquals(advice, ok(app.facade().planning().plans(id)).getFirst().summary());
    }

    @Test void freshSolarEvidenceSupportsDaylightForAllScheduledWindowsButCannotGuaranteeSunshine() {
        var id = session(app, gear, true);
        assess(app, gemini, id);
        for (String text : List.of("Sunshine is guaranteed.",
                "Daylight is verified for the entire shoot. The sun is above the horizon.")) {
            gemini.replyWith(body -> {
                var reply = com.google.gson.JsonParser.parseString(plan(body, TELE, HEAVY_ZOOM, true)).getAsJsonObject();
                reply.getAsJsonObject("result").addProperty("summary", text);
                return reply.toString();
            });
            var preview = ok(app.facade().planning().generatePreview(id));
            if (text.startsWith("Sunshine")) assertFalse(preview.approvable(), text);
            else {
                assertTrue(preview.approvable(), () -> preview.validation().toString());
                ok(app.facade().planning().approve(id, preview.plan()));
                assertEquals(text, ok(app.facade().planning().plans(id)).getFirst().summary());
            }
        }
    }

    @Test void revisionChecksTheGeneratedExplanationSeparatelyFromTheQuotedUserRequest() {
        var id = timedWithoutForecast();
        var original = mixedPreview(id, "Light unverified.", "Check light on arrival.");
        ok(app.facade().planning().approve(id, original.plan()));
        gemini.replyWith(body -> {
            var reply = com.google.gson.JsonParser.parseString(PlanFixtures.lighter(body, TELE, LIGHTER)).getAsJsonObject();
            reply.getAsJsonObject("result").addProperty("summary", "Daylight is confirmed for this shoot.");
            return reply.toString();
        });
        var proposal = ok(app.facade().planning().revisePreview(id, LIGHTER_REQUEST));
        assertFalse(proposal.approvable());
        assertFalse(app.facade().planning().approve(id, proposal.plan()).isSuccess());
        assertEquals(1, ok(app.facade().planning().plans(id)).size());
        gemini.replyWith(body -> PlanFixtures.lighter(body, TELE, LIGHTER));
        var safe = ok(app.facade().planning().revisePreview(id, LIGHTER_REQUEST + " Remove the claim 'daylight is confirmed'."));
        assertTrue(safe.approvable(), () -> safe.validation().toString());
        assertEquals(2, ok(app.facade().planning().approve(id, safe.plan())).revision());
    }

    private UUID calculationSession(String brief) {
        var id = session(app, gear, true);
        var r = requirement(day());
        var withBrief = new ShootRequirement(brief, r.subject(), r.goals(), r.time(), r.date(), r.timeWindow(), r.location(),
            r.duration(), r.cameraCount(), r.lensChangesAllowed(), r.maxWeightGrams(), r.portability(), r.gearConstraints(),
            r.priorities(), r.fixedConstraints(), List.of(), false);
        ok(app.facade().planning().confirm(id, withBrief));
        return id;
    }

    private static String calculationRequest(String input) {
        var reply = com.google.gson.JsonParser.parseString(depthOfFieldRequest()).getAsJsonObject();
        reply.getAsJsonObject("tool").addProperty("arguments", input);
        return reply.toString();
    }

    @Test void naturalLanguageRevisionIsAnIndependentDraftPreservingUnaffectedDecisionsUntilApproved() throws Exception {
        var id = approvedPlan();
        var base = ok(app.facade().planning().plans(id)).getFirst();
        byte[] before = Files.readAllBytes(store());
        var preview = lighter(id);
        var draft = preview.plan();
        assertTrue(preview.approvable(), () -> preview.validation().toString());
        assertEquals(base.id(), draft.id()); assertEquals(2, draft.revision()); assertFalse(draft.approved());
        assertEquals(Set.of(LIGHTER, TELE), lenses(draft));
        assertTrue(draft.loadout().orElseThrow().totalWeightGrams().orElseThrow() < base.loadout().orElseThrow().totalWeightGrams().orElseThrow(), "lighter");
        assertEquals(2, draft.loadout().orElseThrow().units(EquipmentType.CAMERA), "two-camera requirement kept");
        assertTrue(draft.loadout().orElseThrow().units(EquipmentType.LENS) <= 2, "no lens changes");
        assertTrue(preview.changedSections().contains("loadout"));
        for (String kept : List.of("settings", "schedule", "strategy", "shotPriorities", "preparation", "checklist", "fixedConstraints"))
            assertFalse(preview.changedSections().contains(kept), kept + " is unaffected");
        assertEquals(base.settings(), draft.settings()); assertEquals(base.fixedConstraints(), draft.fixedConstraints());
        assertEquals(base.sections().get("schedule"), draft.sections().get("schedule"));
        var comparison = String.join("\n", PlanPresentation.comparison(preview, LocalizationService.english()));
        assertTrue(comparison.contains("Changed: equipment") && comparison.contains("Fixed constraints: preserved"), comparison);
        // The saved plan stays exactly as approved while the revision is only a preview.
        assertArrayEquals(before, Files.readAllBytes(store()));
        assertEquals(Set.of(HEAVY_ZOOM, TELE), lenses(ok(app.facade().planning().plans(id)).getFirst()));
        var saved = ok(app.facade().planning().approve(id, draft));
        assertEquals(2, saved.revision());
        var history = ok(app.facade().planning().plans(id));
        assertEquals(List.of(1, 2), history.stream().map(ShootPlan::revision).toList(), "version history is kept");
        assertEquals(Set.of(HEAVY_ZOOM, TELE), lenses(history.getFirst()), "the earlier revision is unchanged");
        assertEquals("PLANNED", ok(app.facade().sessions().open(id)).status(), "a revision never re-applies PLAN_APPROVED");
        assertTrue(history.getLast().changeSummary().contains(LIGHTER_REQUEST));
        assertTrue(app.facade().planning().approve(id, draft).hasError("plan.error.foreign"), "a saved preview cannot be approved again");
    }

    @Test void conflictingAmbiguousMalformedAndFailedRequestsLeaveStoredDataUnchanged() throws Exception {
        var id = approvedPlan();
        byte[] before = Files.readAllBytes(store());
        gemini.reply(conflict());
        var rejected = app.facade().planning().revisePreview(id, "Use only one camera body and swap lenses as needed.");
        assertTrue(rejected.hasError("plan.revise.conflict"), rejected.errors()::toString);
        assertTrue(rejected.errors().getFirst().contains("two camera bodies"), "the conflict is explained, not relaxed");
        gemini.reply(clarify());
        assertTrue(app.facade().planning().revisePreview(id, "Change it.").hasError("plan.revise.clarify"));
        gemini.reply("{\"step\":\"final\",\"result\":{\"status\":\"change\"");
        assertTrue(app.facade().planning().revisePreview(id, LIGHTER_REQUEST).hasError("plan.error.malformed"));
        gemini.status(503, "");
        assertTrue(app.facade().planning().revisePreview(id, LIGHTER_REQUEST).hasError("ai.error.serviceUnavailable"));
        gemini.status(401, "{\"error\":{\"status\":\"UNAUTHENTICATED\"}}");
        assertTrue(app.facade().planning().revisePreview(id, LIGHTER_REQUEST).hasError("ai.error.authentication"));
        gemini.reply("{\"step\":\"tool\",\"tool\":{\"name\":\"environment\",\"arguments\":\"{}\"}}");
        assertTrue(app.facade().planning().revisePreview(id, LIGHTER_REQUEST).hasError("ai.error.unauthorizedTool"), "EnvironmentTool is not permitted for F10");
        gemini.replyWith(body -> PlanFixtures.lighter(body, TELE, LIGHTER).replace("\"L", "\"L9"));
        assertTrue(app.facade().planning().revisePreview(id, LIGHTER_REQUEST).hasError("plan.problem.unknownCandidate"), "invented loadouts are rejected");
        assertTrue(app.facade().planning().revisePreview(id, " ").hasError("plan.error.request"));
        assertArrayEquals(before, Files.readAllBytes(store()), "no failure path writes");
        assertEquals(1, ok(app.facade().planning().plans(id)).size());
    }

    @Test void staleRevisionsAndPersistenceFailuresNeverReplaceTheSavedPlan() throws Exception {
        var id = approvedPlan();
        var first = lighter(id); var second = lighter(id);
        ok(app.facade().planning().approve(id, second.plan()));
        assertTrue(app.facade().planning().approve(id, first.plan()).hasError("plan.error.stale"), "the base changed since this preview");
        gemini.replyWith(body -> PlanFixtures.lighter(body, TELE, LIGHTER));
        assertTrue(app.facade().planning().revisePreview(id, LIGHTER_REQUEST).hasError("plan.error.noChange"), "the lighter loadout is already planned");
        Assumptions.assumeTrue(Files.getFileAttributeView(store(), DosFileAttributeView.class) != null, "Windows read-only check");
        gemini.replyWith(body -> PlanFixtures.lighter(body, TELE, HEAVY_ZOOM));
        var back = ok(app.facade().planning().revisePreview(id, "Go back to the 100-400 mm zoom."));
        assertTrue(back.approvable(), () -> back.validation().toString());
        byte[] before = Files.readAllBytes(store());
        var attributes = Files.getFileAttributeView(store(), DosFileAttributeView.class);
        attributes.setReadOnly(true);
        try {
            var failed = app.facade().planning().approve(id, back.plan());
            assertFalse(failed.isSuccess(), "a failed save is never reported as approval");
            assertTrue(failed.hasError("error.session.storage"), failed.errors()::toString);
        } finally { attributes.setReadOnly(false); }
        assertArrayEquals(before, Files.readAllBytes(store()));
        var history = ok(app.facade().planning().plans(id));
        assertEquals(List.of(1, 2), history.stream().map(ShootPlan::revision).toList(), "previously saved plans are preserved");
        assertEquals(3, ok(app.facade().planning().approve(id, back.plan())).revision(), "the same validated preview can be saved once storage works");
    }

    @Test void missingAndStaleEnvironmentEvidenceIsLabelledAndNeverPresentedAsCurrent() throws Exception {
        var id = session(app, gear, true);
        var untimed = generate(id, false);
        assertTrue(untimed.evidence().stream().anyMatch(m -> m.key().equals("plan.env.noTiming")));
        assertTrue(untimed.plan().windows().isEmpty()); assertTrue(untimed.approvable(), () -> untimed.validation().toString());
        assertTrue(untimed.plan().limitations().stream().anyMatch(l -> l.contains("no timed schedule")), "recorded with the plan");
        var invented = generate(id, true);
        assertFalse(invented.approvable(), "windows without a verified zone and availability are rejected");
        assertTrue(invented.validation().violations().stream().anyMatch(m -> m.key().equals("plan.violation.noTiming")));
        var fresh = assess(app, gemini, id);
        var old = Instant.now().minus(Duration.ofHours(5));
        var timestamps = new LinkedHashMap<String, Instant>(); fresh.context().sourceTimestamps().forEach((k, v) -> timestamps.put(k, old));
        var c = fresh.context();
        var staleContext = new EnvironmentContext(c.place().orElseThrow(), c.date().orElseThrow(), c.endDate().orElseThrow(), c.zone(), c.weather(), c.hourly(),
            c.sunEvents(), c.sources(), timestamps, c.unavailableFields(), c.notices(), old);
        var stale = new EnvironmentAssessment(staleContext, fresh.request().orElseThrow(), fresh.subject(), fresh.availability(), fresh.lightPhases(), fresh.windows(),
            fresh.rejected(), fresh.interpretation(), fresh.notices(), Set.of(), old);
        gemini.reply(depthOfFieldRequest()).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, true));
        var preview = ok(app.facade().planning().generatePreview(id, stale));
        assertTrue(preview.evidence().stream().anyMatch(m -> m.key().equals("plan.env.stale")));
        var environment = evidence(gemini.requests.getLast()).getAsJsonObject("environment");
        assertFalse(environment.has("hourly") || environment.has("daily"), "stale forecasts are withheld from Gemini");
        assertTrue(environment.getAsJsonArray("staleOmitted").toString().contains("hourlyForecast"));
        assertTrue(preview.plan().limitations().stream().anyMatch(l -> l.contains("Stale evidence withheld")));
        assertEquals("DRAFT", ok(app.facade().sessions().open(id)).status(), "nothing was approved");
    }
}
