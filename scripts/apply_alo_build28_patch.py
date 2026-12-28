#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build 28 {label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

# Advanced intelligence: bounded plans, explicit progress, and evidence-based completion.
once('''    private fun liveSys(): String {
        val name = p.getString("name", "") ?: ""''',
     '''    private fun build28IntelligenceGuidance(): String =
        "Build 28 Advanced Intelligence: ব্যবহারকারীর লক্ষ্যকে আগে একটি যাচাইযোগ্য outcome-এ রূপ দাও। বহু-ধাপের কাজে সর্বোচ্চ আটটি ছোট ধাপ নির্ধারণ করো; প্রতিটি ধাপের আগে প্রয়োজনীয়তা যাচাই, কাজের পরে tool result বা দৃশ্যমান screen state দিয়ে ফল পরীক্ষা করো। বাস্তব কাজ শুরু না হলে progress বাড়াবে না। কাজ চললে কোন ধাপ চলছে তা সংক্ষেপে জানাও। কোনো tool unavailable, permission denied, network error বা user confirmation প্রয়োজন হলে সেটি স্পষ্ট করে থামো; সফলতার ভান করবে না। শেষ ফল যাচাই না হলে status হবে অসম্পূর্ণ/যাচাই হয়নি। আগের কথোপকথন ও query-aware memory থেকে কেবল বর্তমান অনুরোধের সঙ্গে প্রাসঙ্গিক তথ্য ব্যবহার করো; বিরোধ বা অনিশ্চয়তা থাকলে অনুমান না করে প্রশ্ন করো। " 

    private fun liveSys(): String {
        val name = p.getString("name", "") ?: ""''', "intelligence guidance")
once('''        return adminCompanionPrompt() + " মালিক/নির্মাতা পরিচয়:''',
     '''        return build28IntelligenceGuidance() + adminCompanionPrompt() + " মালিক/নির্মাতা পরিচয়:''',
     "live intelligence prompt")

# Settings: additive, persistent 12-style appearance gallery.
once('''            tv("ভয়েস ও ব্যক্তিত্ব", 17f, AC, true),''',
     '''            row("🎨 Live Voice Bubble Appearance", bubbleAppearanceNames[p.getInt("alo_bubble_style", 0).coerceIn(0, bubbleAppearanceNames.lastIndex)] + " · ১২টি animated design · Preview ও Save") { chooseBubbleAppearance() },
            row("ভয়েস ও ব্যক্তিত্ব", 17f, AC, true),''', "bubble gallery settings entry")

once('''    private fun settingsView(): View {''',
     '''    private val bubbleAppearanceNames = arrayOf(
        "Original Glass", "Aurora Wave", "Solar Flare", "Deep Ocean",
        "Neon Pulse", "Rose Crystal", "Violet Orbit", "Emerald Flow",
        "Ruby Plasma", "Arctic Ice", "Cosmic Prism", "Golden Halo"
    )

    private fun chooseBubbleAppearance() {
        val selected = p.getInt("alo_bubble_style", 0).coerceIn(0, bubbleAppearanceNames.lastIndex)
        val preview = AloWaterBubbleView(this).apply {
            setAppearanceStyle(selected)
            setMode(lastBubbleMode)
            contentDescription = "Live Voice bubble preview"
        }
        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(14), dp(8), dp(14), dp(8))
            addView(preview, LinearLayout.LayoutParams(dp(132), dp(132)).apply { gravity = Gravity.CENTER })
            addView(tv("একটি ডিজাইন বেছে নিলে Live Voice ও floating bubble—দুটিতেই সংরক্ষিত হবে।", 12f, MUT))
        }
        AlertDialog.Builder(this).setTitle("Live Voice · Bubble Appearance")
            .setView(container)
            .setSingleChoiceItems(bubbleAppearanceNames, selected) { dialog, which ->
                val safe = which.coerceIn(0, bubbleAppearanceNames.lastIndex)
                p.edit().putInt("alo_bubble_style", safe).apply()
                preview.setAppearanceStyle(safe)
                liveHeroOrb?.setAppearanceStyle(safe)
                liveAvatar?.setAppearanceStyle(safe)
                AloBubbleOverlayService.setAppearanceStyle(safe)
                toast(bubbleAppearanceNames[safe] + " সংরক্ষিত")
            }
            .setPositiveButton("সম্পন্ন", null)
            .setNeutralButton("Default Glass") { _, _ ->
                p.edit().putInt("alo_bubble_style", 0).apply()
                preview.setAppearanceStyle(0)
                liveHeroOrb?.setAppearanceStyle(0)
                liveAvatar?.setAppearanceStyle(0)
                AloBubbleOverlayService.setAppearanceStyle(0)
                toast("Original Glass default করা হয়েছে")
            }.show()
    }

    private fun settingsView(): View {''', "bubble gallery selector")
# Keep current Build 27 orb as default while applying saved selection to every instance.
once('''        val orb = AloWaterBubbleView(this).apply {
            setMode(lastBubbleMode)''',
     '''        val orb = AloWaterBubbleView(this).apply {
            setAppearanceStyle(p.getInt("alo_bubble_style", 0))
            setMode(lastBubbleMode)''', "hero bubble style")
once('''        val bubble = AloWaterBubbleView(this)
        bubble.setMode(lastBubbleMode)''',
     '''        val bubble = AloWaterBubbleView(this)
        bubble.setAppearanceStyle(p.getInt("alo_bubble_style", 0))
        bubble.setMode(lastBubbleMode)''', "in-app bubble style")
once('''        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)''',
     '''        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)''', "state propagation")

