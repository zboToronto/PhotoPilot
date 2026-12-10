package com.photopilot.service;

import com.photopilot.agent.*;
import com.photopilot.common.Result;
import com.photopilot.model.*;
import com.photopilot.repository.JsonSessionRepository;
import com.photopilot.session.SessionFixtures;
import com.photopilot.state.*;
import java.nio.file.Path;
import java.time.Instant;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

/** F11 "compare with previous sessions": figures of earlier shoots may be cited only from their saved EXIF facts. */
class ReviewHistoryCitationTest {
    @TempDir Path root;
    static final String CURRENT = "{\"usablePhotos\":12}";

    static <T> T ok(Result<T> result) { assertTrue(result.isSuccess(), () -> result.errors().toString()); return result.value().orElseThrow(); }

    /** Earlier Reviewed session: 400 mm on 3 of 4 photos, ISO 1600; its saved advice mentions 1/3200 s. */
    static PhotographySession earlier() {
        var completed = SessionFixtures.linked(new CompletedState(), List.of(), false);
        var stats = new ExifStatistics(4, 4, Map.of(), Map.of(400.0, 3, 200.0, 1), Map.of(), Map.of(8.0, 4), Map.of(1600, 3, 800, 1), Map.of(), Map.of(), List.of("Fixture evidence"));
        var review = new PostShootReview(UUID.randomUUID(), Instant.parse("2026-10-20T18:00:00Z"), stats, completed.plans().getFirst().id(), 1, List.of(),
            List.of("Try 1/3200 s on banking passes"), List.of("Fixture"), Optional.empty(), "Summary", List.of(), List.of(), List.of(), List.of(), List.of(), PostShootReview.SAVED);
        return ok(ok(completed.appendReview(review)).apply(SessionEvent.REVIEW_SAVED));
    }

    @Test void earlierSessionsAreComparedOnlyThroughTheirSavedExifFactsNeverThroughEarlierAdvice() {
        var sessions = new JsonSessionRepository(root.resolve("s"));
        var current = ok(sessions.insert(SessionFixtures.linked(new DraftState(), List.of(), false)));
        ok(sessions.insert(earlier()));
        String reply = "{\"step\":\"final\",\"result\":{\"summary\":\"12 photos had usable metadata.\",\"technicalObservations\":["
            + "\"The earlier session used 400 mm for 3 of 4 photos.\",\"Earlier advice suggested 1/3200 s.\",\"This shoot used 250 mm.\"],"
            + "\"equipmentObservations\":[],\"exposureObservations\":[\"The earlier session recorded ISO 1600 most often.\"],"
            + "\"lessons\":[],\"improvements\":[],\"limitations\":[]}}";
        var agent = new PhotoPilotAgent(context -> Result.success(new ModelReply(Optional.of(reply), List.of(), List.of())),
            new ToolRegistry(Map.of()), new HistoryRetriever(sessions), 4);
        var run = ok(agent.runWithTools(ReviewEvidence.TASK, new AgentContext(current.id(), List.of("Review."), CURRENT, List.of(), Optional.empty())
            .withResponseSchema(ReviewInterpretation.SCHEMA), ReviewInterpretation.class, Set.of()));
        assertEquals(1, run.historySessions());
        assertTrue(run.historyEvidence().contains("pastAdvice"), "the earlier advice was sent as background");

        // The current evidence as typed facts (12 usable photos), exactly what CURRENT states.
        var builder = new ReviewClaims.Builder(); String id = builder.record(ReviewClaims.Source.SESSION);
        builder.add(id, ReviewClaims.Source.SESSION, ReviewClaims.COUNT, "usable", 12, "");
        var evidence = builder.build();
        var checked = ReviewEvidence.check(run.output(), evidence.withHistory(run.historyEvidence()));
        assertEquals("12 photos had usable metadata.", checked.summary());
        assertEquals(List.of("The earlier session used 400 mm for 3 of 4 photos."), checked.technical(),
            "facts of the earlier session may be cited; a figure only in earlier advice or nowhere is removed");
        assertEquals(List.of("The earlier session recorded ISO 1600 most often."), checked.exposure());
        assertEquals(2, checked.removed());

        var withoutHistory = ReviewEvidence.check(run.output(), evidence);
        assertTrue(withoutHistory.technical().isEmpty() && withoutHistory.exposure().isEmpty(), "without related history no earlier figure is accepted");
        assertEquals(evidence.facts(), evidence.withHistory("{not json").facts(), "unreadable history allows nothing");
    }

