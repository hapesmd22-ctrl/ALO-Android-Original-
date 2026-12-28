#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")
start_class = s.index("class AloWaterBubbleView")
start = s.index("    override fun onDraw(canvas: Canvas) {", start_class)
end = s.index("    override fun onDetachedFromWindow()", start)
renderer = r'''    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat().coerceAtLeast(1f)
        val h = height.toFloat().coerceAtLeast(1f)
        val t = phase * Math.PI * 2.0
        val listening = mode == "user" || mode == "listening"
        val speaking = mode == "speaking"
        val idle = !listening && !speaking
        val styleIndex = appearanceStyle.coerceIn(0, styleHues.lastIndex)
        val family = styleIndex % 8
        val variant = styleIndex / 8
        val cx = w * .5f
        val cy = h * .5f
        val base = minOf(w, h) * .245f
        val hue = styleHues[styleIndex]
        val contraction = if (listening) .48f else if (speaking) 1.42f else 1f
        val motion = if (speaking) 1.35f else if (listening) .38f else .62f
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = maxOf(2f, base * .045f)
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }
        fun color(offset: Float = 0f, sat: Float = .78f, value: Float = 1f, alpha: Int = 235): Int =
            Color.HSVToColor(alpha, floatArrayOf((hue + offset + 360f) % 360f, sat, value))
        fun path(points: FloatArray, paint: Paint, close: Boolean = false) {
            val pth = Path()
            if (points.size < 4) return
            pth.moveTo(cx + points[0] * base, cy + points[1] * base)
            var i = 2
            while (i < points.size) { pth.lineTo(cx + points[i] * base, cy + points[i + 1] * base); i += 2 }
            if (close) pth.close()
            canvas.drawPath(pth, paint)
        }
        fun petal(angle: Float, length: Float, width: Float, paint: Paint) {
            canvas.save()
            canvas.rotate(angle, cx, cy)
            val pth = Path().apply {
                moveTo(cx, cy)
                cubicTo(cx - width * base, cy - length * base * .55f,
                    cx - width * base, cy - length * base, cx, cy - length * base)
                cubicTo(cx + width * base, cy - length * base,
                    cx + width * base, cy - length * base * .55f, cx, cy)
                close()
            }
            canvas.drawPath(pth, paint)
            canvas.restore()
        }
        // Each family has its own silhouette, material and motion language. No shared glass orb.
        canvas.save()
        val bob = kotlin.math.sin(t * motion).toFloat() * base * (if (idle) .07f else .025f)
        canvas.translate(0f, bob)
        canvas.scale(contraction, contraction, cx, cy)
        when (family) {
            0 -> { // Fluid silk / energy ribbons
                for (i in 0..2) {
                    val offset = i * .24f
                    val pth = Path().apply {
                        moveTo(cx - base * (.92f - offset), cy + base * (.42f - offset))
                        cubicTo(cx - base * (.38f), cy - base * (1.05f - offset),
                            cx + base * (.40f), cy + base * (1.05f - offset),
                            cx + base * (.92f - offset), cy - base * (.38f))
                    }
                    stroke.color = color(i * 42f, .82f, 1f, 220)
                    stroke.strokeWidth = base * (.09f - i * .018f)
                    canvas.drawPath(pth, stroke)
                }
            }
            1 -> { // Mechanical / robotic assembly
                val spread = if (speaking) 1.18f else if (listening) .78f else 1f
                val rect = android.graphics.RectF(cx-base*.55f*spread, cy-base*.48f*spread,
                    cx+base*.55f*spread, cy+base*.48f*spread)
                fill.color = color(8f, .62f, .78f)
                canvas.drawRoundRect(rect, base*.16f, base*.16f, fill)
                stroke.color = color(175f, .35f, 1f)
                canvas.drawRoundRect(rect, base*.16f, base*.16f, stroke)
                fill.color = 0xFFF4F8FF.toInt()
                canvas.drawCircle(cx-base*.22f*spread, cy-base*.08f, base*.085f, fill)
                canvas.drawCircle(cx+base*.22f*spread, cy-base*.08f, base*.085f, fill)
                stroke.color = color(42f, .8f, 1f)
                canvas.drawLine(cx-base*.2f, cy+base*.22f, cx+base*.2f, cy+base*.22f, stroke)
                canvas.drawLine(cx, cy-base*.50f, cx, cy-base*.78f, stroke)
                canvas.drawCircle(cx, cy-base*.82f, base*.075f, fill)
                for (i in 0..3) {
                    val x = if (i%2==0) -1f else 1f
                    val y = if (i<2) -.25f else .28f
                    fill.color = color(i*55f, .55f, .95f)
                    canvas.drawCircle(cx+x*base*.72f*spread, cy+y*base, base*.10f, fill)
                }
            }
            2 -> { // Celestial starfield, comet and planetary dust
                val count = 5 + variant
                for (i in 0 until count) {
                    val a = t * .18 + i * Math.PI * 2.0 / count
                    val r = base * (.30f + (i%3)*.22f) * (if (speaking) 1.45f else 1f)
                    val x = cx + kotlin.math.cos(a).toFloat()*r
                    val y = cy + kotlin.math.sin(a).toFloat()*r*.78f
                    fill.color = color(i*39f, .48f, 1f, 230)
                    canvas.drawCircle(x, y, base*(if(i%2==0).10f else .055f), fill)
                }
                val star = Path()
                for (i in 0 until 10) {
                    val a = -Math.PI/2 + i*Math.PI/5
                    val r = base*(if(i%2==0) .82f else .34f)
                    val x = cx + kotlin.math.cos(a).toFloat()*r
                    val y = cy + kotlin.math.sin(a).toFloat()*r
                    if (i==0) star.moveTo(x,y) else star.lineTo(x,y)
                }
                star.close()
                fill.color = color(28f, .55f, 1f)
                canvas.drawPath(star, fill)
            }
            3 -> { // Botanical / floral forms
                stroke.color = color(112f, .72f, .92f)
                stroke.strokeWidth = base*.075f
                canvas.drawLine(cx, cy+base*.72f, cx, cy-base*.35f, stroke)
                for (i in 0..5) {
                    val angle = -145f + i*58f
                    fill.color = color(i*28f, .68f, .95f)
                    petal(angle, .72f + (i%2)*.12f, .22f, fill)
                }
                fill.color = color(48f, .45f, 1f)
                canvas.drawCircle(cx, cy-base*.32f, base*.14f, fill)
            }
            4 -> { // Character / creature silhouettes
                val flap = kotlin.math.sin(t * (if (speaking) 2.8 else 1.1)).toFloat()
                fill.color = color(320f, .62f, .96f)
                val left = Path().apply {
                    moveTo(cx,cy); cubicTo(cx-base*(.95f+flap*.12f),cy-base*.95f,
                        cx-base*1.02f,cy+base*.28f,cx,cy+base*.18f); close()
                }
                val right = Path().apply {
                    moveTo(cx,cy); cubicTo(cx+base*(.95f+flap*.12f),cy-base*.95f,
                        cx+base*1.02f,cy+base*.28f,cx,cy+base*.18f); close()
                }
                canvas.drawPath(left,fill); fill.color=color(45f,.65f,.95f); canvas.drawPath(right,fill)
                stroke.color = color(0f,.3f,1f); stroke.strokeWidth=base*.045f
                canvas.drawLine(cx,cy-base*.35f,cx,cy+base*.55f,stroke)
                canvas.drawLine(cx,cy-base*.30f,cx-base*.22f,cy-base*.68f,stroke)
                canvas.drawLine(cx,cy-base*.30f,cx+base*.22f,cy-base*.68f,stroke)
            }
            5 -> { // Bold emblem / typography / royal insignia
                when (variant % 3) {
                    0 -> { // Crown
                        path(floatArrayOf(-.72f,.42f,-.56f,-.48f,-.18f,-.08f,0f,-.72f,.20f,-.08f,.57f,-.48f,.72f,.42f), fill, true)
                        stroke.color=color(48f,.45f,1f); path(floatArrayOf(-.72f,.42f,.72f,.42f,-.58f,.62f,.58f,.62f),stroke)
                    }
                    1 -> { // Heart
                        val heart=Path().apply { moveTo(cx,cy+base*.72f); cubicTo(cx-base*1.02f,cy-base*.02f,cx-base*.62f,cy-base*.88f,cx,cy-base*.34f); cubicTo(cx+base*.62f,cy-base*.88f,cx+base*1.02f,cy-base*.02f,cx,cy+base*.72f); close() }
                        fill.color=color(330f,.78f,.98f); canvas.drawPath(heart,fill)
                    }
                    else -> {
                        stroke.color=color(185f,.55f,1f); stroke.strokeWidth=base*.15f
                        path(floatArrayOf(-.55f,.65f,-.48f,-.65f,0f,.30f,.48f,-.65f,.55f,.65f),stroke)
                    }
                }
            }
            6 -> { // Liquid / flame / droplet
                val wave = kotlin.math.sin(t*1.5).toFloat()*.12f
                val liquid=Path().apply {
                    moveTo(cx,cy-base*.90f)
                    cubicTo(cx-base*.32f,cy-base*.28f,cx-base*(.86f+wave),cy+base*.12f,cx-base*.50f,cy+base*.65f)
                    cubicTo(cx-base*.18f,cy+base*.98f,cx+base*.56f,cy+base*.82f,cx+base*.60f,cy+base*.34f)
                    cubicTo(cx+base*.72f,cy-base*.02f,cx+base*.25f,cy-base*.46f,cx,cy-base*.90f)
                    close()
                }
                fill.shader=android.graphics.LinearGradient(cx,cy-base,cx,cy+base,
                    intArrayOf(color(190f,.75f,1f),color(8f,.9f,1f),color(45f,.8f,.9f)),null,android.graphics.Shader.TileMode.CLAMP)
                canvas.drawPath(liquid,fill); fill.shader=null
                stroke.color=color(0f,.25f,1f,180); canvas.drawPath(liquid,stroke)
            }
            else -> { // Kinetic geometry / architectural sculpture
                val rotation=(t*if(speaking) 105.0 else 28.0).toFloat()
                for (i in 0..2) {
                    canvas.save()
                    canvas.rotate(rotation+i*60f,cx,cy)
                    val poly=Path().apply {
                        moveTo(cx,cy-base*(.95f-i*.12f))
                        lineTo(cx+base*(.48f+i*.08f),cy-base*.08f)
                        lineTo(cx+base*.30f,cy+base*.68f)
                        lineTo(cx-base*.35f,cy+base*.52f)
                        close()
                    }
                    fill.color=color(i*68f,.68f,if(i==0)1f else .76f,225)
                    canvas.drawPath(poly,fill)
                    stroke.color=color(180f,.35f,1f,180); canvas.drawPath(poly,stroke)
                    canvas.restore()
                }
            }
        }
        // Voice states change the assembly itself, not merely its glow.
        if (listening || speaking) {
            val n=if(listening) 4 else 8
            for(i in 0 until n) {
                val a=t*(if(speaking)1.6 else .35)+i*Math.PI*2.0/n
                val r=base*(if(listening).42f else 1.18f)
                fill.color=color(i*32f,.42f,1f,180)
                canvas.drawCircle(cx+kotlin.math.cos(a).toFloat()*r,
                    cy+kotlin.math.sin(a).toFloat()*r*.72f,base*.035f,fill)
            }
        }
        canvas.restore()
        if (isShown) postInvalidateDelayed(40L)
    }
'''
s = s[:start] + renderer + s[end:]
p.write_text(s, encoding="utf-8")
print("Build 31 diverse avatar-family renderer applied.")
