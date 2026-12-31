from pathlib import Path
import re

ROOT = Path(".")
SRC = ROOT / "app/src/main/java/com/alo/app/AloV6.kt"
GRADLE = ROOT / "app/build.gradle.kts"
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build91 {label}: expected one anchor, found {n}")
    return text.replace(old, new, 1)

# Version 102 follows Build90 version 101.
g = once(g, "versionCode = 101", "versionCode = 102", "versionCode")
g = once(g, 'versionName = "90.0-3D-Video-Particle-Bubble"',
         'versionName = "91.0-Living-3D-Particle-Bubble"', "versionName")

# Remove the consumer-facing backup row and all backup/restore entry points.
row = '            row("🛡️ Full App Backup & Restore", "চ্যাট, নিরাপদ সেটিংস ও লোকাল Project ZIP হিসেবে Export / Restore") { showBuild87BackupDialog() },\n'
s = once(s, row, "", "backup settings row")
start = s.find("    private fun showBuild87BackupDialog() {")
end = s.find("    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Build91 backup methods boundary not found; refusing partial removal")
s = s[:start] + s[end:]
s = re.sub(r"(?m)^\s*private var pendingZipBytes:\s*ByteArray\?\s*=\s*null\s*\n", "", s)
s = re.sub(r"(?s)\s*if \(requestCode == 90\) \{.*?pendingZipBytes = null\s*\}\s*if \(requestCode == 91 && resultCode == RESULT_OK && data\?\.data != null\) \{.*?restoreBuild87Backup\(data\.data!!\)\s*\}\s*", "\n", s)
if "showBuild87BackupDialog" in s or "createBuild87Backup" in s or "restoreBuild87Backup" in s:
    raise SystemExit("Build91 backup code still reachable after removal")

