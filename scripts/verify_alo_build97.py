from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
xml = Path("app/src/main/res/xml/accessibility_config.xml").read_text(encoding="utf-8")

checks = {
    "Build97 versionCode 108": "versionCode = 108" in gradle,
    "Build97 versionName": 'versionName = "97.0-Advanced-Voice-Device-Intelligence"' in gradle,
    "Multi-command interpretation is available": "val commandParts = raw.split" in main,
    "Direct screenshot command routes to Android Accessibility API": 'service.captureScreenshot(applicationContext)' in main and "takeScreenshot(android.view.Display.DEFAULT_DISPLAY" in main,
    "Screenshot saved to Pictures/ALO using MediaStore": 'put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/ALO")' in main and "MediaStore.Images.Media.IS_PENDING" in main,
    "Screenshot capability declared in Accessibility config": 'android:canTakeScreenshot="true"' in xml,
    "Notification shade open command": "GLOBAL_ACTION_NOTIFICATIONS" in main,
    "Notification shade close command has Android-version fallback": "GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE" in main and "GLOBAL_ACTION_BACK" in main,
    "Flashlight command from Build96 remains": "AloAccess.setTorchAndVerify(applicationContext, enabled)" in main,
    "Build96 home/back/recents and settings remain": all(x in main for x in ["AloAccess.goHome(this)", "GLOBAL_ACTION_BACK", "GLOBAL_ACTION_RECENTS", "Settings.ACTION_WIFI_SETTINGS", "Settings.ACTION_BLUETOOTH_SETTINGS"]),
    "Build95 mood and Live Voice profile remain": "resolveMoodProfile().chatInstruction" in main,
    "Build94 encrypted session guard remains": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in main,
    "No direct-call permission escalation in local phone router": "Intent.ACTION_CALL" not in main[main.find("private fun handleLocalPhoneCommand"):main.find("private fun send(text: String)")],
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build97 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build97 verification failed")

# Build97 CI retrigger after APK metadata assertion update.
