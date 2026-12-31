from pathlib import Path
import shutil

ROOT=Path(".")
def once(text,old,new,label):
    n=text.count(old)
    if n!=1: raise SystemExit(f"Build86 {label}: expected one anchor, found {n}")
    return text.replace(old,new,1)

g=ROOT/"app/build.gradle.kts"
s=g.read_text(encoding="utf-8")
s=once(s,"versionCode = 96","versionCode = 97","versionCode")
s=once(s,'versionName = "85.0-New-Year-Celebration-Edition"','versionName = "86.0-Repeating-New-Year-Mode"',"versionName")
g.write_text(s,encoding="utf-8")

raw=ROOT/"app/src/main/res/raw"
raw.mkdir(parents=True,exist_ok=True)
for n in (1,2):
    src=ROOT/f"assets/alo_newyear_{n}.mp4"
    if not src.is_file() or src.stat().st_size<10000: raise SystemExit(f"Missing offline video {src}")
    shutil.copy2(src,raw/f"alo_newyear_{n}.mp4")

p=ROOT/"app/src/main/java/com/alo/app/AloV6.kt"
s=p.read_text(encoding="utf-8")
s=once(s,"class MainActivity : Activity(), TextToSpeech.OnInitListener {",'''class MainActivity : Activity(), TextToSpeech.OnInitListener {
    private var newYearOverlay: FrameLayout? = null
    private val newYearHandler = Handler(Looper.getMainLooper())
    private var newYearTick: Runnable? = null
    private var newYearVideoIndex = 0
''',"overlay state")
anchor='''    override fun onCreate(b: Bundle?) {
        super.onCreate(b)'''
methods=r"""    private fun dismissNewYearMode() {
        newYearTick?.let { newYearHandler.removeCallbacks(it) }
        newYearTick = null
        val overlay = newYearOverlay
        newYearOverlay = null
        try { (overlay?.parent as? android.view.ViewGroup)?.removeView(overlay) } catch (_: Exception) {}
    }

    private fun showNewYearMode() {
        if (!::p.isInitialized || currentScreen != "home" || newYearOverlay != null ||
            !p.getBoolean("alo_newyear_mode_enabled", true)) return
        val host = content
        if (host.width <= 0 || host.height <= 0) { host.post { showNewYearMode() }; return }

        val overlay = FrameLayout(this).apply { setBackgroundColor(0xFF050713.toInt()); elevation = dp(40).toFloat() }
        newYearOverlay = overlay
        val video = VideoView(this).apply { setBackgroundColor(0xFF050713.toInt()) }
        overlay.addView(video, FrameLayout.LayoutParams(-1, -1))
        fun playClip(index: Int) {
            val name = if (index % 2 == 0) "alo_newyear_1" else "alo_newyear_2"
            val id = resources.getIdentifier(name, "raw", packageName)
            if (id == 0) return
            video.setVideoURI(Uri.parse("android.resource://$packageName/$id"))
            video.setOnPreparedListener { mp ->
                try { mp.isLooping = false; mp.setVolume(0.42f, 0.42f) } catch (_: Exception) {}
                video.start()
            }
            video.setOnCompletionListener {
                newYearVideoIndex = (newYearVideoIndex + 1) % 2
                playClip(newYearVideoIndex)
            }
        }
        newYearVideoIndex = 0
        playClip(newYearVideoIndex)

        val shade = View(this).apply {
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(0xB8050713.toInt(), 0x44101830, 0xD8050713.toInt()))
        }
        overlay.addView(shade, FrameLayout.LayoutParams(-1, -1))
        val stack = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(24), dp(36), dp(24), dp(28))
        }
        val heading = tv("ALO • NEW YEAR 2027", 15f, 0xFFFFD98A.toInt(), true).apply {
            gravity = Gravity.CENTER; letterSpacing = .12f
        }
        val title = tv("নতুন বছরের অপেক্ষা", 27f, Color.WHITE, true).apply { gravity = Gravity.CENTER; setPadding(0, dp(16), 0, dp(8)) }
        val timer = tv("00 : 00 : 00 : 00", 31f, 0xFFFFE7B0.toInt(), true).apply {
            gravity = Gravity.CENTER; typeface = Typeface.create("sans-serif-black", Typeface.BOLD)
            setPadding(0, dp(12), 0, dp(12))
        }
        val subtitle = tv("বাংলাদেশ সময় • ১ জানুয়ারি ২০২৭", 14f, 0xFFE2E8F0.toInt()).apply { gravity = Gravity.CENTER }
        val skip = Button(this).apply {
            text = "এখনই অ্যাপে প্রবেশ করো  ›"
            setTextColor(Color.WHITE)
            background = GradientDrawable().apply {
                cornerRadius = dp(28).toFloat(); setColor(0xCC6D45D9.toInt())
                setStroke(dp(1), 0x88FFFFFF.toInt())
            }
            setPadding(dp(24), dp(12), dp(24), dp(12))
            setOnClickListener { dismissNewYearMode() }
        }
        stack.addView(heading); stack.addView(title); stack.addView(timer); stack.addView(subtitle)
        stack.addView(skip, LinearLayout.LayoutParams(-2, -2).apply { topMargin = dp(30) })
        overlay.addView(stack, FrameLayout.LayoutParams(-1, -1))
        host.addView(overlay, FrameLayout.LayoutParams(-1, -1))

        val tz = java.util.TimeZone.getTimeZone("Asia/Dhaka")
        val targetCal = java.util.Calendar.getInstance(tz).apply {
            set(2027, java.util.Calendar.JANUARY, 1, 0, 0, 0); set(java.util.Calendar.MILLISECOND, 0)
        }
        val target = targetCal.timeInMillis
        val entryElapsed = SystemClock.elapsedRealtime()
        var afterNewYearStartedAt = 0L
        var greetingUntil = 0L
        val tick = object : Runnable {
            override fun run() {
                if (newYearOverlay !== overlay) return
                val now = System.currentTimeMillis()
                val elapsed = SystemClock.elapsedRealtime()
                if (now < target) {
                    val left = target - now
                    val days = left / 86400000L
                    val hours = (left / 3600000L) % 24
                    val minutes = (left / 60000L) % 60
                    val seconds = (left / 1000L) % 60
                    timer.text = String.format(java.util.Locale.US, "%02d : %02d : %02d : %02d", days, hours, minutes, seconds)
                    title.text = "নতুন বছরের অপেক্ষা"
                    subtitle.text = "বাংলাদেশ সময় • ১ জানুয়ারি ২০২৭"
                    if (elapsed - entryElapsed >= 8000L) { dismissNewYearMode(); return }
                } else {
                    if (afterNewYearStartedAt == 0L) afterNewYearStartedAt = elapsed
                    val remaining = 10000L - (elapsed - afterNewYearStartedAt)
                    if (remaining > 0L) {
                        timer.text = String.format(java.util.Locale.US, "00 : 00 : 00 : %02d", (remaining + 999L) / 1000L)
                        title.text = "নতুন বছরের উদ্‌যাপন শুরু হচ্ছে"
                        subtitle.text = "শুভ নববর্ষ ২০২৭"
                    } else {
                        if (greetingUntil == 0L) {
                            greetingUntil = elapsed + 5500L
                            title.text = "শুভ নববর্ষ ২০২৭! 🎉"
                            timer.text = "HAPPY NEW YEAR"
                            subtitle.text = "আলো নিয়ে শুরু হোক নতুন সম্ভাবনা"
                        }
                        if (elapsed >= greetingUntil) { dismissNewYearMode(); return }
                    }
                }
                newYearHandler.postDelayed(this, 250L)
            }
        }
        newYearTick = tick
        newYearHandler.post(tick)
    }

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)"""
s=once(s,anchor,methods,"New Year mode insertion")
anchor='''        if (::p.isInitialized && p.getBoolean("localSession", false) && p.getBoolean("wakeword", false) &&
            checkSelfPermission(Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED) {
            try {
                val wakeIntent = Intent(this, WakeWordService::class.java)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(wakeIntent) else startService(wakeIntent)
            } catch (_: Exception) {}
        }
    }

    override fun onDestroy() {'''
