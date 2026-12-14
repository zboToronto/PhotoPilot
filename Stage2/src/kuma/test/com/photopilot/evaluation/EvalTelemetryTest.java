package com.photopilot.evaluation;

import com.google.gson.JsonObject;
import com.photopilot.requirement.FakeGemini;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;

import static com.photopilot.evaluation.EvalFixtures.*;
import static org.junit.jupiter.api.Assertions.*;

/** Observe actual HTTP/protobuf exports on loopback. The SDK preflight separately decodes and binds the spans. */
class EvalTelemetryTest {
    private static final String LEASE = "fixture-scope-only";
    private static final String PREFIX = "OTEL_EXPORTER_OTLP_TRACES_";

    private static final class Receiver implements AutoCloseable {
        final HttpServer server;
        final List<String> payloads = new CopyOnWriteArrayList<>();
        final AtomicInteger verified = new AtomicInteger();

        Receiver(int status, long delay) throws IOException {
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext("/v1/traces", exchange -> {
                try (exchange) {
                    if (exchange.getRequestMethod().equals("POST")
                            && ("Bearer " + LEASE).equals(exchange.getRequestHeaders().getFirst("Authorization"))
                            && "application/x-protobuf".equals(exchange.getRequestHeaders().getFirst("Content-Type")))
                        verified.incrementAndGet();
                    payloads.add(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                    if (delay > 0) Thread.sleep(delay);
                    exchange.sendResponseHeaders(status, -1);
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                }
            });
            server.start();
        }

        JsonObject settings() {
            var settings = new JsonObject();
            settings.addProperty(PREFIX + "ENDPOINT", "http://127.0.0.1:" + server.getAddress().getPort() + "/v1/traces");
            settings.addProperty(PREFIX + "PROTOCOL", "http/protobuf");
            settings.addProperty(PREFIX + "HEADERS", "Authorization=Bearer " + LEASE);
            return settings;
        }

        String containing(String name) {
            var matches = payloads.stream().filter(payload -> payload.contains(name)).toList();
            assertEquals(1, matches.size(), "expected exactly one " + name);
            return matches.getFirst();
        }

        @Override public void close() { server.stop(0); }
    }

    @Test void actualModelAndToolSpansAreDeliveredOnlyToTheirOwnInputsAndCredentialsStayOut() throws Exception {
        try (var model = new FakeGemini(); var first = new Receiver(200, 0); var last = new Receiver(200, 0)) {
            var tool = new JsonObject();
            tool.addProperty("name", "calculation");
            tool.addProperty("arguments", """
                {"operation":"EXPOSURE_ND","parameters":{"shutter":0.008,"aperture":8,"iso":100},
                 "units":{"shutter":"s","aperture":"f-number","iso":"ISO"}}
                """);
            var step = new JsonObject();
            step.addProperty("step", "tool");
            step.add("tool", tool);
            model.reply(EvalFixtures.BRIEF).reply(EvalFixtures.NEEDS).reply(step.toString()).replyWith(EvalFixtures::plan);
            var empty = new JsonObject();
            var replies = send(offline(model),
                frame("one", "Brief: Shorebirds at 08:00. Verify EV for 1/125 s at f/8, ISO 100. "
                    + FakeGemini.KEY + " " + LEASE, first.settings())
                + frame("two", "confirm brief", empty)
                + frame("three", "propose gear needs", empty)
                + frame("four", "confirm gear needs", empty)
                + frame("five", "generate plan", last.settings()));
            assertEquals(List.of("one","two","three","four","five"), replies.stream().map(r -> r.get("id").getAsString()).toList());
            assertEquals(List.of(true,false,false,false,true), replies.stream().map(r -> r.get("telemetry_export_ok").getAsBoolean()).toList());
            assertEquals(4, model.requests.size());
            assertEquals(2, first.verified.get());
            assertEquals(4, last.verified.get());
            first.containing("invoke_agent PhotoPilot");
            String request = first.containing("chat Gemini");
            assertTrue(request.contains("gen_ai.input.messages") && request.contains("gen_ai.output.messages")
                && request.contains("test-model") && request.contains("[REDACTED]"));
            assertFalse(request.contains("generationConfig"));
            assertTrue(first.payloads.stream().noneMatch(message -> message.contains("execute_tool")));
            last.containing("invoke_agent PhotoPilot");
            String executed = last.containing("execute_tool calculation");
            for (String expected : List.of("gen_ai.tool.call.arguments", "gen_ai.tool.call.result", "EXPOSURE_ND",
                    "\"shutter\":0.008", "\"aperture\":8", "\"iso\":100", "f-number", "EV"))
                assertTrue(executed.contains(expected), expected);
            assertEquals(2, last.payloads.stream().filter(message -> message.contains("chat Gemini")).count());
            assertTrue(replies.getLast().get("output").getAsString().startsWith("Plan preview awaiting approval."));
            for (var content : List.of(first.payloads, last.payloads, replies, model.requests)) {
                assertFalse(content.toString().contains(FakeGemini.KEY));
                assertFalse(content.toString().contains(LEASE));
            }
        }
    }

