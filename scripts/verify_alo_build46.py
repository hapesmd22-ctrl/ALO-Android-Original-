from pathlib import Path
m=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
"premium multi-stop glass cards":"cornerRadius = dp(24).toFloat()" in m and "mixColor(AC, Color.WHITE, 0.13f)" in m,
"shared page accent":"mixColor(AC, 0xFFB6A0FF.toInt(), .28f)" in m,
"premium nav selected state":"translationZ=dp(2).toFloat()" in m and "mixColor(AC, Color.WHITE, .58f)" in m,
"chat header and composer":"mixColor(CARD, AC, .16f)" in m and "mixColor(CARD, AC, .22f)" in m,
"existing 3D live orb":"heroOrb(), LinearLayout.LayoutParams(-1, dp(220))" in m,
"live immersive title":"IMMERSIVE MODE" in m,
"history premium hero":"YOUR CONVERSATION ARCHIVE" in m,
"settings premium hero":"ALO PREMIUM CONTROL CENTER" in m,
"premium settings cards":"cornerRadius=dp(25).toFloat()" in m,
"existing sound effect":"private fun playUiClick()" in m and "ToneGenerator.TONE_PROP_ACK" in m,
"all five navigation destinations":all(x in m for x in ['item("🏠","হোম","home")','item("💬","চ্যাট","chat")','item("◉","লাইভ","live",true)','item("🕘","হিস্ট্রি","history")','item("⚙️","সেটিংস","settings")']),
"existing Live Office":"LiveOffice3DView(this" in m,
"Build45 screen intelligence":"latestScreenFrameBase64: String?" in m and "screenShareActive: Boolean" in m,
"YouTube playback preserved":"fun playYouTubeResult(title: String)" in m,
"WhatsApp send path preserved":"private fun sendWhatsAppAfterApproval(number: String, message: String)" in m,
"package unchanged":'applicationId = "com.alo.app"' in g,
"version 57":"versionCode = 57" in g and 'versionName = "46.0-Premium-Experience"' in g,
"no preference wipe":"p.edit().clear()" not in m,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
if not all(checks.values()): raise SystemExit("Build46 verifier failed")
print(f"Build46 verification passed: {len(checks)} checks")
