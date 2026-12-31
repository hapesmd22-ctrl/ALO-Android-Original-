from pathlib import Path
pipe=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
ui=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
checks={
 "dispatch targets Build85 branch": 'BRANCH="alo-build-85-new-year-celebration"' in pipe,
 "Build85 workflow remains selected": 'WORKFLOW="alo-build74-multi-file-development-engine.yml"' in pipe,
 "artifact lookup targets Build85": 'ALO-Build85-New-Year-Celebration-Edition-APK' in pipe,
 "download filename targets Build85": 'ALO-Build85-New-Year-Celebration-Edition.apk' in ui,
 "APK package identity preserved": 'info.packageName=="com.alo.app"' in ui,
 "APK versionCode 96 enforced": 'versionCode==96L' in ui,
 "APK versionName 85 enforced": '85.0-New-Year-Celebration-Edition' in ui,
 "persistent signing certificate enforced": '0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac' in ui,
 "old Build81 route removed": 'alo-build-81-full-voice-app-game-studio' not in pipe and 'ALO-Build-81-Full-Voice-App-Game-Studio-APK' not in pipe,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
if not all(checks.values()): raise SystemExit("Build85 routing verification failed")
print(f"Build85 routing verifier passed {len(checks)}/{len(checks)}")
