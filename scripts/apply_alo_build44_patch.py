from pathlib import Path

root = Path("app/src/main/java/com/alo/app")
p = root / "AloV6.kt"
s = p.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build44 {label} anchor mismatch: {count}")
    s = s.replace(old, new, 1)

# Search now verifies a results surface rather than merely finding the query in the search field.
start = s.index("        fun searchYouTube(context: Context, query: String): Boolean {")
end = s.index("        fun type(t: String): Boolean {", start)
new_search = r'''        private fun youtubeRoots(): List<AccessibilityNodeInfo> {
            val service = inst ?: return emptyList()
            return visibleRoots(service).filter { it.packageName?.toString() == "com.google.android.youtube" }
        }

        private fun youtubeResultsVisible(query: String): Boolean {
            val roots = youtubeRoots()
            if (roots.isEmpty()) return false
            var visibleTextCount = 0
            var queryOutsideInput = false
            var scrollableContent = false
            for (root in roots) walk(root) { node ->
                if (!node.isVisibleToUser || node.isPassword) return@walk false
                val text = node.text?.toString()?.trim().orEmpty()
                val desc = node.contentDescription?.toString()?.trim().orEmpty()
                val id = node.viewIdResourceName.orEmpty().lowercase(Locale.ROOT)
                if (text.isNotBlank() || desc.isNotBlank()) visibleTextCount++
                if (!node.isEditable && !id.contains("search") &&
                    (text.contains(query, true) || desc.contains(query, true))) queryOutsideInput = true
                if (node.isScrollable && node.childCount > 0) scrollableContent = true
                false
            }
            val inputFocused = roots.any { root ->
                try { root.findFocus(AccessibilityNodeInfo.FOCUS_INPUT) != null } catch (_: Exception) { false }
            }
            return !inputFocused && scrollableContent && visibleTextCount >= 5 && queryOutsideInput
        }

        /** Search through YouTube's visible UI and require evidence of a results surface. */
        fun searchYouTube(context: Context, query: String): Boolean {
            val q = query.trim()
            if (q.isEmpty() || inst == null) return false
            return try {
                val launch = context.packageManager.getLaunchIntentForPackage("com.google.android.youtube") ?: return false
                launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivity(launch)
                val appDeadline = SystemClock.uptimeMillis() + 10000L
                while (SystemClock.uptimeMillis() < appDeadline && !isPackageActive("com.google.android.youtube")) Thread.sleep(200L)
                if (!isPackageActive("com.google.android.youtube")) return false
                Thread.sleep(800L)

                var opened = click("Search", false) || click("অনুসন্ধান", false) || click("সার্চ", false)
                if (!opened) opened = click("search_edit_text", false) || click("search_bar", false)
                if (!opened) return false
                Thread.sleep(450L)

                var entered = type(q)
                if (!entered) {
                    val roots = youtubeRoots()
                    var field: AccessibilityNodeInfo? = null
                    for (root in roots) walk(root) { node ->
                        val id = node.viewIdResourceName.orEmpty().lowercase(Locale.ROOT)
                        val cls = node.className?.toString().orEmpty()
                        if (node.isVisibleToUser && node.isEnabled && !node.isPassword &&
                            (node.isEditable || cls.contains("EditText", true) || id.contains("search"))) {
                            field = node
                            true
                        } else false
                    }
                    val target = field
                    if (target != null) {
                        val args = Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, q) }
                        entered = try { target.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args) } catch (_: Exception) { false }
                    }
                }
                if (!entered) return false
                Thread.sleep(300L)

                var submitted = false
                for (root in youtubeRoots()) {
                    val input = try { root.findFocus(AccessibilityNodeInfo.FOCUS_INPUT) } catch (_: Exception) { null }
                    if (input != null && Build.VERSION.SDK_INT >= 30) {
                        submitted = try { input.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id) } catch (_: Exception) { false }
                    }
                    if (submitted) break
                }
                if (!submitted) submitted = click("Search", false) || click("সার্চ", false) || click("অনুসন্ধান", false)
                if (!submitted) return false

                val resultDeadline = SystemClock.uptimeMillis() + 12000L
                while (SystemClock.uptimeMillis() < resultDeadline) {
                    Thread.sleep(350L)
                    if (youtubeResultsVisible(q)) return true
                }
                false
            } catch (_: Exception) { false }
        }

        /** Open only a title explicitly selected by the user from visible YouTube results. */
        fun playYouTubeResult(title: String): Boolean {
            val chosen = title.trim()
            if (chosen.isEmpty() || !isPackageActive("com.google.android.youtube")) return false
            return try {
                val before = youtubeRoots().joinToString("\n") { root -> dumpRoot(root) }
                if (!click(chosen, false)) return false
                val deadline = SystemClock.uptimeMillis() + 10000L
                while (SystemClock.uptimeMillis() < deadline) {
                    Thread.sleep(350L)
                    if (!isPackageActive("com.google.android.youtube")) return false
                    val now = youtubeRoots().joinToString("\n") { root -> dumpRoot(root) }
                    val playerSurface = now.contains("Pause", true) || now.contains("Play", true) ||
                        now.contains("video player", true) || now.contains("player", true) ||
                        (now.isNotBlank() && now != before && !now.contains(chosen, true))
                    if (playerSurface) {
                        if (!now.contains("Pause", true) && now.contains("Play", true)) click("Play", false)
                        return true
                    }
                }
                false
            } catch (_: Exception) { false }
        }

        private fun dumpRoot(root: AccessibilityNodeInfo): String {
            val out = StringBuilder()
            walk(root) { node ->
                if (node.isVisibleToUser && !node.isPassword) {
                    val t = node.text?.toString()?.trim().orEmpty()
                    val d = node.contentDescription?.toString()?.trim().orEmpty()
                    if (t.isNotBlank()) out.append(t).append('\n')
                    if (d.isNotBlank()) out.append(d).append('\n')
                }
                false
            }
            return out.toString()
        }
'''
s = s[:start] + new_search + s[end:]

