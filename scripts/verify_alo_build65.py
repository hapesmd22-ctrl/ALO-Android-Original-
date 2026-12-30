from pathlib import Path
s = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
settings = (Path("settings.gradle.kts") if Path("settings.gradle.kts").exists() else Path("settings.gradle")).read_text(encoding="utf-8")
checks = {
 "versionCode 76": "versionCode = 76" in g,
 "Build65 versionName": 'versionName = "65.0-Bengali-Reading-OCR-Teacher"' in g,
 "package identity preserved": 'applicationId = "com.alo.app"' in g,
 "Tesseract4Android dependency": "cz.adaptech.tesseract4android:tesseract4android:4.9.0" in g,
 "JitPack repository configured": "jitpack.io" in settings,
 "Bengali OCR model asset present": Path("app/src/main/assets/tessdata/ben.traineddata").is_file() and Path("app/src/main/assets/tessdata/ben.traineddata").stat().st_size > 500000,
 "Tesseract Bengali initialization": 'api.init(root.absolutePath, "ben")' in s,
 "OCR runs off camera thread": "ocrExecutor.execute" in s and "scheduleBengaliOcr(rotated)" in s,
 "OCR is throttled": "now - lastOcrAt < 4000L" in s,
 "OCR confidence gate": "confidence >= 35" in s,
 "OCR candidate reaches Live context": "sendCameraOcrText(lastOcrText, confidence)" in s,
 "spelling-first sequence": "অক্ষর/ধ্বনি ধরে বানান করো" in s,
 "example words are explicit": "সু-খু = সুখু" in s and "দু-খু = দুখু" in s,
 "OCR is not treated as truth": "শুধু সহায়ক প্রার্থী" in s and "চূড়ান্ত সত্য বলবে না" in s,
 "teacher explanation and comprehension check": "একটি ছোট বোঝাপড়ার প্রশ্ন করো" in s,
 "high-detail camera preview": "it.width <= 1280 && it.height <= 720" in s,
 "improved JPEG quality": "CompressFormat.JPEG, 78" in s,
 "pause/resume retained": "লাইভ স্ট্রিম বিরতি / আবার চালু" in s and "userPaused" in s,
 "camera exit retained": "লাইভ ক্যামেরা বন্ধ করে ফিরে যাও" in s,
 "live frame streaming retained": "sendCameraStreamFrame(encoded)" in s,
 "voice-camera combined context retained": "ক্যামেরার ফ্রেম" in s and "Live কথাকে একই প্রসঙ্গ" in s,
}
for name, ok in checks.items():
 print(("PASS " if ok else "FAIL ") + name)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)
