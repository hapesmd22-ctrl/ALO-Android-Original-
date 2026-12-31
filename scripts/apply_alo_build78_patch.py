from pathlib import Path

def once(t,o,n,label):
    if t.count(o)!=1:raise SystemExit(f"Build78 {label}: expected one anchor, found {t.count(o)}")
    return t.replace(o,n,1)

gradle=Path("app/build.gradle.kts");g=gradle.read_text(encoding="utf-8")
g=once(g,"versionCode = 88","versionCode = 89","versionCode")
g=once(g,'versionName = "77.0-Supabase-Storage-Management"','versionName = "78.0-Supabase-Auth-Sessions"',"versionName")
gradle.write_text(g,encoding="utf-8")

Path("app/src/main/java/com/alo/app/AloProjectAuth.kt").write_text(r'''package com.alo.app

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

data class AloAuthSession(val accessToken:String,val refreshToken:String,val userId:String,val email:String,val expiresAt:Long)

object AloProjectAuthStore {
    private const val ALIAS="alo_project_auth_session_v1"
    private fun file(c:Context,slug:String):File {
        require(slug.matches(Regex("[A-Za-z0-9_-]{1,60}"))){"Project slug invalid"}
        val root=File(c.filesDir,"alo-development-projects").canonicalFile
        val dir=File(root,slug).canonicalFile
        require(dir.parentFile==root&&dir.isDirectory){"Project not found"}
        return File(dir,".alo-auth-session.enc")
    }
    private fun key():SecretKey {
        val ks=java.security.KeyStore.getInstance("AndroidKeyStore").apply{load(null)}
        (ks.getKey(ALIAS,null) as? SecretKey)?.let{return it}
        val kg=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore")
        kg.init(KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true).build())
        return kg.generateKey()
    }
    fun save(c:Context,slug:String,s:AloAuthSession) {
        require(s.accessToken.isNotBlank()&&s.refreshToken.isNotBlank()&&s.userId.isNotBlank())
        val plain=JSONObject().put("access",s.accessToken).put("refresh",s.refreshToken).put("uid",s.userId).put("email",s.email).put("expires",s.expiresAt).toString().toByteArray()
        val cipher=Cipher.getInstance("AES/GCM/NoPadding");cipher.init(Cipher.ENCRYPT_MODE,key())
        val enc=cipher.doFinal(plain);val all=ByteArray(cipher.iv.size+enc.size)
        System.arraycopy(cipher.iv,0,all,0,cipher.iv.size);System.arraycopy(enc,0,all,cipher.iv.size,enc.size)
        val target=file(c,slug);val tmp=File(target.parentFile,".alo-auth.tmp")
        tmp.writeBytes(all);if(target.exists())target.delete();check(tmp.renameTo(target)){"Session save failed"}
    }
    fun load(c:Context,slug:String):AloAuthSession? {
        val f=file(c,slug);if(!f.isFile)return null
        val all=f.readBytes();require(all.size>12){"Session file invalid"}
        val cipher=Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE,key(),GCMParameterSpec(128,all.copyOfRange(0,12)))
        val j=JSONObject(String(cipher.doFinal(all.copyOfRange(12,all.size)),Charsets.UTF_8))
        return AloAuthSession(j.getString("access"),j.getString("refresh"),j.getString("uid"),j.optString("email"),j.optLong("expires"))
    }
    fun clear(c:Context,slug:String){file(c,slug).delete()}
}

object AloProjectAuthClient {
    private fun call(base:String,key:String,path:String,body:JSONObject?,bearer:String?=null):JSONObject {
        require(base.startsWith("https://",true)&&key.isNotBlank()&&!key.contains("service_role",true)){"Secure Supabase public configuration required"}
        val c=URL(base.trimEnd('/')+path).openConnection() as HttpURLConnection
        try {
            c.requestMethod=if(body==null)"GET" else "POST";c.connectTimeout=15000;c.readTimeout=20000
            c.setRequestProperty("apikey",key);c.setRequestProperty("Content-Type","application/json")
            if(bearer!=null)c.setRequestProperty("Authorization","Bearer "+bearer)
            if(body!=null){c.doOutput=true;c.outputStream.use{it.write(body.toString().toByteArray())}}
            val code=c.responseCode;val stream=if(code in 200..299)c.inputStream else c.errorStream
            val text=stream?.bufferedReader()?.use{it.readText().take(32768)}?:"{}"
            if(code !in 200..299)throw IllegalStateException("Supabase Auth HTTP $code: "+text.take(300))
            return JSONObject(text)
        }finally{c.disconnect()}
    }
    private fun session(j:JSONObject):AloAuthSession? {
        val access=j.optString("access_token");val refresh=j.optString("refresh_token")
        if(access.isBlank()||refresh.isBlank())return null
        val user=j.optJSONObject("user")?:JSONObject()
        val expires=System.currentTimeMillis()+j.optLong("expires_in",3600)*1000L
        return AloAuthSession(access,refresh,user.optString("id"),user.optString("email"),expires)
    }
    fun signUp(base:String,key:String,email:String,password:String):AloAuthSession? {
        require(email.contains("@")&&email.length<=254){"Valid email required"}
        require(password.length>=8&&password.length<=128){"Password must be 8–128 characters"}
        return session(call(base,key,"/auth/v1/signup",JSONObject().put("email",email.trim()).put("password",password)))
    }
    fun signIn(base:String,key:String,email:String,password:String):AloAuthSession {
        require(email.contains("@")&&password.isNotBlank())
        return session(call(base,key,"/auth/v1/token?grant_type=password",JSONObject().put("email",email.trim()).put("password",password)))
            ?:error("Auth session response missing")
    }
    fun refresh(base:String,key:String,refreshToken:String):AloAuthSession {
        return session(call(base,key,"/auth/v1/token?grant_type=refresh_token",JSONObject().put("refresh_token",refreshToken)))
            ?:error("Refresh response missing")
    }
    fun signOut(base:String,key:String,accessToken:String) {
        call(base,key,"/auth/v1/logout",null,accessToken)
    }
}
''',encoding="utf-8")