# Add a WhatsApp-only composer and send path, scoped to the active WhatsApp package.
needle = '''        fun composerText(): String? {
            val service = inst ?: return null
            val roots = visibleRoots(service)
            if (roots.isEmpty()) return null
            var value: String? = null
            for (root in roots) walk(root) { node ->
                val cls = node.className?.toString().orEmpty()
                val desc = node.contentDescription?.toString().orEmpty()
                val id = node.viewIdResourceName.orEmpty()
                val composer = node.isEditable || cls.contains("EditText", true) ||
                    desc.contains("message", true) || desc.contains("মেসেজ") ||
                    id.contains("entry", true) || id.contains("input", true) || id.contains("compose", true)
                if (composer && node.isVisibleToUser && node.isEnabled && !node.isPassword) {
                    value = node.text?.toString().orEmpty()
                    true
                } else false
            }
            return value
        }'''
addition = needle + r'''

        private fun whatsappRoots(): List<AccessibilityNodeInfo> =
            visibleRoots(inst ?: return emptyList()).filter {
                val pkg = it.packageName?.toString().orEmpty()
                pkg == "com.whatsapp" || pkg == "com.whatsapp.w4b"
            }

        /** Read only the message editor belonging to the active WhatsApp window. */
        fun whatsAppComposerText(): String? {
            val roots = whatsappRoots()
            if (roots.isEmpty()) return null
            var best: AccessibilityNodeInfo? = null
            var bestScore = Int.MIN_VALUE
            for (root in roots) walk(root) { node ->
                if (!node.isVisibleToUser || !node.isEnabled || node.isPassword) return@walk false
                val cls = node.className?.toString().orEmpty()
                val desc = node.contentDescription?.toString().orEmpty()
                val id = node.viewIdResourceName.orEmpty().lowercase(Locale.ROOT)
                val edit = node.isEditable || cls.contains("EditText", true)
                val semantic = id.contains("entry") || id.contains("compose") || id.contains("message") ||
                    desc.contains("message", true) || desc.contains("মেসেজ")
                if (!edit && !semantic) return@walk false
                val bounds = android.graphics.Rect()
                node.getBoundsInScreen(bounds)
                if (bounds.width() <= 0 || bounds.height() <= 0) return@walk false
                var score = 0
                if (node.isFocused) score += 100
                if (node.isEditable) score += 40
                if (cls.contains("EditText", true)) score += 20
                if (id.contains("entry") || id.contains("compose")) score += 40
                if (semantic) score += 15
                if (score > bestScore) { best = node; bestScore = score }
                false
            }
            return best?.text?.toString().orEmpty()
        }

        /** Set text only in a WhatsApp message composer, never in search or another app. */
        fun typeWhatsAppComposer(message: String): Boolean {
            if (message.isBlank()) return false
            val roots = whatsappRoots()
            if (roots.isEmpty()) return false
            var best: AccessibilityNodeInfo? = null
            var bestScore = Int.MIN_VALUE
            for (root in roots) walk(root) { node ->
                if (!node.isVisibleToUser || !node.isEnabled || node.isPassword) return@walk false
                val cls = node.className?.toString().orEmpty()
                val desc = node.contentDescription?.toString().orEmpty()
                val id = node.viewIdResourceName.orEmpty().lowercase(Locale.ROOT)
                val edit = node.isEditable || cls.contains("EditText", true)
                val composer = id.contains("entry") || id.contains("compose") || id.contains("message") ||
                    desc.contains("message", true) || desc.contains("মেসেজ")
                if (!edit && !composer) return@walk false
                val bounds = android.graphics.Rect()
                node.getBoundsInScreen(bounds)
                if (bounds.width() <= 0 || bounds.height() <= 0) return@walk false
                var score = 0
                if (node.isFocused) score += 100
                if (node.isEditable) score += 50
                if (cls.contains("EditText", true)) score += 25
                if (id.contains("entry") || id.contains("compose")) score += 50
                if (composer) score += 20
                if (score > bestScore) { best = node; bestScore = score }
                false
            }
            val target = best ?: return false
            try { target.performAction(AccessibilityNodeInfo.ACTION_FOCUS) } catch (_: Exception) {}
            val args = Bundle().apply {
                putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, message)
            }
            val set = try { target.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args) } catch (_: Exception) { false }
            if (!set) return false
            Thread.sleep(350L)
            return whatsAppComposerText()?.trim() == message.trim()
        }

        /** One single Send tap, restricted to WhatsApp's own visible window. */
        fun clickWhatsAppSendButton(): Boolean {
            for (root in whatsappRoots()) {
                var tapped = false
                walk(root) { node ->
                    if (!node.isVisibleToUser || !node.isEnabled || node.isPassword) return@walk false
                    val label = node.text?.toString()?.trim().orEmpty()
                    val desc = node.contentDescription?.toString()?.trim().orEmpty()
                    val id = node.viewIdResourceName?.substringAfterLast('/')?.lowercase(Locale.ROOT).orEmpty()
                    val hit = id.contains("send") ||
                        label.equals("Send", true) || desc.equals("Send", true) ||
                        label.equals("পাঠান", true) || desc.equals("পাঠান", true) ||
                        desc.equals("Send message", true) || desc.equals("Send", true)
                    if (!hit) return@walk false
                    var parent: AccessibilityNodeInfo? = node
                    while (parent != null) {
                        if (parent.isVisibleToUser && parent.isEnabled && parent.isClickable &&
                            parent.performAction(AccessibilityNodeInfo.ACTION_CLICK)) {
                            tapped = true
                            return@walk true
                        }
                        parent = parent.parent
                    }
                    val bounds = android.graphics.Rect()
                    node.getBoundsInScreen(bounds)
                    if (bounds.width() > 0 && bounds.height() > 0) tapped = tap(bounds.exactCenterX(), bounds.exactCenterY())
                    tapped
                }
                if (tapped) return true
            }
            return false
        }'''
