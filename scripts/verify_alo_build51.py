from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
permissions = ["Accessibility Service", "Display over other apps", "Microphone", "Camera", "Contacts", "SMS", "Phone calls", "Notifications", "Live Screen Share"]
checks = {
    "All nine existing permission entries remain": all(f'PermissionItem("{x}"' in m for x in permissions),
    "Special access and runtime permission classification preserved": "বিশেষ App Access" in m and "Runtime permission" in m,
    "MediaProjection remains per-session consent": "প্রতি সেশন · MediaProjection consent" in m,
    "No additional broad permission introduced": all(x not in m for x in ["READ_CALL_LOG", "READ_SMS", "PACKAGE_USAGE_STATS", "BIND_NOTIFICATION_LISTENER_SERVICE"]),
    "Automatic Live readiness announcement preserved": "আমি প্রস্তুত—তুমি যা করতে চাও বলো" in m and "readyAnnouncementSent" in m,
    "Existing Live proactive prompt sender preserved": "private fun sendProactivePrompt" in m and '"clientContent"' in m,
    "Continuous screen frames remain supplied": "realtimeInput" in m and "image/jpeg" in m,
    "Successive frame change detection remains": "previousScreenSignature" in m and "changedPixels >= 6" in m,
    "Narration gated by active task": "frameSent && isScreenTaskActive(frameAt)" in m,
    "Only explicit phone tools activate the gate": 'name == "open_app" || name == "screen_text" || name == "phone_do"' in m,
    "Task gate expires after inactivity": "System.currentTimeMillis() + 90_000L" in m,
    "Initial task screen read is pending once": "screenTaskPromptPending = true" in m and "firstTaskReadReady" in m,
    "Two stable frames debounce screen changes": "stableFramesAfterChange >= 2" in m,
    "Eight-second narration throttle": "frameAt - lastScreenPromptAt >= 8000L" in m,
    "No unsolicited first-frame narration on share start": "স্ক্রিন শেয়ার এখন শুরু হয়েছে এবং প্রথম দৃশ্য এসেছে" not in m,
    "System prompt suppresses passive scroll and app navigation narration": "SCREEN SPEECH GATE (STRICT)" in m and "Recent Apps" in m and "scrolls up/down/sideways" in m,
    "System prompt requires an active task": "When no task is active, remain silent about screen content" in m,
    "Task prompt ignores irrelevant scroll and animation": "পরিবর্তনটি শুধু স্ক্রল/অ্যাপ নেভিগেশন/অ্যানিমেশন হলে" in m,
    "Task gate resets when screen sharing stops": "screenTaskActiveUntil = 0L" in m and "screenTaskPromptPending = false" in m,
    "Build49 cheerful Live personality preserved": "ALO BUILD49 JOYFUL BASELINE" in m,
    "All eight existing mood choices preserved": all(x in m for x in ['"রোমান্টিক" to', '"হাসিখুশি" to', '"মন খারাপ" to', '"অভিমানী" to', '"রাগী" to', '"ফিসফিসে ভূত" to', '"গার্লফ্রেন্ড" to', '"বন্ধু" to']),
    "Maps and WhatsApp interaction preserved": "sendWhatsAppAfterApproval" in m and "maps" in m,
    "YouTube and Creator handoff preserved": "playYouTubeResult(title: String)" in m and "continueYouTubeUpload(uri)" in m,
    "Build47 premium sections preserved": "দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা" in m and "তোমার ALO অভিজ্ঞতা" in m,
    "Accessibility service preserved": "class AloAccess : AccessibilityService()" in m,
    "Package identity unchanged": 'applicationId = "com.alo.app"' in g,
    "Build51 version metadata correct": "versionCode = 62" in g and 'versionName = "51.0-Task-Gated-Screen-Intelligence"' in g,
    "No destructive preference reset": "p.edit().clear()" not in m,
}
for label, ok in checks.items(): print(("PASS " if ok else "FAIL ") + label)
failed = [label for label, ok in checks.items() if not ok]
if failed: raise SystemExit("Build51 verification failed: " + ", ".join(failed))
print(f"Build51 verification passed: {len(checks)} checks")
