#!/usr/bin/env python3
from pathlib import Path

root = Path("app/src/main/java/com/alo/app")
main = root / "AloV6.kt"
s = main.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build 37 {label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

# Keep the existing Live Voice engine as the single source of truth for the shared office visual state.
once('''    private fun setLiveOrbMode(mode: String) {
        lastBubbleMode = mode
        liveHeroOrb?.setMode(mode)
        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)
    }''', '''    private fun setLiveOrbMode(mode: String) {
        lastBubbleMode = mode
        liveHeroOrb?.setMode(mode)
        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)
        AloGlassOfficeSignals.setVoiceMode(mode)
    }''', "Live Voice shared office signal")

# Add persistent, owner-controlled ambient office settings without replacing existing settings.
once('''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },''',
     '''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },
            row("🏢 Glass Office Controls", "অফিসের আলো ও অ্যানিমেশনের পরিবেশ নিয়ন্ত্রণ") { chooseGlassOfficeMode() },''',
     "office settings entry")

once('''    private fun settingsView(): View {''', '''    private fun chooseGlassOfficeMode() {
        val labels = arrayOf("স্বয়ংক্রিয় পরিবেশ", "শান্ত অ্যানিমেশন", "কম আলো", "অ্যানিমেশন বন্ধ")
        val values = arrayOf("auto", "calm", "dim", "paused")
        val selected = values.indexOf(p.getString("alo_glass_office_mode", "auto")).coerceAtLeast(0)
        AlertDialog.Builder(this).setTitle("Glass Office Controls")
            .setSingleChoiceItems(labels, selected) { dialog, which ->
                val mode = values[which.coerceIn(0, values.lastIndex)]
                p.edit().putString("alo_glass_office_mode", mode).apply()
                AloGlassOfficeSignals.setOfficeMode(mode)
                toast(labels[which.coerceIn(0, labels.lastIndex)] + " সংরক্ষিত")
                dialog.dismiss()
            }
            .setNegativeButton("বন্ধ", null)
            .show()
    }

    private fun settingsView(): View {''', "office controls dialog")

main.write_text(s, encoding="utf-8")

(root / "AloGlassOfficeSignals.kt").write_text('''package com.alo.app

/** Shared state bridge: real Live Voice callbacks and persistent office display preferences. */
internal object AloGlassOfficeSignals {
    data class Snapshot(val voiceMode: String, val officeMode: String, val changedAt: Long)
    @Volatile private var voiceMode: String = "idle"
    @Volatile private var officeMode: String = "auto"
    @Volatile private var changedAt: Long = System.currentTimeMillis()

    @Synchronized fun setVoiceMode(mode: String) {
        voiceMode = mode.lowercase().take(24)
        changedAt = System.currentTimeMillis()
    }
    @Synchronized fun setOfficeMode(mode: String) {
        officeMode = if (mode in setOf("auto", "calm", "dim", "paused")) mode else "auto"
        changedAt = System.currentTimeMillis()
    }
    @Synchronized fun snapshot(): Snapshot = Snapshot(voiceMode, officeMode, changedAt)
}
''', encoding="utf-8")

view = root / "AloGlassOfficeEnvironmentView.kt"
v = view.read_text(encoding="utf-8")
once_v = lambda old, new, label: None
def view_once(old, new, label):
    global v
    n = v.count(old)
    if n != 1:
        raise SystemExit(f"Build 37 wallpaper {label}: expected one anchor, found {n}")
    v = v.replace(old, new, 1)

view_once('''    init { setWillNotDraw(false); isClickable = false; importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO }''',
'''    init {
        setWillNotDraw(false)
        isClickable = false
        importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO
        val saved = runCatching { context.getSharedPreferences("alo", Context.MODE_PRIVATE).getString("alo_glass_office_mode", "auto") ?: "auto" }.getOrDefault("auto")
        AloGlassOfficeSignals.setOfficeMode(saved)
    }''', "saved mode initialization")

view_once('''        val t = SystemClock.uptimeMillis() / 1700f
        val horizon = h * .43f''',
'''        val signal = AloGlassOfficeSignals.snapshot()
        val speed = if (signal.officeMode == "calm") 0.42f else 1f
        val t = SystemClock.uptimeMillis() / 1700f * speed
        val horizon = h * .43f''', "mode-aware animation")

view_once('''        // Soft reflective sweep, like a moving highlight across a sheet of glass.
        val sweepX = w * (.18f + .64f * ((t*.09f)%1f))
        line.color = 0x167BD6F2
        line.strokeWidth = 2f*density
        canvas.drawLine(sweepX, h*.14f, sweepX+w*.09f, h*.81f, line)

        if (attached && isShown) postInvalidateDelayed(66L)''',
'''        // The real Live Voice orb state is mirrored into the shared office atmosphere.
        val voiceColor = when (signal.voiceMode) {
            "listening" -> 0xFF63E2B2.toInt()
            "user" -> 0xFF69BFFF.toInt()
            "thinking" -> 0xFFB28CFF.toInt()
            "speaking" -> 0xFF69D8FF.toInt()
            "idle" -> 0xFF75A9C5.toInt()
            else -> 0xFFFFB56E.toInt()
        }
        val vx = w * .5f
        val vy = h * .245f
        val pulse = if (signal.voiceMode == "idle") .65f else .82f + .18f * sin(t * 2.2f).toFloat()
        glow.shader = RadialGradient(vx, vy, 28f*density,
            intArrayOf(((pulse*72).toInt() shl 24) or (voiceColor and 0x00FFFFFF), Color.TRANSPARENT),
            null, Shader.TileMode.CLAMP)
        canvas.drawCircle(vx, vy, 28f*density, glow)
        glow.shader = null
        line.style = Paint.Style.STROKE
        line.strokeWidth = 1.5f*density
        line.color = ((if (signal.voiceMode == "idle") 0x55 else 0xB0) shl 24) or (voiceColor and 0x00FFFFFF)
        canvas.drawCircle(vx, vy, (8f + if (signal.voiceMode == "idle") 0f else 2.5f*sin(t*2f).toFloat())*density, line)
        line.style = Paint.Style.FILL
        fill.color = voiceColor
        canvas.drawCircle(vx, vy, 3.2f*density, fill)

        // Soft reflective sweep, like a moving highlight across a sheet of glass.
        if (signal.officeMode != "paused") {
            val sweepX = w * (.18f + .64f * ((t*.09f)%1f))
            line.color = if (signal.officeMode == "dim") 0x087BD6F2 else 0x167BD6F2
            line.strokeWidth = 2f*density
            canvas.drawLine(sweepX, h*.14f, sweepX+w*.09f, h*.81f, line)
        }
        if (signal.officeMode == "dim") {
            fill.color = 0x42000000
            canvas.drawRect(0f, 0f, w, h, fill)
        }

        if (attached && isShown && signal.officeMode != "paused") {
            val delay = if (signal.officeMode == "calm") 180L else 66L
            postInvalidateDelayed(delay)
        }''', "voice state and display modes")

view.write_text(v, encoding="utf-8")

# Advance metadata only after Build 36 has been applied and verified in this workflow.
gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 47") != 1 or g.count('versionName = "36.0-Integrated-Glass-Office-Environment"') != 1:
    raise SystemExit("Build 37: unexpected Build 36 version metadata")
g = g.replace("versionCode = 47", "versionCode = 48", 1)
g = g.replace('versionName = "36.0-Integrated-Glass-Office-Environment"', 'versionName = "37.0-Live-Glass-Office-Intelligence"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build 37: Live Voice-linked glass office, persistent office controls and adaptive wallpaper applied.")
