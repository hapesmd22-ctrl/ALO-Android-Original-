from pathlib import Path
import re

root = Path("app/src/main")
main = (root / "java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
manifest = (root / "AndroidManifest.xml").read_text(encoding="utf-8")
tile = (root / "java/com/alo/app/AloQuickSettingsTileService.kt").read_text(encoding="utf-8")
greeting = (root / "java/com/alo/app/AloLiveGreeting.kt").read_text(encoding="utf-8")
consent = (root / "java/com/alo/app/AloScreenShareConsentActivity.kt").read_text(encoding="utf-8")

checks = {
 "Build100 versionCode 111": "versionCode = 111" in gradle,
 "Build100 versionName": 'versionName = "100.0-Live-Voice-Natural-Greeting-Screen-Share"' in gradle,
 "WakeWordService class removed": "class WakeWordService" not in main,
 "Wake Word settings row removed": "Hey ALO / Hey Hello Wake Word" not in main,
 "Wake Word lifecycle hooks removed": "WakeWordService" not in main and 'getBoolean("wakeword"' not in main,
 "Wake Word manifest service removed": 'android:name=".WakeWordService"' not in manifest,
 "Quick Settings still starts and stops LiveService": 'Intent(this, LiveService::class.java)' in tile and 'intent.action = "start"' in tile and 'intent.action = "stop"' in tile,
 "Quick Settings requests screen capture consent": "AloScreenShareConsentActivity" in tile and "startActivityAndCollapse" in tile,
 "Screen capture requires Android consent": "createScreenCaptureIntent()" in consent and "resultCode == RESULT_OK" in consent,
 "Consent result starts existing LiveService screen action": 'setAction("screen")' in consent and 'putExtra("rc", resultCode)' in consent and 'putExtra("data", data)' in consent,
 "Live notification offers Screen Share action": "AloScreenShareConsentActivity" in main and '"স্ক্রিন শেয়ার"' in main,
 "Gemini TTS used for startup greeting": "generateContent?key=" in greeting and "responseModalities" in greeting,
 "Selected Gemini voice identity retained": 'getString("gv", "Aoede")' in greeting and '"voiceName", voice' in greeting,
 "No Android TTS robotic fallback in greeting": "TextToSpeech" not in greeting,
 "Existing MediaProjection service remains": "getMediaProjection(rc, data)" in main and "screen_stop" in main,
 "Existing Live Voice startup preserved": "private fun startLive()" in main and "updateQuickPanelBubble(true)" in main,
 "Existing screen sharing permission declaration retained": "FOREGROUND_SERVICE_MEDIA_PROJECTION" in manifest,
 "Existing QS tile service remains registered": 'android:name=".AloQuickSettingsTileService"' in manifest,
}
for name, ok in checks.items():
 print(("PASS " if ok else "FAIL ") + name)
print(f"Build100 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
 raise SystemExit("Build100 verification failed")
