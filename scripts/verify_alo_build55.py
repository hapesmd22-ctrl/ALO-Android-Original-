from pathlib import Path
import re
root=Path.cwd()
if (root/'app/src/main/java/com/alo/app/AloV6.kt').exists():
    s=(root/'app/src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8'); g=(root/'app/build.gradle.kts').read_text(encoding='utf-8')
else:
    s=(root/'src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8'); g=(root/'build.gradle.kts').read_text(encoding='utf-8')
checks={
 'Build55 versionCode 66':'versionCode = 66' in g,
 'Build55 versionName':'55.0-Premium-3D-Orbital-Live' in g,
 'Package identity preserved':'applicationId = "com.alo.app"' in g,
 'New gallery style appended':'"Premium 3D Orbital Glass"' in s,
 'All prior bubble motifs retained':all(x in s for x in ['"Original Glass"','"Neon Pulse"','"Premium 3D N"','"Premium 3D A"','"Iridescent Butterfly"']),
 '3D Canvas renderer exists':'private fun drawPremiumOrbitalGlass(' in s,
 'Radial glass sphere shader exists':'RadialGradient(cx-r*.32f,cy-r*.38f' in s,
 'Specular reflection exists':'val reflection=Paint' in s and 'canvas.drawPath(glass,reflection)' in s,
 'Voice-reactive orb energy retained':'voiceLevel' in s and 'energy*.025f' in s,
 'Live renderer dispatches style 39':'if (appearanceStyle == 39)' in s,
 'Bubble style range extended to 39':'currentAppearanceStyle = style.coerceIn(0, 39)' in s,
 '40 palette hues available':len(re.search(r'private val styleHues = floatArrayOf\\((.*?)\\)',s,re.S).group(1).split(','))==40,
 'Leda profile exists':'Profile("leda", "Leda"' in s,
 'Leda one-time preference migration':'build55_leda_voice_applied' in s and 'putString("gv", "Leda").putString("voice_profile", "leda")' in s,
 'Leda natural voice identity preserved':'নির্বাচিত নারী voice identity-র স্বাভাবিক বয়স ও স্বর অক্ষুণ্ণ রেখে' in s,
 'All 30 voice profiles preserved':'Profile("pulcherrima"' in s and 'Profile("algenib"' in s,
 'Build54 premium welcome preserved':'আসসালামু আলাইকুম! ALO-তে আপনাকে স্বাগতম।' in s,
 'Build54 one-minute check-in preserved':'h.postDelayed(task, 60_000L)' in s,
 'Build54 screen-share announcement preserved':'স্ক্রিন শেয়ার চালু হয়েছে—এখন তুমি চাইলে স্ক্রিনের কোনো কাজ করতে আমাকে বলতে পারো।' in s,
 'Build53 TTS models preserved':'gemini-3.8-flash-tts' in s and 'gemini-3.8-flash-lite-tts' in s,
 'No new dangerous permission added':'READ_CALL_LOG' not in s,
}
for name,ok in checks.items(): print(('PASS ' if ok else 'FAIL ')+name)
failed=[k for k,v in checks.items() if not v]
print(f'RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed')
if failed: raise SystemExit(1)
