from pathlib import Path
import re

def once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build97 {label}: expected one anchor, found {count}")
    return text.replace(old, new, 1)

main_path = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle_path = Path("app/build.gradle.kts")
xml_path = Path("app/src/main/res/xml/accessibility_config.xml")
main = main_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")
xml = xml_path.read_text(encoding="utf-8")

start = main.find("private fun handleLocalPhoneCommand(command: String): Boolean")
end = main.find("private fun send(text: String)", start)
if start < 0 or end < 0:
    raise SystemExit("Build97 could not locate the Build96 local command router")
router = main[start:end]
multi_anchor = "        fun announce(message: String) { agentSay(message) }\n\n"
multi_code = r"""        val commandParts = raw.split(
            Regex("\\s+(?:এবং|তারপর|এরপর|and then|then)\\s+", RegexOption.IGNORE_CASE)
        ).map { it.trim() }.filter { it.isNotEmpty() }
        if (commandParts.size > 1) {
            val outcomes = commandParts.map { handleLocalPhoneCommand(it) }
            announce(if (outcomes.all { it }) "একাধিক কমান্ড সম্পন্ন করেছি।" else "কিছু নির্দেশ বুঝতে পারিনি; সেগুলো আলাদা করে বলো।")
            return true
        }

"""
if multi_anchor in router and "val commandParts = raw.split" not in router:
    router = once(router, multi_anchor, multi_anchor + multi_code, "multi-command interpretation")
if "captureScreenshot(applicationContext)" not in router:
    additions = r'''
        if (text in setOf("স্ক্রিনশট", "স্ক্রিনশট নাও", "স্ক্রিনশট তোলো", "screenshot", "take screenshot", "capture screen")) {
            val service = AloAccess.inst
            if (service == null) {
                announce("স্ক্রিনশট নিতে ALO-এর Accessibility অনুমতি চালু থাকতে হবে।")
            } else {
                service.captureScreenshot(applicationContext) { ok, message -> announce(message) }
            }
            return true
        }
        if (text in setOf("নোটিফিকেশন বার নামাও", "নোটিফিকেশন নামাও", "শাটার নামাও", "কুইক সেটিংস নামাও", "নোটিফিকেশন খোলো", "notification shade down", "open notifications", "open notification shade")) {
            val ok = AloAccess.global(AccessibilityService.GLOBAL_ACTION_NOTIFICATIONS)
            announce(if (ok) "নোটিফিকেশন শাটার নামানোর নির্দেশ পাঠিয়েছি।" else "নোটিফিকেশন শাটার খোলা যায়নি। ALO-এর Accessibility অনুমতি পরীক্ষা করো।")
            return true
        }
        if (text in setOf("নোটিফিকেশন বার তোলো", "নোটিফিকেশন বন্ধ করো", "শাটার তোলো", "শাটার বন্ধ করো", "কুইক সেটিংস বন্ধ করো", "close notification shade", "dismiss notifications", "close notifications")) {
            val ok = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                AloAccess.global(AccessibilityService.GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE)
            } else {
                AloAccess.global(AccessibilityService.GLOBAL_ACTION_BACK)
            }
            announce(if (ok) "নোটিফিকেশন শাটার বন্ধ করার নির্দেশ পাঠিয়েছি।" else "শাটার বন্ধ করা যায়নি।")
            return true
        }
'''
    idx = router.rfind("        return false")
    if idx < 0:
        raise SystemExit("Build97 could not find the local command router exit")
    router = router[:idx] + additions + router[idx:]
    main = main[:start] + router + main[end:]

