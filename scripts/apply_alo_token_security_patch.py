#!/usr/bin/env python3
from pathlib import Path

def patch(path, old, new, label):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one match, found {n}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

store = r'''package com.alo.app

import android.content.Context
import android.content.SharedPreferences
import android.util.Base64
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** AES-GCM session-token storage backed by a non-exportable Android Keystore key. */
object AloAuthTokenStore {
    private const val ALIAS = "alo_supabase_session_v1"
    private const val PREFS = "alo_auth_secure"
    private const val PREFIX = "token_"
    private const val IV_BYTES = 12

    private fun key(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(ALIAS, null) as? SecretKey)?.let { return it }
        val gen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        gen.init(KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true).build())
        return gen.generateKey()
    }

    private fun encrypt(value: String): String {
        val c = Cipher.getInstance("AES/GCM/NoPadding")
        c.init(Cipher.ENCRYPT_MODE, key())
        return Base64.encodeToString(c.iv + c.doFinal(value.toByteArray(Charsets.UTF_8)), Base64.NO_WRAP)
    }

    private fun decrypt(value: String): String {
        val bytes = Base64.decode(value, Base64.NO_WRAP)
        if (bytes.size <= IV_BYTES) throw IllegalStateException("Incomplete encrypted token")
        val c = Cipher.getInstance("AES/GCM/NoPadding")
        c.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, bytes.copyOfRange(0, IV_BYTES)))
        return String(c.doFinal(bytes.copyOfRange(IV_BYTES, bytes.size)), Charsets.UTF_8)
    }

    @Synchronized fun get(context: Context, legacy: SharedPreferences, name: String): String? {
        val secure = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val cipherText = secure.getString(PREFIX + name, null)
        if (!cipherText.isNullOrBlank()) {
            val result = try {
                decrypt(cipherText)
            } catch (_: Exception) {
                legacy.edit().putString("token_status_" + name, "unreadable").commit()
                return null
            }
            if (!legacy.edit().remove(name).remove("token_status_" + name).commit()) {
                legacy.edit().putString("token_status_" + name, "cleanup_failed").commit()
                return null
            }
            return result
        }
        val old = legacy.getString(name, null)
        if (old.isNullOrBlank()) return null
        return try {
            if (!secure.edit().putString(PREFIX + name, encrypt(old)).commit()) throw IllegalStateException("Write failed")
            legacy.edit().remove(name).remove("token_status_" + name).commit()
            old
        } catch (_: Exception) {
            legacy.edit().putString("token_status_" + name, "migration_failed").commit()
            null
        }
    }

    @Synchronized fun put(context: Context, legacy: SharedPreferences, name: String, value: String) {
        val secure = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        if (value.isBlank()) {
            secure.edit().remove(PREFIX + name).commit()
            legacy.edit().remove(name).remove("token_status_" + name).commit()
            return
        }
        if (!secure.edit().putString(PREFIX + name, encrypt(value)).commit()) throw IllegalStateException("Encrypted token write failed")
        if (!legacy.edit().remove(name).remove("token_status_" + name).commit()) throw IllegalStateException("Legacy token cleanup failed")
    }

    @Synchronized fun clear(context: Context, legacy: SharedPreferences) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().clear().commit()
        legacy.edit().remove("access_token").remove("refresh_token")
            .remove("token_status_access_token").remove("token_status_refresh_token").commit()
    }

    fun status(prefs: SharedPreferences, name: String): String =
        prefs.getString("token_status_" + name, "") ?: ""
}
'''
Path("app/src/main/java/com/alo/app/AloAuthTokenStore.kt").write_text(store, encoding="utf-8")

entry = "app/src/main/java/com/alo/app/EntryActivity.kt"
patch(entry, '''        val access = prefs.getString("access_token", null)
        val refresh = prefs.getString("refresh_token", null)
''', '''        val access = AloAuthTokenStore.get(this, prefs, "access_token")
        val refresh = AloAuthTokenStore.get(this, prefs, "refresh_token")
        if (AloAuthTokenStore.status(prefs, "access_token").isNotBlank() || AloAuthTokenStore.status(prefs, "refresh_token").isNotBlank()) {
            showLogin("সুরক্ষিত Session Token খোলা যাচ্ছে না। নিরাপত্তার জন্য আবার লগইন করো।")
            return
        }
''', "session token read")
patch(entry, '''        prefs.edit()
            .putString("access_token", access)
            .putString("refresh_token", refresh)
            .putString("user_id", user?.optString("id"))
            .putString("email", user?.optString("email"))
            .apply()
''', '''        AloAuthTokenStore.put(this, prefs, "access_token", access)
        AloAuthTokenStore.put(this, prefs, "refresh_token", refresh)
        prefs.edit()
            .putString("user_id", user?.optString("id"))
            .putString("email", user?.optString("email"))
            .apply()
''', "session token write")
patch(entry, '''        val access = session.optString("access_token").ifBlank { prefs.getString("access_token", "").orEmpty() }
''', '''        val access = session.optString("access_token").ifBlank { AloAuthTokenStore.get(this, prefs, "access_token").orEmpty() }
''', "role sync token read")
patch(entry, '''    private fun clearSession() {
        prefs.edit().clear().apply()
''', '''    private fun clearSession() {
        AloAuthTokenStore.clear(this, prefs)
        prefs.edit().clear().apply()
''', "clear auth tokens")

main = "app/src/main/java/com/alo/app/AloV6.kt"
patch(main, '''        val accessToken = auth.getString("access_token", "").orEmpty()
''', '''        val accessToken = AloAuthTokenStore.get(this, auth, "access_token").orEmpty()
''', "admin token read")
patch(main, '''                getSharedPreferences("alo_auth", MODE_PRIVATE).edit().clear().apply()
''', '''                val authPrefs = getSharedPreferences("alo_auth", MODE_PRIVATE)
                AloAuthTokenStore.clear(this, authPrefs)
                authPrefs.edit().clear().apply()
''', "logout token clear")

for name in ["app/src/main/res/xml/alo_backup_rules.xml", "app/src/main/res/xml/alo_data_extraction_rules.xml"]:
    p = Path(name)
    s = p.read_text(encoding="utf-8")
    if "alo_auth_secure.xml" not in s:
        if "full-backup-content" in s:
            s = s.replace("</full-backup-content>", '    <exclude domain="sharedpref" path="alo_auth.xml" />\n    <exclude domain="sharedpref" path="alo_auth_secure.xml" />\n</full-backup-content>')
        else:
            s = s.replace("</cloud-backup>", '        <exclude domain="sharedpref" path="alo_auth.xml" />\n        <exclude domain="sharedpref" path="alo_auth_secure.xml" />\n    </cloud-backup>')
            s = s.replace("</device-transfer>", '        <exclude domain="sharedpref" path="alo_auth.xml" />\n        <exclude domain="sharedpref" path="alo_auth_secure.xml" />\n    </device-transfer>')
        p.write_text(s, encoding="utf-8")
print("Encrypted Supabase session token patch applied")
