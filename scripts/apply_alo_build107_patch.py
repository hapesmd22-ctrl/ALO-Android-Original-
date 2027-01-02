from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

anchor = """        // Face group: perspective head motion, neck and shoulders.
        canvas.save()"""
addition = """        // Build107: a restrained voice-reactive double halo. It is drawn only
        // while voice energy is present, and restores the shared Paint completely.
        if (active > 0.02f) {
            val haloPulse = 1f + kotlin.math.sin(t * 2.2).toFloat() * 0.025f + active * 0.06f
            val haloAlpha = (24f + active.coerceIn(0f, 1f) * 72f).toInt().coerceIn(0, 96)
            val oldHaloStyle = fill.style
            val oldHaloStrokeWidth = fill.strokeWidth
            val oldHaloColor = fill.color
            val oldHaloAlpha = fill.alpha
            val oldHaloShader = fill.shader
            fill.shader = null
            fill.style = android.graphics.Paint.Style.STROKE
            fill.strokeWidth = (base * 0.035f).coerceAtLeast(1.4f)
            fill.color = Color.argb(haloAlpha, 255, 177, 225)
            canvas.drawCircle(cx, cy + bob * 0.35f, base * 1.02f * haloPulse, fill)
            fill.strokeWidth = (base * 0.012f).coerceAtLeast(0.8f)
            fill.color = Color.argb((haloAlpha * 0.52f).toInt(), 190, 220, 255)
            canvas.drawCircle(cx, cy + bob * 0.35f, base * 1.09f * haloPulse, fill)
            fill.style = oldHaloStyle
            fill.strokeWidth = oldHaloStrokeWidth
            fill.color = oldHaloColor
            fill.alpha = oldHaloAlpha
            fill.shader = oldHaloShader
        }

        // Face group: perspective head motion, neck and shoulders.
        canvas.save()"""

if main.count(anchor) != 1:
    raise SystemExit(f"Build107 avatar insertion anchor mismatch: {main.count(anchor)}")
main = main.replace(anchor, addition, 1)

if gradle.count("versionCode = 117") != 1 or gradle.count('versionName = "106.0-Phone-Capabilities-Upgrade"') != 1:
    raise SystemExit("Build107 version anchor mismatch; refusing unsafe version update")
gradle = gradle.replace("versionCode = 117", "versionCode = 118", 1)
gradle = gradle.replace(
    'versionName = "106.0-Phone-Capabilities-Upgrade"',
    'versionName = "107.0-Premium-Experience-Final"',
    1
)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build107 premium voice-reactive avatar polish applied.")
