from pathlib import Path
import re

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
TILE = Path("app/src/main/java/com/alo/app/AloQuickSettingsTileService.kt")
STATE = Path("app/src/main/java/com/alo/app/AloLiveQuickState.kt")
GREETING = Path("app/src/main/java/com/alo/app/AloLiveGreeting.kt")

def once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build99 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

# Keep the existing LiveService as the single activation path for the Quick Settings
# tile and wake-word service. This ensures both entry points share permissions,
# session validation, bubble lifecycle, and failure handling.
class_start = main.find("class LiveService : Service()")
if class_start < 0:
    raise SystemExit("Build99 could not locate LiveService")
method_anchor = "    private fun startLive() {"
if main.count(method_anchor) != 1 or main.find(method_anchor) < class_start:
    raise SystemExit("Build99 expected one LiveService.startLive method")

helper = r'''    private fun updateQuickPanelBubble(show: Boolean) {
        val prefs = getSharedPreferences("alo", MODE_PRIVATE)
        if (!show) {
            AloLiveQuickState.running = false
            AloLiveQuickState.starting = false
            prefs.edit().putBoolean("liveQuickPanelActive", false).apply()
            try { stopService(Intent(this, AloBubbleOverlayService::class.java)) } catch (_: Exception) {}
            AloLiveGreeting.stop()
            return
        }
        AloLiveQuickState.running = true
        AloLiveQuickState.starting = false
        prefs.edit().putBoolean("liveQuickPanelActive", true).apply()
        if (Build.VERSION.SDK_INT >= 23 && Settings.canDrawOverlays(this)) {
            try {
                AloBubbleOverlayService.setAppearanceStyle(prefs.getInt("alo_bubble_style", 0))
                val bubbleIntent = Intent(this, AloBubbleOverlayService::class.java).setAction("show")
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(bubbleIntent) else startService(bubbleIntent)
            } catch (_: Exception) {
                say("Live Voice চালু হয়েছে, তবে ফ্লোটিং বাবল দেখানো যায়নি। Display over other apps অনুমতি পরীক্ষা করো।")
            }
        } else {
            say("Live Voice চালু হচ্ছে। ফ্লোটিং বাবলের জন্য আগে Display over other apps অনুমতি দিতে হবে।")
        }
        AloLiveGreeting.speak(this)
    }

'''
main = once(main, method_anchor, helper + method_anchor, "LiveService bubble and greeting lifecycle helper")

main = once(
    main,
    "        run = true\n        keepLiveAwake()",
    "        run = true\n        updateQuickPanelBubble(true)\n        keepLiveAwake()",
    "start Live Voice from all entry points"
)

main = once(
    main,
    "        run = false; ready = false; audioStarted = false; inMandatoryBreak = false",
    "        run = false; ready = false; audioStarted = false; inMandatoryBreak = false\n        updateQuickPanelBubble(false)",
    "stop Live Voice and remove Quick Settings bubble"
)

# New process-wide state lets the tile display the actual LiveService lifecycle.
state = r'''package com.alo.app

object AloLiveQuickState {
    @Volatile var running: Boolean = false
    @Volatile var starting: Boolean = false
}
'''

# Short, time-aware Bengali greetings rotate without repeating the previous phrase.
greeting = r'''package com.alo.app

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import java.util.Calendar
import java.util.Locale

object AloLiveGreeting {
    private val main = Handler(Looper.getMainLooper())
    private var engine: TextToSpeech? = null
    @Volatile private var generation = 0

    @Synchronized
    fun speak(context: Context) {
        val prefs = context.applicationContext.getSharedPreferences("alo", Context.MODE_PRIVATE)
        val hour = Calendar.getInstance().get(Calendar.HOUR_OF_DAY)
        val options = when (hour) {
            in 5..11 -> listOf(
                "সুপ্রভাত। আলো প্রস্তুত, বলো কীভাবে সাহায্য করব?",
                "সকালের শুভেচ্ছা। Live Voice চালু হয়েছে, আমি শুনছি।",
                "নতুন সকাল, নতুন কাজ। আলো প্রস্তুত—বলো কী করতে হবে।",
                "সুপ্রভাত। তোমার নির্দেশের অপেক্ষায় আছি।"
            )
            in 12..16 -> listOf(
                "শুভ দুপুর। আলো প্রস্তুত, কী কাজে সাহায্য করব?",
                "Live Voice চালু হয়েছে। বলো, কোথা থেকে শুরু করব?",
                "দুপুরের শুভেচ্ছা। তোমার কথা শুনছি।",
                "আলো প্রস্তুত। আজকের কাজটা বলো।"
            )
            in 17..20 -> listOf(
                "শুভ সন্ধ্যা। আলো প্রস্তুত, বলো কী করতে হবে?",
                "সন্ধ্যার শুভেচ্ছা। Live Voice চালু হয়েছে, শুনছি।",
                "আলো এখন প্রস্তুত। তোমার পরের নির্দেশ কী?",
                "শুভ সন্ধ্যা। কীভাবে পাশে থেকে সাহায্য করতে পারি?"
            )
            else -> listOf(
                "শুভ রাত্রি। আলো প্রস্তুত, প্রয়োজনটা বলো।",
                "Live Voice চালু হয়েছে। বলো, কী সাহায্য দরকার?",
                "রাতের নীরবতায়ও আলো প্রস্তুত। তোমার কথা শুনছি।",
                "আলো চালু হয়েছে। ধীরে বলো, কী করতে হবে?"
            )
        }
        val previous = prefs.getString("alo_live_greeting_last", "").orEmpty()
        val stored = prefs.getInt("alo_live_greeting_index", 0)
        var selected = options[Math.floorMod(stored, options.size)]
        if (selected == previous) selected = options[(Math.floorMod(stored, options.size) + 1) % options.size]
        prefs.edit()
            .putString("alo_live_greeting_last", selected)
            .putInt("alo_live_greeting_index", (options.indexOf(selected) + 1) % options.size)
            .apply()

        val request = ++generation
        main.post {
            if (request != generation) return@post
            try { engine?.stop(); engine?.shutdown() } catch (_: Exception) {}
            engine = TextToSpeech(context.applicationContext) { status ->
                main.post {
                    if (request != generation) {
                        try { engine?.shutdown() } catch (_: Exception) {}
                        return@post
                    }
                    val tts = engine ?: return@post
                    if (status == TextToSpeech.SUCCESS) {
                        val result = tts.setLanguage(Locale("bn", "BD"))
                        if (result == TextToSpeech.LANG_MISSING_DATA ||
                            result == TextToSpeech.LANG_NOT_SUPPORTED) {
                            tts.setLanguage(Locale("bn"))
                        }
                        tts.setSpeechRate(1.0f)
                        tts.speak(selected, TextToSpeech.QUEUE_FLUSH, null, "alo-live-startup")
                    }
                }
            }
        }
    }

    @Synchronized
    fun stop() {
        generation++
        main.post {
            try { engine?.stop(); engine?.shutdown() } catch (_: Exception) {}
            engine = null
        }
    }
}
'''

