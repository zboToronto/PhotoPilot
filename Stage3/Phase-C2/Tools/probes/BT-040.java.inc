    @Test void c2Bt040ChecksBothApprovalGatesWithExactSyntheticLabel() throws Exception {
        var label = new java.awt.image.BufferedImage(320, 200, java.awt.image.BufferedImage.TYPE_INT_RGB);
        var drawing = label.createGraphics();
        try {
            drawing.setColor(java.awt.Color.WHITE);
            drawing.fillRect(0, 0, 320, 200);
            drawing.setColor(java.awt.Color.RED);
            drawing.fillRect(200, 140, 100, 40);
            drawing.setColor(java.awt.Color.WHITE);
            drawing.drawString("TRAINING-000", 204, 160);
        } finally {
            drawing.dispose();
        }
        var original = directory.resolve("training-label.png");
        javax.imageio.ImageIO.write(label, "png", original.toFile());
        Files.write(original, ImportFixtures.withTextChunk(Files.readAllBytes(original), "Comment", "TRAINING-000"));
        var before = Files.readAllBytes(original);
        var input = privacy.open(original, ImageReview.Kind.PHOTO).value().orElseThrow();
        assertTrue(input.redact(200, 140, 100, 40));
        var copy = privacy.sanitize(input).value().orElseThrow();
        assertTrue(privacy.approveRedacted(copy, false).hasError("import.error.approvalRequired"));
        assertTrue(service.recognize(null).hasError("import.error.notApproved"));
        assertTrue(sent.isEmpty() && stored().isEmpty());
        reply(ImportFixtures.CAMERA);
        var approved = privacy.approveRedacted(copy, true).value().orElseThrow();
        var draft = service.recognize(approved).value().orElseThrow();
        var payload = sent.getFirst().approvedImage().orElseThrow().approvedBytes().orElseThrow();
        assertArrayEquals(Files.readAllBytes(copy), payload);
        assertFalse(new String(payload, java.nio.charset.StandardCharsets.ISO_8859_1).contains("TRAINING-000"));
        var decoded = javax.imageio.ImageIO.read(new java.io.ByteArrayInputStream(payload));
        for (int y = 140; y < 180; y++) for (int x = 200; x < 300; x++) {
            assertEquals(0, decoded.getRGB(x, y) & 0xffffff, "redacted pixel must be black");
        }
        assertFalse(draft.confirmed());
        assertTrue(stored().isEmpty(), "recognition cannot persist an unaccepted draft");
        assertTrue(service.confirm(draft, GearImportDraft.Decision.none()).isSuccess());
        assertEquals(1, stored().size());
        assertArrayEquals(before, Files.readAllBytes(original));
        privacy.discard(approved);
        System.out.println("BT-040 sent approved sanitized bytes, then imported one record on separate confirmation.");
    }
