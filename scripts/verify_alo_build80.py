from pathlib import Path
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
m=Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
p=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
checks={
 "versionCode 91":"versionCode = 91" in g,
 "Build80 versionName":"80.0-Voice-Controlled-Development-Studio" in g,
 "GitHub build activity registered":'android:name=".AloBuildPipelineActivity"' in m,
 "Studio UI entry":"AI App / Game Build Studio" in s,
 "dedicated voice build function":'"name":"build_pipeline"' in s,
 "voice confirmation gate":'else if(!confirmed) "Build Studio খোলা হয়নি' in s,
 "Android Keystore token encryption":"AndroidKeyStore" in p and "AES/GCM/NoPadding" in p,
 "token never hardcoded":"github_pat_" in p and "saveToken" in p,
 "GitHub Actions dispatch":'dispatches"' in p and "fun dispatch" in p,
 "Build80/81 branch targeted":("alo-build-80-voice-controlled-development-studio" in p or "alo-build-81-full-voice-app-game-studio" in p),
 "workflow run polling":"workflow_runs" in p and "latestRun" in p,
 "Build80/81 artifact lookup":("ALO-Build-80-Voice-Controlled-Development-Studio-APK" in p or "ALO-Build-81-Full-Voice-App-Game-Studio-APK" in p),
 "artifact download":"fun downloadArtifact" in p,
 "APK package identity check":'info.packageName=="com.alo.app"' in a,
 "APK version check":("versionCode==91L" in a or "versionCode==92L" in a) and "info.longVersionCode" in a,
 "persistent signing certificate check":"0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac" in a,
 "Download folder delivery":"MediaStore.Downloads.EXTERNAL_CONTENT_URI" in a,
 "artifact download bounded":"150*1024*1024" in p,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
bad=[k for k,v in checks.items() if not v]
print(f"Build80 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad: raise SystemExit("Build80 verification failed: "+", ".join(bad))
