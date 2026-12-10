# Phase C2 evidence tooling

The tools under this directory orchestrate the unchanged Phase C1 runners and record results. They do not amend a requirement, fixture, model prompt, validator or oracle.

- `run-local.sh` and `run-live-baseline.sh` use the frozen local input arrays. Set `C2_EVIDENCE` and `C2_IMAGE` in the WSL environment and load the existing `LLM_API_KEY` securely for live cases only. The baseline runner resumes from unused attempt directories and uses at most one replacement for a clear outage.
- `run-hosted.sh` invokes the official `evaluate.py` once. `run-hosted-baseline.py` starts the remaining logical slots after a retrieved smoke report. It records a separate replacement slot only for reported infrastructure failures. The official payload also requires `KUMA_API_KEY`. Neither key belongs in any file tracked here.
- A recoverable, already accepted Judge request can be retrieved using the installed SDK 0.3.10 CLI `kuma requests resume <client_request_id> --repo-path /results` against its mounted original results directory. Save the CLI receipt separately as `judge-resume.log`. A successful response names the original Run and the normalized report path. An already terminal failed Judge request needs the one permitted replacement invocation instead.
- `prepare_probes.py <isolated copy>` inserts only supplemental JUnit methods from `probes/` into an exact copy of frozen test files. Select just the new named probe methods with Maven `-Dtest=Class#method`. Keep the existing tests and separately retain their reports.
- `inspect_local.py` and `inspect_hosted.py` read retained submissions for review. `summarize.py <evidence root>` generates the CSV/JSON result tables. `write_official_reviews.py <evidence root>` generates the reader-facing official Case reviews from the original report and the reviewed conclusions.

Use the checked-in [manifest](../Baseline-Manifest.json) and [integrity record](../Production-Integrity-Verification.md) when comparing any reproduction. The scripts expect the frozen source and write new evidence under a local private root. Avoid overwriting an earlier result directory.
