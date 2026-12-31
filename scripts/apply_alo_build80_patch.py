from pathlib import Path

def once(t,o,n,label):
    c=t.count(o)
    if c!=1: raise SystemExit(f"Build80 {label}: expected one anchor, found {c}")
    return t.replace(o,n,1)

gradle=Path("app/build.gradle.kts")
g=gradle.read_text(encoding="utf-8")
g=once(g,"versionCode = 90","versionCode = 91","versionCode")
g=once(g,'versionName = "79.0-Integrated-Supabase-Backend"','versionName = "80.0-Voice-Controlled-Development-Studio"',"versionName")
gradle.write_text(g,encoding="utf-8")

manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8")
m=once(m,"</application>",'    <activity android:name=".AloBuildPipelineActivity" android:exported="false" android:label="ALO GitHub Build Studio" />\n</application>',"Build Studio activity registration")
manifest.write_text(m,encoding="utf-8")

src=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=src.read_text(encoding="utf-8")
anchor='''        panel.addView(btn("🧩 Multi-file Project Workspace", CARD) { showDevelopmentWorkspace() }, lp(6))'''
addition=anchor+'''
        panel.addView(btn("🚀 AI App / Game Build Studio", AC) {
            startActivity(Intent(this, AloBuildPipelineActivity::class.java))
        }, lp(6))'''
s=once(s,anchor,addition,"Build Studio entry button")

tool_decl='''{"name":"build_pipeline","description":"ALO GitHub Build Studio খোলার জন্য dedicated voice function। ব্যবহারকারী যখন Android App বা Game project-এর GitHub Actions build পরিচালনা করতে চান, তখন project brief ও build intent পরিষ্কার করে স্পষ্ট সম্মতি নাও। user_confirmed=false হলে Studio খুলো না। true হলে Build Studio খুলে token status, GitHub Actions run এবং verified APK download controls দেখাও। Token চাইলে কখনো কথোপকথনে চাইবে না; ব্যবহারকারীকে app-এর secure token field-এ নিজে দিতে বলো।","parameters":{"type":"OBJECT","properties":{"project_type":{"type":"STRING","enum":["android_app","game_2d","game_3d"],"description":"যে project type build করতে চায়"},"user_confirmed":{"type":"BOOLEAN","description":"ব্যবহারকারী এখন Build Studio খুলতে স্পষ্ট সম্মতি দিয়েছেন কি না"}},"required":["project_type","user_confirmed"]}},
'''
s=once(s,'''{"name":"phone_do","description":''',tool_decl+'''{"name":"phone_do","description":''',"voice build tool declaration")
handler='''            "phone_do" -> { val tg = args.optString("tag"); h.post { onAction?.invoke(tg) }; "কমান্ড পাঠানো হয়েছে; কাজ সম্পন্ন হয়েছে এমন নয়। screen_text দিয়ে নতুন স্ক্রিন পড়ে ফল যাচাই করো" }
'''
new='''            "build_pipeline" -> {
                val kind=args.optString("project_type")
                val confirmed=args.optBoolean("user_confirmed",false)
                if(kind !in listOf("android_app","game_2d","game_3d")) "Project type সঠিক নয়।"
                else if(!confirmed) "Build Studio খোলা হয়নি: আগে ব্যবহারকারীর স্পষ্ট সম্মতি নাও।"
                else { h.post { startActivity(Intent(this,AloBuildPipelineActivity::class.java)) }; "ALO GitHub Build Studio খোলা হচ্ছে। Token status ও Build controls UI-তে যাচাই করো; কোনো Build শুরু হয়েছে বলে দাবি কোরো না।" }
            }
'''+handler
s=once(s,handler,new,"voice build tool handler")
src.write_text(s,encoding="utf-8")
print("Build80 version, secure GitHub build UI, voice entry and manifest registration applied")
