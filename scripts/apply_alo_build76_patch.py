from pathlib import Path
import re

gradle=Path("app/build.gradle.kts")
g=gradle.read_text(encoding="utf-8")
def once(t,o,n,label):
    if t.count(o)!=1: raise SystemExit(f"Build76 {label}: expected one anchor, found {t.count(o)}")
    return t.replace(o,n,1)
g=once(g,"versionCode = 86","versionCode = 87","versionCode")
g=once(g,'versionName = "75.0-Secure-Backend-Foundation"','versionName = "76.0-Supabase-Database-Storage"',"versionName")
gradle.write_text(g,encoding="utf-8")

Path("app/src/main/java/com/alo/app/AloProjectDataClient.kt").write_text(r'''package com.alo.app

import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import org.json.JSONArray
import org.json.JSONObject

/**
 * Supabase REST + Storage client for a project's encrypted public configuration.
 * All calls use the user's anon/publishable key and rely on server-side RLS and Storage policies.
 * Administrative service-role credentials are deliberately unsupported.
 */
object AloProjectDataClient {
    private fun endpoint(base:String, path:String):URL {
        val clean=base.trim().trimEnd('/')
        require(clean.startsWith("https://",true)) { "HTTPS endpoint required" }
        return URL(clean + path)
    }
    private fun request(base:String,key:String,path:String,method:String="GET",body:ByteArray?=null,contentType:String="application/json",prefer:String?=null):ByteArray {
        require(key.isNotBlank() && key.length<=4096 && !key.contains("service_role",true)) { "Only public anon/publishable key is supported" }
        val c=endpoint(base,path).openConnection() as HttpURLConnection
        try {
            c.requestMethod=method
            c.connectTimeout=15000; c.readTimeout=20000
            c.setRequestProperty("apikey",key)
            c.setRequestProperty("Authorization","Bearer $key")
            c.setRequestProperty("Accept","application/json")
            if(body!=null) {
                c.doOutput=true; c.setRequestProperty("Content-Type",contentType)
                if(prefer!=null)c.setRequestProperty("Prefer",prefer)
                c.outputStream.use{it.write(body)}
            }
            val code=c.responseCode
            val stream=if(code in 200..299)c.inputStream else c.errorStream
            val bytes=stream?.use{readBounded(it,8*1024*1024)}?:ByteArray(0)
            if(code !in 200..299) throw IllegalStateException("Supabase HTTP $code: "+String(bytes,Charsets.UTF_8).take(300))
            return bytes
        } finally { c.disconnect() }
    }
    private fun readBounded(input:InputStream,max:Int):ByteArray {
        val out=ByteArrayOutputStream(); val buf=ByteArray(8192); var total=0
        while(true){val n=input.read(buf);if(n<0)break;total+=n;require(total<=max){"Response exceeds 8 MB limit"};out.write(buf,0,n)}
        return out.toByteArray()
    }
    private fun table(name:String):String {
        require(name.matches(Regex("[A-Za-z_][A-Za-z0-9_]{0,62}"))) { "Invalid table name" }
        return name
    }
    private fun bucket(name:String):String {
        require(name.matches(Regex("[A-Za-z0-9][A-Za-z0-9._-]{0,99}"))) { "Invalid bucket name" }
        return name
    }
    private fun objectPath(path:String):String {
        val p=path.trim().trim('/')
        require(p.isNotBlank() && p.length<=512 && p.split('/').none{it.isBlank()||it=="."||it==".."}) { "Invalid storage path" }
        require(!p.contains('\\') && !p.startsWith(".") && !p.contains("%2e",true)) { "Unsafe storage path" }
        return p.split('/').joinToString("/") { URLEncoder.encode(it,"UTF-8").replace("+","%20") }
    }
    fun select(base:String,key:String,table:String,query:String="select=*"):String {
        require(query.length<=1500 && !query.contains("\r") && !query.contains("\n")) { "Invalid query" }
        val q=if(query.isBlank())"select=*" else query
        return String(request(base,key,"/rest/v1/"+table(table)+"?"+q),Charsets.UTF_8)
    }
    fun insert(base:String,key:String,table:String,json:String):String {
        val arr=JSONArray(json); require(arr.length() in 1..100) { "Provide 1–100 JSON rows" }
        return String(request(base,key,"/rest/v1/"+table(table),"POST",arr.toString().toByteArray(),"application/json","return=representation"),Charsets.UTF_8)
    }
    fun update(base:String,key:String,table:String,filter:String,json:String):String {
        require(filter.startsWith("?") && filter.length<=1200 && !filter.contains("\r") && !filter.contains("\n")) { "Use a query filter beginning with ?" }
        val obj=JSONObject(json); require(obj.length() in 1..100) { "Provide JSON fields to update" }
        return String(request(base,key,"/rest/v1/"+table(table)+filter,"PATCH",obj.toString().toByteArray(),"application/json","return=representation"),Charsets.UTF_8)
    }
    fun delete(base:String,key:String,table:String,filter:String):String {
        require(filter.startsWith("?") && filter.length<=1200 && !filter.contains("\r") && !filter.contains("\n")) { "Use a query filter beginning with ?" }
        return String(request(base,key,"/rest/v1/"+table(table)+filter,"DELETE",null,"application/json","return=representation"),Charsets.UTF_8)
    }
    fun upload(base:String,key:String,bucket:String,path:String,bytes:ByteArray,mime:String="application/octet-stream"):String {
        require(bytes.size<=10*1024*1024) { "Upload limit is 10 MB" }
        require(mime.matches(Regex("[A-Za-z0-9.+-]+/[A-Za-z0-9.+-]+"))) { "Invalid MIME type" }
        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),"POST",bytes,mime,"x-upsert=false")
        return "Upload successful"
    }
    fun download(base:String,key:String,bucket:String,path:String):ByteArray =
        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path))
    fun listStorage(base:String,key:String,bucket:String):String {
        val payload=JSONObject().put("prefix","").put("limit",100).put("offset",0).toString().toByteArray()
        return String(request(base,key,"/storage/v1/object/list/"+bucket(bucket),"POST",payload,"application/json"),Charsets.UTF_8)
    }
}
''',encoding="utf-8")

