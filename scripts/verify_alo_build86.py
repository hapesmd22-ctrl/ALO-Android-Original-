from pathlib import Path
import hashlib
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
pipeline=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
activity=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
checks={
 "versionCode 97":"versionCode = 97" in g,
 "Build86 versionName":'versionName = "86.0-Repeating-New-Year-Mode"' in g,
 "package identity unchanged":'applicationId = "com.alo.app"' in g,
 "repeat New Year overlay state":"newYearOverlay: FrameLayout?" in s,
 "Bangladesh timezone":"Asia/Dhaka" in s,
 "target 2027":"set(2027, java.util.Calendar.JANUARY, 1, 0, 0, 0)" in s,
 "live countdown":"val left = target - now" in s,
 "every foreground entry":"content.post { showNewYearMode() }" in s,
 "skip control":"এখনই অ্যাপে প্রবেশ করো" in s,
 "post-midnight 10 second countdown":"10000L - (elapsed - afterNewYearStartedAt)" in s,
 "Bangla New Year greeting":"শুভ নববর্ষ ২০২৭!" in s,
 "overlay cleanup":"dismissNewYearMode()" in s,
 "Build Studio branch updated":'BRANCH="alo-build-86-repeat-new-year-mode"' in pipeline,
 "Build Studio artifact updated":"ALO-Build86-Repeating-New-Year-Mode-APK" in pipeline,
 "Build Studio package verifier updated":"versionCode==97L" in activity and '86.0-Repeating-New-Year-Mode' in activity,
 "two offline MP4 clips":all(Path(f"app/src/main/res/raw/alo_newyear_{i}.mp4").is_file() and Path(f"app/src/main/res/raw/alo_newyear_{i}.mp4").stat().st_size>10000 for i in (1,2)),
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build86 verifier: {sum(checks.values())}/{len(checks)} passed")
if not all(checks.values()): raise SystemExit("Build86 verification failed")
for i in (1,2):
 p=Path(f"app/src/main/res/raw/alo_newyear_{i}.mp4")
 print(f"{p} bytes={p.stat().st_size} sha256={hashlib.sha256(p.read_bytes()).hexdigest()}")
