#!/usr/bin/env python3
from pathlib import Path

root = Path("app/src/main/java/com/alo/app")
view_path = root / "AloGlassOfficeEnvironmentView.kt"
v = view_path.read_text(encoding="utf-8")

def once(old, new, label):
    global v
    count = v.count(old)
    if count != 1:
        raise SystemExit(f"Build 39 {label}: expected one anchor, found {count}")
    v = v.replace(old, new, 1)

# Keep the shared environment as the first, visible layer and make page surfaces
# translucent enough that the wallpaper is genuinely visible beneath them.
once('''        addView(AloGlassOfficeEnvironmentView(context),
            LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        content.setBackgroundColor(Color.TRANSPARENT)
        makeGlass(content, true)
        addView(content, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))''',
'''        val environment = AloGlassOfficeEnvironmentView(context).apply {
            visibility = View.VISIBLE
            alpha = 1f
            isEnabled = false
            importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
        }
        addView(environment, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        content.setBackgroundColor(Color.TRANSPARENT)
        makeGlass(content, true)
        addView(content, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        // Explicitly preserve the intended z-order after the Activity content is attached.
        environment.bringToFront()
        content.bringToFront()''', "host layer ordering")

once("drawable.alpha = 190", "drawable.alpha = 104", "translucent foreground surfaces")

# Freeze the animation clock while Paused is selected; resume from live time otherwise.
once('''        val signal = AloGlassOfficeSignals.snapshot()
        // The selected mode changes both motion cadence and rendered intensity immediately.
        val speed = if (signal.officeMode == "calm") 0.42f else 1f
        val t = SystemClock.uptimeMillis() / 1700f * speed''',
'''        val signal = AloGlassOfficeSignals.snapshot()
        // Paused holds one deterministic frame; Calm runs at a slower clock.
        val rawTime = SystemClock.uptimeMillis() / 1700f
        val t = when (signal.officeMode) {
            "paused" -> pausedFrameTime ?: rawTime.also { pausedFrameTime = it }
            "calm" -> { pausedFrameTime = null; rawTime * 0.42f }
            else -> { pausedFrameTime = null; rawTime }
        }''', "mode-specific render clock")

# A dedicated frozen-frame value must survive redraws while paused.
once('''    private var attached = false
    private val accents''',
'''    private var attached = false
    private var pausedFrameTime: Float? = null
    private val accents''', "paused frame state")

# Strengthen the office architecture lines so they remain discernible through mobile UI.
once("glass.color = 0x1C8BC8E8", "glass.color = 0x328BC8E8", "glass wall visibility")
once("line.color = 0x4A8CCBE5", "line.color = 0x788CCBE5", "glass frame visibility")
once("line.color = 0x3874B6D2", "line.color = 0x5874B6D2", "partition visibility")
once("line.color = 0x326CC2E5", "line.color = 0x526CC2E5", "floor rail visibility")

# Give Dim a clearly different appearance while retaining visible office geometry.
once("fill.color = 0x70000000", "fill.color = 0x85000000.toInt()", "dim mode contrast")

view_path.write_text(v, encoding="utf-8")

gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 49") != 1 or g.count('versionName = "38.0-Glass-Office-Controls-Live-Refresh"') != 1:
    raise SystemExit("Build 39: unexpected Build 38 version metadata")
g = g.replace("versionCode = 49", "versionCode = 50", 1)
g = g.replace('versionName = "38.0-Glass-Office-Controls-Live-Refresh"', 'versionName = "39.0-Glass-Office-Rendering-Fix"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build 39: visible Glass Office layering, translucent UI surfaces and deterministic mode rendering applied.")

# Build 39 rendering verification trigger.
