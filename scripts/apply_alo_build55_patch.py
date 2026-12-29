from pathlib import Path
ROOT=Path.cwd()
SRC=ROOT/'app/src/main/java/com/alo/app/AloV6.kt'
GRADLE=ROOT/'app/build.gradle.kts'
if not SRC.exists():
    SRC=ROOT/'src/main/java/com/alo/app/AloV6.kt'
    GRADLE=ROOT/'build.gradle.kts'
s=SRC.read_text(encoding='utf-8')
g=GRADLE.read_text(encoding='utf-8')
def once(t,a,b,label):
    n=t.count(a)
    if n!=1: raise SystemExit(f'{label}: expected 1 match, found {n}')
    return t.replace(a,b,1)
g=once(g,'versionCode = 65','versionCode = 66','versionCode')
g=once(g,'versionName = "54.0-Premium-Live-Companion"','versionName = "55.0-Premium-3D-Orbital-Live"','versionName')
s=once(s,'        "Iridescent Butterfly", "Premium 3D N", "Premium 3D A"\\n    )','        "Iridescent Butterfly", "Premium 3D N", "Premium 3D A", "Premium 3D Orbital Glass"\\n    )','bubble gallery item')
s=once(s,'        198f, 302f, 188f, 322f, 46f, 188f, 272f, 212f, 24f, 184f, 256f, 192f, 318f, 196f, 286f)','        198f, 302f, 188f, 322f, 46f, 188f, 272f, 212f, 24f, 184f, 256f, 192f, 318f, 196f, 286f, 286f)','bubble hue')
s=once(s,'currentAppearanceStyle = style.coerceIn(0, 38)','currentAppearanceStyle = style.coerceIn(0, 39)','overlay style clamp')
method=r'''    private fun drawPremiumOrbitalGlass(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float, hue: Float) {
        val listening = mode == "user" || mode == "listening"
        val speaking = mode == "speaking"
        val pulse = if (speaking) 1f + energy * .18f else if (listening) 1f + energy * .08f else 1f + .025f * kotlin.math.sin(t * 1.4).toFloat()
        val r = base * .70f * pulse
        val c1 = Color.HSVToColor(255, floatArrayOf((hue + 35f) % 360f, .72f, 1f))
        val c2 = Color.HSVToColor(255, floatArrayOf((hue + 105f) % 360f, .78f, .92f))
        val c3 = Color.HSVToColor(255, floatArrayOf((hue + 210f) % 360f, .82f, .30f))
        val halo = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = android.graphics.RadialGradient(cx, cy, base * 1.72f,
                intArrayOf(Color.argb(0, 150, 115, 255), Color.argb(42, 115, 92, 255), Color.TRANSPARENT),
                floatArrayOf(0f, .62f, 1f), android.graphics.Shader.TileMode.CLAMP)
        }
        canvas.drawCircle(cx, cy, base * 1.72f, halo)
        val rail = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND
            strokeWidth = maxOf(2f, base * .030f); color = Color.argb(170, 145, 174, 255)
            setShadowLayer(base * .10f, 0f, 0f, c1)
        }
        canvas.save()
        canvas.rotate(-27f + 8f * kotlin.math.sin(t * .48).toFloat(), cx, cy)
        canvas.drawOval(cx-base*1.34f,cy-base*.48f,cx+base*1.34f,cy+base*.48f,rail)
        rail.color=Color.argb(205,246,170,231); rail.strokeWidth=maxOf(1.5f,base*.018f)
        canvas.drawOval(cx-base*1.48f,cy-base*.31f,cx+base*1.48f,cy+base*.31f,rail)
        canvas.restore()
        canvas.save()
        canvas.rotate(61f-9f*kotlin.math.cos(t*.39).toFloat(),cx,cy)
        rail.color=Color.argb(190,113,224,255); rail.strokeWidth=maxOf(2f,base*.026f)
        canvas.drawOval(cx-base*1.22f,cy-base*.43f,cx+base*1.22f,cy+base*.43f,rail)
        canvas.restore(); rail.clearShadowLayer()
        for(i in 0 until 18) {
            val a=t*(.20+(i%4)*.035)+i*Math.PI*2.0/18.0
            val orbit=base*(1.08f+(i%3)*.12f)
            val x=cx+kotlin.math.cos(a).toFloat()*orbit; val y=cy+kotlin.math.sin(a).toFloat()*orbit*.56f
            val mote=Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color=Color.HSVToColor((100+(i%5)*25).coerceAtMost(220),floatArrayOf((hue+i*23f+70f)%360f,.42f,1f))
                setShadowLayer(base*.06f,0f,0f,color)
            }
            canvas.drawCircle(x,y,base*(.012f+(i%3)*.006f),mote)
        }
        val sphere=Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader=android.graphics.RadialGradient(cx-r*.32f,cy-r*.38f,r*1.48f,
                intArrayOf(Color.WHITE,c1,c2,c3,Color.rgb(8,12,42)),floatArrayOf(0f,.16f,.43f,.76f,1f),android.graphics.Shader.TileMode.CLAMP)
            setShadowLayer(base*.23f,0f,base*.04f,c1)
        }
        canvas.drawCircle(cx,cy,r,sphere); sphere.clearShadowLayer(); sphere.shader=null
        val rim=Paint(Paint.ANTI_ALIAS_FLAG).apply { style=Paint.Style.STROKE; strokeWidth=maxOf(2f,base*.035f); color=Color.argb(210,224,235,255) }
        canvas.drawCircle(cx,cy,r*.985f,rim)
        val reflection=Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader=android.graphics.LinearGradient(cx-r*.62f,cy-r*.82f,cx+r*.38f,cy+r*.50f,
                intArrayOf(Color.argb(185,255,255,255),Color.argb(62,210,220,255),Color.TRANSPARENT),floatArrayOf(0f,.38f,1f),android.graphics.Shader.TileMode.CLAMP)
        }
        val glass=Path().apply {
            moveTo(cx-r*.66f,cy-r*.40f)
            cubicTo(cx-r*.46f,cy-r*.92f,cx+r*.12f,cy-r*.90f,cx+r*.47f,cy-r*.55f)
            cubicTo(cx+r*.12f,cy-r*.48f,cx-r*.24f,cy-r*.27f,cx-r*.66f,cy-r*.40f); close()
        }
        canvas.drawPath(glass,reflection); reflection.shader=null
        val inner=Paint(Paint.ANTI_ALIAS_FLAG).apply { style=Paint.Style.STROKE; strokeWidth=maxOf(1f,base*.012f); color=Color.argb(110,240,247,255) }
        canvas.drawArc(cx-r*.72f,cy-r*.72f,cx+r*.72f,cy+r*.72f,205f,105f,false,inner)
        canvas.drawArc(cx-r*.56f,cy-r*.56f,cx+r*.56f,cy+r*.56f,22f,82f,false,inner)
        for(i in 0 until 3) {
            val a=t*(if(speaking)1.05 else .34)+i*Math.PI*2.0/3.0
            val x=cx+kotlin.math.cos(a).toFloat()*base*(1.12f+i*.08f)
            val y=cy+kotlin.math.sin(a).toFloat()*base*(.50f+i*.035f)
            val depth=(.72f+.28f*kotlin.math.sin(a).toFloat()).coerceIn(.42f,1.05f)
            val nodeR=base*(.055f+energy*.025f)*depth
            val node=Paint(Paint.ANTI_ALIAS_FLAG).apply {
                shader=android.graphics.RadialGradient(x-nodeR*.28f,y-nodeR*.32f,nodeR*1.7f,intArrayOf(Color.WHITE,c2,c3),null,android.graphics.Shader.TileMode.CLAMP)
                setShadowLayer(nodeR*.75f,0f,0f,c2)
            }
            canvas.drawCircle(x,y,nodeR,node); node.shader=null; node.clearShadowLayer()
        }
        val core=Paint(Paint.ANTI_ALIAS_FLAG).apply { color=Color.argb(235,255,255,255); setShadowLayer(base*.09f,0f,0f,Color.WHITE) }
        canvas.drawCircle(cx-r*.30f,cy-r*.36f,base*.035f,core); core.clearShadowLayer()
    }

'''
anchor='    private fun drawPremiumLetter(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, letter: String, energy: Float) {'
s=once(s,anchor,method+anchor,'orbital renderer insertion')
s=once(s,'''        if (appearanceStyle == 37 || appearanceStyle == 38) {
            drawPremiumLetter(canvas,cx,cy,base,t,if(appearanceStyle==37) "N" else "A",audioEnergy)
        } else when (family) {''','''        if (appearanceStyle == 39) {
            drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)
        } else if (appearanceStyle == 37 || appearanceStyle == 38) {
            drawPremiumLetter(canvas,cx,cy,base,t,if(appearanceStyle==37) "N" else "A",audioEnergy)
        } else when (family) {''','orbital renderer dispatch')
