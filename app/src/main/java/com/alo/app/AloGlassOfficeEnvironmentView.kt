package com.alo.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.os.SystemClock
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import kotlin.math.sin

/**
 * One persistent, low-cost glass office environment behind every ALO section.
 * Real agent state is read from AloMultiAgentRegistry; no counters or fabricated activity.
 */
internal class AloGlassOfficeHost(context: Context, content: View) : FrameLayout(context) {
    init {
        setWillNotDraw(false)
        clipChildren = false
        clipToPadding = false
        setBackgroundColor(Color.TRANSPARENT)
        addView(AloGlassOfficeEnvironmentView(context),
            LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        content.setBackgroundColor(Color.TRANSPARENT)
        makeGlass(content, true)
        addView(content, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
    }

    private fun makeGlass(view: View, isRoot: Boolean = false) {
        if (isRoot) {
            view.background = null
        } else {
            view.background?.mutate()?.let { drawable ->
                drawable.alpha = 190
                view.background = drawable
            }
        }
        if (view is ViewGroup) {
            for (i in 0 until view.childCount) makeGlass(view.getChildAt(i))
        }
    }
}

/** Canvas-rendered perspective office wallpaper, shared by Home, Chat, Live, Settings and all other pages. */
internal class AloGlassOfficeEnvironmentView(context: Context) : View(context) {
    private val density = resources.displayMetrics.density
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val line = Paint(Paint.ANTI_ALIAS_FLAG)
    private val glow = Paint(Paint.ANTI_ALIAS_FLAG)
    private val glass = Paint(Paint.ANTI_ALIAS_FLAG)
    private var attached = false
    private val accents = intArrayOf(
        0xFF69D8FF.toInt(), 0xFFB28CFF.toInt(), 0xFF63E2B2.toInt(), 0xFFFFB56E.toInt()
    )
    private val accent = runCatching {
        val prefs = context.getSharedPreferences("alo", Context.MODE_PRIVATE)
        accents[prefs.getInt("alo_theme", 0).mod(accents.size)]
    }.getOrDefault(accents[0])

    init { setWillNotDraw(false); isClickable = false; importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO }

    override fun onAttachedToWindow() { super.onAttachedToWindow(); attached = true; postInvalidateOnAnimation() }
    override fun onDetachedFromWindow() { attached = false; super.onDetachedFromWindow() }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return
        val t = SystemClock.uptimeMillis() / 1700f
        val horizon = h * .43f

        fill.shader = LinearGradient(0f, 0f, w, h,
            intArrayOf(0xFF07101E.toInt(), 0xFF11182C.toInt(), 0xFF090F1D.toInt()),
            null, Shader.TileMode.CLAMP)
        canvas.drawRect(0f, 0f, w, h, fill)
        fill.shader = RadialGradient(w * (.24f + .025f * sin(t)), h * .22f, w * .72f,
            intArrayOf((0x32000000 or (accent and 0x00FFFFFF)), Color.TRANSPARENT),
            null, Shader.TileMode.CLAMP)
        canvas.drawRect(0f, 0f, w, h, fill)
        fill.shader = RadialGradient(w * .82f, h * .66f, w * .52f,
            intArrayOf(0x263D8BC4, Color.TRANSPARENT), null, Shader.TileMode.CLAMP)
        canvas.drawRect(0f, 0f, w, h, fill)
        fill.shader = null

        // Distant glass walls and connected rooms, deliberately subdued behind page content.
        glass.color = 0x1C8BC8E8
        canvas.drawRoundRect(RectF(w*.035f, h*.12f, w*.965f, h*.83f), 24f*density, 24f*density, glass)
        line.style = Paint.Style.STROKE
        line.strokeWidth = 1.1f*density
        line.color = 0x4A8CCBE5
        canvas.drawRoundRect(RectF(w*.035f, h*.12f, w*.965f, h*.83f), 24f*density, 24f*density, line)
        line.color = 0x3874B6D2
        canvas.drawLine(w*.34f, h*.14f, w*.34f, h*.82f, line)
        canvas.drawLine(w*.66f, h*.14f, w*.66f, h*.82f, line)
        canvas.drawLine(w*.045f, horizon, w*.955f, horizon, line)

        // Perspective floor rails converge into the office, creating depth without a separate GL surface.
        line.color = 0x326CC2E5
        for (i in 0..8) {
            val x = w * (i / 8f)
            canvas.drawLine(w*.5f, horizon, x, h*.94f, line)
        }
        for (i in 1..5) {
            val y = horizon + (h*.51f) * (i / 6f)
            canvas.drawLine(w*.04f, y, w*.96f, y, line)
        }
        line.style = Paint.Style.FILL

        val agents = runCatching { AloMultiAgentRegistry.snapshot() }.getOrDefault(emptyList())
        val positions = arrayOf(.12f,.27f,.42f,.58f,.73f,.88f)
        agents.take(6).forEachIndexed { index, agent ->
            val x = w * positions[index]
            val row = if (index < 3) .57f else .72f
            val y = h * row
            val isWorking = agent.state == "working"
            val isDone = agent.state == "completed"
            val isFailed = agent.state == "failed"
            val c = when {
                isWorking -> accent
                isDone -> 0xFF63E2B2.toInt()
                isFailed -> 0xFFFFB56E.toInt()
                else -> 0xFF75A9C5.toInt()
            }
            val phase = t * if (isWorking) 2.8f else .8f
            val bob = if (isWorking) sin(phase + index).toFloat()*2.2f*density
                      else sin(phase + index).toFloat()*.7f*density
            val pulse = if (isWorking) .78f + .22f*sin(phase).toFloat() else .62f
            // Ambient light behind the character.
            glow.shader = RadialGradient(x, y-13f*density, 34f*density,
                intArrayOf(((pulse*75).toInt().coerceIn(0,90) shl 24) or (c and 0x00FFFFFF), Color.TRANSPARENT),
                null, Shader.TileMode.CLAMP)
            canvas.drawCircle(x, y-8f*density, 34f*density, glow)
            glow.shader = null
            // Glass workstation.
            glass.color = 0x2A8BD0E8
            canvas.drawRoundRect(RectF(x-19*density,y+10*density,x+19*density,y+17*density),
                3*density,3*density,glass)
            line.color = 0x668BC9E2
            line.strokeWidth = .8f*density
            line.style = Paint.Style.STROKE
            canvas.drawRoundRect(RectF(x-19*density,y+10*density,x+19*density,y+17*density),
                3*density,3*density,line)
            line.style = Paint.Style.FILL
            // Small translucent character silhouette.
            fill.color = 0xAA10243A.toInt()
            canvas.drawRoundRect(RectF(x-7*density,y-4*density+bob,x+7*density,y+11*density+bob),
                5*density,5*density,fill)
            fill.color = c
            canvas.drawCircle(x,y-12*density+bob,5.2f*density,fill)
            fill.color = 0xCCB9D8E8.toInt()
            canvas.drawRoundRect(RectF(x-10*density,y-1*density+bob,x-6*density,y+7*density+bob),
                2*density,2*density,fill)
            canvas.drawRoundRect(RectF(x+6*density,y-1*density+bob,x+10*density,y+7*density+bob),
                2*density,2*density,fill)
            // Activity is represented by the character's light and movement, never by a number.
            if (isWorking) {
                line.color = c
                line.strokeWidth = 1.5f*density
                canvas.drawLine(x+9*density,y+2*density+bob,x+15*density,y+6*density+bob,line)
            } else if (isDone) {
                line.color = 0xBB63E2B2.toInt()
                line.strokeWidth = 1.2f*density
                canvas.drawCircle(x,y-12*density+bob,8.5f*density,line)
            } else if (isFailed) {
                line.color = 0xCCFFB56E.toInt()
                line.strokeWidth = 1.5f*density
                canvas.drawLine(x-5*density,y-20*density+bob,x+5*density,y-20*density+bob,line)
            }
        }

        // Soft reflective sweep, like a moving highlight across a sheet of glass.
        val sweepX = w * (.18f + .64f * ((t*.09f)%1f))
        line.color = 0x167BD6F2
        line.strokeWidth = 2f*density
        canvas.drawLine(sweepX, h*.14f, sweepX+w*.09f, h*.81f, line)

        if (attached && isShown) postInvalidateDelayed(66L)
    }
}
