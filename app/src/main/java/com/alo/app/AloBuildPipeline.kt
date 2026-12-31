package com.alo.app
import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.spec.GCMParameterSpec

/** Secure GitHub Actions dispatcher and artifact downloader. */
object AloBuildPipeline {
 private const val PREF="alo_build_pipeline_secure"; private const val TOKEN="github_pat"; private const val ALIAS="alo_build_pipeline_github_pat_v1"
 private const val OWNER="hapesmd22-ctrl"; private const val REPO="ALO-Android-Original-"
 private const val BRANCH="alo-build-80-voice-controlled-development-studio"; private const val WORKFLOW="alo-build74-multi-file-development-engine.yml"
 private const val API="https://api.github.com"
 data class Run(val id:Long,val status:String,val conclusion:String,val url:String)
 data class Artifact(val id:Long,val name:String,val expired:Boolean,val url:String)
 private fun key():javax.crypto.SecretKey {
  val ks=KeyStore.getInstance("AndroidKeyStore").apply{load(null)}
  (ks.getKey(ALIAS,null) as? javax.crypto.SecretKey)?.let{return it}
  val gen=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore")
  gen.init(KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT).setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).setRandomizedEncryptionRequired(true).build())
  return gen.generateKey()
 }
 fun saveToken(c:Context,raw:String) {
  val t=raw.trim();require((t.startsWith("github_pat_")||t.startsWith("ghp_"))&&t.length in 30..300){"GitHub Personal Access Token সঠিক নয়"}
  val cipher=Cipher.getInstance("AES/GCM/NoPadding");cipher.init(Cipher.ENCRYPT_MODE,key())
  val data=cipher.doFinal(t.toByteArray(Charsets.UTF_8))
  c.getSharedPreferences(PREF,Context.MODE_PRIVATE).edit().putString(TOKEN,Base64.encodeToString(cipher.iv,Base64.NO_WRAP)+"."+Base64.encodeToString(data,Base64.NO_WRAP)).apply()
 }
 fun hasToken(c:Context)=c.getSharedPreferences(PREF,Context.MODE_PRIVATE).contains(TOKEN)
 private fun token(c:Context):String {
  val raw=c.getSharedPreferences(PREF,Context.MODE_PRIVATE).getString(TOKEN,null)?:error("আগে GitHub Token সংরক্ষণ করো")
  val p=raw.split(".");require(p.size==2){"Encrypted token data সঠিক নয়"}
  val cipher=Cipher.getInstance("AES/GCM/NoPadding");cipher.init(Cipher.DECRYPT_MODE,key(),GCMParameterSpec(128,Base64.decode(p[0],Base64.NO_WRAP)))
  return String(cipher.doFinal(Base64.decode(p[1],Base64.NO_WRAP)),Charsets.UTF_8)
 }
 private fun request(c:Context,path:String,method:String="GET",body:String?=null):String {
  val x=URL(API+path).openConnection() as HttpURLConnection;x.connectTimeout=15000;x.readTimeout=25000;x.requestMethod=method
  x.setRequestProperty("Authorization","Bearer "+token(c));x.setRequestProperty("Accept","application/vnd.github+json");x.setRequestProperty("X-GitHub-Api-Version","2022-11-28")
  if(body!=null){x.doOutput=true;x.setRequestProperty("Content-Type","application/json");x.outputStream.use{it.write(body.toByteArray(Charsets.UTF_8))}}
  val code=x.responseCode;val stream=if(code in 200..299)x.inputStream else x.errorStream;val out=stream?.use{it.readBytes().toString(Charsets.UTF_8)}?:"";x.disconnect()
  if(code !in 200..299)error("GitHub API HTTP $code: "+out.take(400));return out
 }
 fun dispatch(c:Context){request(c,"/repos/$OWNER/$REPO/actions/workflows/$WORKFLOW/dispatches","POST",JSONObject().put("ref",BRANCH).toString())}
 fun latestRun(c:Context):Run? {
  val a=JSONObject(request(c,"/repos/$OWNER/$REPO/actions/runs?branch=$BRANCH&event=workflow_dispatch&per_page=10")).optJSONArray("workflow_runs")?:return null
  val o=a.optJSONObject(0)?:return null;return Run(o.optLong("id"),o.optString("status"),o.optString("conclusion"),o.optString("html_url"))
 }
 fun latestApkArtifact(c:Context):Artifact? {
  val run=latestRun(c)?:return null;if(run.status!="completed"||run.conclusion!="success")return null
  val a=JSONObject(request(c,"/repos/$OWNER/$REPO/actions/runs/${run.id}/artifacts?per_page=50")).optJSONArray("artifacts")?:return null
  for(i in 0 until a.length()){val o=a.optJSONObject(i)?:continue;if(o.optString("name")=="ALO-Build-80-Voice-Controlled-Development-Studio-APK"&&!o.optBoolean("expired"))return Artifact(o.optLong("id"),o.optString("name"),false,o.optString("archive_download_url"))}
  return null
 }
 fun downloadArtifact(c:Context,id:Long):ByteArray {
  val x=URL("$API/repos/$OWNER/$REPO/actions/artifacts/$id/zip").openConnection() as HttpURLConnection
  x.instanceFollowRedirects=false;x.connectTimeout=15000;x.readTimeout=60000;x.setRequestProperty("Authorization","Bearer "+token(c));x.setRequestProperty("Accept","application/vnd.github+json")
  val code=x.responseCode;val location=x.getHeaderField("Location");x.disconnect();require(code==302&&!location.isNullOrBlank()){"Artifact redirect পাওয়া যায়নি: HTTP $code"}
  val f=URL(location).openConnection() as HttpURLConnection;f.connectTimeout=15000;f.readTimeout=60000
  val status=f.responseCode;require(status in 200..299){"Artifact download HTTP $status"}
  val bytes=f.inputStream.use{input->val out=ByteArrayOutputStream();val buf=ByteArray(8192);var total=0;while(true){val n=input.read(buf);if(n<0)break;total+=n;require(total<=150*1024*1024){"Artifact 150 MB সীমা অতিক্রম করেছে"};out.write(buf,0,n)};out.toByteArray()}
  f.disconnect();return bytes
 }
}
