package com.photopilot.evaluation;

import com.photopilot.application.LoadoutPresentation;
import com.photopilot.application.PhotoPilotFacade;
import com.photopilot.application.PlanPresentation;
import com.photopilot.application.RequirementForm;
import com.photopilot.common.Result;
import com.photopilot.i18n.LocalizationService;
import com.photopilot.model.Camera;
import com.photopilot.model.Equipment;
import com.photopilot.model.EquipmentRequirementProfile;
import com.photopilot.model.Lens;
import com.photopilot.model.PhotographySession;
import com.photopilot.model.ShootRequirement;
import com.photopilot.service.PlanPreview;
import com.photopilot.service.PlanningService;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/** Text access to the same approval and planning services used by the desktop. */
final class PhotoPilotEvalSession {
    private static final String ACTIONS = "Use Brief: <description>, Clarify: <answers>, confirm brief, "
        + "propose gear needs, confirm gear needs, replace gear needs, match owned gear, generate plan, Revise plan: <change>, "
        + "approve plan, reject draft, or status.";
    private static final Set<String> STANDALONE_ACTIONS = Set.of("status", "confirm brief", "propose gear needs",
        "confirm gear needs", "replace gear needs", "match owned gear", "generate plan", "approve plan", "reject draft");

    private final PhotoPilotFacade app;
    private final LocalizationService language;
    private final UUID sessionId;
    private Pending<ShootRequirement> brief;
    private Pending<EquipmentRequirementProfile> needs;
    private PlanPreview plan;

    private record Pending<T>(PhotographySession expected, T draft) { }

    PhotoPilotEvalSession(PhotoPilotFacade app, LocalizationService language) {
        this.app = app;
        this.language = language;
        for (Equipment item : syntheticKit()) {
            app.inventory().add(item, true).value().orElseThrow();
        }
        sessionId = app.createSession("KUMA synthetic photography session", LocalDate.of(2027, 5, 16))
            .value().orElseThrow().id();
    }

    String answer(String raw) {
        String input = raw.strip();
        String action = input.toLowerCase(Locale.ROOT);
        return switch (action) {
            case "status" -> status();
            case "confirm brief" -> confirmBrief();
            case "propose gear needs" -> proposeNeeds();
            case "confirm gear needs" -> confirmNeeds(false);
            case "replace gear needs" -> confirmNeeds(true);
            case "match owned gear" -> matchGear();
            case "generate plan" -> preview("");
            case "approve plan" -> approvePlan();
            case "reject draft" -> rejectDraft();
            default -> textRequest(input, action);
        };
    }

    private String textRequest(String input, String action) {
        if (action.startsWith("brief:")) return draftBrief(input.substring("brief:".length()).strip(), false);
        if (action.startsWith("clarify:")) return draftBrief(input.substring("clarify:".length()).strip(), true);
        if (action.startsWith("revise plan:")) {
            String change = input.substring("revise plan:".length()).strip();
            return change.isEmpty() ? "Describe the plan change. " + ACTIONS : preview(change);
        }
        if (input.isEmpty()) return ACTIONS;
        // A command with a trailing payload is neither a standalone action nor an implicit shoot description.
        if (STANDALONE_ACTIONS.contains(action.lines().findFirst().orElse("").strip())) return ACTIONS;
        var stored = app.sessions().open(sessionId);
        if (!stored.isSuccess()) return refused(stored);
        if (brief == null && stored.value().orElseThrow().requirements().isEmpty()) return draftBrief(input, false);
        return ACTIONS;
    }

    private String draftBrief(String text, boolean clarification) {
        if (clarification && brief == null) return "There is no requirement draft to clarify. " + ACTIONS;
        var stored = app.sessions().open(sessionId);
        if (!stored.isSuccess()) return refused(stored);
        var expected = clarification ? brief.expected() : stored.value().orElseThrow();
        if (!expected.revision().equals(stored.value().orElseThrow().revision())) {
            return "The session changed after this draft. Start a new brief.";
        }
        // Starting a new draft retires older dependent approvals, including when the replacement fails.
        if (!text.isBlank()) {
            clearPlan();
            needs = null;
        }
        var result = clarification ? app.planning().clarify(sessionId, brief.draft(), text) : app.parse(sessionId, text);
        if (!result.isSuccess()) {
            if (brief == null || text.isBlank()) return refused(result);
            if (!clarification) brief.draft().markClarificationPending();
            return refused(result) + "\n" + describeBrief("Retained draft (unsaved).", brief.draft());
        }
        brief = new Pending<>(expected, result.value().orElseThrow());
        return describeBrief(brief.draft().clarificationProblem().isPresent()
            ? "Requirement draft needs review." : "Requirement draft awaiting confirmation.", brief.draft());
    }

