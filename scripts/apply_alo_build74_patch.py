from pathlib import Path
src=Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle=Path("app/build.gradle.kts")
workspace=Path("app/src/main/java/com/alo/app/AloProjectWorkspace.kt")
s=src.read_text(encoding="utf-8"); g=gradle.read_text(encoding="utf-8")
def once(t,o,n,label):
    if t.count(o)!=1: raise SystemExit(f"Build74 {label}: expected one anchor, found {t.count(o)}")
    return t.replace(o,n,1)
g=once(g,"versionCode = 84","versionCode = 85","versionCode")
g=once(g,'versionName = "73.0-Website-Project-Management"','versionName = "74.0-Multi-File-Development-Engine"',"versionName")
kotlin=r'''package com.alo.app
import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import java.util.Locale

/** Persistent multi-file workspace with path validation, atomic writes and per-file backups. */
object AloProjectWorkspace {
    private const val MAX_FILE_BYTES=2_000_000
    private const val MAX_PROJECT_BYTES=25_000_000
    data class Snapshot(val path:String,val content:String,val sha256:String)
    private fun root(c:Context)=File(c.filesDir,"alo-development-projects").apply{mkdirs()}
    private fun dir(c:Context,slug:String):File {
        require(slug.matches(Regex("[a-zA-Z0-9_-]{1,60}"))){"Project slug সঠিক নয়"}
        val base=root(c).canonicalFile; val d=File(base,slug).canonicalFile
        require(d.parentFile==base){"Project path নিরাপদ নয়"}; return d
    }
    private fun file(c:Context,slug:String,path:String):File {
        val clean=path.trim().replace('\\','/')
        require(clean.isNotBlank()&&!clean.startsWith("/")&&!clean.contains(":")){"File path সঠিক নয়"}
        val parts=clean.split("/")
        require(parts.none{it.isBlank()||it=="."||it==".."||it.equals(".git",true)||it.equals(".alo-backups",true)}){"নিরাপদ File path দাও"}
        val d=dir(c,slug); val f=File(d,clean).canonicalFile
        require(f.path.startsWith(d.path+File.separator)){"File project-এর বাইরে যেতে পারবে না"}; return f
    }
    private fun hash(b:ByteArray)=MessageDigest.getInstance("SHA-256").digest(b).joinToString(""){"%02x".format(it)}
    fun projects(c:Context):List<JSONObject> = root(c).listFiles()?.filter{it.isDirectory}?.mapNotNull{
        try{val f=File(it,"project.json");if(f.isFile)JSONObject(f.readText())else null}catch(_:Exception){null}
    }?.sortedByDescending{it.optLong("updatedAt",0L)}?:emptyList()
    fun files(c:Context,slug:String):List<String> {
        val d=dir(c,slug); if(!d.isDirectory)return emptyList()
        return d.walkTopDown().filter{it.isFile&&it.name!="project.json"&&!it.relativeTo(d).path.replace('\\','/').startsWith(".alo-backups/")}
            .map{it.relativeTo(d).path.replace('\\','/')}.sorted().toList()
    }
    fun read(c:Context,slug:String,path:String):Snapshot {
        val f=file(c,slug,path);require(f.isFile){"File পাওয়া যায়নি"}
        val b=f.readBytes();require(b.size<=MAX_FILE_BYTES){"File 2 MB-এর বেশি"}
        return Snapshot(path,b.toString(Charsets.UTF_8),hash(b))
    }
    fun write(c:Context,slug:String,path:String,content:String,expected:String?=null):String {
        val b=content.toByteArray(Charsets.UTF_8);require(b.size<=MAX_FILE_BYTES){"File 2 MB সীমা অতিক্রম করেছে"}
        val d=dir(c,slug);require(d.isDirectory){"Project পাওয়া যায়নি"}
        val f=file(c,slug,path);val old=if(f.isFile)f.readBytes()else null
        if(expected!=null)require((old?.let{hash(it)}?: "")==expected){"File অন্য জায়গা থেকে পরিবর্তিত হয়েছে; আবার পড়ে চেষ্টা করো"}
        if(old!=null&&old.contentEquals(b))return hash(b)
        val total=d.walkTopDown().filter{it.isFile&&it.name!="project.json"&&!it.relativeTo(d).path.replace('\\','/').startsWith(".alo-backups/")}.sumOf{it.length()}
        require(total-(old?.size?:0)+b.size<=MAX_PROJECT_BYTES){"Project 25 MB সীমা অতিক্রম করবে"}
        if(old!=null){val bd=File(d,".alo-backups").apply{mkdirs()};val n=path.replace(Regex("[^a-zA-Z0-9._-]"),"_").take(80)
            File(bd,n+"."+System.currentTimeMillis()+".bak").writeBytes(old);bd.listFiles()?.sortedByDescending{it.lastModified()}?.drop(40)?.forEach{it.delete()}}
        f.parentFile?.mkdirs();val tmp=File(f.parentFile,f.name+".alo-tmp")
        FileOutputStream(tmp).use{it.write(b);it.fd.sync()}
        if(f.exists()&&!f.delete()){tmp.delete();error("পুরোনো File replace করা যায়নি")}
        if(!tmp.renameTo(f)){tmp.delete();error("নতুন File সংরক্ষণ করা যায়নি")}
        val mf=File(d,"project.json");val m=if(mf.isFile)JSONObject(mf.readText())else JSONObject()
        m.put("updatedAt",System.currentTimeMillis()).put("files",JSONArray(files(c,slug))).put("fileCount",files(c,slug).size)
        mf.writeText(m.toString(2),Charsets.UTF_8);return hash(b)
    }
    fun create(c:Context,title:String,slug:String,kind:String):JSONObject {
        require(title.isNotBlank()){"Project-এর নাম দিতে হবে"}
        require(kind in listOf("website","web_app","game_2d","android_app")){"Project type সঠিক নয়"}
        val d=dir(c,slug);require(!d.exists()||d.listFiles().isNullOrEmpty()){"এই নামে Project আগে থেকেই আছে"};d.mkdirs()
        val files=when(kind){
            "website"->linkedMapOf("index.html" to html(title,"styles.css","app.js"),"styles.css" to css(),"app.js" to js(),"README.md" to "# "+title+"\n\nALO multi-file website.")
            "web_app"->linkedMapOf("index.html" to html(title,"src/styles.css","src/main.js"),"src/styles.css" to css(),"src/main.js" to js(),"package.json" to """{"name":"$slug","private":true,"version":"1.0.0","scripts":{"build":"vite build","start":"vite --host 0.0.0.0"},"devDependencies":{"vite":"^6.0.0"}}""","README.md" to "# "+title+"\n\nWeb app starter.")
            "game_2d"->linkedMapOf("index.html" to gameHtml(title),"src/game.js" to gameJs(),"src/game.css" to "html,body{margin:0;width:100%;height:100%;background:#101827;color:white}canvas{display:block;width:100%;height:100%;touch-action:none}","README.md" to "# "+title+"\n\nCanvas 2D game starter.")
            else->{
                val pkg="com.example."+slug.lowercase(Locale.ROOT).replace('-','_')
                linkedMapOf("settings.gradle.kts" to """pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }
rootProject.name = "$title"
include(":app")""",
                "build.gradle.kts" to """plugins { id("com.android.application") version "8.6.1" apply false }""",
                "app/build.gradle.kts" to """plugins { id("com.android.application") }
android { namespace = "$pkg"; compileSdk = 35
 defaultConfig { applicationId = "$pkg"; minSdk = 23; targetSdk = 35; versionCode = 1; versionName = "1.0" } }""",
                "app/src/main/AndroidManifest.xml" to """<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application android:theme="@android:style/Theme.Material.Light.NoActionBar" android:label="$title"><activity android:name=".MainActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>""",
                "app/src/main/java/"+pkg.replace('.','/')+"/MainActivity.kt" to """package $pkg
import android.app.Activity
import android.os.Bundle
import android.widget.TextView
class MainActivity : Activity() { override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); setContentView(TextView(this).apply { text = "$title"; textSize = 24f }) } }""",
                "README.md" to "# "+title+"\n\nAndroid Gradle starter; CI build/signing integration is a later stage.")
            }
        }
        files.forEach{(p,v)->write(c,slug,p,v)}
        val m=JSONObject().put("title",title.take(100)).put("slug",slug).put("kind",kind).put("createdAt",System.currentTimeMillis()).put("updatedAt",System.currentTimeMillis()).put("files",JSONArray(files.keys)).put("fileCount",files.size)
        File(d,"project.json").writeText(m.toString(2),Charsets.UTF_8);return m
    }
    private fun html(t:String,c:String,j:String)="""<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>$t</title><link rel="stylesheet" href="$c"></head><body><main><h1>$t</h1><p>প্রজেক্টের কাজ এখান থেকে শুরু করো।</p><button id="action">পরীক্ষা</button><p id="result"></p></main><script src="$j"></script></body></html>"""
    private fun css()="""*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#101827;color:#f4f7ff;font-family:system-ui}main{width:min(92%,680px);padding:32px;border:1px solid #34445e;border-radius:20px;background:#182438}button{padding:12px 20px;border:0;border-radius:10px;background:#6b8cff;color:white}"""
    private fun js()="""document.querySelector('#action')?.addEventListener('click',()=>{document.querySelector('#result').textContent='JavaScript interaction is working.'});"""
    private fun gameHtml(t:String)="""<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>$t</title><link rel="stylesheet" href="src/game.css"></head><body><canvas id="game"></canvas><script src="src/game.js"></script></body></html>"""
    private fun gameJs()="""const c=document.querySelector('#game'),x=c.getContext('2d');let px=80,py=80,score=0;function size(){c.width=innerWidth*devicePixelRatio;c.height=innerHeight*devicePixelRatio;x.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0)}addEventListener('resize',size);size();function draw(){x.clearRect(0,0,innerWidth,innerHeight);x.fillStyle='#17253a';x.fillRect(0,0,innerWidth,innerHeight);x.fillStyle='#62d6a5';x.fillRect(px,py,42,42);x.fillStyle='white';x.fillText('Score: '+score,18,28);requestAnimationFrame(draw)}draw();c.addEventListener('pointerdown',e=>{px=e.clientX-21;py=e.clientY-21;score++});"""
}
'''
workspace.write_text(kotlin,encoding="utf-8")
ui=r'''
    private fun showDevelopmentWorkspace() {
        val items=AloProjectWorkspace.projects(this)
        val labels=items.map{it.optString("title")+" · "+it.optString("kind")+" · "+it.optInt("fileCount")+" files"}.toTypedArray()
        AlertDialog.Builder(this).setTitle("ALO Multi-file Project Workspace")
            .setItems(labels){_,i->items.getOrNull(i)?.let{showDevelopmentProjectFiles(it.optString("slug"))}}
            .setPositiveButton("＋ নতুন Project"){_,_->showDevelopmentProjectTypePicker()}
            .setNegativeButton("বন্ধ",null).show()
    }
    private fun showDevelopmentProjectTypePicker() {
        val names=arrayOf("Website","Web App","2D Game","Android App")
        val kinds=arrayOf("website","web_app","game_2d","android_app")
        AlertDialog.Builder(this).setTitle("Project-এর ধরন বেছে নাও").setItems(names){_,i->promptDevelopmentProject(names[i],kinds[i])}.show()
    }
    private fun promptDevelopmentProject(type:String,kind:String) {
        val input=EditText(this).apply{hint="Project-এর নাম";setSingleLine(true)}
        AlertDialog.Builder(this).setTitle("$type Project তৈরি").setView(input).setNegativeButton("বাতিল",null)
            .setPositiveButton("Create"){_,_->
                val title=input.text.toString().trim()
                if(title.isBlank()){toast("Project-এর নাম লিখতে হবে");return@setPositiveButton}
                val slug=title.lowercase(Locale.ROOT).replace(Regex("[^a-z0-9_-]+"),"-").trim('-').take(40).ifBlank{"alo-project"}+"-"+(System.currentTimeMillis()%100000)
                try{AloProjectWorkspace.create(this,title,slug,kind);toast("Multi-file Project তৈরি হয়েছে");showDevelopmentProjectFiles(slug)}
                catch(e:Exception){toast("Project তৈরি ব্যর্থ: "+(e.message?:"অজানা সমস্যা").take(100))}
            }.show()
    }
    private fun showDevelopmentProjectFiles(slug:String) {
        val paths=AloProjectWorkspace.files(this,slug)
        val labels=(paths+"＋ নতুন File যোগ করো").toTypedArray()
        AlertDialog.Builder(this).setTitle("Project Files · "+slug).setItems(labels){_,i->
            if(i==paths.size)promptDevelopmentFile(slug) else paths.getOrNull(i)?.let{editDevelopmentFile(slug,it)}
        }.setPositiveButton("＋ File যোগ"){_,_->promptDevelopmentFile(slug)}.setNegativeButton("বন্ধ",null).show()
    }
    private fun promptDevelopmentFile(slug:String) {
        val input=EditText(this).apply{hint="যেমন: src/new-feature.js";setSingleLine(true)}
        AlertDialog.Builder(this).setTitle("নতুন File Path").setView(input).setNegativeButton("বাতিল",null)
            .setPositiveButton("পরবর্তী"){_,_->
                val path=input.text.toString().trim()
                try{AloProjectWorkspace.write(this,slug,path,"");editDevelopmentFile(slug,path)}
                catch(e:Exception){toast("File তৈরি ব্যর্থ: "+(e.message?:"অজানা সমস্যা").take(100))}
            }.show()
    }
    private fun editDevelopmentFile(slug:String,path:String) {
        try{
            val snap=AloProjectWorkspace.read(this,slug,path)
            val editor=EditText(this).apply{setText(snap.content);setSingleLine(false);minLines=8;maxLines=18;inputType=android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE or android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS}
            AlertDialog.Builder(this).setTitle(path).setView(ScrollView(this).apply{addView(editor)})
                .setNegativeButton("বাতিল",null).setPositiveButton("Save File"){_,_->
                    try{AloProjectWorkspace.write(this,slug,path,editor.text.toString(),snap.sha256);toast("File Save হয়েছে · "+path)}
                    catch(e:Exception){toast("Save ব্যর্থ: "+(e.message?:"অজানা সমস্যা").take(120))}
                }.show()
        }catch(e:Exception){toast("File খুলতে ব্যর্থ: "+(e.message?:"অজানা সমস্যা").take(100))}
    }
'''
s=once(s,'    private fun websiteProjects(): JSONArray =',ui+'\n    private fun websiteProjects(): JSONArray =',"workspace UI methods")
s=once(s,'''        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))
        panel.addView(btn("⇩ সব Website-এর Full Backup Export", CARD) { exportAllWebsiteProjectsZip() }, lp(4))

        val saved = websiteProjects()
''','''        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))
        panel.addView(btn("⇩ সব Website-এর Full Backup Export", CARD) { exportAllWebsiteProjectsZip() }, lp(4))
        panel.addView(btn("🧩 Multi-file Project Workspace", CARD) { showDevelopmentWorkspace() }, lp(6))

        val saved = websiteProjects()
''',"Studio workspace entry")
src.write_text(s,encoding="utf-8");gradle.write_text(g,encoding="utf-8")
print("Build74 multi-file project workspace and safe incremental file engine applied")
