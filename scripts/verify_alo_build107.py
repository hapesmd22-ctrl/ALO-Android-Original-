from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
    "Build107 versionCode 118": "versionCode = 118" in gradle,
    "Build107 versionName": 'versionName = "107.0-Premium-Experience-Final"' in gradle,
    "Package identity preserved": 'applicationId = "com.alo.app"' in gradle,
    "Voice-reactive premium halo is present": "val haloPulse" in main and "val haloAlpha" in main,
    "Halo responds only when voice energy is present": "if (active > 0.02f)" in main and "active.coerceIn(0f, 1f)" in main,
    "Double halo animation is rendered": main.count("canvas.drawCircle(cx, cy + bob * 0.35f") >= 2,
    "Shared Canvas Paint state is restored": all(x in main for x in ["fill.style = oldHaloStyle", "fill.strokeWidth = oldHaloStrokeWidth", "fill.color = oldHaloColor", "fill.alpha = oldHaloAlpha", "fill.shader = oldHaloShader"]),
    "3D avatar perspective remains": "android.graphics.Camera()" in main and "canvas.concat(avatarMatrix)" in main,
    "Audio-reactive mouth and blink remain": "val mouthOpen" in main and "val blinkWave" in main,
    "Adaptive particle budgets remain": "val particleCount = if (base < 112f) 12 else if (base < 176f) 17 else 22" in main,
    "Power-save-aware animation remains": "PowerManager" in main and "isPowerSaveMode" in main,
    "Build106 phone capabilities remain": "BATTERY_PROPERTY_CAPACITY" in main and "Settings.ACTION_LOCATION_SOURCE_SETTINGS" in main and "Settings.ACTION_APPLICATION_DETAILS_SETTINGS" in main,
    "User-confirmed dialer flow remains": (lambda start: start >= 0 and "Intent.ACTION_DIAL" in main[start:(end if (end := main.find("\n    private fun ", start + 1)) != -1 else len(main))] and "Intent.ACTION_CALL" not in main[start:(end if end != -1 else len(main))])(main.find("private fun handleLocalPhoneCommand(command: String): Boolean")),
    "Build104 cancellable Bengali voice retry remains": "private var speechRetryTask: Runnable? = null" in main and "private fun cancelSpeechRetry()" in main,
    "Build103 long-term memory ranker remains": "private fun rankMemories(query: String, limit: Int = 12)" in main,
    "Shilpi companion mode remains": "private fun isShilpiMode()" in main,
}

for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
passed = sum(checks.values())
print(f"Build107 verifier: {passed}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build107 verification failed")
