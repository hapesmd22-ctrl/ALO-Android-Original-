from pathlib import Path

src = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle = Path("app/build.gradle.kts")
s = src.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build69 {label}: expected one anchor, found {n}")
    return text.replace(old, new, 1)

# Build69 is based on Build67 and replays Build68 before applying this patch.
g = once(g, "versionCode = 79", "versionCode = 80", "versionCode")
g = once(g, 'versionName = "68.0-Natural-Avatar-Articulation"',
         'versionName = "69.0-User-Directed-Live-Builder"', "versionName")

# The Live model may still inspect every shared frame, but it must never narrate
# passively. It answers when the user speaks/asks, and uses the visual context then.
policy = (
    "USER-INITIATED SPEECH ONLY (STRICT): Speak only as a direct response to "
    "the user's explicit voice/text request. Never start a greeting, status update, "
    "screen description, app/window announcement, progress narration, reminder, "
    "or follow-up question on your own. Live Screen Share frames are silent visual "
    "context only. Keep listening silently until the user asks something. When asked "
    "about the screen, inspect the latest visible frame and answer only the exact "
    "question in concise Bangla; do not add unrelated observations, assumptions, "
    "offers, or explanations. During a user-requested task, perform the requested "
    "work silently and give only the concise final result when the user asks or "
    "when a response is required to complete the conversation. Never speak merely "
    "because a frame, app, window, or screen changes.\\n\\n"
)
marker = "SCREEN SPEECH GATE (STRICT):"
if s.count(marker) != 1:
    raise SystemExit(f"Build69 speech policy anchor mismatch: {s.count(marker)}")
s = s.replace(marker, policy + marker, 1)

# Suppress the automatic Live greeting on connection.
s = once(s,
'''if (run && ready) sendProactivePrompt(liveWelcomePrompt(p))''',
'''if (run && ready) { /* wait silently for the user's first request */ }''',
"automatic Live greeting")

# Suppress the spoken confirmation when screen sharing starts.
s = once(s, "screenShareAnnouncementPending = true",
         "screenShareAnnouncementPending = false", "screen-share auto announcement state")

# Suppress automatic narration from screen-task frame changes. The live video
# remains available as context when the user asks a question or requests a task.
s = once(s,
'''if ((firstTaskReadReady || stableTaskChangeReady) && frameAt - lastScreenPromptAt >= 8000L) {''',
'''if (false && (firstTaskReadReady || stableTaskChangeReady) && frameAt - lastScreenPromptAt >= 8000L) {''',
"automatic task-frame narration")

# Disable the unsolicited idle check-in; it must not generate speech when the
# user has not asked anything.
s = once(s,
'''val sent = sendProactivePrompt("ব্যবহারকারী প্রায় এক মিনিট ধরে কোনো সাড়া দেননি। খুব স্বাভাবিক, সংক্ষিপ্ত ও ভদ্র বাংলাদেশি বাংলায় একবার খোঁজ নাও—যেমন, ‘সব ঠিক আছে তো? আমি শুনছি—যখন দরকার, বলো।’ কোনো চাপ দেবে না, জরুরি কিছু অনুমান করবে না এবং একই নীরবতার জন্য আরেকবার জিজ্ঞেস করবে না।")''',
'''val sent = false // user-initiated speech only; no idle check-in''',
"automatic idle nudge")


