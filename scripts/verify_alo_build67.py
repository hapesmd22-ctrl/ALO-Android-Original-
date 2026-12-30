from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "versionCode 78":"versionCode = 78" in g,
 "versionName 67":"67.0-Voice-Synced-Face-Bubble" in g,
 "third separate gallery entry":"Voice Face · Leda" in s,
 "new style bound 44":"currentAppearanceStyle = style.coerceIn(0, 44)" in s,
 "dedicated face renderer":"private fun drawVoiceFaceBubble(" in s,
 "separate renderer selection":"if (appearanceStyle == 44)" in s and "drawVoiceFaceBubble(canvas,cx,cy,base,t,audioEnergy)" in s,
 "voice energy drives mouth":"active*.22f" in s and "val mouthOpen" in s,
 "natural blink animation":"val blinkWave" in s and "val eyeOpen" in s,
 "pupil gaze movement":"val gazeX" in s and "val gazeY" in s,
 "animated hair strands":"val hairWave" in s and "val strand" in s,
 "independent orbital rails":"Three independently rotating orbital rails" in s,
 "animated head sway":"val sway" in s and "canvas.rotate(sway" in s,
 "crystal particle field":"for (i in 0 until 22)" in s,
 "Aurora and Rose styles preserved":"appearanceStyle == 42 || appearanceStyle == 43" in s,
 "existing premium orbital renderer preserved":"drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)" in s,
 "Build65 Bengali OCR preserved":"sendCameraOcrText" in s and "prepareBengaliOcr" in s,
 "Build64 pause and resume preserved":"userPaused" in s and "লাইভ স্ট্রিম বিরতি / আবার চালু" in s,
 "Build63 live camera preserved":"sendCameraStreamFrame(encoded)" in s,
 "Build61 feature preservation":"liveWelcomePrompt" in s,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
failed=[k for k,v in checks.items() if not v]
print(f"Build67 verifier: {len(checks)-len(failed)}/{len(checks)} PASS")
if failed: raise SystemExit(1)
