from pathlib import Path
import re

def replace_once(path, old, new, label):
    p=Path(path)
    s=p.read_text(encoding="utf-8")
    count=s.count(old)
    if count != 1:
        raise SystemExit(f"Build85 {label}: expected one match, found {count}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")

def replace_regex_once(path, pattern, replacement, label):
    p=Path(path)
    s=p.read_text(encoding="utf-8")
    updated,count=re.subn(pattern,replacement,s,count=1)
    if count != 1:
        raise SystemExit(f"Build85 {label}: expected one regex match, found {count}")
    p.write_text(updated,encoding="utf-8")

pipeline="app/src/main/java/com/alo/app/AloBuildPipeline.kt"
replace_regex_once(pipeline,
 r'(\binternal\s+const\s+val\s+BRANCH\s*=\s*)"alo-build-81-full-voice-app-game-studio"',
 r'\1"alo-build-85-new-year-celebration"',
 "Build Studio dispatch branch")
replace_once(pipeline,
 'if(o.optString("name")=="ALO-Build-81-Full-Voice-App-Game-Studio-APK"&&!o.optBoolean("expired"))',
 'if(o.optString("name")=="ALO-Build85-New-Year-Celebration-Edition-APK"&&!o.optBoolean("expired"))',
 "Build Studio artifact selection")

activity="app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt"
replace_once(activity,
 'put(MediaStore.Downloads.DISPLAY_NAME,"ALO-Build81-Full-Voice-App-Game-Studio.apk")',
 'put(MediaStore.Downloads.DISPLAY_NAME,"ALO-Build85-New-Year-Celebration-Edition.apk")',
 "download filename")
replace_once(activity,
 'Build80 APK Download সম্পন্ন',
 'Build85 APK Download সম্পন্ন',
 "download completion label")
replace_once(activity,
 'private val main=Handler(Looper.getMainLooper())',
 'private val main=Handler(Looper.getMainLooper())',
 "activity anchor")

# Build Studio verifies the exact next release while retaining the persistent signer.
replace_once(activity,
 'require(versionCode==92L){"APK versionCode mismatch"}',
 'require(versionCode==96L){"APK versionCode mismatch"}',
 "APK versionCode")
replace_once(activity,
 'require(info.versionName=="81.0-Full-Voice-App-Game-Studio"){"APK versionName mismatch"}',
 'require(info.versionName=="85.0-New-Year-Celebration-Edition"){"APK versionName mismatch"}',
 "APK versionName")
replace_once(activity,
 'alo-build81-verify.apk',
 'alo-build85-verify.apk',
 "verification temp filename")
gradle="app/build.gradle.kts"
replace_once(gradle,
 'versionCode = 95',
 'versionCode = 96',
 "versionCode")
replace_once(gradle,
 'versionName = "84.0-Shared-GitHub-Token-Integration"',
 'versionName = "85.0-New-Year-Celebration-Edition"',
 "versionName")
print("Build85 Build Studio routing and version patch applied")
