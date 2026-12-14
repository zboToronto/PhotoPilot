package com.photopilot;

import com.photopilot.agent.*;
import com.photopilot.application.PhotoPilotFacade;
import com.photopilot.common.Result;
import com.photopilot.config.*;
import com.photopilot.integration.LLMClient;
import com.photopilot.model.*;
import com.photopilot.service.*;
import com.photopilot.ui.cli.PhotoPilotCLI;
import com.photopilot.ui.privacy.ImagePrivacyBoundary;
import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.Map;
import java.util.Scanner;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class BootstrapTest {
    @TempDir Path temporary;

    private static Object field(Object owner, String name) throws Exception {
        Class<?> type = owner.getClass();
        // Ranking strategies keep their agent in the shared AI-assisted Strategy base class.
        while (java.util.Arrays.stream(type.getDeclaredFields()).noneMatch(candidate -> candidate.getName().equals(name)) && type.getSuperclass() != null)
            type = type.getSuperclass();
        Field f = type.getDeclaredField(name);
        f.setAccessible(true);
        return f.get(owner);
    }

    @Test void compositionSharesDependenciesAndInitializesOnlyProfileMetadata() throws Exception {
        Path data = temporary.resolve("no-user-data");
        try (ApplicationBootstrap bootstrap = new ApplicationBootstrap(Map.of("PHOTOPILOT_DATA_DIR", data.toString(), "PHOTOPILOT_CONFIG_DIR", data.resolve("config").toString()))) {
            PhotoPilotFacade facade = bootstrap.facade();
            assertSame(facade, bootstrap.facade());
            Object planning = facade.planning();
            Object repository = field(facade.sessions(), "repository");
            assertSame(repository, field(planning, "sessions"));
            assertSame(repository, field(facade.reviews(), "sessions"));
            assertSame(repository, field(facade.inventory(), "sessions"));
            assertSame(field(facade, "calculations"), field(planning, "calculator"));
            Object agent = field(planning, "agent");
            Object registry = field(agent, "tools");
            Map<?, ?> tools = (Map<?, ?>) field(registry, "allowedTools");
            // AUD-003: only tools a task permits are registered; the calculator tool shares the application's calculator.
            assertEquals(java.util.Set.of("calculation"), tools.keySet());
            assertSame(field(planning, "calculator"), field(tools.get("calculation"), "calculator"));
            assertSame(agent, field(field(planning, "matching"), "ranking") instanceof com.photopilot.strategy.PortabilityRanking ranking
                ? field(ranking, "agent") : null);
            assertTrue(Files.exists(data.resolve("profiles.json")));
            assertTrue(bootstrap.storageScope().profileId().isPresent());
            assertFalse(Files.exists(bootstrap.storageScope().inventoryFile()));
            assertFalse(Files.exists(bootstrap.storageScope().sessionsDirectory().resolve("sessions.json")));
        }
    }

    @Test void facadeCreatesADraftAndRejectsMissingPlanningReviewAndCalculationInputs() throws Exception {
        try (ApplicationBootstrap bootstrap = new ApplicationBootstrap(Map.of("PHOTOPILOT_DATA_DIR", temporary.toString(), "PHOTOPILOT_CONFIG_DIR", temporary.resolve("config").toString()))) {
            PhotoPilotFacade facade = bootstrap.facade();
            Result<PhotographySession> created = facade.createSession("bootstrap test fixture", LocalDate.of(2026, 1, 1));
            assertTrue(created.isSuccess(), created.errors().toString());
            assertEquals("DRAFT", created.value().orElseThrow().status());
            assertTrue(facade.generatePlan(UUID.randomUUID()).hasError("error.session.missing"));
            assertFalse(facade.analyze(UUID.randomUUID(), java.util.List.of()).isSuccess(), "F11 needs files and a completed session");
            assertFalse(facade.review(created.value().orElseThrow().id()).isSuccess(), "F11 review needs statistics, a plan and a completed session");
            assertTrue(facade.calculate(null).hasError("error.calc.required"));
            LLMClient model = (LLMClient) field(field(facade.planning(), "agent"), "model");
            assertFalse(model.complete(null).isSuccess());
            assertTrue(facade.sessions().search("anything").value().orElseThrow().isEmpty());
            var reopened = facade.sessions().open(created.value().orElseThrow().id()).value().orElseThrow();
            assertTrue(reopened.requirements().isEmpty() && reopened.reviews().isEmpty() && reopened.plans().isEmpty());
        }
    }

    @Test void commandLoopRetainsFailureStatusAndStopsBeforeAnyPostExitWrite() {
        try (ApplicationBootstrap bootstrap = new ApplicationBootstrap(Map.of("PHOTOPILOT_DATA_DIR", temporary.toString(), "PHOTOPILOT_CONFIG_DIR", temporary.resolve("config").toString()))) {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            PhotoPilotCLI cli = new PhotoPilotCLI(bootstrap.facade(), new ImagePrivacyBoundary(),
                new Scanner("help\nstatus\nf01\nunknown\nexit\nsession create title=Unexpected date=2027-05-16\n"),
                new PrintStream(bytes, true, StandardCharsets.UTF_8));
            cli.run(new String[0]);
            String output = bytes.toString(StandardCharsets.UTF_8);
            assertEquals(2, cli.exitCode(), "a later exit cannot mask a failed command");
            assertTrue(output.contains("F01 runs session list"));
            assertTrue(output.contains("0 session(s)"));
            assertTrue(output.contains("Unknown command"));
            assertTrue(output.endsWith("PhotoPilot closed." + System.lineSeparator()));
            assertTrue(bootstrap.facade().sessions().search("").value().orElseThrow().isEmpty());
            assertEquals(11, FeatureCatalog.lines().size());
            assertEquals(1, cli.execute("exit"));
        }
    }

    @Test void configuredStrategyIsReplaceableAndDuplicateToolsAreRejected() throws Exception {
        try (ApplicationBootstrap bootstrap = new ApplicationBootstrap(Map.of("PHOTOPILOT_RANKING", "coverage", "PHOTOPILOT_DATA_DIR", temporary.resolve("data").toString(), "PHOTOPILOT_CONFIG_DIR", temporary.resolve("config").toString()))) {
            GearMatchingService matching = (GearMatchingService) field(bootstrap.facade().planning(), "matching");
            assertInstanceOf(com.photopilot.strategy.CoverageRanking.class, field(matching, "ranking"));
            var strategy = new com.photopilot.strategy.PortabilityRanking((PhotoPilotAgent) field(bootstrap.facade().planning(), "agent"));
            matching.setRanking(strategy);
            assertSame(strategy, field(matching, "ranking"));
            ToolRegistry registry = new ToolRegistry(Map.of());
            registry.register(new CalculationTool(new TechnicalCalculator()));
            assertThrows(IllegalArgumentException.class, () -> registry.register(new CalculationTool(new TechnicalCalculator())));
        }
        assertThrows(IllegalArgumentException.class, () -> new ApplicationBootstrap(Map.of("PHOTOPILOT_RANKING", "invalid", "PHOTOPILOT_DATA_DIR", temporary.resolve("data").toString(), "PHOTOPILOT_CONFIG_DIR", temporary.resolve("config").toString())));
    }

    @Test void injectedLlmKeyIsRedactedAndEmptyContextSendsNoRequest() throws Exception {
        try (ApplicationBootstrap bootstrap = new ApplicationBootstrap(Map.of(
                "PHOTOPILOT_DATA_DIR", temporary.resolve("data").toString(),
                "PHOTOPILOT_CONFIG_DIR", temporary.resolve("config").toString(),
                "LLM_API_KEY", "offline-bootstrap-key"))) {
            Object agent = field(bootstrap.facade().planning(), "agent");
            LLMClient model = (LLMClient) field(agent, "model");
            // Decorators (language policy, bounded transient retry) each hold the next client as "delegate".
            Object adapter = field(model, "delegate");
            while (!(adapter instanceof com.photopilot.integration.GeminiAdapter)) adapter = field(adapter, "delegate");
            var configuration = (LLMConfiguration) field(adapter, "configuration");
            assertEquals("offline-bootstrap-key", configuration.requireApiKey());
            var result = model.complete(new AgentContext(UUID.randomUUID(), java.util.List.of(), "{}",
                java.util.List.of(), java.util.Optional.empty()));
            assertFalse(result.isSuccess());
            assertTrue(result.value().isEmpty());
            // Empty messages fail locally, before transport, so this offline test never reaches Gemini.
            assertTrue(result.hasError("ai.error.emptyPrompt"));
            assertFalse(result.errors().toString().contains("offline-bootstrap-key"));
        }
    }
}
