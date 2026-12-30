from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
w=Path("app/src/main/java/com/alo/app/AloProjectWorkspace.kt").read_text(encoding="utf-8")
checks={
"versionCode 85":"versionCode = 85" in g,
"versionName 74":"74.0-Multi-File-Development-Engine" in g,
"Build73 project management preserved":"confirmDeleteWebsiteProject" in s and "showWebsiteBackups" in s and "exportAllWebsiteProjectsZip" in s,
"Build72 Live Voice website tool preserved":'"name":"website_build"' in s and '"website_build" -> {' in s,
"Build71 preview preserved":"liveWebsitePreviewDocument" in s and "websitePreviewStatusView" in s,
"Build70 stream preserved":"private fun streamWebsiteHtml(prompt: String" in s,
"Workspace UI entry":"Multi-file Project Workspace" in s and "showDevelopmentWorkspace()" in s,
"Website template":'"website"->linkedMapOf(' in w,
"Web app template":'"web_app"->linkedMapOf(' in w,
"2D game template":'"game_2d"->linkedMapOf(' in w,
"Android app template":'"android_app"))' in w and "app/build.gradle.kts" in w,
"Path traversal protection":'it==".."' in w and "canonicalFile" in w,
"Concurrent edit protection":"expected:String?=null" in w and "expected!=null" in w,
"Automatic changed-file backup":'".alo-backups"' in w,
"Atomic file write":"tmp.renameTo(f)" in w,
"Project size bound":"MAX_PROJECT_BYTES=25_000_000" in w,
"Persistent package identity":'applicationId = "com.alo.app"' in g,
}
failed=[k for k,v in checks.items() if not v]
for k,v in checks.items():print(("PASS " if v else "FAIL ")+k)
print(f"Build74 verifier: {len(checks)-len(failed)}/{len(checks)} passed")
if failed:raise SystemExit("Build74 verification failed: "+", ".join(failed))

# Registered Build74 verifier trigger after workflow activation.
