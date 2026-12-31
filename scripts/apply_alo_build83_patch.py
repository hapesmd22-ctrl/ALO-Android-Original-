from pathlib import Path

def once(s, old, new, label):
    n=s.count(old)
    if n != 1: raise SystemExit(f"Build83 {label}: expected one anchor, found {n}")
    return s.replace(old,new,1)

g=Path("app/build.gradle.kts")
s=g.read_text(encoding="utf-8")
s=once(s,"versionCode = 93","versionCode = 94","versionCode")
s=once(s,'versionName = "82.0-Final-Voice-Development-Studio"','versionName = "83.0-Durable-Live-Project-Studio"',"versionName")
g.write_text(s,encoding="utf-8")

p=Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt")
s=p.read_text(encoding="utf-8")
s=once(s,'internal const val BRANCH="alo-build-82-final-voice-development-studio"','internal const val BRANCH="alo-build-83-durable-live-studio"',"branch")
s=once(s,'ALO-Build-82-Final-Voice-Development-Studio-APK','ALO-Build-83-Durable-Live-Project-Studio-APK',"artifact")
old='''  val code=x.responseCode;val stream=if(code in 200..299)x.inputStream else x.errorStream;val out=stream?.use{it.readBytes().toString(Charsets.UTF_8)}?:"";x.disconnect()
  if(code !in 200..299)error("GitHub API HTTP $code: "+out.take(400));return out'''
new='''  val code=x.responseCode
  val out=try {
   val stream=if(code in 200..299)x.inputStream else x.errorStream
   stream?.use{input->
    val buffer=ByteArray(8192);val bytes=ByteArrayOutputStream();var total=0
    while(true){val n=input.read(buffer);if(n<0)break;total+=n;require(total<=2*1024*1024){"GitHub response 2 MB safety limit exceeded"};bytes.write(buffer,0,n)}
    bytes.toString("UTF-8")
   }?:""
  } finally { x.disconnect() }
  if(code !in 200..299)error("GitHub API HTTP $code: "+out.take(400));return out'''
s=once(s,old,new,"bounded GitHub response reader")
anchor=''' fun downloadArtifact(c:Context,id:Long):ByteArray {'''
addition=''' fun downloadArtifactToFile(c:Context,id:Long,target:java.io.File):java.io.File {
  val x=URL("$API/repos/$OWNER/$REPO/actions/artifacts/$id/zip").openConnection() as HttpURLConnection
  x.instanceFollowRedirects=false;x.connectTimeout=15000;x.readTimeout=60000
  x.setRequestProperty("Authorization","Bearer "+token(c));x.setRequestProperty("Accept","application/vnd.github+json")
  val code=x.responseCode;val location=x.getHeaderField("Location");x.disconnect()
  require(code==302&&!location.isNullOrBlank()){"Artifact redirect পাওয়া যায়নি: HTTP $code"}
  val f=URL(location).openConnection() as HttpURLConnection
  f.connectTimeout=15000;f.readTimeout=60000
  try {
   val status=f.responseCode
   require(status in 200..299){"Artifact download HTTP "+status}
   target.parentFile?.mkdirs()
   f.inputStream.use{input->target.outputStream().use{output->
    val buf=ByteArray(8192);var total=0L
    while(true){val n=input.read(buf);if(n<0)break;total+=n;require(total<=64L*1024L*1024L){"Artifact ZIP 64 MB safety limit exceeded"};output.write(buf,0,n)}
   }}
  } finally { f.disconnect() }
  require(target.isFile&&target.length()>0){"Artifact file খালি"}
  return target
 }
'''
s=once(s,anchor,addition+anchor,"streaming artifact downloader")
p.write_text(s,encoding="utf-8")

