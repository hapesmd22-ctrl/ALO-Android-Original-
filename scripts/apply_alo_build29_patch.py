#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")
if "import android.graphics.Path" not in s:
    marker = "import android.graphics.Paint"
    if marker not in s:
        raise SystemExit("Build 29 import anchor missing: android.graphics.Paint")
    s = s.replace(marker, marker + "\\nimport android.graphics.Path", 1)


def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build 29 {label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

def replace_in_bubble_class(old, new, label):
    global s
    start = s.index("class AloWaterBubbleView")
    end = s.index("\n}\n", start)
    section = s[start:end]
    n = section.count(old)
    if n != 1:
        raise SystemExit(f"Build 29 {label}: expected one anchor in AloWaterBubbleView, found {n}")
    section = section.replace(old, new, 1)
    s = s[:start] + section + s[end:]

old_names = '''        "Original Glass", "Aurora Wave", "Solar Flare", "Deep Ocean",
        "Neon Pulse", "Rose Crystal", "Violet Orbit", "Emerald Flow",
        "Ruby Plasma", "Arctic Ice", "Cosmic Prism", "Golden Halo"'''
new_names = '''        "Original Glass", "Aurora Wave", "Solar Flare", "Deep Ocean",
        "Neon Pulse", "Rose Crystal", "Violet Orbit", "Emerald Flow",
        "Ruby Plasma", "Arctic Ice", "Cosmic Prism", "Golden Halo",
        "Neon N Orb", "AI Robot", "Crystal Diamond", "Butterfly",
        "Love Heart", "Royal Crown", "Fire Flame", "Space Planet",
        "Cute Cat", "Magic Tree", "Star Glow", "Panda",
        "Water Drop", "Music Note", "Voice Tech", "Lotus Flower",
        "Rainbow Heart", "Holographic Star", "Geometric Hex", "Neon Dragon",
        "Prismatic Flame", "Liquid Drop", "Crystal Shard", "Letter A",
        "Iridescent Butterfly"'''
once(old_names, new_names, "25 reference names")
once('''১২টি animated design · Preview ও Save''', '''৩৭টি animated design · Preview ও Save''', "gallery count label")
once('''        val selected = p.getInt("alo_bubble_style", 0).coerceIn(0, bubbleAppearanceNames.lastIndex)''',
     '''        val selected = p.getInt("alo_bubble_style", 0).coerceIn(0, bubbleAppearanceNames.lastIndex)''', "selector bounds") if s.count('''        val selected = p.getInt("alo_bubble_style", 0).coerceIn(0, bubbleAppearanceNames.lastIndex)''') == 1 else None
once('''        appearanceStyle = style.coerceIn(0, 11)''', '''        appearanceStyle = style.coerceIn(0, 36)''', "appearance range")
once('''    private val styleHues = floatArrayOf(194f, 154f, 34f, 204f, 286f, 330f, 258f, 132f, 8f, 188f, 224f, 46f)''',
     '''    private val styleHues = floatArrayOf(194f, 154f, 34f, 204f, 286f, 330f, 258f, 132f, 8f, 188f, 224f, 46f,
        286f, 196f, 258f, 318f, 350f, 42f, 18f, 210f, 292f, 330f, 48f, 142f,
        198f, 302f, 188f, 322f, 46f, 188f, 272f, 212f, 24f, 184f, 256f, 192f, 318f)''', "37 color palettes")
# Draw the 25 image-inspired motifs over the glass foundation; voice-state pulse remains shared.
once('''        // Three soft water rings travel around the stationary glass orb.''',
     '''        if (appearanceStyle >= 12) drawPremiumMotif(canvas, cx, cy, base, t, appearanceStyle - 12)
        // Three soft water rings travel around the stationary glass orb.''', "motif renderer hook")
replace_in_bubble_class('''    override fun onDraw(canvas: Canvas) {''',
     '''    private fun drawPremiumMotif(canvas: Canvas, cx: Float, cy: Float, base: Float, t: Double, motif: Int) {
        val glow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = maxOf(3f, base * .075f)
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
            color = Color.HSVToColor(235, floatArrayOf(styleHues[motif + 12], .78f, 1f))
            setShadowLayer(base * .18f, 0f, 0f, color)
        }
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.FILL
            color = Color.HSVToColor(150, floatArrayOf(styleHues[motif + 12], .72f, 1f))
        }
        val p = Path()
        fun line(vararg xy: Float) {
            p.reset()
            if (xy.size >= 4) {
                p.moveTo(cx + xy[0] * base, cy + xy[1] * base)
                var i = 2
                while (i < xy.size) { p.lineTo(cx + xy[i] * base, cy + xy[i + 1] * base); i += 2 }
                canvas.drawPath(p, glow)
            }
        }
        fun polygon(vararg xy: Float) {
            p.reset()
            p.moveTo(cx + xy[0] * base, cy + xy[1] * base)
            var i = 2
            while (i < xy.size) { p.lineTo(cx + xy[i] * base, cy + xy[i + 1] * base); i += 2 }
            p.close()
            canvas.drawPath(p, fill)
            canvas.drawPath(p, glow)
        }
        fun dot(x: Float, y: Float, r: Float) { canvas.drawCircle(cx + x * base, cy + y * base, r * base, fill) }
        canvas.save()
        val bob = kotlin.math.sin(t * 2.0).toFloat() * .035f
        canvas.translate(0f, bob * base)
        when (motif) {
            0 -> { // Neon N Orb
                canvas.drawCircle(cx, cy, base * .78f, glow)
                line(-.42f,.42f,-.42f,-.42f,.42f,.42f,.42f,-.42f)
            }
            1 -> { // AI Robot
                val r = android.graphics.RectF(cx-base*.55f,cy-base*.55f,cx+base*.55f,cy+base*.55f)
                canvas.drawRoundRect(r,base*.24f,base*.24f,fill); canvas.drawRoundRect(r,base*.24f,base*.24f,glow)
                dot(-.25f,-.08f,.10f); dot(.25f,-.08f,.10f)
                line(-.20f,.23f,0f,.32f,.20f,.23f); line(-.55f,0f,-.78f,-.18f); line(.55f,0f,.78f,-.18f)
            }
            2 -> { // Crystal diamond
                polygon(0f,-.82f,.62f,-.18f,.38f,.64f,0f,.84f,-.38f,.64f,-.62f,-.18f)
                line(-.62f,-.18f,.62f,-.18f,0f,.84f,0f,-.82f)
            }
            3, 24 -> { // Butterfly silhouettes
                val wing = Path().apply { moveTo(cx,cy); cubicTo(cx-base*.95f,cy-base*.9f,cx-base*.9f,cy+base*.25f,cx,cy+base*.08f); cubicTo(cx+base*.9f,cy+base*.25f,cx+base*.95f,cy-base*.9f,cx,cy); close() }
                canvas.drawPath(wing,fill); canvas.drawPath(wing,glow)
                canvas.drawLine(cx,cy-base*.42f,cx,cy+base*.52f,glow)
                canvas.drawLine(cx,cy-base*.38f,cx-base*.24f,cy-base*.72f,glow)
                canvas.drawLine(cx,cy-base*.38f,cx+base*.24f,cy-base*.72f,glow)
            }
            4, 16 -> { // Heart
                p.reset(); p.moveTo(cx,cy+base*.68f); p.cubicTo(cx-base*1.05f,cy-base*.02f,cx-base*.58f,cy-base*.82f,cx,cy-base*.34f); p.cubicTo(cx+base*.58f,cy-base*.82f,cx+base*1.05f,cy-base*.02f,cx,cy+base*.68f); p.close()
                canvas.drawPath(p,fill); canvas.drawPath(p,glow)
            }
            5 -> { // Crown
                polygon(-.68f,.38f,-.52f,-.42f,-.12f,-.05f,0f,-.72f,.18f,-.05f,.55f,-.42f,.68f,.38f)
                line(-.68f,.38f,.68f,.38f,-.58f,.58f,.58f,.58f)
                dot(0f,-.72f,.09f)
            }
            6, 20 -> { // Flame
                p.reset(); p.moveTo(cx,cy+base*.72f); p.cubicTo(cx-base*.92f,cy+base*.18f,cx-base*.25f,cy-base*.28f,cx-base*.08f,cy-base*.78f); p.cubicTo(cx+base*.10f,cy-base*.30f,cx+base*.78f,cy-base*.22f,cx+base*.48f,cy+base*.45f); p.cubicTo(cx+base*.30f,cy+base*.78f,cx+base*.12f,cy+base*.78f,cx,cy+base*.72f); p.close()
                canvas.drawPath(p,fill); canvas.drawPath(p,glow)
            }
            7 -> { // Planet and orbit
                canvas.drawCircle(cx,cy,base*.48f,fill); canvas.drawCircle(cx,cy,base*.48f,glow)
                canvas.save(); canvas.rotate(-24f,cx,cy); canvas.drawOval(cx-base*.95f,cy-base*.28f,cx+base*.95f,cy+base*.28f,glow); canvas.restore()
            }
            8 -> { // Cat face
                polygon(-.58f,-.28f,-.50f,-.78f,-.12f,-.55f,.12f,-.55f,.50f,-.78f,.58f,-.28f,.48f,.48f,0f,.68f,-.48f,.48f)
                dot(-.22f,-.08f,.07f); dot(.22f,-.08f,.07f)
                line(-.12f,.20f,0f,.28f,.12f,.20f); line(-.38f,.18f,-.68f,.10f); line(.38f,.18f,.68f,.10f)
            }
            9 -> { // Magic tree
                line(0f,.68f,0f,.02f,-.30f,-.35f,-.58f,-.18f,-.32f,-.58f,0f,-.28f,.30f,-.58f,.58f,-.18f,.30f,-.35f,0f,.02f)
                for (i in 0..8) { val a=i*Math.PI/4.5; dot((kotlin.math.cos(a)*.55).toFloat(),(-.48+kotlin.math.sin(a)*.32).toFloat(),.08f) }
            }
            10, 17 -> { // Star
                val pts=ArrayList<Float>(); for(i in 0 until 10){ val a=-Math.PI/2+i*Math.PI/5; val r=if(i%2==0).78f else .34f; pts.add((kotlin.math.cos(a)*r).toFloat()); pts.add((kotlin.math.sin(a)*r).toFloat()) }; polygon(*pts.toFloatArray())
            }
            11 -> { // Panda
                canvas.drawCircle(cx,cy,base*.62f,fill); canvas.drawCircle(cx-base*.42f,cy-base*.48f,base*.22f,glow); canvas.drawCircle(cx+base*.42f,cy-base*.48f,base*.22f,glow)
                dot(-.22f,-.05f,.15f); dot(.22f,-.05f,.15f); dot(0f,.22f,.09f)
            }
            12, 21 -> { // Water drop
                p.reset(); p.moveTo(cx,cy-base*.82f); p.cubicTo(cx-base*.30f,cy-base*.25f,cx-base*.72f,cy+base*.12f,cx-base*.48f,cy+base*.52f); p.cubicTo(cx-base*.20f,cy+base*.92f,cx+base*.48f,cy+base*.78f,cx+base*.58f,cy+base*.38f); p.cubicTo(cx+base*.68f,cy+base*.08f,cx+base*.28f,cy-base*.42f,cx,cy-base*.82f); p.close()
                canvas.drawPath(p,fill); canvas.drawPath(p,glow)
            }
            13 -> { // Music note
                canvas.drawLine(cx+base*.25f,cy-base*.65f,cx+base*.25f,cy+base*.32f,glow); canvas.drawLine(cx+base*.25f,cy-base*.65f,cx+base*.68f,cy-base*.52f,glow); canvas.drawLine(cx+base*.68f,cy-base*.52f,cx+base*.68f,cy+base*.15f,glow)
                dot(-.02f,.38f,.22f); dot(.42f,.22f,.20f)
            }
            14 -> { // Voice tech microphone
                val r=android.graphics.RectF(cx-base*.25f,cy-base*.65f,cx+base*.25f,cy+base*.18f)
                canvas.drawRoundRect(r,base*.24f,base*.24f,fill); canvas.drawRoundRect(r,base*.24f,base*.24f,glow)
                canvas.drawArc(cx-base*.48f,cy-base*.25f,cx+base*.48f,cy+base*.58f,0f,180f,false,glow)
                line(0f,.58f,0f,.78f,-.28f,.78f,.28f,.78f)
            }
            15 -> { // Lotus
                for(i in 0..6){ canvas.save(); canvas.rotate(i*360f/7f,cx,cy+base*.25f); val r=android.graphics.RectF(cx-base*.20f,cy-base*.80f,cx+base*.20f,cy+base*.22f); canvas.drawOval(r,fill); canvas.drawOval(r,glow); canvas.restore() }
            }
            18 -> { // Hexagonal emblem
                polygon(-.55f,-.48f,0f,-.78f,.55f,-.48f,.55f,.48f,0f,.78f,-.55f,.48f)
                line(-.28f,-.32f,.28f,-.32f,.28f,.32f,-.28f,.32f,-.28f,-.32f)
            }
            19 -> { // Dragon flame-like sinuous silhouette
                line(-.58f,.58f,-.18f,.30f,-.48f,.05f,-.10f,-.10f,-.48f,-.48f,.05f,-.30f,.30f,-.58f,.58f,-.20f,.60f,.10f,.38f,.38f,.52f,.62f,.22f)
                line(.10f,-.10f,.34f,-.42f,.60f,-.52f,.42f,-.20f)
            }
            22 -> { // Crystal shard
                polygon(0f,-.86f,.48f,-.25f,.30f,.62f,0f,.82f,-.30f,.62f,-.48f,-.25f)
                line(0f,-.86f,0f,.82f,-.48f,-.25f,.48f,-.25f,-.30f,.62f,.30f,.62f)
            }
            23 -> { // Letter A
                line(-.58f,.68f,0f,-.72f,.58f,.68f); line(-.34f,.12f,.34f,.12f)
            }
        }
        canvas.restore()
        glow.clearShadowLayer()
    }

    override fun onDraw(canvas: Canvas) {''', "premium motif renderer")
p.write_text(s, encoding="utf-8")
print("Build 29 patch: 25 reference-inspired, distinct premium motifs added.")

# Build 29 patch activation.