Path("app/src/main/java/com/alo/app/AloProjectAuthActivity.kt").write_text(r'''package com.alo.app

import android.app.Activity
import android.os.Bundle
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** Explicit user-driven Supabase signup, login, refresh and logout UI. */
class AloProjectAuthActivity:Activity(){
    private lateinit var slug:String
    private lateinit var email:EditText
    private lateinit var password:EditText
    private lateinit var status:TextView
    private fun cfg()=AloProjectBackend.load(this,slug)?:error("আগে Supabase config Save করো")
    private fun say(s:String){runOnUiThread{status.text=s}}
    private fun button(label:String,action:()->Unit)=Button(this).apply{text=label;setOnClickListener{try{action()}catch(e:Exception){say("Auth ব্যর্থ: "+(e.message?: "Unknown error").take(500))}}}
    override fun onCreate(savedInstanceState:Bundle?){super.onCreate(savedInstanceState)
        slug=intent.getStringExtra("project_slug")?:run{finish();return}
        val root=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(20,20,20,20)}
        val scroll=ScrollView(this);scroll.addView(root)
        root.addView(TextView(this).apply{text="Supabase Auth · "+slug;textSize=20f})
        email=EditText(this).apply{hint="Email";setSingleLine(true)}
        password=EditText(this).apply{hint="Password (minimum 8 characters)";inputType=android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD;setSingleLine(true)}
        status=TextView(this).apply{text="Session status: "+(AloProjectAuthStore.load(this@AloProjectAuthActivity,slug)?.email?: "Signed out")}
        root.addView(email,ViewGroup.LayoutParams(-1,-2));root.addView(password,ViewGroup.LayoutParams(-1,-2))
        root.addView(button("Create account"){val c=cfg();val s=AloProjectAuthClient.signUp(c.projectUrl,c.anonKey,email.text.toString(),password.text.toString());if(s!=null){AloProjectAuthStore.save(this,slug,s);say("Account created · "+s.email)}else say("Signup request accepted. Email verification may be required; sign in after verification.") ;password.text.clear()})
        root.addView(button("Login"){val c=cfg();val s=AloProjectAuthClient.signIn(c.projectUrl,c.anonKey,email.text.toString(),password.text.toString());AloProjectAuthStore.save(this,slug,s);say("Signed in · "+s.email);password.text.clear()})
        root.addView(button("Refresh session"){val c=cfg();val old=AloProjectAuthStore.load(this,slug)?:error("No active session");val fresh=AloProjectAuthClient.refresh(c.projectUrl,c.anonKey,old.refreshToken);AloProjectAuthStore.save(this,slug,fresh);say("Session refreshed · "+fresh.email)})
        root.addView(button("Logout"){val c=cfg();val old=AloProjectAuthStore.load(this,slug)?:error("Already signed out");AloProjectAuthClient.signOut(c.projectUrl,c.anonKey,old.accessToken);AloProjectAuthStore.clear(this,slug);say("Signed out")})
        root.addView(status);root.addView(button("Close"){finish()})
        setContentView(scroll)
    }
}
''',encoding="utf-8")

manifest=Path("app/src/main/AndroidManifest.xml");m=manifest.read_text(encoding="utf-8")
m=once(m,'    <activity android:name=".AloProjectStorageActivity" android:exported="false" />',
'    <activity android:name=".AloProjectStorageActivity" android:exported="false" />\n    <activity android:name=".AloProjectAuthActivity" android:exported="false" />',"auth activity manifest")
manifest.write_text(m,encoding="utf-8")

storage=Path("app/src/main/java/com/alo/app/AloProjectStorageActivity.kt")
a=storage.read_text(encoding="utf-8")
a=once(a,'root.addView(button("Bucket list")',
'''root.addView(button("Auth & Session"){startActivity(Intent(this,AloProjectAuthActivity::class.java).putExtra("project_slug",slug))})
        root.addView(button("Bucket list")''',"auth manager entry")
storage.write_text(a,encoding="utf-8")
print("Build78 Supabase Auth and encrypted session management applied")