    @Test void refusedToolArgumentsProduceNoExecutionSpanOrFalseCalculationReceipt() throws Exception {
        try (var model = new FakeGemini(); var receiver = new Receiver(200, 0)) {
            model.reply(EvalFixtures.BRIEF).reply(EvalFixtures.NEEDS)
                .reply(com.photopilot.planning.PlanFixtures.depthOfFieldRequest()).replyWith(EvalFixtures::plan);
            var empty = new JsonObject();
            var replies = send(offline(model),
                frame("one", "Brief: Verify EV100 at f/8, 1/125 s, ISO 100 without a filter.", empty)
                + frame("two", "confirm brief", empty) + frame("three", "propose gear needs", empty)
                + frame("four", "confirm gear needs", empty) + frame("five", "generate plan", receiver.settings())
                + frame("six", "approve plan", empty) + frame("seven", "status", empty));
            assertTrue(replies.get(4).get("telemetry_export_ok").getAsBoolean());
            assertFalse(replies.get(4).get("output").getAsString().contains("preview awaiting approval"));
            assertTrue(replies.getLast().get("output").getAsString().contains("Approved plan revisions: 0."));
            assertEquals(2, receiver.payloads.stream().filter(message -> message.contains("chat Gemini")).count());
            assertTrue(receiver.payloads.stream().noneMatch(message -> message.contains("execute_tool calculation")
                || message.contains("gen_ai.tool.call.result")));
        }
    }

    @Test void aFailedModelRequestYieldsNoInventedResponseEvenWhenExportSucceeds() throws Exception {
        try (var model = new FakeGemini(); var receiver = new Receiver(200, 0)) {
            model.status(503, "");
            var reply = send(offline(model), frame("failed", "Brief: Birds", receiver.settings())).getFirst();
            assertTrue(reply.get("output").getAsString().contains("HTTP 503"));
            assertTrue(reply.get("telemetry_export_ok").getAsBoolean());
            var partial = receiver.containing("chat Gemini");
            assertTrue(partial.contains("gen_ai.input.messages"));
            assertFalse(partial.contains("gen_ai.output.messages"));
            assertEquals(2, receiver.verified.get());
        }
    }

    @Test void refusedAndTimedOutExportsCannotClaimDeliveryOrPreventTheNextInput() throws Exception {
        assertTimeout(Duration.ofSeconds(16), () -> {
            try (var rejected = new Receiver(403, 0); var delayed = new Receiver(200, 4000);
                    var next = new Receiver(200, 0)) {
                var replies = send(Map.of(), frame("refused", "status", rejected.settings())
                    + frame("timeout", "status", delayed.settings()) + frame("okay", "status", next.settings()));
                assertEquals(List.of(false,false,true), replies.stream().map(r -> r.get("telemetry_export_ok").getAsBoolean()).toList());
                for (var receiver : List.of(rejected, delayed, next)) assertTrue(receiver.verified.get() >= 1);
                assertEquals(1, replies.stream().map(r -> r.get("output").getAsString()).distinct().count());
            }
        });
    }

    @Test void missingAndMalformedLeasesNeverExportOrReusePreviousScope() throws Exception {
        try (var receiver = new Receiver(200, 0)) {
            var telemetry = new EvalTelemetry("model-fixture");
            var settings = receiver.settings();
            String url = settings.get(PREFIX + "ENDPOINT").getAsString();
            for (var denied : List.of(url + "?extra", url + "#fragment", url.replace("http:", "https:"),
                    url.replace("127.0.0.1", "localhost"), url.replace("/v1/traces", "/other"),
                    url.replace("//", "//user@"), "http://127.0.0.1:70000/v1/traces", "invalid uri")) {
                var invalid = settings.deepCopy();
                invalid.addProperty(PREFIX + "ENDPOINT", denied);
                try (var turn = telemetry.open(invalid)) { assertFalse(turn.delivered()); }
            }
            for (String field : List.of("HEADERS", "PROTOCOL", "ENDPOINT")) {
                var invalid = settings.deepCopy();
                invalid.addProperty(PREFIX + field, "Authorization=Bearer invalid\nheader");
                try (var turn = telemetry.open(invalid)) { assertFalse(turn.delivered()); }
            }
            assertEquals(0, receiver.verified.get());
            try (var turn = telemetry.open(settings)) {
                assertThrows(IllegalStateException.class, () -> telemetry.open(settings));
                assertEquals("[REDACTED] [REDACTED]", telemetry.redact("model-fixture " + LEASE));
                assertTrue(turn.delivered());
            }
            try (var turn = telemetry.open(new JsonObject())) { assertFalse(turn.delivered()); }
            assertEquals(1, receiver.verified.get());
        }
    }
}
