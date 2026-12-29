from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build45 {label} anchor mismatch: {count}")
    s = s.replace(old, new, 1)

replace_once('''        var onAction: ((String) -> Unit)? = null
        var onText: ((String, String) -> Unit)? = null''', '''        var onAction: ((String) -> Unit)? = null
        @Volatile var screenShareActive: Boolean = false
        @Volatile var latestScreenFrameBase64: String? = null
        @Volatile var latestScreenFrameAt: Long = 0L
        fun latestScreenFrame(maxAgeMs: Long = 2500L): String? {
            if (!screenShareActive) return null
            val age = System.currentTimeMillis() - latestScreenFrameAt
            if (age < 0L || age > maxAgeMs) return null
            return latestScreenFrameBase64
        }
        var onText: ((String, String) -> Unit)? = null''', "screen frame state")

replace_once('''            val dm = resources.displayMetrics
            val w = dm.widthPixels / 2; val hh = dm.heightPixels / 2
            val rd = ImageReader.newInstance(w, hh, PixelFormat.RGBA_8888, 2)''', '''            val dm = resources.displayMetrics
            val scale = minOf(0.72f, 960f / dm.widthPixels.coerceAtLeast(1))
            val w = (dm.widthPixels * scale).toInt().coerceAtLeast(480)
            val hh = (dm.heightPixels * (w.toFloat() / dm.widthPixels.coerceAtLeast(1))).toInt().coerceAtLeast(800)
            val rd = ImageReader.newInstance(w, hh, PixelFormat.RGBA_8888, 3)''', "screen capture resolution")
replace_once('''            sharing = true
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)''', '''            sharing = true
            screenShareActive = true
            latestScreenFrameBase64 = null
            latestScreenFrameAt = 0L
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)''', "screen share activation")
replace_once('''            val out = ByteArrayOutputStream(); bmp.compress(Bitmap.CompressFormat.JPEG, 55, out)
            send("{\\\"realtimeInput\\\":{\\\"video\\\":{\\\"mimeType\\\":\\\"image/jpeg\\\",\\\"data\\\":\\\"" + Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP) + "\\\"}}}")''', '''            val out = ByteArrayOutputStream(); bmp.compress(Bitmap.CompressFormat.JPEG, 68, out)
            val jpeg = out.toByteArray()
            val encoded = Base64.encodeToString(jpeg, Base64.NO_WRAP)
            latestScreenFrameBase64 = encoded
            latestScreenFrameAt = System.currentTimeMillis()
            send("{\\\"realtimeInput\\\":{\\\"video\\\":{\\\"mimeType\\\":\\\"image/jpeg\\\",\\\"data\\\":\\\"" + encoded + "\\\"}}}")''', "frame encode and retain")
replace_once('''        sharing = false
        val oldDisplay = vd''', '''        sharing = false
        screenShareActive = false
        latestScreenFrameBase64 = null
        latestScreenFrameAt = 0L
        val oldDisplay = vd''', "clear screen frame on stop")

replace_once('''                    val before = AloAccess.dump()
                    if (before.startsWith("Accessibility সার্ভিস চালু নেই")''', '''                    val before = AloAccess.dump()
                    val frameBeforeAt = LiveService.latestScreenFrameAt
                    if (before.startsWith("Accessibility সার্ভিস চালু নেই")''', "task pre-action frame marker")
replace_once('''                        "বর্তমান স্ক্রিন:\\n" + before + "\\n\\n" +
                        "পরের মাত্র একটি পদক্ষেপ দাও: ACTION|সংক্ষিপ্ত বর্ণনা\\n" +''', '''                        "বর্তমান Accessibility/UI তথ্য:\\n" + before + "\\n" +
                        "যদি সংযুক্ত ছবিটি থাকে, সেটিই বর্তমান স্ক্রিনের প্রধান দৃশ্যমান প্রমাণ; বাটনের অবস্থান, আইকন, ডায়ালগ, স্ক্রলযোগ্য অংশ এবং দৃশ্যমান অবস্থা ছবিতে দেখে নির্ধারণ করো। Accessibility bounds ও resource id সহায়ক তথ্য, ছবির সঙ্গে না মিললে পুরোনো/অদৃশ্য UI ধরে ক্লিক করবে না। স্ক্রিনশট না থাকলে স্থানাঙ্কভিত্তিক TAP দেবে না; দৃশ্যমান Accessibility label ব্যবহার করো অথবা ASK করবে।\\n\\n" +
                        "পরের মাত্র একটি পদক্ষেপ দাও: ACTION|সংক্ষিপ্ত বর্ণনা\\n" +''', "visual-first task prompt")
