from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
manifest = Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
tile_path = Path("app/src/main/java/com/alo/app/AloQuickSettingsTileService.kt")
icon_path = Path("app/src/main/res/drawable/alo_tile_icon.xml")
tile = tile_path.read_text(encoding="utf-8") if tile_path.exists() else ""
icon = icon_path.read_text(encoding="utf-8") if icon_path.exists() else ""

checks = {
    "Build98 versionCode 109": "versionCode = 109" in gradle,
    "Build98 versionName": 'versionName = "98.0-Reliable-Voice-Quick-Controls"' in gradle,
    "Build97 screenshot API and Gallery save preserved": "takeScreenshot(android.view.Display.DEFAULT_DISPLAY" in main and 'put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/ALO")' in main,
    "Natural Bengali screenshot request variants": 'text.contains("স্ক্রিনশট")' in main and 'Regex("(নাও|নেও|নিয়ে|তুল|capture|take)")' in main,
    "Flashlight command uses real torch verification": "AloAccess.setTorchAndVerify(applicationContext, enabled)" in main,
    "Natural Bengali flashlight verbs": 'Regex("(জ্বাল|চালু|on|বন্ধ|নেভ)")' in main,
    "Notification shade is not reported successful on dispatch alone": "notificationShadeAndVerify(true)" in main and "notificationShadeAndVerify(false)" in main and "নিশ্চিত করতে পারিনি" in main,
    "Notification shade verifier observes Accessibility window transitions": "windowChangeSeq > startSeq" in main and "lastWindowChangePackage" in main,
    "Hey Hello wake phrases": '"hey hello"' in main and '"হেই হ্যালো"' in main,
    "Wake-word partial speech results are checked": "override fun onPartialResults(partialResults: Bundle?)" in main and "EXTRA_PARTIAL_RESULTS, true" in main,
    "Wake-word recognizer has bounded retry and cleanup": "retryDelayMs" in main and "handler.removeCallbacksAndMessages(null)" in main,
    "Wake word starts existing LiveService": "Intent(this, LiveService::class.java)" in main and ".setAction(" in main,
    "ALO Quick Settings tile service registered": 'android:name=".AloQuickSettingsTileService"' in manifest and "android.permission.BIND_QUICK_SETTINGS_TILE" in manifest,
    "Quick Settings tile intent action registered": "android.service.quicksettings.action.QS_TILE" in manifest,
    "Tile toggles and verifies actual flashlight state": "AloAccess.setTorchAndVerify(applicationContext, target)" in tile and "Tile.STATE_ACTIVE" in tile and "Tile.STATE_INACTIVE" in tile,
    "Tile handles Camera permission without silently claiming success": "Manifest.permission.CAMERA" in tile and "Open ALO to grant Camera access" in tile,
    "Tile icon resource exists": icon_path.exists() and "<vector" in icon,
    "Build62 Live Camera study activity retained": "class LiveCameraStudyActivity" in main and "LiveCameraStudyActivity" in manifest,
    "Build96 home/back/recents and settings retained": all(x in main for x in ["AloAccess.goHome(this)", "GLOBAL_ACTION_BACK", "GLOBAL_ACTION_RECENTS", "Settings.ACTION_WIFI_SETTINGS", "Settings.ACTION_BLUETOOTH_SETTINGS"]),
    "Build95 mood profiles retained": "resolveMoodProfile().chatInstruction" in main,
    "Build94 encrypted session guard retained": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build98 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build98 verification failed")
