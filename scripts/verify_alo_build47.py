from pathlib import Path
m=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
"Build46 premium base retained":"ALO PREMIUM CONTROL CENTER" in m and "YOUR CONVERSATION ARCHIVE" in m and "IMMERSIVE MODE" in m,
"unified multi-stop glass cards":"mixColor(CARD, AC, .24f)" in m and "cornerRadius = dp(26).toFloat()" in m,
"premium gradient action buttons":"mixColor(c, Color.WHITE, .16f)" in m and "cornerRadius = dp(20).toFloat()" in m,
"Settings grouped into cohesive sections":"দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা" in m and "স্মৃতি, ডেটা ও অ্যাপ" in m and "group!!.addView(child, lp(7))" in m,
"Settings account/API/permission/voice groups":all(x in m for x in ["অ্যাকাউন্ট ও নিরাপত্তা","API ও ডেভেলপার কী","ফোন পারমিশন ও All-Agent","ভয়েস ও ব্যক্তিত্ব"]),
"Home action and mood sections grouped":"⚡ দ্রুত অ্যাকশন" in m and "✧ আলোর মুড বেছে নাও" in m and "তোমার ALO অভিজ্ঞতা" in m,
"Home 3D orb retained":"heroOrb()" in m,
"Live Office retained":"LiveOffice3DView(this" in m,
"Chat input and send retained":"send(input?.text.toString())" in m and "lookScreen(input?.text.toString())" in m,
"Live voice controls retained":"private fun liveConversationView()" in m and "toggleGLive()" in m,
"History restore and delete retained":"chat_start" in m and "সব কথোপকথন মুছবে?" in m,
"Build45 screen intelligence retained":"latestScreenFrameBase64: String?" in m and "screenShareActive: Boolean" in m,
"YouTube and WhatsApp retained":"fun playYouTubeResult(title: String)" in m and "private fun sendWhatsAppAfterApproval(number: String, message: String)" in m,
"existing sound toggle and click sound retained":'p.getBoolean("sfx", true)' in m and "private fun playUiClick()" in m,
"package identity unchanged":'applicationId = "com.alo.app"' in g,
"Build47 version metadata":'versionCode = 58' in g and 'versionName = "47.0-Cohesive-Premium-Experience"' in g,
"no destructive preference wipe":"p.edit().clear()" not in m,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
if not all(checks.values()): raise SystemExit("Build47 verification failed")
print(f"Build47 verification passed: {len(checks)} checks")

# Re-run CI after correcting app module paths.