# Add the missing usable Website Studio surface while preserving imported-project workflows.
studio_panel = r'''    private fun activateWebsiteProject(slug: String) {
        val item = websiteProjects().let { arr ->
            (0 until arr.length()).mapNotNull { arr.optJSONObject(it) }.firstOrNull { it.optString("slug") == slug }
        } ?: run { toast("Website project পাওয়া যায়নি"); return }
        val title = item.optString("title", "আমার Website")
        val html = item.optString("html", "")
        p.edit().putString("activeWebsiteSlug", slug).putString("activeWebsiteTitle", title).apply()
        activeWebsiteSlug = slug
        htmlDraft = html
        show("studio")
        htmlEditor?.setText(html)
        htmlPreview?.loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
        setLiveWork("Website খোলা হয়েছে · Preview প্রস্তুত")
    }

    private fun confirmPublishActiveWebsite() {
        AlertDialog.Builder(this).setTitle("Website Publish নিশ্চিত করো")
            .setMessage("এই Website GitHub Pages-এ Public হবে। Preview যাচাই করে Publish অনুমোদন দাও।")
            .setNegativeButton("এখন নয়", null)
            .setPositiveButton("Publish") { _, _ -> publishWebsite() }.show()
    }

    private fun websiteStudioPanel(): View {
        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), dp(12), dp(12), dp(14))
            background = bg(CARD, 14)
        }
        panel.addView(tv("🌐 AI WEBSITE STUDIO", 19f, TX, true))
        panel.addView(tv("Live Voice-এ সম্পূর্ণ brief বলো। ALO brief বুঝে তৈরি করবে; এখানে code, preview ও project controls থাকবে।", 12f, MUT))
        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))

        val saved = websiteProjects()
        if (saved.length() > 0) {
            panel.addView(tv("সংরক্ষিত Websites · " + saved.length(), 15f, TX, true).apply { setPadding(0, dp(8), 0, dp(2)) })
            for (i in saved.length() - 1 downTo 0) {
                val item = saved.optJSONObject(i) ?: continue
                val slug = item.optString("slug")
                val title = item.optString("title", "Website")
                val html = item.optString("html", "")
                panel.addView(card().apply {
                    addView(tv(title, 14f, TX, true))
                    addView(tv("Project: " + slug + " · " + (html.toByteArray(Charsets.UTF_8).size / 1024) + " KB", 11f, MUT))
                    addView(btn("↗ Open / Preview", CARD) { activateWebsiteProject(slug) })
                    addView(btn("✎ Edit / Update with AI", CARD) {
                        activateWebsiteProject(slug)
                        promptWebsite(true)
                    })
                    addView(btn("⇩ Export / Share ZIP", CARD) {
                        activateWebsiteProject(slug)
                        saveWebsiteZip()
                    })
                    addView(btn("🌐 Publish Website", AC) {
                        activateWebsiteProject(slug)
                        confirmPublishActiveWebsite()
                    })
                }, lp(7))
            }
        } else {
            panel.addView(tv("এখনো কোনো Website নেই। Live Voice-এ সাইটের ধরন ও সম্পূর্ণ brief বলো।", 12f, MUT))
        }

        val activeSlug = p.getString("activeWebsiteSlug", "main") ?: "main"
        val active = saved.let { arr ->
            (0 until arr.length()).mapNotNull { arr.optJSONObject(it) }.firstOrNull { it.optString("slug") == activeSlug }
        }
        val titleField = EditText(this).apply {
            setTextColor(TX); setHintTextColor(MUT); hint = "Website-এর নাম"
            setSingleLine(true); setText(active?.optString("title") ?: p.getString("activeWebsiteTitle", "আমার Website"))
            background = bg(BG, 9); setPadding(dp(10), dp(8), dp(10), dp(8))
        }
        val editor = EditText(this).apply {
            setTextColor(TX); setHintTextColor(MUT); hint = "HTML source"
            gravity = Gravity.TOP; minLines = 7; maxLines = 14
            typeface = android.graphics.Typeface.MONOSPACE; textSize = 11f
            setText(active?.optString("html")?.takeIf { it.isNotBlank() } ?: htmlDraft.orEmpty())
            background = bg(BG, 9); setPadding(dp(10), dp(8), dp(10), dp(8))
        }
        htmlEditor = editor
        val preview = WebView(this).apply {
            setBackgroundColor(Color.WHITE)
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            val html = editor.text?.toString().orEmpty()
            if (html.isNotBlank()) loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
            minimumHeight = dp(260)
        }
        htmlPreview = preview
        panel.addView(tv("Project name", 12f, MUT).apply { setPadding(0, dp(10), 0, dp(3)) })
        panel.addView(titleField, lp(4))
        panel.addView(tv("HTML Editor", 14f, TX, true).apply { setPadding(0, dp(8), 0, dp(3)) })
        panel.addView(editor, lp(5))
        panel.addView(btn("↻ Update Live Preview", CARD) {
            val html = editor.text?.toString().orEmpty()
            if (html.isBlank()) toast("HTML source ফাঁকা") else {
                preview.loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
                setLiveWork("Live Preview আপডেট হয়েছে")
            }
        }, lp(5))
        panel.addView(tv("Live Preview · Local only (এখনো Public নয়)", 14f, TX, true).apply { setPadding(0, dp(8), 0, dp(3)) })
        panel.addView(preview, LinearLayout.LayoutParams(-1, dp(300)).apply { topMargin = dp(4); bottomMargin = dp(8) })
        panel.addView(btn("💾 Save Project", AC) {
            val html = editor.text?.toString().orEmpty()
            val title = titleField.text?.toString()?.trim().orEmpty().ifBlank { "আমার Website" }
            val slug = activeSlug.takeIf { it.isNotBlank() && it != "main" }
                ?: title.lowercase(Locale.ROOT).replace(Regex("[^a-z0-9]+"), "-").trim('-').take(24).ifBlank { "website" } + "-" + (System.currentTimeMillis() % 100000)
            try {
                saveWebsiteProject(title, slug, html)
                setLiveWork("Website project সংরক্ষণ হয়েছে")
                toast("Website সংরক্ষণ হয়েছে")
                show("studio")
            } catch (e: Exception) { toast(e.message ?: "Save ব্যর্থ") }
        }, lp(5))
        panel.addView(btn("⇩ Export / Share ZIP", CARD) {
            val html = editor.text?.toString().orEmpty()
            val title = titleField.text?.toString()?.trim().orEmpty().ifBlank { "আমার Website" }
            try {
                saveWebsiteProject(title, activeSlug, html)
                saveWebsiteZip()
            } catch (e: Exception) { toast(e.message ?: "ZIP export ব্যর্থ") }
        }, lp(5))
        panel.addView(btn("🌐 Publish (approval required)", AC) {
            val html = editor.text?.toString().orEmpty()
            val title = titleField.text?.toString()?.trim().orEmpty().ifBlank { "আমার Website" }
            try {
                saveWebsiteProject(title, activeSlug, html)
                confirmPublishActiveWebsite()
            } catch (e: Exception) { toast(e.message ?: "Publish প্রস্তুত করা যায়নি") }
        }, lp(5))
        return panel
    }

'''
s = once(s, "    private fun studioView(): View {", studio_panel + "    private fun studioView(): View {", "Website Studio methods")
s = once(s, "liveWorkStatus!!,projectBuilderView(),", "liveWorkStatus!!,websiteStudioPanel(),projectBuilderView(),", "Website Studio screen integration")
s = once(s,
'''Website সম্পূর্ণ Live Voice থেকে: নতুন সাইট [[site:new:সাইটের নাম|ব্যবহারকারীর সম্পূর্ণ বিবরণ]]; সাইট আপডেট [[site:update:সাইটের নাম বা slug|কী বদলাবে]]; সব সাইটের নাম [[site:list]]; সাইট নির্বাচন [[site:select:সাইটের নাম বা slug]]। HTML তৈরি/আপডেট করে Studio-তে সংরক্ষণ করো, Live Preview দেখাও; ব্যবহারকারী স্পষ্টভাবে Publish বললে [[publish]] দাও।''',
'''Website সম্পূর্ণ Live Voice থেকে: build শুরুর আগে সাইটের উদ্দেশ্য, লক্ষ্য-দর্শক, নাম/ব্র্যান্ড, প্রয়োজনীয় section/page, feature, visual style/color, ভাষা ও content সম্পর্কে brief সম্পূর্ণ বোঝো। কোনো জরুরি তথ্য অনুপস্থিত থাকলে একবারে একটি সংক্ষিপ্ত প্রশ্ন করো; brief পরিষ্কার না হওয়া এবং ব্যবহারকারী build শুরু করতে সম্মতি না দেওয়া পর্যন্ত [[site:new]] বা [[site:update]] চালাবে না। সম্পূর্ণ brief বোঝা ও সম্মতি পাওয়ার পর নতুন সাইট [[site:new:সাইটের নাম|সম্পূর্ণ নিশ্চিত brief]]; সংরক্ষিত সাইট আপডেট [[site:update:সাইটের নাম বা slug|নির্দিষ্ট পরিবর্তন ও অপরিবর্তিত রাখার শর্ত]]; সব সাইটের নাম [[site:list]]; সাইট নির্বাচন [[site:select:সাইটের নাম বা slug]]। Build শুরু হলে Studio খুলবে, বাস্তব progress জানাবে, generated HTML সংরক্ষণ করে Live Preview দেখাবে। Publish কেবল ব্যবহারকারীর স্পষ্ট নির্দেশ ও confirmation-এর পর; Preview-কে কখনো Published বলবে না।''',
"voice-first website briefing")
src.write_text(s, encoding="utf-8")
gradle.write_text(g, encoding="utf-8")
print("Build69 user-initiated speech gate applied; passive screen narration disabled")

# Build69 CI trigger after workflow registration.
