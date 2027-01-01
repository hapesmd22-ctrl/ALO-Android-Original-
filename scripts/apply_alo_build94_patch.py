from pathlib import Path

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build94 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

main_path = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle_path = Path("app/build.gradle.kts")
main = main_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

# Build92 introduced encrypted token storage, but its new MainActivity guard
# still queried the legacy plaintext preference. Read through the same
# Keystore-backed store used by EntryActivity and the Admin check.
main = once(
    main,
    '        val accessToken = auth.getString("access_token", "").orEmpty()',
    '        val accessToken = AloAuthTokenStore.get(this, auth, "access_token").orEmpty()',
    "MainActivity encrypted access-token read"
)

gradle = once(gradle, "versionCode = 104", "versionCode = 105", "versionCode")
gradle = once(
    gradle,
    'versionName = "93.0-Startup-Admin-Guard-Fix"',
    'versionName = "94.0-Encrypted-Session-Guard-Fix"',
    "versionName"
)

main_path.write_text(main, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("Build94: MainActivity session guard now reads the Keystore-encrypted access token.")
