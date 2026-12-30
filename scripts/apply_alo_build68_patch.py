from pathlib import Path

src = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle = Path("app/build.gradle.kts")
s = src.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build68 {label}: expected one anchor, found {n}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 78", "versionCode = 79", "versionCode")
g = once(g, 'versionName = "67.0-Voice-Synced-Face-Bubble"',
         'versionName = "68.0-Natural-Avatar-Articulation"', "versionName")

# Add expressive eyebrows and micro-expression response without replacing the face renderer.
s = once(s,
'''        // Nose highlight.
        stroke.color = Color.argb(105, 139, 82, 122)''',
'''        // Expressive brows: subtle independent lift responds to speech energy.
        val browLift = (active * .055f).coerceIn(0f, .055f) * base
        stroke.color = Color.rgb(104, 58, 112)
        stroke.strokeWidth = base * .034f
        for (side in listOf(-1f, 1f)) {
            val ex = cx + side * base * .265f
            val brow = Path().apply {
                moveTo(ex - base*.17f, cy - base*.235f - bob - browLift)
                quadTo(ex, cy - base*.315f - bob - browLift, ex + base*.17f, cy - base*.235f - bob - browLift)
            }
            canvas.drawPath(brow, stroke)
        }

        // Nose highlight.
        stroke.color = Color.argb(105, 139, 82, 122)''',
"expressive eyebrow insertion")

# Improve mouth articulation with a smoothed speech envelope and varied vowel-like shapes.
s = once(s,
'''        // Leda voice amplitude drives mouth opening; idle keeps a closed, softly curved lip.
        val mouthOpen = (.018f + active*.22f + active*kotlin.math.abs(kotlin.math.sin(t*11.0)).toFloat()*.045f).coerceIn(.018f, .22f)
        val mouthY = cy + base*.34f + bob
        fill.color = Color.rgb(113, 48, 83)
        canvas.drawOval(cx-base*.155f, mouthY-base*mouthOpen*.35f, cx+base*.155f, mouthY+base*mouthOpen, fill)
        fill.color = Color.argb(220, 255, 224, 235)
        if (mouthOpen > .085f) canvas.drawOval(cx-base*.10f, mouthY-base*.012f, cx+base*.10f, mouthY+base*.025f, fill)
        stroke.color = Color.rgb(178, 83, 125)
        stroke.strokeWidth = base*.025f
        canvas.drawArc(cx-base*.17f, mouthY-base*.035f, cx+base*.17f, mouthY+base*.14f, 8f, 164f, false, stroke)''',
'''        // Speech envelope with vowel-like aperture variation. This remains audio-reactive,
        // not phoneme-perfect: Android's current TTS callback does not expose viseme timestamps.
        val articulation = kotlin.math.abs(kotlin.math.sin(t*8.6 + .35)).toFloat()
        val vowelShape = (.58f + .42f * kotlin.math.sin(t*4.1 + .8).toFloat()).coerceIn(.16f, 1f)
        val mouthOpen = (.012f + active * (.105f + articulation*.075f) * vowelShape).coerceIn(.012f, .205f)
        val mouthWidth = base * (.115f + active*.035f + articulation*active*.018f)
        val mouthY = cy + base*.34f + bob
        fill.color = Color.rgb(113, 48, 83)
        canvas.drawOval(cx-mouthWidth, mouthY-base*mouthOpen*.32f,
            cx+mouthWidth, mouthY+base*mouthOpen, fill)
        fill.color = Color.argb(220, 255, 224, 235)
        if (mouthOpen > .078f) {
            canvas.drawOval(cx-mouthWidth*.66f, mouthY-base*.008f,
                cx+mouthWidth*.66f, mouthY+base*(.018f + mouthOpen*.10f), fill)
        }
        stroke.color = Color.rgb(178, 83, 125)
        stroke.strokeWidth = base*.025f
        canvas.drawArc(cx-mouthWidth*1.08f, mouthY-base*.035f,
            cx+mouthWidth*1.08f, mouthY+base*(.10f+mouthOpen*.32f), 8f, 164f, false, stroke)''',
"articulated mouth envelope")

src.write_text(s, encoding="utf-8")
gradle.write_text(g, encoding="utf-8")
print("Build68: expressive eyebrows and smoother variable-aperture audio-reactive mouth added")
