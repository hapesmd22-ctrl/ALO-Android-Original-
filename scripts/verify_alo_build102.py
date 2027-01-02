from pathlib import Path
main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build102 versionCode 113": "versionCode = 113" in gradle,
    "Build102 versionName": 'versionName = "102.0-Shilpi-Companion-Mode"' in gradle,
    "Package identity preserved": 'applicationId = "com.alo.app"' in gradle,
    "Separate persisted Shilpi preference": 'p.getBoolean("shilpi_mode", false)' in main and 'putBoolean("shilpi_mode", enabled)' in main,
    "Existing mood preference is not overwritten": 'private fun toggleShilpiMode()' in main and 'putString("mood"' not in main[main.find("private fun toggleShilpiMode"):main.find("private fun shilpiPersonaInstruction")],
    "Home screen exposes Shilpi mode": 'শিল্পী Mode চালু করো' in main and 'shilpiToggle' in main,
    "Chat header identifies Shilpi": 'if (isShilpiMode()) "💜 শিল্পী" else "🌸 আলো"' in main,
    "Chat prompt applies companion persona": 'if (shilpiMode) baseChatInstruction + "\\n" + shilpiPersonaInstruction()' in main,
    "Live Voice prompt applies companion persona": 'val companionInstruction = if (isShilpiMode()) shilpiPersonaInstruction()' in main and 'বর্তমান companion persona: $companionInstruction' in main,
    "Live greeting uses Shilpi identity": 'if (p.getBoolean("shilpi_mode", false)) "আমি শিল্পী, তোমার AI সঙ্গী।"' in main,
    "Gemini Live has mode-aware companion boundary": 'val companionBoundary = if (p.getBoolean("shilpi_mode", false))' in main and 'romance mode changes persona only, not permissions or action safeguards' in main,
    "System and Gemini TTS are mode-aware": 'else if (isShilpiMode()) { tts.setSpeechRate(0.97f)' in main and 'isShilpiMode() -> "বাংলায় মিষ্টি' in main,
    "Phone app and task commands remain": '[[task:কাজের বিবরণ]]' in main and '[[open:youtube]]' in main and '[[click:বাটনের লেখা]]' in main,
    "Screen share and Accessibility safeguards remain": "স্ক্রিন শেয়ার অনুমতি না থাকলে" in main and "Accessibility চালু না থাকলে" in main,
    "Sensitive actions still require consent": "মেসেজ পাঠানো, কল, কিছু মোছা বা অর্থ লেনদেনের আগে স্পষ্ট মৌখিক সম্মতি নেবে" in main,
    "Chat retains multi-agent execution": "askWithMultiAgents(t, imageMime, imageBase64)" in main and "runTags(out)" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build102 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build102 verification failed")
