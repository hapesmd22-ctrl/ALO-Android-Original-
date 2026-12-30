from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "versionCode 79":"versionCode = 79" in g,
 "versionName 68":"68.0-Natural-Avatar-Articulation" in g,
 "three gallery choices retained":"Voice Face · Leda" in s and "Living Cosmic Bubble · Aurora" in s and "Living Cosmic Bubble · Rose Nebula" in s,
 "face renderer retained":"private fun drawVoiceFaceBubble(" in s,
 "expressive eyebrows":"Expressive brows" in s and "val browLift" in s,
 "speech envelope":"val articulation" in s and "val vowelShape" in s,
 "variable mouth aperture":"val mouthWidth" in s and "val mouthOpen" in s,
 "audio reactive energy":"val active = (e - .055f).coerceAtLeast(0f)" in s,
 "natural blinking retained":"val blinkWave" in s and "val eyeOpen" in s,
 "gaze movement retained":"val gazeX" in s and "val gazeY" in s,
 "animated hair retained":"val hairWave" in s and "val strand" in s,
 "orbital rails retained":"Three independently rotating orbital rails" in s,
 "crystal particles retained":"for (i in 0 until 22)" in s,
 "cosmic bubbles retained":"appearanceStyle == 42 || appearanceStyle == 43" in s,
 "Build65 Bengali OCR retained":"sendCameraOcrText" in s and "prepareBengaliOcr" in s,
 "Build64 pause/resume retained":"userPaused" in s and "লাইভ স্ট্রিম বিরতি / আবার চালু" in s,
 "Build63 live camera retained":"sendCameraStreamFrame(encoded)" in s,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
failed=[k for k,v in checks.items() if not v]
print(f"Build68 verifier: {len(checks)-len(failed)}/{len(checks)} PASS")
if failed: raise SystemExit(1)
