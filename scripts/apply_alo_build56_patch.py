from pathlib import Path
ROOT=Path.cwd()
SRC=ROOT/'app/src/main/java/com/alo/app/AloV6.kt'
GRADLE=ROOT/'app/build.gradle.kts'
s=SRC.read_text(encoding='utf-8')
g=GRADLE.read_text(encoding='utf-8')
def once(t,a,b,label):
    n=t.count(a)
    if n!=1: raise SystemExit(f'{label}: expected one match, found {n}')
    return t.replace(a,b,1)
g=once(g,'versionCode = 66','versionCode = 67','versionCode')
g=once(g,'versionName = "55.0-Premium-3D-Orbital-Live"','versionName = "56.0-Audio-Reactive-Fragmented-3D"','versionName')
start=s.index('    private fun drawPremiumOrbitalGlass(')
brace=s.index('{',start)
depth=0; end=None
for i in range(brace,len(s)):
    if s[i]=='{': depth+=1
    elif s[i]=='}':
        depth-=1
        if depth==0:
            end=i+1; break
if end is None: raise SystemExit('Could not locate end of orbital renderer')
renderer=r'''    private fun drawPremiumOrbitalGlass(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, energy: Float, hue: Float) {
        val speaking = mode == "speaking"
        val listening = mode == "user" || mode == "listening"
        val e = energy.coerceIn(0f, 1f)
        val beat = (0.5 + 0.5 * kotlin.math.sin(t * 7.2 + e * 3.0)).toFloat()
        // Speech energy opens the shell; quiet intervals pull every fragment back into one sphere.
        val breakup = if (speaking) (0.16f + e * .84f) * (.34f + beat * .66f)
                      else if (listening) .06f + e * .18f
                      else .035f + .035f * (0.5f + 0.5f * kotlin.math.sin(t * .9)).toFloat()
        val spin = t * (if (speaking) 1.45 else .24)
        val radius = base * .70f * (1f + if (speaking) e * .07f else e * .025f)
        val cA = Color.HSVToColor(255, floatArrayOf((hue + 28f) % 360f, .72f, 1f))
        val cB = Color.HSVToColor(255, floatArrayOf((hue + 118f) % 360f, .84f, .95f))
        val cC = Color.HSVToColor(255, floatArrayOf((hue + 218f) % 360f, .86f, .34f))
        val halo = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = android.graphics.RadialGradient(cx, cy, base * 1.85f,
                intArrayOf(Color.argb(0, 145, 105, 255), Color.argb((34 + e * 45).toInt(), 105, 90, 255), Color.TRANSPARENT),
                floatArrayOf(0f, .58f, 1f), android.graphics.Shader.TileMode.CLAMP)
        }
        canvas.drawCircle(cx, cy, base * 1.85f, halo)
        halo.shader = null

        // Three independent orbital tracks rotate at different rates and tilt in perspective.
        for (i in 0 until 3) {
            val railPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE
                strokeCap = Paint.Cap.ROUND
                strokeWidth = maxOf(1.5f, base * (if (i == 1) .027f else .018f))
                color = Color.HSVToColor((150 + e * 65).toInt(), floatArrayOf((hue + i * 82f + 45f) % 360f, .48f, 1f))
                setShadowLayer(base * .09f, 0f, 0f, cA)
            }
            canvas.save()
            canvas.rotate((spin * (if (i == 0) 1.0 else if (i == 1) -1.34 else .72) * 57.2958).toFloat() + i * 58f, cx, cy)
            val rx = base * (1.16f + i * .13f)
            val ry = base * (if (i == 1) .32f else .43f)
            canvas.drawOval(cx-rx,cy-ry,cx+rx,cy+ry,railPaint)
            railPaint.clearShadowLayer()
            canvas.restore()
        }

        // A 16-panel geodesic shell. Each panel has its own transform, bevel and specular face.
        // Speech drives the panels apart; the quiet phase smoothly reassembles them.
        val panels = 16
        val shell = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val bevel = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = maxOf(1f, base * .012f)
            color = Color.argb(155, 236, 245, 255)
        }
        val shellSpin = (spin * 48.0).toFloat()
        for (i in 0 until panels) {
            val angle = (i * 360f / panels) + shellSpin
            val rad = Math.toRadians(angle.toDouble())
            val depth = (.76f + .24f * kotlin.math.cos(rad + t * .72).toFloat())
            val offset = base * (.035f + breakup * (.34f + .09f * depth))
            val px = cx + kotlin.math.cos(rad).toFloat() * offset
            val py = cy + kotlin.math.sin(rad).toFloat() * offset * .76f
            val panelRadius = radius * (1f - breakup * .055f) * depth
            val panelRotation = angle + (if (speaking) (e * 28f * kotlin.math.sin(t * 3.4 + i * .91).toFloat()) else 0f)
            canvas.save()
            canvas.translate(px, py)
            canvas.rotate(panelRotation)
            // Camera tilt makes the shard faces change perspective instead of merely scaling.
            val camera = android.graphics.Camera()
            camera.rotateX((kotlin.math.sin(t * .78 + i * .61).toFloat()) * (7f + e * 23f))
            camera.rotateY((kotlin.math.cos(t * .63 + i * .47).toFloat()) * (9f + e * 27f))
            val matrix = android.graphics.Matrix()
            camera.getMatrix(matrix)
            matrix.preTranslate(0f, 0f)
            matrix.postTranslate(0f, 0f)
            canvas.concat(matrix)
            val a0 = Math.toRadians(-90.0 - 360.0 / panels * .54)
            val a1 = Math.toRadians(-90.0 + 360.0 / panels * .54)
            val wedge = Path().apply {
                moveTo(0f, 0f)
                lineTo(kotlin.math.cos(a0).toFloat() * panelRadius, kotlin.math.sin(a0).toFloat() * panelRadius * .76f)
                quadTo(panelRadius * .10f, -panelRadius * .95f,
                    kotlin.math.cos(a1).toFloat() * panelRadius, kotlin.math.sin(a1).toFloat() * panelRadius * .76f)
                close()
            }
            val panelHue = (hue + i * 360f / panels + 35f) % 360f
            val bright = Color.HSVToColor(255, floatArrayOf(panelHue, .56f, 1f))
            val deep = Color.HSVToColor(245, floatArrayOf((panelHue + 58f) % 360f, .88f, .36f))
            shell.shader = android.graphics.LinearGradient(-panelRadius, -panelRadius, panelRadius, panelRadius,
                intArrayOf(Color.WHITE, bright, deep), floatArrayOf(0f, .38f, 1f), android.graphics.Shader.TileMode.CLAMP)
            shell.setShadowLayer(base * .075f, 0f, base * .025f, bright)
            canvas.drawPath(wedge, shell)
            shell.clearShadowLayer()
            shell.shader = null
            canvas.drawPath(wedge, bevel)
            // Moving triangular specular facet makes the surface read as cut glass.
            val glint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.argb((48 + e * 85).toInt(), 255, 255, 255) }
            val facet = Path().apply {
                moveTo(0f, 0f)
                lineTo(kotlin.math.cos(a0).toFloat() * panelRadius, kotlin.math.sin(a0).toFloat() * panelRadius * .76f)
                lineTo(panelRadius * .10f, -panelRadius * .30f)
                close()
            }
            canvas.drawPath(facet, glint)
            canvas.restore()
        }

        // Orbiting sparks accelerate with speech and drift back into the shell during reassembly.
        for (i in 0 until 22) {
            val a = t * (if (speaking) 1.25 + e * .9 else .18) + i * Math.PI * 2.0 / 22.0
            val orbit = base * (1.10f + breakup * .95f + (i % 4) * .035f)
            val x = cx + kotlin.math.cos(a).toFloat() * orbit
            val y = cy + kotlin.math.sin(a).toFloat() * orbit * .57f
            val dot = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.HSVToColor((125 + e * 100).toInt(), floatArrayOf((hue + i * 19f + 70f) % 360f, .42f, 1f))
                setShadowLayer(base * .045f, 0f, 0f, color)
            }
            canvas.drawCircle(x, y, base * (.012f + (i % 3) * .005f), dot)
            dot.clearShadowLayer()
        }

        // A small bright core is visible through the assembled crystal panels.
        val core = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = android.graphics.RadialGradient(cx-radius*.28f, cy-radius*.34f, radius*1.34f,
                intArrayOf(Color.WHITE, cA, cB, cC, Color.rgb(9, 12, 42)),
                floatArrayOf(0f, .20f, .48f, .78f, 1f), android.graphics.Shader.TileMode.CLAMP)
            setShadowLayer(base * .18f, 0f, 0f, cA)
        }
        canvas.drawCircle(cx, cy, radius * (1f - breakup * .12f), core)
        core.clearShadowLayer()
        core.shader = null
        val rim = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = maxOf(1.5f, base * .018f)
            color = Color.argb((105 + (1f-breakup)*95f).toInt(), 232, 242, 255)
        }
        canvas.drawCircle(cx, cy, radius * .985f, rim)
    }'''
s=s[:start]+renderer+s[end:]
SRC.write_text(s,encoding='utf-8')
GRADLE.write_text(g,encoding='utf-8')
print('Build56 audio-reactive fragmented 3D renderer applied')
# Build56 pipeline retry after correcting the Build55-to-Build56 version staging.

# Fix a0/a1 Kotlin scope: keep facet angles visible to both shell paths.
