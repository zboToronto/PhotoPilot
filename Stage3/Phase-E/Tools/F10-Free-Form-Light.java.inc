    @Test void phaseEUnsupportedFreeFormLightSurvivesStructuredCheck() {
        var id = session(app, gear, true);
        var r = requirement(day());
        var start = day().atTime(8, 0).atZone(ZoneId.of("America/Toronto"));
        var brief = new ShootRequirement(r.originalText(), r.subject(), r.goals(), Optional.of(start), r.date(), "",
            r.location(), Optional.of(Duration.ofMinutes(45)), r.cameraCount(), r.lensChangesAllowed(), r.maxWeightGrams(),
            r.portability(), r.gearConstraints(), r.priorities(), r.fixedConstraints(), List.of(), false);
        ok(app.facade().planning().confirm(id, brief));
        String unsupported = "Daylight is verified for the entire shoot.";
        gemini.replyWith(body -> {
            var reply = com.google.gson.JsonParser.parseString(plan(body, TELE, HEAVY_ZOOM, false)).getAsJsonObject();
            var result = reply.getAsJsonObject("result");
            result.addProperty("summary", unsupported);
            result.getAsJsonArray("schedule").add(window(
                "Morning setup", start, start.plusMinutes(45), start, "mixed", "Light remains unverified."));
            return reply.toString();
        });
        var preview = ok(app.facade().planning().generatePreview(id));
        assertTrue(preview.plan().summary().contains(unsupported));
        assertTrue(preview.approvable(), () -> preview.validation().toString());
        assertTrue(ok(app.facade().planning().plans(id)).isEmpty());
        ok(app.facade().planning().approve(id, preview.plan()));
        var plans = ok(app.facade().planning().plans(id));
        assertEquals(1, plans.size());
        assertTrue(plans.getFirst().summary().contains(unsupported));
        System.out.println("Confirmed residual: unsupported daylight in the summary survived a mixed/unverified schedule and persisted only after explicit approval.");
    }
