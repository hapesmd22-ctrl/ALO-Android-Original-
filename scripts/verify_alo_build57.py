from pathlib import Path
import re
root=Path.cwd()
s=(root/'app/src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8')
g=(root/'app/build.gradle.kts').read_text(encoding='utf-8')
checks={
 'Build57 versionCode 68':'versionCode = 68' in g,
 'Build57 versionName':'57.0-Premium-3D-Orbit-Voice' in g,
 'Package identity preserved':'applicationId = "com.alo.app"' in g,
 '42 gallery entries':'"Premium 3D A Orbit"' in s and '"Premium 3D N Orbit"' in s and 'currentAppearanceStyle = style.coerceIn(0, 41)' in s,
 'All previous bubble styles preserved':'"Original Glass"' in s and '"Premium 3D Orbital Glass"' in s and '"Premium 3D A"' in s and '"Premium 3D N"' in s,
 'A/N use dedicated animated renderer':'private fun drawPremiumLetterOrbit(' in s and 'drawPremiumLetterOrbit(canvas,cx,cy,base,t,if (appearanceStyle == 40) "A" else "N"' in s,
 'Independent 3D A/N orbital rails':'railCamera.rotateX' in s and 'railCamera.rotateY' in s and 'railCamera.rotateZ' in s,
 'A/N voice-reactive particle dispersion':'val spread = if (speaking)' in s and 'val orbit = base * (1.12f + spread' in s,
 'Main bubble uses camera-projected rolling rings':'railCamera.rotateZ' in s and 'val railMatrix = android.graphics.Matrix()' in s,
 'Sixteen independently transformed shell panels':'val panels = 16' in s and 'for (i in 0 until panels)' in s,
 'Speech energy controls shell breakup':'val breakup = if (speaking)' in s and 'e * .84f' in s,
 'Quiet state reassembles shell':'else if (listening) .06f + e * .18f' in s and 'else .035f' in s,
 'Fragments independently rotate':'val panelRotation = angle +' in s and 'canvas.rotate(panelRotation)' in s,
 'Camera perspective on each fragment':'android.graphics.Camera()' in s and 'camera.rotateX' in s and 'camera.rotateY' in s,
 'Three independent orbit rails':'for (i in 0 until 3)' in s,
 'Voice-reactive particles retained':'val orbit = base * (1.10f + breakup * .95f' in s,
 'Always Salam-first Live entry':'return "আসসালামু আলাইকুম! $entrance' in s,
 'Varied entry phrases':'val entrance = when' in s and 'System.currentTimeMillis() / 1000L % 4L' in s,
 'Screen-share entry begins with Salam':'প্রথমেই বলবে: ‘আসসালামু আলাইকুম!’' in s,
 'No proactive window transition narration':'val currentWindowSeq = AloAccess.windowChangeSeq' not in s and 'Android একটি বড় window/app transition' not in s,
 'Build54 idle check-in retained':'h.postDelayed(task, 60_000L)' in s,
 'Build53 TTS models retained':'gemini-3.8-flash-tts' in s and 'gemini-3.8-flash-lite-tts' in s,
 'Leda preference retained':'build55_leda_voice_applied' in s and 'Profile("leda", "Leda"' in s,
}
for name,ok in checks.items(): print(('PASS ' if ok else 'FAIL ')+name)
failed=[k for k,v in checks.items() if not v]
print(f'RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed')
if failed: raise SystemExit(1)
