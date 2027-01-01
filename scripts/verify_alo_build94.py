from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
entry = Path("app/src/main/java/com/alo/app/EntryActivity.kt").read_text(encoding="utf-8")

start = main.find("    private fun hasSupabaseSession(): Boolean {")
end = main.find("\n    private fun launchSecureEntry()", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Build94 session guard block not found")
guard = main[start:end]

checks = {
    "Build94 versionCode 105": "versionCode = 105" in gradle,
    "Build94 versionName": 'versionName = "94.0-Encrypted-Session-Guard-Fix"' in gradle,
    "session guard reads encrypted token through Keystore store": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in guard,
    "session guard no longer reads legacy plaintext access token": 'auth.getString("access_token"' not in guard,
    "session guard validates authenticated UID": "authUid.isNotBlank()" in guard and "authUid == appUid" in guard,
    "EntryActivity uses encrypted token store": 'AloAuthTokenStore.get(this, prefs, "access_token")' in entry,
    "Admin check still uses encrypted token store": 'AloAuthTokenStore.get(this, auth, "access_token").orEmpty()' in main,
    "Build91 3D particle bubble preserved": "private fun draw3DVideoParticleBubble(" in main and "val count = 168" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build94 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build94 verification failed")
