from pathlib import Path
import re
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "Build58 versionCode 69":"versionCode = 69" in g,
 "Build58 versionName":"58.0-True-3D-Voice-Particle-Animation" in g,
 "Package identity preserved":'applicationId = "com.alo.app"' in g,
 "42 selectable styles preserved":'"Premium 3D A Orbit"' in s and '"Premium 3D N Orbit"' in s and 'currentAppearanceStyle = style.coerceIn(0, 41)' in s,
 "Previous premium Orbital Glass preserved":'"Premium 3D Orbital Glass"' in s and 'if (appearanceStyle == 39)' in s,
 "Previous A and N styles preserved":'"Premium 3D N"' in s and '"Premium 3D A"' in s,
 "True multi-axis shell tumble":'camera.rotateX((t * (if (speaking) 92.0' in s and 'camera.rotateY((t * (if (speaking) -128.0' in s and 'camera.rotateZ((t * (if (speaking) 76.0' in s,
 "Continuous idle rotation retained":'if (speaking) 310.0 else 68.0' in s,
 "Three independently rolling camera rings":'railCamera.rotateX((42.0' in s and 'railCamera.rotateY((58.0' in s and 'railCamera.rotateZ((spin * (if (i == 0) 126.0' in s,
 "Sixteen shell panels retained":'val panels = 16' in s and 'for (i in 0 until panels)' in s,
 "Speech drives larger breakup":'val breakup = if (speaking)' in s and 'breakup * (.88f + .18f * depth)' in s,
 "Fragments tumble independently":'val panelRotation = angle +' in s and 't * (if (speaking) 118.0 else 26.0)' in s,
 "Particle dispersion increases while speaking":'breakup * 1.75f' in s and 'if (speaking) 1.25 + e * .9' in s,
 "Quiet reassembly behavior retained":'else if (listening) .06f + e * .18f' in s and 'else .035f' in s,
 "A/N true 3D rotation":'letterCamera.rotateY((t * (if (speaking) 112.0' in s and 'letterCamera.rotateX((t * (if (speaking) -84.0' in s,
 "A/N particles scatter and return":'spread * (2.15f + (i % 4) * .24f)' in s,
 "Always Salam-first Live greeting":'return "আসসালামু আলাইকুম! ALO Live-এ তোমাকে স্বাগতম।' in s,
 "Professional longer entrance":'আমি অপ্রয়োজনীয়ভাবে কথা বলে বিরক্ত করব না' in s and 'এখন আমি তোমার কথা শোনার জন্য প্রস্তুত।' in s,
 "Varied entrance wording retained":'val entrance = when' in s and 'System.currentTimeMillis() / 1000L % 4L' in s,
 "Screen-share Salam-first professional line":'ALO Live Screen Share চালু হয়েছে। তুমি যে কাজের নির্দেশ দেবে' in s,
 "Unsolicited window narration absent":'val currentWindowSeq = AloAccess.windowChangeSeq' not in s and 'Android একটি বড় window/app transition' not in s,
 "Build54 idle check-in preserved":'h.postDelayed(task, 60_000L)' in s,
 "Build53 TTS models preserved":'gemini-3.8-flash-tts' in s and 'gemini-3.8-flash-lite-tts' in s,
 "Leda preference preserved":'build55_leda_voice_applied' in s and 'Profile("leda", "Leda"' in s,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)
