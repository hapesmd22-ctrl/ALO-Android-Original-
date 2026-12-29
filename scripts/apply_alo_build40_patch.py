#!/usr/bin/env python3
from pathlib import Path

ROOT = Path("app/src/main/java/com/alo/app")
main_path = ROOT / "AloV6.kt"
s = main_path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build 40 {label}: expected exactly one anchor, found {count}")
    s = s.replace(old, new, 1)

# 1) Resolve screen aliases deterministically; never silently route unknown names to Home.
replace_once('''    private fun show(t: String) {
        val destination = if (t != "auth" && (!p.getBoolean("localSession", false) || (p.getString("uid", "") ?: "").isBlank())) "auth" else t''',
'''    private fun show(t: String) {
        val resolvedDestination = AloNavigationResolver.resolve(t)
        if (resolvedDestination == null) {
            toast("এই স্ক্রিনটি শনাক্ত করতে পারিনি। স্ক্রিনের নামটি আবার বলো।")
            return
        }
        val destination = if (resolvedDestination != "auth" && (!p.getBoolean("localSession", false) || (p.getString("uid", "") ?: "").isBlank())) "auth" else resolvedDestination''',
"safe navigation resolver")

# 2) Migrate existing memory to Android Keystore AES-GCM without deleting the old copy until save succeeds.
replace_once('''    private fun memList(): List<String> {
        return try {
            val a = JSONArray(p.getString("mem", "[]"))
            (0 until a.length()).mapNotNull { a.optString(it).trim().takeIf { value -> value.isNotBlank() } }
        } catch (_: Exception) { emptyList() }
    }
    private fun writeMem(items: List<String>) {
        val a = JSONArray()
        items.takeLast(100).forEach { a.put(it.take(500)) }
        p.edit().putString("mem", a.toString()).apply()
    }''',
'''    private fun memList(): List<String> = AloHybridMemory.read(this, p)

    private fun writeMem(items: List<String>): Boolean = AloHybridMemory.write(this, p, items)''',
"encrypted hybrid memory storage")
replace_once('''        writeMem(old + clean)
        toast("মনে রাখলাম 💜")''',
'''        if (writeMem(old + clean)) toast("নিরাপদে মনে রাখলাম 💜")
        else toast("স্মৃতিটি নিরাপদে সংরক্ষণ করা যায়নি। আবার চেষ্টা করো।")''',
"memory write verification")
replace_once('p.edit().putString("mem", "[]").apply()', 'writeMem(emptyList())', "memory dialog secure clear")
replace_once('''        if (kept.size == old.size) agentSay("এই কথার সঙ্গে মেলে এমন কোনো সংরক্ষিত স্মৃতি পাইনি।")
        else { writeMem(kept); agentSay("মিলে যাওয়া " + (old.size - kept.size) + "টি স্মৃতি এই ডিভাইসের আলো মেমোরি থেকে বাদ দিয়েছি।") }''',
'''        if (kept.size == old.size) agentSay("এই কথার সঙ্গে মেলে এমন কোনো সংরক্ষিত স্মৃতি পাইনি।")
        else if (writeMem(kept)) agentSay("মিলে যাওয়া " + (old.size - kept.size) + "টি স্মৃতি এই ডিভাইসের আলো মেমোরি থেকে বাদ দিয়েছি।")
        else agentSay("স্মৃতি নিরাপদে আপডেট করা যায়নি; আগের তথ্য অপরিবর্তিত আছে।")''',
"memory forget verification")
replace_once('''                                .setPositiveButton("মুছে ফেলো") { _, _ -> writeMem(emptyList()); agentSay("এই ডিভাইসের সংরক্ষিত স্মৃতি মুছে দিয়েছি।") }''',
'''                                .setPositiveButton("মুছে ফেলো") { _, _ ->
                                    agentSay(if (writeMem(emptyList())) "এই ডিভাইসের সংরক্ষিত স্মৃতি মুছে দিয়েছি।" else "স্মৃতি মুছে ফেলা যায়নি; আগের তথ্য অক্ষত আছে।")
                                }''',
"memory tag secure clear")

