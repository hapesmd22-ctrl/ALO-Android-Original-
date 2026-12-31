from pathlib import Path

def once(text, old, new, label):
    count=text.count(old)
    if count != 1: raise SystemExit(f"Build81 {label}: expected one anchor, found {count}")
    return text.replace(old,new,1)

g=Path("app/build.gradle.kts")
s=g.read_text(encoding="utf-8")
s=once(s,"versionCode = 91","versionCode = 92","versionCode")
s=once(s,'versionName = "80.0-Voice-Controlled-Development-Studio"','versionName = "81.0-Full-Voice-App-Game-Studio"',"versionName")
g.write_text(s,encoding="utf-8")

manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8")
if 'android:name=".AloBuildPipelineActivity"' not in m: raise SystemExit("Build81 Build Studio activity missing")

src=Path("app/src/main/java/com/alo/app/AloV6.kt")
a=src.read_text(encoding="utf-8")
anchor='''        panel.addView(btn("🚀 AI App / Game Build Studio", AC) {
            startActivity(Intent(this, AloBuildPipelineActivity::class.java))
        }, lp(6))'''
replacement=anchor+'''
        panel.addView(btn("🎙️ Voice Project Build & GitHub", CARD) {
            startActivity(Intent(this, AloBuildPipelineActivity::class.java).putExtra("alo_project_mode", true))
        }, lp(6))'''
a=once(a,anchor,replacement,"Studio project build entry")
src.write_text(a,encoding="utf-8")
print("Build81 version and project-build entry applied")
