from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "Build60 versionCode 71":"versionCode = 71" in g,
 "Build60 versionName":"60.0-Natural-Leda-Voice-Experience" in g,
 "Package identity preserved":'applicationId = "com.alo.app"' in g,
 "Leda voice profile retained":'Profile("leda", "Leda"' in s,
 "Existing voice selection is not overwritten":"build55_leda_voice_applied" in s and 'p.getString("gv"' in s,
 "All prior voice profiles remain":'Profile("pulcherrima"' in s and 'Profile("algenib"' in s,
 "Gemini 3.8 Flash TTS retained":"gemini-3.8-flash-tts" in s,
 "Gemini 3.8 Flash-Lite fallback retained":"gemini-3.8-flash-lite-tts" in s,
 "Natural Bangladeshi Bengali delivery":"বাংলাদেশি বাংলায় সাবলীল, কোমল, উষ্ণ" in s,
 "Clear Bengali phonetics guidance":"যুক্তাক্ষর, নাসিক্য ধ্বনি, শব্দের শেষাংশ" in s,
 "Meaning-aware prosody":"pitch, intonation, stress এবং speaking rate" in s,
 "Natural pauses and pacing":"বাক্যের মাঝখানে ছোট স্বাভাবিক বিরতি" in s,
 "No exaggerated childish or robotic delivery":"অতিরিক্ত মিষ্টি বা শিশুসুলভ" in s and "robotic" in s,
 "Live API voice expression updated":"নির্বাচিত Leda voice identity অক্ষুণ্ণ রাখবে" in s,
 "42 bubble styles retained":'currentAppearanceStyle = style.coerceIn(0, 41)' in s and '"Premium 3D A Orbit"' in s and '"Premium 3D N Orbit"' in s,
 "True 3D renderer retained":'val panels = 16' in s,
 "Three independently rolling rings retained":'railCamera.rotateX((42.0' in s and 'railCamera.rotateY((58.0' in s,
 "Speech fragmentation and reassembly retained":'breakup * (.88f + .18f * depth)' in s,
 "Salam-first greeting retained":'return "আসসালামু আলাইকুম! ALO Live-এ তোমাকে স্বাগতম। $entrance' in s,
 "Build59 task intelligence retained":"জটিল বা একাধিক ধাপের অনুরোধ পেলে প্রথমে লক্ষ্যটি নির্ধারণ করবে" in s,
 "Build54 idle check-in retained":"h.postDelayed(task, 60_000L)" in s,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)
