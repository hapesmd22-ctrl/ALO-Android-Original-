from pathlib import Path
import re

ROOT = Path(".")
SRC = ROOT / "app/src/main/java/com/alo/app/AloV6.kt"
ENTRY = ROOT / "app/src/main/java/com/alo/app/EntryActivity.kt"
GRADLE = ROOT / "app/build.gradle.kts"

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        print(f"Build92 diagnostic for {label}: expected exactly one anchor, found {n}")
        needles = ("saveSession", "syncRole", "class EntryActivity", "private fun show(", "localAccounts")
        lines = text.splitlines()
        hits = [i for i, line in enumerate(lines) if any(k in line for k in needles)]
        if label == "atomic server-role session handoff":
            ranges = [(225, 320)]
        else:
            ranges = [(max(0, i-3), min(len(lines), i+18)) for i in hits[:12]]
        for lo, hi in ranges:
            print(f"--- source lines {lo+1}-{hi} ---")
            for j in range(lo, hi):
                print(f"{j+1}: {lines[j]}")
        raise SystemExit(f"Build92 {label}: expected exactly one anchor, found {n}")
    return text.replace(old, new, 1)

s = SRC.read_text(encoding="utf-8")
e = ENTRY.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

# Build92 advances exactly one version from the user-validated Build91 baseline.
g = once(g, "versionCode = 102", "versionCode = 103", "versionCode")
g = once(g, 'versionName = "91.0-Living-3D-Particle-Bubble"',
         'versionName = "92.0-Admin-Security-Auth-Guard"', "versionName")