# Replace the static pulse/orbit renderer with a continuously travelling, rotating,
# burst-apart and re-forming particle sphere. Keep the existing view and touch handling.
renderer = r'''    private fun draw3DVideoParticleBubble(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float) {
        val e = energy.coerceIn(0f, 1.25f)
        val cycle = ((t % 9.0) + 9.0) % 9.0 / 9.0
        val burst = when {
            cycle < .34 -> 0f
            cycle < .48 -> ((cycle - .34) / .14).toFloat()
            cycle < .76 -> 1f
            else -> (1.0 - (cycle - .76) / .24).toFloat().coerceIn(0f, 1f)
        }
        val assembly = (1f - burst).coerceIn(0f, 1f)
        val travelX = kotlin.math.sin(t * .43).toFloat() * base * .38f
        val travelY = kotlin.math.cos(t * .31).toFloat() * base * .23f
        val x0 = cx + travelX
        val y0 = cy + travelY
        val pulse = 1f + kotlin.math.sin(t * 2.1).toFloat() * .025f + e * .045f
        val radius = base * 1.48f * pulse
        val yaw = t * .82
        val pitch = kotlin.math.sin(t * .37) * .38
        val roll = t * .29
        val cyaw = kotlin.math.cos(yaw).toFloat()
        val syaw = kotlin.math.sin(yaw).toFloat()
        val cp = kotlin.math.cos(pitch).toFloat()
        val sp = kotlin.math.sin(pitch).toFloat()
        val cr = kotlin.math.cos(roll).toFloat()
        val sr = kotlin.math.sin(roll).toFloat()
        val cyan = Color.HSVToColor(255, floatArrayOf((188f + kotlin.math.sin(t*.2).toFloat()*26f)%360f,.72f,1f))
        val violet = Color.HSVToColor(255, floatArrayOf((270f + kotlin.math.sin(t*.17).toFloat()*22f)%360f,.65f,1f))
        val blue = Color.HSVToColor(255, floatArrayOf(218f,.78f,.98f))
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val line = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }

        // The whole glass object drifts through the scene instead of staying pinned.
        fill.shader = android.graphics.RadialGradient(
            x0-radius*.3f, y0-radius*.4f, radius*1.85f,
            intArrayOf(Color.argb((100*assembly).toInt(),70,220,255),Color.argb(42,105,75,255),Color.TRANSPARENT),
            floatArrayOf(0f,.58f,1f),android.graphics.Shader.TileMode.CLAMP)
        canvas.drawCircle(x0,y0,radius*1.5f,fill)
        fill.shader = null

        // A rotating, refractive glass shell fades while it breaks into particles.
        if (assembly > .015f) {
            canvas.save()
            canvas.rotate((roll*57.2958).toFloat(),x0,y0)
            fill.alpha = (assembly*255).toInt()
            fill.shader = android.graphics.RadialGradient(
                x0-radius*.35f,y0-radius*.42f,radius*1.5f,
                intArrayOf(Color.argb(174,220,252,255),Color.argb(78,48,152,225),Color.argb(28,15,25,75),Color.argb(8,5,10,35)),
                floatArrayOf(0f,.34f,.76f,1f),android.graphics.Shader.TileMode.CLAMP)
            canvas.drawCircle(x0,y0,radius,fill)
            fill.shader = null
            line.color = Color.argb((225*assembly).toInt(),190,248,255)
            line.strokeWidth = maxOf(2f,base*.028f)
            line.setShadowLayer(base*.16f,0f,0f,cyan)
            canvas.drawCircle(x0,y0,radius,line)
            line.clearShadowLayer()
            canvas.restore()
        }

        // Three independent 3D orbital planes rotate at different speeds.
        for (i in 0..2) {
            canvas.save()
            canvas.translate(x0,y0)
            canvas.rotate((t*(if(i==1)-41.0 else 29.0)+i*63.0).toFloat())
            canvas.scale(1f,if(i==1).31f else .43f)
            line.color = if(i==1) Color.argb(190,180,225,255) else Color.argb(210,110,240,255)
            line.strokeWidth = base*.018f
            line.setShadowLayer(base*.09f,0f,0f,if(i==1)violet else cyan)
            canvas.drawOval(-radius*1.36f,-radius*.34f,radius*1.36f,radius*.34f,line)
            line.clearShadowLayer()
            canvas.restore()
        }

        // Fibonacci-distributed surface particles rotate in 3D, then explode,
        // drift independently as fine dust, and converge back into the sphere.
        val count = 168
        for (i in 0 until count) {
            val v = (i + .5) / count.toDouble()
            val sy = 1.0 - 2.0*v
            val ring = kotlin.math.sqrt((1.0-sy*sy).coerceAtLeast(0.0))
            val theta = i * 2.399963229728653
            val ux = kotlin.math.cos(theta)*ring
            val uz = kotlin.math.sin(theta)*ring
            val rx = ux*cyaw - uz*syaw
            val rz = ux*syaw + uz*cyaw
            val ry = sy*cp - rz*sp
            val rz2 = sy*sp + rz*cp
            val px = rx*cr - ry*sr
            val py = rx*sr + ry*cr
            val pz = rz2
            val seed = i*12.9898
            val jitter = .5 + .5*kotlin.math.sin(seed)
            val drift = radius*(1.65 + jitter*1.15 + burst.toDouble()*.55).toFloat()
            val dustX = px*drift + kotlin.math.sin(t*.8+i*1.7)*radius*.18
            val dustY = py*drift + kotlin.math.cos(t*.63+i*.9)*radius*.16
            val sphereX = px*radius*.98f
            val sphereY = py*radius*.98f
            val bx = sphereX*(1f-burst) + dustX.toFloat()*burst
            val by = sphereY*(1f-burst) + dustY.toFloat()*burst
            val perspective = (1.15f/(1.55f-pz.toFloat()*.42f)).coerceIn(.55f,1.8f)
            val size = base*(.012f+(i%5)*.0048f)*perspective*(1f+e*.10f)
            val alpha = (100 + ((pz+1.0)*70).toInt()).coerceIn(75,245)
            fill.color = if(i%4==0)violet else if(i%3==0)blue else cyan
            fill.alpha = (alpha*(.55f+.45f*(1f-burst*.18f))).toInt().coerceIn(25,245)
            val px2 = x0+bx
            val py2 = y0+by
            if (i%7==0) {
                val shard = Path().apply {
                    moveTo(px2,py2-size*2.3f)
                    lineTo(px2+size*1.1f,py2)
                    lineTo(px2,py2+size*2.3f)
                    lineTo(px2-size*1.1f,py2)
                    close()
                }
                canvas.drawPath(shard,fill)
            } else {
                canvas.drawCircle(px2,py2,size,fill)
                if(i%5==0){fill.color=Color.argb(220,255,255,255);canvas.drawCircle(px2-size*.2f,py2-size*.2f,size*.28f,fill)}
            }
        }

        // Luminous streamers spiral around the moving sphere and through the dust cloud.
        for (strand in 0..3) {
            val path = Path()
            for (step in 0..52) {
                val f = step/52f
                val a = t*(.72+strand*.13)+f*6.2831853*1.65+strand*1.57
                val rr = radius*(.72f+f*.70f)*(1f+burst*.48f)
                val px = x0+kotlin.math.cos(a).toFloat()*rr
                val py = y0+kotlin.math.sin(a*1.13).toFloat()*rr*.58f
                if(step==0)path.moveTo(px,py) else path.lineTo(px,py)
            }
            line.color = Color.argb((85+assembly*90).toInt().coerceIn(35,190),if(strand%2==0)105 else 190,if(strand%2==0)225 else 125,255)
            line.strokeWidth = base*.012f
            canvas.drawPath(path,line)
        }

        // Specular glints travel across the shell; the frame remains animated.
        fill.shader = android.graphics.LinearGradient(
            x0-radius*.55f,y0-radius*.62f,x0+radius*.35f,y0-radius*.10f,
            intArrayOf(Color.TRANSPARENT,Color.argb((150*assembly).toInt(),255,255,255),Color.TRANSPARENT),
            null,android.graphics.Shader.TileMode.CLAMP)
        canvas.save()
        canvas.rotate((kotlin.math.sin(t*.42)*28).toFloat(),x0,y0)
        canvas.drawOval(x0-radius*.48f,y0-radius*.72f,x0-radius*.16f,y0-radius*.16f,fill)
        canvas.restore()
        fill.shader = null
        if (isShown) postInvalidateDelayed(33L)
    }

'''
pattern = re.compile(r"(?s)    private fun draw3DVideoParticleBubble\(.*?\n    \}\n\n(?=    override fun onDraw)")
m = pattern.search(s)
if not m:
    raise SystemExit("Build91 could not locate Build90 particle renderer")
