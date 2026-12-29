from pathlib import Path
import re
ROOT=Path.cwd()
SRC=ROOT/'app/src/main/java/com/alo/app/AloV6.kt'
GRADLE=ROOT/'app/build.gradle.kts'
s=SRC.read_text(encoding='utf-8')
g=GRADLE.read_text(encoding='utf-8')
def once(t,a,b,label):
    n=t.count(a)
    if n!=1: raise SystemExit(f'{label}: expected one match, found {n}')
    return t.replace(a,b,1)
g=once(g,'versionCode = 67','versionCode = 68','versionCode')
g=once(g,'versionName = "56.0-Audio-Reactive-Fragmented-3D"','versionName = "57.0-Premium-3D-Orbit-Voice"','versionName')
# Append two animated letter-orbit variants; retain all previous gallery entries.
s=once(s,'        "Iridescent Butterfly", "Premium 3D N", "Premium 3D A", "Premium 3D Orbital Glass"\n    )',
'''        "Iridescent Butterfly", "Premium 3D N", "Premium 3D A", "Premium 3D Orbital Glass",
        "Premium 3D A Orbit", "Premium 3D N Orbit"
    )''','gallery variants')
s=once(s,'198f, 302f, 188f, 322f, 46f, 188f, 272f, 212f, 24f, 184f, 256f, 192f, 318f, 196f, 286f, 286f)',
'''198f, 302f, 188f, 322f, 46f, 188f, 272f, 212f, 24f, 184f, 256f, 192f, 318f, 196f, 286f, 286f, 205f, 278f)''','palette hues')
s=once(s,'currentAppearanceStyle = style.coerceIn(0, 39)','currentAppearanceStyle = style.coerceIn(0, 41)','gallery style clamp')
# Give both letter variants a continuously rolling 3D orbit, audio-reactive particles and rim lighting.
anchor='    private fun drawPremiumOrbitalGlass(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float, hue: Float) {'
method=r'''    private fun drawPremiumLetterOrbit(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, letter: String, energy: Float, hue: Float) {
        val speaking = mode == "speaking"
        val e = energy.coerceIn(0f, 1f)
        val spin = t * (if (speaking) 1.32 else .22)
        val spread = if (speaking) .20f + e * .75f else .035f
        // Three camera-projected elliptical rails roll independently around the letter.
        for (i in 0 until 3) {
            val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE
                strokeWidth = maxOf(1.5f, base * (if (i == 1) .025f else .017f))
                strokeCap = Paint.Cap.ROUND
                color = Color.HSVToColor((155 + e * 70).toInt(), floatArrayOf((hue + i * 91f + 35f) % 360f, .55f, 1f))
                setShadowLayer(base * .07f, 0f, 0f, color)
            }
            canvas.save()
            canvas.translate(cx, cy)
            val camera = android.graphics.Camera()
            camera.rotateX((24.0 * kotlin.math.sin(spin * (1.0 + i * .19) + i)).toFloat())
            camera.rotateY((32.0 * kotlin.math.cos(spin * (.73 + i * .13) + i * .8)).toFloat())
            camera.rotateZ((spin * (if (i == 0) 54.0 else if (i == 1) -73.0 else 39.0)).toFloat())
            val matrix = android.graphics.Matrix()
            camera.getMatrix(matrix)
            canvas.concat(matrix)
            val rx = base * (1.03f + i * .12f + spread * .12f)
            val ry = base * (if (i == 1) .30f else .42f)
            canvas.drawOval(-rx, -ry, rx, ry, paint)
            paint.clearShadowLayer()
            canvas.restore()
        }
        // Rotate the letter itself in depth; the letter remains readable as it rolls.
        canvas.save()
        canvas.translate(cx, cy)
        val letterCamera = android.graphics.Camera()
        letterCamera.rotateY((kotlin.math.sin(spin * .8) * (10.0 + e * 23.0)).toFloat())
        letterCamera.rotateX((kotlin.math.cos(spin * .63) * (8.0 + e * 17.0)).toFloat())
        letterCamera.rotateZ((spin * 21.0).toFloat())
        val letterMatrix = android.graphics.Matrix()
        letterCamera.getMatrix(letterMatrix)
        canvas.concat(letterMatrix)
        drawPremiumLetter(canvas, 0f, 0f, base * (1f + e * .035f), t, letter, energy)
        canvas.restore()
        // During speech, tiny luminous motes scatter outward and settle back when quiet.
        for (i in 0 until 28) {
            val a = t * (if (speaking) 1.45 + e * .85 else .16) + i * Math.PI * 2.0 / 28.0
            val orbit = base * (1.12f + spread * (1.4f + (i % 4) * .17f))
            val x = cx + kotlin.math.cos(a).toFloat() * orbit
            val y = cy + kotlin.math.sin(a).toFloat() * orbit * .56f
            val mote = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.HSVToColor((130 + e * 100).toInt(), floatArrayOf((hue + i * 17f + 65f) % 360f, .48f, 1f))
                setShadowLayer(base * .045f, 0f, 0f, color)
            }
            canvas.drawCircle(x, y, base * (.010f + (i % 3) * .0045f), mote)
            mote.clearShadowLayer()
        }
    }

'''
s=once(s,anchor,method+anchor,'letter orbit helper')
# Replace Build56's flat ellipse spin with camera-tilted rolling rails.
old=r'''            canvas.save()
            canvas.rotate((spin * (if (i == 0) 1.0 else if (i == 1) -1.34 else .72) * 57.2958).toFloat() + i * 58f, cx, cy)
            val rx = base * (1.16f + i * .13f)
            val ry = base * (if (i == 1) .32f else .43f)
            canvas.drawOval(cx-rx,cy-ry,cx+rx,cy+ry,railPaint)
            railPaint.clearShadowLayer()
            canvas.restore()'''