s=once(s,'''        if (!p.contains("gv")) p.edit().putString("gv", "Puck").apply()
        if (!p.contains("bargein"))''','''        if (!p.contains("gv")) p.edit().putString("gv", "Puck").apply()
        if (!p.getBoolean("build55_leda_voice_applied", false)) {
            p.edit().putString("gv", "Leda").putString("voice_profile", "leda")
                .putBoolean("build55_leda_voice_applied", true).apply()
        }
        if (!p.contains("bargein"))''','one-time Leda voice preference')
s=once(s,'            "বাংলাদেশি বাংলায় স্বাভাবিক প্রাপ্তবয়স্ক নারী কণ্ঠে বলো। কণ্ঠ হবে বাস্তবসম্মত, উষ্ণ, মসৃণ ও প্রাণবন্ত; স্পষ্ট ব্যঞ্জনধ্বনি, স্বাভাবিক শ্বাস-প্রবাহ, কথার অর্থ অনুযায়ী সূক্ষ্ম pitch variation এবং স্বাভাবিক বিরতি রাখবে। অতিরিক্ত মিষ্টি, কৃত্রিম, শিশুসুলভ, robotic বা নাটকীয় শোনাবে না। নির্বাচিত voice identity অপরিবর্তিত রাখবে। "','            "নির্বাচিত নারী voice identity-র স্বাভাবিক বয়স ও স্বর অক্ষুণ্ণ রেখে বাংলাদেশি বাংলায় পরিষ্কার, কোমল, উষ্ণ ও স্বাভাবিকভাবে বলো। শব্দের উচ্চারণ স্পষ্ট রাখবে; কথার অর্থ অনুযায়ী সূক্ষ্ম pitch variation, স্বাভাবিক শ্বাস-প্রবাহ ও ছোট বিরতি রাখবে। কণ্ঠ যেন কৃত্রিম বা robotic না শোনায়; নির্বাচিত voice identity বদলাবে না। "','female natural delivery')
s=s.replace('নতুন ডিফল্ট নারী কণ্ঠ Aoede; আগে থেকে সংরক্ষিত তোমার কণ্ঠ নির্বাচন বদলাবে না।','Build55-এ তোমার অনুরোধে Leda একবার নির্বাচন করা হবে; এরপর Voice Studio-তে নিজের পছন্দ বদলালে সেটিই থাকবে।',1)
SRC.write_text(s,encoding='utf-8'); GRADLE.write_text(g,encoding='utf-8')
print('Build55 patch applied')
