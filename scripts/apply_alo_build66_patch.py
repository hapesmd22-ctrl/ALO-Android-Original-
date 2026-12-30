from pathlib import Path

src = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle = Path("app/build.gradle.kts")
s = src.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build66 {label}: expected one anchor, found {count}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 76", "versionCode = 77", "versionCode")
g = once(g, 'versionName = "65.0-Bengali-Reading-OCR-Teacher"',
         'versionName = "66.0-Living-Cosmic-Bubbles"', "versionName")

s = once(s, '"Premium 3D A Orbit", "Premium 3D N Orbit"',
         '"Premium 3D A Orbit", "Premium 3D N Orbit",\n        "Living Cosmic Bubble · Aurora", "Living Cosmic Bubble · Rose Nebula"',
         "gallery entries")
s = once(s, "205f, 278f)", "205f, 278f, 192f, 326f)", "palette extension")
s = once(s, "currentAppearanceStyle = style.coerceIn(0, 41)",
         "currentAppearanceStyle = style.coerceIn(0, 43)", "overlay style bounds")

renderer = r'''    private fun drawLivingCosmicBubble(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float, variant: Int) {
        val rose = variant == 1
        val primary = if (rose) 326f else 190f
        val secondary = if (rose) 272f else 302f
        val pulse = 1f + kotlin.math.sin(t * 2.1).toFloat() * .025f + energy * .045f
        val radius = base * 1.62f * pulse
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val line = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND }
        fun tint(h: Float, a: Int = 230, sat: Float = .62f, v: Float = 1f) = Color.HSVToColor(a, floatArrayOf(h, sat, v))
        fill.shader = android.graphics.RadialGradient(cx-radius*.32f, cy-radius*.48f, radius*1.65f,
            intArrayOf(tint(primary, 95, .55f, 1f), tint(secondary, 48, .72f, .42f), Color.TRANSPARENT),
            floatArrayOf(0f,.68f,1f), android.graphics.Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, radius, fill); fill.shader = null
        line.strokeWidth = maxOf(2f, base*.045f); line.color = tint(primary, 220, .42f)
        line.setShadowLayer(base*.16f,0f,0f,tint(primary,190))
        canvas.drawCircle(cx,cy,radius,line); line.clearShadowLayer()
        fill.color = tint(secondary,205,.58f,.92f)
        val hair = Path().apply {
            moveTo(cx-base*.78f,cy+base*.42f)
            cubicTo(cx-base*1.02f,cy-base*1.20f,cx-base*.40f,cy-base*1.43f,cx,cy-base*1.05f)
            cubicTo(cx+base*.55f,cy-base*1.48f,cx+base*1.05f,cy-base*.76f,cx+base*.78f,cy+base*.42f)
            cubicTo(cx+base*.52f,cy+base*.88f,cx+base*.58f,cy+base*1.10f,cx+base*.28f,cy+base*1.08f)
            lineTo(cx-base*.28f,cy+base*1.08f)
            cubicTo(cx-base*.60f,cy+base*.96f,cx-base*.52f,cy+base*.80f,cx-base*.78f,cy+base*.42f); close()
        }
        canvas.drawPath(hair,fill)
        fill.color = tint(if(rose) 18f else 12f,245,.30f,1f)
        canvas.drawRoundRect(cx-base*.22f,cy+base*.50f,cx+base*.22f,cy+base*1.10f,base*.12f,base*.12f,fill)
        val face = android.graphics.RectF(cx-base*.61f,cy-base*.92f,cx+base*.61f,cy+base*.68f)
        fill.shader = android.graphics.LinearGradient(face.left,face.top,face.right,face.bottom,
            intArrayOf(tint(330f,255,.22f,1f),tint(18f,255,.26f,1f),tint(285f,240,.28f,.96f)),null,android.graphics.Shader.TileMode.CLAMP)
        canvas.drawOval(face,fill); fill.shader=null
        line.strokeWidth=base*.075f; line.color=tint(primary,235,.42f); line.setShadowLayer(base*.08f,0f,0f,tint(primary,160))
        for(i in 0..4){
            val side=if(i%2==0) -1f else 1f
            val offset=(i/2)*.12f
            val wave=kotlin.math.sin(t*1.25+i*.8).toFloat()*.12f
            val strand=Path().apply {
                moveTo(cx+side*base*(.10f+offset),cy-base*.78f)
                cubicTo(cx+side*base*(.68f+wave),cy-base*1.30f,cx+side*base*(1.02f+wave),cy-base*.18f,cx+side*base*(.70f+wave),cy+base*.55f)
            }
            canvas.drawPath(strand,line)
        }
        line.clearShadowLayer()
        val blink = Math.pow(((kotlin.math.cos(t*1.15)+1.0)*.5), 18.0).toFloat()
        val eyeOpen = (1f-blink*.92f).coerceIn(.08f,1f)
        for(side in listOf(-1f,1f)){
            val ex=cx+side*base*.27f; val ey=cy-base*.12f
            fill.color=Color.WHITE
            canvas.drawOval(ex-base*.16f,ey-base*.055f*eyeOpen,ex+base*.16f,ey+base*.055f*eyeOpen,fill)
            fill.color=tint(primary,255,.72f,.72f)
            canvas.drawCircle(ex,ey,base*.055f*eyeOpen,fill)
            fill.color=Color.BLACK; canvas.drawCircle(ex,ey,base*.027f*eyeOpen,fill)
            line.color=tint(secondary,245,.45f); line.strokeWidth=base*.035f
            canvas.drawLine(ex-base*.16f,ey-base*.08f*eyeOpen,ex+base*.16f,ey-base*.08f*eyeOpen,line)
        }
        line.color=tint(secondary,180,.40f); line.strokeWidth=base*.025f
        canvas.drawLine(cx,cy-base*.02f,cx-base*.025f,cy+base*.13f,line)
        val smile=Path().apply { moveTo(cx-base*.15f,cy+base*.30f); quadTo(cx,cy+base*.42f,cx+base*.15f,cy+base*.30f) }
        line.color=tint(if(rose)330f else 286f,230,.62f); line.strokeWidth=base*.035f; canvas.drawPath(smile,line)
        for(i in 0..2){
            canvas.save(); canvas.rotate((t*(if(i==1)-32.0 else 24.0)+i*62.0).toFloat(),cx,cy)
            line.color=tint(if(i==1) secondary else primary, if(i==1)185 else 220,.52f)
            line.strokeWidth=base*(if(i==1).026f else .018f)
            canvas.drawOval(cx-radius*1.34f,cy-radius*.30f,cx+radius*1.34f,cy+radius*.30f,line)
            canvas.restore()
        }
        for(i in 0 until 18){
            val a=t*(.30+i%4*.11)+i*6.283185/18.0
            val orbit=radius*(1.10f+(i%4)*.13f)
            val x=cx+kotlin.math.cos(a).toFloat()*orbit
            val y=cy+kotlin.math.sin(a).toFloat()*orbit*.72f
            val sz=base*(.025f+(i%3)*.012f)
            fill.color=tint(if(i%2==0)primary else secondary,210,.38f)
            val shard=Path().apply { moveTo(x,y-sz*1.8f); lineTo(x+sz,y); lineTo(x,y+sz*1.8f); lineTo(x-sz,y); close() }
            canvas.drawPath(shard,fill)
        }
        if(isShown) postInvalidateDelayed(33L)
    }

'''
class_start=s.index("class AloWaterBubbleView(context: Context) : View(context) {")
draw_at=s.index("    override fun onDraw(canvas: Canvas) {", class_start)
s=s[:draw_at]+renderer+s[draw_at:]
s=once(s,"        if (appearanceStyle == 39) {\n            drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)",
'''        if (appearanceStyle == 42 || appearanceStyle == 43) {
            drawLivingCosmicBubble(canvas,cx,cy,base,t,audioEnergy,if (appearanceStyle == 42) 0 else 1)
        } else if (appearanceStyle == 39) {
            drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)''',"renderer selection")
src.write_text(s,encoding="utf-8")
gradle.write_text(g,encoding="utf-8")
print("Build66: two separate living cosmic bubble styles added")

# Build66 CI activation: native Canvas animations, no external media assets.
