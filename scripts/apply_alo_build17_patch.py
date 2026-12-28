#!/usr/bin/env python3
"""Build 17 voice permission and recovery hardening. Exact-match, fail-closed edits only."""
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
'''        requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO, Manifest.permission.CAMERA, Manifest.permission.SEND_SMS, Manifest.permission.CALL_PHONE, Manifest.permission.READ_CONTACTS, "android.permission.POST_NOTIFICATIONS"), 1)
''',
'''        // Build 17: ask for a permission only when the user opens the feature that needs it.
''',
    "Remove first-launch blanket permission request",
)

replace_once(
'''    private fun toggleLive() {
        if (!(AloSecretStore.get(this, p, "key").isBlank())) { toggleGLive(); return }
        live = !live; liveBtn?.text = if (live) "🔴 লাইভ" else "📞 লাইভ"
        if (live) listen() else { sr?.cancel(); stopSpeak() }
    }
''',
'''    private fun ensureMicrophonePermission(): Boolean {
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED) return true
        requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 42)
        toast("Live Voice চালাতে Microphone অনুমতি প্রয়োজন। অনুমতি দেওয়ার পর আবার Live চাপো।")
        return false
    }

    private var speechRetryCount = 0

    private fun scheduleSpeechRetry() {
        if (!live || busy) return
        speechRetryCount = (speechRetryCount + 1).coerceAtMost(6)
        val delayMs = minOf(8000L, 500L * (1 shl (speechRetryCount - 1)))
        ui.postDelayed({ if (live && !busy) listen() }, delayMs)
    }

    private fun toggleLive() {
        if (!(AloSecretStore.get(this, p, "key").isBlank())) {
            if (!gl && !ensureMicrophonePermission()) return
            toggleGLive()
            return
        }
        if (live) {
            live = false
            liveBtn?.text = "📞 লাইভ"
            sr?.cancel()
            stopSpeak()
            return
        }
        if (!ensureMicrophonePermission()) return
        live = true
        liveBtn?.text = "🔴 লাইভ"
        listen()
    }
''',
    "Add on-demand microphone gate and bounded speech retry",
)

replace_once(
'''        p.edit().putString("liveSys", liveSys()).apply()
        LiveService.onAction = { t -> ui.post { voiceOk = false; try { runTags(t) } catch (e: Exception) { agentSay("❌ ফোনের কাজটি করা যায়নি: " + (e.message ?: "অজানা সমস্যা").take(100)) } } }
''',
'''        if (!ensureMicrophonePermission()) return
        p.edit().putString("liveSys", liveSys()).apply()
        LiveService.onAction = { t -> ui.post { voiceOk = false; try { runTags(t) } catch (e: Exception) { agentSay("❌ ফোনের কাজটি করা যায়নি: " + (e.message ?: "অজানা সমস্যা").take(100)) } } }
''',
    "Gate Live Voice service startup on microphone permission",
)

replace_once(
'''    private fun listen() {
        if (!live || busy) return
        stopSpeak()
''',
'''    private fun listen() {
        if (!live || busy) return
        if (!ensureMicrophonePermission()) {
            live = false
            liveBtn?.text = "📞 লাইভ"
            return
        }
        stopSpeak()
''',
    "Recheck microphone permission before each speech recognition session",
)

replace_once(
'''                if (!t.isNullOrBlank() && live && !busy) send(t)
                else if (live && !busy) ui.postDelayed({ listen() }, 500)
''',
'''                if (!t.isNullOrBlank() && live && !busy) {
                    speechRetryCount = 0
                    send(t)
                } else scheduleSpeechRetry()
''',
    "Reset speech retry after successful recognition",
)

replace_once(
'''                if (e == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) { live = false; liveBtn?.text = "📞 লাইভ"; toast("মাইক্রোফোনের অনুমতি দাও"); return }
                if (live && !busy) ui.postDelayed({ listen() }, 800)
''',
'''                if (e == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) {
                    live = false
                    liveBtn?.text = "📞 লাইভ"
                    toast("মাইক্রোফোনের অনুমতি দাও")
                    return
                }
                scheduleSpeechRetry()
''',
    "Use bounded backoff for recoverable speech errors",
)

TARGET.write_text(source, encoding="utf-8")
print("ALO Build 17 voice permission and retry patch applied")
