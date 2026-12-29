from pathlib import Path

source = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = source.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build48 {label} anchor mismatch: {count}")
    s = s.replace(old, new, 1)

once('''    private var lastBubbleMode = "idle"
''', '''    private var lastBubbleMode = "idle"
    private var groqModelCacheKey = 0
    private var groqModelCacheAt = 0L
    private var groqModelCacheValue: String? = null
    private var geminiModelCacheKey = 0
    private var geminiModelCacheAt = 0L
    private var geminiModelCacheValue: List<String>? = null
    private val modelCatalogCacheTtlMs = 10 * 60 * 1000L
''', "model catalog cache fields")

old_groq = '''    private fun availableGroqModel(key: String): String {
        val preferred = listOf("llama-3.3-70b-versatile", "llama-3.1-8b-instant", "openai/gpt-oss-20b", "openai/gpt-oss-120b")
        try {
            val c = URL("https://api.groq.com/openai/v1/models").openConnection() as HttpURLConnection
            c.connectTimeout = 8000; c.readTimeout = 10000
            c.setRequestProperty("Authorization", "Bearer $key")
            val code = c.responseCode
            val raw = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.use { it.readText() }.orEmpty()
            if (code in 200..299) {
                val data = JSONObject(raw).optJSONArray("data") ?: JSONArray()
                val ids = (0 until data.length()).mapNotNull { data.optJSONObject(it)?.optString("id")?.takeIf { id -> id.isNotBlank() } }
                preferred.firstOrNull { it in ids }?.let { return it }
                ids.firstOrNull { it.contains("llama", true) || it.contains("gpt-oss", true) }?.let { return it }
                if (ids.isNotEmpty()) return ids.first()
            }
        } catch (e: Exception) {}
        return "llama-3.1-8b-instant"
    }
'''
new_groq = '''    private fun availableGroqModel(key: String): String {
        val keyId = key.hashCode()
        val now = SystemClock.elapsedRealtime()
        if (groqModelCacheKey == keyId && now - groqModelCacheAt in 0 until modelCatalogCacheTtlMs) {
            groqModelCacheValue?.let { return it }
        }
        val preferred = listOf("llama-3.3-70b-versatile", "llama-3.1-8b-instant", "openai/gpt-oss-20b", "openai/gpt-oss-120b")
        var resolved: String? = null
        var connection: HttpURLConnection? = null
        try {
            connection = URL("https://api.groq.com/openai/v1/models").openConnection() as HttpURLConnection
            connection.connectTimeout = 8000; connection.readTimeout = 10000
            connection.setRequestProperty("Authorization", "Bearer $key")
            val code = connection.responseCode
            val raw = (if (code in 200..299) connection.inputStream else connection.errorStream)?.bufferedReader()?.use { it.readText() }.orEmpty()
            if (code in 200..299) {
                val data = JSONObject(raw).optJSONArray("data") ?: JSONArray()
                val ids = (0 until data.length()).mapNotNull { data.optJSONObject(it)?.optString("id")?.takeIf { id -> id.isNotBlank() } }
                resolved = preferred.firstOrNull { it in ids }
                    ?: ids.firstOrNull { it.contains("llama", true) || it.contains("gpt-oss", true) }
                    ?: ids.firstOrNull()
            }
        } catch (_: Exception) {
        } finally { connection?.disconnect() }
        val model = resolved ?: "llama-3.1-8b-instant"
        if (resolved != null) {
            groqModelCacheKey = keyId
            groqModelCacheAt = now
            groqModelCacheValue = model
        }
        return model
    }
'''
once(old_groq, new_groq, "Groq catalog cache")

