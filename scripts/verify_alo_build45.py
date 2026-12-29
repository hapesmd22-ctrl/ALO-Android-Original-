from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Screen Share active state is tracked": "screenShareActive: Boolean" in m,
    "Only latest screen frame is retained": "latestScreenFrameBase64: String?" in m and "latestScreenFrameAt: Long" in m,
    "Frame freshness is bounded": "fun latestScreenFrame(maxAgeMs: Long = 2500L)" in m,
    "Screen capture resolution is improved": "minOf(0.72f, 960f / dm.widthPixels" in m,
    "Screen frame uses readable JPEG quality": "Bitmap.CompressFormat.JPEG, 68" in m,
    "Frame is retained for visual reasoning": "latestScreenFrameBase64 = encoded" in m,
    "Frame cache is cleared when sharing stops": "latestScreenFrameBase64 = null" in m and "screenShareActive = false" in m,
    "Task agent captures pre-action frame timestamp": "val frameBeforeAt = LiveService.latestScreenFrameAt" in m,
    "Task reasoning attaches screenshot to Gemini Vision": 'if (hasGeminiVision) "image/jpeg" else null' in m and "if (hasGeminiVision) screenshot else null" in m,
    "Task reasoning treats screenshot as primary evidence": "সেটিই বর্তমান স্ক্রিনের প্রধান দৃশ্যমান প্রমাণ" in m,
    "No screenshot means no coordinate guessing": "স্ক্রিনশট না থাকলে স্থানাঙ্কভিত্তিক TAP দেবে না" in m,
    "Post-action fresh screenshot gate exists": "অ্যাকশনের পর নতুন স্ক্রিনশট পাওয়া যায়নি" in m,
    "Agent halts if fresh screenshot is missing": "পরের ধাপে এগোইনি" in m,
    "Live Voice visual-first policy is present": "সর্বশেষ স্ক্রিনশটকে প্রধান দৃশ্যমান প্রমাণ ধরো" in m,
    "Build44 YouTube playback remains": "fun playYouTubeResult(title: String)" in m,
    "Build44 WhatsApp central send remains": "private fun sendWhatsAppAfterApproval(number: String, message: String)" in m,
    "Build42 upload handoff remains": "continueYouTubeUpload(uri)" in m and "runCreatorAgent()" in m,
    "Accessibility service remains": "class AloAccess : AccessibilityService()" in m,
    "Package identity remains": 'applicationId = "com.alo.app"' in g,
    "Build45 version metadata": "versionCode = 56" in g and 'versionName = "45.0-Visual-Screen-Intelligence"' in g,
    "No destructive preference reset": "p.edit().clear()" not in m,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build45 verification failed: " + ", ".join(failed))
print(f"Build45 verification passed: {len(checks)} checks")
