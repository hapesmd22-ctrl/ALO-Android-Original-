from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
permissions = ["Accessibility Service", "Display over other apps", "Microphone", "Camera", "Contacts", "SMS", "Phone calls", "Notifications", "Live Screen Share"]
checks = {
    "All nine existing permission entries remain": all(f'PermissionItem("{x}"' in m for x in permissions),
    "Special access and runtime permission classification preserved": "বিশেষ App Access" in m and "Runtime permission" in m,
    "MediaProjection remains per-session consent": "প্রতি সেশন · MediaProjection consent" in m,
    "No additional broad permission introduced": all(x not in m for x in ["READ_CALL_LOG", "READ_SMS", "PACKAGE_USAGE_STATS", "BIND_NOTIFICATION_LISTENER_SERVICE"]),
    "Live ready announcement remains once per session": "readyAnnouncementSent" in m and "if (!readyAnnouncementSent)" in m,
    "Live greeting is personalized from saved profile name": 'p.getString("name", "")' in m and "liveWelcomePrompt(p)" in m,
    "Greeting starts with salaam and welcome": "আসসালামু আলাইকুম!" in m and "ALO-তে স্বাগতম জানাও" in m,
    "ALO identity and AI assistant role spoken": "আমি আলো, তোমার AI সহকারী" in m,
    "User name is spoken after ALO identity when available": "এরপর তাকে নাম ধরে স্বাভাবিকভাবে সম্বোধন করো" in m,
    "Unknown user name is never invented": "কোনো নাম অনুমান বা বানিয়ে বলবে না" in m,
    "Permission audit checks Accessibility and Overlay": "AloAccess.inst == null" in m and "Settings.canDrawOverlays(this)" in m,
    "Permission audit checks optional runtime permissions": all(x in m for x in ["Manifest.permission.CAMERA", "Manifest.permission.READ_CONTACTS", "Manifest.permission.SEND_SMS", "Manifest.permission.CALL_PHONE", "Manifest.permission.POST_NOTIFICATIONS"]),
    "Permission audit directs user to Permission Center without changing settings": "ALO Permission Center থেকে চালু করতে হবে" in m and "নিজে থেকে সেটিংস বদলাবে না" in m,
    "Screen sharing announces itself by voice": "screenShareAnnouncementPending" in m and "স্ক্রিন শেয়ার চালু হয়েছে—এখন আমি তোমার দৃশ্যমান স্ক্রিন দেখতে পাচ্ছি" in m,
    "Major accessibility window transitions are recorded": "AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED" in m and "windowChangeSeq++" in m,
    "Keyboard and ALO own-package events are filtered": "isKeyboard" in m and "pkg != this.packageName" in m,
    "Scroll/content events do not trigger major transition capture": "TYPE_VIEW_SCROLLED" not in m and "TYPE_WINDOW_CONTENT_CHANGED" not in m,
    "Screen frame checks new window transition sequence": "currentWindowSeq != lastHandledWindowChangeSeq" in m,
    "Home, Recent Apps and new app transitions are considered": "Home Screen, Recent Apps, বা নতুন অ্যাপ" in m,
    "Transient overlays and keyboard transitions remain silent": "keyboard, ক্ষণস্থায়ী overlay" in m,
    "Major transition speech has a debounce interval": "frameAt - lastMajorWindowPromptAt >= 2500L" in m,
    "Screen share announcement is reset at start and stop": m.count("screenShareAnnouncementPending = false") >= 2,
    "Build51 task-gated narration remains intact": "frameSent && isScreenTaskActive(frameAt)" in m and "screenTaskActiveUntil = 0L" in m,
    "Two stable frames and task narration throttle remain": "stableFramesAfterChange >= 2" in m and "frameAt - lastScreenPromptAt >= 8000L" in m,
    "Live continuous screen frames remain supplied": "realtimeInput" in m and "image/jpeg" in m,
    "Build49 cheerful Live personality preserved": "ALO BUILD49 JOYFUL BASELINE" in m,
    "All eight existing mood choices preserved": all(x in m for x in ['"রোমান্টিক" to', '"হাসিখুশি" to', '"মন খারাপ" to', '"অভিমানী" to', '"রাগী" to', '"ফিসফিসে ভূত" to', '"গার্লফ্রেন্ড" to', '"বন্ধু" to']),
    "Maps and WhatsApp interaction preserved": "sendWhatsAppAfterApproval" in m and "maps" in m,
    "YouTube and Creator handoff preserved": "playYouTubeResult(title: String)" in m and "continueYouTubeUpload(uri)" in m,
    "Build47 premium sections preserved": "দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা" in m and "তোমার ALO অভিজ্ঞতা" in m,
    "Accessibility service preserved": "class AloAccess : AccessibilityService()" in m,
    "Package identity unchanged": 'applicationId = "com.alo.app"' in g,
    "Build52 version metadata correct": "versionCode = 63" in g and 'versionName = "52.0-Major-Screen-Awareness-Welcome"' in g,
    "No destructive preference reset": "p.edit().clear()" not in m,
}
for label, ok in checks.items(): print(("PASS " if ok else "FAIL ") + label)
failed = [label for label, ok in checks.items() if not ok]
if failed: raise SystemExit("Build52 verification failed: " + ", ".join(failed))
print(f"Build52 verification passed: {len(checks)} checks")
