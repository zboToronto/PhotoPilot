
    @Test void phaseFRepeatImageReviewRequiresANewDuplicateDecisionAndPreservesTheExistingIdentity() throws Exception {
        try { Platform.startup(() -> Platform.setImplicitExit(false)); } catch (IllegalStateException alreadyStarted) { }
        var executor = Executors.newSingleThreadExecutor();
        try (var model = new FakeGemini(); var catalog = new ImportFixtures.FakeCatalog().standard()) {
            var env = ImportFixtures.environment(directory.resolve("data"), model, catalog);
            var screenshot = ImportFixtures.png(directory, "synthetic.png", 800, 500);
            byte[] original = Files.readAllBytes(screenshot);
            var id = java.util.UUID.randomUUID();
            try (var app = new ApplicationBootstrap(env)) {
                var item = com.photopilot.application.EquipmentForm.parse(com.photopilot.model.EquipmentType.CAMERA, id,
                    java.util.Map.of("brand", "Sony", "model", "α7 IV", "mount", "Sony E", "sensorWidthMm", "35.8"),
                    null).value().orElseThrow();
                assertTrue(app.facade().inventory().add(item, false).isSuccess());
                action(() -> {
                    workspace = new PhotoPilotWorkspace(app.localization());
                    inventory = new InventoryPane(app.facade(), executor, app.localization());
                    pane = new GearImportPane(app.facade(), executor, app.localization(), new ImagePrivacyBoundary(), workspace::selectInventory);
                    inventory.onImport(workspace::selectImport);
                    workspace.connectInventory(inventory);
                    workspace.connectImport(pane);
                    stage = new Stage();
                    var scene = new Scene(workspace, 1120, 760);
                    scene.getStylesheets().add(PhotoPilotGUI.class.getResource("photopilot.css").toExternalForm());
                    stage.setScene(scene);
                    stage.show();
                    ((ToggleButton) workspace.lookup("#nav-F05")).fire();
                    workspace.applyCss();
                    workspace.layout();
                });
                ready();
                click("gear-import");
                for (int pass = 1; pass <= 2; pass++) {
                    action(() -> {
                        ((TextField) workspace.lookup("#import-path")).setText(screenshot.toString());
                        @SuppressWarnings("unchecked") var kind = (ComboBox<ImageReview.Kind>) workspace.lookup("#import-kind");
                        kind.setValue(ImageReview.Kind.SCREENSHOT);
                    });
                    click("import-load"); ready();
                    assertTrue(fx(() -> pane.addRegion(true, 10, 10, 60, 20)));
                    click("import-sanitize"); ready();
                    assertTrue(fx(() -> ((Button) workspace.lookup("#import-recognize")).isDisabled()));
                    action(() -> ((CheckBox) workspace.lookup("#import-approve-check")).setSelected(true));
                    model.reply(ImportFixtures.CAMERA);
                    click("import-recognize"); ready();
                    assertEquals(pass, model.requests.size());
                    assertFalse(fx(() -> ((RadioButton) workspace.lookup("#import-dup-separate")).isSelected()));
                    assertFalse(fx(() -> ((RadioButton) workspace.lookup("#import-dup-increase-1")).isSelected()));
                    click("import-confirm"); ready();
                    var unchanged = app.facade().inventory().list("").value().orElseThrow().items();
                    assertEquals(1, unchanged.size());
                    assertEquals(pass, unchanged.getFirst().quantity());
                    assertEquals(id, unchanged.getFirst().id());
                    assertNotNull(fx(() -> pane.draft()));
                    click(pass == 1 ? "import-dup-increase-1" : "import-dup-separate");
                    click("import-confirm"); ready();
                    assertNull(fx(() -> pane.draft()));
                    var after = app.facade().inventory().list("").value().orElseThrow().items();
                    assertEquals(pass, after.size());
                    var existing = after.stream().filter(record -> record.id().equals(id)).findFirst().orElseThrow();
                    assertEquals(2, existing.quantity());
                    assertEquals("35.8", existing.specifications().get("sensorWidthMm"));
                    assertArrayEquals(original, Files.readAllBytes(screenshot));
                }
            }
            try (var opened = new ApplicationBootstrap(env)) {
                var saved = opened.facade().inventory().list("").value().orElseThrow().items();
                assertEquals(2, saved.size());
                assertEquals(2, saved.stream().filter(record -> record.id().equals(id)).findFirst().orElseThrow().quantity());
                assertEquals(1, saved.stream().filter(record -> !record.id().equals(id)).findFirst().orElseThrow().quantity());
                assertEquals(2, model.requests.size());
            }
        } finally {
            action(() -> { if (stage != null) stage.close(); });
            executor.shutdownNow();
            assertTrue(executor.awaitTermination(10, TimeUnit.SECONDS));
        }
    }