replacement='''        if (::p.isInitialized && p.getBoolean("localSession", false) && p.getBoolean("wakeword", false) &&
            checkSelfPermission(Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED) {
            try {
                val wakeIntent = Intent(this, WakeWordService::class.java)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(wakeIntent) else startService(wakeIntent)
            } catch (_: Exception) {}
        }
        if (::p.isInitialized && currentScreen == "home" && p.getBoolean("localSession", false)) {
            content.post { showNewYearMode() }
        }
    }

    override fun onDestroy() {'''
s=once(s,anchor,replacement,"foreground repeat trigger")
anchor='''    override fun onPause() {
        try { homeVideo?.pause() } catch (_: Exception) {}
        super.onPause()
    }'''
replacement='''    override fun onPause() {
        dismissNewYearMode()
        try { homeVideo?.pause() } catch (_: Exception) {}
        super.onPause()
    }'''
s=once(s,anchor,replacement,"foreground cleanup")
p.write_text(s,encoding="utf-8")

pipeline=ROOT/"app/src/main/java/com/alo/app/AloBuildPipeline.kt"
ps=pipeline.read_text(encoding="utf-8")
ps=once(ps,'BRANCH="alo-build-85-new-year-celebration"','BRANCH="alo-build-86-repeat-new-year-mode"',"Build Studio branch")
ps=once(ps,'ALO-Build85-New-Year-Celebration-Edition-APK','ALO-Build86-Repeating-New-Year-Mode-APK',"Build Studio artifact")
pipeline.write_text(ps,encoding="utf-8")
activity=ROOT/"app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt"
a=activity.read_text(encoding="utf-8")
a=once(a,"require(versionCode==96L)","require(versionCode==97L)","Build Studio versionCode")
a=once(a,'require(info.versionName=="85.0-New-Year-Celebration-Edition")','require(info.versionName=="86.0-Repeating-New-Year-Mode")',"Build Studio versionName")
a=a.replace("Build85 APK Download সম্পন্ন","Build86 APK Download সম্পন্ন")
activity.write_text(a,encoding="utf-8")
print("Build86 repeating New Year mode and offline MP4 resources applied")