s = s[:m.start()] + renderer + s[m.end():]
SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")

# Update the app's internal Build Studio dispatcher to target this exact branch/artifact.
pipeline = ROOT / "app/src/main/java/com/alo/app/AloBuildPipeline.kt"
p = pipeline.read_text(encoding="utf-8")
p, n = re.subn(r'internal const val BRANCH="[^"]+"',
               'internal const val BRANCH="alo-build-91-secure-settings-living-3d-bubble"', p, count=1)
if n != 1: raise SystemExit("Build91 Build Studio branch declaration not found")
p, n = re.subn(r'if\(o\.optString\("name"\)=="[^"]+"&&!o\.optBoolean\("expired"\)\)',
               'if(o.optString("name")=="ALO-Build91-Living-3D-Particle-Bubble-APK"&&!o.optBoolean("expired"))', p, count=1)
if n != 1: raise SystemExit("Build91 Build Studio artifact selector not found")
pipeline.write_text(p, encoding="utf-8")

activity = ROOT / "app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt"
a = activity.read_text(encoding="utf-8")
a, n = re.subn(r'DISPLAY_NAME,"ALO-Build[^"]+\.apk"',
               'DISPLAY_NAME,"ALO-Build91-Living-3D-Particle-Bubble.apk"', a, count=1)
if n != 1: raise SystemExit("Build91 Build Studio download filename not found")
a, n = re.subn(r'Build\d+ APK Download সম্পন্ন',
               'Build91 APK Download সম্পন্ন', a, count=1)
if n != 1: raise SystemExit("Build91 Build Studio completion label not found")
a, n = re.subn(r'versionCode==\d+L', 'versionCode==102L', a, count=1)
if n != 1: raise SystemExit("Build91 Build Studio versionCode verifier not found")
a, n = re.subn(r'info\.versionName=="[^"]+"', 'info.versionName=="91.0-Living-3D-Particle-Bubble"', a, count=1)
if n != 1: raise SystemExit("Build91 Build Studio versionName verifier not found")
a, n = re.subn(r'alo-build\d+-verify\.apk', 'alo-build91-verify.apk', a, count=1)
if n != 1: raise SystemExit("Build91 Build Studio temp filename not found")
activity.write_text(a, encoding="utf-8")
print("Build91: removed consumer backup/restore and added living 3D burst/reform renderer")