src=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=src.read_text(encoding="utf-8")
old='''.setNeutralButton("Config মুছুন"){_,_->try{AloProjectBackend.clear(this,slug);toast("Backend config মুছে ফেলা হয়েছে")}catch(_:Exception){toast("Config মুছতে ব্যর্থ")}}'''
new='''.setNeutralButton("Database / Storage"){_,_->showProjectBackendConsole(slug)}'''
if s.count(old)!=1: raise SystemExit("Build76 backend action anchor mismatch")
s=s.replace(old,new,1)
anchor='''    private fun websiteProjects(): JSONArray = try { JSONArray(p.getString("websiteProjects", "[]") ?: "[]") } catch (e: Exception) { JSONArray() }
'''
ui='''    private fun showProjectBackendConsole(slug:String) {
        val cfg=try{AloProjectBackend.load(this,slug)}catch(e:Exception){null}
        if(cfg==null){toast("আগে Supabase config Save করো");return}
        val table=EditText(this).apply{hint="Table name (যেমন: notes)";setSingleLine(true)}
        val filter=EditText(this).apply{hint="Filter (যেমন: ?id=eq.1)";setSingleLine(true)}
        val json=EditText(this).apply{hint="JSON rows / object";minLines=3;inputType=android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE}
        val bucket=EditText(this).apply{hint="Storage bucket";setSingleLine(true)}
        val path=EditText(this).apply{hint="Storage object path";setSingleLine(true)}
        val box=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(24,8,24,4)
            addView(tv("Database: Select / Insert / Update / Delete. Update ও Delete-এর জন্য filter আবশ্যক। RLS policy অনুযায়ী ফলাফল নির্ধারিত হবে.",13f,MUT))
            addView(table,lp(6));addView(filter,lp(6));addView(json,lp(6))
            addView(tv("Storage: bucket-এর policy অনুযায়ী list, upload ও download করা যাবে।",13f,MUT))
            addView(bucket,lp(6));addView(path,lp(6))}
        AlertDialog.Builder(this).setTitle("Supabase Project Console").setView(box)
            .setItems(arrayOf("Database · Select","Database · Insert","Database · Update","Database · Delete","Storage · List objects","Storage · Upload local file","Storage · Download to project"))
            {_,choice->
                val result=try {
                    val t=table.text.toString().trim();val f=filter.text.toString().trim();val j=json.text.toString().trim()
                    when(choice){
                        0->AloProjectDataClient.select(cfg.projectUrl,cfg.anonKey,t)
                        1->AloProjectDataClient.insert(cfg.projectUrl,cfg.anonKey,t,j)
                        2->AloProjectDataClient.update(cfg.projectUrl,cfg.anonKey,t,f,j)
                        3->AloProjectDataClient.delete(cfg.projectUrl,cfg.anonKey,t,f)
                        4->AloProjectDataClient.listStorage(cfg.projectUrl,cfg.anonKey,bucket.text.toString().trim())
                        5->{toast("Upload UI পরবর্তী উন্নয়নে যোগ হবে");return@setItems}
                        else->{toast("Download UI পরবর্তী উন্নয়নে যোগ হবে");return@setItems}
                    }
                }catch(e:Exception){"Operation failed: "+(e.message?: "Unknown error").take(500)}
                AlertDialog.Builder(this).setTitle("Supabase result").setMessage(result.take(5000)).setPositiveButton("ঠিক আছে",null).show()
            }.setNeutralButton("Config মুছুন"){_,_->try{AloProjectBackend.clear(this,slug);toast("Backend config মুছে ফেলা হয়েছে")}catch(_:Exception){toast("Config মুছতে ব্যর্থ")}}
            .setNegativeButton("বন্ধ",null).show()
    }

'''
if s.count(anchor)!=1: raise SystemExit("Build76 console insertion anchor mismatch")
s=s.replace(anchor,ui+anchor,1)
src.write_text(s,encoding="utf-8")
print("Build76 Supabase REST database and storage client applied")
