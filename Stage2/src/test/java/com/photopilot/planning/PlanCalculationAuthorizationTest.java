package com.photopilot.planning;

import com.google.gson.JsonParser;
import com.photopilot.config.ApplicationBootstrap;
import com.photopilot.config.LLMConfiguration;
import com.photopilot.integration.ExecutionObserver;
import com.photopilot.model.CalculationKind;
import com.photopilot.model.ShootRequirement;
import com.photopilot.requirement.FakeGemini;
import com.photopilot.service.PlanPreview;
import com.photopilot.service.TechnicalCalculator;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

import static com.photopilot.planning.PlanFixtures.*;
import static org.junit.jupiter.api.Assertions.*;

/** Observe real registry dispatch separately from a rejected request recorded in the agent conversation. */
class PlanCalculationAuthorizationTest {
    private static final String EV = "Verify EV100 at f/8, 1/125 s, ISO 100 without a filter.";
    private static final String WITHHELD = "Calculate depth of field with my custom CoC. Ask me first. Do not use a default.";
    private static final String EV_ARGS = """
        {"operation":"EXPOSURE_ND","parameters":{"aperture":8,"shutter":8,"iso":100},
         "units":{"aperture":"f-number","shutter":"ms","iso":"ISO"}}
        """;
    private static final String DOF_ARGS = """
        {"operation":"DEPTH_OF_FIELD","parameters":{"aperture":8,"focalLength":600,"distance":300,"coc":0.03},
         "units":{"aperture":"f-number","focalLength":"mm","distance":"m","coc":"mm"}}
        """;
    @TempDir Path root;
    private FakeGemini model;
    private ApplicationBootstrap app;
    private UUID id;
    private final List<String> executions = new ArrayList<>();

    @BeforeEach void setup() throws Exception {
        model = new FakeGemini();
        var env = model.environment(root);
        app = new ApplicationBootstrap(env, new ExecutionObserver() {
            @Override public Call tool(String name, String args) {
                assertEquals("calculation", name);
                executions.add(args);
                return Call.NONE;
            }
        }, LLMConfiguration.load(env, root));
        id = session(app, new Gear(), true);
    }

    @AfterEach void close() { app.close(); model.close(); }

    private void confirm(String brief) {
        var r = requirement(day());
        ok(app.facade().planning().confirm(id, new ShootRequirement(brief, r.subject(), r.goals(), r.time(),
            r.date(), r.timeWindow(), r.location(), r.duration(), r.cameraCount(), r.lensChangesAllowed(),
            r.maxWeightGrams(), r.portability(), r.gearConstraints(), r.priorities(), r.fixedConstraints(), List.of(), false)));
    }

    private void approveBase() {
        model.replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var draft = ok(app.facade().planning().generatePreview(id));
        ok(app.facade().planning().approve(id, draft.plan()));
        assertTrue(executions.isEmpty());
    }

    private static String tool(String arguments) {
        var json = JsonParser.parseString(depthOfFieldRequest()).getAsJsonObject();
        json.getAsJsonObject("tool").addProperty("arguments", arguments);
        return json.toString();
    }

    private PlanPreview revise(String request, String... attempts) {
        for (String attempt : attempts) model.reply(tool(attempt));
        model.replyWith(body -> PlanFixtures.lighter(body, TELE, LIGHTER));
        return ok(app.facade().planning().revisePreview(id, "Use the lighter zoom. " + request));
    }

    @Test void revisionWithheldCustomCocNeverReachesTheRegistryAndCannotBecomeRevisionTwo() throws Exception {
        approveBase();
        Path file = app.storageScope().sessionsDirectory().resolve("sessions.json");
        byte[] before = Files.readAllBytes(file);
        var draft = revise(WITHHELD, DOF_ARGS);
        assertAll(
            () -> assertTrue(executions.isEmpty(), "No registry execution for a prohibited default"),
            () -> assertFalse(draft.tools().getFirst().succeeded()),
            () -> assertTrue(draft.questions().stream().anyMatch(s -> s.contains("circle of confusion"))),
            () -> assertFalse(draft.approvable()),
            () -> assertFalse(app.facade().planning().approve(id, draft.plan()).isSuccess()),
            () -> assertArrayEquals(before, Files.readAllBytes(file)));
    }

