from pathlib import Path

src = Path('app/src/main/java/com/alo/app/AloV6.kt')
gradle = Path('app/build.gradle.kts')
s = src.read_text(encoding='utf-8')
g = gradle.read_text(encoding='utf-8')
def once(text, old, new, label):
    n = text.count(old)
    if n != 1: raise SystemExit(f'Build70 {label}: expected one anchor, found {n}')
    return text.replace(old, new, 1)
g = once(g, 'versionCode = 80', 'versionCode = 81', 'versionCode')
g = once(g, 'versionName = "69.0-User-Directed-Live-Builder"', 'versionName = "70.0-Live-Code-Streaming-Studio"', 'versionName')
fields = '''    @Volatile private var websiteBuildCancelled = false
    @Volatile private var websiteBuildRunning = false
    private var websiteBuildSequence = 0
    private var websiteBuildStatusView: TextView? = null
    private var websiteBuildProgress: ProgressBar? = null
    private var websiteBuildCountView: TextView? = null
'''
s = once(s, '    private var htmlDraft: String? = null\n', '    private var htmlDraft: String? = null\n' + fields, 'live build state fields')
streamer = r'''    private fun streamWebsiteHtml(prompt: String, onChunk: (String) -> Unit): String {
        val groqKey = AloSecretStore.get(this, p, "groq")
        val geminiKey = AloSecretStore.get(this, p, "key")
        val failures = StringBuilder()
        var emittedAny = false
        fun consume(connection: HttpURLConnection, requestBody: JSONObject, parse: (JSONObject) -> String?): String {
            connection.connectTimeout = 15000
            connection.readTimeout = 120000
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json")
            connection.outputStream.use { it.write(requestBody.toString().toByteArray(Charsets.UTF_8)) }
            val status = connection.responseCode
            if (status !in 200..299) {
                val error = connection.errorStream?.bufferedReader()?.use { it.readText() }.orEmpty()
                throw Exception("AI streaming HTTP $status: " + error.take(240))
            }
            val all = StringBuilder()
            connection.inputStream.bufferedReader(Charsets.UTF_8).use { reader ->
                while (true) {
                    if (websiteBuildCancelled) throw InterruptedException("ব্যবহারকারী Website build থামিয়েছেন")
                    val line = reader.readLine() ?: break
                    if (!line.startsWith("data:")) continue
                    val data = line.removePrefix("data:").trim()
                    if (data.isBlank() || data == "[DONE]") continue
                    val json = try { JSONObject(data) } catch (_: Exception) { continue }
                    val text = parse(json).orEmpty()
                    if (text.isNotEmpty()) { all.append(text); onChunk(text) }
                }
            }
            if (all.isBlank()) throw Exception("AI streaming থেকে কোনো code chunk আসেনি")
            connection.disconnect()
            return all.toString()
        }
        if (groqKey.isNotBlank()) {
            try {
                val messages = JSONArray()
                    .put(JSONObject().put("role", "system").put("content", "You are a senior frontend engineer. Return only complete valid HTML source, no markdown fences or explanations."))
                    .put(JSONObject().put("role", "user").put("content", prompt))
                val body = JSONObject().put("model", availableGroqModel(groqKey)).put("messages", messages)
                    .put("stream", true).put("temperature", 0.25).put("max_tokens", 7000)
                val connection = URL("https://api.groq.com/openai/v1/chat/completions").openConnection() as HttpURLConnection
                connection.requestMethod = "POST"
                connection.setRequestProperty("Authorization", "Bearer " + groqKey)
                return consume(connection, body) { json ->
                    val delta = json.optJSONArray("choices")?.optJSONObject(0)?.optJSONObject("delta")?.opt("content")
                    if (delta is String) { emittedAny = true; delta } else ""
                }
            } catch (e: Exception) {
                failures.append("Groq stream: ").append(e.message ?: "error").append("; ")
                if (websiteBuildCancelled || emittedAny) throw e
            }
        }
        if (geminiKey.isNotBlank()) {
            for (model in availableGeminiTextModels(geminiKey)) {
                try {
                    val body = JSONObject()
                        .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", "You are a senior frontend engineer. Return only complete valid HTML source, no markdown fences or explanations."))))
                        .put("contents", JSONArray().put(JSONObject().put("role", "user").put("parts", JSONArray().put(JSONObject().put("text", prompt)))))
                        .put("generationConfig", JSONObject().put("temperature", 0.25).put("maxOutputTokens", 7000))
                    val connection = URL("https://generativelanguage.googleapis.com/v1beta/models/$model:streamGenerateContent?alt=sse&key=$geminiKey").openConnection() as HttpURLConnection
                    connection.requestMethod = "POST"
                    return consume(connection, body) { json ->
                        val parts = json.optJSONArray("candidates")?.optJSONObject(0)?.optJSONObject("content")?.optJSONArray("parts") ?: JSONArray()
                        val out = StringBuilder()
                        for (i in 0 until parts.length()) out.append(parts.optJSONObject(i)?.optString("text").orEmpty())
                        val text = out.toString()
                        if (text.isNotEmpty()) emittedAny = true
                        text
                    }
                } catch (e: Exception) {
                    failures.append(model).append(": ").append(e.message ?: "error").append("; ")
                    if (websiteBuildCancelled || emittedAny) throw e
                }
            }
        }
        if (groqKey.isBlank() && geminiKey.isBlank()) throw Exception("কোনো API Key নেই। Settings-এ Groq বা Gemini API key সংরক্ষণ করো।")
        throw Exception("Live code stream শুরু করা যায়নি: " + failures.toString().take(420))
    }

    private fun cleanStreamedHtml(raw: String): String = raw.trim()
        .removePrefix("```html").removePrefix("```HTML").removePrefix("```").removeSuffix("```").trim()

    private fun updateWebsiteBuildUi(sequence: Int, status: String, count: Int, active: Boolean) {
        if (sequence != websiteBuildSequence) return
        websiteBuildStatusView?.text = status
        websiteBuildCountView?.text = "$count characters received"
        websiteBuildProgress?.visibility = if (active) View.VISIBLE else View.GONE
    }

'''
s = once(s, '    private fun generateWebsite(title: String, brief: String, slug: String, currentHtml: String? = null) {', streamer + '    private fun generateWebsite(title: String, brief: String, slug: String, currentHtml: String? = null) {', 'streaming implementation insertion')
start = s.index('    private fun generateWebsite(title: String, brief: String, slug: String, currentHtml: String? = null) {')
end = s.index('\n    private fun githubRequest(', start)
new = '''    private fun generateWebsite(title: String, brief: String, slug: String, currentHtml: String? = null) {
        if (websiteBuildRunning) { toast("একটি Website build ইতিমধ্যে চলছে। আগে সেটি শেষ বা থামাও।"); return }
        val existing = currentHtml ?: if (slug.isBlank()) "" else websiteProjects().let { arr ->
            (0 until arr.length()).mapNotNull { arr.optJSONObject(it) }.firstOrNull { it.optString("slug") == slug }?.optString("html", "") ?: ""
        }
        websiteBuildSequence += 1
        val sequence = websiteBuildSequence
        websiteBuildCancelled = false
        websiteBuildRunning = true
        val siteSlug = if (slug.isNotBlank()) slug else title.lowercase(Locale.ROOT).replace(Regex("[^a-z0-9]+"), "-").trim('-').take(24).ifBlank { "website" } + "-" + (System.currentTimeMillis() % 100000)
        p.edit().putString("websiteBuildState", "running").putString("websiteBuildTitle", title).putString("websiteBuildSlug", siteSlug).putLong("websiteBuildStartedAt", System.currentTimeMillis()).apply()
        show("studio")
        setLiveWork("AI provider-এর সঙ্গে live code stream সংযোগ হচ্ছে…")
        websiteBuildStatusView?.text = "সংযোগ হচ্ছে… বাস্তব code chunk না আসা পর্যন্ত লেখা শুরু দেখানো হবে না।"
        websiteBuildCountView?.text = "0 characters received"
        websiteBuildProgress?.visibility = View.VISIBLE
        htmlEditor?.setText("")
        toast("Website Studio খুলেছি · Live code stream শুরু হচ্ছে")
        thread {
            val streamed = StringBuilder()
            try {
                val prompt = if (existing.isBlank())
                    "Create a complete polished mobile-first responsive single-file HTML website with semantic accessible HTML, inline CSS and working front-end interactions. User brief: $brief. Site name: $title. Return only complete HTML source."
                else "Update the existing website according to this request: $brief. Preserve unrelated features, layout and content. Return the complete updated HTML source only. Existing HTML follows:\\n$existing"
                val raw = streamWebsiteHtml(prompt) { chunk ->
                    streamed.append(chunk)
                    val count = streamed.length
                    val partialSnapshot = streamed.toString()
                    ui.post {
                        if (sequence == websiteBuildSequence && websiteBuildRunning) {
                            htmlEditor?.append(chunk)
                            updateWebsiteBuildUi(sequence, "● Live code stream · লেখা আসছে", count, true)
                            val partial = partialSnapshot
                            if (partial.contains("<html", true) && partial.contains("</body>", true))
                                htmlPreview?.loadDataWithBaseURL("https://alo.local/", cleanStreamedHtml(partial), "text/html", "UTF-8", null)
                        }
                    }
                }
                val html = cleanStreamedHtml(raw)
                if (!html.contains("<html", true) && !html.contains("<!doctype", true)) throw Exception("AI stream সম্পূর্ণ HTML দেয়নি; আগের project অক্ষত আছে।")
                if (html.toByteArray(Charsets.UTF_8).size > 1_500_000) throw Exception("Generated HTML ১.৫ MB সীমা অতিক্রম করেছে।")
                ui.post {
                    if (sequence != websiteBuildSequence) return@post
                    saveWebsiteProject(title, siteSlug, html)
                    htmlDraft = html
                    htmlEditor?.setText(html)
                    htmlPreview?.loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
                    websiteBuildRunning = false
                    p.edit().putString("websiteBuildState", "completed").putLong("websiteBuildCompletedAt", System.currentTimeMillis()).apply()
                    updateWebsiteBuildUi(sequence, "✓ Code stream সম্পূর্ণ · Project সংরক্ষিত", html.length, false)
                    setLiveWork("Website তৈরি ও Project Save সম্পন্ন · Preview প্রস্তুত")
                    toast("Website Studio-তে code লেখা ও save সম্পন্ন")
                }
            } catch (e: Exception) {
                val message = e.message ?: "অজানা সমস্যা"
                ui.post {
                    if (sequence != websiteBuildSequence) return@post
                    websiteBuildRunning = false
                    p.edit().putString("websiteBuildState", if (websiteBuildCancelled) "cancelled" else "failed").putString("websiteBuildError", message.take(300)).apply()
                    htmlEditor?.setText(existing)
                    if (existing.isNotBlank()) htmlPreview?.loadDataWithBaseURL("https://alo.local/", existing, "text/html", "UTF-8", null)
                    updateWebsiteBuildUi(sequence, "✕ Build ব্যর্থ · আগের code ফিরিয়ে আনা হয়েছে", streamed.length, false)
                    setLiveWork("Website build ব্যর্থ: " + message.take(100))
                    AlertDialog.Builder(this).setTitle("Website build সম্পন্ন হয়নি").setMessage(message.take(500) + "\\n\\nঅসম্পূর্ণ code Project হিসেবে save করা হয়নি।").setPositiveButton("ঠিক আছে", null).show()
                }
            }
        }
    }
'''
s = s[:start] + new + s[end:]
ui_anchor = '        panel.addView(tv("HTML Editor", 14f, TX, true).apply { setPadding(0, dp(8), 0, dp(3)) })'
ui_add = '''        websiteBuildStatusView = tv("প্রস্তুত · Live code stream অপেক্ষায়", 12f, 0xFF34D399.toInt(), true)
        websiteBuildCountView = tv("0 characters received", 10f, MUT)
        websiteBuildProgress = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply {
            visibility = if (websiteBuildRunning) View.VISIBLE else View.GONE
            isIndeterminate = true
        }
        panel.addView(websiteBuildStatusView!!)
        panel.addView(websiteBuildCountView!!)
        panel.addView(websiteBuildProgress!!, lp(3))
        panel.addView(btn("■ বর্তমান Build থামাও", CARD) {
            if (websiteBuildRunning) { websiteBuildCancelled = true; websiteBuildStatusView?.text = "থামানোর অনুরোধ পাঠানো হয়েছে…"; setLiveWork("Website build থামানো হচ্ছে…") }
            else toast("এখন কোনো Website build চলছে না")
        }, lp(4))
''' + ui_anchor
s = once(s, ui_anchor, ui_add, 'live code status strip')
voice_old = 'Website সম্পূর্ণ Live Voice থেকে: build শুরুর আগে সাইটের উদ্দেশ্য, লক্ষ্য-দর্শক, নাম/ব্র্যান্ড, প্রয়োজনীয় section/page, feature, visual style/color, ভাষা ও content সম্পর্কে brief সম্পূর্ণ বোঝো। কোনো জরুরি তথ্য অনুপস্থিত থাকলে একবারে একটি সংক্ষিপ্ত প্রশ্ন করো; brief পরিষ্কার না হওয়া এবং ব্যবহারকারী build শুরু করতে সম্মতি না দেওয়া পর্যন্ত [[site:new]] বা [[site:update]] চালাবে না। সম্পূর্ণ brief বোঝা ও সম্মতি পাওয়ার পর নতুন সাইট [[site:new:সাইটের নাম|সম্পূর্ণ নিশ্চিত brief]]; সংরক্ষিত সাইট আপডেট [[site:update:সাইটের নাম বা slug|নির্দিষ্ট পরিবর্তন ও অপরিবর্তিত রাখার শর্ত]]; সব সাইটের নাম [[site:list]]; সাইট নির্বাচন [[site:select:সাইটের নাম বা slug]]। Build শুরু হলে Studio খুলবে, বাস্তব progress জানাবে, generated HTML সংরক্ষণ করে Live Preview দেখাবে। Publish কেবল ব্যবহারকারীর স্পষ্ট নির্দেশ ও confirmation-এর পর; Preview-কে কখনো Published বলবে না।'
voice_new = 'Website সম্পূর্ণ Live Voice থেকে: Website বা Web App বানাতে/আপডেট করতে brief পরিষ্কার করো; তারপর সত্যিকারের build শুরু করতে [[site:new:সাইটের নাম|সম্পূর্ণ brief]] অথবা [[site:update:সাইটের slug|নির্দিষ্ট পরিবর্তন]] tool tag চালাও। Tag চালানোর সঙ্গে Studio খুলবে এবং provider-backed live code stream শুরু হবে; আসা প্রতিটি code chunk Editor-এ যুক্ত হবে। কেবল tool call বাস্তবে শুরু হলে কাজ চলছে বলবে; পরিকল্পনাকে build বলবে না। বাস্তব code stream না এলে কাজ চলছে বা সম্পন্ন হয়েছে বলবে না। সম্পূর্ণ HTML যাচাই ও Project save না হওয়া পর্যন্ত সম্পন্ন বলবে না। ব্যর্থ হলে error জানাবে এবং আগের project code অক্ষত রাখবে। [[site:list]] দিয়ে project তালিকা, [[site:select:সাইটের slug]] দিয়ে project খোলো। Publish কেবল ব্যবহারকারীর স্পষ্ট নির্দেশ ও confirmation-এর পর [[publish]]।'
s = once(s, voice_old, voice_new, 'honest live build voice policy')
src.write_text(s, encoding='utf-8')
gradle.write_text(g, encoding='utf-8')
print('Build70 live SSE code streaming, visible progress, cancellation and verified save applied')

# Build70 CI retry after verifier correction.
