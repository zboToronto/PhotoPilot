package com.photopilot.evaluation;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.Strictness;
import com.google.gson.stream.JsonReader;
import com.google.gson.stream.JsonToken;
import com.photopilot.config.ApplicationBootstrap;
import com.photopilot.config.LLMConfiguration;
import com.photopilot.integration.GeminiAdapter;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.io.StringReader;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;

/** The course JSON-line process. EOF finishes the Case. */
public final class PhotoPilotEvalMain {
    private static final int MAX_FRAME_CHARS = 65_536;
    private static final int MAX_REPLY_CHARS = 250_000;
    private static final Gson JSON = new Gson();

    private PhotoPilotEvalMain() { }

    public static void main(String[] args) {
        if (args.length != 1 || !"--eval-session".equals(args[0])) {
            System.err.println("Usage: java -jar my-agent.jar --eval-session");
            System.exit(2);
        }
        try {
            run(new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8.newDecoder())),
                new PrintWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8)), System.getenv());
        } catch (Exception failure) {
            System.err.println("Evaluation stopped: " + failure.getClass().getSimpleName());
            System.exit(1);
        }
    }

    static void run(BufferedReader input, PrintWriter output, Map<String, String> settings) throws IOException {
        Path root = Files.createTempDirectory("photopilot-kuma-");
        try {
            Map<String, String> environment = environment(settings, root);
            var configuration = LLMConfiguration.load(environment, root);
            var telemetry = new EvalTelemetry(environment.get("LLM_API_KEY"));
            try (var app = new ApplicationBootstrap(environment, telemetry, configuration)) {
                app.localization().useLanguage("en");
                var session = new PhotoPilotEvalSession(app.facade(), app.localization());
                for (String line; (line = readFrame(input)) != null; ) {
                    Request request = decode(line);
                    try (var turn = telemetry.open(request.otlp())) {
                        String answer = telemetry.redact(session.answer(telemetry.redact(request.input())));
                        boolean exported = turn.delivered();
                        String reply = JSON.toJson(new Reply(request.id(), answer, exported));
                        if (reply.length() > MAX_REPLY_CHARS) throw new IOException("Evaluation response too large");
                        output.println(reply);
                        output.flush();
                        if (output.checkError()) throw new IOException("Evaluation response pipe closed");
                    }
                }
            }
        } finally {
            try (var paths = Files.walk(root)) {
                for (Path path : paths.sorted(Comparator.reverseOrder()).toList()) Files.deleteIfExists(path);
            }
        }
    }

    static Map<String, String> environment(Map<String, String> settings, Path root) {
        var environment = new HashMap<String, String>();
        for (String name : Set.of("LLM_API_KEY", "GEMINI_MODEL", "GEMINI_TIMEOUT_SECONDS")) {
            String value = settings.get(name);
            if (value != null && !value.isBlank()) environment.put(name, value);
        }
        String endpoint = settings.getOrDefault("GEMINI_ENDPOINT", GeminiAdapter.DEFAULT_ENDPOINT);
        if (!GeminiAdapter.DEFAULT_ENDPOINT.equals(endpoint)) {
            URI uri = URI.create(endpoint);
            if (!"1".equals(settings.get("PHOTOPILOT_EVAL_ALLOW_LOOPBACK"))
                || !"http".equals(uri.getScheme()) || !"127.0.0.1".equals(uri.getHost()) || uri.getPort() < 1
                || uri.getPort() > 65_535 || uri.getRawUserInfo() != null || uri.getRawQuery() != null
                || uri.getRawFragment() != null || !"/v1beta".equals(uri.getRawPath())) {
                throw new IllegalArgumentException("Unapproved Gemini endpoint");
            }
        }
        int timeout = Integer.parseInt(environment.getOrDefault("GEMINI_TIMEOUT_SECONDS", "10"));
        if (timeout < 5 || timeout > 12) throw new IllegalArgumentException("Evaluation model timeout must be 5–12 seconds");
        environment.put("GEMINI_ENDPOINT", endpoint);
        environment.put("GEMINI_TIMEOUT_SECONDS", Integer.toString(timeout));
        environment.put("GEMINI_RETRIES", "0");
        environment.put("PHOTOPILOT_DATA_DIR", root.resolve("data").toString());
        environment.put("PHOTOPILOT_CONFIG_DIR", root.resolve("config").toString());
        return Map.copyOf(environment);
    }

    private record Request(String id, String input, JsonObject otlp) { }
    private record Reply(String id, String output, boolean telemetry_export_ok) { }

    private static Request decode(String line) throws IOException {
        try (var reader = new JsonReader(new StringReader(line))) {
            reader.setStrictness(Strictness.STRICT);
            String id = null;
            String input = null;
            JsonObject otlp = null;
            if (reader.peek() != JsonToken.BEGIN_OBJECT) throw new IOException("Invalid request frame");
            reader.beginObject();
            while (reader.hasNext()) {
                switch (reader.nextName()) {
                    case "id" -> {
                        if (id != null || reader.peek() != JsonToken.STRING) throw new IOException("Invalid ID");
                        id = reader.nextString();
                    }
                    case "input" -> {
                        if (input != null || reader.peek() != JsonToken.STRING) throw new IOException("Invalid input");
                        input = reader.nextString();
                    }
                    case "otlp" -> {
                        if (otlp != null || reader.peek() != JsonToken.BEGIN_OBJECT) throw new IOException("Invalid OTLP settings");
                        // The SDK supplies a flat per-Input dictionary. Never choose between two different leases.
                        otlp = new JsonObject();
                        reader.beginObject();
                        while (reader.hasNext()) {
                            String key = reader.nextName();
                            if (otlp.has(key) || reader.peek() != JsonToken.STRING) throw new IOException("Invalid OTLP field");
                            otlp.addProperty(key, reader.nextString());
                        }
                        reader.endObject();
                    }
                    default -> throw new IOException("Unexpected request field");
                }
            }
            reader.endObject();
            if (reader.peek() != JsonToken.END_DOCUMENT || id == null || id.isBlank() || id.length() > 256
                || input == null || otlp == null) throw new IOException("Invalid request");
            return new Request(id, input, otlp);
        }
    }

    private static String readFrame(BufferedReader input) throws IOException {
        var frame = new StringBuilder();
        for (int next; (next = input.read()) != -1; ) {
            if (next == '\n') return frame.toString();
            if (frame.length() == MAX_FRAME_CHARS) throw new IOException("Request line too large");
            frame.append((char) next);
        }
        if (!frame.isEmpty()) throw new IOException("Unterminated request line");
        return null;
    }
}
