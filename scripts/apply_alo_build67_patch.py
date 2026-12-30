from pathlib import Path

src = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle = Path("app/build.gradle.kts")
s = src.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build67 {label}: expected one anchor, found {n}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 77", "versionCode = 78", "versionCode")
g = once(g, 'versionName = "66.0-Living-Cosmic-Bubbles"',
         'versionName = "67.0-Voice-Synced-Face-Bubble"', "versionName")

s = once(s,
'''        "Living Cosmic Bubble · Aurora", "Living Cosmic Bubble · Rose Nebula"''',
'''        "Living Cosmic Bubble · Aurora", "Living Cosmic Bubble · Rose Nebula",
        "Voice Face · Leda"''',
"gallery entry")
s = once(s, "205f, 278f, 192f, 326f)", "205f, 278f, 192f, 326f, 304f)", "palette extension")
s = once(s, "currentAppearanceStyle = style.coerceIn(0, 43)",
         "currentAppearanceStyle = style.coerceIn(0, 44)", "style bounds")

renderer = r'''    private fun drawVoiceFaceBubble(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float) {
        val e = energy.coerceIn(0f, 1.25f)
        val active = (e - .055f).coerceAtLeast(0f)
        val bob = kotlin.math.sin(t * 1.55).toFloat() * base * .018f
        val sway = kotlin.math.sin(t * .72).toFloat() * 2.2f
        val r = base * 1.48f * (1f + kotlin.math.sin(t * 2.0).toFloat() * .018f + e * .018f)
        val pink = Color.HSVToColor(230, floatArrayOf(326f, .56f, 1f))
        val cyan = Color.HSVToColor(220, floatArrayOf(190f, .55f, 1f))
        val violet = Color.HSVToColor(220, floatArrayOf(278f, .48f, 1f))
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }

        // Glass shell and atmospheric halo.
        fill.shader = android.graphics.RadialGradient(cx - r*.28f, cy - r*.42f, r*1.7f,
            intArrayOf(Color.argb(105, 255, 160, 230), Color.argb(46, 90, 220, 255), Color.TRANSPARENT),
            floatArrayOf(0f, .62f, 1f), android.graphics.Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, r, fill)
        fill.shader = null
        stroke.color = Color.argb(190, 170, 235, 255)
        stroke.strokeWidth = maxOf(2f, base*.025f)
        stroke.setShadowLayer(base*.12f, 0f, 0f, cyan)
        canvas.drawCircle(cx, cy, r, stroke)
        stroke.clearShadowLayer()

        // Three independently rotating orbital rails.
        for (i in 0..2) {
            canvas.save()
            canvas.rotate((t * (if (i == 1) -42.0 else 31.0) + i * 59.0).toFloat(), cx, cy)
            canvas.scale(1f, if (i == 1) .24f else .34f, cx, cy)
            stroke.color = if (i == 1) Color.argb(175, 120, 235, 255) else Color.argb(190, 255, 150, 220)
            stroke.strokeWidth = base * (if (i == 1) .025f else .017f)
            canvas.drawOval(cx-r*1.42f, cy-r*.39f, cx+r*1.42f, cy+r*.39f, stroke)
            canvas.restore()
        }

        // Face group: restrained head motion, neck and shoulders.
        canvas.save()
        canvas.rotate(sway, cx, cy + bob)
        val shoulder = android.graphics.RectF(cx-base*.88f, cy+base*.72f+bob, cx+base*.88f, cy+base*1.42f+bob)
        fill.shader = android.graphics.LinearGradient(shoulder.left, shoulder.top, shoulder.right, shoulder.bottom,
            intArrayOf(Color.rgb(245, 176, 224), Color.rgb(120, 100, 178), Color.rgb(48, 70, 112)),
            null, android.graphics.Shader.TileMode.CLAMP)
        canvas.drawOval(shoulder, fill)
        fill.shader = null
        fill.color = Color.rgb(224, 164, 205)
        canvas.drawRoundRect(cx-base*.19f, cy+base*.40f+bob, cx+base*.19f, cy+base*.91f+bob, base*.12f, base*.12f, fill)

        // Back hair mass with a soft animated wave.
        val hairWave = kotlin.math.sin(t*1.75).toFloat() * base*.055f
        fill.shader = android.graphics.LinearGradient(cx-base, cy-base*1.1f, cx+base, cy+base*1.1f,
            intArrayOf(Color.rgb(92, 63, 145), Color.rgb(238, 139, 207), Color.rgb(87, 177, 210)),
            null, android.graphics.Shader.TileMode.CLAMP)
        val hair = Path().apply {
            moveTo(cx-base*.62f, cy+base*.66f+bob)
            cubicTo(cx-base*1.02f, cy+base*.08f, cx-base*1.02f+hairWave, cy-base*1.28f, cx, cy-base*1.12f)
            cubicTo(cx+base*1.02f+hairWave, cy-base*1.28f, cx+base*1.02f, cy+base*.08f, cx+base*.62f, cy+base*.66f+bob)
            cubicTo(cx+base*.38f, cy+base*1.32f, cx-base*.42f, cy+base*1.32f, cx-base*.62f, cy+base*.66f+bob)
            close()
        }
        canvas.drawPath(hair, fill)
        fill.shader = null

        // Face silhouette and soft cheek light.
        val face = android.graphics.RectF(cx-base*.59f, cy-base*.86f+bob, cx+base*.59f, cy+base*.72f+bob)
        fill.shader = android.graphics.LinearGradient(face.left, face.top, face.right, face.bottom,
            intArrayOf(Color.rgb(255, 218, 236), Color.rgb(246, 190, 212), Color.rgb(190, 145, 192)),
            null, android.graphics.Shader.TileMode.CLAMP)
        canvas.drawOval(face, fill)
        fill.shader = null
        fill.color = Color.argb(55, 255, 95, 165)
        canvas.drawOval(cx-base*.50f, cy+base*.13f+bob, cx-base*.20f, cy+base*.37f+bob, fill)
        canvas.drawOval(cx+base*.20f, cy+base*.13f+bob, cx+base*.50f, cy+base*.37f+bob, fill)

        // Front hair fringe and separate flowing strands.
        fill.color = Color.rgb(135, 76, 151)
        val fringe = Path().apply {
            moveTo(cx-base*.62f, cy-base*.32f+bob)
            cubicTo(cx-base*.65f, cy-base*1.20f, cx+base*.52f, cy-base*1.28f, cx+base*.64f, cy-base*.28f+bob)
            cubicTo(cx+base*.35f, cy-base*.62f, cx+base*.18f, cy-base*.48f, cx, cy-base*.61f)
            cubicTo(cx-base*.22f, cy-base*.40f, cx-base*.38f, cy-base*.52f, cx-base*.62f, cy-base*.32f+bob)
            close()
        }
        canvas.drawPath(fringe, fill)
        stroke.strokeWidth = base*.026f
        for (i in 0..6) {
            val side = if (i % 2 == 0) -1f else 1f
            val wave = kotlin.math.sin(t*1.65 + i*.9).toFloat() * base*.12f
            stroke.color = if (i % 2 == 0) Color.argb(210, 255, 190, 235) else Color.argb(190, 120, 230, 255)
            val strand = Path().apply {
                moveTo(cx+side*base*(.08f+i*.045f), cy-base*.78f+bob)
                cubicTo(cx+side*base*(.72f)+wave, cy-base*1.20f, cx+side*base*(1.02f)+wave, cy+base*.10f, cx+side*base*(.72f)+wave, cy+base*.84f+bob)
            }
            canvas.drawPath(strand, stroke)
        }

        // Timed natural blink; pupils drift subtly rather than remaining static.
        val blinkWave = ((kotlin.math.cos(t*1.42)+1.0)*.5)
        val blink = kotlin.math.exp(-kotlin.math.pow((blinkWave-.985)*105.0, 2.0)).toFloat()
        val eyeOpen = (1f-blink*.94f).coerceIn(.07f, 1f)
        val gazeX = kotlin.math.sin(t*.47).toFloat()*base*.018f
        val gazeY = kotlin.math.cos(t*.39).toFloat()*base*.012f
        for (side in listOf(-1f, 1f)) {
            val ex = cx + side*base*.265f
            val ey = cy - base*.12f + bob
            fill.color = Color.rgb(255, 250, 255)
            canvas.drawOval(ex-base*.17f, ey-base*.052f*eyeOpen, ex+base*.17f, ey+base*.052f*eyeOpen, fill)
            fill.color = Color.rgb(80, 135, 166)
            canvas.drawCircle(ex+gazeX, ey+gazeY, base*.061f*eyeOpen, fill)
            fill.color = Color.rgb(35, 32, 54)
            canvas.drawCircle(ex+gazeX, ey+gazeY, base*.029f*eyeOpen, fill)
            fill.color = Color.WHITE
            canvas.drawCircle(ex+gazeX-base*.018f, ey+gazeY-base*.018f, base*.014f*eyeOpen, fill)
            stroke.color = Color.rgb(94, 57, 110)
            stroke.strokeWidth = base*.032f
            canvas.drawLine(ex-base*.17f, ey-base*.075f*eyeOpen, ex+base*.17f, ey-base*.075f*eyeOpen, stroke)
        }

        // Nose highlight.
        stroke.color = Color.argb(105, 139, 82, 122)
        stroke.strokeWidth = base*.018f
        canvas.drawLine(cx, cy-base*.015f+bob, cx-base*.018f, cy+base*.16f+bob, stroke)

        // Leda voice amplitude drives mouth opening; idle keeps a closed, softly curved lip.
        val mouthOpen = (.018f + active*.22f + active*kotlin.math.abs(kotlin.math.sin(t*11.0)).toFloat()*.045f).coerceIn(.018f, .22f)
        val mouthY = cy + base*.34f + bob
        fill.color = Color.rgb(113, 48, 83)
        canvas.drawOval(cx-base*.155f, mouthY-base*mouthOpen*.35f, cx+base*.155f, mouthY+base*mouthOpen, fill)
        fill.color = Color.argb(220, 255, 224, 235)
        if (mouthOpen > .085f) canvas.drawOval(cx-base*.10f, mouthY-base*.012f, cx+base*.10f, mouthY+base*.025f, fill)
        stroke.color = Color.rgb(178, 83, 125)
        stroke.strokeWidth = base*.025f
        canvas.drawArc(cx-base*.17f, mouthY-base*.035f, cx+base*.17f, mouthY+base*.14f, 8f, 164f, false, stroke)

        canvas.restore()

        // Slow drifting crystals and speech-reactive halo shimmer.
        for (i in 0 until 22) {
            val a = t*(.22+i%4*.07)+i*6.283185/22.0
            val orbit = r*(1.08f+(i%4)*.12f)
            val x = cx+kotlin.math.cos(a).toFloat()*orbit
            val y = cy+kotlin.math.sin(a).toFloat()*orbit*.72f
            val size = base*(.022f+(i%3)*.012f)
            fill.color = if (i%2==0) pink else cyan
            val shard = Path().apply {
                moveTo(x, y-size*1.8f); lineTo(x+size, y); lineTo(x, y+size*1.8f); lineTo(x-size, y); close()
            }
            canvas.drawPath(shard, fill)
        }
        if (isShown) postInvalidateDelayed(33L)
    }

'''
class_start = s.index("class AloWaterBubbleView(context: Context) : View(context) {")
draw_at = s.index("    override fun onDraw(canvas: Canvas) {", class_start)
s = s[:draw_at] + renderer + s[draw_at:]

s = once(s,
'''        if (appearanceStyle == 42 || appearanceStyle == 43) {
            drawLivingCosmicBubble(canvas,cx,cy,base,t,audioEnergy,if (appearanceStyle == 42) 0 else 1)
        } else if (appearanceStyle == 39) {''',
'''        if (appearanceStyle == 44) {
            drawVoiceFaceBubble(canvas,cx,cy,base,t,audioEnergy)
        } else if (appearanceStyle == 42 || appearanceStyle == 43) {
            drawLivingCosmicBubble(canvas,cx,cy,base,t,audioEnergy,if (appearanceStyle == 42) 0 else 1)
        } else if (appearanceStyle == 39) {''',
"new renderer routing")

src.write_text(s, encoding="utf-8")
gradle.write_text(g, encoding="utf-8")
print("Build67: independent Leda Voice Face bubble, animated eyes/hair/orbits and audio-reactive mouth added")
