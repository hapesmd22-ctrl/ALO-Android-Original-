from pathlib import Path
source = Path('app/src/main/java/com/alo/app/AloV6.kt')
s = source.read_text(encoding='utf-8')

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f'Build53 {label} anchor mismatch: {n}')
    s = s.replace(old, new, 1)

once('val currentVoice = p.getString("gv", "Puck") ?: "Puck"',
      'val currentVoice = p.getString("gv", "Aoede") ?: "Aoede"', 'Voice Studio default')
once('val selectedVoice = p.getString("gv", "Puck") ?: "Puck"',
      'val selectedVoice = p.getString("gv", "Aoede") ?: "Aoede"', 'Live API female voice default')
once('p.getString("gv", "Kore")', 'p.getString("gv", "Aoede")', 'TTS speaker consistency')

old = '''    private fun ttsModel(gk: String): String {
        p.getString("ttsModel", null)?.let { return it }
        var m = "gemini-2.5-flash-preview-tts"
        try {
            val c = URL("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200&key=$gk").openConnection() as HttpURLConnection
            c.connectTimeout = 5000; c.readTimeout = 10000
            val arr = JSONObject(c.inputStream.bufferedReader().readText()).getJSONArray("models")
            val names = (0 until arr.length()).map { arr.getJSONObject(it).getString("name").removePrefix("models/") }.filter { it.contains("tts") }
            m = names.firstOrNull { it.contains("flash") } ?: names.firstOrNull() ?: m
        } catch (e: Exception) {}
        p.edit().putString("ttsModel", m).apply(); return m
    }
'''
new = '''    private fun ttsModel(gk: String): String {
        val quality = p.getString("ttsQuality", "natural") ?: "natural"
        val preferred = if (quality == "fast") "gemini-3.8-flash-lite-tts" else "gemini-3.8-flash-tts"
        val alternate = if (quality == "fast") "gemini-3.8-flash-tts" else "gemini-3.8-flash-lite-tts"
        val cached = p.getString("ttsModel", null)
        if (cached == preferred || cached == alternate) return cached
        var available = emptyList<String>()
        try {
            val c = URL("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200&key=$gk").openConnection() as HttpURLConnection
            c.connectTimeout = 5000; c.readTimeout = 10000
            val arr = JSONObject(c.inputStream.bufferedReader().readText()).getJSONArray("models")
            available = (0 until arr.length()).map { arr.getJSONObject(it).getString("name").removePrefix("models/") }
                .filter { it.contains("tts", ignoreCase = true) }
            c.disconnect()
        } catch (e: Exception) {}
        // Gemini 2.5 preview TTS was retired; never keep selecting that stale cached model.
        val chosen = when {
            available.contains(preferred) -> preferred
            available.contains(alternate) -> alternate
            else -> preferred // Direct v1beta request; if unavailable, speak() safely falls back to Android TTS.
        }
        p.edit().putString("ttsModel", chosen).apply()
        return chosen
    }
'''
once(old, new, 'TTS model selection')

once('''        val body = JSONObject().put("contents", JSONArray().put(JSONObject().put("parts", JSONArray().put(JSONObject().put("text", style + text)))))
''', '''        val selectedVoiceName = p.getString("gv", "Aoede") ?: "Aoede"
        val selectedProfile = AloVoiceProfileCatalog.profile(p.getString("voice_profile", null))
            ?: AloVoiceProfileCatalog.profiles.firstOrNull { it.engineVoice.equals(selectedVoiceName, ignoreCase = true) }
        val selectedGender = selectedProfile?.gender ?: "নারী"
        val naturalDelivery = if (selectedGender == "নারী")
            "বাংলাদেশি বাংলায় স্বাভাবিক প্রাপ্তবয়স্ক নারী কণ্ঠে বলো। কণ্ঠ হবে বাস্তবসম্মত, উষ্ণ, মসৃণ ও প্রাণবন্ত; স্পষ্ট ব্যঞ্জনধ্বনি, স্বাভাবিক শ্বাস-প্রবাহ, কথার অর্থ অনুযায়ী সূক্ষ্ম pitch variation এবং স্বাভাবিক বিরতি রাখবে। অতিরিক্ত মিষ্টি, কৃত্রিম, শিশুসুলভ, robotic বা নাটকীয় শোনাবে না। নির্বাচিত voice identity অপরিবর্তিত রাখবে। "
        else
            "বাংলাদেশি বাংলায় স্বাভাবিক, বাস্তবসম্মত ও উষ্ণ পুরুষ কণ্ঠে বলো। স্পষ্ট উচ্চারণ, স্বাভাবিক pitch variation ও কথোপকথনের বিরতি রাখবে; robotic বা অতিরঞ্জিত হবে না। নির্বাচিত voice identity অপরিবর্তিত রাখবে। "
        val body = JSONObject().put("contents", JSONArray().put(JSONObject().put("parts", JSONArray().put(JSONObject().put("text", naturalDelivery + style + text)))))
''', 'natural Bangladeshi Bengali delivery')

