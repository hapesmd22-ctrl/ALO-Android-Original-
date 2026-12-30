from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
m=Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
checks={
 "versionCode 74":"versionCode = 74" in g,
 "versionName 63":'versionName = "63.0-Live-Camera-Streaming"' in g,
 "package preserved":'applicationId = "com.alo.app"' in g,
 "Build62 camera activity preserved":"class LiveCameraStudyActivity" in s,
 "visible local preview":"SurfaceView(this)" in s and "setPreviewDisplay(holder)" in s,
 "automatic stream start":"LiveService.startCameraStream()" in s,
 "continuous preview callback":"setPreviewCallbackWithBuffer" in s,
 "bounded one-frame-per-second sampling":"now - lastFrameAt >= 1000L" in s,
 "Gemini realtime video frames":'put("video"' in s and 'put("mimeType", "image/jpeg")' in s,
 "stream starts only in active Live session":"!service.run || !service.ready || service.inMandatoryBreak" in s,
 "stream prompt once at start":"ব্যবহারকারী Live Camera চালু করেছেন" in s,
 "explicit stop control":"লাইভ ক্যামেরা বন্ধ করে ফিরে যাও" in s,
 "stop on background or exit":"override fun onPause() { releaseCamera()" in s and "LiveService.stopCameraStream()" in s,
 "no still-capture dependency":"takePicture(" not in s[s.index("class LiveCameraStudyActivity"):s.index("class LiveService : Service()")],
 "camera permission retained":"android.permission.CAMERA" in m,
 "screen share retained":"Live Screen Share" in s,
 "Build61 greeting retained":"প্রথম উচ্চারিত শব্দ অবশ্যই হবে" in s,
 "Build62 study guidance retained":"অঙ্ক ধাপে ধাপে সমাধান করে ফল যাচাই করো" in s,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)

# CI trigger: Build63 streaming regression verification.
