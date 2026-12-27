#!/usr/bin/env python3
"""Apply the reviewed ALO foreground-notification stop controls to extracted source."""
from pathlib import Path

TARGET = Path("app/src/main/java/com/alo/app/AloV6.kt")
if not TARGET.is_file():
    raise SystemExit(f"Expected active ALO source not found: {TARGET}")
source = TARGET.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}; refusing partial patch")
    source = source.replace(old, new, 1)

replace_once(
    "import android.app.NotificationChannel\n",
    "import android.app.NotificationChannel\nimport android.app.PendingIntent\n",
    "PendingIntent import",
)

replace_once(
'''        val notification = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, channelId)
            else Notification.Builder(this)
        startForeground(8, notification.setContentTitle("Hey Alo সক্রিয়")
            .setContentText("‘Hey Alo’ বা ‘হেই আলো’ বললে Live Voice চালু হবে")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now).build())
''',
'''        val stopIntent = Intent(this, WakeWordService::class.java).setAction("stop")
        val stopPending = PendingIntent.getService(this, 801, stopIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val notification = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, channelId)
            else Notification.Builder(this)
        startForeground(8, notification.setContentTitle("Hey Alo সক্রিয়")
            .setContentText("‘Hey Alo’ বা ‘হেই আলো’ বললে Live Voice চালু হবে")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_media_pause, "Wake Word বন্ধ", stopPending).build())
''',
    "Wake Word notification Stop action",
)

replace_once(
'''    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (!getSharedPreferences("alo", MODE_PRIVATE).getBoolean("localSession", false) || !getSharedPreferences("alo", MODE_PRIVATE).getBoolean("wakeword", false)) {
''',
'''    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == "stop") {
            getSharedPreferences("alo", MODE_PRIVATE).edit().putBoolean("wakeword", false).apply()
            stopSelf()
            return START_NOT_STICKY
        }
        if (!getSharedPreferences("alo", MODE_PRIVATE).getBoolean("localSession", false) || !getSharedPreferences("alo", MODE_PRIVATE).getBoolean("wakeword", false)) {
''',
    "Wake Word explicit stop handling",
)

replace_once(
'''    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {
        when (i?.action) {
            "stop" -> stopAll(true)
            "screen" -> if (i != null) startScreen(i.getIntExtra("rc", 0), i.getParcelableExtra<Intent>("data"))
            else -> startLive()
        }
        return START_STICKY
    }

    private fun notif(): Notification {
        if (Build.VERSION.SDK_INT >= 26) getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel("alo", "আলো লাইভ", NotificationManager.IMPORTANCE_LOW))
        val b = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, "alo") else Notification.Builder(this)
        return b.setContentTitle("আলো লাইভ চলছে").setSmallIcon(android.R.drawable.ic_btn_speak_now).build()
    }
''',
'''    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {
        when (i?.action) {
            "stop" -> { stopAll(true); return START_NOT_STICKY }
            "screen_stop" -> {
                stopScreen()
                if (run) fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
                return START_STICKY
            }
            "screen" -> if (i != null) startScreen(i.getIntExtra("rc", 0), i.getParcelableExtra<Intent>("data"))
            else -> startLive()
        }
        return START_STICKY
    }

    private fun notif(): Notification {
        if (Build.VERSION.SDK_INT >= 26) getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel("alo", "আলো লাইভ", NotificationManager.IMPORTANCE_LOW))
        val b = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, "alo") else Notification.Builder(this)
        val stopLiveIntent = Intent(this, LiveService::class.java).setAction("stop")
        val stopLivePending = PendingIntent.getService(this, 802, stopLiveIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        b.setContentTitle("আলো লাইভ চলছে")
            .setContentText(if (sharing) "স্ক্রিন শেয়ার চলছে" else "Live Voice চলছে")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_media_pause, "Live বন্ধ", stopLivePending)
        if (sharing) {
            val stopScreenIntent = Intent(this, LiveService::class.java).setAction("screen_stop")
            val stopScreenPending = PendingIntent.getService(this, 803, stopScreenIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
            b.addAction(android.R.drawable.ic_menu_close_clear_cancel, "স্ক্রিন শেয়ার বন্ধ", stopScreenPending)
        }
        return b.build()
    }
''',
    "Live Voice and Screen Share notification actions",
)