Path("app/src/main/java/com/alo/app/AloBuildProgress.kt").write_text(r'''package com.alo.app
import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/** Bounded persistent event history for the Live Studio screen. */
object AloBuildProgress {
 private const val PREF="alo_live_studio_progress_v1"
 private const val LOG="events"
 fun reset(c:Context,project:String) {
  c.getSharedPreferences(PREF,Context.MODE_PRIVATE).edit()
   .putString("project",project).putString("stage","প্রস্তুত")
   .putInt("percent",0).putLong("updated",System.currentTimeMillis())
   .putString(LOG,JSONArray().toString()).remove("error").apply()
  record(c,"প্রস্তুত","Project workflow প্রস্তুত",0)
 }
 fun record(c:Context,stage:String,detail:String,percent:Int) {
  val p=c.getSharedPreferences(PREF,Context.MODE_PRIVATE)
  val a=try{JSONArray(p.getString(LOG,"[]")?: "[]")}catch(_:Exception){JSONArray()}
  a.put(JSONObject().put("time",System.currentTimeMillis()).put("stage",stage.take(80))
   .put("detail",detail.take(260)).put("percent",percent.coerceIn(0,100)))
  val bounded=JSONArray()
  for(i in maxOf(0,a.length()-100) until a.length()) bounded.put(a.getJSONObject(i))
  p.edit().putString("stage",stage.take(80)).putInt("percent",percent.coerceIn(0,100))
   .putLong("updated",System.currentTimeMillis()).putString(LOG,bounded.toString()).apply()
 }
 fun fail(c:Context,message:String) {
  c.getSharedPreferences(PREF,Context.MODE_PRIVATE).edit()
   .putString("stage","ব্যর্থ").putString("error",message.take(300))
   .putLong("updated",System.currentTimeMillis()).apply()
  record(c,"ব্যর্থ",message,100)
 }
 fun snapshot(c:Context):String {
  val p=c.getSharedPreferences(PREF,Context.MODE_PRIVATE)
  return JSONObject().put("project",p.getString("project",""))
   .put("stage",p.getString("stage","কোনো কাজ নেই")).put("percent",p.getInt("percent",0))
   .put("updated",p.getLong("updated",0)).put("error",p.getString("error",""))
   .put("events",p.getString(LOG,"[]")).toString()
 }
}
''',encoding="utf-8")

u=Path("app/src/main/java/com/alo/app/AloProjectGitHubPublisher.kt")
s=u.read_text(encoding="utf-8")
s=once(s,'''        val treeEntries=JSONArray()
        var total=0L
        for(path in paths) {''','''        AloBuildProgress.reset(c,slug)
        AloBuildProgress.record(c,"যাচাই","Project ও file list যাচাই হচ্ছে",2)
        val treeEntries=JSONArray()
        var total=0L
        for((index,path) in paths.withIndex()) {''',"publisher start")
s=once(s,'''            val bytes=snap.content.toByteArray(Charsets.UTF_8)
            total+=bytes.size
            require(total<=15L*1024L*1024L){"Project upload 15 MB সীমা অতিক্রম করেছে"}''','''            val bytes=snap.content.toByteArray(Charsets.UTF_8)
            require(bytes.size<=768*1024){"একটি source file 768 KB সীমা অতিক্রম করেছে: $path"}
            total+=bytes.size
            require(total<=8L*1024L*1024L){"Project upload 8 MB safety limit অতিক্রম করেছে"}''',"publisher memory limits")
s=once(s,'''            treeEntries.put(JSONObject().put("path","user-projects/$slug/$path").put("mode","100644").put("type","blob").put("sha",blob))
        }
        val manifest=meta.toString(2)''','''            treeEntries.put(JSONObject().put("path","user-projects/$slug/$path").put("mode","100644").put("type","blob").put("sha",blob))
            AloBuildProgress.record(c,"GitHub upload",(index+1).toString()+"/"+paths.size+" · "+path,5+((index+1)*65/paths.size))
        }
        AloBuildProgress.record(c,"Manifest","Project manifest GitHub-এ পাঠানো হচ্ছে",72)
        val manifest=meta.toString(2)''',"per-file progress")
s=once(s,'''        val head=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/ref/heads/"+AloBuildPipeline.BRANCH)).getJSONObject("object").getString("sha")''','''        AloBuildProgress.record(c,"Git tree","Git tree তৈরি হচ্ছে",80)
        val head=JSONObject(AloBuildPipeline.request(c,"/repos/$OWNER/$REPO/git/ref/heads/"+AloBuildPipeline.BRANCH)).getJSONObject("object").getString("sha")''',"tree progress")
s=once(s,'''        require(update.isNotBlank()){"GitHub branch update ব্যর্থ"}
        return commit''','''        require(update.isNotBlank()){"GitHub branch update ব্যর্থ"}
        AloBuildProgress.record(c,"Commit সম্পন্ন","GitHub commit: "+commit,88)
        AloBuildProgress.record(c,"GitHub Actions","Push workflow run শনাক্তের অপেক্ষা",90)
        return commit''',"commit progress")
u.write_text(s,encoding="utf-8")