# Remove the obsolete on-device account store. It must never mint a local Admin role.
start = s.find("    private fun localAccounts(): JSONArray = try {")
end = s.find("    private val bubbleAppearanceNames = arrayOf(", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Build92 local-auth block boundary not found; refusing partial removal")
# Remove only the obsolete local-auth methods. Preserve the Build91 Bubble Appearance
# catalog and chooser, which are located immediately after the local-auth block.
s = s[:start] + s[end:]

# MainActivity can only be entered with the Supabase session established by EntryActivity.
# The central show() guard covers every initial and subsequent screen route.
helper = '''    private fun hasSupabaseSession(): Boolean {
        val auth = getSharedPreferences("alo_auth", MODE_PRIVATE)
        val accessToken = auth.getString("access_token", "").orEmpty()
        val authUid = auth.getString("user_id", "").orEmpty()
        val appUid = p.getString("uid", "").orEmpty()
        return p.getBoolean("localSession", false) && accessToken.isNotBlank() &&
            authUid.isNotBlank() && appUid.isNotBlank() && authUid == appUid
    }

    private fun launchSecureEntry() {
        startActivity(Intent(this, EntryActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_NEW_TASK))
        finish()
    }

'''
s = once(s, "    override fun onCreate(b: Bundle?) {", helper + "    override fun onCreate(b: Bundle?) {", "secure entry helper insertion")
s = once(s, "    private fun show(t: String) {",
        "    private fun show(t: String) {\n        if (t == \"auth\" || !hasSupabaseSession()) {\n            launchSecureEntry()\n            return\n        }",
        "fail-closed screen navigation guard")
s, n = re.subn(r'"auth"\s*->\s*authView\(\)\s*;?\s*', "", s)
if n != 1:
    raise SystemExit(f"Build92 local auth screen route: expected one route, found {n}")

# Remove the age-inappropriate private companion mode and its prompt injection.
s, n = re.subn(r'(?m)^\s*row\([^\n]*adminCompanionDialog\(\)[^\n]*\n', "", s)
if n != 1:
    raise SystemExit(f"Build92 private companion settings row: expected one row, found {n}")
def remove_class_member(source, name):
    # Remove exactly one Kotlin member by balanced braces; preserve adjacent helpers.
    pattern = re.compile(r"(?m)^    private fun " + re.escape(name) + r"\s*\(")
    match = pattern.search(source)
    if not match:
        print(f"Build92 diagnostic: private fun {name} not found; already absent")
        return source
    start = match.start()
    brace = source.find("{", match.end())
    equals = source.find("=", match.end())
    newline = source.find("\n", match.end())
    if equals >= 0 and (brace < 0 or equals < brace) and (newline < 0 or equals < newline):
        end = newline if newline >= 0 else len(source)
        return source[:start] + source[end:]
    if brace < 0:
        raise SystemExit(f"Build92 cannot find body for {name}")
    depth = 0
    in_string = False
    escaped = False
    for i in range(brace, len(source)):
        ch = source[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                while end < len(source) and source[end] in " \t":
                    end += 1
                if end < len(source) and source[end] == "\n":
                    end += 1
                return source[:start] + source[end:]
    raise SystemExit(f"Build92 unmatched braces while removing {name}")

# adminCompanionEnabled uses a two-line expression body; remove both lines explicitly.
s, n = re.subn(
    r'(?m)^    private fun adminCompanionEnabled\(\): Boolean =\n        isAdminAccount\(\) && p\.getBoolean\("admin_companion_enabled_" \+ \(p\.getString\("uid", ""\) \?: ""\), false\)\n',
    "", s
)
if n != 1:
    raise SystemExit(f"Build92 admin companion expression member: expected one method, found {n}")
for member in ("adminCompanionPrompt", "adminCompanionDialog"):
    s = remove_class_member(s, member)
if s.count("adminCompanionPrompt() + ") != 2:
    raise SystemExit("Build92 expected two companion prompt injections")
s = s.replace("adminCompanionPrompt() + ", "")

# Keep mood choices age-appropriate and migrate existing saved selections to neutral friend mode.
for mood, label in [("রোমান্টিক", "romantic mood"), ("গার্লফ্রেন্ড", "girlfriend mood")]:
    s, n = re.subn(r'(?m)^\s*"' + mood + r'" to .*\n', "", s)
    if n != 1:
        raise SystemExit(f"Build92 {label}: expected one mood entry, found {n}")
s = s.replace('p.getString("mood", "রোমান্টিক") ?: "রোমান্টিক"', 'p.getString("mood", "বন্ধু") ?: "বন্ধু"')
s = s.replace('p.getString("mood", "রোমান্টিক")', 'p.getString("mood", "বন্ধু")')
s = once(s,
'''        p = getSharedPreferences("alo", MODE_PRIVATE)
''',
'''        p = getSharedPreferences("alo", MODE_PRIVATE)
        if (p.getString("mood", "বন্ধু") in setOf("রোমান্টিক", "গার্লফ্রেন্ড")) {
            p.edit().putString("mood", "বন্ধু").apply()
        }
''',
"legacy mood migration")

# Remove romantic/girlfriend-specific speech routing and Live Voice roleplay direction.
s = once(s, '        val girlfriend = p.getString("mood", "") == "গার্লফ্রেন্ড"\n', "", "remove girlfriend TTS flag")
s = once(s, "        else if (girlfriend) { tts.setSpeechRate(0.96f); tts.setPitch(1.18f) }\n", "", "remove girlfriend TTS pitch")
s = once(s, "            else if (girlfriend) putFloat(TextToSpeech.Engine.KEY_PARAM_VOLUME, 0.92f)\n", "", "remove girlfriend TTS volume")
s = once(s, '        val romantic = mood == "গার্লফ্রেন্ড" || listOf("রোমান্টিক", "ভালোবাসার", "আদর করে", "মিষ্টি করে").any { lower.contains(it) }\n', "", "remove romantic TTS classification")
s = once(s, '            romantic || mood == "রোমান্টিক" -> "বাংলায় নরম, মিষ্টি, স্নেহপূর্ণ ও আন্তরিক স্বরে বলো। কোমল স্বরের ওঠানামা এবং স্বাভাবিক ছোট বিরতি রাখো; অতিরিক্ত নাটকীয় হবে না। "\n', "", "remove romantic TTS style")
s = once(s, '            mood == "গার্লফ্রেন্ড" -> "বাংলাদেশি তরুণীর স্বাভাবিক, উষ্ণ, মিষ্টি ও কাছের মানুষের মতো কণ্ঠে বলো। কথার আবেগ অনুযায়ী যত্নশীল কোমলতা, playful teasing বা হালকা অভিমানের স্বর বদলাবে; একঘেয়ে পড়বে না, স্বাভাবিক ছোট বিরতি ও নরম হাসির আভাস রাখবে। "\n', "", "remove girlfriend TTS style")
s = once(s, '                "গার্লফ্রেন্ড" -> at.setVolume(0.96f)\n', "", "remove girlfriend PCM volume")
s = once(s, '                            if (chosen == "গার্লফ্রেন্ড" && gl) agentSay("বর্তমান Live session-এ পুরো নির্দেশনা নিতে Live বন্ধ করে আবার চালু করো।")\n', "", "remove girlfriend Live notification")
s, n = re.subn(r'(?m)^\s*val girlfriendDirection = .*\n', "", s)
if n != 1:
    raise SystemExit(f"Build92 remove Live companion direction: expected one line, found {n}")
s, n = re.subn(r'(?m)^\s*"রোমান্টিক", "গার্লফ্রেন্ড" -> .*\n', "", s)
if n != 1:
    raise SystemExit(f"Build92 remove Live romantic voice branch: expected one line, found {n}")
s = once(s, "        val instruction = baseInstruction + ghostDirection + girlfriendDirection + moodVoiceDirection",
        "        val instruction = baseInstruction + ghostDirection + moodVoiceDirection",
        "remove Live companion direction assembly")
s = once(s,
'''            "মুড বদলাতে [[mood:গার্লফ্রেন্ড]] / [[mood:বন্ধু]] / [[mood:রাগী]] / [[mood:রোমান্টিক]] ব্যবহার করবে। UI-ও Live Voice থেকে নিয়ন্ত্রণ করবে:''',
'''            "মুড বদলাতে [[mood:বন্ধু]] / [[mood:হাসিখুশি]] / [[mood:মন খারাপ]] / [[mood:অভিমানী]] / [[mood:রাগী]] / [[mood:ফিসফিসে ভূত]] ব্যবহার করবে। UI-ও Live Voice থেকে নিয়ন্ত্রণ করবে:''',
"mood prompt restrictions")

# Lock the unused legacy Realtime Database first-claim Admin rule.
rules_path = Path("database.rules.json")
if rules_path.exists():
    rules = rules_path.read_text(encoding="utf-8")
    rules = once(rules,
''' "adminUid": {
      ".read": "auth != null",
      ".write": "auth != null && !data.exists() && newData.isString() && newData.val() == auth.uid",
      ".validate": "newData.isString()"
    },'''.lstrip(),
''' "adminUid": {
      ".read": false,
      ".write": false,
      ".validate": "newData.isString()"
    },'''.lstrip(),
"legacy first-claim Admin lock")
    rules_path.write_text(rules, encoding="utf-8")

# EntryActivity: validate the server profile role before setting the app's authenticated-session flag.
old = '''    private fun saveSession(j: JSONObject) {
        val access = j.optString("access_token")
        val refresh = j.optString("refresh_token")
        val user = j.optJSONObject("user")
        if (access.isBlank()) throw Exception("লগইন সেশন অসম্পূর্ণ: Access Token পাওয়া যায়নি।")
        val userId = user?.optString("id").orEmpty()
        val sessionEmail = user?.optString("email").orEmpty()
        if (userId.isBlank() || sessionEmail.isBlank()) throw Exception("লগইন সেশনে ব্যবহারকারীর পরিচয় পাওয়া যায়নি।")
        try {
            AloAuthTokenStore.put(this, prefs, "access_token", access)
            AloAuthTokenStore.put(this, prefs, "refresh_token", refresh)
            if (!prefs.edit()
                .putString("user_id", userId)
                .putString("email", sessionEmail)
                .commit()) {
                throw IllegalStateException("Session metadata write failed")
            }
        } catch (e: Exception) {
            AloAuthTokenStore.clear(this, prefs)
            prefs.edit().remove("user_id").remove("email").commit()
            throw Exception("সেশন নিরাপদে সংরক্ষণ করা যায়নি। আবার লগইন করো।", e)
        }
        val email = user?.optString("email").orEmpty()
        val appPrefs = getSharedPreferences("alo", MODE_PRIVATE)
        val serverRole = user?.optJSONObject("app_metadata")?.optString("role").orEmpty()
        val role = if (serverRole == "admin") "admin" else "user"
        val editor = appPrefs.edit()
            .putBoolean("localSession", true)
            .putString("uid", user?.optString("id").orEmpty())
            .putString("email", email)
            .putString("role", role)
        if ((appPrefs.getString("name", "") ?: "").isBlank()) {
            editor.putString("name", email.substringBefore("@").ifBlank { "বন্ধু" })
        }
        editor.apply()
        syncRole(j)
    }

    private fun syncRole(session: JSONObject) {'''
new = '''    private fun saveSession(j: JSONObject) {
        val access = j.optString("access_token")
        val refresh = j.optString("refresh_token").ifBlank {
            AloAuthTokenStore.get(this, prefs, "refresh_token").orEmpty()
        }
        val user = j.optJSONObject("user")
        if (access.isBlank()) throw Exception("লগইন সেশন অসম্পূর্ণ: Access Token পাওয়া যায়নি।")
        val userId = user?.optString("id").orEmpty()
        val sessionEmail = user?.optString("email").orEmpty()
        if (userId.isBlank() || sessionEmail.isBlank()) throw Exception("লগইন সেশনে ব্যবহারকারীর পরিচয় পাওয়া যায়নি।")
        try {
            AloAuthTokenStore.put(this, prefs, "access_token", access)
            AloAuthTokenStore.put(this, prefs, "refresh_token", refresh)
            if (!prefs.edit()
                .putString("user_id", userId)
                .putString("email", sessionEmail)
                .commit()) {
                throw IllegalStateException("Session metadata write failed")
            }
        } catch (e: Exception) {
            AloAuthTokenStore.clear(this, prefs)
            prefs.edit().remove("user_id").remove("email").commit()
            throw Exception("সেশন নিরাপদে সংরক্ষণ করা যায়নি। আবার লগইন করো।", e)
        }

        // Server role verification must finish before MainActivity receives an active session.
        val role = try {
            syncRole(j)
        } catch (e: Exception) {
            getSharedPreferences("alo", MODE_PRIVATE).edit()
                .putBoolean("localSession", false).remove("uid").remove("email").remove("role").apply()
            throw e
        }
        val email = user?.optString("email").orEmpty()
        val appPrefs = getSharedPreferences("alo", MODE_PRIVATE)
        val editor = appPrefs.edit()
            .putBoolean("localSession", true)
            .putString("uid", userId)
            .putString("email", email)
            .putString("role", role)
        if ((appPrefs.getString("name", "") ?: "").isBlank()) {
            editor.putString("name", email.substringBefore("@").ifBlank { "বন্ধু" })
        }
        editor.apply()
    }

    private fun syncRole(session: JSONObject): String {'''
e = once(e, old, new, "atomic server-role session handoff")
e = once(e,
'''        getSharedPreferences("alo", MODE_PRIVATE).edit().putString("role", trustedRole).apply()
    }
''',
'''        return trustedRole
    }
''',
"return verified server role")

# Update Build Studio to target this exact Build92 branch and artifact.
pipeline = Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt")
if pipeline.exists():
    p = pipeline.read_text(encoding="utf-8")
    p = once(p, 'internal const val BRANCH="alo-build-91-secure-settings-living-3d-bubble"',
             'internal const val BRANCH="alo-build-92-auth-admin-email-alert"', "Build Studio branch")
    p = once(p, "ALO-Build91-Living-3D-Particle-Bubble-APK",
             "ALO-Build92-Admin-Security-Auth-Guard-APK", "Build Studio artifact selector")
    pipeline.write_text(p, encoding="utf-8")

activity = Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
if activity.exists():
    a = activity.read_text(encoding="utf-8")
    a = once(a, 'DISPLAY_NAME,"ALO-Build91-Living-3D-Particle-Bubble.apk"',
             'DISPLAY_NAME,"ALO-Build92-Admin-Security-Auth-Guard.apk"', "Build Studio download filename")
    a = once(a, "Build91 APK Download সম্পন্ন", "Build92 APK Download সম্পন্ন", "Build Studio completion label")
    a = once(a, "versionCode==102L", "versionCode==103L", "Build Studio versionCode verifier")
    a = once(a, "91.0-Living-3D-Particle-Bubble", "92.0-Admin-Security-Auth-Guard", "Build Studio versionName verifier")
    a = once(a, "alo-build91-verify.apk", "alo-build92-verify.apk", "Build Studio temp filename")
    activity.write_text(a, encoding="utf-8")

SRC.write_text(s, encoding="utf-8")
ENTRY.write_text(e, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build92: removed local first-user Admin path, made Supabase role handoff fail-closed, and disabled age-inappropriate companion modes.")