# Restore the saved style whenever the Live overlay is recreated after process restart.
once('''        if (!::content.isInitialized) return
        if (!active) {''',
     '''        if (!::content.isInitialized) return
        AloBubbleOverlayService.setAppearanceStyle(p.getInt("alo_bubble_style", 0))
        if (!active) {''', "overlay saved style restore")
once('''    private fun color(h: Float, alpha: Int): Int = Color.HSVToColor(alpha, floatArrayOf(h % 360f, .62f, 1f))''',
     '''    private fun color(h: Float, alpha: Int): Int = Color.HSVToColor(alpha, floatArrayOf(((h % 360f) + 360f) % 360f, .62f, 1f))''', "normalized palette hue")

# Distinct palette and orbital/ripple variants; the same real voice state still drives every style.
once('''    private var hue = 0f
    private val motion = ValueAnimator.ofFloat(0f, 1f).apply {''',
     '''    private var hue = 0f
    private var appearanceStyle = 0
    fun setAppearanceStyle(style: Int) {
        appearanceStyle = style.coerceIn(0, 11)
        invalidate()
    }
    private val styleHues = floatArrayOf(194f, 154f, 34f, 204f, 286f, 330f, 258f, 132f, 8f, 188f, 224f, 46f)
    private val motion = ValueAnimator.ofFloat(0f, 1f).apply {''', "bubble appearance state")
once('''        val hue1 = if (userSpeaking) 2f + 5f*kotlin.math.sin(t).toFloat() else if (speaking) 188f + 12f*kotlin.math.sin(t).toFloat() else emotionHue + 5f*kotlin.math.sin(t).toFloat()
        val hue2 = (hue1 + if (userSpeaking) 28f else 52f) % 360f''',
     '''        val paletteShift = styleHues[appearanceStyle] - 194f
        val hue1 = (if (userSpeaking) 2f + 5f*kotlin.math.sin(t).toFloat() else if (speaking) 188f + 12f*kotlin.math.sin(t).toFloat() else emotionHue + 5f*kotlin.math.sin(t).toFloat()) + paletteShift
        val hue2 = (hue1 + if (userSpeaking) 28f else 52f + appearanceStyle * 2.5f) % 360f''', "state-aware palette")
once('''        for (ring in 0..2) {
            val ripple = (phase + ring * .333f) % 1f''',
     '''        for (ring in 0..(1 + appearanceStyle % 3)) {
            val ripple = (phase + ring.toFloat() / (2 + appearanceStyle % 3)) % 1f''', "style ripple count")
once('''            canvas.drawOval(cx - rr * 1.12f, cy - rr * .68f, cx + rr * 1.12f, cy + rr * .68f, paint)
        }
        paint.style = Paint.Style.FILL''',
     '''            if (appearanceStyle % 3 == 0) {
                canvas.drawOval(cx - rr * 1.12f, cy - rr * .68f, cx + rr * 1.12f, cy + rr * .68f, paint)
            } else if (appearanceStyle % 3 == 1) {
                canvas.drawCircle(cx, cy, rr * .82f, paint)
            } else {
                canvas.save()
                canvas.rotate(35f + appearanceStyle * 7f, cx, cy)
                canvas.drawOval(cx - rr * 1.10f, cy - rr * .42f, cx + rr * 1.10f, cy + rr * .42f, paint)
                canvas.restore()
            }
        }
        paint.style = Paint.Style.FILL''', "distinct ring geometry")

# Apply the selected style to the system overlay as well as the in-app orb.
once('''        @Volatile private var currentMode = "idle"
        fun setMode(mode: String) {''',
     '''        @Volatile private var currentMode = "idle"
        @Volatile private var currentAppearanceStyle = 0
        fun setAppearanceStyle(style: Int) {
            currentAppearanceStyle = style.coerceIn(0, 11)
            activeBubble?.post { activeBubble?.setAppearanceStyle(currentAppearanceStyle) }
        }
        fun setMode(mode: String) {''', "overlay style controller")
once('''            val v = AloWaterBubbleView(this)
            v.setMode(currentMode)''',
     '''            val v = AloWaterBubbleView(this)
            v.setAppearanceStyle(currentAppearanceStyle)
            v.setMode(currentMode)''', "overlay style restore")

# Live Voice status callbacks now map connection lifecycle states into the real visual state.
once('''            if (st.startsWith("⏳") || st.startsWith("🔄")) { liveBtn?.text = "⏳ কানেক্ট"; renderLiveAvatar(true) }
            if (st.startsWith("🟢")) { gl = true; liveBtn?.text = "🔴 লাইভ"; renderLiveAvatar(true) }
            if (st.startsWith("❌") || st.startsWith("⚪")) { gl = false; liveBtn?.text = "📞 লাইভ"; renderLiveAvatar(false) }''',
     '''            if (st.startsWith("⏳") || st.startsWith("🔄")) { setLiveOrbMode("thinking"); liveBtn?.text = "⏳ কানেক্ট"; renderLiveAvatar(true) }
            if (st.startsWith("🟢")) { gl = true; setLiveOrbMode("listening"); liveBtn?.text = "🔴 লাইভ"; renderLiveAvatar(true) }
            if (st.startsWith("❌") || st.startsWith("⚪")) { gl = false; setLiveOrbMode("idle"); liveBtn?.text = "📞 লাইভ"; renderLiveAvatar(false) }''',
     "Live Voice connection state mapping")

p.write_text(s, encoding="utf-8")
print("Build 28 Intelligence, Live Voice state mapping and 12-style Bubble Gallery patch applied.")
