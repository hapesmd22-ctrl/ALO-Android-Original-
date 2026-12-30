from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "versionCode 80":"versionCode = 80" in g,
 "versionName 69":"69.0-User-Directed-Live-Builder" in g,
 "strict user-initiated speech policy":"USER-INITIATED SPEECH ONLY (STRICT)" in s,
 "passive frames are silent":"Live Screen Share frames are silent visual context only" in s,
 "automatic Live greeting disabled":"if (run && ready) { /* wait silently for the user's first request */ }" in s,
 "screen-share spoken announcement disabled":"screenShareAnnouncementPending = false" in s,
 "automatic window transition narration disabled":"if (false && frameSent && currentWindowSeq != lastHandledWindowChangeSeq)" in s,
 "automatic screen-task narration disabled":"if (false && (firstTaskReadReady || stableTaskChangeReady)" in s,
 "live camera stream preserved":"sendCameraStreamFrame(encoded)" in s,
 "camera pause/resume preserved":"userPaused" in s and "লাইভ স্ট্রিম বিরতি / আবার চালু" in s,
 "Bengali OCR preserved":"sendCameraOcrText" in s and "prepareBengaliOcr" in s,
 "Build68 Leda renderer preserved":"private fun drawVoiceFaceBubble(" in s,
 "Build68 expressive mouth preserved":"val articulation" in s and "val vowelShape" in s,
 "three avatar styles preserved":"Voice Face · Leda" in s and "Living Cosmic Bubble · Aurora" in s and "Living Cosmic Bubble · Rose Nebula" in s,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
failed=[k for k,v in checks.items() if not v]
print(f"Build69 verifier: {len(checks)-len(failed)}/{len(checks)} PASS")
if failed: raise SystemExit(1)
