from pathlib import Path

# CI regression check for the actual Gemini and Android TTS mood branches.

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
    "Build95 versionCode 106": "versionCode = 106" in gradle,
    "Build95 versionName": 'versionName = "95.0-Mood-Personality-Live-Voice"' in gradle,
    "Romantic mood is creative and non-partner-directed": '"রোমান্টিক" to ' in main and "ব্যবহারকারীর সঙ্গে প্রেমের সম্পর্কের অভিনয় করবে না" in main,
    "Caring Friend mood exists": '"যত্নশীল বন্ধু" to ' in main,
    "Bold mood exists": '"Bold" to ' in main,
    "Shared mood resolver exists": "private fun resolveMoodProfile(" in main,
    "Chat uses shared mood resolver": "resolveMoodProfile().chatInstruction" in main,
    "Live Voice uses local mood mapping without cross-scope resolver call": 'val moodVoiceDirection = when (mood)' in main and "resolveMoodProfile(mood).voiceInstruction" not in main,
    "Speech synthesis applies all three safe mood profiles": all(x in main for x in ['mood == "রোমান্টিক" ->', 'mood == "যত্নশীল বন্ধু" ->', 'mood == "Bold" ->']) and all(x in main for x in ['p.getString("mood", "") == "রোমান্টিক"', 'p.getString("mood", "") == "যত্নশীল বন্ধু"', 'p.getString("mood", "") == "Bold"']),
    "No girlfriend partner-roleplay prompt remains": "ALO GIRLFRIEND CHARACTER MODE" not in main,
    "Build94 encrypted session guard preserved": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in main,
    "Build91 3D particle bubble preserved": "private fun draw3DVideoParticleBubble(" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build95 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build95 verification failed")