replace_once(
'''            sharing = true
            say("📺 স্ক্রিন শেয়ার চলছে")
''',
'''            sharing = true
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
            say("📺 স্ক্রিন শেয়ার চলছে")
''',
    "Refresh notification when screen sharing starts",
)

replace_once(
'''        } catch (e: Exception) { say("❌ স্ক্রিন শেয়ার হয়নি: " + (e.message ?: "").take(80)) }
    }
''',
'''        } catch (e: Exception) {
            stopScreen()
            say("❌ স্ক্রিন শেয়ার হয়নি: " + (e.message ?: "").take(80))
        }
    }
''',
    "Screen-share partial setup cleanup",
)

replace_once(
'''    private fun stopScreen() {
        sharing = false
        try { vd?.release() } catch (e: Exception) {}
        try { reader?.close() } catch (e: Exception) {}
        try { proj?.stop() } catch (e: Exception) {}
        vd = null; reader = null; proj = null
    }
''',
'''    private fun stopScreen() {
        val hadScreenShare = sharing || vd != null || reader != null || proj != null
        sharing = false
        val oldDisplay = vd
        val oldReader = reader
        val oldProjection = proj
        vd = null; reader = null; proj = null
        try { oldDisplay?.release() } catch (e: Exception) {}
        try { oldReader?.close() } catch (e: Exception) {}
        try { oldProjection?.stop() } catch (e: Exception) {}
        if (hadScreenShare && run) fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
    }
''',
    "Screen-share idempotent cleanup and notification refresh",
)


replace_once(
'''            } catch (_: Exception) { "" }
        }
        val legacy = prefs.getString(name, "") ?: ""
        if (legacy.isNotBlank()) {
            try { put(context, prefs, name, legacy); prefs.edit().remove(name).apply() }
            catch (_: Exception) { /* Preserve legacy data if Keystore is temporarily unavailable. */ }
        }
        return legacy
    }

    @Synchronized
    fun put(context: Context, prefs: SharedPreferences, name: String, value: String) {
        val securePrefs = context.getSharedPreferences("alo_secrets", Context.MODE_PRIVATE)
        if (value.isBlank()) { securePrefs.edit().remove(PREFIX + name).apply(); prefs.edit().remove(name).apply(); return }
''',
'''            } catch (_: Exception) {
                prefs.edit().putString("alo_secret_status_" + name, "unreadable").apply()
                return ""
            }
        }
        val legacy = prefs.getString(name, "") ?: ""
        if (legacy.isNotBlank()) {
            return try {
                put(context, prefs, name, legacy)
                prefs.edit().remove("alo_secret_status_" + name).apply()
                legacy
            } catch (_: Exception) {
                // Preserve legacy bytes for recovery, but never use plaintext when migration fails.
                prefs.edit().putString("alo_secret_status_" + name, "migration_failed").apply()
                ""
            }
        }
        prefs.edit().remove("alo_secret_status_" + name).apply()
        return ""
    }

    fun status(prefs: SharedPreferences, name: String): String =
        prefs.getString("alo_secret_status_" + name, "") ?: ""

    @Synchronized
    fun put(context: Context, prefs: SharedPreferences, name: String, value: String) {
        val securePrefs = context.getSharedPreferences("alo_secrets", Context.MODE_PRIVATE)
        if (value.isBlank()) {
            securePrefs.edit().remove(PREFIX + name).apply()
            prefs.edit().remove(name).remove("alo_secret_status_" + name).apply()
            return
        }
''',
    "Secret Store typed recovery status and fail-closed legacy migration",
)

replace_once(
'''        securePrefs.edit().putString(PREFIX + name, Base64.encodeToString(payload, Base64.NO_WRAP)).apply()
        prefs.edit().remove(name).apply()
    }
''',
'''        securePrefs.edit().putString(PREFIX + name, Base64.encodeToString(payload, Base64.NO_WRAP)).apply()
        prefs.edit().remove(name).remove("alo_secret_status_" + name).apply()
    }
''',
    "Clear Secret Store recovery state after successful encryption",
)

