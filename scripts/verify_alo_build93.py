from pathlib import Path

entry = Path("app/src/main/java/com/alo/app/EntryActivity.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")

checks = {
    "Build93 versionCode": "versionCode = 104" in gradle,
    "Build93 versionName": 'versionName = "93.0-Startup-Admin-Guard-Fix"' in gradle,
    "bounded Supabase connection/read timeouts": entry.count("c.connectTimeout = 4000; c.readTimeout = 6000") == 2,
    "network failure no longer clears saved session": 'else showLogin("সেশন যাচাই করা যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার লগইন করো। তোমার সংরক্ষিত সেশন মুছে ফেলা হয়নি।")' in entry,
    "server role checked before active session": "private fun syncRole(session: JSONObject): String" in entry and entry.index("val role = try {") < entry.index('.putBoolean("localSession", true)'),
    "Admin restricted to fixed Gmail": 'authEmail.equals("mdhapes60@gmail.com", ignoreCase = true)' in entry and 'userId == "9073839e-db71-4c6f-8242-c7cfb96dde35"' in entry,
    "no local account/Admin creation": "localAccounts()" not in main and "accounts.length() == 0" not in main,
    "session guard preserved": "private fun hasSupabaseSession(): Boolean" in main and "authUid == appUid" in main,
    "Build91 3D particle bubble preserved": "private fun draw3DVideoParticleBubble(" in main and "val count = 168" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build93 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build93 verification failed")
