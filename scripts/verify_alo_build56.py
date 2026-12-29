from pathlib import Path
import re
root=Path.cwd()
s=(root/'app/src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8')
g=(root/'app/build.gradle.kts').read_text(encoding='utf-8')
checks={
 'Build56 versionCode 67':'versionCode = 67' in g,
 'Build56 versionName':'56.0-Audio-Reactive-Fragmented-3D' in g,
 'Package identity preserved':'applicationId = "com.alo.app"' in g,
 '40 selectable bubble styles preserved':'"Premium 3D Orbital Glass"' in s and 'currentAppearanceStyle = style.coerceIn(0, 39)' in s,
 'Existing 39 styles remain':'"Original Glass"' in s and '"Premium 3D A"' in s and '"Iridescent Butterfly"' in s,
 'Sixteen independently transformed shell panels':'val panels = 16' in s and 'for (i in 0 until panels)' in s,
 'Speech energy controls breakup':'val breakup = if (speaking)' in s and 'e * .84f' in s,
 'Shell reassembles during quiet/listening':'else if (listening) .06f + e * .18f' in s and 'else .035f' in s,
 'Fragments rotate independently':'val panelRotation = angle +' in s and 'canvas.rotate(panelRotation)' in s,
 'Three orbital rings rotate at different rates':'for (i in 0 until 3)' in s and 'spin * (if (i == 0) 1.0 else if (i == 1) -1.34 else .72)' in s,
 '3D camera perspective per fragment':'android.graphics.Camera()' in s and 'camera.rotateX' in s and 'camera.rotateY' in s,
 'Voice-reactive sparks scatter':'val orbit = base * (1.10f + breakup * .95f' in s and 'if (speaking) 1.25 + e * .9' in s,
 'Leda preference and gallery retained':'build55_leda_voice_applied' in s and 'Profile("leda", "Leda"' in s,
 'Build54 welcome and idle check-in retained':'আসসালামু আলাইকুম! ALO-তে আপনাকে স্বাগতম।' in s and 'h.postDelayed(task, 60_000L)' in s,
 'Build53 TTS models retained':'gemini-3.8-flash-tts' in s and 'gemini-3.8-flash-lite-tts' in s,
}
for k,v in checks.items(): print(('PASS ' if v else 'FAIL ')+k)
failed=[k for k,v in checks.items() if not v]
print(f'RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed')
if failed: raise SystemExit(1)
