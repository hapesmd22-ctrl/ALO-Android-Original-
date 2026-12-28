#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build 27 {label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

# Preserve the full Build 26 memory store and improve contextual retrieval.
once('''    private fun memList(): List<String> {
        return try {
            val a = JSONArray(p.getString("mem", "[]"))
            (0 until a.length()).mapNotNull { a.optString(it).trim().takeIf { value -> value.isNotBlank() } }
        } catch (_: Exception) { emptyList() }
    }''', '''    private fun memList(): List<String> {
        return try {
            val a = JSONArray(p.getString("mem", "[]"))
            (0 until a.length()).mapNotNull { a.optString(it).trim().takeIf { value -> value.isNotBlank() } }
        } catch (_: Exception) { emptyList() }
    }

    /**
     * Query-aware local memory retrieval. Keeps the original stored records intact;
     * ranking only changes which memories are placed in the current model context.
     */
    private fun rankMemories(query: String, limit: Int = 12): List<String> {
        val all = memList()
        if (all.isEmpty()) return emptyList()
        val q = query.lowercase(Locale.ROOT).trim()
        val tokens = Regex("[\\\\p{L}\\\\p{N}]+").findAll(q)
            .map { it.value }.filter { it.length > 1 }.toSet()
        if (tokens.isEmpty()) return all.takeLast(limit.coerceAtLeast(1))
        return all.mapIndexed { index, memory ->
            val normalized = memory.lowercase(Locale.ROOT)
            val words = Regex("[\\\\p{L}\\\\p{N}]+").findAll(normalized)
                .map { it.value }.filter { it.length > 1 }.toSet()
            val overlap = tokens.count { it in words }
            val phrase = if (q.length >= 4 && normalized.contains(q)) 10 else 0
            val coverage = if (tokens.isNotEmpty()) overlap * 3 else 0
            val recency = index.toFloat() / all.size.toFloat()
            Triple(memory, phrase + coverage, recency)
        }.filter { it.second > 0 }
            .sortedWith(compareByDescending<Triple<String, Int, Float>> { it.second }
                .thenByDescending { it.third })
            .take(limit.coerceAtLeast(1)).map { it.first }
            .ifEmpty { all.takeLast(minOf(5, limit.coerceAtLeast(1))) }
    }''', "memory ranking")

once('''        items.takeLast(100).forEach { a.put(it.take(500)) }''',
     '''        items.takeLast(250).forEach { a.put(it.take(500)) }''', "memory capacity")
once('''        val old = memList().filterNot { it.equals(clean, ignoreCase = true) }.takeLast(99)''',
     '''        val old = memList().filterNot { it.equals(clean, ignoreCase = true) }.takeLast(249)''', "memory append capacity")

once('''        val mem = memList()
        return adminCompanionPrompt()''',
     '''        val mem = rankMemories(chat.lastOrNull { it.r == "user" }?.t.orEmpty(), 12)
        return adminCompanionPrompt()''', "chat memory retrieval")
once('''        val mem = memList()
        val mood = p.getString("mood", "রোমান্টিক") ?: "রোমান্টিক"''',
     '''        val mem = rankMemories(chat.lastOrNull { it.r == "user" }?.t.orEmpty(), 12)
        val mood = p.getString("mood", "রোমান্টিক") ?: "রোমান্টিক"''', "live memory retrieval")
once('''mem.takeLast(30).joinToString("; ")''',
     '''mem.joinToString("; ")''', "live memory context")

# Make the Live screen's primary orb a state-linked, canvas-rendered glass orb.
once('''    private var liveAvatar: AloWaterBubbleView? = null
    private var homeVideo: ExoPlayer? = null''',
     '''    private var liveAvatar: AloWaterBubbleView? = null
    private var liveHeroOrb: AloWaterBubbleView? = null
    private var homeVideo: ExoPlayer? = null''', "live hero reference")

start = s.index("    private fun heroOrb(): View {")
end = s.index("    private fun bg(c: Int", start)
old = s[start:end]
new = '''    private fun heroOrb(): View {
        val orb = AloWaterBubbleView(this).apply {
            setMode(lastBubbleMode)
            contentDescription = "ALO Live AI Orb · কণ্ঠ ও কথোপকথনের অবস্থা"
        }
        liveHeroOrb = orb
        return FrameLayout(this).apply {
            clipChildren = false
            clipToPadding = false
            addView(orb, FrameLayout.LayoutParams(dp(190), dp(190), Gravity.CENTER))
            layoutParams = LinearLayout.LayoutParams(dp(210), dp(210)).apply { gravity = Gravity.CENTER }
        }
    }

    private fun setLiveOrbMode(mode: String) {
        lastBubbleMode = mode
        liveHeroOrb?.setMode(mode)
        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)
    }
'''
s = s[:start] + new + s[end:]

# Keep real engine callbacks as the source of truth for visual states.
once('''LiveService.onBubbleState = { mode -> ui.post { lastBubbleMode = mode; liveAvatar?.setMode(mode); AloBubbleOverlayService.setMode(mode) } }''',
     '''LiveService.onBubbleState = { mode -> ui.post { setLiveOrbMode(mode) } }''', "Gemini Live orb state")
once('''        live = true
        liveBtn?.text = "🔴 লাইভ"
        listen()''',
     '''        live = true
        liveBtn?.text = "🔴 লাইভ"
        setLiveOrbMode("listening")
        listen()''', "speech start state")
