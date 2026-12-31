from pathlib import Path
import re

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build82 {label}: expected one anchor, found {count}")
    return text.replace(old, new, 1)

# Version identity: Build81 remains the parent; Build82 is strictly additive.
g = Path("app/build.gradle.kts")
s = g.read_text(encoding="utf-8")
s = once(s, "versionCode = 92", "versionCode = 93", "versionCode")
s = once(s, 'versionName = "81.0-Full-Voice-App-Game-Studio"',
         'versionName = "82.0-Final-Voice-Development-Studio"', "versionName")
g.write_text(s, encoding="utf-8")

# Point the in-app build monitor at this exact Build82 branch and artifact.
p = Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt")
s = p.read_text(encoding="utf-8")
s = once(s, 'internal const val BRANCH="alo-build-81-full-voice-app-game-studio"',
         'internal const val BRANCH="alo-build-82-final-voice-development-studio"', "build branch")
s = once(s, 'ALO-Build-81-Full-Voice-App-Game-Studio-APK',
         'ALO-Build-82-Final-Voice-Development-Studio-APK', "artifact lookup")
p.write_text(s, encoding="utf-8")

a = Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
s = a.read_text(encoding="utf-8")
s = once(s, "require(versionCode==92L)", "require(versionCode==93L)", "APK versionCode verifier")
s = once(s, 'require(info.versionName=="81.0-Full-Voice-App-Game-Studio")',
         'require(info.versionName=="82.0-Final-Voice-Development-Studio")', "APK versionName verifier")
s = s.replace("ALO-Build81-Full-Voice-App-Game-Studio.apk",
              "ALO-Build82-Final-Voice-Development-Studio.apk")
s = s.replace("Build80 APK Download সম্পন্ন", "Build82 APK Download সম্পন্ন")
s = s.replace("Build80 APK artifact পাওয়া যায়নি", "Build82 APK artifact পাওয়া যায়নি")
a.write_text(s, encoding="utf-8")

# Move the user-project workflow to the new release branch.
wf = Path(".github/workflows/alo-user-project-build.yml")
s = wf.read_text(encoding="utf-8")
s = once(s, "branches: [alo-build-81-full-voice-app-game-studio]",
         "branches: [alo-build-82-final-voice-development-studio]", "user project workflow branch")
wf.write_text(s, encoding="utf-8")

# Add bounded voice-first multi-file project creation and editing tools.
src = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = src.read_text(encoding="utf-8")
decl = r'''{"name":"create_project","description":"ব্যবহারকারী App, Website বা Game তৈরি করতে চাইলে প্রথমে প্রয়োজনীয় সংক্ষিপ্ত পরিকল্পনা জানাও এবং স্পষ্ট সম্মতি নাও। সম্মতি পাওয়ার পর project workspace-এ starter project তৈরি করো। user_confirmed অবশ্যই true হতে হবে। supported kind: website, web_app, game_2d, android_app।","parameters":{"type":"OBJECT","properties":{"title":{"type":"STRING"},"kind":{"type":"STRING","enum":["website","web_app","game_2d","android_app"]},"user_confirmed":{"type":"BOOLEAN"}},"required":["title","kind","user_confirmed"]}},
{"name":"write_project_files","description":"আগে তৈরি করা project-এর একাধিক source file তৈরি বা সম্পাদনা করে। প্রতিটি path ও সম্পূর্ণ file content দাও। ব্যবহারকারীকে file plan দেখিয়ে স্পষ্ট সম্মতি নেওয়ার পর user_confirmed=true দেবে। আগে থেকে থাকা file overwrite করতে আলাদা allow_overwrite=true এবং স্পষ্ট overwrite সম্মতি দরকার। Secret, API key, password, keystore বা private তথ্য কখনো লিখবে না। সর্বোচ্চ ২০টি file ও মোট ৫ MB।","parameters":{"type":"OBJECT","properties":{"slug":{"type":"STRING"},"files":{"type":"ARRAY","items":{"type":"OBJECT","properties":{"path":{"type":"STRING"},"content":{"type":"STRING"}},"required":["path","content"]}},"user_confirmed":{"type":"BOOLEAN"},"allow_overwrite":{"type":"BOOLEAN"}},"required":["slug","files","user_confirmed","allow_overwrite"]}},
'''
s = once(s, '{"name":"phone_do","description":',
         decl + '{"name":"phone_do","description":', "voice project tool declarations")

