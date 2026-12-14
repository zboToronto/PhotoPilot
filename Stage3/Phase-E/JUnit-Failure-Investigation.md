# JavaFX custom-hue failure investigation

## Finding

Confirmed test defect. The original assertion sampled the rendered background after four queued FX-thread callbacks and 50 ms pauses. The controls and theme model update on the FX thread. `ThemeBackdrop` coalesces hue changes and queues painting on its shared single rendering worker. The rendered image is then committed via a separate FX callback. `frostRendered()` checks for an image and can still be true for the previous hue. The original wait did not establish that the new hue had been painted.

The original Phase D full JaCoCo run reported a pixel delta under two at hue 60 and one failure among 1,024 tests. Phase D’s isolated uninstrumented class passed 7/7. The source logic and controlled experiment identify a reproducible timing precondition. The exact renderer scheduling of the saved Phase D failure cannot be recovered retrospectively. JaCoCo and suite load can affect scheduling, while the same race is possible without either. No evidence of a platform-specific fault was required to produce it. The worker is shared across scenes in a JVM, so nearby GUI tests and resize-triggered work can change timing. The fix does not alter renderer or theme state.

Phase E reproduced hue 60 on the original complete instrumented suite and on the instrumented AppearanceGuiTest plus ThemeTest group. The first original full standard run passed 1,018 out of 1,024 with six skips. The related uninstrumented group passed 17/17; the instrumented group passed 16/17 with only the hue assertion failing. All three isolated repetitions passed in each mode. The grouped behavior makes test load and timing relevant.

## Controlled reproduction

The original production code and an isolated diagnostic test used the actual Settings slider, backdrop and JavaFX scene. A latch occupied the existing rendering worker during the 0-to-60 transition. After the original wait the theme state was 60, an image existed, the backdrop reported unsettled and the measured pixel delta was **0.0**. The original `>= 2` condition would have failed. After releasing the worker and waiting for the current full-quality frame, the same pixel delta was **17.999998927116394**. The worker was released in a `finally` block. This execution is independent of JaCoCo.

The test-only commit `d3e7b15d75cc683f9a30a95e7c8e2f0c9a090edc` uses the existing bounded `BackdropGuiTest.await` frame check. It waits for the current theme, dimensions and full render quality. The original sampled coordinate, numerical threshold, hue sequence, palette and persistence assertions remain intact. There is no new production commit or changed coverage scope. The diagnostic test remains supplemental and is excluded from normal suite totals.

## Evidence

- Original Phase D failure and standalone comparison. [Phase D regression record](../Phase-D/Regression-Test-Results.md)
- Controlled probe source and run. [Probe installer](Tools/prepare_probes.py) and private `JUnit/qualified-probes/surefire-reports/TEST-com.photopilot.ui.gui.AppearanceGuiTest.xml`.
- Original and corrected full suites, three isolated attempts per mode for each revision, and related appearance groups. [Deterministic run ledger](Deterministic-Run-Ledger.csv)
