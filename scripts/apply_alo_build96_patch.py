from pathlib import Path

def once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build96 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

main_path = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle_path = Path("app/build.gradle.kts")
main = main_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

handler = r'''
    // Build96: deterministic, permission-aware local phone commands.
    // Only low-risk actions execute directly; calls/messages/payments/deletions are never auto-submitted.
    private fun handleLocalPhoneCommand(command: String): Boolean {
        val raw = command.trim()
        val text = raw.lowercase(Locale.ROOT).replace(Regex("\\s+"), " ")
        if (text.isBlank()) return false

        fun announce(message: String) { agentSay(message) }

        if (text in setOf("হোম", "হোম স্ক্রিন", "হোমস্ক্রিন", "home", "go home", "হোমে যাও", "হোম স্ক্রিনে যাও")) {
            val ok = AloAccess.goHome(this)
            announce(if (ok) "ফোনের Home Screen-এ যাওয়ার নির্দেশ দিয়েছি।" else "Home Screen খোলা যায়নি; Accessibility অনুমতি চালু আছে কি না দেখো।")
            return true
        }
        if (text in setOf("ব্যাক", "পেছনে যাও", "back", "go back")) {
            val ok = AloAccess.global(AccessibilityService.GLOBAL_ACTION_BACK)
            announce(if (ok) "Back নির্দেশ পাঠিয়েছি।" else "Back নির্দেশ কার্যকর করা যায়নি; Accessibility অনুমতি পরীক্ষা করো।")
            return true
        }
        if (text in setOf("রিসেন্ট", "রিসেন্ট অ্যাপ", "সাম্প্রতিক অ্যাপ", "recent apps", "show recent apps")) {
            val ok = AloAccess.global(AccessibilityService.GLOBAL_ACTION_RECENTS)
            announce(if (ok) "Recent Apps খুলেছি।" else "Recent Apps খোলা যায়নি; Accessibility অনুমতি পরীক্ষা করো।")
            return true
        }
        if (text in setOf("ওয়াইফাই সেটিংস", "ওয়াই ফাই সেটিংস", "wifi settings", "ওয়াইফাই সেটিংস খোলো", "ওয়াইফাই খুলে দাও")) {
            startActivity(Intent(Settings.ACTION_WIFI_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            announce("Wi-Fi সেটিংস খুলেছি। সংযোগ চালু বা বন্ধ করতে Android-এর সেটিংস থেকে নির্বাচন করো।")
            return true
        }
        if (text in setOf("ব্লুটুথ সেটিংস", "ব্লুটুথ খোলো", "bluetooth settings", "ব্লুটুথ খুলে দাও")) {
            startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            announce("Bluetooth সেটিংস খুলেছি।")
            return true
        }
        if (text in setOf("ডিসপ্লে সেটিংস", "ব্রাইটনেস সেটিংস", "স্ক্রিনের আলো সেটিংস", "brightness settings")) {
            startActivity(Intent(Settings.ACTION_DISPLAY_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            announce("Display সেটিংস খুলেছি। এখান থেকে স্ক্রিনের উজ্জ্বলতা বদলাতে পারো।")
            return true
        }
        if (text in setOf("ভলিউম বাড়াও", "শব্দ বাড়াও", "সাউন্ড বাড়াও", "volume up")) {
            val audio = getSystemService(Context.AUDIO_SERVICE) as android.media.AudioManager
            audio.adjustStreamVolume(android.media.AudioManager.STREAM_MUSIC, android.media.AudioManager.ADJUST_RAISE, android.media.AudioManager.FLAG_SHOW_UI)
            announce("মিডিয়া ভলিউম এক ধাপ বাড়িয়েছি।")
            return true
        }
        if (text in setOf("ভলিউম কমাও", "শব্দ কমাও", "সাউন্ড কমাও", "volume down")) {
            val audio = getSystemService(Context.AUDIO_SERVICE) as android.media.AudioManager
            audio.adjustStreamVolume(android.media.AudioManager.STREAM_MUSIC, android.media.AudioManager.ADJUST_LOWER, android.media.AudioManager.FLAG_SHOW_UI)
            announce("মিডিয়া ভলিউম এক ধাপ কমিয়েছি।")
            return true
        }
        if (text in setOf("মিউট", "শব্দ বন্ধ", "মিডিয়া মিউট", "mute media")) {
            val audio = getSystemService(Context.AUDIO_SERVICE) as android.media.AudioManager
            audio.adjustStreamVolume(android.media.AudioManager.STREAM_MUSIC, android.media.AudioManager.ADJUST_MUTE, android.media.AudioManager.FLAG_SHOW_UI)
            announce("মিডিয়া শব্দ বন্ধ করেছি।")
            return true
        }
        if (text in setOf("আনমিউট", "শব্দ চালু", "মিডিয়া আনমিউট", "unmute media")) {
            val audio = getSystemService(Context.AUDIO_SERVICE) as android.media.AudioManager
            audio.adjustStreamVolume(android.media.AudioManager.STREAM_MUSIC, android.media.AudioManager.ADJUST_UNMUTE, android.media.AudioManager.FLAG_SHOW_UI)
            announce("মিডিয়া শব্দ চালু করেছি।")
            return true
        }
        if (text in setOf("টর্চ চালু", "ফ্ল্যাশলাইট চালু", "লাইট চালু", "flashlight on", "torch on") ||
            text in setOf("টর্চ বন্ধ", "ফ্ল্যাশলাইট বন্ধ", "লাইট বন্ধ", "flashlight off", "torch off")) {
            val enabled = text in setOf("টর্চ চালু", "ফ্ল্যাশলাইট চালু", "লাইট চালু", "flashlight on", "torch on")
            if (checkSelfPermission(Manifest.permission.CAMERA) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                requestPermissions(arrayOf(Manifest.permission.CAMERA), 46)
                announce("Flashlight নিয়ন্ত্রণের জন্য Camera অনুমতি দরকার। অনুমতি দিয়ে আবার নির্দেশ দাও।")
            } else {
                thread {
                    val result = AloAccess.setTorchAndVerify(applicationContext, enabled)
                    announce(when (result) {
                        true -> if (enabled) "ফোনের Flashlight চালু হয়েছে।" else "ফোনের Flashlight বন্ধ হয়েছে।"
                        false -> "Flashlight-এর অবস্থা যাচাই করে নির্দেশ কার্যকর হয়নি বলে দেখা গেছে।"
                        else -> "Android নির্দেশ গ্রহণ করেছে, তবে Flashlight-এর অবস্থা নিশ্চিত করা যায়নি।"
                    })
                }
            }
            return true
        }

        val openMatch = Regex("^(?:অ্যাপ )?(.+?) (?:অ্যাপ )?(?:খোলো|খুলে দাও|চালু করো)$").find(raw)
            ?: Regex("^(?:open|launch) (.+)$", RegexOption.IGNORE_CASE).find(raw)
        if (openMatch != null) {
            val appName = openMatch.groupValues[1].trim()
            val pkg = AloAccess.resolveAppPackage(this, appName)
            if (pkg == null) announce("$appName নামে ইনস্টল করা অ্যাপ খুঁজে পাইনি।")
            else {
                val launched = AloAccess.launchPackage(this, pkg)
                announce(if (launched) "$appName খোলার নির্দেশ দিয়েছি।" else "$appName খোলা যায়নি।")
            }
            return true
        }

        val dialMatch = Regex("^(?:নম্বর )?([+0-9০-৯][+0-9০-৯ -]{5,}) (?:ডায়াল করো|কলের জন্য খোলো|ডায়ালার খোলো)$").find(raw)
        if (dialMatch != null) {
            val number = num(dialMatch.groupValues[1]).filter { it.isDigit() || it == '+' }
            if (number.length < 6) announce("নম্বরটি সঠিক মনে হচ্ছে না।")
            else {
                startActivity(Intent(Intent.ACTION_DIAL, Uri.parse("tel:$number")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                announce("নম্বরটি ডায়ালারে বসিয়েছি। কল করতে হলে নিজে Call বোতাম চাপো।")
            }
            return true
        }
        return false
    }

'''

anchor = "    private fun send(text: String) {\n        val raw = AloInputNormalizer.normalize(text)\n        val attach = pendingAttachment"
main = once(main, anchor,
    "    private fun send(text: String) {\n        val raw = AloInputNormalizer.normalize(text)\n        if (pendingAttachment == null && handleLocalPhoneCommand(raw)) { input?.setText(\"\"); return }\n        val attach = pendingAttachment",
    "route direct voice and chat phone commands")
main = once(main, "    private fun send(text: String) {", handler + "    private fun send(text: String) {", "insert local phone command handler")

gradle = once(gradle, "versionCode = 106", "versionCode = 107", "versionCode")
gradle = once(gradle, 'versionName = "95.0-Mood-Personality-Live-Voice"', 'versionName = "96.0-Voice-Device-Control"', "versionName")
main_path.write_text(main, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("Build96 local phone voice command routing and version metadata applied.")
