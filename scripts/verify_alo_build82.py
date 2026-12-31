from pathlib import Path
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
p=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
w=Path(".github/workflows/alo-user-project-build.yml").read_text(encoding="utf-8")
checks={
 "versionCode 93":"versionCode = 93" in g,
 "Build82 versionName":"82.0-Final-Voice-Development-Studio" in g,
 "Build82 branch routing":"alo-build-82-final-voice-development-studio" in p,
 "Build82 artifact lookup":"ALO-Build-82-Final-Voice-Development-Studio-APK" in p,
 "Build82 APK verifier":"versionCode==93L" in a and "82.0-Final-Voice-Development-Studio" in a,
 "voice project creation tool":'"name":"create_project"' in s,
 "voice multi-file editing tool":'"name":"write_project_files"' in s,
 "explicit creation consent":'args.optBoolean("user_confirmed", false)' in s,
 "separate overwrite consent":'args.optBoolean("allow_overwrite", false)' in s,
 "bounded file count":"files.length() in 1..20" in s,
 "bounded write size":"5L * 1024L * 1024L" in s,
 "secret/config exclusions":".keystore" in s and "google-services.json" in s,
 "workspace atomic write/backups":"AloProjectWorkspace.write(this, slug, path, content)" in s,
 "public upload remains separate":"Public GitHub Upload" in a,
 "project workflow Build82 branch":"alo-build-82-final-voice-development-studio" in w,
 "non-romantic voice boundary":"do not roleplay as a romantic partner or girlfriend" in s,
}
bad=[]
for k,v in checks.items():
 print(("PASS " if v else "FAIL ")+k)
 if not v: bad.append(k)
print(f"Build82 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad: raise SystemExit("Build82 verification failed: "+", ".join(bad))