replace_once(needle, addition, "WhatsApp scoped composer methods")

# Centralize all number-based WhatsApp sends behind one guarded routine.
method_anchor = '''    private fun sendOwnerWhatsAppAfterApproval(message: String) {
        if (AloAccess.inst == null) {'''
replace_once(method_anchor, '''    private fun sendOwnerWhatsAppAfterApproval(message: String) {
        sendWhatsAppAfterApproval("8801339748934", message)
    }

    private fun sendWhatsAppAfterApproval(number: String, message: String) {
        if (AloAccess.inst == null) {''', "central WhatsApp sender")
replace_once('''        val encoded = Uri.encode(message)
        val chatUri = Uri.parse("https://wa.me/8801339748934?text=$encoded")''','''        val cleanNumber = number.filter { it.isDigit() }
        if (cleanNumber.length < 8 || message.isBlank()) {
            agentSay("WhatsApp নম্বর বা মেসেজটি সঠিক নয়; কিছু পাঠানো হয়নি.")
            return
        }
        val encoded = Uri.encode(message)
        val chatUri = Uri.parse("https://wa.me/$cleanNumber?text=$encoded")''', "WhatsApp number validation")
# Replace the old independent thread body with the same single verified routine.
old_body_start = s.index("        thread {\\n            try {\\n                var prepared = false", s.index("private fun sendWhatsAppAfterApproval"))
old_body_end = s.index("\\n    }\\n\\n    private fun", old_body_start)
s = s[:old_body_start] + r'''        thread {
            try {
                var active = false
                for (i in 1..30) {
                    Thread.sleep(300L)
                    if (AloAccess.isPackageActive("com.whatsapp") || AloAccess.isPackageActive("com.whatsapp.w4b")) {
                        active = true
                        break
                    }
                }
                if (!active) {
                    agentSay("WhatsApp চ্যাট সক্রিয় হয়নি; কোনো মেসেজ পাঠানো হয়নি.")
                    return@thread
                }

                var composer = AloAccess.whatsAppComposerText()
                if (composer?.trim() != message.trim()) {
                    if (!AloAccess.typeWhatsAppComposer(message)) {
                        agentSay("WhatsApp-এর মেসেজ লেখার ঘর নিশ্চিত করা যায়নি; কোনো মেসেজ পাঠানো হয়নি.")
                        return@thread
                    }
                    composer = AloAccess.whatsAppComposerText()
                }
                if (composer?.trim() != message.trim()) {
                    agentSay("WhatsApp-এ মেসেজটি ঠিকভাবে বসেনি; Send চাপা হয়নি.")
                    return@thread
                }

                // Exactly one tap after the user's explicit approval and exact composer verification.
                if (!AloAccess.clickWhatsAppSendButton()) {
                    agentSay("WhatsApp-এর Send বাটন নিশ্চিত করা যায়নি; মেসেজ পাঠানো হয়নি.")
                    return@thread
                }
                var cleared = false
                val deadline = SystemClock.uptimeMillis() + 6000L
                while (SystemClock.uptimeMillis() < deadline) {
                    Thread.sleep(300L)
                    val now = AloAccess.whatsAppComposerText()
                    if (now != null && now.trim().isEmpty()) { cleared = true; break }
                }
                if (cleared) {
                    AloAccess.lastSendVerifiedAt = System.currentTimeMillis()
                    agentSay("WhatsApp মেসেজটি পাঠানোর পর লেখার ঘর খালি হয়েছে। ডেলিভারি বা পড়া নিশ্চিত করা যায় না.")
                } else {
                    agentSay("Send একবার চাপা হয়েছে, কিন্তু WhatsApp-এর ফল নিশ্চিত করা যায়নি। ডুপ্লিকেট এড়াতে আর চাপ দিচ্ছি না; চ্যাটটি দেখে নাও.")
                }
            } catch (e: Exception) {
                agentSay("WhatsApp মেসেজের ফল যাচাই করা যায়নি: " + (e.message ?: "অজানা সমস্যা").take(80))
            }
        }''' + s[old_body_end:]