a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
s=a.read_text(encoding="utf-8")
s=once(s," private lateinit var status:TextView"," private lateinit var status:TextView\n private lateinit var liveLog:TextView","live log field")
s=once(s,'''  status=label(if(AloBuildPipeline.hasToken(this))"GitHub Token সংরক্ষিত · Android Keystore" else "প্রথমে GitHub Token সংরক্ষণ করো")
  root.addView(status)''','''  status=label(if(AloBuildPipeline.hasToken(this))"GitHub Token সংরক্ষিত · Android Keystore" else "প্রথমে GitHub Token সংরক্ষণ করো")
  root.addView(status)
  root.addView(label("LIVE ACTIVITY · স্থায়ী প্রগ্রেস লগ",16f))
  liveLog=label("এখনো কোনো workflow event নেই",12f).apply{setPadding(12,12,12,12)}
  root.addView(liveLog)''',"Live Studio timeline")
s=once(s,'''  setContentView(ScrollView(this).apply{addView(root)})
 }''','''  setContentView(ScrollView(this).apply{addView(root)})
  refreshLiveStudio()
 }''',"initial progress")
s=once(s,''' private fun toast(t:String)=Toast.makeText(this,t,Toast.LENGTH_LONG).show()''',''' private fun toast(t:String)=Toast.makeText(this,t,Toast.LENGTH_LONG).show()
 private fun refreshLiveStudio(){
  try{
   val o=org.json.JSONObject(AloBuildProgress.snapshot(this))
   val events=o.optJSONArray("events")?:org.json.JSONArray()
   val lines=StringBuilder()
   lines.append("প্রজেক্ট: ").append(o.optString("project")).append("\\\\n")
    .append("ধাপ: ").append(o.optString("stage")).append(" · ").append(o.optInt("percent")).append("%\\\\n\\\\n")
   for(i in 0 until events.length()){
    val e=events.optJSONObject(i)?:continue
    val stamp=java.text.SimpleDateFormat("HH:mm:ss",java.util.Locale.getDefault()).format(java.util.Date(e.optLong("time")))
    lines.append("[").append(stamp).append("] ").append(e.optString("stage")).append("\\\\n")
     .append(e.optString("detail")).append("\\\\n\\\\n")
   }
   liveLog.text=lines.toString().takeLast(12000)
  }catch(e:Exception){liveLog.text="Live log পড়া যায়নি: "+(e.message?:"unknown")}
 }
 override fun onResume(){super.onResume();refreshLiveStudio()}''',"persistent log rendering")
s=once(s,'''   polling=true;runButton.isEnabled=false;downloadButton.isEnabled=false
   status.text="Project GitHub-এ পাঠানো হচ্ছে…"''','''   polling=true;runButton.isEnabled=false;downloadButton.isEnabled=false
   AloBuildProgress.reset(this,slug)
   AloBuildProgress.record(this,"শুরু","ব্যবহারকারীর সম্মতির পর upload শুরু",1)
   refreshLiveStudio()
   status.text="Project GitHub-এ পাঠানো হচ্ছে…"''',"workflow initialization")
s=once(s,'''     val commit=AloProjectGitHubPublisher.publish(this,slug)
     main.post{status.text="GitHub commit তৈরি: "+commit+" · Build অপেক্ষায়…"}''','''     val commit=AloProjectGitHubPublisher.publish(this,slug)
     AloBuildProgress.record(this,"Workflow অপেক্ষা","GitHub commit তৈরি: "+commit,90)
     main.post{status.text="GitHub commit তৈরি: "+commit+" · Build অপেক্ষায়…";refreshLiveStudio()}''',"commit UI progress")
s=once(s,'''      main.post{status.text=if(current==null)"GitHub Actions workflow অপেক্ষায়…" else "Project Build: "+current.status}''','''      AloBuildProgress.record(this,"GitHub Actions",if(current==null)"Workflow run অপেক্ষায়" else "Workflow: "+current.status,if(current?.status=="completed")96 else 92)
      main.post{status.text=if(current==null)"GitHub Actions workflow অপেক্ষায়…" else "Project Build: "+current.status;refreshLiveStudio()}''',"workflow status progress")
