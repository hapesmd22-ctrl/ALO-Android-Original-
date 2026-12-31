from pathlib import Path
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
p=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
u=Path("app/src/main/java/com/alo/app/AloProjectGitHubPublisher.kt").read_text(encoding="utf-8")
checks={
 "versionCode 92":"versionCode = 92" in g,
 "Build81 versionName":"81.0-Full-Voice-App-Game-Studio" in g,
 "existing Studio entry preserved":"AI App / Game Build Studio" in s,
 "project build entry":"Voice Project Build & GitHub" in s,
 "Build81 branch targeted":"alo-build-81-full-voice-app-game-studio" in p,
 "encrypted token retained":"AndroidKeyStore" in p and "AES/GCM/NoPadding" in p,
 "project upload uses Git Data API":"git/blobs" in u and "git/trees" in u and "git/commits" in u,
 "project files read from workspace":"AloProjectWorkspace.files" in u and "AloProjectWorkspace.read" in u,
 "secret file exclusions":".env" in u and "keystore" in u.lower(),
 "workflow run monitor":"alo-user-project-build.yml/runs" in u,
 "artifact retrieval":"actions/runs/" in u and "artifacts" in u,
 "user project UI":"Upload & Build Android Project" in a,
 "public repository upload confirmation":"Public GitHub Upload" in a and "public GitHub repository" in a,
 "debug APK package checked":"getPackageArchiveInfo" in a,
 "Build81 own APK verifier":"versionCode==92L" in a,
 "persistent signing identity":"0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac" in a,
}
bad=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build81 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad: raise SystemExit("Build81 verification failed: "+", ".join(bad))
