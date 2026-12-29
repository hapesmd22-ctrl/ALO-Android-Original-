from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build48 cache and connection safeguards retained": all(x in m for x in ["groqModelCacheAt", "geminiModelCacheAt", "finally { c.disconnect() }"]),
    "All existing mood choices retained": all(x in m for x in ['"রোমান্টিক" to', '"হাসিখুশি" to', '"মন খারাপ" to', '"অভিমানী" to', '"রাগী" to', '"ফিসফিসে ভূত" to', '"গার্লফ্রেন্ড" to', '"বন্ধু" to']),
    "Existing mood preference remains user-controlled": 'p.getString("mood", "রোমান্টিক")' in m and 'p.getString("mood", "স্বাভাবিক")' in m,
    "Chat receives joyful baseline": "ALO BUILD49 JOYFUL PERSONALITY" in m,
    "Live Voice receives joyful baseline": "ALO BUILD49 JOYFUL BASELINE" in m,
    "Live mood expression remains additive": "baseInstruction + cheerfulPersonality + ghostDirection + girlfriendDirection + moodVoiceDirection" in m,
    "Live Voice preserved": "private fun liveConversationView()" in m and "toggleGLive()" in m,
    "Live Office preserved": "LiveOffice3DView(this" in m,
    "Screen intelligence preserved": "latestScreenFrameBase64: String?" in m and "screenShareActive: Boolean" in m,
    "Accessibility app control preserved": "AccessibilityService" in m and "screen_text" in m,
    "Maps and WhatsApp handlers retained": all(x in m for x in ["openMaps", "sendWhatsAppAfterApproval"]),
    "YouTube and Creator handoff retained": "playYouTubeResult(title: String)" in m and "continueYouTubeUpload(uri)" in m,
    "History and Settings navigation retained": all(x in m for x in ['item("🕘","হিস্ট্রি","history")', 'item("⚙️","সেটিংস","settings")']),
    "Build47 premium sections retained": "দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা" in m and "তোমার ALO অভিজ্ঞতা" in m,
    "Package identity unchanged": 'applicationId = "com.alo.app"' in g,
    "Build49 version metadata": "versionCode = 60" in g and 'versionName = "49.0-Joyful-Personality-Universal-Agent"' in g,
    "No destructive preference wipe": "p.edit().clear()" not in m,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build49 verification failed: " + ", ".join(failed))
print(f"Build49 verification passed: {len(checks)} checks")
