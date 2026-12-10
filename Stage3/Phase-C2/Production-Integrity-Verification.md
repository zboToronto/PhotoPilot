# Production and evidence integrity

The comparison against B2 shows no changes to `Stage1`, `Stage2`, the evaluation Dockerfile, `evaluate.py`, `java_session.py`, `preflight.py` or `local_model.py`. The comparison against frozen C1 shows no changes to `Stage3/Phase-C1`, its BR statements, case definitions, numeric oracles, fixtures, profile or runner. The stage-level result matrix is a new file linked to the original trace rows. [Manifest](Baseline-Manifest.json)

Run the two source checks from the C2 Git root.

```bash
git diff --exit-code ba6a64a HEAD -- Stage1 Stage2 Stage3/course-demo/Dockerfile \
  Stage3/course-demo/evaluate.py Stage3/course-demo/java_session.py \
  Stage3/course-demo/preflight.py Stage3/course-demo/local_model.py
git diff --exit-code 6506bb1 HEAD -- Stage3/Phase-C1 Stage3/course-demo
```

Phase C2 execution support lives under `Stage3/Phase-C2/Tools`. It creates a new result directory on every run, loads frozen Inputs verbatim, starts the existing runners, records receipts, and compiles actual evidence into reports. Local replacement detection was corrected to recognize the timeout and quota wording emitted by the existing application. The pause counters ignore previously exhausted attempts on resumption. The official batch uses the frozen image and generates at most one replacement for a documented infrastructure failure in each logical slot. No result is overwritten.

Only the isolated Maven copy contained the supplemental probe methods. Existing assertions were preserved. The production trees, frozen assets, and intentionally excluded original checkout were audited by diff and SHA-256. All 14 original user-edited paths, 345 prior Phase A/B2 files, and 40 B2 submissions matched the previously recorded checksums. Product-side evidence compares actual reported state and synthetic payloads with the original case requirements.

Raw outputs, keys, account configuration, binaries and dependency caches are excluded from the staged payload. The evidence index stores paths, sizes and hashes for originals and concise public-safe verdicts are derived separately. Synthetic session UUIDs, official run IDs and trace references identify observations and must not be used as credentials. [Evidence index](Runtime-Evidence-Index.json)
## Final consistency checks

The final case and execution ledgers reconciled 40 authored IDs, 52 logical and 81 physical local attempts, and 10 official pairs from 14 physical official attempts. The traceability export preserved all 119 original rows before adding outcome and evidence fields. The 932 evidence references verified by length and SHA-256. The 64 local report links and all ten CSV imports resolved. Exact checks for both configured credentials found zero matches across 45 candidate artifact files and 996 text evidence files. No private logs or credential files are staged.
