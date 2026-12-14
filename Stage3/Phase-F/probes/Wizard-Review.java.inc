
    @Test void phaseFWizardRechecksPreferencesAndHonorsWithdrawalOfHistoryAcrossNavigation() throws Exception {
        var day = DiscoveryFixtures.day();
        try (var model = new FakeGemini(); var providers = new FakeEnvironmentProviders();
             var app = app(model, providers, "wizard-review")) {
            gear(app);
            var storedGear = ok(app.facade().inventory().list("")).items();
            var past = ok(app.facade().sessions().create("Unsent personal title", day));
            ok(app.facade().planning().confirm(past.id(), new ShootRequirement("", "Historical crane silhouette",
                List.of(), Optional.empty(), Optional.empty(), "", Optional.empty(), Optional.empty(), Optional.empty(),
                Optional.empty(), Optional.empty(), "", List.of(), Map.of(), Map.of(), List.of(), false)));
            model.reply(DiscoveryFixtures.acceptanceReply(day)).reply(DiscoveryFixtures.acceptanceReply(day));
            var bytes = new ByteArrayOutputStream();
            var cli = cli(app, bytes, 100, false, false, lines("discover wizard",
                stageOne(day, DiscoveryFixtures.PLACE), stageTwo(),
                "B", "1", "999", "0", "ferry reflections",
                "2", "flash", "one bag", "no tripod", "3", "4", "n",
                "next", "B", "N", "D", "X"));
            cli.run(new String[0]);
            var transcript = text(bytes);
            assertEquals(0, cli.exitCode(), transcript);
            assertEquals(2, model.requests.size(), transcript);
            assertTrue(model.requests.getFirst().contains("Historical crane silhouette"));
            assertFalse(model.requests.getLast().contains("Historical crane silhouette"));
            assertTrue(model.requests.stream().noneMatch(s -> s.contains("Unsent personal title")));
            contains(transcript, "Use numbers from 1 to", "Choose D to discover photography ideas.", "Not used");
            var current = app.facade().discovery().latest().orElseThrow().context();
            assertEquals(List.of("ferry reflections"), current.preferences());
            assertEquals(List.of("flash"), current.avoid());
            assertEquals("one bag", current.portability());
            assertEquals("no tripod", current.notes());
            assertTrue(current.history().isEmpty());
            assertEquals(1, ok(app.facade().sessions().search("")).size());
            assertEquals(storedGear.stream().map(g -> g.id()).toList(),
                ok(app.facade().inventory().list("")).items().stream().map(g -> g.id()).toList());
        }
    }