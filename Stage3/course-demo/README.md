# PhotoPilot KUMA deployment

Use JDK 21 to run `./mvnw -B -Pkuma-eval package` from `Stage2`. Copy the attached `target/photopilot-0.1.0-SNAPSHOT-eval.jar` here as `my-agent.jar`. The deployment uses the course Python runner and a Linux Temurin 21 image. The four supplied Python files match the course template. Keep generated JARs and results out of Git.

Start the process with `java -jar my-agent.jar --eval-session`. The official runner supplies JSON Lines over stdin and writes results to the mounted directory. The entry point supports the structured workflow described in [requirement.md](requirement.md).

For a local preflight, set the existing Gemini configuration in your terminal and pass the variable names to Docker. Keep `PREFLIGHT_MOCK_MODEL` unset. The Phase A calculator fixture cannot substitute for Gemini in PhotoPilot. Pass only `LLM_API_KEY` and optional `GEMINI_MODEL` for the live provider. Evaluation uses zero retries and an HTTP timeout of 5–12 seconds (default 10) to fit the runner window.

```bash
docker build --progress=plain -t photopilot-kuma:b2 .
mkdir -p results
export PREFLIGHT_INPUTS='["Brief: Photograph shorebirds without lens changes.","Clarify: Use one camera for 45 minutes.","confirm brief","status"]'
docker run --rm -e LLM_API_KEY -e GEMINI_MODEL -e PREFLIGHT_INPUTS \
  --mount "type=bind,source=$PWD/results,target=/results" \
  photopilot-kuma:b2 python preflight.py
```

Review both the console and the retained step results under `results/.kuma/runs/`. Handled Gemini errors can still produce protocol responses. Confirm the actual outputs and trace evidence before calling a live test successful. Verify that the Strategy Group in the profile is available and approved before any hosted evaluation.