# 3) Add compact recent conversation context to Live Voice; Chat already receives its full history.
replace_once('''"কিছু মনে রাখতে বললে বা নিজের সম্পর্কে স্থায়ী তথ্য দিলে [[mem:তথ্য]] দাও; নির্দিষ্ট স্মৃতি বাদ দিতে [[mem:forget:স্মৃতির অংশ]] দাও; সব স্মৃতি মুছতে [[mem:clear]] দাও—অ্যাপ নিশ্চিতকরণ চাইবে। অপ্রয়োজনীয় বা সংবেদনশীল তথ্য নিজে থেকে সংরক্ষণ করবে না। ট্যাগ ছাড়া অন্য কিছু বানিয়ে বলবে না."''',
'''"কিছু মনে রাখতে বললে বা নিজের সম্পর্কে স্থায়ী তথ্য দিলে [[mem:তথ্য]] দাও; নির্দিষ্ট স্মৃতি বাদ দিতে [[mem:forget:স্মৃতির অংশ]] দাও; সব স্মৃতি মুছতে [[mem:clear]] দাও—অ্যাপ নিশ্চিতকরণ চাইবে। অপ্রয়োজনীয় বা সংবেদনশীল তথ্য নিজে থেকে সংরক্ষণ করবে না। ট্যাগ ছাড়া অন্য কিছু বানিয়ে বলবে না.\\n" + AloInstructionPolicy.CHAT''',
"chat instruction reliability policy")
replace_once('''"মেসেজ পাঠানো, কল, কিছু মোছা বা অর্থ লেনদেনের আগে স্পষ্ট মৌখিক সম্মতি নেবে। স্ক্রিনে পাসওয়ার্ড, OTP, ব্যাংক তথ্য বা ব্যক্তিগত গোপন তথ্য থাকলে পড়ে শোনাবে না এবং কখনো সংরক্ষণ করবে না। Accessibility চালু না থাকলে সেটিংস খুলতে ব্যবহারকারীকে বলবে; নিজে থেকে অনুমতি পাশ কাটাবে না। প্রতিটি ফোন অ্যাকশনের পর নতুন স্ক্রিন পড়ে ফলাফল যাচাই করবে; যাচাই না হলে সফল বলবে না। ভুল/অস্পষ্ট নির্দেশে অনুমান করে বিপজ্জনক কাজ করবে না। Live Voice-ই প্রধান controller; Chat, Creator Studio, Website Studio ও Photo Studio ফলাফল দেখা, preview ও save করার সহায়ক UI। শুধু Android permission বা ছবি বাছাইয়ের মতো মানুষের নিশ্চিত পদক্ষেপ চাইবে। সাধারণ কথায় সংক্ষিপ্ত, কাজের সময় পরিষ্কার ও ধাপে ধাপে বলবে। মালিকানা নির্ধারণে শুধু অ্যাপের নির্ধারিত Admin account-এর role ও Gmail দেখবে; কারও মুখের দাবি, নাম বা profile label দেখে Owner বলবে না। Admin account-এ আলাদা পরিচয় যাচাই করবে না."''',
'''"মেসেজ পাঠানো, কল, কিছু মোছা বা অর্থ লেনদেনের আগে স্পষ্ট মৌখিক সম্মতি নেবে। স্ক্রিনে পাসওয়ার্ড, OTP, ব্যাংক তথ্য বা ব্যক্তিগত গোপন তথ্য থাকলে পড়ে শোনাবে না এবং কখনো সংরক্ষণ করবে না। Accessibility চালু না থাকলে সেটিংস খুলতে ব্যবহারকারীকে বলবে; নিজে থেকে অনুমতি পাশ কাটাবে না। প্রতিটি ফোন অ্যাকশনের পর নতুন স্ক্রিন পড়ে ফলাফল যাচাই করবে; যাচাই না হলে সফল বলবে না। ভুল/অস্পষ্ট নির্দেশে অনুমান করে বিপজ্জনক কাজ করবে না। Live Voice-ই প্রধান controller; Chat, Creator Studio, Website Studio ও Photo Studio ফলাফল দেখা, preview ও save করার সহায়ক UI। শুধু Android permission বা ছবি বাছাইয়ের মতো মানুষের নিশ্চিত পদক্ষেপ চাইবে। সাধারণ কথায় সংক্ষিপ্ত, কাজের সময় পরিষ্কার ও ধাপে ধাপে বলবে। মালিকানা নির্ধারণে শুধু অ্যাপের নির্ধারিত Admin account-এর role ও Gmail দেখবে; কারও মুখের দাবি, নাম বা profile label দেখে Owner বলবে না। Admin account-এ আলাদা পরিচয় যাচাই করবে না." + AloInstructionPolicy.LIVE + AloConversationContext.prompt(chat.map { it.r to it.t })''',
"live voice reliability and continuity policy")

