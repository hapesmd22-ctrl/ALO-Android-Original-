#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build 30 {label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

# Replace the orb-based renderer completely with a non-spherical, separated-part visual.
start = s.index("    override fun onDraw(canvas: Canvas) {", s.index("class AloWaterBubbleView"))
end = s.index("    override fun onDetachedFromWindow()", start)
renderer = r'''    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat().coerceAtLeast(1f)
        val h = height.toFloat().coerceAtLeast(1f)
        val t = phase * Math.PI * 2.0
        val userSpeaking = mode == "user" || mode == "listening"
        val aloSpeaking = mode == "speaking"
        val idle = mode == "idle" || mode == "sad" || mode == "happy"
        val cx = w * .5f
        val cy = h * .5f
        val base = minOf(w, h) * .245f
        val hueBase = styleHues[appearanceStyle.coerceIn(0, styleHues.lastIndex)]
        val spin = kotlin.math.sin(t * .65).toFloat()
        val compact = if (userSpeaking) .43f else if (aloSpeaking) 1.48f else 1f
        val spread = if (aloSpeaking) 1.55f else if (userSpeaking) .38f else 1f
        val pieces = 6 + (appearanceStyle % 5)
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val edge = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = maxOf(1.1f, base * .025f)
            strokeJoin = Paint.Join.ROUND
            color = 0x99FFFFFF.toInt()
        }
        val link = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = maxOf(1f, base * .018f)
            color = Color.HSVToColor(82, floatArrayOf(hueBase, .7f, 1f))
        }
        // ALO is now a constellation of separate faceted components: no orb, no orbit rails.
        val positions = ArrayList<Pair<Float, Float>>()
        for (i in 0 until pieces) {
            val a = (i.toDouble() / pieces * Math.PI * 2.0) + t * (if (idle) .22 else if (aloSpeaking) .9 else .12)
            val phaseOffset = i * 1.71
            val drift = if (idle) .34f + .10f * kotlin.math.sin(t + phaseOffset).toFloat()
                        else if (aloSpeaking) .72f + .12f * kotlin.math.sin(t * 1.8 + phaseOffset).toFloat()
                        else .19f + .025f * kotlin.math.sin(t * 1.4 + phaseOffset).toFloat()
            val radius = base * drift * spread
            val x = cx + kotlin.math.cos(a).toFloat() * radius
            val y = cy + kotlin.math.sin(a).toFloat() * radius * .82f
            positions.add(Pair(x, y))
        }
        if (userSpeaking) {
            // Compact listening state: pieces draw together and almost interlock.
            for (i in positions.indices) {
                val next = positions[(i + 1) % positions.size]
                canvas.drawLine(positions[i].first, positions[i].second, next.first, next.second, link)
            }
        } else if (idle) {
            // Idle state: slow, independent tumbling components, with no enclosing silhouette.
            for (i in positions.indices) {
                val next = positions[(i + 1) % positions.size]
                if (i % 2 == 0) canvas.drawLine(positions[i].first, positions[i].second,
                    next.first, next.second, link.apply { alpha = 35 })
            }
        }
        for (i in 0 until pieces) {
            val a = (i.toDouble() / pieces * Math.PI * 2.0) + t * (if (idle) .22 else if (aloSpeaking) .9 else .12)
            val (x, y) = positions[i]
            val depth = (0.82f + .18f * kotlin.math.sin(t * 1.3 + i * 1.9).toFloat())
            val size = base * (if (userSpeaking) .30f else .40f) * depth
            val rot = (i * 61f) + (t * (if (aloSpeaking) 110.0 else if (idle) 34.0 else 12.0)).toFloat()
            val hue = (hueBase + i * (360f / pieces) + spin * 10f + 360f) % 360f
            canvas.save()
            canvas.translate(x, y)
            canvas.rotate(rot)
            val path = Path().apply {
                // Asymmetric cut crystal shard; alternate silhouettes avoid a circular avatar outline.
                moveTo(-size * .12f, -size * 1.05f)
                lineTo(size * .66f, -size * .22f)
                lineTo(size * .34f, size * .88f)
                lineTo(-size * .54f, size * .50f)
                lineTo(-size * .72f, -size * .30f)
                close()
            }
            val c1 = Color.HSVToColor(235, floatArrayOf(hue, .72f, 1f))
            val c2 = Color.HSVToColor(210, floatArrayOf((hue + 42f) % 360f, .88f, .62f))
            val c3 = Color.HSVToColor(220, floatArrayOf((hue + 180f) % 360f, .34f, 1f))
            fill.shader = android.graphics.LinearGradient(-size, -size, size, size,
                intArrayOf(c3, c1, c2), null, android.graphics.Shader.TileMode.CLAMP)
            fill.setShadowLayer(base * .11f, 0f, base * .055f, Color.HSVToColor(130, floatArrayOf(hue, .8f, 1f)))
            canvas.drawPath(path, fill)
            fill.clearShadowLayer()
            fill.shader = null
            // Facet planes create a glass-cut depth illusion on each independent shard.
            val facet = Path().apply {
                moveTo(-size * .12f, -size * 1.05f)
                lineTo(size * .66f, -size * .22f)
                lineTo(-size * .10f, size * .08f)
                close()
            }
            fill.color = 0x55FFFFFF
            canvas.drawPath(facet, fill)
            canvas.drawPath(path, edge)
            canvas.restore()
        }
        // Small independent glints drift between fragments; never draw a central sphere.
        fill.shader = null
        for (i in 0..3) {
            val a = t * (if (aloSpeaking) 1.4 else .42) + i * 1.57
            val r = base * (if (aloSpeaking) 1.8f else if (userSpeaking) .68f else 1.18f)
            val gx = cx + kotlin.math.cos(a).toFloat() * r
            val gy = cy + kotlin.math.sin(a).toFloat() * r * .72f
            fill.color = Color.HSVToColor(150, floatArrayOf((hueBase + i * 38f) % 360f, .35f, 1f))
            canvas.drawCircle(gx, gy, maxOf(2f, base * .025f), fill)
        }
        if (isShown) postInvalidateDelayed(40L)
    }
'''
s = s[:start] + renderer + s[end:]

