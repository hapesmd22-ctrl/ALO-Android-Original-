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

TARGET.write_text(source, encoding="utf-8")
print("ALO notification controls patch applied successfully")