replace_once(
'''        val items = arrayOf(
            "Groq API Key · " + if ((AloSecretStore.get(this, p, "groq")).isBlank()) "সেট করা নেই" else "সেভ করা আছে",
            "Gemini API Key · " + if ((AloSecretStore.get(this, p, "key")).isBlank()) "সেট করা নেই" else "সেভ করা আছে",
            "GitHub Personal Access Token · " + if ((AloSecretStore.get(this, p, "github")).isBlank()) "সেট করা নেই" else "সেভ করা আছে",
            "GitHub Token পরীক্ষা"
        )
''',
'''        fun secretLabel(name: String): String {
            val value = AloSecretStore.get(this, p, name)
            return when (AloSecretStore.status(p, name)) {
                "unreadable" -> "এনক্রিপ্ট করা তথ্য খোলা যাচ্ছে না · নতুন করে সেট করো"
                "migration_failed" -> "পুরোনো তথ্য নিরাপদে রূপান্তর হয়নি · আবার সেট করো"
                else -> if (value.isBlank()) "সেট করা নেই" else "এনক্রিপ্টেড সেভ"
            }
        }
        val items = arrayOf(
            "Groq API Key · " + secretLabel("groq"),
            "Gemini API Key · " + secretLabel("key"),
            "GitHub Personal Access Token · " + secretLabel("github"),
            "GitHub Token পরীক্ষা"
        )
''',
    "Show Secret Store recovery status in API keys settings",
)


replace_once(
'''                if (payload.size <= IV_BYTES) return ""
''',
'''                if (payload.size <= IV_BYTES) throw IllegalStateException("Encrypted secret payload is incomplete")
''',
    "Treat truncated encrypted secrets as a recovery error",
)

replace_once(
'''        return page(
            tv("🌸 আলো অ্যাকাউন্ট", 26f, TX, true),
            tv("Gmail ও Password দিয়ে এই ফোনে Login অথবা নতুন Account তৈরি করো।", 14f, MUT),
            email, password,
            btn("লগইন", AC) { authFlow(email.text.toString().trim(), password.text.toString(), false) },
            btn("নতুন অ্যাকাউন্ট তৈরি", CARD) { authFlow(email.text.toString().trim(), password.text.toString(), true) },
            tv("প্রথম Account Admin হবে; পরের Account-গুলো সাধারণ User হবে।", 12f, MUT),
            tv("অ্যাকাউন্ট এই ফোনেই সংরক্ষিত থাকবে। অন্য ফোনে Sync হবে না।", 11f, MUT)
        )
''',
'''        return page(
            tv("🌸 ALO নিরাপদ লগইন", 26f, TX, true),
            tv("অ্যাকাউন্ট ও Admin পরিচয় Supabase সার্ভার থেকে যাচাই হয়। এই পুরোনো Local Login আর ব্যবহার করা যাবে না।", 14f, MUT),
            btn("সুরক্ষিত লগইনে যাও", AC) {
                startActivity(Intent(this, EntryActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP))
                finish()
            }
        )
''',
    "Disable legacy local account signup and redirect to Supabase authentication",
)

replace_once(
'''    private fun authFlow(email: String, password: String, register: Boolean) {
        if (!email.matches(Regex("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+$")) || !email.endsWith("@gmail.com", true)) { toast("সঠিক Gmail ঠিকানা দাও"); return }
''',
'''    private fun authFlow(email: String, password: String, register: Boolean) {
        startActivity(Intent(this, EntryActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP))
        finish()
        return
        if (!email.matches(Regex("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+$")) || !email.endsWith("@gmail.com", true)) { toast("সঠিক Gmail ঠিকানা দাও"); return }
''',
    "Block legacy local authentication fallback",
)

TARGET.write_text(source, encoding="utf-8")
print("ALO notification controls patch applied successfully")