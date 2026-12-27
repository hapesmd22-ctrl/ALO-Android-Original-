#!/usr/bin/env python3
"""Static regression checks for the patched ALO security build."""
from pathlib import Path

def read(path: str) -> str:
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"Missing expected file: {path}")
    return p.read_text(encoding="utf-8")

def require(source: str, needle: str, label: str) -> None:
    if needle not in source:
        raise SystemExit(f"Security verification failed: {label}")

entry = read("app/src/main/java/com/alo/app/EntryActivity.kt")
main = read("app/src/main/java/com/alo/app/AloV6.kt")
store = read("app/src/main/java/com/alo/app/AloAuthTokenStore.kt")
manifest = read("app/src/main/AndroidManifest.xml")
backup = read("app/src/main/res/xml/alo_backup_rules.xml")
transfer = read("app/src/main/res/xml/alo_data_extraction_rules.xml")

for needle, label in [
    ('KeyStore.getInstance("AndroidKeyStore")', "Android Keystore-backed token key"),
    ('Cipher.getInstance("AES/GCM/NoPadding")', "AES-GCM token encryption"),
    ('setRandomizedEncryptionRequired(true)', "randomized encryption"),
    ('"alo_supabase_session_v1"', "dedicated session key alias"),
    ('"alo_auth_secure"', "dedicated encrypted token preferences"),
    ('"Incomplete encrypted token"', "truncated token detection"),
    ('"cleanup_failed"', "legacy plaintext cleanup failure detection"),
]:
    require(store, needle, label)

require(entry, 'AloAuthTokenStore.get(this, prefs, "access_token")', "encrypted access-token read")
require(entry, 'AloAuthTokenStore.get(this, prefs, "refresh_token")', "encrypted refresh-token read")
require(entry, 'AloAuthTokenStore.put(this, prefs, "access_token", access)', "encrypted access-token write")
require(entry, 'AloAuthTokenStore.put(this, prefs, "refresh_token", refresh)', "encrypted refresh-token write")
require(entry, 'AloAuthTokenStore.clear(this, prefs)', "encrypted logout cleanup")
require(entry, 'AloAuthTokenStore.status(prefs, "refresh_token").isNotBlank()', "refresh-token corruption recovery")
if 'prefs.getString("access_token"' in entry or 'prefs.getString("refresh_token"' in entry:
    raise SystemExit("Security verification failed: plaintext token read remains in EntryActivity")

require(main, 'AloAuthTokenStore.get(this, auth, "access_token")', "Admin guard reads encrypted token")
require(main, 'appEmail.equals("mdhapes60@gmail.com", ignoreCase = true)', "fixed owner email gate")
require(main, 'authEmail.equals("mdhapes60@gmail.com", ignoreCase = true)', "authenticated owner email gate")
require(main, 'uid == authUid', "matching authenticated user ID")
require(main, 'AloSecretStore.status(p, name)', "Secret Store recovery status")
require(main, '"screen_stop"', "separate screen-share stop action")
require(main, '"Wake Word বন্ধ"', "Wake Word stop action")
require(main, '"Live বন্ধ"', "Live Voice stop action")

require(manifest, 'android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION', "MediaProjection foreground-service permission")
for label, source in [("backup rules", backup), ("device transfer rules", transfer)]:
    require(source, 'path="alo_auth.xml"', f"{label} excludes legacy auth tokens")
    require(source, 'path="alo_auth_secure.xml"', f"{label} excludes encrypted auth tokens")

print("ALO security regression checks passed")
