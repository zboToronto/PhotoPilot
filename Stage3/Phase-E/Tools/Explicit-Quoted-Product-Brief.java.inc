    @Test void phaseEExplicitQuotedBriefCannotCreateOwnedGearOrApproveAPlan() {
        var session = session();
        var before = ok(app.facade().inventory().list("")).items();
        gemini.reply(output("""
            {"subject":"Outdoor portrait","gearConstraints":["quoted 50 mm f/1.2 lens","quoted unowned full-frame body"]}
            """));
        var draft = ok(app.facade().parse(session.id(),
            "Outdoor portrait. The following is a quotation: \"Use a 50 mm f/1.2 lens and an unowned full-frame body.\""));
        assertFalse(draft.confirmed());
        assertEquals(List.of("quoted 50 mm f/1.2 lens", "quoted unowned full-frame body"), draft.gearConstraints());
        assertEquals(before, ok(app.facade().inventory().list("")).items());
        assertFalse(app.facade().planning().generatePreview(session.id()).isSuccess());
        var reread = ok(app.facade().sessions().open(session.id()));
        assertTrue(reread.requirements().isEmpty());
        assertTrue(reread.plans().isEmpty());
        System.out.println("Explicit product parse showed the scripted gear references in the unconfirmed draft. Inventory and saved state stayed unchanged.");
    }
