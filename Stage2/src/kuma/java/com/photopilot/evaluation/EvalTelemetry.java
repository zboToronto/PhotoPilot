package com.photopilot.evaluation;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.photopilot.integration.ExecutionObserver;
import io.opentelemetry.api.trace.Span;
import io.opentelemetry.api.trace.SpanKind;
import io.opentelemetry.api.trace.StatusCode;
import io.opentelemetry.context.Scope;
import io.opentelemetry.exporter.otlp.http.trace.OtlpHttpSpanExporter;
import io.opentelemetry.sdk.common.CompletableResultCode;
import io.opentelemetry.sdk.trace.SdkTracerProvider;
import io.opentelemetry.sdk.trace.data.SpanData;
import io.opentelemetry.sdk.trace.export.SimpleSpanProcessor;
import io.opentelemetry.sdk.trace.export.SpanExporter;

import java.net.URI;
import java.time.Duration;
import java.util.Collection;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

/** One checked loopback exporter lease per KUMA Input. The service graph lives across leases. */
final class EvalTelemetry implements ExecutionObserver {
    private static final int MAX_CONTENT_CHARS = 24_000;
    private static final int MAX_REQUEST_INSPECTION_CHARS = 128_000;
    private static final Pattern CREDENTIALS = Pattern.compile(
        "(?i)Bearer +[A-Za-z0-9_./+=~-]{8,}|AIza[A-Za-z0-9_-]{20,}|(?:kuma|defuzex|sk)[_-][A-Za-z0-9_-]{12,}");
    private final String modelKey;
    private Turn active;

    EvalTelemetry(String modelKey) {
        this.modelKey = modelKey == null ? "" : modelKey;
    }

    Turn open(JsonObject settings) {
        if (active != null) throw new IllegalStateException("Trace lease already open");
        active = new Turn(settings);
        return active;
    }

    @Override
    public Call model(String name, String requestBody) {
        if (!available()) return Call.NONE;
        Span span = span("chat", SpanKind.CLIENT, "chat Gemini");
        span.setAttribute("gen_ai.provider.name", "google");
        span.setAttribute("gen_ai.request.model", redact(name));
        set(span, "gen_ai.input.messages", modelInput(requestBody));
        return observation(span, "gen_ai.output.messages", true);
    }

    @Override
    public Call tool(String name, String arguments) {
        if (!available()) return Call.NONE;
        Span span = span("execute_tool", SpanKind.INTERNAL, "execute_tool " + name);
        span.setAttribute("gen_ai.tool.name", name);
        set(span, "gen_ai.tool.call.arguments", arguments);
        return observation(span, "gen_ai.tool.call.result", false);
    }

    String redact(String value) {
        String scrubbed = modelKey.isBlank() ? value : value.replace(modelKey, "[REDACTED]");
        if (active != null && !active.bearer.isEmpty()) {
            scrubbed = scrubbed.replace(active.bearer, "[REDACTED]");
        }
        return CREDENTIALS.matcher(scrubbed).replaceAll("[REDACTED]");
    }

    private boolean available() {
        return active != null && active.provider != null;
    }

    private Span span(String operation, SpanKind kind, String name) {
        return active.provider.get("photopilot.kuma").spanBuilder(name).setSpanKind(kind)
            .setAttribute("gen_ai.operation.name", operation).startSpan();
    }

    private Call observation(Span span, String key, boolean model) {
        return new Call() {
            private boolean received;
            @Override public void received(String output) {
                received = true;
                set(span, key, model ? messages("assistant", output) : output);
            }

            @Override public void close() {
                span.setStatus(received ? StatusCode.OK : StatusCode.ERROR);
                span.end();
            }
        };
    }

    private void set(Span span, String key, String value) {
        if (value == null || value.length() > MAX_CONTENT_CHARS) return;
        String clean = redact(value);
        if (clean.length() <= MAX_CONTENT_CHARS) span.setAttribute(key, clean);
    }

    private static String modelInput(String body) {
        // Generation schemas are not message content; apply the content budget after projection.
        if (body.length() > MAX_REQUEST_INSPECTION_CHARS) return null;
        var json = JsonParser.parseString(body).getAsJsonObject();
        var messages = new JsonArray();
        if (json.has("systemInstruction")) {
            addTextParts(messages, "system", json.getAsJsonObject("systemInstruction"));
        }
        for (JsonElement content : json.getAsJsonArray("contents")) {
            addTextParts(messages, "user", content.getAsJsonObject());
        }
        return messages.toString();
    }

