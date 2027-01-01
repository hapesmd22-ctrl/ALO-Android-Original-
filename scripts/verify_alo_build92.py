from pathlib import Path

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
ENTRY = Path("app/src/main/java/com/alo/app/EntryActivity.kt")
GRADLE = Path("app/build.gradle.kts")
PIPELINE = Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt")
ACTIVITY = Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
RULES = Path("database.rules.json")
for path in (SRC, ENTRY, GRADLE, PIPELINE, ACTIVITY, RULES):
    if not path.is_file():
        raise SystemExit(f"Build92 required source file missing: {path}")

s = SRC.read_text(encoding="utf-8")
e = ENTRY.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")
p = PIPELINE.read_text(encoding="utf-8")
a = ACTIVITY.read_text(encoding="utf-8")
rules = RULES.read_text(encoding="utf-8")

checks = {
    "versionCode 103": "versionCode = 103" in g,
    "Build92 versionName": 'versionName = "92.0-Admin-Security-Auth-Guard"' in g,
    "package identity preserved": 'applicationId = "com.alo.app"' in g,
    "old local account store removed": all(x not in s for x in ("localAccounts()", "localPasswordHash(", "authView()", "authFlow(")),
    "first local account cannot become Admin": "প্রথম Account Admin" not in s and "accounts.length() == 0" not in s,
    "MainActivity requires Supabase session": "private fun hasSupabaseSession(): Boolean" in s and "accessToken.isNotBlank()" in s and "authUid == appUid" in s,
    "unauthenticated startup redirects to EntryActivity": 'if (t == "auth" || !hasSupabaseSession())' in s and "launchSecureEntry()" in s,
    "navigation also fails closed": 'if (t == "auth" || !hasSupabaseSession())' in s,
    "EntryActivity role check precedes active app session": "private fun syncRole(session: JSONObject): String" in e and e.index("val role = try {") < e.index('.putBoolean("localSession", true)'),
    "session role is sourced from alo_profiles": "/rest/v1/alo_profiles" in e and 'optString("role")' in e,
    "failed role verification clears app session": '.putBoolean("localSession", false).remove("uid").remove("email").remove("role")' in e,
    "refresh token survives user-info refresh": 'j.optString("refresh_token").ifBlank {\n            AloAuthTokenStore.get(this, prefs, "refresh_token").orEmpty()\n        }' in e and 'AloAuthTokenStore.put(this, prefs, "refresh_token", refresh)' in e,
    "Admin role requires server-verified role and fixed Admin identity": 'isFixedAdmin' in e and 'serverRole == "admin"' in e and 'mdhapes60@gmail.com' in e,
    "private companion feature not shipped": "adminCompanion" not in s and "Secret Admin Companion" not in s,
    "age-inappropriate roleplay mood modes removed": '"রোমান্টিক" to' not in s and '"গার্লফ্রেন্ড" to' not in s and '[[mood:গার্লফ্রেন্ড]]' not in s and '[[mood:রোমান্টিক]]' not in s,
    "legacy mood preferences safely migrated": 'setOf("রোমান্টিক", "গার্লফ্রেন্ড")' in s and 'putString("mood", "বন্ধু")' in s,
    "Build91 3D renderer preserved": "private fun draw3DVideoParticleBubble(" in s and "val count = 168" in s and "postInvalidateDelayed(33L)" in s,
    "Bubble touch interaction preserved": "AloWaterBubbleView" in s and "onTouchEvent" in s,
    "premium SFX preserved": "R.raw.alo_sfx_click" in s and "android.media.SoundPool" in s,
    "Live conversation preserved": "liveConversationView()" in s,
    "Creator Studio preserved": "studioView()" in s,
    "Build Studio targets Build92 branch": 'BRANCH="alo-build-92-auth-admin-email-alert"' in p,
    "Build Studio selects Build92 artifact": "ALO-Build92-Admin-Security-Auth-Guard-APK" in p,
    "Build Studio validates Build92 metadata": "versionCode==103L" in a and "92.0-Admin-Security-Auth-Guard" in a,
    "Build Studio download name is Build92": "ALO-Build92-Admin-Security-Auth-Guard.apk" in a,
    "persistent signing certificate preserved": "0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac" in a,
    "legacy Firebase first-claim Admin write disabled": '"adminUid": {' in rules and '".write": false' in rules and "!data.exists()" not in rules,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build92 source verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build92 verification failed")