    @Test void revisionRejectsUnrelatedOperationAndOnlyRunsTheRequestedExposure() {
        approveBase();
        var draft = revise(EV, DOF_ARGS, EV_ARGS);
        assertEquals(List.of(EV_ARGS), executions);
        assertFalse(draft.tools().getFirst().succeeded());
        assertTrue(draft.tools().getLast().succeeded());
        var exposure = draft.plan().calculations().stream()
            .filter(c -> c.input().operation() == CalculationKind.EXPOSURE_ND).findFirst().orElseThrow();
        assertEquals("EV100", exposure.units().get(TechnicalCalculator.EV100));
        assertEquals(Math.log(8000) / Math.log(2), exposure.values().get(TechnicalCalculator.EV100), 1e-8);
        assertEquals(1, ok(app.facade().planning().plans(id)).size());
        assertEquals(2, ok(app.facade().planning().approve(id, draft.plan())).revision());
        assertFalse(app.facade().planning().approve(id, draft.plan()).isSuccess());
        assertEquals(2, ok(app.facade().planning().plans(id)).size());
    }

    @Test void missingOpticalParameterAndConflictingNdArgumentsFailBeforeDispatch() {
        approveBase();
        String noCoc = DOF_ARGS.replace(",\"coc\":0.03", "").replace(",\"coc\":\"mm\"", "");
        String conflict = EV_ARGS.replace("\"iso\":100", "\"iso\":100,\"ndStops\":3,\"ndFactor\":16")
            .replace("\"iso\":\"ISO\"", "\"iso\":\"ISO\",\"ndStops\":\"stops\",\"ndFactor\":\"factor\"");
        var first = revise("Calculate depth of field.", noCoc);
        var second = revise("Calculate ND stops.", conflict);
        assertFalse(first.tools().getFirst().succeeded());
        assertFalse(second.tools().getFirst().succeeded());
        assertTrue(executions.isEmpty());
        assertEquals(1, ok(app.facade().planning().plans(id)).size());
    }

    @Test void explicitExposureInputsAreBindingInGenerationAndRevisionEvenWhenTheSchemaAcceptsOtherValues() {
        confirm(EV);
        var wrong = EV_ARGS.replace(":100", ":400");
        model.reply(tool(wrong)).reply(tool(EV_ARGS)).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var initial = ok(app.facade().planning().generatePreview(id));
        ok(app.facade().planning().approve(id, initial.plan()));
        var revision = revise(EV, EV_ARGS.replace("\"shutter\":8", "\"shutter\":16"), EV_ARGS);
        assertEquals(List.of(EV_ARGS, EV_ARGS), executions);
        assertFalse(initial.tools().getFirst().succeeded());
        assertFalse(revision.tools().getFirst().succeeded());
        assertTrue(revision.tools().getLast().succeeded());
    }

    @Test void aLaterOpticalRequestReplacesExposureIntentAndHonorsExplicitCoc() {
        confirm(EV);
        model.reply(tool(EV_ARGS)).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var original = ok(app.facade().planning().generatePreview(id));
        ok(app.facade().planning().approve(id, original.plan()));
        String custom = DOF_ARGS.replace("0.03", "0.02");
        var draft = revise("Calculate depth of field using my custom CoC of 0.02 mm.", DOF_ARGS, custom);
        assertEquals(List.of(EV_ARGS, custom), executions);
        assertEquals(1, draft.plan().calculations().stream().filter(c -> c.input().operation() == CalculationKind.DEPTH_OF_FIELD).count());
        assertTrue(draft.approvable(), () -> draft.validation().toString());
    }

    @Test void namingAProhibitedDefaultDoesNotAuthorizeIt() {
        approveBase();
        var draft = revise("Show depth of field. Never use the default 0.03 mm CoC. Ask me for my custom value.", DOF_ARGS);
        assertTrue(executions.isEmpty());
        assertFalse(draft.approvable());
        assertFalse(draft.tools().getFirst().succeeded());
    }