handler_anchor = '            "list_apps" -> apps().joinToString(", ") { it.first }.take(1500)'
handler_add = r'''            "create_project" -> {
                if (!args.optBoolean("user_confirmed", false)) "Project তৈরি করা হয়নি: আগে ব্যবহারকারীর স্পষ্ট সম্মতি নিতে হবে।"
                else {
                    val title = args.optString("title").trim().take(100)
                    val kind = args.optString("kind")
                    require(title.isNotBlank()) { "Project-এর নাম প্রয়োজন" }
                    require(kind in listOf("website", "web_app", "game_2d", "android_app")) { "Project type সমর্থিত নয়" }
                    val base = title.lowercase(java.util.Locale.ROOT)
                        .replace(Regex("[^a-z0-9_-]+"), "-").trim('-').take(36).ifBlank { "alo-project" }
                    val slug = base + "-" + (System.currentTimeMillis() % 1000000L)
                    val meta = AloProjectWorkspace.create(this, title, slug, kind)
                    JSONObject().put("ok", true).put("title", title).put("slug", slug)
                        .put("kind", kind).put("files", JSONArray(AloProjectWorkspace.files(this, slug)))
                        .put("message", "Project workspace তৈরি হয়েছে; এখন file generation করা যাবে।").toString()
                }
            }
            "write_project_files" -> {
                if (!args.optBoolean("user_confirmed", false)) "File লেখা হয়নি: আগে file plan দেখিয়ে স্পষ্ট সম্মতি নিতে হবে।"
                else {
                    val slug = args.optString("slug")
                    val files = args.optJSONArray("files") ?: error("files array প্রয়োজন")
                    val overwrite = args.optBoolean("allow_overwrite", false)
                    require(files.length() in 1..20) { "একবারে ১–২০টি file লেখা যাবে" }
                    val existing = AloProjectWorkspace.files(this, slug).toSet()
                    val seen = HashSet<String>()
                    var total = 0L
                    val written = JSONArray()
                    for (i in 0 until files.length()) {
                        val item = files.getJSONObject(i)
                        val path = item.getString("path").trim()
                        val content = item.getString("content")
                        require(seen.add(path)) { "একই path একবারের বেশি দেওয়া যাবে না: $path" }
                        val lower = path.lowercase(java.util.Locale.ROOT)
                        require(listOf(".env", ".jks", ".keystore", ".p12", ".pfx", "secrets.json", "google-services.json")
                            .none { lower == it || lower.endsWith("/" + it) || lower.endsWith(it) }) {
                            "Secret/config file তৈরি করা যাবে না: $path"
                        }
                        if (path in existing && !overwrite) error("আগের file overwrite করার জন্য আলাদা সম্মতি প্রয়োজন: $path")
                        total += content.toByteArray(Charsets.UTF_8).size
                        require(total <= 5L * 1024L * 1024L) { "একবারে মোট ৫ MB সীমা" }
                        val hash = AloProjectWorkspace.write(this, slug, path, content)
                        written.put(JSONObject().put("path", path).put("sha256", hash))
                    }
                    JSONObject().put("ok", true).put("slug", slug).put("written", written)
                        .put("fileCount", files.length()).put("message", "File workspace-এ সংরক্ষিত হয়েছে; build এখনো চালানো হয়নি।").toString()
                }
            }
'''
s = once(s, handler_anchor, handler_add + handler_anchor, "voice project tool handlers")

# Keep Live Voice project actions approval-gated and non-romantic.
s = once(s,
    'val instruction = baseInstruction + ghostDirection + girlfriendDirection + moodVoiceDirection',
    'val instruction = baseInstruction + ghostDirection + girlfriendDirection + moodVoiceDirection + "\\n\\nPROJECT WORKFLOW: For app, website or game requests, clarify only essential missing details, present a short file plan, and obtain explicit user approval before creating a project or writing files. Use create_project only after approval, then write_project_files with user_confirmed=true. Never overwrite existing files unless the user separately approves overwrite. Never claim a file was saved unless the tool response confirms it. Never publish source to public GitHub or start a build without a separate explicit confirmation. Keep the assistant supportive and non-romantic; do not roleplay as a romantic partner or girlfriend."',
    "voice project and safety instructions")
src.write_text(s, encoding="utf-8")
print("Build82 version, branch routing, voice multi-file project tools and approval gates applied")
