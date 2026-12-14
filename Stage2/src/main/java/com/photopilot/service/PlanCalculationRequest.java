package com.photopilot.service;

import com.photopilot.agent.AgentContext;
import com.photopilot.agent.CalculationTool;
import com.photopilot.agent.ToolCall;
import com.photopilot.common.Result;
import com.photopilot.i18n.LocalizedMessage;
import com.photopilot.model.CalculationInput;
import com.photopilot.model.CalculationKind;

import java.util.*;
import java.util.regex.Pattern;

/** Protects explicit photography calculation requests at the F10 tool boundary. */
record PlanCalculationRequest(Set<CalculationKind> operations, boolean customCocPending, OptionalDouble cocMm,
        Map<String, Double> exposureSettings, boolean noFilter, boolean requireEv, Map<String, Double> opticalSettings,
        FilterStrength filter, Map<String, Double> framingSettings) {
    private static final Pattern COC = Pattern.compile("\\b(?:circle of confusion|coc)\\b|弥散圆");
    private static final String NUMBER = "([+-]?\\d+(?:\\.\\d+)?)";
    private static final Pattern COC_VALUE = Pattern.compile(
        "(?:" + COC + ")\\s*(?:=|:|is|of|为)?\\s*" + NUMBER + "\\s*mm\\b");
    private static final Pattern VALUE_COC = Pattern.compile(NUMBER + "\\s*mm\\s*(?:coc|circle of confusion|弥散圆)");
    private static final Pattern CUSTOM_VALUE = Pattern.compile("(?:custom|自定义)\\s*(?:" + COC_VALUE + ")");
    private static final Pattern EXCLUDED_COC = Pattern.compile(
        "(?:do not|don't|never)\\s+(?:assume|use|apply)\\s+(?:a |the |any )?(?:default )?(?:"
        + COC_VALUE + "|" + VALUE_COC + "|" + NUMBER + "\\s*mm\\s+as\\s+(?:the )?(?:" + COC + "))");
    private static final Pattern FORBIDDEN_DEFAULT = Pattern.compile(
        "without (?:a )?default|(?:do not|don't|never)\\s+(?:assume|use)\\s+(?:a |the |any )?default"
        + "|no default|不(?:要|使用|采用)默认");
    private static final Pattern WITHHELD = Pattern.compile(
        "custom|not (?:yet )?(?:supplied|provided|specified)|ask (?:me|for)|自定义");
    private static final Pattern CALCULATE = Pattern.compile(
        "\\b(?:calculate|recalculate|calculator|verify|verification|estimate|compute|check|show|include|compare)\\b|计算|验证|估算");
    private static final Pattern EXPOSURE = Pattern.compile("\\b(?:ev(?:\\s*100)?|exposure value|nd (?:filter|stops?))\\b|曝光值|减光镜");
    private static final Pattern NO_FILTER = Pattern.compile("\\b(?:without (?:a |the )?|no )(?:nd )?filter\\b");
    private static final Pattern APERTURE = Pattern.compile("\\bf\\s*/\\s*" + NUMBER);
    private static final Pattern EV = Pattern.compile("\\b(?:ev(?:\\s*100)?|exposure value)\\b|曝光值");
    private static final Pattern FOCAL = Pattern.compile("(?<![\\d./–-])" + NUMBER + "\\s*mm\\b(?!\\s*(?:sensor|[×x]))");
    private static final Pattern DISTANCE = Pattern.compile("(?<![\\d./–-])" + NUMBER + "\\s*(m|metres?|meters?|ft|feet)\\b(?!/)");
    private static final Pattern SHUTTER = Pattern.compile("(?<![\\d./])" + NUMBER + "(?:\\s*/\\s*(\\d+))?\\s*(ms|s|seconds?)\\b");
    private static final Pattern SENSOR_SIZE = Pattern.compile(
        "(?<![\\d.,])" + NUMBER + "\\s*(?:mm\\s*)?[x×]\\s*" + NUMBER + "\\s*mm\\s+sensor\\b");
    private static final Pattern SENSOR_WIDTH = Pattern.compile("(?<![\\d.,])" + NUMBER + "\\s*mm\\s+sensor(?: width)?\\b");
    private static final Pattern SPEED = Pattern.compile("(?<![\\d.,])" + NUMBER + "\\s*(km/h|m/s|mph|ft/s)\\b");
    private static final Pattern WIDTH_VALUE = Pattern.compile(
        "\\b(?:image|analysis) width (?:of |is )?" + NUMBER + "\\s*(?:pixels?|px)\\b");
    private static final Pattern VALUE_WIDTH = Pattern.compile(
        "(?<![\\d.,])" + NUMBER + "\\s*(?:pixels?|px)\\s+(?:image |analysis )?width\\b");
    private static final Pattern ISO = Pattern.compile("\\biso\\s*[:=]?\\s*(\\d+)\\b");
    private static final Pattern STOPS = Pattern.compile("(?<![\\d./])" + NUMBER + "[- ]+stops?\\b");
    private static final Pattern FACTOR = Pattern.compile("\\bfactor\\s*(?:of|=|:)?\\s*" + NUMBER + "\\b");
    private static final Pattern FILTER = Pattern.compile("\\b(?:filter|nd)\\b");

    /** A supplied strength is normalized to stops. Do not resolve contradictory descriptions by picking one. */
    record FilterStrength(OptionalDouble stops, boolean conflict) {
        static final FilterStrength NONE = new FilterStrength(OptionalDouble.empty(), false);

        static FilterStrength read(String turn) {
            if (!FILTER.matcher(turn).find()) return NONE;
            var values = new ArrayList<Double>();
            STOPS.matcher(turn).results().forEach(m -> values.add(Double.parseDouble(m.group(1))));
            FACTOR.matcher(turn).results().forEach(m -> values.add(PhotoFormulas.stopsFromFactor(Double.parseDouble(m.group(1)))));
            if (values.isEmpty()) return NONE;
            double expected = values.getFirst();
            if (values.stream().anyMatch(n -> !Double.isFinite(n) || n < 0 || Math.abs(n - expected) > 1e-8))
                return new FilterStrength(OptionalDouble.empty(), true);
            return new FilterStrength(OptionalDouble.of(expected), false);
        }

        boolean agrees(CalculationInput input) {
            if (conflict) return false;
            if (stops.isEmpty()) return true;
            var params = input.parameters();
            double actual = params.containsKey("ndStops") ? params.get("ndStops")
                : params.containsKey("ndFactor") ? PhotoFormulas.stopsFromFactor(params.get("ndFactor"))
                : params.containsKey("opticalDensity") ? PhotoFormulas.stopsFromDensity(params.get("opticalDensity")) : 0;
            return Math.abs(actual - stops.getAsDouble()) <= 1e-8;
        }
    }

    static PlanCalculationRequest inspect(String text) {
        var operations = EnumSet.noneOf(CalculationKind.class);
        boolean pending = false;
        var coc = OptionalDouble.empty();
        var exposure = new TreeMap<String, Double>();
        var optical = new TreeMap<String, Double>();
        var framing = new TreeMap<String, Double>();
        var filter = FilterStrength.NONE;
        boolean noFilter = false, requireEv = false;
        for (String turn : text.toLowerCase(Locale.ROOT).split("\\R\\Rclarification:\\s*")) {
            if (COC.matcher(turn).find()) {
                var values = java.util.stream.Stream.of(COC_VALUE, VALUE_COC)
                    .flatMap(pattern -> pattern.matcher(turn).results())
                    .map(match -> Double.parseDouble(match.group(1))).distinct().limit(2).toList();
                if (values.size() > 1 || EXCLUDED_COC.matcher(turn).find()
                        || FORBIDDEN_DEFAULT.matcher(turn).find() && !CUSTOM_VALUE.matcher(turn).find()) {
                    pending = true;
                    coc = OptionalDouble.empty();
                } else if (!values.isEmpty()) {
                    coc = OptionalDouble.of(values.getFirst());
                    pending = false;
                } else if (WITHHELD.matcher(turn).find()) {
                    pending = true;
                    coc = OptionalDouble.empty();
                }
            }
            var strength = FilterStrength.read(turn);
            if (strength.conflict() || strength.stops().isPresent()) filter = strength;
            if (!CALCULATE.matcher(turn).find()) continue;
            if (EXPOSURE.matcher(turn).find() || strength.stops().isPresent() || strength.conflict()) {
                operations.add(CalculationKind.EXPOSURE_ND);
                requireEv |= EV.matcher(turn).find();
                noFilter = NO_FILTER.matcher(turn).find();
                // Do not turn an A/B comparison into a single required setting.
                single(APERTURE, turn).ifPresent(m -> exposure.put("aperture", Double.parseDouble(m.group(1))));
                single(ISO, turn).ifPresent(m -> exposure.put("iso", Double.parseDouble(m.group(1))));
                readShutter(turn, exposure);
            }
            if (turn.matches("(?s).*(?:\\bdepth[- ]of[- ]field\\b|\\bdof\\b|景深).*")) operations.add(CalculationKind.DEPTH_OF_FIELD);
            if (turn.matches("(?s).*(?:\\bhyperfocal\\b|超焦距).*")) operations.add(CalculationKind.HYPERFOCAL);
            if (turn.matches("(?s).*(?:\\bfield of view\\b|\\bfov\\b|视场角).*")) operations.add(CalculationKind.FIELD_OF_VIEW);
            if (turn.matches("(?s).*(?:\\bmotion blur\\b|运动模糊).*")) operations.add(CalculationKind.MOTION_BLUR);
            if (operations.contains(CalculationKind.FIELD_OF_VIEW) || operations.contains(CalculationKind.MOTION_BLUR)) {
                readFraming(turn, framing);
            }
            if (turn.matches("(?s).*\\b(?:storage|card capacity)\\b.*")) operations.add(CalculationKind.STORAGE);
            if (turn.matches("(?s).*\\b(?:battery capacity|battery count|batteries)\\b.*")) operations.add(CalculationKind.BATTERY_CAPACITY);
            if (operations.contains(CalculationKind.DEPTH_OF_FIELD) || operations.contains(CalculationKind.HYPERFOCAL)) {
                // Exclude named CoC dimensions. Bind only an unambiguous setting, never infer a choice between alternatives.
                String optics = VALUE_COC.matcher(COC_VALUE.matcher(turn).replaceAll(" ")).replaceAll(" ");
                single(FOCAL, optics).ifPresent(m -> optical.put("focalLength", Double.parseDouble(m.group(1))));
                single(APERTURE, optics).ifPresent(m -> optical.put("aperture", Double.parseDouble(m.group(1))));
                single(DISTANCE, optics).ifPresent(m -> optical.put("distance", Double.parseDouble(m.group(1))
                    * (m.group(2).startsWith("f") ? 0.3048 : 1)));
            }
        }
        return new PlanCalculationRequest(Set.copyOf(operations), pending, coc, Map.copyOf(exposure), noFilter,
            requireEv, Map.copyOf(optical), filter, Map.copyOf(framing));
    }

    private static void readShutter(String text, Map<String, Double> settings) {
        single(SHUTTER, text).ifPresent(m -> {
            double seconds = Double.parseDouble(m.group(1));
            if (m.group(2) != null) seconds /= Double.parseDouble(m.group(2));
            settings.put("shutter", m.group(3).equals("ms") ? seconds / 1000 : seconds);
        });
    }

    /** An optional calculator field becomes binding when the user specifies it. Never round pixel counts. */
    private static void readFraming(String text, Map<String, Double> settings) {
        single(SENSOR_SIZE, text).ifPresent(m -> {
            settings.put("sensorWidth", Double.parseDouble(m.group(1)));
            settings.put("sensorHeight", Double.parseDouble(m.group(2)));
        });
        String rest = SENSOR_SIZE.matcher(text).replaceAll(" ");
        single(SENSOR_WIDTH, rest).ifPresent(m -> settings.put("sensorWidth", Double.parseDouble(m.group(1))));
        String optics = VALUE_COC.matcher(COC_VALUE.matcher(rest).replaceAll(" ")).replaceAll(" ");
        single(FOCAL, optics).ifPresent(m -> settings.put("focalLength", Double.parseDouble(m.group(1))));
        single(DISTANCE, text).ifPresent(m -> settings.put("distance", Double.parseDouble(m.group(1))
            * (m.group(2).startsWith("f") ? 0.3048 : 1)));
        single(SPEED, text).ifPresent(m -> settings.put("speed", Double.parseDouble(m.group(1)) * switch (m.group(2)) {
            case "km/h" -> 1 / 3.6;
            case "mph" -> 0.44704;
            case "ft/s" -> 0.3048;
            default -> 1;
        }));
        single(WIDTH_VALUE, text).or(() -> single(VALUE_WIDTH, text))
            .ifPresent(m -> settings.put("imageWidth", Double.parseDouble(m.group(1))));
        readShutter(text, settings);
    }

    private static Optional<java.util.regex.MatchResult> single(Pattern pattern, String text) {
        var matches = pattern.matcher(text).results().limit(2).toList();
        return matches.size() == 1 ? Optional.of(matches.getFirst()) : Optional.empty();
    }

    /** A revision can request a new calculation. A prior custom CoC restriction survives unrelated edits. */
    static PlanCalculationRequest revision(String brief, String change) {
        var current = inspect(change);
        if (current.customCocPending || current.cocMm.isPresent()) return current;
        var original = inspect(brief);
        return new PlanCalculationRequest(current.operations, original.customCocPending, original.cocMm,
            current.exposureSettings, current.noFilter, current.requireEv, current.opticalSettings, current.filter,
            current.framingSettings);
    }

    String instructions() {
        var instructions = new StringBuilder();
        if (!operations.isEmpty()) instructions.append("\nConfirmed calculation requests: ")
            .append(operations.stream().sorted().toList()).append(". Use these operations before finishing.");
        if (!exposureSettings.isEmpty()) instructions.append("\nExplicit exposure settings (shutter in seconds): ")
            .append(new TreeMap<>(exposureSettings)).append('.');
        if (customCocPending) instructions.append("\nThe custom circle of confusion is missing. Ask for it and omit its results.");
        if (filter.conflict()) instructions.append("\nThe filter strengths conflict. Ask which strength to use before calculating.");
        filter.stops().ifPresent(value -> instructions.append("\nRequested filter strength in stops: ").append(value).append('.'));
        if (!opticalSettings.isEmpty()) instructions.append("\nExplicit optical settings (mm focal length, m distance): ")
            .append(new TreeMap<>(opticalSettings)).append('.');
        if (!framingSettings.isEmpty()) instructions.append("\nExplicit framing inputs (mm, m, m/s, s, px): ")
            .append(new TreeMap<>(framingSettings)).append('.');
        cocMm.ifPresent(value -> instructions.append("\nExplicit circle of confusion in mm: ").append(value).append('.'));
        return instructions.toString();
    }

    Result<ToolCall> check(ToolCall call) {
        if (!call.toolName().equals("calculation")) return Result.success(call);
        var decoded = CalculationTool.input(call.argumentsJson());
        if (!decoded.isSuccess()) return Result.failure(decoded);
        var input = decoded.value().orElseThrow();
        var valid = input.validate();
        if (!valid.isSuccess()) return Result.failure(valid);
        var kind = input.operation();
        if (!operations.isEmpty() && !operations.contains(kind))
            return Result.failure("The requested calculation uses " + operations.stream().sorted().toList() + ". Do not substitute " + kind + ".");
        if (kind == CalculationKind.DEPTH_OF_FIELD || kind == CalculationKind.HYPERFOCAL) {
            if (customCocPending)
                return Result.failure("Ask for the custom circle of confusion. No default was authorized for this calculation.");
            if (cocMm.isPresent() && !matches(input, "coc", cocMm.getAsDouble()))
                return Result.failure("Use the specified circle of confusion.");
            for (var setting : opticalSettings.entrySet()) {
                if (kind == CalculationKind.HYPERFOCAL && setting.getKey().equals("distance")) continue;
                if (!matches(input, setting.getKey(), setting.getValue()))
                    return Result.failure("Check the requested optical setting: " + setting.getKey() + ". Ask if it is invalid.");
            }
        }
        if (kind == CalculationKind.FIELD_OF_VIEW || kind == CalculationKind.MOTION_BLUR) {
            for (var setting : framingSettings.entrySet()) {
                String key = setting.getKey();
                if (kind == CalculationKind.FIELD_OF_VIEW && Set.of("shutter", "speed", "imageWidth").contains(key)) continue;
                if (kind == CalculationKind.MOTION_BLUR && key.equals("sensorHeight")) continue;
                if (!matches(input, key, setting.getValue()))
                    return Result.failure("Check the requested framing setting: " + key + ". Ask if it is invalid.");
            }
        }
        if (kind == CalculationKind.EXPOSURE_ND) {
            if (!filter.agrees(input))
                return Result.failure("Check the specified ND strength. Ask before choosing between conflicting values.");
            if (requireEv && !input.parameters().keySet().containsAll(Set.of("aperture", "iso")))
                return Result.failure("EV verification needs aperture, shutter and ISO. An ND adjustment alone cannot verify EV.");
            for (var setting : exposureSettings.entrySet())
                if (!matches(input, setting.getKey(), setting.getValue()))
                    return Result.failure("Use the requested exposure setting: " + setting.getKey() + ".");
            if (noFilter && (input.parameters().getOrDefault("ndStops", 0d) != 0 || input.parameters().getOrDefault("ndFactor", 1d) != 1
                    || input.parameters().getOrDefault("opticalDensity", 0d) != 0))
                return Result.failure("No ND filter was requested.");
        }
        return Result.success(call);
    }

    private static boolean matches(CalculationInput input, String key, double expected) {
        if (key.equals("imageWidth")) return input.parameters().containsKey(key) && input.parameters().get(key) == expected;
        return input.parameters().containsKey(key) && Double.isFinite(expected)
            && Math.abs(CalculationValidation.value(input, key) - expected) <= Math.abs(expected) * 1e-9;
    }

    /** Only a successful exchange on this turn can satisfy a new request. Earlier saved results do not count. */
    List<LocalizedMessage> missing(List<AgentContext.ToolExchange> tools) {
        var remaining = EnumSet.noneOf(CalculationKind.class);
        remaining.addAll(operations);
        for (var exchange : tools) if (exchange.succeeded() && exchange.tool().equals("calculation"))
            CalculationTool.input(exchange.arguments()).value().ifPresent(input -> remaining.remove(input.operation()));
        return remaining.stream().map(kind -> LocalizedMessage.of("plan.missing.calculation", kind.name())).toList();
    }
}
