#!/usr/bin/env python3
"""Static regression gates for ALO Build 18 secure-session hardening."""
from pathlib import Path

def read(path: str) -> str:
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"Missing expected file: {path}")
    return p.read_text(encoding="utf-8")

def require(source: str, needle: str, label: str) -> None:
    if needle not in source:
        raise SystemExit(f"Build 18 verification failed: {label}")

store = read("app/src/main/java/com/alo/app/AloAuthTokenStore.kt")
entry = read("app/src/main/java/com/alo/app/EntryActivity.kt")
gradle = read("app/build.gradle.kts")
manifest = read("app/src/main/AndroidManifest.xml")
backup = read("app/src/main/res/xml/alo_backup_rules.xml")
transfer = read("app/src/main/res/xml/alo_data_extraction_rules.xml")

for needle, label in [
    ('KeyStore.getInstance("AndroidKeyStore")', "Android Keystore key"),
    ('Cipher.getInstance("AES/GCM/NoPadding")', "AES-GCM authenticated encryption"),
    ('setRandomizedEncryptionRequired(true)', "randomized encryption"),
    ('"alo_supabase_session_v1"', "dedicated token key alias"),
    ('"cleanup_failed"', "visible legacy-token cleanup failure"),
]:
    require(store, needle, label)

require(store, 'if (!legacy.edit().remove(name).remove("token_status_" + name).commit())', "migration cleanup commit is checked")
require(store, 'return null', "failed plaintext cleanup fails closed")
require(store, 'if (!secure.edit().putString(PREFIX + name, encrypt(value)).commit())', "encrypted token write is committed")
require(store, 'legacy.edit().putString("token_status_" + name, "cleanup_failed").commit()', "cleanup failure is persisted")

require(entry, 'if (access.isBlank())', "empty access token rejected")
require(entry, 'if (userId.isBlank() || sessionEmail.isBlank())', "incomplete authenticated identity rejected")
require(entry, 'if (!prefs.edit()', "session metadata commit is checked")
require(entry, 'AloAuthTokenStore.clear(this, prefs)', "partial token writes are cleared")
require(entry, 'throw Exception("সেশন নিরাপদে সংরক্ষণ করা যায়নি। আবার লগইন করো।", e)', "safe session-write failure surfaced")
if 'prefs.getString("access_token"' in entry or 'prefs.getString("refresh_token"' in entry:
    raise SystemExit("Build 18 verification failed: plaintext token read remains in EntryActivity")

for label, source in [("backup rules", backup), ("device transfer rules", transfer)]:
    require(source, 'path="alo_auth.xml"', f"{label} excludes legacy auth preferences")
    require(source, 'path="alo_auth_secure.xml"', f"{label} excludes encrypted auth preferences")

require(gradle, 'applicationId = "com.alo.app"', "stable package identity")
require(manifest, 'android:name=".EntryActivity"', "Supabase authentication entry point")

print("ALO Build 18 secure-session regression checks passed")
