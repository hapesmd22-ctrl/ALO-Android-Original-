#!/usr/bin/env python3
"""Build 18 session-token migration hardening. Exact-match, fail-closed edits only."""
from pathlib import Path

def patch_once(path: str, old: str, new: str, label: str) -> None:
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"{label}: expected file missing: {path}")
    source = p.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}; refusing unsafe patch")
    p.write_text(source.replace(old, new, 1), encoding="utf-8")

store = "app/src/main/java/com/alo/app/AloAuthTokenStore.kt"
patch_once(
    store,
'''            if (!secure.edit().putString(PREFIX + name, encrypt(old)).commit()) throw IllegalStateException("Write failed")
            legacy.edit().remove(name).remove("token_status_" + name).commit()
            old
''',
'''            if (!secure.edit().putString(PREFIX + name, encrypt(old)).commit()) throw IllegalStateException("Write failed")
            if (!legacy.edit().remove(name).remove("token_status_" + name).commit()) {
                legacy.edit().putString("token_status_" + name, "cleanup_failed").commit()
                return null
            }
            old
''',
    "Fail-closed legacy token migration cleanup",
)

patch_once(
    store,
'''        if (!secure.edit().putString(PREFIX + name, encrypt(value)).commit()) throw IllegalStateException("Encrypted token write failed")
        if (!legacy.edit().remove(name).remove("token_status_" + name).commit()) throw IllegalStateException("Legacy token cleanup failed")
''',
'''        if (!secure.edit().putString(PREFIX + name, encrypt(value)).commit()) throw IllegalStateException("Encrypted token write failed")
        if (!legacy.edit().remove(name).remove("token_status_" + name).commit()) {
            legacy.edit().putString("token_status_" + name, "cleanup_failed").commit()
            throw IllegalStateException("Legacy token cleanup failed")
        }
''',
    "Persist cleanup failure status after token writes",
)

entry = "app/src/main/java/com/alo/app/EntryActivity.kt"
patch_once(
    entry,
'''        AloAuthTokenStore.put(this, prefs, "access_token", access)
        AloAuthTokenStore.put(this, prefs, "refresh_token", refresh)
        prefs.edit()
            .putString("user_id", user?.optString("id"))
            .putString("email", user?.optString("email"))
            .apply()
''',
'''        if (access.isBlank()) throw Exception("লগইন সেশন অসম্পূর্ণ: Access Token পাওয়া যায়নি।")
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
''',
    "Validate and fail closed on incomplete Supabase session writes",
)

print("ALO Build 18 secure-session hardening patch applied")