s=once(s,'''     val artifact=AloProjectGitHubPublisher.artifact(this,finalRun.id,slug,"android_app")?:error("APK artifact পাওয়া যায়নি")
     val zip=AloBuildPipeline.downloadArtifact(this,artifact.id)
     var apk:ByteArray?=null
     ZipInputStream(zip.inputStream()).use{z->while(true){val e=z.nextEntry?:break;if(!e.isDirectory&&e.name.endsWith(".apk")){require(apk==null){"Artifact-এ একাধিক APK আছে"};apk=z.readBytes()}}}
     val bytes=apk?:error("Artifact ZIP-এ APK পাওয়া যায়নি")
     val file=java.io.File(cacheDir,"alo-user-project-"+slug+".apk");file.writeBytes(bytes)
     val flags=if(Build.VERSION.SDK_INT>=28)PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
     val info=packageManager.getPackageArchiveInfo(file.absolutePath,flags)?:error("Project APK metadata পড়া যায়নি")''','''     AloBuildProgress.record(this,"Artifact","APK artifact খোঁজা হচ্ছে",96)
     val artifact=AloProjectGitHubPublisher.artifact(this,finalRun.id,slug,"android_app")?:error("APK artifact পাওয়া যায়নি")
     val zipFile=AloBuildPipeline.downloadArtifactToFile(this,artifact.id,java.io.File(cacheDir,"alo-user-project-"+slug+".zip"))
     val file=java.io.File(cacheDir,"alo-user-project-"+slug+".apk")
     ZipInputStream(java.io.FileInputStream(zipFile)).use{z->
      var found=false
      while(true){val e=z.nextEntry?:break
       if(!e.isDirectory&&e.name.endsWith(".apk")){
        require(!found){"Artifact-এ একাধিক APK আছে"};found=true
        java.io.FileOutputStream(file).use{out->
         val buf=ByteArray(8192);var total=0L
         while(true){val n=z.read(buf);if(n<0)break;total+=n;require(total<=64L*1024L*1024L){"APK 64 MB safety limit exceeded"};out.write(buf,0,n)}
        }
       }
      }
      require(found){"Artifact ZIP-এ APK পাওয়া যায়নি"}
     }
     zipFile.delete()
     val flags=if(Build.VERSION.SDK_INT>=28)PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
     val info=packageManager.getPackageArchiveInfo(file.absolutePath,flags)?:error("Project APK metadata পড়া যায়নি")''',"streaming project APK extraction")
s=once(s,'''     contentResolver.openOutputStream(uri)?.use{it.write(bytes)}?:error("APK file লেখা যায়নি")
     file.delete()
     main.post{status.text="Project Build সফল · "+info.packageName+" · Downloads/ALO/Projects";toast("Project APK Download সম্পন্ন");downloadButton.text="Project APK খুলুন";downloadButton.tag=uri;downloadButton.isEnabled=true;downloadButton.setOnClickListener{openDownloaded(uri)}}''','''     contentResolver.openOutputStream(uri)?.use{out->java.io.FileInputStream(file).use{it.copyTo(out,8192)}}?:error("APK file লেখা যায়নি")
     file.delete()
     AloBuildProgress.record(this,"সম্পন্ন","APK যাচাই ও Downloads/ALO/Projects-এ সংরক্ষিত",100)
     main.post{status.text="Project Build সফল · "+info.packageName+" · Downloads/ALO/Projects";refreshLiveStudio();toast("Project APK Download সম্পন্ন");downloadButton.text="Project APK খুলুন";downloadButton.tag=uri;downloadButton.isEnabled=true;downloadButton.setOnClickListener{openDownloaded(uri)}}''',"streamed project APK save")
s=once(s,'''    }catch(e:Exception){main.post{status.text="Project Build error: "+(e.message?:"unknown").take(500);toast("Project Build সম্পন্ন হয়নি")}}''','''    }catch(e:Exception){AloBuildProgress.fail(this,e.message?:"Project Build ব্যর্থ");main.post{status.text="Project Build error: "+(e.message?:"unknown").take(500);refreshLiveStudio();toast("Project Build সম্পন্ন হয়নি")}}''',"persist project failure")
a.write_text(s,encoding="utf-8")

v=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=v.read_text(encoding="utf-8")
s=once(s,
'''else { h.post { startActivity(Intent(this,AloBuildPipelineActivity::class.java)) }; "ALO GitHub Build Studio খোলা হচ্ছে। Token status ও Build controls UI-তে যাচাই করো; কোনো Build শুরু হয়েছে বলে দাবি কোরো না।" }''',
'''else { h.postDelayed({ try { startActivity(Intent(this,AloBuildPipelineActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)) } catch(e:Exception) { android.util.Log.e("ALO-LiveStudio","Could not open Live Studio",e) } },500L); "ALO Live Studio খোলা হচ্ছে। Token status ও Build controls UI-তে যাচাই করো; কোনো Build শুরু হয়েছে বলে দাবি কোরো না।" }''',
"voice Live Studio lifecycle guard")
v.write_text(s,encoding="utf-8")
print("Build83 durable progress, bounded upload, streaming artifact, Live Studio UI and safe voice launch applied")