    private String confirmBrief() {
        if (brief == null) return "There is no requirement draft to confirm. " + ACTIONS;
        var result = app.planning().confirm(brief.expected(), brief.draft());
        if (!result.isSuccess()) return refused(result);
        brief = null;
        needs = null;
        clearPlan();
        return describeBrief("Confirmed requirement saved.", result.value().orElseThrow());
    }

    private String describeBrief(String heading, ShootRequirement requirement) {
        List<String> lines = new ArrayList<>(RequirementForm.describe(requirement, language));
        if (!requirement.confirmed()) {
            requirement.clarificationProblem().ifPresent(issue -> lines.add("Confirmation blocked. " + issue.render(language)));
            requirement.clarificationQuestions().forEach(question -> lines.add("Clarification: " + question));
            if (!requirement.reviewFields().isEmpty()) {
                lines.add("Fields to review: " + String.join(", ", new java.util.TreeSet<>(requirement.reviewFields())));
            }
        }
        return heading + "\n" + String.join("\n", lines);
    }

    private String proposeNeeds() {
        if (brief != null) return "Confirm or reject the requirement draft first.";
        var stored = app.sessions().open(sessionId);
        if (!stored.isSuccess()) return refused(stored);
        clearPlan();
        needs = null;
        var result = app.planning().proposeNeeds(sessionId);
        if (!result.isSuccess()) return refused(result);
        var proposal = result.value().orElseThrow();
        needs = new Pending<>(stored.value().orElseThrow(), proposal.profile());
        var lines = new ArrayList<String>();
        lines.add(replacingNeeds() ? "Gear needs replacement awaiting review. Use replace gear needs or reject draft."
            : "Gear needs draft awaiting confirmation.");
        for (var need : proposal.profile().needs()) {
            lines.add(need.capability() + (need.hardConstraint() ? " (required)" : " (preference)")
                + need.minimum().map(value -> " minimum " + value + " " + need.unit()).orElse("")
                + need.maximum().map(value -> " maximum " + value + " " + need.unit()).orElse(""));
        }
        lines.addAll(proposal.profile().tradeOffs());
        lines.addAll(proposal.clarificationQuestions());
        if (!proposal.missingFields().isEmpty()) lines.add("Missing details: " + String.join(", ", proposal.missingFields()));
        if (!proposal.unsupportedNeeds().isEmpty()) lines.add("Unsupported needs: " + String.join(", ", proposal.unsupportedNeeds()));
        proposal.adjustments().forEach(message -> lines.add(message.render(language)));
        proposal.environmentNotes().forEach(message -> lines.add(message.render(language)));
        return String.join("\n", lines);
    }

    private boolean replacingNeeds() {
        return needs != null && needs.expected().profile().filter(EquipmentRequirementProfile::reviewed).isPresent();
    }

    private String confirmNeeds(boolean replace) {
        if (needs == null) return "There is no gear needs draft to confirm.";
        if (replace && !replacingNeeds()) return "There is no stored profile to replace. Use confirm gear needs.";
        if (!replace && replacingNeeds()) return "Stored profile unchanged. Use replace gear needs or reject draft.";
        var result = app.planning().confirmProfile(needs.expected(), needs.draft(), replace);
        if (!result.isSuccess()) return refused(result);
        needs = null;
        clearPlan();
        return replace ? "Reviewed gear needs replaced." : "Reviewed gear needs saved.";
    }

    private String matchGear() {
        if (brief != null || needs != null) return "Confirm or reject pending drafts before matching gear.";
        var result = app.planning().matchGear(sessionId, "portability");
        if (!result.isSuccess()) return refused(result);
        var report = result.value().orElseThrow();
        var lines = new ArrayList<>(LoadoutPresentation.summary(report, language));
        report.recommendations().stream().limit(LoadoutPresentation.SHOWN)
            .forEach(candidate -> lines.addAll(LoadoutPresentation.candidate(candidate, language)));
        lines.addAll(LoadoutPresentation.rejections(report, language));
        return "Synthetic owned inventory\n" + String.join("\n", lines);
    }

