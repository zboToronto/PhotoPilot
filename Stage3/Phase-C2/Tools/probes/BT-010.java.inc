    @Test void c2Bt010UsesExactForecastAndSunFreshnessDates() throws Exception {
        var date = LocalDate.of(2027, 5, 16);
        var clock = Instant.parse("2027-05-16T10:01:00Z");
        var weatherAt = Instant.parse("2027-05-16T07:00:00Z");
        var solarAt = Instant.parse("2027-05-15T10:01:00Z");
        try (var h = new Harness(root.resolve("c2-bt-010"), providers, date)) {
            h.clock.advance(Duration.between(h.clock.instant(), clock));
            var id = h.session(PlanFixtures.requirement(date));
            var original = h.assess(id);
            var context = original.context();
            var forecast = new EnvironmentContext(context.place().orElseThrow(), date, date, Optional.of(TORONTO),
                Map.of("precipitationProbabilityMaxPct", 67.0), context.hourly(), context.sunEvents(), context.sources(),
                Map.of(EnvironmentContext.DAILY, weatherAt, EnvironmentContext.HOURLY, weatherAt, EnvironmentContext.SUN, solarAt),
                Set.of(), context.notices(), clock);
            var evidence = new EnvironmentAssessment(forecast, original.request().orElseThrow(), original.subject(),
                original.availability(), original.lightPhases(), original.windows(), original.rejected(),
                original.interpretation(), original.notices(), Set.of(), clock);
            int requests = h.seen.size();
            h.planning.generatePreview(id, evidence);
            assertEquals(requests + 1, h.seen.size(), "prepared planning evidence must reach the fixture model");
            var model = JsonParser.parseString(h.seen.getLast().evidenceJson()).getAsJsonObject().getAsJsonObject("environment");
            assertNotNull(model);
            assertTrue(model.has("sun") && !model.has("daily") && !model.has("hourly"), model::toString);
            assertTrue(strings(model.getAsJsonArray("staleOmitted")).contains(EnvironmentContext.DAILY));
            assertTrue(ok(h.sessions.open(id)).plans().isEmpty(), "assessment does not save a plan");
            System.out.println("BT-010 planning environment keys: " + model.keySet());
            System.out.println("BT-010 omitted stale groups: " + model.get("staleOmitted"));
        }
    }