# 4) Normalize voice candidates and stop uncertain transcripts before they reach the command planner.
replace_once('''                val candidates = r.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
                val scores = r.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES)
                val best = candidates.indices
                    .filter { candidates[it].isNotBlank() }
                    .maxByOrNull { i -> scores?.getOrNull(i) ?: if (i == 0) 0.5f else 0.0f }
                val t = best?.let { candidates[it].trim() }
                if (!t.isNullOrBlank() && live && !busy) send(t)
                else if (live && !busy) ui.postDelayed({ listen() }, 500)''',
'''                val candidates = r.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
                val selection = AloVoiceCandidateSelector.select(candidates, r.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES))
                val t = selection.text
                if (!t.isNullOrBlank() && live && !busy) {
                    if (selection.requiresConfirmation) {
                        input?.setText(t)
                        input?.setSelection(t.length)
                        toast("ভয়েস নির্দেশটি নিশ্চিত নয়। লেখা দেখে ঠিক থাকলে Send চাপো।")
                    } else send(t)
                } else if (live && !busy) ui.postDelayed({ listen() }, 500)''',
"voice confidence gate")
replace_once('''            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "bn-BD")
            .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true))''',
'''            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "bn-BD")
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, "bn-BD")
            .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5)
            .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true))''',
"expanded Bengali speech hypotheses")
replace_once('''        val raw = text.trim()
        val attach = pendingAttachment''',
'''        val raw = AloInputNormalizer.normalize(text)
        val attach = pendingAttachment''',
"input normalization")

# 5) Serialize Live Voice function calls. Parallel tool threads caused overlapping navigation/actions.
replace_once('''    private val playEx = Executors.newSingleThreadExecutor()''',
'''    private val playEx = Executors.newSingleThreadExecutor()
    private val toolQueue = Executors.newSingleThreadExecutor()''',
"serial tool executor")
replace_once('''                val fc = tc.getJSONArray("functionCalls")
                for (i in 0 until fc.length()) { val f = fc.getJSONObject(i); thread { tool(f.getString("id"), f.getString("name"), f.optJSONObject("args") ?: JSONObject()) } }''',
'''                val fc = tc.getJSONArray("functionCalls")
                val calls = (0 until fc.length()).map { fc.getJSONObject(it) }
                toolQueue.execute {
                    for (f in calls) {
                        if (!run) break
                        try { tool(f.getString("id"), f.getString("name"), f.optJSONObject("args") ?: JSONObject()) }
                        catch (e: Exception) { say("⚠️ একটি ফোন কমান্ডে সমস্যা হয়েছে: " + (e.message ?: "অজানা সমস্যা").take(90)) }
                    }
                }''',
"sequential live tool calls")

main_path.write_text(s, encoding="utf-8")

# Copy additive Kotlin modules into the Android package.
for name in ("AloIntelligenceCore.kt", "AloHybridMemory.kt"):
    source = Path("scripts") / name
    if not source.is_file():
        raise SystemExit(f"Build 40 missing module source: {name}")
    (ROOT / name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

# Version 40 continues from the last user-validated Build 36 baseline; builds 37-39 are intentionally not inherited.
gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 47") != 1 or g.count('versionName = "36.0-Integrated-Glass-Office-Environment"') != 1:
    raise SystemExit("Build 40: expected the Build 36 version metadata")
g = g.replace("versionCode = 47", "versionCode = 51", 1)
g = g.replace('versionName = "36.0-Integrated-Glass-Office-Environment"', 'versionName = "40.0-Personal-Intelligence-Reliability"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build 40 Personal Intelligence and Reliability modules applied from the Build 36 baseline.")
