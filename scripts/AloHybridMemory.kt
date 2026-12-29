package com.alo.app

import android.content.Context
import android.content.SharedPreferences
import android.util.Base64
import org.json.JSONArray
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties

/** Encrypted on-device memory. Cloud AI receives relevant context; cloud sync is not claimed without a configured backend. */
internal object AloHybridMemory {
    private const val PREFS = "alo_memory_secure_v1"
    private const val CIPHER_KEY = "encrypted_memory"
    private const val IV_KEY = "memory_iv"
    private const val KEY_ALIAS = "alo.personal.memory.aes.v1"

    fun read(context: Context, legacy: SharedPreferences): List<String> {
        val secure = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val encrypted = secure.getString(CIPHER_KEY, null)
        if (!encrypted.isNullOrBlank()) {
            val iv = secure.getString(IV_KEY, null) ?: return legacyList(legacy)
            return try {
                decode(decrypt(Base64.decode(encrypted, Base64.DEFAULT), Base64.decode(iv, Base64.DEFAULT)))
            } catch (_: Exception) {
                legacyList(legacy)
            }
        }
        val old = legacyList(legacy)
        if (old.isNotEmpty()) write(context, legacy, old)
        return old
    }

    fun write(context: Context, legacy: SharedPreferences, items: List<String>): Boolean {
        return try {
            val json = JSONArray().apply { items.takeLast(100).forEach { put(it.trim().take(500)) } }.toString()
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.ENCRYPT_MODE, secretKey())
            val ciphertext = cipher.doFinal(json.toByteArray(Charsets.UTF_8))
            val secure = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val saved = secure.edit()
                .putString(CIPHER_KEY, Base64.encodeToString(ciphertext, Base64.NO_WRAP))
                .putString(IV_KEY, Base64.encodeToString(cipher.iv, Base64.NO_WRAP))
                .commit()
            if (saved) legacy.edit().remove("mem").commit()
            saved
        } catch (_: Exception) {
            false
        }
    }

    private fun secretKey(): SecretKey {
        val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        val existing = store.getKey(KEY_ALIAS, null) as? SecretKey
        if (existing != null) return existing
        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        generator.init(KeyGenParameterSpec.Builder(KEY_ALIAS,
            KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true)
            .build())
        return generator.generateKey()
    }

    private fun decrypt(ciphertext: ByteArray, iv: ByteArray): ByteArray {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, secretKey(), GCMParameterSpec(128, iv))
        return cipher.doFinal(ciphertext)
    }

    private fun decode(bytes: ByteArray): List<String> {
        val json = JSONArray(String(bytes, Charsets.UTF_8))
        return (0 until json.length()).mapNotNull { json.optString(it).trim().takeIf { value -> value.isNotBlank() } }
    }

    private fun legacyList(p: SharedPreferences): List<String> = try {
        val json = JSONArray(p.getString("mem", "[]"))
        (0 until json.length()).mapNotNull { json.optString(it).trim().takeIf { value -> value.isNotBlank() } }
    } catch (_: Exception) {
        emptyList()
    }
}
