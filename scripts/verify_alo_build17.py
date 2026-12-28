#!/usr/bin/env python3
"""Static regression gates for ALO Build 17's voice-first unified upgrade."""
from pathlib import Path

def read(path: str) -> str:
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"Missing expected file: {path}")
    return p.read_text(encoding="utf-8")

def require(source: str, needle: str, label: str) -> None:
    if needle not in source:
        raise SystemExit(f"Build 17 verification failed: {label}")

main = read("app/src/main/java/com/alo/app/AloV6.kt")
manifest = read("app/src/main/AndroidManifest.xml")
agent = read("app/src/main/java/com/alo/app/AloAgentTasks.kt")
gradle = read("app/build.gradle.kts")

if 'requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO, Manifest.permission.CAMERA' in main:
    raise SystemExit("Build 17 verification failed: first-launch blanket permission request remains")

require(main, "private fun ensureMicrophonePermission(): Boolean", "on-demand microphone permission gate")
require(main, "requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 42)", "microphone requested only at voice feature use")
require(main, "if (!ensureMicrophonePermission()) return", "Live Voice permission gate")
require(main, "private fun scheduleSpeechRetry()", "speech retry controller")
require(main, "speechRetryCount = (speechRetryCount + 1).coerceAtMost(6)", "bounded retry count")
require(main, "minOf(8000L, 500L * (1 shl (speechRetryCount - 1)))", "exponential retry backoff")
require(main, "speechRetryCount = 0", "retry reset after successful recognition")
require(main, "override fun onResults(r: Bundle)", "speech result handling")
require(main, 'putExtra(RecognizerIntent.EXTRA_LANGUAGE, "bn-BD")', "Bengali speech recognition")
require(main, "override fun onStartCommand(i: Intent?", "Live service lifecycle")
require(main, '"screen_stop"', "explicit screen-share stop action")
require(main, '"Wake Word বন্ধ"', "explicit Wake Word stop action")
require(main, '"Live বন্ধ"', "explicit Live Voice stop action")

for permission in [
    'android.permission.RECORD_AUDIO',
    'android.permission.CAMERA',
    'android.permission.SEND_SMS',
    'android.permission.CALL_PHONE',
    'android.permission.READ_CONTACTS',
    'android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION',
]:
    require(manifest, permission, f"manifest permission declaration: {permission}")

require(agent, "MAX_HISTORY = 40", "bounded task history")
require(agent, '"interrupted"', "interrupted tasks are not silently resumed")
require(agent, '"cancelled"', "task cancellation state")
require(gradle, 'applicationId = "com.alo.app"', "stable application ID")

print("ALO Build 17 static regression checks passed")