method = r'''
    // Build97: capture the current display through Android's user-enabled
    // Accessibility screenshot API and save it to the Pictures/ALO collection.
    fun captureScreenshot(context: Context, onComplete: (Boolean, String) -> Unit) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) {
            onComplete(false, "এই Android সংস্করণে সরাসরি Accessibility স্ক্রিনশট সমর্থিত নয়।")
            return
        }
        val executor = Executors.newSingleThreadExecutor()
        try {
            takeScreenshot(android.view.Display.DEFAULT_DISPLAY, executor,
                object : AccessibilityService.TakeScreenshotCallback {
                    override fun onSuccess(screenshot: AccessibilityService.ScreenshotResult) {
                        var bitmap: Bitmap? = null
                        var savedUri: Uri? = null
                        try {
                            bitmap = Bitmap.wrapHardwareBuffer(
                                screenshot.hardwareBuffer, screenshot.colorSpace
                            )?.copy(Bitmap.Config.ARGB_8888, false)
                            screenshot.hardwareBuffer.close()
                            val image = bitmap ?: throw IllegalStateException("স্ক্রিনশট ডেটা পড়া যায়নি")
                            val stamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(Date())
                            val values = ContentValues().apply {
                                put(MediaStore.Images.Media.DISPLAY_NAME, "ALO_Screenshot_$stamp.jpg")
                                put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg")
                                put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/ALO")
                                put(MediaStore.Images.Media.IS_PENDING, 1)
                            }
                            val resolver = context.contentResolver
                            savedUri = resolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                                ?: throw IllegalStateException("Gallery-তে ফাইল তৈরি করা যায়নি")
                            val compressed = resolver.openOutputStream(savedUri!!)?.use {
                                image.compress(Bitmap.CompressFormat.JPEG, 94, it)
                            } ?: false
                            if (!compressed) throw IllegalStateException("স্ক্রিনশট সংরক্ষণ করা যায়নি")
                            val ready = ContentValues().apply { put(MediaStore.Images.Media.IS_PENDING, 0) }
                            resolver.update(savedUri!!, ready, null, null)
                            onComplete(true, "স্ক্রিনশট নেওয়া হয়েছে এবং Gallery-এর Pictures/ALO ফোল্ডারে সংরক্ষণ করেছি।")
                        } catch (e: Exception) {
                            try { savedUri?.let { context.contentResolver.delete(it, null, null) } } catch (_: Exception) {}
                            onComplete(false, "স্ক্রিনশট সংরক্ষণ করা যায়নি: " + (e.message ?: "অজানা সমস্যা"))
                        } finally {
                            try { bitmap?.recycle() } catch (_: Exception) {}
                            executor.shutdown()
                        }
                    }
                    override fun onFailure(errorCode: Int) {
                        executor.shutdown()
                        onComplete(false, "Android স্ক্রিনশট নিতে দেয়নি। Accessibility-এর স্ক্রিনশট সুবিধা সক্রিয় আছে কি না পরীক্ষা করো।")
                    }
                }
            )
        } catch (e: Exception) {
            executor.shutdown()
            onComplete(false, "স্ক্রিনশট নেওয়া যায়নি: " + (e.message ?: "অনুমতি বা সিস্টেম সীমাবদ্ধতা"))
        }
    }

'''
main = once(main, "    override fun onServiceConnected() {", method + "    override fun onServiceConnected() {", "insert screenshot capture method")

if "android:canTakeScreenshot=\"true\"" not in xml:
    match = re.search(r"<accessibility-service\b[^>]*>", xml, re.S)
    if not match:
        raise SystemExit("Build97 accessibility_config.xml has no accessibility-service root element")
    tag = match.group(0)
    if tag.endswith("/>"):
        tag2 = tag[:-2] + '\n    android:canTakeScreenshot="true"\n/>'
    else:
        tag2 = tag[:-1] + '\n    android:canTakeScreenshot="true"\n>'
    xml = xml[:match.start()] + tag2 + xml[match.end():]

gradle = once(gradle, "versionCode = 107", "versionCode = 108", "versionCode")
gradle = once(gradle, 'versionName = "96.0-Voice-Device-Control"', 'versionName = "97.0-Advanced-Voice-Device-Intelligence"', "versionName")

main_path.write_text(main, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
xml_path.write_text(xml, encoding="utf-8")
print("Build97 screenshot capture, notification-shade commands and version metadata applied.")