# Complete Build83 APK identity checks and route project workflow to this branch.
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
s=a.read_text(encoding="utf-8")
s=once(s,"require(versionCode==93L)","require(versionCode==94L)","APK versionCode verifier")
s=once(s,'require(info.versionName=="82.0-Final-Voice-Development-Studio")',
       'require(info.versionName=="83.0-Durable-Live-Project-Studio")',"APK versionName verifier")
s=s.replace("ALO-Build81-Full-Voice-App-Game-Studio.apk","ALO-Build83-Durable-Live-Project-Studio.apk")
s=s.replace("Build80 APK Download সম্পন্ন","Build83 APK Download সম্পন্ন")
a.write_text(s,encoding="utf-8")

w=Path(".github/workflows/alo-user-project-build.yml")
ws=w.read_text(encoding="utf-8")
ws=once(ws,"branches: [alo-build-82-final-voice-development-studio]",
        "branches: [alo-build-83-durable-live-studio]","project workflow branch")
w.write_text(ws,encoding="utf-8")

# Persist each event synchronously so the last completed stage survives process death.
q=Path("app/src/main/java/com/alo/app/AloBuildProgress.kt")
qs=q.read_text(encoding="utf-8").replace(".putString(LOG,JSONArray().toString()).remove(\"error\").apply()",
                                           ".putString(LOG,JSONArray().toString()).remove(\"error\").commit()")
qs=qs.replace(".putLong(\"updated\",System.currentTimeMillis()).putString(LOG,bounded.toString()).apply()",
              ".putLong(\"updated\",System.currentTimeMillis()).putString(LOG,bounded.toString()).commit()")
qs=qs.replace(".putLong(\"updated\",System.currentTimeMillis()).apply()",
              ".putLong(\"updated\",System.currentTimeMillis()).commit()")
q.write_text(qs,encoding="utf-8")


# Open Live Studio after the user has explicitly approved project creation.
v=Path("app/src/main/java/com/alo/app/AloV6.kt")
vs=v.read_text(encoding="utf-8")
vs=once(vs,
'''val meta = AloProjectWorkspace.create(this, title, slug, kind)''',
'''val meta = AloProjectWorkspace.create(this, title, slug, kind)
                    h.postDelayed({ try { startActivity(Intent(this,AloBuildPipelineActivity::class.java).putExtra("alo_project_mode",true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)) } catch(e:Exception) { android.util.Log.e("ALO-LiveStudio","Could not open after project approval",e) } },500L)''',
"open Live Studio after approved project creation")
vs=once(vs,"ALO GitHub Build Studio খোলার জন্য dedicated voice function।",
         "ALO Live Studio খোলার জন্য dedicated voice function; 'লাইভ দেখাও' বা 'Live Studio খোলো' কমান্ডেও ব্যবহার করো।",
         "Live Studio voice aliases")
v.write_text(vs,encoding="utf-8")

# Keep the initial start event when the publisher begins its validation.
u=Path("app/src/main/java/com/alo/app/AloProjectGitHubPublisher.kt")
us=u.read_text(encoding="utf-8")
us=once(us,'        AloBuildProgress.reset(c,slug)\n        AloBuildProgress.record(c,"যাচাই","Project ও file list যাচাই হচ্ছে",2)',
            '        AloBuildProgress.record(c,"যাচাই","Project ও file list যাচাই হচ্ছে",2)',
            "preserve initial start event")
u.write_text(us,encoding="utf-8")

# Poll the persisted event log while Live Studio is visible.
a=Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
asrc=a.read_text(encoding="utf-8")
asrc=once(asrc,' private val main=Handler(Looper.getMainLooper())',
''' private val main=Handler(Looper.getMainLooper())
 private val liveRefresh=object:Runnable{override fun run(){if(!isFinishing){refreshLiveStudio();main.postDelayed(this,1000L)}}}''',
"live event polling")
asrc=once(asrc,' override fun onResume(){super.onResume();refreshLiveStudio()}',
''' override fun onResume(){super.onResume();main.removeCallbacks(liveRefresh);main.post(liveRefresh)}
 override fun onPause(){main.removeCallbacks(liveRefresh);super.onPause()}''',
"live event lifecycle")
asrc=asrc.replace("ALO-Build82-Final-Voice-Development-Studio.apk","ALO-Build83-Durable-Live-Project-Studio.apk")
asrc=asrc.replace("Build82 APK Download সম্পন্ন","Build83 APK Download সম্পন্ন")
a.write_text(asrc,encoding="utf-8")