tile = r'''package com.alo.app

import android.content.Intent
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService

class AloQuickSettingsTileService : TileService() {
    private val main = Handler(Looper.getMainLooper())
    private var pollCount = 0

    override fun onTileAdded() {
        super.onTileAdded()
        renderTile()
    }

    override fun onStartListening() {
        super.onStartListening()
        renderTile()
    }

    override fun onClick() {
        super.onClick()
        val prefs = getSharedPreferences("alo", MODE_PRIVATE)
        val active = AloLiveQuickState.running ||
            AloLiveQuickState.starting ||
            prefs.getBoolean("liveQuickPanelActive", false)

        val intent = Intent(this, LiveService::class.java)
        if (active) {
            intent.action = "stop"
            try {
                startService(intent)
                AloLiveQuickState.starting = false
                qsTile?.state = Tile.STATE_INACTIVE
                setSubtitle("Live Voice বন্ধ হচ্ছে…")
                qsTile?.updateTile()
            } catch (_: Exception) {
                setSubtitle("Live Voice বন্ধ করা যায়নি")
                qsTile?.updateTile()
            }
        } else {
            intent.action = "start"
            AloLiveQuickState.starting = true
            pollCount = 0
            setSubtitle("Live Voice চালু হচ্ছে…")
            qsTile?.state = Tile.STATE_UNAVAILABLE
            qsTile?.updateTile()
            try {
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(intent) else startService(intent)
                pollLiveState()
            } catch (_: Exception) {
                AloLiveQuickState.starting = false
                qsTile?.state = Tile.STATE_INACTIVE
                setSubtitle("চালু হয়নি · অনুমতি পরীক্ষা করো")
                qsTile?.updateTile()
            }
        }
    }

    private fun pollLiveState() {
        main.postDelayed({
            val prefs = getSharedPreferences("alo", MODE_PRIVATE)
            if (AloLiveQuickState.running || prefs.getBoolean("liveQuickPanelActive", false)) {
                renderTile()
            } else if (pollCount++ < 20 && AloLiveQuickState.starting) {
                pollLiveState()
            } else {
                AloLiveQuickState.starting = false
                qsTile?.state = Tile.STATE_INACTIVE
                setSubtitle("Live Voice চালু হয়নি · Login, mic ও API Key পরীক্ষা করো")
                qsTile?.updateTile()
            }
        }, 500L)
    }

    private fun setSubtitle(value: String) {
        if (Build.VERSION.SDK_INT >= 29) qsTile?.subtitle = value
    }

    private fun renderTile() {
        val prefs = getSharedPreferences("alo", MODE_PRIVATE)
        val active = AloLiveQuickState.running || prefs.getBoolean("liveQuickPanelActive", false)
        val tile = qsTile ?: return
        tile.label = "ALO Live"
        tile.state = if (active) Tile.STATE_ACTIVE else Tile.STATE_INACTIVE
        setSubtitle(if (active) "Live Voice চালু · চাপলে বন্ধ" else "Live Voice বন্ধ · চাপলে চালু")
        if (Build.VERSION.SDK_INT >= 29) {
            tile.contentDescription = if (active) "ALO Live Voice is active" else "Start ALO Live Voice"
        }
        tile.updateTile()
    }

    override fun onStopListening() {
        main.removeCallbacksAndMessages(null)
        super.onStopListening()
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        super.onDestroy()
    }
}
'''

gradle = once(gradle, "versionCode = 109", "versionCode = 110", "versionCode")
gradle = once(
    gradle,
    'versionName = "98.0-Reliable-Voice-Quick-Controls"',
    'versionName = "99.0-Live-Voice-Quick-Panel"',
    "versionName"
)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
STATE.write_text(state, encoding="utf-8")
GREETING.write_text(greeting, encoding="utf-8")
TILE.write_text(tile, encoding="utf-8")
print("Build99 Live Voice Quick Settings toggle, automatic bubble lifecycle, rotating Bengali greeting and version metadata applied.")