new=r'''            canvas.save()
            canvas.translate(cx, cy)
            val railCamera = android.graphics.Camera()
            railCamera.rotateX((18.0 * kotlin.math.sin(spin * (1.0 + i * .17) + i)).toFloat())
            railCamera.rotateY((29.0 * kotlin.math.cos(spin * (.76 + i * .11) + i * .7)).toFloat())
            railCamera.rotateZ((spin * (if (i == 0) 57.0 else if (i == 1) -76.0 else 41.0)).toFloat() + i * 58f)
            val railMatrix = android.graphics.Matrix()
            railCamera.getMatrix(railMatrix)
            canvas.concat(railMatrix)
            val rx = base * (1.16f + i * .13f)
            val ry = base * (if (i == 1) .32f else .43f)
            canvas.drawOval(-rx, -ry, rx, ry, railPaint)
            railPaint.clearShadowLayer()
            canvas.restore()'''
s=once(s,old,new,'camera-projected rolling orbital rails')
# Dispatch the two new animated A/N styles while keeping the original A and N styles unchanged.
old='''        if (appearanceStyle == 39) {
            drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)
        } else if (appearanceStyle == 37 || appearanceStyle == 38) {'''
new='''        if (appearanceStyle == 39) {
            drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)
        } else if (appearanceStyle == 40 || appearanceStyle == 41) {
            drawPremiumLetterOrbit(canvas,cx,cy,base,t,if (appearanceStyle == 40) "A" else "N",audioEnergy,hue)
        } else if (appearanceStyle == 37 || appearanceStyle == 38) {'''
