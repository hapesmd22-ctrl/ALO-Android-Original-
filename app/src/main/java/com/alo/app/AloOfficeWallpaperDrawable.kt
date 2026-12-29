package com.alo.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.drawable.Drawable
import android.os.SystemClock
import kotlin.math.sin

/** Lightweight animated ambient office wallpaper; uses no GL surface or extra permissions. */
internal class AloOfficeWallpaperDrawable(context: Context) : Drawable() {
    private val density = context.resources.displayMetrics.density
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val roomPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val tick = object : Runnable {
        override fun run() { invalidateSelf(); scheduleSelf(this, SystemClock.uptimeMillis() + 90L) }
    }
    private val accent = runCatching {
        val p = context.getSharedPreferences("alo", Context.MODE_PRIVATE)
        val colors = intArrayOf(0xFF69D8FF.toInt(), 0xFFB28CFF.toInt(), 0xFF63E2B2.toInt(), 0xFFFFB56E.toInt())
        colors[p.getInt("alo_theme", 0).coerceIn(0, colors.lastIndex) % colors.size]
    }.getOrDefault(0xFF69D8FF.toInt())
    override fun draw(canvas: Canvas) {
        val b = bounds
        val w = b.width().toFloat()
        val h = b.height().toFloat()
        if (w <= 0f || h <= 0f) return
        val t = SystemClock.uptimeMillis() / 1800f
        paint.shader = LinearGradient(0f, 0f, w, h,
            intArrayOf(0xFF07101F.toInt(), 0xFF10162B.toInt(), 0xFF080D1A.toInt()),
            null, Shader.TileMode.CLAMP)
        canvas.drawRect(b, paint)
        paint.shader = RadialGradient(w * (.22f + .035f * sin(t)), h * .24f,
            w * .58f, intArrayOf((accent and 0x00FFFFFF) or 0x26000000, Color.TRANSPARENT),
            null, Shader.TileMode.CLAMP)
        canvas.drawRect(b, paint)
        paint.shader = RadialGradient(w * (.78f + .025f * sin(t * .73f)), h * .72f,
            w * .48f, intArrayOf(0x263C9EDB, Color.TRANSPARENT), null, Shader.TileMode.CLAMP)
        canvas.drawRect(b, paint)
        paint.shader = null
        val floorY = h * .79f
        roomPaint.color = 0x203D6C8D
        canvas.drawRoundRect(RectF(w*.07f,h*.18f,w*.93f,floorY),18f*density,18f*density,roomPaint)
        roomPaint.color = 0x303B83A5
        roomPaint.style = Paint.Style.STROKE
        roomPaint.strokeWidth = 1f*density
        canvas.drawLine(w*.34f,h*.2f,w*.34f,floorY,roomPaint)
        canvas.drawLine(w*.66f,h*.2f,w*.66f,floorY,roomPaint)
        canvas.drawLine(w*.07f,h*.53f,w*.93f,h*.53f,roomPaint)
        roomPaint.style = Paint.Style.FILL
        val glow = .55f + .25f * sin(t * 1.4f)
        for (i in 0..5) {
            val x = w * (.14f + i * .144f)
            val y = h * (.43f + if (i % 2 == 0) .035f else -.015f)
            roomPaint.color = (0x18000000 or (accent and 0x00FFFFFF))
            canvas.drawCircle(x,y,13f*density,roomPaint)
            roomPaint.color = if (i % 2 == 0) 0xAA18344A.toInt() else 0xAA252344.toInt()
            canvas.drawRoundRect(RectF(x-8*density,y+15*density,x+8*density,y+54*density),5*density,5*density,roomPaint)
            roomPaint.color = (0x66000000 or (accent and 0x00FFFFFF))
            canvas.drawCircle(x,y-10*density,4.5f*density*glow,roomPaint)
        }
        paint.color = 0x334ED9FF
        paint.strokeWidth = 1f*density
        canvas.drawLine(0f,floorY,w,floorY,paint)
        scheduleSelf(tick, SystemClock.uptimeMillis() + 90L)
    }
    override fun setAlpha(alpha: Int) { paint.alpha = alpha }
    @Suppress("DEPRECATION")
    override fun setColorFilter(colorFilter: android.graphics.ColorFilter?) { paint.colorFilter = colorFilter }
    @Deprecated("Deprecated in Android")
    override fun getOpacity(): Int = android.graphics.PixelFormat.TRANSLUCENT
}
