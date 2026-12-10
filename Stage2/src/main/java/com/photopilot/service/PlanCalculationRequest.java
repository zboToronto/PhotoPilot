package com.photopilot.service;

import com.google.gson.JsonObject;
import com.photopilot.agent.CalculationTool;
import com.photopilot.agent.ToolCall;
import com.photopilot.common.Result;
import com.photopilot.model.CalculationKind;

import java.util.EnumSet;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

/** Protects explicit photography calculation requests at the F10 tool boundary. */
record PlanCalculationRequest(Set<CalculationKind> operations, boolean customCocPending, JsonObject exposureSettings) {
    private static final Pattern COC = Pattern.compile("\\b(?:circle of confusion|coc)\\b|弥散圆");
    private static final Pattern COC_VALUE = Pattern.compile(
        "(?:(?:circle of confusion|coc|弥散圆)\\s*(?:=|:|is|of|为)?\\s*\\d|\\d+(?:\\.\\d+)?\\s*mm\\s*(?:coc|circle of confusion))");
    private static final Pattern WITHHELD = Pattern.compile(
        "custom|not (?:yet )?(?:supplied|provided|specified)|without (?:a )?default|(?:do not|don't|never)\\s+(?:assume|use)\\s+(?:a |the |any )?default"
        + "|no default|ask (?:me|for)|自定义|不(?:要|使用|采用)默认");
    private static final Pattern CALCULATE = Pattern.compile(
        "\\b(?:calculate|calculator|verify|verification|estimate|compute|check|show|include|compare)\\b|计算|验证|估算");
    private static final Pattern EXPOSURE = Pattern.compile("\\b(?:ev\\s*100|exposure value|nd (?:filter|stops?))\\b|曝光值|减光镜");
    private static final Pattern APERTURE = Pattern.compile("\\bf\\s*/\\s*(\\d+(?:\\.\\d+)?)");
    private static final Pattern SHUTTER = Pattern.compile("(?<![\\d./])(\\d+(?:\\.\\d+)?(?:\\s*/\\s*\\d+)?)\\s*(ms|s|seconds?)\\b");
    private static final Pattern ISO = Pattern.compile("\\biso\\s*[:=]?\\s*(\\d+)\\b");

    static PlanCalculationRequest inspect(String text) {
        var operations = EnumSet.noneOf(CalculationKind.class);
        boolean customCocPending = false;
        var exposure = new JsonObject();
        for (String turn : text.toLowerCase(Locale.ROOT).split("\\R\\Rclarification:\\s*")) {
            if (COC.matcher(turn).find()) {
                if (COC_VALUE.matcher(turn).find()) customCocPending = false;
                else if (WITHHELD.matcher(turn).find()) customCocPending = true;
            }
            if (!CALCULATE.matcher(turn).find()) continue;
            if (EXPOSURE.matcher(turn).find()) {
                operations.add(CalculationKind.EXPOSURE_ND);
                var settings = exposure(turn);
                // A follow-up can update any explicitly stated exposure setting.
                settings.entrySet().forEach(entry -> exposure.add(entry.getKey(), entry.getValue()));
            }
            if (turn.matches("(?s).*(?:\\bdepth[- ]of[- ]field\\b|\\bdof\\b|景深).*")) operations.add(CalculationKind.DEPTH_OF_FIELD);
            if (turn.matches("(?s).*(?:\\bhyperfocal\\b|超焦距).*")) operations.add(CalculationKind.HYPERFOCAL);
            if (turn.matches("(?s).*(?:\\bfield of view\\b|\\bfov\\b|视场角).*")) operations.add(CalculationKind.FIELD_OF_VIEW);
            if (turn.matches("(?s).*(?:\\bmotion blur\\b|运动模糊).*")) operations.add(CalculationKind.MOTION_BLUR);
            if (turn.matches("(?s).*\\b(?:storage|card capacity)\\b.*")) operations.add(CalculationKind.STORAGE);
            if (turn.matches("(?s).*\\b(?:battery capacity|battery count|batteries)\\b.*")) operations.add(CalculationKind.BATTERY_CAPACITY);
        }
        return new PlanCalculationRequest(Set.copyOf(operations), customCocPending, exposure);
    }

    private static JsonObject exposure(String turn) {
        var values = new JsonObject();
        var aperture = APERTURE.matcher(turn);
        if (aperture.find() && !aperture.find()) {
            aperture.reset().find();
            values.addProperty("apertureFNumber", aperture.group(1));
        }
        var shutter = SHUTTER.matcher(turn);
        if (shutter.find() && !shutter.find()) {
            shutter.reset().find();
            values.addProperty("shutter", shutter.group(1) + " " + shutter.group(2));
        }
        var iso = ISO.matcher(turn);
        if (iso.find() && !iso.find()) {
            iso.reset().find();
            values.addProperty("iso", iso.group(1));
        }
        return values;
    }

    String instructions() {
        var instructions = new StringBuilder();
        if (!operations.isEmpty()) instructions.append("\nConfirmed calculation requests: ")
            .append(operations.stream().sorted().toList()).append(". Use these operations before finishing.");
        if (!exposureSettings.isEmpty()) instructions.append("\nExplicit exposure settings: ").append(exposureSettings).append('.');
        if (customCocPending) instructions.append("\nThe custom circle of confusion is missing. Ask for it and omit its results.");
        return instructions.toString();
    }

    Result<ToolCall> check(ToolCall call) {
        if (!call.toolName().equals("calculation")) return Result.success(call);
        var decoded = CalculationTool.input(call.argumentsJson());
        if (!decoded.isSuccess()) return Result.failure(decoded);
        var kind = decoded.value().orElseThrow().operation();
        if (customCocPending && (kind == CalculationKind.DEPTH_OF_FIELD || kind == CalculationKind.HYPERFOCAL))
            return Result.failure("Ask for the custom circle of confusion. No default was authorized for this calculation.");
        if (!operations.isEmpty() && !operations.contains(kind))
            return Result.failure("The requested calculation uses " + operations.stream().sorted().toList() + "; do not substitute " + kind + ".");
        return Result.success(call);
    }
}