s=once(s,old,new,'animated A N dispatch')
# Every Live entry starts with Salam; the remainder rotates through distinct, concise introductions.
start=s.index('    private fun liveWelcomePrompt(p: SharedPreferences): String {')
end=s.index('    private fun handle(t: String, key: String, p: SharedPreferences, gen: Int) {',start)
welcome=r'''    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val nameLine = if (displayName.isNotBlank()) "এরপর তাকে নাম ধরে স্বাভাবিকভাবে সম্বোধন করো: $displayName।" else "ব্যবহারকারীর নাম সংরক্ষিত নেই, তাই কোনো নাম অনুমান বা বানিয়ে বলবে না।"
        val permissionLine = "কোনো নির্দিষ্ট কাজের জন্য অতিরিক্ত অনুমতি দরকার হলে কাজের আগে কোন অনুমতি এবং কেন দরকার তা সংক্ষেপে জানাবে; স্পষ্ট সম্মতি ছাড়া কোনো অনুমতি চালু করবে না।"
        val entrance = when ((System.currentTimeMillis() / 1000L % 4L).toInt()) {
            0 -> "আমি আলো—তোমার AI সহকারী। আজকের কাজটা শুরু করতে প্রস্তুত আছি।"
            1 -> "আমি আলো। তোমার কথা শুনতে এবং দরকারি কাজে পাশে থাকতে প্রস্তুত।"
            2 -> "ALO Live চালু হয়েছে। আমি আলো—চলো, তোমার কাজটি গুছিয়ে শুরু করি।"
            else -> "আমি আলো, তোমার AI সহকারী। তুমি বললেই আমরা কাজ শুরু করতে পারি।"
        }
        return "আসসালামু আলাইকুম! $entrance $nameLine এখন কথা বলা, তথ্য খোঁজা এবং তোমার অনুমোদিত ফোনের কাজে সাহায্য করব। $permissionLine স্ক্রিন শেয়ার চালু হলে একবার সংক্ষেপে নিশ্চিত করব। স্ক্রিনের প্রতিটি পরিবর্তন, অ্যাপ বদল বা উইন্ডো ট্রানজিশন নিজে থেকে ঘোষণা করব না; তুমি নির্দিষ্ট কাজ চাইলে শুধু সেই কাজের প্রয়োজনীয় স্ক্রিন তথ্য ব্যবহার করব। অভ্যর্থনা একবারই বলব, তারপর তোমার কথা শোনার জন্য অপেক্ষা করব।"
    }

'''
s=s[:start]+welcome+s[end:]
# Screen-share entry also begins with Salam, but no unsolicited narration follows it.
s=once(s,
'''ব্যবহারকারী Android-এর সম্মতি দিয়ে Live Screen Share চালু করেছেন। সংক্ষেপে ও পরিষ্কারভাবে জানাও: ‘স্ক্রিন শেয়ার চালু হয়েছে—এখন তুমি চাইলে স্ক্রিনের কোনো কাজ করতে আমাকে বলতে পারো।’ এরপর স্ক্রিনের প্রতিটি পরিবর্তন, অ্যাপ বদল বা উইন্ডো ট্রানজিশন নিজে থেকে ঘোষণা করবে না; ব্যবহারকারী নির্দিষ্ট কাজ চাইলে শুধু কাজটির প্রয়োজনীয় স্ক্রিন তথ্য ব্যবহার করবে।''',
'''ব্যবহারকারী Android-এর সম্মতি দিয়ে Live Screen Share চালু করেছেন। প্রথমেই বলবে: ‘আসসালামু আলাইকুম!’ এরপর একবার সংক্ষেপে জানাবে: ‘স্ক্রিন শেয়ার চালু হয়েছে—এখন তুমি চাইলে স্ক্রিনের কোনো কাজ করতে আমাকে বলতে পারো।’ এরপর স্ক্রিনের প্রতিটি পরিবর্তন, অ্যাপ বদল বা উইন্ডো ট্রানজিশন নিজে থেকে ঘোষণা করবে না; ব্যবহারকারী নির্দিষ্ট কাজ চাইলে শুধু কাজটির প্রয়োজনীয় স্ক্রিন তথ্য ব্যবহার করবে।''',
'screen-share salam entry')
SRC.write_text(s,encoding='utf-8')
GRADLE.write_text(g,encoding='utf-8')
print('Build57 premium 3D orbital voice patch applied')