old_gemini = '''    private fun availableGeminiTextModels(key: String): List<String> {
        try {
            val c = URL("https://generativelanguage.googleapis.com/v1beta/models?pageSize=100&key=$key").openConnection() as HttpURLConnection
            c.connectTimeout = 8000; c.readTimeout = 12000
            val code = c.responseCode
            val raw = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.use { it.readText() }.orEmpty()
            if (code in 200..299) {
                val models = JSONObject(raw).optJSONArray("models") ?: JSONArray()
                val available = ArrayList<String>()
                for (i in 0 until models.length()) {
                    val item = models.optJSONObject(i) ?: continue
                    val methods = item.optJSONArray("supportedGenerationMethods") ?: continue
                    var supports = false
                    for (j in 0 until methods.length()) if (methods.optString(j) == "generateContent") supports = true
                    val name = item.optString("name").removePrefix("models/")
                    if (supports && name.startsWith("gemini-") && !name.contains("image") && !name.contains("embedding") && !name.contains("audio") && !name.contains("tts")) available.add(name)
                }
                val preferred = listOf("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-flash-latest", "gemini-flash-lite-latest")
                val sorted = preferred.filter { it in available } + available.filter { it !in preferred }.sorted()
                if (sorted.isNotEmpty()) return sorted.distinct()
            }
        } catch (e: Exception) {}
        return GEMINI
    }
'''
new_gemini = '''    private fun availableGeminiTextModels(key: String): List<String> {
        val keyId = key.hashCode()
        val now = SystemClock.elapsedRealtime()
        if (geminiModelCacheKey == keyId && now - geminiModelCacheAt in 0 until modelCatalogCacheTtlMs) {
            geminiModelCacheValue?.let { return it }
        }
        var connection: HttpURLConnection? = null
        var resolved: List<String>? = null
        try {
            connection = URL("https://generativelanguage.googleapis.com/v1beta/models?pageSize=100&key=$key").openConnection() as HttpURLConnection
            connection.connectTimeout = 8000; connection.readTimeout = 12000
            val code = connection.responseCode
            val raw = (if (code in 200..299) connection.inputStream else connection.errorStream)?.bufferedReader()?.use { it.readText() }.orEmpty()
            if (code in 200..299) {
                val models = JSONObject(raw).optJSONArray("models") ?: JSONArray()
                val available = ArrayList<String>()
                for (i in 0 until models.length()) {
                    val item = models.optJSONObject(i) ?: continue
                    val methods = item.optJSONArray("supportedGenerationMethods") ?: continue
                    var supports = false
                    for (j in 0 until methods.length()) if (methods.optString(j) == "generateContent") supports = true
                    val name = item.optString("name").removePrefix("models/")
                    if (supports && name.startsWith("gemini-") && !name.contains("image") && !name.contains("embedding") && !name.contains("audio") && !name.contains("tts")) available.add(name)
                }
                val preferred = listOf("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-flash-latest", "gemini-flash-lite-latest")
                val sorted = (preferred.filter { it in available } + available.filter { it !in preferred }.sorted()).distinct()
                if (sorted.isNotEmpty()) resolved = sorted
            }
        } catch (_: Exception) {
        } finally { connection?.disconnect() }
        if (resolved != null) {
            geminiModelCacheKey = keyId
            geminiModelCacheAt = now
            geminiModelCacheValue = resolved
            return resolved
        }
        return GEMINI
    }
'''
once(old_gemini, new_gemini, "Gemini catalog cache")

