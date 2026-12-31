from pathlib import Path
root=Path('.')
g=(root/'app/build.gradle.kts').read_text(encoding='utf-8')
s=(root/'app/src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8')
p=(root/'app/src/main/java/com/alo/app/AloBuildPipeline.kt').read_text(encoding='utf-8')
a=(root/'app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt').read_text(encoding='utf-8')
checks={
 'versionCode 98':'versionCode = 98' in g,
 'Build87 versionName':'versionName = "87.0-AI-Voice-Studio-Backup-Security"' in g,
 'package identity preserved':'applicationId = "com.alo.app"' in g,
 'persistent signer configuration preserved':'signingConfigs' in g and 'ALO_KEYSTORE_PATH' in g,
 'backup settings entry':'Full App Backup & Restore' in s,
 'backup manifest format':'ALO_FULL_BACKUP' in s,
 'secret/session/token exclusion':'token", "secret", "password"' in s and 'owner_verified' in s,
 'project file backup roots':'alo-projects' in s and 'website-project-backups' in s,
 'restore size bound':'100 * 1024 * 1024' in s,
 'restore path traversal defense':'name.split' in s and 'target.path.startsWith' in s,
 'pre-restore safety backup':'before-restore-' in s,
 'backup SAF export handler':'requestCode == 90' in s,
 'backup SAF import handler':'requestCode == 91' in s,
 'Build87 intelligence guidance':'Build87 Intelligence:' in s,
 'Build Studio dispatch branch':'BRANCH="alo-build-87-full-capability-upgrade"' in p,
 'Build Studio artifact isolation':'ALO-Build87-Full-Capability-Upgrade-APK' in p,
 'Build Studio exact version verifier':'versionCode==98L' in a and '87.0-AI-Voice-Studio-Backup-Security' in a,
 'Build Studio persistent certificate check':'0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac' in a,
}
for k,v in checks.items(): print(('PASS ' if v else 'FAIL ')+k)
print(f'Build87 verifier: {sum(checks.values())}/{len(checks)} passed')
if not all(checks.values()): raise SystemExit('Build87 verification failed')
