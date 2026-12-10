    @Test void c2Bt028RejectsExactOwnedRfLensAndAllowsSonyEControl() {
        var camera = new Camera(UUID.randomUUID(), "Training", "Field Body", 1, Optional.of(650.0),
            Set.of(), Map.of(), Optional.empty(), "Sony E", Optional.of(35.9), Optional.of(24.0),
            Set.of("NP-FZ100"), Set.of("SD"), Optional.of(24.0), Optional.of(12.0), Optional.of(true), Set.of("AF-C"));
        var compatible = new Lens(UUID.randomUUID(), "Training", "Field Zoom 100–400 mm", 1, Optional.of(1100.0),
            Set.of(), Map.of(), Optional.empty(), "Sony E", 100, 400, 5.6, Optional.of(77.0), Optional.of(true), Optional.of(true));
        var incompatible = new Lens(UUID.randomUUID(), "Synthetic", "RF Training Lens", 1, Optional.of(1000.0),
            Set.of(), Map.of(), Optional.empty(), "Canon RF", 100, 400, 5.6, Optional.of(77.0), Optional.of(true), Optional.of(true));
        var inventory = new GearInventory(List.of(camera, compatible, incompatible));
        var report = ok(offline().analyze(optional("cameraCount", 1.0, 1.0), inventory, "portability", ""));
        assertTrue(report.recommendations().stream().anyMatch(candidate ->
            names(candidate).containsAll(Set.of(camera.model(), compatible.model()))));
        assertTrue(report.recommendations().stream().noneMatch(candidate -> names(candidate).contains(incompatible.model())));
        var reasons = report.rejections().stream()
            .map(message -> com.photopilot.i18n.EnglishMessages.text(message.key(), message.arguments().toArray())).toList();
        assertTrue(reasons.stream().anyMatch(reason -> reason.contains("Canon RF") && reason.contains("Sony E")), reasons::toString);
        assertEquals(3, inventory.items().size());
        System.out.println("BT-028 compatible control offered. Incompatible rejection: " + reasons);
    }
