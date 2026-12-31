from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
p=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
checks={
 "versionCode 102":"versionCode = 102" in g,
 "Build91 versionName":'versionName = "91.0-Living-3D-Particle-Bubble"' in g,
 "backup Settings entry removed":"Full App Backup & Restore" not in s and "showBuild87BackupDialog" not in s,
 "backup export implementation removed":"createBuild87Backup" not in s and "requestCode == 90" not in s,
 "backup restore implementation removed":"restoreBuild87Backup" not in s and "requestCode == 91" not in s,
 "3D particle renderer preserved":"private fun draw3DVideoParticleBubble(" in s,
 "continuous animation":"postInvalidateDelayed(33L)" in s,
 "travelling sphere":"val travelX" in s and "val travelY" in s,
 "3D rotation":"val yaw" in s and "val pitch" in s and "val roll" in s,
 "three rotating orbital planes":"for (i in 0..2)" in s and "canvas.rotate((t*" in s,
 "particle burst and reassembly":"val burst" in s and "val assembly" in s,
 "168 morphing particles":"val count = 168" in s and "dustX" in s and "sphereX" in s,
 "spiral streamers":"for (strand in 0..3)" in s,
 "touch drag infrastructure preserved":"AloWaterBubbleView" in s and "onTouchEvent" in s,
 "voice bubble preserved":"drawVoiceFaceBubble" in s,
 "premium video themes preserved":"alo_premium_video_auto" in s,
 "SoundPool SFX preserved":"android.media.SoundPool" in s and "R.raw.alo_sfx_click" in s,
 "Build Studio points to Build91":'BRANCH="alo-build-91-secure-settings-living-3d-bubble"' in p,
 "Build Studio artifact name":"ALO-Build91-Living-3D-Particle-Bubble-APK" in p,
 "Build Studio version verifier":"versionCode==102L" in a and "91.0-Living-3D-Particle-Bubble" in a,
 "persistent signing certificate preserved":"0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac" in a,
 "Live conversation preserved":"liveConversationView()" in s,
 "creator studio preserved":"studioView()" in s,
 "New Year mode preserved":"showNewYearMode()" in s,
 "existing immersive renderer preserved":"AloImmersive3DView" in s,
}
print("Full-app backup method residuals:", [line.strip() for line in s.splitlines() if any(term in line for term in ("createBuild87Backup", "requestCode == 90", "requestCode == 91"))])
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build91 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()): raise SystemExit("Build91 verification failed")