once('''        fun addGroup(title: String, subtitle: String, gender: String) {
''', '''        body += card().apply {
            val quality = p.getString("ttsQuality", "natural") ?: "natural"
            addView(tv("কথার স্বাভাবিকতা ও গতি", 15f, TX, true))
            addView(tv("Gemini 3.8 Flash TTS বেশি expressive ও উচ্চ-মানের কণ্ঠের জন্য; Flash-Lite দ্রুত প্রতিক্রিয়ার জন্য। Chat-এর TTS-এ এই পছন্দ প্রযোজ্য হবে। Live Voice সরাসরি Live API ব্যবহার করবে এবং একই নির্বাচিত voice identity রাখবে।", 11f, MUT).apply { setPadding(0, dp(5), 0, dp(8)) })
            addView(btn(if (quality == "natural") "✓ সর্বোচ্চ স্বাভাবিকতা · Gemini 3.8 Flash TTS" else "সর্বোচ্চ স্বাভাবিকতা · Gemini 3.8 Flash TTS", 0xFFDBA5C8.toInt()) {
                p.edit().putString("ttsQuality", "natural").remove("ttsModel").apply()
                show("voices"); speak("আমি আলো। এখন থেকে আরও স্বাভাবিক ও expressive কণ্ঠের জন্য Gemini 3.8 Flash TTS ব্যবহার করব।")
            })
            addView(btn(if (quality == "fast") "✓ দ্রুত প্রতিক্রিয়া · Gemini 3.8 Flash-Lite TTS" else "দ্রুত প্রতিক্রিয়া · Gemini 3.8 Flash-Lite TTS", 0xFF8CBAE8.toInt()) {
                p.edit().putString("ttsQuality", "fast").remove("ttsModel").apply()
                show("voices"); speak("আমি আলো। দ্রুত কথার জন্য Gemini 3.8 Flash-Lite TTS নির্বাচন করা হয়েছে।")
            }, lp(7))
        }
        fun addGroup(title: String, subtitle: String, gender: String) {
''', 'TTS quality selector')

once('''            addView(tv("Gemini-র ৩০টি আসল prebuilt voice identity এখানে যুক্ত আছে—১৬টি পুরুষ ও ১৪টি নারী। বয়সের বিভাগগুলো কণ্ঠ খুঁজে নেওয়ার সাজানো ক্যাটাগরি; Google প্রতিটি voice-এর নির্দিষ্ট বক্তার বয়স ঘোষণা করে না। Gemini API Key চালু এবং Phone System Voice বন্ধ থাকলে এই ৩০টি কণ্ঠ ব্যবহার হবে; অন্যথায় ফোনে ইনস্টল করা TTS voice ব্যবহৃত হবে।", 11f, MUT).apply { setPadding(0, dp(6), 0, 0) })
''', '''            addView(tv("Gemini-র ৩০টি prebuilt voice identity—১৬টি পুরুষ ও ১৪টি নারী—অক্ষত আছে। নতুন ডিফল্ট নারী কণ্ঠ Aoede; আগে থেকে সংরক্ষিত তোমার কণ্ঠ নির্বাচন বদলাবে না। প্রতিটি প্রোফাইল Preview করে শুনতে পারবে। Chat-এর TTS-এ Gemini 3.8 Flash / Flash-Lite এবং Live Voice-এ নির্বাচিত Gemini Live voice ব্যবহার হবে। বয়সের বিভাগগুলো সাজানো ক্যাটাগরি, Google ঘোষিত বক্তার প্রকৃত বয়স নয়।", 11f, MUT).apply { setPadding(0, dp(6), 0, 0) })
''', 'Voice Studio explanation')

source.write_text(s, encoding='utf-8')
gradle = Path('app/build.gradle.kts')
g = gradle.read_text(encoding='utf-8')
if g.count('versionCode = 63') != 1 or g.count('versionName = "52.0-Major-Screen-Awareness-Welcome"') != 1:
    raise SystemExit('Build53 expected exact Build52 version metadata')
g = g.replace('versionCode = 63', 'versionCode = 64', 1)
g = g.replace('versionName = "52.0-Major-Screen-Awareness-Welcome"', 'versionName = "53.0-Natural-Bengali-Female-Voice"', 1)
gradle.write_text(g, encoding='utf-8')
print('Build53 natural Bengali female voice patch applied')
