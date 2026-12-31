from pathlib import Path

main=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
pipe=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt").read_text(encoding="utf-8")
ui=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt").read_text(encoding="utf-8")
gradle=Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
 "Settings AloSecretStore is shared across source files": "internal object AloSecretStore" in main and "AloSecretStore.get(c,settingsPrefs(c),\"github\")" in pipe,
 "GitHub token stored in Settings key github": 'settingsPrefs(c),"github"' in pipe,
 "duplicate Build Studio encrypted store removed": "alo_build_pipeline_secure" not in pipe and "alo_build_pipeline_github_pat_v1" not in pipe,
 "duplicate token field removed": "tokenInput" not in ui and "saveButton" not in ui,
 "Build Studio uses shared token status": "Settings-এর নিরাপদ Storage" in ui,
 "403 permission guidance present": "Actions: write / Contents: read-write" in pipe,
 "404 repository guidance present": "hapesmd22-ctrl/ALO-Android-Original-" in pipe,
 "versionCode 95": "versionCode = 95" in gradle,
 "versionName 84": 'versionName = "84.0-Shared-GitHub-Token-Integration"' in gradle,
}
for name, ok in checks.items():
 print(("PASS" if ok else "FAIL")+" "+name)
if not all(checks.values()):
 raise SystemExit("Build84 verification failed")
print(f"Build84 verifier passed {len(checks)}/{len(checks)}")