    @Test void earlierStoredExposureDoesNotSatisfyAnUnperformedRevisionCheck() {
        confirm(EV);
        model.reply(tool(EV_ARGS)).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var initial = ok(app.facade().planning().generatePreview(id));
        ok(app.facade().planning().approve(id, initial.plan()));
        String filter = EV_ARGS.replace("\"iso\":100", "\"iso\":100,\"ndStops\":3")
            .replace("\"iso\":\"ISO\"", "\"iso\":\"ISO\",\"ndStops\":\"stops\"");
        var revised = revise(EV, filter);
        assertEquals(List.of(EV_ARGS), executions);
        assertFalse(revised.approvable());
        assertTrue(app.facade().planning().approve(id, revised.plan()).hasError("plan.missing.calculation"));
        assertEquals(1, ok(app.facade().planning().plans(id)).size());
    }

    @Test void explicitCustomValueCanBeUsedWithoutEnablingAnUnrelatedDefault() {
        approveBase();
        var draft = revise("Calculate depth of field. Do not use a default. Use my custom CoC of 0.02 mm.",
            DOF_ARGS, DOF_ARGS.replace("0.03", "0.02"));
        assertEquals(List.of(DOF_ARGS.replace("0.03", "0.02")), executions);
        assertTrue(draft.approvable(), () -> draft.validation().toString());
    }

    @Test void negativeFocusDistanceCannotBeReplacedByAnInventedPositiveValue() {
        var request = "Calculate depth of field at 600 mm, f/8, 0.03 mm CoC and a focus distance of -10 m.";
        confirm(request);
        model.reply(tool(DOF_ARGS)).replyWith(body -> plan(body, TELE, HEAVY_ZOOM, false));
        var draft = ok(app.facade().planning().generatePreview(id));
        assertTrue(executions.isEmpty(), "the model cannot silently substitute a valid distance");
        assertFalse(draft.tools().getFirst().succeeded());
        assertFalse(draft.approvable());
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
    }

    @Test void explicitFocalLengthApertureAndFocusDistanceBindTheRevisionToolCall() {
        approveBase();
        for (String changed : List.of(DOF_ARGS.replace(":600", ":400"),
                DOF_ARGS.replace(":8", ":5.6"), DOF_ARGS.replace(":300", ":30"))) {
            executions.clear();
            var draft = revise("Calculate depth of field at 600 mm, f/8, 0.03 mm CoC and 300 m.", changed, DOF_ARGS);
            assertEquals(List.of(DOF_ARGS), executions);
            assertFalse(draft.tools().getFirst().succeeded());
            assertTrue(draft.tools().getLast().succeeded());
            assertTrue(draft.approvable(), draft.validation()::toString);
        }
    }

    @Test void anNdOnlyCallDoesNotSupplyAnEvAndConflictingCocValuesNeedClarification() {
        approveBase();
        String nd = """
            {"operation":"EXPOSURE_ND","parameters":{"shutter":0.008,"ndStops":3},
             "units":{"shutter":"s","ndStops":"stops"}}
            """;
        var exposure = revise("Verify EV100 with the new settings.", nd);
        var conflicting = revise("Calculate depth of field. Use CoC 0.02 mm and CoC 0.03 mm for the same result.", DOF_ARGS);
        assertAll(() -> assertTrue(executions.isEmpty()),
            () -> assertFalse(exposure.approvable()), () -> assertFalse(conflicting.approvable()),
            () -> assertFalse(exposure.tools().getFirst().succeeded()),
            () -> assertFalse(conflicting.tools().getFirst().succeeded()));
    }

    @Test void explicitlyAuthorizedDefaultAndEquivalentUnitsReachTheRealCalculator() {
        approveBase();
        String metric = DOF_ARGS.replace("0.03", "0.003").replace("\"coc\":\"mm\"", "\"coc\":\"cm\"");
        var draft = revise("Calculate depth of field. Use the default CoC of 0.03 mm.", metric);
        assertEquals(List.of(metric), executions);
        assertTrue(draft.tools().getFirst().succeeded());
        assertTrue(draft.approvable(), () -> draft.validation().toString());
        var result = draft.plan().calculations().stream().filter(c -> c.input().operation() == CalculationKind.DEPTH_OF_FIELD)
            .findFirst().orElseThrow();
        assertEquals("m", result.units().get(TechnicalCalculator.TOTAL_DEPTH));
        assertTrue(result.values().get(TechnicalCalculator.TOTAL_DEPTH) > 0);
        assertEquals(1, ok(app.facade().planning().plans(id)).size());
    }
}