old_post = '''    private fun post(url: String, body: JSONObject, auth: String?): JSONObject {
        val c = URL(url).openConnection() as HttpURLConnection
        c.requestMethod = "POST"; c.connectTimeout = 15000; c.readTimeout = 60000
        c.setRequestProperty("Content-Type", "application/json"); if (auth != null) c.setRequestProperty("Authorization", "Bearer $auth")
        c.doOutput = true; c.outputStream.use { it.write(body.toString().toByteArray()) }
        val code = c.responseCode
        val raw = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.use { it.readText() }.orEmpty()
        val j = try { JSONObject(raw) } catch (e: Exception) { JSONObject() }
        if (code !in 200..299 || j.has("error")) {
            val detail = j.optJSONObject("error")?.optString("message") ?: raw.take(300)
            throw Exception("HTTP $code: " + detail)
        }
        return j
    }
'''
new_post = '''    private fun post(url: String, body: JSONObject, auth: String?): JSONObject {
        val c = URL(url).openConnection() as HttpURLConnection
        try {
            c.requestMethod = "POST"; c.connectTimeout = 15000; c.readTimeout = 60000
            c.setRequestProperty("Content-Type", "application/json"); if (auth != null) c.setRequestProperty("Authorization", "Bearer $auth")
            c.doOutput = true; c.outputStream.use { it.write(body.toString().toByteArray()) }
            val code = c.responseCode
            val raw = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.use { it.readText() }.orEmpty()
            val j = try { JSONObject(raw) } catch (e: Exception) { JSONObject() }
            if (code !in 200..299 || j.has("error")) {
                val detail = j.optJSONObject("error")?.optString("message") ?: raw.take(300)
                throw Exception("HTTP $code: " + detail)
            }
            return j
        } finally { c.disconnect() }
    }
'''
once(old_post, new_post, "HTTP response cleanup")

once('''        override fun onAttachedToWindow() { super.onAttachedToWindow(); if (!motion.isStarted) motion.start() }
''', '''        override fun onAttachedToWindow() {
            super.onAttachedToWindow()
            val scale = try { android.provider.Settings.Global.getFloat(context.contentResolver, android.provider.Settings.Global.ANIMATOR_DURATION_SCALE, 1f) } catch (_: Exception) { 1f }
            val powerSave = (context.getSystemService(Context.POWER_SERVICE) as? PowerManager)?.isPowerSaveMode == true
            val animatorsEnabled = if (Build.VERSION.SDK_INT >= 26) ValueAnimator.areAnimatorsEnabled() else scale > 0f
            if (scale > 0f && animatorsEnabled && !powerSave && !motion.isStarted) motion.start()
        }
''', "starfield power-aware animation")

once('''        if (scale > 0f && !motion.isStarted) motion.start()
''', '''        val powerSave = (context.getSystemService(Context.POWER_SERVICE) as? PowerManager)?.isPowerSaveMode == true
        val animatorsEnabled = if (Build.VERSION.SDK_INT >= 26) ValueAnimator.areAnimatorsEnabled() else scale > 0f
        if (scale > 0f && animatorsEnabled && !powerSave && !motion.isStarted) motion.start()
''', "glass orb power-aware animation")

once('''    init {
        setLayerType(View.LAYER_TYPE_SOFTWARE, null)
        motion.start()
        contentDescription = "আলোর Avatar loading fallback"
    }
''', '''    init {
        setLayerType(View.LAYER_TYPE_SOFTWARE, null)
        contentDescription = "আলোর Avatar loading fallback"
    }
    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        val scale = try { android.provider.Settings.Global.getFloat(context.contentResolver, android.provider.Settings.Global.ANIMATOR_DURATION_SCALE, 1f) } catch (_: Exception) { 1f }
        val powerSave = (context.getSystemService(Context.POWER_SERVICE) as? PowerManager)?.isPowerSaveMode == true
        val animatorsEnabled = if (Build.VERSION.SDK_INT >= 26) ValueAnimator.areAnimatorsEnabled() else scale > 0f
        if (scale > 0f && animatorsEnabled && !powerSave && !motion.isStarted) motion.start()
        else invalidate()
    }
''', "fallback avatar lifecycle")

source.write_text(s, encoding="utf-8")

gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 58") != 1 or g.count('versionName = "47.0-Cohesive-Premium-Experience"') != 1:
    raise SystemExit("Build48 expected exact Build47 version metadata")
g = g.replace("versionCode = 58", "versionCode = 59", 1)
g = g.replace('versionName = "47.0-Cohesive-Premium-Experience"', 'versionName = "48.0-Performance-Reliability"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build48 performance and reliability patch applied")
