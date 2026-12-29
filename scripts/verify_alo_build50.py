from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
permission_titles = ["Accessibility Service", "Display over other apps", "Microphone", "Camera", "Contacts", "SMS", "Phone calls", "Notifications", "Live Screen Share"]
checks = {
    "All nine existing permission entries remain": all(f'PermissionItem("{name}"' in m for name in permission_titles),
    "Permission audit distinguishes special access": "বিশেষ App Access" in m,
    "Permission audit distinguishes runtime permissions": "Runtime permission" in m,
    "Screen share remains per-session MediaProjection consent": "প্রতি সেশন · MediaProjection consent" in m,
    "No additional broad permission is introduced by this patch": all(x not in m for x in ["READ_CALL_LOG", "READ_SMS", "PACKAGE_USAGE_STATS", "BIND_NOTIFICATION_LISTENER_SERVICE"]),
    "Live automatically announces readiness": "আমি প্রস্তুত—তুমি যা করতে চাও বলো" in m and "ব্যবহারকারী এখনো কথা বলেনি" in m,
    "Readiness prompt is sent once per Live session": "readyAnnouncementSent" in m,
    "Proactive prompts use the existing Live connection": "private fun sendProactivePrompt" in m and '"clientContent"' in m,
    "Screen-share frames remain continuously supplied": "realtimeInput" in m and "image/jpeg" in m,
    "Screen changes are detected from successive frames": "previousScreenSignature" in m and "changedPixels >= 6" in m,
    "Small changes and scroll movement trigger re-reading": "ছোট পরিবর্তন, নতুন লেখা, স্ক্রল" in m and "নতুন দৃশ্যমান viewport নিজে থেকে পড়ো" in m,
    "Screen narration is throttled to avoid identical-frame chatter": "frameAt - lastScreenPromptAt >= 1800L" in m,
    "First shared screen is proactively described": "প্রথম দৃশ্য এসেছে" in m,
    "Screen-change tracker resets on share start": "previousScreenSignature = null" in m,
    "Screen-change tracker clears when share stops": "latestScreenFrameBase64 = null" in m and "lastScreenPromptAt = 0L" in m,
    "Screen sharing still requires active Live session": "if (data == null || !run) return" in m,
    "Existing Accessibility service preserved": "class AloAccess : AccessibilityService()" in m,
    "Build49 cheerful Chat personality preserved": "ALO BUILD49 JOYFUL PERSONALITY" in m,
    "Build49 cheerful Live personality preserved": "ALO BUILD49 JOYFUL BASELINE" in m,
    "Existing mood choices preserved": all(x in m for x in ['"রোমান্টিক" to', '"হাসিখুশি" to', '"মন খারাপ" to', '"অভিমানী" to', '"রাগী" to', '"ফিসফিসে ভূত" to', '"গার্লফ্রেন্ড" to', '"বন্ধু" to']),
    "Maps and WhatsApp interaction preserved": all(x in m for x in ["maps", "sendWhatsAppAfterApproval"]),
    "YouTube and Creator handoff preserved": "playYouTubeResult(title: String)" in m and "continueYouTubeUpload(uri)" in m,
    "Build47 premium sections preserved": "দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা" in m and "তোমার ALO অভিজ্ঞতা" in m,
    "Package identity unchanged": 'applicationId = "com.alo.app"' in g,
    "Build50 version metadata": "versionCode = 61" in g and 'versionName = "50.0-Proactive-Live-Screen-Intelligence"' in g,
    "No destructive preference reset": "p.edit().clear()" not in m,
}
for name, ok in checks.items(): print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed: raise SystemExit("Build50 verification failed: " + ", ".join(failed))
print(f"Build50 verification passed: {len(checks)} checks")