# Premium gallery: live visual preview, three voice-state previews, and per-design thumbnails.
gstart = s.index("    private fun chooseBubbleAppearance()")
gend = s.index("    private fun settingsView()", gstart)
gallery = r'''    private fun chooseBubbleAppearance() {
        val selectedAtOpen = p.getInt("alo_bubble_style", 0).coerceIn(0, bubbleAppearanceNames.lastIndex)
        var previewMode = "idle"
        val preview = AloWaterBubbleView(this).apply {
            setAppearanceStyle(selectedAtOpen)
            setMode(previewMode)
            contentDescription = "Live fragmented bubble preview"
        }
        val previewTitle = tv("নির্বাচিত ডিজাইনের লাইভ প্রিভিউ", 14f, TX, true)
        val modeRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        fun modeChip(label: String, value: String): TextView = tv(label, 12f, AC, true).apply {
            setPadding(dp(12), dp(9), dp(12), dp(9))
            background = bg(CARD, 18)
            setOnClickListener {
                previewMode = value
                preview.setMode(value)
                previewTitle.text = when (value) {
                    "user" -> "তুমি কথা বলছ · Compact / Assemble"
                    "speaking" -> "ALO কথা বলছে · Fragment / Scatter"
                    else -> "চুপ / Idle · 3D tumble"
                }
            }
        }
        modeRow.addView(modeChip("Idle", "idle"))
        modeRow.addView(modeChip("Listening", "user"))
        modeRow.addView(modeChip("Speaking", "speaking"))
        val list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        fun selectStyle(index: Int) {
            val safe = index.coerceIn(0, bubbleAppearanceNames.lastIndex)
            p.edit().putInt("alo_bubble_style", safe).apply()
            preview.setAppearanceStyle(safe)
            liveHeroOrb?.setAppearanceStyle(safe)
            liveAvatar?.setAppearanceStyle(safe)
            AloBubbleOverlayService.setAppearanceStyle(safe)
            previewTitle.text = bubbleAppearanceNames[safe] + " · " + when (previewMode) {
                "user" -> "Listening preview"
                "speaking" -> "Speaking preview"
                else -> "Idle preview"
            }
            toast(bubbleAppearanceNames[safe] + " সংরক্ষিত")
            show("settings")
        }
        bubbleAppearanceNames.forEachIndexed { index, name ->
            val thumb = AloWaterBubbleView(this).apply {
                setAppearanceStyle(index)
                setMode("idle")
                contentDescription = "$name animated thumbnail"
            }
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(8), dp(5), dp(8), dp(5))
                background = bg(if (index == selectedAtOpen) 0x4438C9D8 else CARD, 16)
                addView(thumb, LinearLayout.LayoutParams(dp(68), dp(68)))
                val textCol = LinearLayout(this@MainActivity).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(dp(9), 0, 0, 0)
                    addView(tv(name, 14f, TX, true))
                    addView(tv("Idle · Listening · Speaking preview", 10f, MUT))
                }
                addView(textCol, LinearLayout.LayoutParams(0, -2, 1f))
                addView(tv(if (index == selectedAtOpen) "✓" else "নির্বাচন", 12f, AC, true))
                setOnClickListener { selectStyle(index) }
            }
            list.addView(row, LinearLayout.LayoutParams(-1, dp(78)).apply { bottomMargin = dp(6) })
        }
        val scroll = ScrollView(this).apply { addView(list) }
        val body = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), dp(4), dp(12), dp(4))
            addView(preview, LinearLayout.LayoutParams(-1, dp(174)))
            addView(previewTitle)
            addView(modeRow)
            addView(tv("প্রতিটি ডিজাইনের অ্যানিমেটেড নমুনা", 13f, AC, true).apply {
                setPadding(0, dp(12), 0, dp(7))
            })
            addView(scroll, LinearLayout.LayoutParams(-1, dp(350)))
        }
        AlertDialog.Builder(this).setTitle("ALO · Premium Fragment Gallery")
            .setView(body)
            .setPositiveButton("বন্ধ", null)
            .setNeutralButton("Build 27 Default") { _, _ -> selectStyle(0) }
            .show()
    }

'''
s = s[:gstart] + gallery + s[gend:]

# Update the settings entry label without removing existing choices.
s = s.replace("৩৭টি animated design · Preview ও Save", "৩৭টি Fragment Design · Live Preview ও Save", 1)
p.write_text(s, encoding="utf-8")
print("Build 30 fragmented visual renderer and premium preview gallery patch applied.")
