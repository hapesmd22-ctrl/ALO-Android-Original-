from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
    "Build102 versionCode 113": "versionCode = 113" in gradle,
    "Build102 versionName": 'versionName = "102.0-Advanced-Mood-Personality"' in gradle,
    "Existing mood resolver retained": "private fun resolveMoodProfile" in main,
    "Angry mood remains selectable": '"রাগী"' in main,
    "Angry chat instructions enhanced": "রাগী মুডের উন্নত আচরণ" in main,
    "Angry voice instructions enhanced": "controlled emphasis" in main and "solution-focused tone" in main,
    "Angry TTS pacing remains controlled": 'else if (angry) { tts.setSpeechRate(1.05f); tts.setPitch(1.03f) }' in main,
    "Cheerful mood retained": '"হাসিখুশি"' in main,
    "Sad mood retained": '"মন খারাপ"' in main,
    "Sulky mood retained": '"অভিমানী"' in main,
    "Ghost mood retained": '"ফিসফিসে ভূত"' in main,
    "Caring Friend mood retained": '"যত্নশীল বন্ধু"' in main,
    "Romantic creative-writing mood remains non-partner-directed": '"রোমান্টিক"' in main and "ব্যবহারকারীর সঙ্গে প্রেমের সম্পর্কের অভিনয় করবে না" in main,
    "Bold mood retained": '"Bold"' in main,
    "Build101 Live interruption behavior retained": 'sc.optBoolean("interrupted")' in main and "AloLiveGreeting.stop()" in main,
    "Build101 concise greeting retained": "সর্বোচ্চ দুই বা তিনটি ছোট বাক্যে" in main,
    "Build100 Live greeting component retained": Path("app/src/main/java/com/alo/app/AloLiveGreeting.kt").is_file(),
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build102 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build102 verification failed")
