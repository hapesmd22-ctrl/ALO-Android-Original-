from pathlib import Path
root=Path("app/src/main/java/com/alo/app")
p=root/"AloV6.kt"
s=p.read_text(encoding="utf-8")
def once(old,new,label):
 global s
 if s.count(old)!=1: raise SystemExit(f"Build 42 {label} anchor mismatch: {s.count(old)}")
 s=s.replace(old,new,1)
once('''    private fun pickVideoClips() {
        try {
            val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).setType("video/*")''','''    /** User-selected video handoff to YouTube's own upload UI; no API or background upload. */
    private fun beginYouTubeUpload() {
        try {
            val intent=Intent(Intent.ACTION_OPEN_DOCUMENT).setType("video/*").addCategory(Intent.CATEGORY_OPENABLE)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
            startActivityForResult(intent,89)
        } catch(e:Exception) { toast("ভিডিও বাছাই খোলা যায়নি: "+(e.message?:"অজানা সমস্যা")) }
    }
    private fun continueYouTubeUpload(uri: Uri) {
        try {
            val send=Intent(Intent.ACTION_SEND).apply {
                type="video/*"; putExtra(Intent.EXTRA_STREAM,uri)
                clipData=ClipData.newUri(contentResolver,"ALO selected video",uri)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); setPackage("com.google.android.youtube")
            }
            try {
                startActivity(send)
                setLiveWork("YouTube upload flow খোলা হয়েছে · চূড়ান্ত Upload তুমি নিজে নিশ্চিত করবে")
                toast("YouTube upload screen খুলেছি। তথ্য যাচাই করে নিজে Upload নিশ্চিত করো।")
            } catch(_:Exception) {
                startActivity(Intent.createChooser(send.setPackage(null),"YouTube-এ ভিডিও পাঠাও"))
                setLiveWork("YouTube share chooser খোলা হয়েছে")
            }
        } catch(e:Exception) { setLiveWork("YouTube upload handoff ব্যর্থ"); toast("YouTube upload খোলা যায়নি: "+(e.message?:"অজানা সমস্যা")) }
    }
    private fun pickVideoClips() {
        try {
            val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).setType("video/*")''',"YouTube picker and handoff")
once('''            btn("🎬 একাধিক Clip বেছে নাও",AC){pickVideoClips()},btn("🧩 Timeline সাজাও",CARD){manageVideoTimeline()},''','''            btn("▶️ YouTube-এ ভিডিও আপলোড", AC) { beginYouTubeUpload() },
            btn("🎬 একাধিক Clip বেছে নাও",AC){pickVideoClips()},btn("🧩 Timeline সাজাও",CARD){manageVideoTimeline()},''',"Creator Studio entry")
once('''        if (requestCode == 85 && resultCode == RESULT_OK && data != null) {''','''        if (requestCode == 89 && resultCode == RESULT_OK && data?.data != null) {
            val uri=data.data!!
            try { contentResolver.takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch(_:Exception) {}
            if(!videoClipUris.contains(uri)) videoClipUris.add(uri)
            setLiveWork("YouTube upload · ভিডিও নির্বাচন হয়েছে · Creator Agent প্রস্তুত")
            AlertDialog.Builder(this).setTitle("YouTube · ভিডিও নির্বাচন হয়েছে")
                .setMessage("Creator Agent দিয়ে দৃশ্যমান বিষয়বস্তু, Title, Description ও Hashtags তৈরি করতে পারো। এরপর YouTube-এর নিজস্ব Upload screen-এ সব তথ্য যাচাই করে নিজে Upload নিশ্চিত করবে।")
                .setNeutralButton("AI বিশ্লেষণ") { _, _ -> show("studio"); runCreatorAgent() }
                .setPositiveButton("YouTube Upload খুলুন") { _, _ -> continueYouTubeUpload(uri) }
                .setNegativeButton("পরে করব",null).show()
        }
        if (requestCode == 85 && resultCode == RESULT_OK && data != null) {''',"selected video callback")
once('''                    "creator", "presenter" -> {''','''                    "ytupload", "youtubeupload" -> beginYouTubeUpload()
                    "creator", "presenter" -> {''',"voice upload tag")
once('''[[open:youtube]] [[open:tiktok]] [[open:facebook]]''','''[[open:youtube]] [[ytupload]] [[open:tiktok]] [[open:facebook]]''',"voice instruction")
anchor='            "Social Media Agent:'
if s.count(anchor)!=1: raise SystemExit("Build 42 social agent policy anchor mismatch")
s=s.replace(anchor,'            "YouTube Upload নির্দেশে [[ytupload]] দেবে: Android picker-এ ব্যবহারকারী ভিডিও বাছবেন; Creator Agent চাইলে sample-frame বিশ্লেষণ করে Title/Description/Hashtags প্রস্তাব করবে; এরপর YouTube-এর নিজস্ব upload UI খুলবে। YouTube Data API key বা billing লাগবে না; চূড়ান্ত তথ্য যাচাই ও Upload ব্যবহারকারী নিজে করবেন।" +\n            "Social Media Agent:',1)
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle.kts"); t=g.read_text(encoding="utf-8")
if t.count("versionCode = 52")!=1 or t.count('versionName = "41.0-Neon-Live-Agent-Experience"')!=1: raise SystemExit("Build 42 expected Build 41 metadata")
t=t.replace("versionCode = 52","versionCode = 53",1).replace('versionName = "41.0-Neon-Live-Agent-Experience"','versionName = "42.0-Universal-App-Agent"',1)
g.write_text(t,encoding="utf-8")
print("Build 42 native YouTube upload handoff applied")
