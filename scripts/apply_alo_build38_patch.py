#!/usr/bin/env python3
from pathlib import Path

root = Path("app/src/main/java/com/alo/app")
signals = root / "AloGlassOfficeSignals.kt"
signals.write_text("""package com.alo.app

import java.util.concurrent.CopyOnWriteArraySet

/** Shared state bridge with live invalidation for every attached office view. */
internal object AloGlassOfficeSignals {
    data class Snapshot(val voiceMode: String, val officeMode: String, val changedAt: Long)
    @Volatile private var voiceMode: String = "idle"
    @Volatile private var officeMode: String = "auto"
    @Volatile private var changedAt: Long = System.currentTimeMillis()
    private val listeners = CopyOnWriteArraySet<() -> Unit>()

    fun addListener(listener: () -> Unit) { listeners.add(listener) }
    fun removeListener(listener: () -> Unit) { listeners.remove(listener) }

    @Synchronized fun setVoiceMode(mode: String) {
        voiceMode = mode.lowercase().take(24)
        changedAt = System.currentTimeMillis()
        notifyViews()
    }
    @Synchronized fun setOfficeMode(mode: String) {
        officeMode = if (mode in setOf("auto", "calm", "dim", "paused")) mode else "auto"
        changedAt = System.currentTimeMillis()
        notifyViews()
    }
    @Synchronized fun snapshot(): Snapshot = Snapshot(voiceMode, officeMode, changedAt)

    private fun notifyViews() {
        listeners.forEach { listener -> runCatching { listener() } }
    }
}
""", encoding="utf-8")

view = root / "AloGlassOfficeEnvironmentView.kt"
v = view.read_text(encoding="utf-8")
def once(old, new, label):
    global v
    count = v.count(old)
    if count != 1:
        raise SystemExit(f"Build 38 {label}: expected one anchor, found {count}")
    v = v.replace(old, new, 1)

once('''    override fun onAttachedToWindow() { super.onAttachedToWindow(); attached = true; postInvalidateOnAnimation() }
    override fun onDetachedFromWindow() { attached = false; super.onDetachedFromWindow() }''',
'''    private val officeModeListener: () -> Unit = {
        // Settings callbacks can arrive while the view is paused; marshal redraw to the UI thread.
        post {
            invalidate()
            if (attached && isShown && AloGlassOfficeSignals.snapshot().officeMode != "paused") {
                postInvalidateOnAnimation()
            }
        }
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        attached = true
        AloGlassOfficeSignals.addListener(officeModeListener)
        invalidate()
        postInvalidateOnAnimation()
    }

    override fun onDetachedFromWindow() {
        attached = false
        AloGlassOfficeSignals.removeListener(officeModeListener)
        super.onDetachedFromWindow()
    }''', "live listener lifecycle")

once('''        val signal = AloGlassOfficeSignals.snapshot()
        val speed = if (signal.officeMode == "calm") 0.42f else 1f''',
'''        val signal = AloGlassOfficeSignals.snapshot()
        // The selected mode changes both motion cadence and rendered intensity immediately.
        val speed = if (signal.officeMode == "calm") 0.42f else 1f''', "mode snapshot")

once('''        if (signal.officeMode == "dim") {
            fill.color = 0x42000000
            canvas.drawRect(0f, 0f, w, h, fill)
        }

        if (attached && isShown && signal.officeMode != "paused") {''',
'''        if (signal.officeMode == "dim") {
            fill.color = 0x70000000
            canvas.drawRect(0f, 0f, w, h, fill)
        } else if (signal.officeMode == "calm") {
            // Calm mode is intentionally visibly softer, not only slower.
            fill.color = 0x18000000
            canvas.drawRect(0f, 0f, w, h, fill)
        }

        if (attached && isShown && signal.officeMode != "paused") {''', "visible mode contrast")
view.write_text(v, encoding="utf-8")

gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 48") != 1 or g.count('versionName = "37.0-Live-Glass-Office-Intelligence"') != 1:
    raise SystemExit("Build 38: unexpected Build 37 version metadata")
g = g.replace("versionCode = 48", "versionCode = 49", 1)
g = g.replace('versionName = "37.0-Live-Glass-Office-Intelligence"', 'versionName = "38.0-Glass-Office-Controls-Live-Refresh"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build 38 live Glass Office mode refresh patch applied.")

# Build 38 workflow trigger: live mode invalidation and animation resume.
