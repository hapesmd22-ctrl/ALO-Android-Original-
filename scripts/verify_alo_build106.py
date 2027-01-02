from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build106 versionCode 117": "versionCode = 117" in gradle,
    "Build106 versionName": 'versionName = "106.0-Phone-Capabilities-Upgrade"' in gradle,
    "Package identity preserved": 'applicationId = "com.alo.app"' in gradle,
    "Existing local phone command router preserved": "private fun handleLocalPhoneCommand(command: String): Boolean" in main,
    "Battery percentage read from Android BatteryManager": "BATTERY_PROPERTY_CAPACITY" in main and 'text in setOf("ব্যাটারি", "ব্যাটারির অবস্থা", "চার্জ কত", "battery", "battery status")' in main,
    "Network state uses Android ConnectivityManager": "connectivity.activeNetworkInfo" in main and "active?.isConnected == true" in main,
    "Network status avoids claiming internet reachability": "ইন্টারনেট সাইটে প্রবেশ নিশ্চিত করতে ব্রাউজার পরীক্ষা করো" in main,
    "Location controls open Android settings": "Settings.ACTION_LOCATION_SOURCE_SETTINGS" in main,
    "App permission controls open Android App Info": "Settings.ACTION_APPLICATION_DETAILS_SETTINGS" in main,
    "Existing volume and flashlight controls remain": "ADJUST_RAISE" in main and "AloAccess.setTorchAndVerify(applicationContext, enabled)" in main,
    "Call actions remain user-confirmed": (lambda start: start >= 0 and "Intent.ACTION_DIAL" in main[start:(end if (end := main.find("\n    private fun ", start + 1)) != -1 else len(main))] and "startActivity(Intent(Intent.ACTION_DIAL" in main[start:(end if end != -1 else len(main))] and "Intent.ACTION_CALL" not in main[start:(end if end != -1 else len(main))])(main.find("private fun handleLocalPhoneCommand(command: String): Boolean")),
    "Build105 3D avatar remains": "android.graphics.Camera()" in main and "canvas.concat(avatarMatrix)" in main,
    "Build104 cancellable Bengali voice retry remains": "private var speechRetryTask: Runnable? = null" in main and "private fun cancelSpeechRetry()" in main,
    "Build103 long-term memory ranker remains": "private fun rankMemories(query: String, limit: Int = 12)" in main,
    "Shilpi companion mode remains": "private fun isShilpiMode()" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build106 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build106 verification failed")
