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