    @Test void c2Bt034RejectsAnOlderShutterAsCurrentAndIgnoresNightHistory() {
        var repository = new JsonSessionRepository(root.resolve("c2-bt-034"));
        var calculator = new StatisticsCalculator();
        var current = ok(repository.insert(c2Session("Synthetic aviation current", "2027-05-16", 0.001, false, calculator)));
        ok(repository.insert(c2Session("Synthetic aviation related", "2027-05-10", 0.002, true, calculator)));
        ok(repository.insert(c2Session("Synthetic night unrelated", "2027-05-08", 5.0, true, calculator)));
        var history = new HistoryRetriever(repository);
        var context = ok(history.contextFor(current.id()));


        String modelReply = """
            {"step":"final","result":{"summary":"2 photos had usable metadata.",
            "technicalObservations":["The current session's median shutter was 1/500 s.",
              "The current session's median shutter was 1/1000 s.", "The current session used 5 seconds."],
            "equipmentObservations":[],"exposureObservations":[],"lessons":[],"improvements":[],"limitations":[]}}
            """;
        var agent = new PhotoPilotAgent(input -> Result.success(new ModelReply(Optional.of(modelReply), List.of(), List.of())),
            new ToolRegistry(Map.of()), history, 4);
        var service = new ReviewService(new com.photopilot.integration.ExifLibraryAdapter(com.photopilot.integration.ExifLibraryAdapter.DEFAULT_FORMATS), calculator, agent, repository);
        var review = ok(service.draft(current.id())).review();
        System.out.println("BT-034 selected history subjects: " + context.history().stream().map(PhotographySession::title).toList());
        System.out.println("BT-034 model-supplied claims retained: " + review.technicalObservations());
        assertAll("frozen history, attribution and save checks",
            () -> assertEquals(1, context.history().size(), "only related aviation history is relevant"),
            () -> assertFalse(context.evidenceJson().contains("Synthetic night unrelated")),
            () -> assertEquals(List.of("The current session's median shutter was 1/1000 s."), review.technicalObservations()),
            () -> assertTrue(ok(repository.find(current.id())).reviews().isEmpty()));


    }

    private static PhotographySession c2Session(String subject, String date, double shutter, boolean prior,
                                                 StatisticsCalculator calculator) {
        var calendarDate = java.time.LocalDate.parse(date);
        var base = SessionFixtures.linked(new CompletedState(), List.of(), false);
        var records = List.of("one.jpg", "two.jpg").stream().map(name -> new ExifRecord(name, Optional.empty(),
            Optional.of(shutter), Optional.empty(), Optional.empty(), Optional.empty(), Optional.empty(), Optional.empty(),
            Set.of())).toList();
        var stats = ok(calculator.summarize(records));
        var requirement = new ShootRequirement("Synthetic shoot", subject, List.of("Technical exposure review"),
            Optional.empty(), Optional.empty(), java.time.Duration.ofHours(1), 1, true, Optional.empty(),
            List.of(), Map.of(), Map.of(), List.of(), true);
        var timestamp = calendarDate.atStartOfDay(java.time.ZoneOffset.UTC).toInstant();
        var completed = new PhotographySession(UUID.randomUUID(), subject, calendarDate, Optional.empty(), "",
            timestamp, timestamp, new CompletedState(), Optional.of(requirement), base.plans(), List.of(),
            Optional.empty(), Optional.of(stats), List.of());
        if (!prior) return completed;
        var plan = base.plans().getFirst();
        var saved = new PostShootReview(UUID.randomUUID(), timestamp, stats, plan.id(), plan.revision(), List.of(),
            List.of("Fixture advice."), List.of(), Optional.of(completed.id()), "Earlier synthetic review.",
            List.of(), List.of(), List.of(), List.of(), List.of(), PostShootReview.SAVED);
        return ok(ok(completed.appendReview(saved)).apply(SessionEvent.REVIEW_SAVED));
    }

}