replace_once('''                    val r = ask(sysA, listOf(Msg("user", "পরের পদক্ষেপ কী?", 0L))).trim().lines().first { it.isNotBlank() }''', '''                    val screenshot = LiveService.latestScreenFrame(3000L)
                    val hasGeminiVision = screenshot != null && AloSecretStore.get(this@MainActivity, p, "key").isNotBlank()
                    val visualMode = if (hasGeminiVision) "এই অনুরোধের সঙ্গে বর্তমান স্ক্রিনশট সংযুক্ত আছে; ছবির বর্তমান অবস্থা দেখে একটিমাত্র নিরাপদ পরবর্তী পদক্ষেপ বেছে নাও।" else if (LiveService.screenShareActive) "স্ক্রিন শেয়ার চলছে, কিন্তু নতুন/ব্যবহারযোগ্য স্ক্রিনশট বা Gemini Vision key নেই; Accessibility text-এর বাইরে দৃশ্যমান অবস্থা অনুমান করবে না।" else "স্ক্রিন শেয়ার সক্রিয় নয়; Accessibility text-ই একমাত্র বর্তমান UI প্রমাণ। ছবির অবস্থান বা অদেখা আইকন অনুমান করবে না।"
                    val r = ask(sysA + "\\n\\nভিজ্যুয়াল অবস্থা: " + visualMode,
                        listOf(Msg("user", "পরের পদক্ষেপ কী? " + visualMode, 0L)),
                        if (hasGeminiVision) "image/jpeg" else null,
                        if (hasGeminiVision) screenshot else null).trim().lines().first { it.isNotBlank() }''', "attach current screenshot to task reasoning")
replace_once('''                    if (cmd != "DONE" && cmd != "ASK") {
                        val latest = AloAccess.dump()
                        if (latest.isBlank()) log.add("সর্বশেষ স্ক্রিন পড়া যায়নি")
                    }''', '''                    if (cmd != "DONE" && cmd != "ASK") {
                        val latest = AloAccess.dump()
                        if (latest.isBlank()) log.add("সর্বশেষ স্ক্রিন পড়া যায়নি")
                        if (LiveService.screenShareActive) {
                            val frameDeadline = SystemClock.uptimeMillis() + 2800L
                            while (agentOn && SystemClock.uptimeMillis() < frameDeadline && LiveService.latestScreenFrameAt <= frameBeforeAt) {
                                Thread.sleep(120L)
                            }
                            if (LiveService.latestScreenFrameAt <= frameBeforeAt) {
                                log.add("অ্যাকশনের পর নতুন স্ক্রিনশট পাওয়া যায়নি; পরবর্তী ক্লিক/টাইপ বন্ধ রাখা হয়েছে")
                                agentOn = false
                                agentSay("⚠️ কাজের পর নতুন স্ক্রিনশট আসেনি। তাই পরের ধাপে এগোইনি; স্ক্রিন শেয়ার বা সংযোগ পরীক্ষা করো।")
                            } else {
                                log.add("অ্যাকশনের পর নতুন স্ক্রিনশট পাওয়া গেছে; পরবর্তী সিদ্ধান্তে সেটি ব্যবহার হবে")
                            }
                        }
                    }''', "post-action fresh screenshot gate")
replace_once('''স্ক্রিন শেয়ার অনুমতি না থাকলে সেটি চালু করতে বলো; অনুমতি ছাড়া স্ক্রিন দেখা বা গোপনে কাজ করার দাবি করবে না। প্রতিটি ধাপের পর ফল যাচাই করো, অজানা অবস্থায় থেমে জিজ্ঞেস করো। ''', '''স্ক্রিন শেয়ার অনুমতি না থাকলে সেটি চালু করতে বলো; অনুমতি ছাড়া স্ক্রিন দেখা বা গোপনে কাজ করার দাবি করবে না। স্ক্রিন শেয়ার চালু থাকলে সর্বশেষ স্ক্রিনশটকে প্রধান দৃশ্যমান প্রমাণ ধরো; Accessibility text ও bounds দিয়ে বাটন/ফিল্ডের পরিচয় মিলিয়ে নাও। ক্লিক, টাইপ বা স্ক্রলের পর নতুন স্ক্রিনশট না এলে পরের পদক্ষেপ নিও না। স্ক্রিনশট ও UI তথ্য না মিললে অনুমান না করে থামো। প্রতিটি ধাপের পর ফল যাচাই করো, অজানা অবস্থায় থেমে জিজ্ঞেস করো। ''', "Live Voice visual policy")

p.write_text(s, encoding="utf-8")
g = Path("app/build.gradle.kts")
gradle = g.read_text(encoding="utf-8")
if gradle.count("versionCode = 55") != 1 or gradle.count('versionName = "44.0-Verified-YouTube-WhatsApp"') != 1:
    raise SystemExit("Build45 expected Build44 Gradle metadata")
gradle = gradle.replace("versionCode = 55", "versionCode = 56", 1)
gradle = gradle.replace('versionName = "44.0-Verified-YouTube-WhatsApp"', 'versionName = "45.0-Visual-Screen-Intelligence"', 1)
g.write_text(gradle, encoding="utf-8")
print("Build45 visual screen intelligence patch applied")
