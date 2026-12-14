package com.photopilot.evaluation;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.photopilot.planning.PlanFixtures;
import com.photopilot.requirement.FakeGemini;
import java.io.*;
import java.util.List;
import java.util.Map;

/** Synthetic loopback responses for the fixed evaluation kit. Labels come from the real offers. */
final class EvalFixtures {
    private EvalFixtures() { }

    static final String BRIEF = """
        {"subject":"Shorebirds","date":"2027-05-16","startTime":"08:00","durationMinutes":45,
         "cameraCount":1,"lensChangesAllowed":false}
        """;
    static final String NEEDS = """
        {"needs":[{"capability":"cameraCount","minimum":1,"maximum":1,"priority":1,
         "mandatory":true,"rationale":"One body for this shoot."}],
         "tradeOffs":[],"unsupportedNeeds":[],"clarificationQuestions":[]}
        """;

    static Map<String, String> offline(FakeGemini gemini) {
        return Map.of("LLM_API_KEY", FakeGemini.KEY, "GEMINI_ENDPOINT", gemini.endpoint(),
            "GEMINI_MODEL", "test-model", "PHOTOPILOT_EVAL_ALLOW_LOOPBACK", "1", "GEMINI_TIMEOUT_SECONDS", "5");
    }

    static String frame(String id, String input, JsonObject settings) {
        var frame = new JsonObject();
        frame.addProperty("id", id);
        frame.addProperty("input", input);
        frame.add("otlp", settings);
        return frame + "\n";
    }

    static List<JsonObject> send(Map<String, String> environment, String frames) throws IOException {
        var replies = new StringWriter();
        PhotoPilotEvalMain.run(new BufferedReader(new StringReader(frames)), new PrintWriter(replies), environment);
        return replies.toString().lines().map(line -> JsonParser.parseString(line).getAsJsonObject()).toList();
    }

    static String plan(String body) {
        var evidence = PlanFixtures.evidence(body);
        return """
            {"step":"final","result":{
             "summary":"Use the owned zoom.","loadout":"%1$s",
             "mounts":[{"camera":"%2$s","lens":"%3$s","role":"Track the subject"}],
             "settings":[{"setting":"shutterSpeed","value":"1/125 s","camera":"%2$s"},
               {"setting":"aperture","value":"f/8","camera":"%2$s"},{"setting":"iso","value":"100","camera":"%2$s"}],
             "equipmentNotes":["Keep the zoom mounted."],
             "strategy":{"approach":"Choose an allowed viewpoint.","technical":"Test the settings.",
               "autofocus":"Track the subject.","exposure":"Check highlights.","composition":"Leave space ahead."},
             "schedule":[{"label":"Morning","start":"2027-05-16T08:00","end":"2027-05-16T08:45",
               "arrival":"2027-05-16T08:00","light":"mixed","conditions":"Weather and lighting are unverified.","evidence":[]}],
             "preparation":["Charge the battery."],"checklist":["Camera and mounted zoom"],
             "shotPriorities":[],"limitations":["No current weather evidence."],"questions":[]}}
            """.formatted(evidence.getAsJsonArray("candidates").get(0).getAsJsonObject().get("label").getAsString(),
                PlanFixtures.gear(evidence, "Field Body"), PlanFixtures.gear(evidence, "Field Zoom 100–400 mm"));
    }
}
