from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build47 premium UI retained": "দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা" in m and "তোমার ALO অভিজ্ঞতা" in m,
    "Build47 Settings groups retained": all(x in m for x in ["অ্যাকাউন্ট ও নিরাপত্তা", "API ও ডেভেলপার কী", "ভয়েস ও ব্যক্তিত্ব"]),
    "Groq model catalog cache is bounded": "groqModelCacheAt" in m and "modelCatalogCacheTtlMs" in m and "groqModelCacheValue?.let { return it }" in m,
    "Gemini model catalog cache is bounded": "geminiModelCacheAt" in m and "geminiModelCacheValue?.let { return it }" in m,
    "API key changes invalidate model cache": "groqModelCacheKey == keyId" in m and "geminiModelCacheKey == keyId" in m,
    "Failed model discovery is not cached": "if (resolved != null)" in m and "return GEMINI" in m,
    "HTTP POST always disconnects": "finally { c.disconnect() }" in m,
    "Groq catalog connection is released": "finally { connection?.disconnect() }" in m,
    "Gemini catalog connection is released": m.count("finally { connection?.disconnect() }") >= 2,
    "Starfield animation respects power saver": "val powerSave = (context.getSystemService(Context.POWER_SERVICE) as? PowerManager)?.isPowerSaveMode == true" in m,
    "Glass orb animation respects Android animator setting": "val animatorsEnabled = if (Build.VERSION.SDK_INT >= 26) ValueAnimator.areAnimatorsEnabled() else scale > 0f" in m,
    "Fallback avatar animation starts only while attached": "override fun onAttachedToWindow()" in m and "motion.start()" in m,
    "Fallback avatar animation stops when detached": "override fun onDetachedFromWindow() { motion.cancel(); super.onDetachedFromWindow() }" in m,
    "Live Voice preserved": "private fun liveConversationView()" in m and "toggleGLive()" in m,
    "Live Office preserved": "LiveOffice3DView(this" in m,
    "Screen intelligence preserved": "latestScreenFrameBase64: String?" in m and "screenShareActive: Boolean" in m,
    "YouTube playback preserved": "fun playYouTubeResult(title: String)" in m,
    "WhatsApp approval flow preserved": "private fun sendWhatsAppAfterApproval(number: String, message: String)" in m,
    "Creator upload handoff preserved": "continueYouTubeUpload(uri)" in m and "runCreatorAgent()" in m,
    "History and settings navigation preserved": all(x in m for x in ['item("🕘","হিস্ট্রি","history")', 'item("⚙️","সেটিংস","settings")']),
    "Package identity unchanged": 'applicationId = "com.alo.app"' in g,
    "Build48 version metadata": "versionCode = 59" in g and 'versionName = "48.0-Performance-Reliability"' in g,
    "No destructive preference wipe": "p.edit().clear()" not in m,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build48 verification failed: " + ", ".join(failed))
print(f"Build48 verification passed: {len(checks)} checks")

# Build48 regression gate: preserve Build47 behavior while validating performance safeguards.
