package com.alo.app

import android.app.Activity
import android.app.AlertDialog
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.content.ContentValues
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.view.View
import android.widget.*
import android.content.pm.PackageManager
import java.security.MessageDigest
import java.util.zip.ZipInputStream

/** User-controlled GitHub Actions build monitor and verified APK download screen. */
class AloBuildPipelineActivity:Activity(){
 private val main=Handler(Looper.getMainLooper())
 private lateinit var status:TextView
 private lateinit var tokenInput:EditText
 private lateinit var saveButton:Button
 private lateinit var runButton:Button
 private lateinit var downloadButton:Button
 private var downloaded:Uri?=null
 @Volatile private var polling=false
 override fun onCreate(savedInstanceState:Bundle?){super.onCreate(savedInstanceState);buildUi()}
 private fun buildUi(){
  val root=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(24,24,24,24);setBackgroundColor(0xFF101827.toInt())}
  fun label(t:String,size:Float=15f)=TextView(this).apply{text=t;textSize=size;setTextColor(0xFFF3F6FF.toInt());setPadding(0,8,0,8)}
  root.addView(label("ALO · GitHub Build Studio",22f))
  root.addView(label("GitHub Personal Access Token",14f))
  tokenInput=EditText(this).apply{hint="github_pat_…";setSingleLine(true);inputType=android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD;setTextColor(0xFFFFFFFF.toInt());setHintTextColor(0xFF91A0B8.toInt())}
  root.addView(tokenInput)
  saveButton=Button(this).apply{text="Token নিরাপদে সংরক্ষণ";setOnClickListener{saveToken()}}
  root.addView(saveButton)
  status=label(if(AloBuildPipeline.hasToken(this))"GitHub Token সংরক্ষিত · Android Keystore" else "প্রথমে GitHub Token সংরক্ষণ করো")
  root.addView(status)
  runButton=Button(this).apply{text="GitHub Actions Build চালাও";isEnabled=AloBuildPipeline.hasToken(this@AloBuildPipelineActivity);setOnClickListener{startBuild()}}
  root.addView(runButton)
  root.addView(Button(this).apply{text="Upload & Build Android Project";isEnabled=AloBuildPipeline.hasToken(this@AloBuildPipelineActivity);setOnClickListener{startProjectBuild()} })
  downloadButton=Button(this).apply{text="Verified APK ডাউনলোড";isEnabled=false;setOnClickListener{downloadApk()}}
  root.addView(downloadButton)
  root.addView(label("নিরাপত্তা: Token এই ফোনের Android Keystore-এ encrypt করে রাখা হয়। APK কেবল সফল workflow, package/version ও signing certificate যাচাইয়ের পর Download-এ রাখা হবে।",12f))
  root.addView(Button(this).apply{text="বন্ধ";setOnClickListener{finish()}})
  setContentView(ScrollView(this).apply{addView(root)})
 }
 private fun saveToken(){
  try{AloBuildPipeline.saveToken(this,tokenInput.text.toString());tokenInput.setText("");status.text="Token নিরাপদে সংরক্ষিত";runButton.isEnabled=true;toast("GitHub Token সংরক্ষিত")}
  catch(e:Exception){toast(e.message?:"Token সংরক্ষণ ব্যর্থ")}
 }
 private fun toast(t:String)=Toast.makeText(this,t,Toast.LENGTH_LONG).show()
 private fun startBuild(){
  if(polling)return
  polling=true;runButton.isEnabled=false;downloadButton.isEnabled=false;status.text="GitHub Actions dispatch পাঠানো হচ্ছে…"
  Thread{
   try{
    AloBuildPipeline.dispatch(this)
    main.post{status.text="Build request পাঠানো হয়েছে · GitHub Actions run খোঁজা হচ্ছে…"}
    var run:AloBuildPipeline.Run?=null
    var attempts=0
    while(attempts<90){
     Thread.sleep(7000);attempts++
     run=AloBuildPipeline.latestRun(this)
     val current=run
     if(current!=null&&current.status=="completed")break
     main.post{status.text=if(current==null)"GitHub run অপেক্ষায়…" else "GitHub Actions: ${current.status}"}
    }
    val finalRun=run
    if(finalRun==null||finalRun.status!="completed")throw IllegalStateException("Build status নির্ধারিত সময়ের মধ্যে পাওয়া যায়নি। GitHub Actions থেকে পরে আবার পরীক্ষা করো।")
    if(finalRun.conclusion!="success")throw IllegalStateException("GitHub Actions Build ব্যর্থ: ${finalRun.conclusion}. Run: ${finalRun.url}")
    val artifact=AloBuildPipeline.latestApkArtifact(this)?:throw IllegalStateException("Build সফল, কিন্তু Build80 APK artifact পাওয়া যায়নি।")
    main.post{status.text="✓ GitHub Actions সফল · APK artifact পাওয়া গেছে";downloadButton.isEnabled=true;downloadButton.tag=artifact.id}
   }catch(e:Exception){main.post{status.text="Build error: "+(e.message?: "unknown").take(500);toast("Build সম্পন্ন হয়নি")}}
   finally{polling=false;main.post{runButton.isEnabled=true}}
  }.start()
 }

 private fun startProjectBuild(){
  if(polling)return
  val projects=AloProjectWorkspace.projects(this).filter{it.optString("kind")=="android_app"}
  if(projects.isEmpty()){toast("আগে Workspace-এ Android App Project তৈরি করো");return}
  val labels=projects.map{it.optString("title")+" · "+it.optString("slug")}.toTypedArray()
  AlertDialog.Builder(this).setTitle("Android Project বেছে নাও").setItems(labels){_,index->
   val slug=projects[index].optString("slug")
   AlertDialog.Builder(this).setTitle("Public GitHub Upload")
    .setMessage("Project-এর source code তোমার public GitHub repository-তে upload হবে। Password, API key, signing key বা private তথ্য রাখবে না। Upload করে Build চালাতে সম্মতি দাও।")
    .setNegativeButton("বাতিল",null)
    .setPositiveButton("Upload & Build"){_,_->
   polling=true;runButton.isEnabled=false;downloadButton.isEnabled=false
   status.text="Project GitHub-এ পাঠানো হচ্ছে…"
   Thread{
    try{
     val commit=AloProjectGitHubPublisher.publish(this,slug)
     main.post{status.text="GitHub commit তৈরি: "+commit+" · Build অপেক্ষায়…"}
     var run:AloProjectGitHubPublisher.Run?=null
     var attempts=0
     while(attempts<90){
      Thread.sleep(7000);attempts++
      run=AloProjectGitHubPublisher.latestRun(this,slug)
      val current=run
      if(current!=null&&current.status=="completed")break
      main.post{status.text=if(current==null)"GitHub Actions workflow অপেক্ষায়…" else "Project Build: "+current.status}
     }
     val finalRun=run?:error("Project Build workflow পাওয়া যায়নি")
     if(finalRun.status!="completed")error("Project Build নির্ধারিত সময়ে শেষ হয়নি: "+finalRun.url)
     if(finalRun.conclusion!="success")error("Project Build ব্যর্থ: "+finalRun.conclusion+" · "+finalRun.url)
     val artifact=AloProjectGitHubPublisher.artifact(this,finalRun.id,slug,"android_app")?:error("APK artifact পাওয়া যায়নি")
     val zip=AloBuildPipeline.downloadArtifact(this,artifact.id)
     var apk:ByteArray?=null
     ZipInputStream(zip.inputStream()).use{z->while(true){val e=z.nextEntry?:break;if(!e.isDirectory&&e.name.endsWith(".apk")){require(apk==null){"Artifact-এ একাধিক APK আছে"};apk=z.readBytes()}}}
     val bytes=apk?:error("Artifact ZIP-এ APK পাওয়া যায়নি")
     val file=java.io.File(cacheDir,"alo-user-project-"+slug+".apk");file.writeBytes(bytes)
     val flags=if(Build.VERSION.SDK_INT>=28)PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
     val info=packageManager.getPackageArchiveInfo(file.absolutePath,flags)?:error("Project APK metadata পড়া যায়নি")
     require(info.packageName.isNotBlank()&&info.packageName!="com.alo.app"){"Project APK package identity সঠিক নয়"}
     require((if(Build.VERSION.SDK_INT>=28)info.longVersionCode else info.versionCode.toLong())>0L){"Project APK versionCode সঠিক নয়"}
     val values=ContentValues().apply{put(MediaStore.Downloads.DISPLAY_NAME,slug+"-debug.apk");put(MediaStore.Downloads.MIME_TYPE,"application/vnd.android.package-archive");put(MediaStore.Downloads.RELATIVE_PATH,Environment.DIRECTORY_DOWNLOADS+"/ALO/Projects")}
     val uri=contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI,values)?:error("Download folder তৈরি করা যায়নি")
     contentResolver.openOutputStream(uri)?.use{it.write(bytes)}?:error("APK file লেখা যায়নি")
     file.delete()
     main.post{status.text="Project Build সফল · "+info.packageName+" · Downloads/ALO/Projects";toast("Project APK Download সম্পন্ন");downloadButton.text="Project APK খুলুন";downloadButton.tag=uri;downloadButton.isEnabled=true;downloadButton.setOnClickListener{openDownloaded(uri)}}
    }catch(e:Exception){main.post{status.text="Project Build error: "+(e.message?:"unknown").take(500);toast("Project Build সম্পন্ন হয়নি")}}
    finally{polling=false;main.post{runButton.isEnabled=true}}
   }.start()
    }.show()
  }.show()
 }

 private fun downloadApk(){
  val id=(downloadButton.tag as? Long)?:return
  downloadButton.isEnabled=false;status.text="GitHub থেকে APK artifact ডাউনলোড হচ্ছে…"
  Thread{
   try{
    val zip=AloBuildPipeline.downloadArtifact(this,id)
    var apk:ByteArray?=null
    ZipInputStream(zip.inputStream()).use{z->while(true){val e=z.nextEntry?:break;if(!e.isDirectory&&e.name.endsWith(".apk")){require(apk==null){"Artifact-এ একাধিক APK আছে"};apk=z.readBytes()}}}
    val bytes=apk?:error("Artifact ZIP-এ APK পাওয়া যায়নি")
    verifyApk(bytes)
    val values=ContentValues().apply{put(MediaStore.Downloads.DISPLAY_NAME,"ALO-Build81-Full-Voice-App-Game-Studio.apk");put(MediaStore.Downloads.MIME_TYPE,"application/vnd.android.package-archive");put(MediaStore.Downloads.RELATIVE_PATH,Environment.DIRECTORY_DOWNLOADS+"/ALO")}
    val uri=contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI,values)?:error("Download folder তৈরি করা যায়নি")
    contentResolver.openOutputStream(uri)?.use{it.write(bytes)}?:error("APK file লেখা যায়নি")
    downloaded=uri
    main.post{status.text="✓ APK যাচাই ও Download সম্পন্ন · Downloads/ALO";downloadButton.text="APK Download করা হয়েছে";downloadButton.isEnabled=true;downloadButton.setOnClickListener{openDownloaded(uri)};toast("Build80 APK Download সম্পন্ন")}
   }catch(e:Exception){main.post{status.text="APK verification/download ব্যর্থ: "+(e.message?:"unknown").take(500);downloadButton.isEnabled=true}}
  }.start()
 }
 private fun verifyApk(bytes:ByteArray){
  val file=java.io.File(cacheDir,"alo-build81-verify.apk");file.writeBytes(bytes)
  val flags=if(Build.VERSION.SDK_INT>=28)PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
  val info=packageManager.getPackageArchiveInfo(file.absolutePath,flags)?:error("APK metadata পড়া যায়নি")
  require(info.packageName=="com.alo.app"){"APK package identity mismatch"}
  val versionCode=if(Build.VERSION.SDK_INT>=28)info.longVersionCode else info.versionCode.toLong()
  require(versionCode==92L){"APK versionCode mismatch"}
  require(info.versionName=="81.0-Full-Voice-App-Game-Studio"){"APK versionName mismatch"}
  val signatures=if(Build.VERSION.SDK_INT>=28)info.signingInfo?.apkContentsSigners else info.signatures
  val cert=signatures?.firstOrNull()?.toByteArray()?:error("APK signing certificate পাওয়া যায়নি")
  val digest=MessageDigest.getInstance("SHA-256").digest(cert).joinToString(""){"%02x".format(it)}
  require(digest=="0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac"){"APK signing identity mismatch"}
  file.delete()
 }
 private fun openDownloaded(uri:Uri){startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(uri,"application/vnd.android.package-archive").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION))}
 override fun onDestroy(){polling=false;main.removeCallbacksAndMessages(null);super.onDestroy()}
}
