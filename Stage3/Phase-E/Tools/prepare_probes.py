"""Prepare the isolated evidence build without changing the audited production sources."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("stage2", type=Path)
parser.add_argument("c2_probes", type=Path)
args = parser.parse_args()
sources = args.stage2 / "src/test/java/com/photopilot"
for test, path in {
    "BT-010": "environment/EnvironmentEvidenceTest.java",
    "BT-028": "matching/GearMatchingTest.java",
    "BT-040": "gearimport/GearImportWorkflowTest.java",
}.items():
    target = sources / path
    original = target.read_text(encoding="utf-8").rstrip()
    addition = (args.c2_probes / f"{test}.java.inc").read_text(encoding="utf-8").rstrip()
    assert original.endswith("}") and addition.split("void ")[1].split("(")[0] not in original
    target.write_text(original[:-1] + "\n" + addition + "\n}\n", encoding="utf-8")

target = sources / "ui/gui/AppearanceGuiTest.java"
original = target.read_text(encoding="utf-8").rstrip()
assert original.endswith("}") and "phaseEQueuedRendering" not in original
target.write_text(original[:-1] + r'''
    @Test void phaseEQueuedRenderingCanLeaveTheOldHueInTheFirstSnapshot() throws Exception {
        try (var app = new ApplicationBootstrap(env())) {
            action(() -> { workspace = new PhotoPilotWorkspace(app.localization()); show(workspace); workspace.showApplicationSettings(); });
            appearance(Theme.Accent.BLUE, Theme.Mode.LIGHT, Theme.DEFAULT_OPACITY);
            action(() -> ((ToggleButton) workspace.lookup("#settings-theme-custom")).fire());
            var slider = fx(() -> (Slider) workspace.lookup("#settings-custom-hue"));
            var backdrop = fx(() -> (ThemeBackdrop) workspace.lookup("#theme-backdrop"));
            action(() -> slider.setValue(0));
            BackdropGuiTest.await(backdrop);
            Color original = fx(this::backgroundSample);
            var field = ThemeBackdrop.class.getDeclaredField("RENDERER");
            field.setAccessible(true);
            var renderer = (ExecutorService) field.get(null);
            var entered = new CountDownLatch(1);
            var release = new CountDownLatch(1);
            Future<Boolean> occupied = renderer.submit(() -> {
                entered.countDown();
                return release.await(10, TimeUnit.SECONDS);
            });
            try {
                assertTrue(entered.await(5, TimeUnit.SECONDS), "controlled prior render occupied the shared worker");
                action(() -> slider.setValue(60));
                settle();
                assertEquals(60, ThemeManager.get().customHue());
                assertTrue(fx(backdrop::frostRendered), "an image exists but may represent the previous hue");
                boolean settled = fx(backdrop::settled);
                double oldDistance = levelsApart(original, fx(this::backgroundSample));
                System.out.println("Before worker release: current hue=60, settled=" + settled + ", pixel difference=" + oldDistance);
                assertFalse(settled);
                assertTrue(oldDistance < 2, "original pixel assertion would fail while the old frame remains");
            } finally {
                release.countDown();
            }
            assertTrue(occupied.get(5, TimeUnit.SECONDS));
            BackdropGuiTest.await(backdrop);
            double newDistance = levelsApart(original, fx(this::backgroundSample));
            System.out.println("After full-quality render: current hue=60, pixel difference=" + newDistance);
            assertTrue(newDistance >= 2, "the original minimum pixel change holds after the new frame is displayed");
        }
    }

    private Color backgroundSample() {
        var shot = stage.getScene().snapshot(null);
        return shot.getPixelReader().getColor((int) shot.getWidth() - 14, (int) shot.getHeight() - 14);
    }
''' + "}\n", encoding="utf-8")

for name, path in {
    "F10-Free-Form-Light": "planning/F10WorkflowTest.java",
    "Explicit-Quoted-Product-Brief": "requirement/RequirementWorkflowTest.java",
    "Discovery-Misplaced-Model-Proposal": "discovery/F02WorkflowTest.java",
}.items():
    target = sources / path
    original = target.read_text(encoding="utf-8").rstrip()
    addition = (Path(__file__).parent / f"{name}.java.inc").read_text(encoding="utf-8").rstrip()
    assert original.endswith("}") and addition.split("void ")[1].split("(")[0] not in original
    target.write_text(original[:-1] + "\n" + addition + "\n}\n", encoding="utf-8")
