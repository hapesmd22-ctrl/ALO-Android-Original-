from pathlib import Path
s = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
m = Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
checks = {
    "versionCode 75": "versionCode = 75" in g,
    "versionName 64": 'versionName = "64.0-Live-Study-Streaming-Upgrade"' in g,
    "package identity preserved": 'applicationId = "com.alo.app"' in g,
    "camera visible preview retained": "SurfaceView(this)" in s and "setPreviewDisplay(holder)" in s,
    "continuous camera frame callback retained": "setPreviewCallbackWithBuffer" in s,
    "bounded frame sampling retained": "now - lastFrameAt >= frameIntervalMs" in s,
    "camera pause control present": "লাইভ স্ট্রিম বিরতি / আবার চালু" in s,
    "pause stops remote streaming": "userPaused = !userPaused" in s and "LiveService.stopCameraStream()" in s,
    "pause prevents automatic restart": "if (!userPaused && !streaming" in s,
    "explicit camera exit retained": "লাইভ ক্যামেরা বন্ধ করে ফিরে যাও" in s,
    "voice and camera context combined": "ক্যামেরার ধারাবাহিক ফ্রেম ও ব্যবহারকারীর Live কথাকে একই প্রসঙ্গ" in s,
    "Bengali educational guidance": "বাংলায় ধাপে ধাপে বোঝাও" in s,
    "math verification instruction": "গণনা পুনরায় যাচাই করো" in s,
    "uncertainty instruction": "অনুমান না করে সীমাবদ্ধতা জানাও" in s,
    "session readiness gate retained": "!service.run || !service.ready || service.inMandatoryBreak" in s,
    "camera permission retained": "android.permission.CAMERA" in m,
    "Build63 live streaming service retained": "sendCameraStreamFrame" in s and 'put("mimeType", "image/jpeg")' in s,
    "screen sharing preserved": "Live Screen Share" in s,
    "Build61 greeting preserved": "প্রথম উচ্চারিত শব্দ অবশ্যই হবে" in s,
}
for name, passed in checks.items():
    print(("PASS " if passed else "FAIL ") + name)
failed = [name for name, passed in checks.items() if not passed]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed:
    raise SystemExit(1)

# Build64 CI activation trigger.
