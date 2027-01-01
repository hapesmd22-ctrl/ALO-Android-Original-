from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
tile = Path("app/src/main/java/com/alo/app/AloQuickSettingsTileService.kt").read_text(encoding="utf-8")
state = Path("app/src/main/java/com/alo/app/AloLiveQuickState.kt").read_text(encoding="utf-8")
greeting = Path("app/src/main/java/com/alo/app/AloLiveGreeting.kt").read_text(encoding="utf-8")
manifest = Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")

checks = {
    "Build99 versionCode 110": "versionCode = 110" in gradle,
    "Build99 versionName": 'versionName = "99.0-Live-Voice-Quick-Panel"' in gradle,
    "ALO Quick Settings tile starts/stops LiveService": 'Intent(this, LiveService::class.java)' in tile and 'intent.action = "start"' in tile and 'intent.action = "stop"' in tile,
    "Tile no longer controls flashlight": "setTorchAndVerify" not in tile and "CameraManager" not in tile,
    "Tile does not launch the main app activity": "startActivity" not in tile and "getLaunchIntentForPackage" not in tile,
    "Tile state follows LiveService state": "AloLiveQuickState.running" in tile and "AloLiveQuickState.starting" in tile,
    "LiveService sets active state and starts bubble": "updateQuickPanelBubble(true)" in main and "AloLiveQuickState.running = true" in main,
    "LiveService stop removes bubble and clears state": "updateQuickPanelBubble(false)" in main and "stopService(Intent(this, AloBubbleOverlayService::class.java))" in main,
    "Wake words use the same LiveService activation path": '"hey alo"' in main and '"hey hello"' in main and 'Intent(this, LiveService::class.java).setAction("start")' in main,
    "Startup greeting is time-aware and varied": all(x in greeting for x in ["in 5..11", "in 12..16", "in 17..20", "alo_live_greeting_index"]),
    "Startup greeting avoids immediate repetition": "alo_live_greeting_last" in greeting and "if (selected == previous)" in greeting,
    "Startup greeting uses Android Bengali TTS": "TextToSpeech" in greeting and 'Locale("bn", "BD")' in greeting,
    "Live greeting is stopped with LiveService": "AloLiveGreeting.stop()" in main,
    "Quick Settings tile remains registered": 'android:name=".AloQuickSettingsTileService"' in manifest and "android.permission.BIND_QUICK_SETTINGS_TILE" in manifest,
    "Existing screenshot, device-control and mood features retained": all(x in main for x in ["takeScreenshot(android.view.Display.DEFAULT_DISPLAY", "AloAccess.goHome(this)", "GLOBAL_ACTION_RECENTS", "resolveMoodProfile().chatInstruction"]),
    "Existing Live Camera feature retained": "class LiveCameraStudyActivity" in main and "LiveCameraStudyActivity" in manifest,
    "Existing encrypted session guard retained": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build99 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build99 verification failed")
