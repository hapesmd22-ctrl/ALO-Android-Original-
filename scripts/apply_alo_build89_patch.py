from pathlib import Path
import re

ROOT = Path(".")
def once(path, old, new, label):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build89 {label}: expected exactly one anchor, found {count}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

gradle = ROOT / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
if 'versionCode = 99' not in g or 'versionName = "88.0-Premium-3D-Interface-Redesign"' not in g:
    raise SystemExit("Build89: unexpected base version; expected verified Build88")
g = g.replace('versionCode = 99', 'versionCode = 100', 1)
g = g.replace('versionName = "88.0-Premium-3D-Interface-Redesign"', 'versionName = "89.0-Premium-Live-Video-SFX"', 1)
gradle.write_text(g, encoding="utf-8")

main = ROOT / "app/src/main/java/com/alo/app/AloV6.kt"
s = main.read_text(encoding="utf-8")
once("app/src/main/java/com/alo/app/AloV6.kt",
     '            val index = p.getInt("alo_video_index", 0).coerceIn(0, 23)',
     '''            val autoVideo = p.getBoolean("alo_premium_video_auto", true)
            val screenVideo = if (autoVideo) when (currentScreen) {
                "home", "office", "auth" -> 0
                "chat" -> 1
                "live" -> 2
                "settings", "premium" -> 3
                else -> p.getInt("alo_video_index", 0).coerceIn(0, 23)
            } else p.getInt("alo_video_index", 0).coerceIn(0, 23)
            val index = screenVideo''',
     "screen-specific video routing")

for old, new in [
    ("Classic · আগের ALO ব্যাকগ্রাউন্ড", "NEON PRISM · Premium 3D"),
    ("Romantic Rose · রোমান্টিক", "PARTICLE WAVE · Holographic"),
    ("Rainy Heart · দুঃখ/ইমোশনাল", "COSMIC BURST · Immersive"),
    ("Golden Sunset · সিনেমাটিক", "GEOMETRY TUNNEL · Live Motion"),
]:
    if s.count(old) != 1:
        raise SystemExit(f"Build89 video label anchor mismatch: {old}")
    s = s.replace(old, new, 1)

if s.count('setBackgroundColor(0x99040A18.toInt())') != 1:
    raise SystemExit("Build89 video dimmer anchor mismatch")
s = s.replace('setBackgroundColor(0x99040A18.toInt())', 'setBackgroundColor(0x55040A18.toInt())', 1)

once("app/src/main/java/com/alo/app/AloV6.kt",
     '        p = getSharedPreferences("alo", MODE_PRIVATE)',
     '''        p = getSharedPreferences("alo", MODE_PRIVATE)
        if (!p.contains("alo_premium_video_auto")) p.edit().putBoolean("alo_premium_video_auto", true).apply()
        initPremiumSfx()''',
     "premium media initialization")

field_anchor = '    private var uiTone: ToneGenerator? = null'
once("app/src/main/java/com/alo/app/AloV6.kt", field_anchor, field_anchor + '''
    private var premiumSfxPool: android.media.SoundPool? = null
    private var premiumSfxClickId = 0
    private var premiumSfxTransitionId = 0
    private var premiumSfxConfirmId = 0
    @Volatile private var premiumSfxClickReady = false
    @Volatile private var premiumSfxTransitionReady = false
    @Volatile private var premiumSfxConfirmReady = false
''', "SoundPool state")

pattern = re.compile(r'(?ms)^    private fun playUiClick\(\) \{.*?^    \}')
m = pattern.search(s)
if not m:
    raise SystemExit("Build89 could not locate the existing playUiClick() implementation")
legacy = m.group(0).replace("private fun playUiClick()", "private fun playLegacyUiClick()", 1)
sound_methods = '''
    private fun initPremiumSfx() {
        try {
            val attributes = android.media.AudioAttributes.Builder()
                .setUsage(android.media.AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
                .setContentType(android.media.AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build()
            val pool = android.media.SoundPool.Builder().setMaxStreams(5)
                .setAudioAttributes(attributes).build()
            premiumSfxPool = pool
            pool.setOnLoadCompleteListener { _, sampleId, status ->
                if (status == 0) {
                    if (sampleId == premiumSfxClickId) premiumSfxClickReady = true
                    if (sampleId == premiumSfxTransitionId) premiumSfxTransitionReady = true
                    if (sampleId == premiumSfxConfirmId) premiumSfxConfirmReady = true
                }
            }
            premiumSfxClickId = pool.load(this, R.raw.alo_sfx_click, 1)
            premiumSfxTransitionId = pool.load(this, R.raw.alo_sfx_transition, 1)
            premiumSfxConfirmId = pool.load(this, R.raw.alo_sfx_confirm, 1)
        } catch (_: Exception) {
            premiumSfxPool = null
        }
    }

    private fun playPremiumSfx(sampleId: Int, ready: Boolean, volume: Float) {
        if (!::p.isInitialized || !p.getBoolean("sfx", true)) return
        try {
            val pool = premiumSfxPool
            if (pool != null && ready && sampleId > 0) pool.play(sampleId, volume, volume, 1, 0, 1f)
            else playLegacyUiClick()
        } catch (_: Exception) { playLegacyUiClick() }
    }

    private fun playUiClick() = playPremiumSfx(premiumSfxClickId, premiumSfxClickReady, 0.72f)
    private fun playPremiumTransition() = playPremiumSfx(premiumSfxTransitionId, premiumSfxTransitionReady, 0.48f)
    private fun playPremiumConfirm() = playPremiumSfx(premiumSfxConfirmId, premiumSfxConfirmReady, 0.64f)
'''
s = s[:m.start()] + legacy + "\n" + sound_methods + s[m.end():]

once("app/src/main/java/com/alo/app/AloV6.kt",
     '        currentScreen = destination',
     '''        val previousScreen = currentScreen
        currentScreen = destination
        if (previousScreen != destination) playPremiumTransition()''',
     "navigation transition sound")

settings_anchor = '            row("🎬 Video Gallery · ১২টি ভিডিও",'
if s.count(settings_anchor) != 1:
    raise SystemExit("Build89 Settings video gallery anchor mismatch")
s = s.replace(settings_anchor, '''            row("🎥 Screen-wise Premium Motion", if (p.getBoolean("alo_premium_video_auto", true)) "Home, Chat, Live ও Settings-এ আলাদা offline video theme চালু" else "Manual Video Gallery selection চালু") {
                val enabled = !p.getBoolean("alo_premium_video_auto", true)
                p.edit().putBoolean("alo_premium_video_auto", enabled).apply()
                show("settings")
                toast(if (enabled) "চারটি screen-wise video theme চালু" else "Manual video selection চালু")
            },
''' + settings_anchor, 1)

once("app/src/main/java/com/alo/app/AloV6.kt",
     '            show("home"); toast(videoLabels[selected] + " ব্যাকগ্রাউন্ডে চালু হয়েছে")',
     '            show("home"); playPremiumConfirm(); toast(videoLabels[selected] + " ব্যাকগ্রাউন্ডে চালু হয়েছে")',
     "video apply confirmation")

once("app/src/main/java/com/alo/app/AloV6.kt",
     '        uiTone = null\n        super.onDestroy()',
     '''        uiTone = null
        try { premiumSfxPool?.release() } catch (_: Exception) {}
        premiumSfxPool = null
        super.onDestroy()''',
     "SoundPool lifecycle release")

main.write_text(s, encoding="utf-8")
print("Build89 premium video routing, screen-specific themes and bundled SFX patch applied")
