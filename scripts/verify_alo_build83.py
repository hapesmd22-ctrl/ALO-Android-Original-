from pathlib import Path
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
p=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
u=Path("app/src/main/java/com/alo/app/AloProjectGitHubPublisher.kt").read_text(encoding="utf-8")
q=Path("app/src/main/java/com/alo/app/AloBuildProgress.kt").read_text(encoding="utf-8")
w=Path(".github/workflows/alo-user-project-build.yml").read_text(encoding="utf-8")
checks={
 "versionCode 94":"versionCode = 94" in g,
 "Build83 versionName":"83.0-Durable-Live-Project-Studio" in g,
 "Build83 branch routing":"alo-build-83-durable-live-studio" in p,
 "Build83 artifact lookup":"ALO-Build-83-Durable-Live-Project-Studio-APK" in p,
 "APK verifier updated":"versionCode==94L" in a and "83.0-Durable-Live-Project-Studio" in a,
 "voice launch uses service-safe NEW_TASK":"h.postDelayed" in s and "Intent.FLAG_ACTIVITY_NEW_TASK" in s,
 "voice launch exception boundary":"ALO-LiveStudio" in s,
 "voice Live Studio aliases":"লাইভ দেখাও" in s and "Live Studio খোলো" in s,
 "project approval auto-opens Live Studio":"open after project approval" in s and "alo_project_mode" in s,
 "persistent progress store":"alo_live_studio_progress_v1" in q,
 "bounded durable event log":"a.length()-100" in q and ".commit()" in q,
 "per-file progress":"AloBuildProgress.record(c,\"GitHub upload\"" in u,
 "upload size bounded":"768*1024" in u and "8L*1024L*1024L" in u,
 "artifact streaming downloader":"downloadArtifactToFile" in p,
 "bounded API response":"2*1024*1024" in p,
 "Live Studio timeline":"LIVE ACTIVITY" in a and "refreshLiveStudio" in a,
 "continuous live event refresh":"liveRefresh" in a and "postDelayed(this,1000L)" in a,
 "Build83 APK filename":"ALO-Build83-Durable-Live-Project-Studio.apk" in a,
 "project artifact extracted as stream":"FileInputStream(zipFile)" in a and "copyTo(out,8192)" in a,
 "failure state persisted":"AloBuildProgress.fail(this" in a,
 "project workflow branch":"alo-build-83-durable-live-studio" in w,
 "public upload remains approval-gated":"Public GitHub Upload" in a and "Upload & Build" in a,
 "signing identity preserved":"0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac" in a,
}
bad=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build83 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad: raise SystemExit("Build83 verification failed: "+", ".join(bad))
