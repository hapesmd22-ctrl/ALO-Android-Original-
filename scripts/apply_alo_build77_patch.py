from pathlib import Path

def once(text, old, new, label):
    if text.count(old) != 1:
        raise SystemExit(f"Build77 {label}: expected one anchor, found {text.count(old)}")
    return text.replace(old, new, 1)

gradle=Path("app/build.gradle.kts")
g=gradle.read_text(encoding="utf-8")
g=once(g,"versionCode = 87","versionCode = 88","versionCode")
g=once(g,'versionName = "76.0-Supabase-Database-Storage"','versionName = "77.0-Supabase-Storage-Management"',"versionName")
gradle.write_text(g,encoding="utf-8")

client=Path("app/src/main/java/com/alo/app/AloProjectDataClient.kt")
d=client.read_text(encoding="utf-8")
d=once(d,'fun listStorage(base:String,key:String,bucket:String):String {','''fun listBuckets(base:String,key:String):String =
        String(request(base,key,"/storage/v1/bucket"),Charsets.UTF_8)
    fun deleteObject(base:String,key:String,bucket:String,path:String):String {
        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),"DELETE")
        return "Delete successful"
    }
    fun listStorage(base:String,key:String,bucket:String):String {''',"storage management APIs")
client.write_text(d,encoding="utf-8")

Path("app/src/main/java/com/alo/app/AloProjectStorageActivity.kt").write_text(r'''package com.alo.app

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.os.Bundle
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** User-consented local-file picker and Supabase Storage manager. */
class AloProjectStorageActivity : Activity() {
    private lateinit var slug:String
    private lateinit var bucket:EditText
    private lateinit var path:EditText
    private lateinit var status:TextView
    private var pendingDownload:ByteArray?=null
    private fun cfg()=AloProjectBackend.load(this,slug) ?: error("Supabase config পাওয়া যায়নি")
    private fun say(s:String){runOnUiThread{status.text=s}}
    private fun button(label:String,action:()->Unit)=Button(this).apply{text=label;setOnClickListener{try{action()}catch(e:Exception){say("ব্যর্থ: "+(e.message?: "Unknown error").take(500))}}}
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        slug=intent.getStringExtra("project_slug") ?: run{finish();return}
        val root=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(20,20,20,20)}
        val scroll=ScrollView(this);scroll.addView(root)
        bucket=EditText(this).apply{hint="Bucket name";setSingleLine(true)}
        path=EditText(this).apply{hint="Object path (folder/file.ext)";setSingleLine(true)}
        status=TextView(this).apply{text="Supabase Storage · HTTPS · public key + RLS/Storage policy"}
        root.addView(TextView(this).apply{text="Project Storage Manager · "+slug;textSize=20f})
        root.addView(bucket,ViewGroup.LayoutParams(-1,-2));root.addView(path,ViewGroup.LayoutParams(-1,-2))
        root.addView(button("Bucket list"){val c=cfg();say(AloProjectDataClient.listBuckets(c.projectUrl,c.anonKey).take(5000))})
        root.addView(button("File list"){val c=cfg();say(AloProjectDataClient.listStorage(c.projectUrl,c.anonKey,bucket.text.toString()).take(5000))})
        root.addView(button("Upload local file"){val i=Intent(Intent.ACTION_OPEN_DOCUMENT).apply{addCategory(Intent.CATEGORY_OPENABLE);type="*/*"};startActivityForResult(i,7101)})
        root.addView(button("Download file"){val c=cfg();val bytes=AloProjectDataClient.download(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString());pendingDownload=bytes;val name=path.text.toString().substringAfterLast('/').ifBlank{"download.bin"};val i=Intent(Intent.ACTION_CREATE_DOCUMENT).apply{addCategory(Intent.CATEGORY_OPENABLE);type="application/octet-stream";putExtra(Intent.EXTRA_TITLE,name)};startActivityForResult(i,7102)})
        root.addView(button("Delete file"){AlertDialog.Builder(this).setTitle("ফাইল মুছবে?").setMessage("এই Storage object স্থায়ীভাবে মুছে যাবে।").setNegativeButton("বাতিল",null).setPositiveButton("মুছুন"){_,_->try{val c=cfg();say(AloProjectDataClient.deleteObject(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString()))}catch(e:Exception){say("Delete ব্যর্থ: "+(e.message?: "Unknown error"))}}.show()})
        root.addView(status)
        root.addView(button("বন্ধ"){finish()})
        setContentView(scroll)
    }
    @Deprecated("Legacy result callback retained for broad Android compatibility")
    override fun onActivityResult(requestCode:Int,resultCode:Int,data:Intent?){
        super.onActivityResult(requestCode,resultCode,data)
        if(resultCode!=RESULT_OK||data?.data==null)return
        val uri=data.data!!
        try{
            when(requestCode){
                7101->{val bytes=contentResolver.openInputStream(uri)?.use{input->val out=java.io.ByteArrayOutputStream();val b=ByteArray(8192);var n=0;while(true){val x=input.read(b);if(x<0)break;n+=x;require(n<=10*1024*1024){"ফাইল 10 MB-এর বেশি"};out.write(b,0,x)};out.toByteArray()}?:error("ফাইল পড়া যায়নি");val c=cfg();say(AloProjectDataClient.upload(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString(),bytes,contentResolver.getType(uri)?: "application/octet-stream"))}
                7102->{val bytes=pendingDownload?:error("Download data নেই");contentResolver.openOutputStream(uri)?.use{it.write(bytes)}?:error("ফাইল save করা যায়নি");pendingDownload=null;say("Download সম্পন্ন · "+bytes.size+" bytes")}
            }
        }catch(e:Exception){say("ফাইল অপারেশন ব্যর্থ: "+(e.message?: "Unknown error").take(400))}
    }
}
''',encoding="utf-8")

manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8")
m=once(m,"</application>",'    <activity android:name=".AloProjectStorageActivity" android:exported="false" />\n    </application>',"storage activity manifest")
manifest.write_text(m,encoding="utf-8")

src=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=src.read_text(encoding="utf-8")
marker='private fun showProjectBackendConsole'
if marker not in s: raise SystemExit("Build77 console function missing")
head,tail=s.split(marker,1)
old='.setNeutralButton("Config মুছুন"){_,_->try{AloProjectBackend.clear(this,slug);toast("Backend config মুছে ফেলা হয়েছে")}catch(_:Exception){toast("Config মুছতে ব্যর্থ")}}'
if tail.count(old)!=1: raise SystemExit("Build77 console-only button anchor mismatch")
tail=tail.replace(old,'''.setPositiveButton("Storage Manager"){_,_->startActivity(android.content.Intent(this,AloProjectStorageActivity::class.java).putExtra("project_slug",slug))}
            .setNeutralButton("Config মুছুন"){_,_->try{AloProjectBackend.clear(this,slug);toast("Backend config মুছে ফেলা হয়েছে")}catch(_:Exception){toast("Config মুছতে ব্যর্থ")}}''',1)
s=head+marker+tail
src.write_text(s,encoding="utf-8")
print("Build77 Storage Manager implementation applied")
