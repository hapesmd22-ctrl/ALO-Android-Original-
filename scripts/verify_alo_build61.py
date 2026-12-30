from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "Build61 versionCode 72":"versionCode = 72" in g,
 "Build61 versionName":"61.0-Live-Greeting-Creator-Entry" in g,
 "Package identity preserved":'applicationId = "com.alo.app"' in g,
 "Leda voice profile retained":'Profile("leda", "Leda"' in s,
 "Existing voice selection retained":"build55_leda_voice_applied" in s and 'p.getString("gv"' in s,
 "Other voice profiles retained":'Profile("pulcherrima"' in s and 'Profile("algenib"' in s,
 "Gemini Flash TTS retained":"gemini-3.8-flash-tts" in s,
 "Gemini Flash-Lite fallback retained":"gemini-3.8-flash-lite-tts" in s,
 "Natural Bangladeshi voice guidance":"একজন স্বাভাবিক প্রাপ্তবয়স্ক বক্তার মতো" in s,
 "Meaningful pauses and intonation":"অর্থবহ বিরতি" in s and "স্বাভাবিক intonation" in s,
 "First Live words are Salam":"প্রথম উচ্চারিত শব্দ অবশ্যই হবে ‘আসসালামু আলাইকুম’" in s,
 "Walaikum is response-only":"‘ওয়ালাইকুম আসসালাম’ দিয়ে কখনো অভ্যর্থনা শুরু করবে না" in s,
 "Greeting only once per session":"একই session-এ greeting পুনরাবৃত্তি করবে না" in s,
 "Varied entry options":"System.currentTimeMillis() / 1000L % 6L" in s,
 "Creator/video/music intro guidance":"creator-style opening/intro" in s and "গান হলে গানের আবহের" in s,
 "Variable creator intro length":"কখনো ছোট ও ঝরঝরে, কখনো মাঝারি" in s,
 "Preserve moods, gender, displays and settings":"কোনো mood, gender/voice selection, display, bubble style, setting, option" in s,
 "42 bubble styles retained":'currentAppearanceStyle = style.coerceIn(0, 41)' in s and '"Premium 3D A Orbit"' in s and '"Premium 3D N Orbit"' in s,
 "True 3D renderer retained":'val panels = 16' in s,
 "Build59 task intelligence retained":"জটিল বা একাধিক ধাপের অনুরোধ পেলে প্রথমে লক্ষ্যটি নির্ধারণ করবে" in s,
 "Build54 idle check-in retained":"h.postDelayed(task, 60_000L)" in s,
 "Build53 TTS models retained":"gemini-3.8-flash-tts" in s and "gemini-3.8-flash-lite-tts" in s,
 "Build61 version metadata is updated":"versionCode = 72" in g and 'versionName = "61.0-Live-Greeting-Creator-Entry"' in g,
 "Home subtitle reads installed app version dynamically":'packageManager.getPackageInfo(packageName, 0).versionName?.substringBefore(".")' in s and 'আমি আলো (v$appVersion), তোমার কণ্ঠসঙ্গী' in s,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)

# Build61 verifier registered and triggered after workflow registration.
