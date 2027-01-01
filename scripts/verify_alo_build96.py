from pathlib import Path
main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build96 versionCode 107": "versionCode = 107" in gradle,
    "Build96 versionName": 'versionName = "96.0-Voice-Device-Control"' in gradle,
    "Local phone command router exists": "private fun handleLocalPhoneCommand(command: String): Boolean" in main,
    "Voice/chat input routes local commands before AI request": "pendingAttachment == null && handleLocalPhoneCommand(raw)" in main,
    "Home, Back and Recents commands": all(x in main for x in ["AloAccess.goHome(this)", "GLOBAL_ACTION_BACK", "GLOBAL_ACTION_RECENTS"]),
    "Wi-Fi, Bluetooth and Display settings shortcuts": all(x in main for x in ["Settings.ACTION_WIFI_SETTINGS", "Settings.ACTION_BLUETOOTH_SETTINGS", "Settings.ACTION_DISPLAY_SETTINGS"]),
    "Media volume controls": all(x in main for x in ["ADJUST_RAISE", "ADJUST_LOWER", "ADJUST_MUTE", "ADJUST_UNMUTE"]),
    "Flashlight uses permission and verified state": "AloAccess.setTorchAndVerify(applicationContext, enabled)" in main and "Manifest.permission.CAMERA" in main,
    "App launching uses package resolver": "AloAccess.resolveAppPackage(this, appName)" in main and "AloAccess.launchPackage(this, pkg)" in main,
    "Calls remain user-confirmed through dialer only": "Intent.ACTION_DIAL" in main and "Intent.ACTION_CALL" not in main[main.find("private fun handleLocalPhoneCommand"):main.find("private fun send(text: String)")],
    "Build95 mood and Live Voice profiles preserved": "resolveMoodProfile().chatInstruction" in main and 'mood == "যত্নশীল বন্ধু" ->' in main,
    "Build94 encrypted session guard preserved": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build96 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build96 verification failed")
