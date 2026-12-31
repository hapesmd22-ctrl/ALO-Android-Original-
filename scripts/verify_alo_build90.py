from pathlib import Path

s = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "versionCode 101": "versionCode = 101" in g,
    "versionName 90": 'versionName = "90.0-3D-Video-Particle-Bubble"' in g,
    "new gallery style": "3D Video Particle Sphere · Aurora" in s,
    "style bound 45": "currentAppearanceStyle = style.coerceIn(0, 45)" in s,
    "dedicated 3D particle renderer": "private fun draw3DVideoParticleBubble(" in s,
    "renderer selected independently": "if (appearanceStyle == 45)" in s and "draw3DVideoParticleBubble(canvas,cx,cy,base,t,audioEnergy)" in s,
    "glass sphere radial lighting": "glass sphere with a bright specular rim" in s and "RadialGradient" in s,
    "animated fluid ribbons": "Animated translucent fluid ribbons" in s and "val fluidShift" in s,
    "depth parallax core": "luminous core drifts in depth" in s and "val coreX" in s,
    "three rotating orbital rings": "Three elliptical orbital rings" in s and "canvas.rotate((t*(if (i==1) -34.0 else 26.0)" in s,
    "42 moving particles": "for (i in 0 until 42)" in s and "val depth" in s,
    "surface highlights": "Moving highlights make the surface read as polished" in s,
    "continuous animation": "postInvalidateDelayed(33L)" in s,
    "voice energy response": "energy.coerceIn(0f, 1.25f)" in s and "e*.12f" in s,
    "Leda voice bubble preserved": "if (appearanceStyle == 44)" in s and "drawVoiceFaceBubble(canvas,cx,cy,base,t,audioEnergy)" in s,
    "cosmic bubbles preserved": "appearanceStyle == 42 || appearanceStyle == 43" in s,
    "premium 3D orbital renderer preserved": "drawPremiumOrbitalGlass(canvas,cx,cy,base,audioEnergy,hue)" in s,
    "Build89 premium video routing preserved": "alo_premium_video_auto" in s and '"chat" -> 1' in s and '"live" -> 2' in s,
    "Build89 SoundPool preserved": "android.media.SoundPool" in s and "R.raw.alo_sfx_click" in s,
    "backup and restore preserved": "showBuild87BackupDialog" in s and "createBuild87Backup" in s,
    "Live conversation preserved": "liveConversationView()" in s,
    "creator studio preserved": "studioView()" in s,
    "New Year mode preserved": "showNewYearMode()" in s,
    "existing 3D renderer preserved": "AloImmersive3DView" in s,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
print(f"Build90 verifier: {len(checks)-len(failed)}/{len(checks)} PASS")
if failed:
    raise SystemExit("Build90 verification failed: " + ", ".join(failed))