    private String preview(String change) {
        if (brief != null || needs != null) return "Confirm or reject pending drafts before planning.";
        // A bare approval must always refer to the last successful request, never a superseded preview.
        clearPlan();
        var result = change.isEmpty() ? app.planning().generatePreview(sessionId)
            : app.planning().revisePreview(sessionId, change);
        if (!result.isSuccess()) return refused(result);
        plan = result.value().orElseThrow();
        var lines = new ArrayList<String>();
        lines.add(plan.approvable() ? "Plan preview awaiting approval." : "Plan preview is not approvable.");
        lines.add(PlanPresentation.heading(plan.plan(), language));
        for (String section : PlanPresentation.SECTIONS) lines.addAll(PlanPresentation.section(plan.plan(), section, language));
        lines.addAll(PlanPresentation.validation(plan, language));
        lines.addAll(PlanPresentation.evidence(plan, language));
        lines.addAll(PlanPresentation.comparison(plan, language));
        return String.join("\n", lines);
    }

    private String approvePlan() {
        if (plan == null) return "There is no issued plan preview to approve.";
        var result = app.planning().approve(sessionId, plan.plan());
        if (!result.isSuccess()) return refused(result);
        plan = null;
        return "Plan approved and saved. Revision " + result.value().orElseThrow().revision() + ".";
    }

    private String rejectDraft() {
        if (brief == null && needs == null && plan == null) return "There is no pending draft.";
        clearPlan();
        brief = null;
        needs = null;
        return "Pending draft rejected.";
    }

    private void clearPlan() {
        if (plan != null) app.planning().reject(sessionId, plan.plan());
        plan = null;
    }

    private String status() {
        var result = app.sessions().open(sessionId);
        if (!result.isSuccess()) return refused(result);
        var session = result.value().orElseThrow();
        var lines = new ArrayList<String>();
        lines.add("Session " + session.id() + ". State: " + session.status() + ".");
        lines.add("Synthetic owned inventory: Field Body; Field Zoom 100–400 mm.");
        lines.add("Confirmed requirement: " + (session.requirements().isPresent() ? "yes" : "no") + ".");
        boolean reviewed = session.profile().filter(EquipmentRequirementProfile::reviewed).isPresent();
        boolean usable = PlanningService.usableProfile(session).isSuccess();
        lines.add("Reviewed gear profile: " + (reviewed ? "yes" : "no") + ".");
        lines.add("Stored gear profile: " + (!reviewed ? "none" : usable ? "current" : "stale") + ".");
        lines.add("Gear profile usable: " + (usable ? "yes" : "no") + ".");
        lines.add("Pending profile replacement: " + (replacingNeeds() ? "yes" : "no") + ".");
        if (reviewed && !usable) lines.add("Review new gear needs before matching or planning.");
        lines.add("Approved plan revisions: " + session.plans().size() + ".");
        lines.add("Pending draft: " + (brief != null ? "requirement" : needs != null ? "gear needs" : plan != null ? "plan" : "none") + ".");
        session.requirements().ifPresent(requirement -> lines.addAll(RequirementForm.describe(requirement, language)));
        if (brief != null) lines.add(describeBrief("Current draft (unsaved).", brief.draft()));
        return String.join("\n", lines);
    }

    private String refused(Result<?> result) {
        return "Request could not be completed. " + String.join("\n", result.errors(language));
    }

    private static List<Equipment> syntheticKit() {
        var camera = new Camera(UUID.randomUUID(), "Training", "Field Body", 1, Optional.of(650.0), Set.of(),
            Map.of(), Optional.empty(), "Sony E", Optional.of(35.9), Optional.of(24.0), Set.of("NP-FZ100"),
            Set.of("SD"), Optional.of(24.0), Optional.of(12.0), Optional.of(true), Set.of("AF-C"));
        var lens = new Lens(UUID.randomUUID(), "Training", "Field Zoom 100–400 mm", 1, Optional.of(1100.0),
            Set.of(), Map.of(), Optional.empty(), "Sony E", 100, 400, 5.6,
            Optional.of(77.0), Optional.of(true), Optional.of(true));
        return List.of(camera, lens);
    }
}