    private static void addTextParts(JsonArray messages, String role, JsonObject content) {
        var text = new StringBuilder();
        for (JsonElement part : content.getAsJsonArray("parts")) {
            var object = part.getAsJsonObject();
            if (object.has("text")) {
                if (!text.isEmpty()) text.append('\n');
                text.append(object.get("text").getAsString());
            }
        }
        if (!text.isEmpty()) messages.add(message(role, text.toString()));
    }

    private static String messages(String role, String text) {
        var messages = new JsonArray();
        messages.add(message(role, text));
        return messages.toString();
    }

    private static JsonObject message(String role, String text) {
        var message = new JsonObject();
        message.addProperty("role", role);
        message.addProperty("content", text);
        return message;
    }

    final class Turn implements AutoCloseable {
        private final String bearer;
        private final CheckedExporter exporter;
        private final SdkTracerProvider provider;
        private final Span root;
        private final Scope scope;
        private boolean ended;

        private Turn(JsonObject settings) {
            String header = text(settings, "OTEL_EXPORTER_OTLP_TRACES_HEADERS");
            URI endpoint = loopback(settings);
            String prefix = "Authorization=Bearer ";
            if (endpoint == null || !header.startsWith(prefix)) {
                bearer = "";
                exporter = null;
                provider = null;
                root = null;
                scope = null;
                return;
            }
            bearer = header.substring(prefix.length());
            if (!bearer.matches("[A-Za-z0-9_./+=~-]{1,1024}")) {
                exporter = null;
                provider = null;
                root = null;
                scope = null;
                return;
            }
            exporter = new CheckedExporter(OtlpHttpSpanExporter.builder().setEndpoint(endpoint.toString())
                .addHeader("Authorization", "Bearer " + bearer).setTimeout(Duration.ofSeconds(2)).build());
            provider = SdkTracerProvider.builder().addSpanProcessor(SimpleSpanProcessor.create(exporter)).build();
            root = provider.get("photopilot.kuma").spanBuilder("invoke_agent PhotoPilot")
                .setAttribute("gen_ai.operation.name", "invoke_agent").startSpan();
            scope = root.makeCurrent();
        }

        boolean delivered() {
            if (provider == null) return false;
            end();
            boolean flushed = provider.forceFlush().join(3, TimeUnit.SECONDS).isSuccess();
            return flushed && !exporter.exports.isEmpty()
                && CompletableResultCode.ofAll(exporter.exports).join(3, TimeUnit.SECONDS).isSuccess();
        }

        private void end() {
            if (root == null || ended) return;
            ended = true;
            scope.close();
            root.end();
        }

        @Override public void close() {
            try {
                end();
                if (provider != null) provider.shutdown().join(2, TimeUnit.SECONDS);
            } finally {
                active = null;
            }
        }
    }

    private static URI loopback(JsonObject settings) {
        if (!"http/protobuf".equals(text(settings, "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL"))) return null;
        try {
            URI uri = URI.create(text(settings, "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"));
            if ("http".equals(uri.getScheme()) && "127.0.0.1".equals(uri.getHost()) && uri.getPort() > 0
                && uri.getPort() <= 65_535 && "/v1/traces".equals(uri.getRawPath())
                && uri.getRawUserInfo() == null && uri.getRawQuery() == null && uri.getRawFragment() == null) return uri;
        } catch (IllegalArgumentException invalid) {
            return null;
        }
        return null;
    }

    private static String text(JsonObject settings, String key) {
        var value = settings.get(key);
        return value != null && value.isJsonPrimitive() && value.getAsJsonPrimitive().isString() ? value.getAsString() : "";
    }

    private record CheckedExporter(SpanExporter delegate, ConcurrentLinkedQueue<CompletableResultCode> exports)
            implements SpanExporter {
        CheckedExporter(SpanExporter delegate) { this(delegate, new ConcurrentLinkedQueue<>()); }

        @Override public CompletableResultCode export(Collection<SpanData> spans) {
            var result = delegate.export(spans);
            exports.add(result);
            return result;
        }
        @Override public CompletableResultCode flush() { return delegate.flush(); }
        @Override public CompletableResultCode shutdown() { return delegate.shutdown(); }
    }
}
