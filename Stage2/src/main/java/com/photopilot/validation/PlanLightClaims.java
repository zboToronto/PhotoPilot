package com.photopilot.validation;

import com.photopilot.command.ShootPlan;
import com.photopilot.i18n.EnglishMessages;
import com.photopilot.model.EnvironmentAssessment;
import com.photopilot.model.ShootingWindow;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/** Bounded check for assertions in generated prose, independent of a window's declared light category. */
final class PlanLightClaims {
    private PlanLightClaims() { }

    private static final Pattern CLAUSE = Pattern.compile(
        "[.!?;\\n。！？；]|\\b(?:but|however|and|yet)\\b(?! (?:verified|confirmed|guaranteed))|但是|然而");
    private static final Pattern CONDITIONAL = Pattern.compile(
        "\\b(?:if|unless|assuming|assume|assumption|may(?!\\s+\\d)|might|could|possibly|possible|uncertain|unverified|unconfirmed"
        + "|unknown|conditional|subject to|depending on|not (?:yet )?(?:verified|confirmed|guaranteed|known|assured)"
        + "|cannot (?:verify|confirm|guarantee)|verify on site|check for|no (?:daylight|sunlight|sunshine) is guaranteed"
        + "|no guaranteed (?:daylight|sunlight|sunshine))\\b|如果|假设|可能|尚未|未经|未确认|未验证|不确定|无法确认|视情况");
    private static final Pattern CONDITION_PREFIX = Pattern.compile("^\\s*(?:if\\b|unless\\b|assuming\\b|如果|若|假设)");
    private static final Pattern CERTAINTY = Pattern.compile(
        "\\b(?:verified|confirmed|guaranteed|assured|certain|definitely|will (?:be|have|provide)|throughout|all day"
        + "|entire (?:session|shoot)|is available|is present|is sufficient|is ideal|is assured)\\b|确认|保证|确定|已验证|全程|一定");
    private static final Pattern DAY = Pattern.compile("\\bdaylight\\b(?![- ](?:saving|savings|white balance|wb|preset|mode))|日光|白昼");
    private static final Pattern IN_DAY = Pattern.compile(
        "\\b(?:in|during|with|under|expect|provides?|offers?|enjoy|ensures?) (?:full |bright |ample |natural )?daylight\\b"
        + "|\\b(?:bright|full|ample|enough) daylight\\b|\\bdaylight (?:conditions|lasts|covers|provides|allows)\\b|日光充足");
    private static final Pattern IN_SUN = Pattern.compile("\\b(?:in|under|with) (?:bright |strong |full )?(?:sunlight|sunshine|direct sun)\\b");
    private static final Pattern WEATHER = Pattern.compile("\\b(?:sunlight|sunshine|sunny|clear skies|direct sun|rain-free)\\b|阳光|晴天");
    private static final Pattern GOLDEN = Pattern.compile("golden[- ]hour|黄金时刻");
    private static final Pattern BLUE = Pattern.compile("blue[- ]hour|蓝调时刻");

    static boolean unsupported(ShootPlan plan, Optional<EnvironmentAssessment> assessment, String request) {
        // Revision explanations follow a verbatim user request. The request itself is not a provider observation.
        String change = plan.changeSummary();
        if (!request.isEmpty()) {
            String prefix = EnglishMessages.text("plan.changeRequest", request);
            if (change.startsWith(prefix)) change = change.substring(prefix.length());
        }
        var prose = Stream.of(List.of(plan.summary(), change), plan.strategy().values(), plan.shotPriorities(),
            plan.preparation(), plan.checklist(), plan.equipmentNotes(), plan.tradeOffs(), plan.limitations());
        if (prose.flatMap(values -> values.stream()).anyMatch(text -> unsupported(text, plan.windows(), assessment))) return true;
        return plan.windows().stream().anyMatch(window -> unsupported(window.conditions(), List.of(window), assessment));
    }

    private static boolean unsupported(String text, List<ShootingWindow> windows, Optional<EnvironmentAssessment> assessment) {
        for (String sentence : CLAUSE.split(text.toLowerCase(Locale.ROOT))) {
            // Keep an introductory condition attached to the advice it qualifies.
            if (CONDITION_PREFIX.matcher(sentence).find()) continue;
            if (unsupportedClause(sentence, windows, assessment)) return true;
        }
        return false;
    }

    private static boolean unsupportedClause(String sentence, List<ShootingWindow> windows, Optional<EnvironmentAssessment> assessment) {
        for (String clause : sentence.split("[,，]")) {
            if (CONDITIONAL.matcher(clause).find()) continue;
            boolean stated = CERTAINTY.matcher(clause).find();
            // Solar times establish daylight, never cloud-free skies or unobstructed sun.
            if (stated && WEATHER.matcher(clause).find() || IN_SUN.matcher(clause).find()) return true;
            if (DAY.matcher(clause).find() && (stated || IN_DAY.matcher(clause).find())
                    && !supported("daylight", windows, assessment)) return true;
            if (stated && GOLDEN.matcher(clause).find() && !supported("goldenHour", windows, assessment)) return true;
            if (stated && BLUE.matcher(clause).find() && !supported("blueHour", windows, assessment)) return true;
        }
        return false;
    }

    private static boolean supported(String light, List<ShootingWindow> windows, Optional<EnvironmentAssessment> evidence) {
        // Only the applicable, freshness-filtered F09 view may support a claim about the whole schedule.
        return !windows.isEmpty() && evidence.isPresent() && windows.stream().allMatch(window ->
            FeasibilityValidator.lightProblem(window, evidence.get(), light).isEmpty());
    }
}
