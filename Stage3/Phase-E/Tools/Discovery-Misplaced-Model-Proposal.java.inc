    @Test void phaseEMisplacedEventProposalCannotCreateALocalVerifiedRecommendation() throws Exception {
        var day = DiscoveryFixtures.day();
        seedGear();
        var eventStart = day.plusWeeks(2).atTime(12, 0).atZone(java.time.ZoneId.of("America/Vancouver"));
        var event = DiscoveryFixtures.idea("E1", "Synthetic harbor event", "landscape", "destination",
            "Vancouver", "British Columbia, Canada", eventStart, 45, "daylight", true, false,
            "A proposal from a different city and date.", DiscoveryFixtures.needs());
        event.addProperty("dependsOnEvent", true);
        var source = com.google.gson.JsonParser.parseString(DiscoveryFixtures.acceptanceReply(day))
            .getAsJsonObject().getAsJsonArray("suggestions");
        var control = new com.google.gson.JsonArray();
        control.add(source.get(1));
        control.add(event);
        gemini.reply(DiscoveryFixtures.reply(control, "E1", "S2"));
        var result = ok(app.facade().discover(request(DiscoveryFixtures.form(day))));
        assertTrue(result.feasible().stream().anyMatch(idea -> idea.subject().contains("Aircraft departures")));
        assertTrue(result.feasible().stream().noneMatch(idea -> idea.subject().equals("Synthetic harbor event")));
        assertTrue(result.rejected().stream().anyMatch(item -> item.subject().equals("Synthetic harbor event"))
            || result.ideas().stream().anyMatch(idea -> idea.subject().equals("Synthetic harbor event")));
        result.ideas().stream().filter(idea -> idea.subject().equals("Synthetic harbor event")).forEach(idea -> {
            assertNotEquals(Feasibility.FEASIBLE, status(idea, "event"));
            assertNotEquals(Feasibility.FEASIBLE, status(idea, "time"));
        });
        assertFalse(Files.exists(store()));
        System.out.println("Loopback proposal omitted from verified local recommendations. A nearby control remained feasible, with no session write.");
    }