# Route the regular WhatsApp tag through the same single guarded sender.
wa_start = s.index('                    "wa" -> {')
wa_end = s.index('                    "sms" -> {', wa_start)
wa_block = s[wa_start:wa_end]
new_wa = r'''                    "wa" -> {
                        val d = num(a).filter { it.isDigit() }
                        val n = if (d.startsWith("01")) "88$d" else d
                        if (n.length < 8 || b.isBlank()) {
                            agentSay("WhatsApp নম্বর বা মেসেজটি অসম্পূর্ণ; পাঠানোর আগে সঠিক তথ্য দাও.")
                        } else {
                            guard("$n নম্বরে WhatsApp মেসেজ পাঠাব?\n\n$b") {
                                sendWhatsAppAfterApproval(n, b)
                            }
                        }
                    }
'''
s = s[:wa_start] + new_wa + s[wa_end:]

# Agent SEND action uses WhatsApp-scoped control when it is in WhatsApp.
replace_once('''                                val beforeComposer = AloAccess.composerText()
                                val clicked = AloAccess.clickSendButton()''','''                                val beforeComposer = if (AloAccess.isPackageActive("com.whatsapp") || AloAccess.isPackageActive("com.whatsapp.w4b"))
                                    AloAccess.whatsAppComposerText() else AloAccess.composerText()
                                val clicked = if (AloAccess.isPackageActive("com.whatsapp") || AloAccess.isPackageActive("com.whatsapp.w4b"))
                                    AloAccess.clickWhatsAppSendButton() else AloAccess.clickSendButton()''', "agent SEND app scoping")
