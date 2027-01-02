from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build105 versionCode 116": "versionCode = 116" in gradle,
    "Build105 versionName": 'versionName = "105.0-3D-Avatar-Depth-Upgrade"' in gradle,
    "Package identity preserved": 'applicationId = "com.alo.app"' in gradle,
    "Existing Leda face renderer preserved": "private fun drawVoiceFaceBubble(" in main,
    "Perspective camera transform present": "android.graphics.Camera()" in main and "avatarCamera.rotateX(depthTiltX)" in main and "avatarCamera.rotateY(depthTiltY)" in main,
    "3D transform is applied to face group": "canvas.concat(avatarMatrix)" in main,
    "Dynamic specular face lighting": "val lightDrift" in main and "android.graphics.RadialGradient(" in main,
    "Audio-reactive mouth remains": "val mouthOpen" in main and "val active = (e - .055f).coerceAtLeast(0f)" in main,
    "Natural blink and gaze remain": "val blinkWave" in main and "val gazeX" in main and "val gazeY" in main,
    "Animated hair and orbital particles remain": "val hairWave" in main and "Three independently rotating orbital rails" in main and "for (i in 0 until 22)" in main,
    "Build104 cancellable voice retry remains": "private var speechRetryTask: Runnable? = null" in main and "private fun cancelSpeechRetry()" in main,
    "Shilpi persona and voice remain": "private fun isShilpiMode()" in main and 'tts.setSpeechRate(0.97f)' in main,
    "Long-term memory ranker remains": "private fun rankMemories(query: String, limit: Int = 12)" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build105 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build105 verification failed")
