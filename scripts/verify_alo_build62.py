from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
m=Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
checks={
 "versionCode 73":"versionCode = 73" in g,
 "versionName 62":"62.0-Live-Camera-Study-Assistant" in g,
 "package preserved":'applicationId = "com.alo.app"' in g,
 "Live Camera entry":"Live Camera · Study Assistant" in s,
 "camera Activity registered":'android:name=".LiveCameraStudyActivity"' in m,
 "camera permission":"android.permission.CAMERA" in m,
 "foreground-only camera lifecycle":"override fun onPause() { releaseCamera()" in s,
 "explicit capture control":"Capture & Ask Leda" in s,
 "still JPEG transmitted":"mimeType\", \"image/jpeg\"" in s,
 "Gemini Live realtime video":"realtimeInput" in s and 'put("video"' in s,
 "Live session gating":"!service.run || !service.ready || service.inMandatoryBreak" in s,
 "educational accuracy guidance":"অঙ্ক ধাপে ধাপে সমাধান করে ফল পুনরায় যাচাই করো" in s,
 "unclear image no guessing":"অনুমান না করে কোন অংশটি অস্পষ্ট" in s,
 "existing screen share retained":"Live Screen Share" in s,
 "existing Live controls retained":"Voice Pause / Resume" in s and "Voice Reconnect" in s,
 "Build61 greeting retained":"প্রথম উচ্চারিত শব্দ অবশ্যই হবে" in s,
 "Build61 Home version retained":"appVersion" in s,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)