replace_once('''                                        val currentComposer = AloAccess.composerText()
                                        val screenNow = AloAccess.dump()''','''                                        val currentComposer = if (AloAccess.isPackageActive("com.whatsapp") || AloAccess.isPackageActive("com.whatsapp.w4b"))
                                            AloAccess.whatsAppComposerText() else AloAccess.composerText()
                                        val screenNow = AloAccess.dump()''', "agent SEND verification scoping")

# Add the explicit result-selection/play command and remove any promise of autoplay.
replace_once('''                    "yt" -> {
                        if (a.isBlank()) agentSay("YouTube-এ কী খুঁজব? সার্চের শব্দ বলো।")
                        else thread {
                            val ok = AloAccess.searchYouTube(this, a)
                            agentSay(if (ok) "YouTube-এ ‘$a’ সার্চ চালানো হয়েছে। ফলাফল স্ক্রিনে যাচাই করে নাও।"
                                else "YouTube সার্চ সম্পন্ন করা যায়নি। Search field বা ফলাফল স্ক্রিন শনাক্ত করা যায়নি; অ্যাপটি খুলে আছে কি না দেখে আবার চেষ্টা করো।")
                        }
                    }''','''                    "yt" -> {
                        if (a.isBlank()) agentSay("YouTube-এ কী খুঁজব? সার্চের শব্দ বলো।")
                        else thread {
                            val ok = AloAccess.searchYouTube(this, a)
                            agentSay(if (ok) "YouTube-এ ‘$a’ সার্চের ফলাফল এসেছে। কোন ভিডিওটি চালাব, তার দৃশ্যমান শিরোনামটি বলো।"
                                else "YouTube-এ সার্চের ফলাফল নিশ্চিত করা যায়নি। আমি সফল বলছি না; YouTube-এর Search screen দেখে আবার চেষ্টা করো।")
                        }
                    }
                    "ytplay" -> {
                        if (a.isBlank()) agentSay("যে ভিডিওটি চালাতে চাও, তার দৃশ্যমান শিরোনাম বলো।")
                        else thread {
                            val ok = AloAccess.playYouTubeResult(a)
                            agentSay(if (ok) "YouTube-এ ‘$a’ ভিডিওটি খোলার চেষ্টা সফল হয়েছে। প্লেয়ারে ভিডিও চলছে কি না দেখে নাও।"
                                else "‘$a’ শিরোনামের ভিডিওটি খুঁজে চালু করা নিশ্চিত করতে পারিনি। ভুল ভিডিও চালাইনি।")
                        }
                    }''', "YouTube play tag")

replace_once('''[[apps]] [[yt:সার্চ শব্দ]] [[wa:880নম্বর|বার্তা]]''','''[[apps]] [[yt:সার্চ শব্দ]] [[ytplay:ফলাফলে দেখা সঠিক ভিডিও শিরোনাম]] [[wa:880নম্বর|বার্তা]]''', "voice tag documentation")
replace_once('''YouTube Upload নির্দেশে [[ytupload]] দেবে:''','''YouTube অনুসন্ধান ও প্লে: [[yt:সার্চ শব্দ]] দিয়ে ফলাফল স্ক্রিন খোলো; একাধিক ফলাফল থাকলে নিজে থেকে প্রথমটি বেছে নেবে না, ব্যবহারকারীকে দৃশ্যমান শিরোনাম জিজ্ঞাসা করবে; ব্যবহারকারী শিরোনাম বললে [[ytplay:দৃশ্যমান সঠিক শিরোনাম]] দেবে। ভিডিও প্লে হয়েছে বলে বলার আগে player screen যাচাই করবে। YouTube Upload নির্দেশে [[ytupload]] দেবে:''', "YouTube voice policy")
replace_once('''"versionCode = 54"''','''"versionCode = 55"''', "Build44 versionCode")
replace_once('''"43.0-Reliable-App-Interaction"''','''"44.0-Verified-YouTube-WhatsApp"''', "Build44 versionName")

p.write_text(s, encoding="utf-8")
g = Path("app/build.gradle.kts")
gradle = g.read_text(encoding="utf-8")
if gradle.count("versionCode = 54") != 1 or gradle.count('versionName = "43.0-Reliable-App-Interaction"') != 1:
    raise SystemExit("Build44 expected Build43 Gradle metadata")
gradle = gradle.replace("versionCode = 54", "versionCode = 55", 1)
gradle = gradle.replace('versionName = "43.0-Reliable-App-Interaction"', 'versionName = "44.0-Verified-YouTube-WhatsApp"', 1)
g.write_text(gradle, encoding="utf-8")
print("Build44 reliability patch applied")
