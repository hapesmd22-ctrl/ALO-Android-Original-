from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt"); s=p.read_text()
def one(a,b):
 global s
 if s.count(a)!=1: raise SystemExit("anchor mismatch "+a[:50])
 s=s.replace(a,b,1)
one('''        "Prismatic Flame", "Liquid Drop", "Crystal Shard", "Letter A",
        "Iridescent Butterfly"
    )''','''        "Prismatic Flame", "Liquid Drop", "Crystal Shard", "Letter A",
        "Iridescent Butterfly", "Premium 3D N", "Premium 3D A"
    )''')
one('''currentAppearanceStyle = style.coerceIn(0, 11)''','''currentAppearanceStyle = style.coerceIn(0, 38)''')
one('''256f, 192f, 318f)''','''256f, 192f, 318f, 196f, 286f)''')
anchor='''    override fun onDraw(canvas: Canvas) {'''
method='''    private fun drawPremiumLetter(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, letter: String, energy: Float) {
        val speaking = mode == "speaking"
        val h = if (letter == "N") 196f else 286f
        canvas.save(); canvas.translate(cx,cy)
        canvas.rotate(kotlin.math.sin(t * if(speaking) 1.8 else .62).toFloat()*(8f+energy*12f))
        val p=Paint(Paint.ANTI_ALIAS_FLAG).apply {
            typeface=android.graphics.Typeface.create(android.graphics.Typeface.SANS_SERIF,android.graphics.Typeface.BOLD)
            textAlign=Paint.Align.CENTER; textSize=base*1.72f
        }
        for(d in 14 downTo 1) { p.color=Color.HSVToColor(255,floatArrayOf(h,.9f,(.25f+d*.035f).coerceAtMost(.78f))); canvas.drawText(letter,d*base*.016f,d*base*.016f+base*.56f,p) }
        p.color=Color.HSVToColor(255,floatArrayOf(h,.62f,1f)); p.setShadowLayer(base*.20f,0f,base*.05f,Color.HSVToColor(210,floatArrayOf(h,.95f,1f)))
        canvas.drawText(letter,0f,base*.56f,p); p.clearShadowLayer()
        p.style=Paint.Style.STROKE; p.strokeWidth=base*.035f; p.color=Color.WHITE; canvas.drawText(letter,0f,base*.56f,p)
        canvas.restore()
    }

'''
start=s.index("class AloWaterBubbleView")
pos=s.find(anchor,start)
if pos < 0: raise SystemExit("AloWaterBubbleView onDraw anchor missing")
s=s[:pos]+method+s[pos:]
one('''        when (family) {''','''        if (appearanceStyle == 37 || appearanceStyle == 38) {
            drawPremiumLetter(canvas,cx,cy,base,t,if(appearanceStyle==37) "N" else "A",audioEnergy)
        } else when (family) {''')
one('''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },''','''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },
            row("🌦️ আবহাওয়া ও বর্তমান লোকেশন", "লোকেশন অনুমতি দিলে বর্তমান আবহাওয়া; না হলে শহর লিখে দেখো") {
                startActivity(Intent(this, WeatherActivity::class.java))
            },''')
p.write_text(s)
m=Path("app/src/main/AndroidManifest.xml"); x=m.read_text()
if "ACCESS_COARSE_LOCATION" not in x: x=x.replace('''  <uses-permission android:name="android.permission.INTERNET"/>''','''  <uses-permission android:name="android.permission.INTERNET"/>
  <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
  <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>''',1)
if ".WeatherActivity" not in x: x=x.replace('''    <activity android:name=".EntryActivity"''','''    <activity android:name=".WeatherActivity" android:exported="false"/>
    <activity android:name=".EntryActivity"''',1)
m.write_text(x); print("Build33 patch applied")
