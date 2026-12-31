from pathlib import Path

ROOT = Path(".")
SRC = ROOT / "app/src/main/java/com/alo/app/AloV6.kt"
GRADLE = ROOT / "app/build.gradle.kts"
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build90 {label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)

# Version advances exactly once from the Build89 pipeline output.
g = once(g, "versionCode = 100", "versionCode = 101", "versionCode")
g = once(g, 'versionName = "89.0-Premium-Live-Video-SFX"',
         'versionName = "90.0-3D-Video-Particle-Bubble"', "versionName")

# Add a distinct selectable style; every existing style and setting remains intact.
s = once(s, '"Voice Face · Leda"',
         '"Voice Face · Leda", "3D Video Particle Sphere · Aurora"',
         "gallery entry")
s = once(s, "205f, 278f, 192f, 326f, 304f)",
         "205f, 278f, 192f, 326f, 304f, 188f)",
         "palette extension")
s = once(s, "currentAppearanceStyle = style.coerceIn(0, 44)",
         "currentAppearanceStyle = style.coerceIn(0, 45)",
         "style bounds")

renderer = r'''    private fun draw3DVideoParticleBubble(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float) {
        val e = energy.coerceIn(0f, 1.25f)
        val pulse = 1f + kotlin.math.sin(t * 2.05).toFloat() * .018f + e * .035f
        val radius = base * 1.58f * pulse
        val hue = (188f + kotlin.math.sin(t * .22).toFloat() * 24f + e * 18f) % 360f
        val cyan = Color.HSVToColor(255, floatArrayOf(hue, .68f, 1f))
        val violet = Color.HSVToColor(255, floatArrayOf((hue + 82f) % 360f, .62f, 1f))
        val blue = Color.HSVToColor(255, floatArrayOf((hue + 32f) % 360f, .78f, .92f))
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val line = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }

        // Deep atmospheric halo and a glass sphere with a bright specular rim.
        fill.shader = android.graphics.RadialGradient(
            cx - radius*.30f, cy - radius*.42f, radius*1.72f,
            intArrayOf(Color.argb(112, 76, 224, 255), Color.argb(48, 128, 92, 255), Color.TRANSPARENT),
            floatArrayOf(0f, .64f, 1f), android.graphics.Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, radius*1.34f, fill)
        fill.shader = android.graphics.RadialGradient(
            cx - radius*.34f, cy - radius*.44f, radius*1.55f,
            intArrayOf(Color.argb(132, 210, 250, 255), Color.argb(64, 42, 130, 210),
                Color.argb(34, 14, 25, 78), Color.argb(12, 8, 12, 40)),
            floatArrayOf(0f, .36f, .78f, 1f), android.graphics.Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, radius, fill)
        fill.shader = null
        line.color = Color.argb(228, 184, 246, 255)
        line.strokeWidth = maxOf(2f, base*.035f)
        line.setShadowLayer(base*.17f, 0f, 0f, cyan)
        canvas.drawCircle(cx, cy, radius, line)
        line.clearShadowLayer()

        // Animated translucent fluid ribbons stay clipped inside the sphere.
        val sphereClip = Path().apply { addCircle(cx, cy, radius*.965f, Path.Direction.CW) }
        canvas.save()
        canvas.clipPath(sphereClip)
        val fluidShift = kotlin.math.sin(t*.72).toFloat()*radius*.22f
        for (layer in 0..2) {
            val level = cy + radius*(.30f-layer*.24f) + fluidShift*(if (layer==1) .45f else 1f)
            val wave = Path().apply {
                moveTo(cx-radius*1.15f, level)
                for (step in 0..12) {
                    val x = cx-radius*1.15f + radius*2.30f*step/12f
                    val y = level + kotlin.math.sin(t*(1.25+layer*.22)+step*.62+layer).toFloat()*radius*(.075f+e*.035f)
                    lineTo(x,y)
                }
                lineTo(cx+radius*1.2f, cy+radius*1.2f)
                lineTo(cx-radius*1.2f, cy+radius*1.2f)
                close()
            }
            fill.shader = android.graphics.LinearGradient(
                cx, level-radius*.18f, cx, level+radius*.85f,
                intArrayOf(Color.argb(0, 65, 210, 255),
                    Color.argb(62+layer*12, 54, 178, 255),
                    Color.argb(22, 138, 86, 255)),
                null, android.graphics.Shader.TileMode.CLAMP
            )
            canvas.drawPath(wave, fill)
        }
        fill.shader = null

        // A luminous core drifts in depth, creating a living 3D parallax effect.
        val coreX = cx + kotlin.math.sin(t*.83).toFloat()*radius*.28f
        val coreY = cy + kotlin.math.cos(t*.67).toFloat()*radius*.22f
        fill.shader = android.graphics.RadialGradient(
            coreX-radius*.12f, coreY-radius*.18f, radius*.78f,
            intArrayOf(Color.argb(178, 222, 255, 255), Color.argb(92, 72, 206, 255),
                Color.argb(24, 120, 90, 255), Color.TRANSPARENT),
            floatArrayOf(0f, .34f, .72f, 1f), android.graphics.Shader.TileMode.CLAMP
        )
        canvas.drawCircle(coreX, coreY, radius*.78f, fill)
        fill.shader = null
        canvas.restore()

        // Three elliptical orbital rings rotate on different axes.
        for (i in 0..2) {
            canvas.save()
            canvas.rotate((t*(if (i==1) -34.0 else 26.0)+i*61.0).toFloat(), cx, cy)
            canvas.scale(1f, if (i==1) .29f else .40f, cx, cy)
            line.color = if (i==1) Color.argb(170, 160, 230, 255) else Color.argb(205, 120, 245, 255)
            line.strokeWidth = base*(if (i==1) .022f else .016f)
            line.setShadowLayer(base*.07f,0f,0f,if (i==1) violet else cyan)
            canvas.drawOval(cx-radius*1.34f,cy-radius*.37f,cx+radius*1.34f,cy+radius*.37f,line)
            line.clearShadowLayer()
            canvas.restore()
        }

        // Depth-sorted orbiting particles: near particles are larger and brighter.
        for (i in 0 until 42) {
            val phase = t*(.34+(i%5)*.055)+i*6.283185/42.0
            val orbit = radius*(1.05f+(i%6)*.105f)
            val depth = kotlin.math.sin(phase*.83+i*.37).toFloat()
            val x = cx+kotlin.math.cos(phase).toFloat()*orbit
            val y = cy+kotlin.math.sin(phase).toFloat()*orbit*.68f + depth*radius*.10f
            val size = base*(.018f+(i%4)*.009f)*(1f+depth*.32f+e*.12f)
            fill.color = if (i%3==0) violet else if (i%3==1) cyan else blue
            fill.alpha = (145+((depth+1f)*48f).toInt()).coerceIn(100,235)
            if (i%4==0) {
                val shard = Path().apply {
                    moveTo(x,y-size*2f); lineTo(x+size,y); lineTo(x,y+size*2f); lineTo(x-size,y); close()
                }
                canvas.drawPath(shard,fill)
            } else {
                canvas.drawCircle(x,y,size,fill)
                if (i%3==0) {
                    fill.color = Color.argb(225,255,255,255)
                    canvas.drawCircle(x-size*.20f,y-size*.20f,size*.30f,fill)
                }
            }
        }
        fill.alpha = 255

        // Moving highlights make the surface read as polished, transparent glass.
        val highlightX = cx-radius*.30f + kotlin.math.sin(t*.48).toFloat()*radius*.12f
        val highlightY = cy-radius*.48f
        fill.shader = android.graphics.LinearGradient(
            highlightX-radius*.22f, highlightY-radius*.12f,
            highlightX+radius*.20f, highlightY+radius*.34f,
            intArrayOf(Color.argb(0,255,255,255),Color.argb(122,255,255,255),Color.argb(0,255,255,255)),
            null, android.graphics.Shader.TileMode.CLAMP
        )
        canvas.save()
        canvas.rotate(-28f+kotlin.math.sin(t*.38).toFloat()*9f,highlightX,highlightY)
        canvas.drawOval(highlightX-radius*.18f,highlightY-radius*.42f,
            highlightX+radius*.18f,highlightY+radius*.42f,fill)
        canvas.restore()
        fill.shader = null
        fill.color = Color.argb(205,255,255,255)
        canvas.drawCircle(cx-radius*.48f,cy-radius*.56f,base*.045f,fill)
        fill.color = Color.argb(110,255,255,255)
        canvas.drawCircle(cx+radius*.53f,cy-radius*.28f,base*.022f,fill)

        if (isShown) postInvalidateDelayed(33L)
    }

'''
class_start = s.index("class AloWaterBubbleView(context: Context) : View(context) {")
draw_at = s.index("    override fun onDraw(canvas: Canvas) {", class_start)
s = s[:draw_at] + renderer + s[draw_at:]

s = once(s,
'''        if (appearanceStyle == 44) {
            drawVoiceFaceBubble(canvas,cx,cy,base,t,audioEnergy)
        } else if (appearanceStyle == 42 || appearanceStyle == 43) {''',
'''        if (appearanceStyle == 45) {
            draw3DVideoParticleBubble(canvas,cx,cy,base,t,audioEnergy)
        } else if (appearanceStyle == 44) {
            drawVoiceFaceBubble(canvas,cx,cy,base,t,audioEnergy)
        } else if (appearanceStyle == 42 || appearanceStyle == 43) {''',
"new renderer routing")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build90: animated 3D glass video-style particle sphere added without replacing existing bubble renderers")