once('''        if (!live || busy || livePaused) return
        if (!ensureMicrophonePermission()) {''',
     '''        if (!live || busy || livePaused) return
        setLiveOrbMode("listening")
        if (!ensureMicrophonePermission()) {''', "speech listen state")
once('''            override fun onReadyForSpeech(b: Bundle?) { micBtn?.text = "🔴" }
            override fun onBeginningOfSpeech() {}''',
     '''            override fun onReadyForSpeech(b: Bundle?) { micBtn?.text = "🔴" }
            override fun onBeginningOfSpeech() { setLiveOrbMode("user") }''', "speech user state")
once('''            override fun onResults(r: Bundle) {
                micBtn?.text = "🎤"''',
     '''            override fun onResults(r: Bundle) {
                micBtn?.text = "🎤"
                setLiveOrbMode("thinking")''', "speech thinking state")
once('''            override fun onStart(id: String?) {}''',
     '''            override fun onStart(id: String?) { setLiveOrbMode("speaking") }''', "tts speaking state")
once('''            override fun onDone(id: String?) { if (id == "last" && live && !busy && !livePaused) ui.post { listen() } }''',
     '''            override fun onDone(id: String?) { if (id == "last") ui.post { if (live && !busy && !livePaused) { setLiveOrbMode("listening"); listen() } else setLiveOrbMode("idle") } }''',
     "tts state completion")
once('''        busy = true; input?.setText("")
        addMsg("user", t); bubble("user", t)''',
     '''        busy = true; input?.setText("")
        if (live) setLiveOrbMode("thinking")
        addMsg("user", t); bubble("user", t)''', "agent thinking state")
once('''                if (out.startsWith("__ERR__")) {
                    el.text = "⚠️ এখন উত্তর আনা গেল না। একটু পরে আবার বলো।\\n" + out.removePrefix("__ERR__").take(160)''',
     '''                if (out.startsWith("__ERR__")) {
                    if (live) setLiveOrbMode("listening")
                    el.text = "⚠️ এখন উত্তর আনা গেল না। একটু পরে আবার বলো।\\n" + out.removePrefix("__ERR__").take(160)''',
     "agent error state")

# Premium 3D-like depth: elliptical orbital rails, moving energy nodes and a lit core.
once('''        if (mode == "sad") {
            paint.color = 0x8878B9FF.toInt()
            canvas.drawCircle(cx+rx*.42f, cy+ry*.42f, base*.055f, paint)
        }
        postInvalidateDelayed(56L)''',
     '''        if (mode == "sad") {
            paint.color = 0x8878B9FF.toInt()
            canvas.drawCircle(cx+rx*.42f, cy+ry*.42f, base*.055f, paint)
        }
        // Two tilted orbital rails create layered depth without a heavyweight 3D engine.
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = maxOf(1.2f, base * .012f)
        paint.color = color(hue2, 118)
        canvas.save()
        canvas.rotate(-24f + 7f * kotlin.math.sin(t).toFloat(), cx, cy)
        canvas.drawOval(cx-base*1.28f, cy-base*.42f, cx+base*1.28f, cy+base*.42f, paint)
        canvas.restore()
        paint.color = color(hue1 + 36f, 92)
        canvas.save()
        canvas.rotate(58f - 5f * kotlin.math.cos(t).toFloat(), cx, cy)
        canvas.drawOval(cx-base*1.10f, cy-base*.31f, cx+base*1.10f, cy+base*.31f, paint)
        canvas.restore()
        // Small orbiting energy nodes are animated with the same low-cost Canvas frame.
        paint.style = Paint.Style.FILL
        for (node in 0..3) {
            val angle = t * (if (mode == "thinking") 1.7 else .72) + node * (Math.PI / 2.0)
            val orbitX = cx + (base * 1.12f * kotlin.math.cos(angle)).toFloat()
            val orbitY = cy + (base * .58f * kotlin.math.sin(angle)).toFloat()
            paint.color = color(hue1 + node * 28f, 175)
            canvas.drawCircle(orbitX, orbitY, maxOf(2.5f, base * .035f), paint)
        }
        // A compact specular core reinforces the glass / 3D illusion.
        paint.shader = android.graphics.RadialGradient(cx-rx*.28f, cy-ry*.34f, base*.62f,
            intArrayOf(0x88FFFFFF.toInt(), 0x22FFFFFF, 0x00FFFFFF),
            floatArrayOf(0f, .36f, 1f), android.graphics.Shader.TileMode.CLAMP)
        canvas.drawOval(android.graphics.RectF(cx-rx*.78f, cy-ry*.82f, cx+rx*.78f, cy+ry*.82f), paint)
        paint.shader = null
        if (isShown) postInvalidateDelayed(72L)''', "3D orbital rendering")

# Avoid a permanently active animator when the orb is not attached to a visible window.
once('''    init {
        contentDescription = "ALO পানির কাচের বাবল"
        motion.start()
    }''',
     '''    init {
        contentDescription = "ALO premium glass AI orb"
    }
    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        val scale = try { android.provider.Settings.Global.getFloat(context.contentResolver, android.provider.Settings.Global.ANIMATOR_DURATION_SCALE, 1f) } catch (_: Exception) { 1f }
        if (scale > 0f && !motion.isStarted) motion.start()
    }''', "adaptive animation lifecycle")

p.write_text(s, encoding="utf-8")
print("Build 27 Memory Intelligence and Premium Live Orb patch applied.")
