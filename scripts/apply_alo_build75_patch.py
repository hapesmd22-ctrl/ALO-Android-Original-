from pathlib import Path
src=Path("app/src/main/java/com/alo/app/AloV6.kt"); gradle=Path("app/build.gradle.kts")
s=src.read_text(encoding="utf-8"); g=gradle.read_text(encoding="utf-8")
def once(t,o,n,label):
 if t.count(o)!=1: raise SystemExit(f"Build75 {label}: anchor count {t.count(o)}")
 return t.replace(o,n,1)
g=once(g,"versionCode = 85","versionCode = 86","versionCode")
g=once(g,'versionName = "74.0-Multi-File-Development-Engine"','versionName = "75.0-Secure-Backend-Foundation"',"versionName")
old='''        val labels=(paths+"＋ নতুন File যোগ করো").toTypedArray()
        AlertDialog.Builder(this).setTitle("Project Files · "+slug).setItems(labels){_,i->
            if(i==paths.size)promptDevelopmentFile(slug) else paths.getOrNull(i)?.let{editDevelopmentFile(slug,it)}
        }.setPositiveButton("＋ File যোগ"){_,_->promptDevelopmentFile(slug)}.setNegativeButton("বন্ধ",null).show()
'''
new='''        val labels=(paths+"＋ নতুন File যোগ করো"+"☁ Database / Storage সংযোগ").toTypedArray()
        AlertDialog.Builder(this).setTitle("Project Files · "+slug).setItems(labels){_,i->
            when { i<paths.size -> paths.getOrNull(i)?.let{editDevelopmentFile(slug,it)}
                i==paths.size -> promptDevelopmentFile(slug)
                else -> showDevelopmentBackend(slug) }
        }.setPositiveButton("＋ File যোগ"){_,_->promptDevelopmentFile(slug)}
            .setNeutralButton("☁ Backend"){_,_->showDevelopmentBackend(slug)}
            .setNegativeButton("বন্ধ",null).show()
'''
s=once(s,old,new,"backend menu")
anchor='''    private fun websiteProjects(): JSONArray = try { JSONArray(p.getString("websiteProjects", "[]") ?: "[]") } catch (e: Exception) { JSONArray() }
'''
ui='''    private fun showDevelopmentBackend(slug:String) {
        val saved=try{AloProjectBackend.load(this,slug)}catch(_:Exception){null}
        val url=EditText(this).apply{hint="https://your-project.supabase.co";setSingleLine(true);setText(saved?.projectUrl?: "")}
        val key=EditText(this).apply{hint="Supabase anon / publishable key";inputType=InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD;setText(saved?.anonKey?: "")}
        val box=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(24,8,24,4);addView(tv("শুধু public anon/publishable key ব্যবহার করবে। Service-role বা secret key দেবে না।",13f,MUT));addView(url,lp(8));addView(key,lp(8))}
        AlertDialog.Builder(this).setTitle("Database & Storage · Supabase").setView(box)
            .setPositiveButton("Save & Test"){_,_->
                try {
                    val cfg=AloProjectBackend.Config(url.text.toString().trim().trimEnd('/'),key.text.toString().trim())
                    AloProjectBackend.save(this,slug,cfg.projectUrl,cfg.anonKey);setLiveWork("Supabase সংযোগ পরীক্ষা চলছে…")
                    thread { val result=try{AloProjectBackend.test(cfg)}catch(e:Exception){"সংযোগ ব্যর্থ: "+(e.message?: "Network error").take(120)}
                        runOnUiThread{setLiveWork(result);toast(result)} }
                } catch(e:Exception){toast("Backend config ব্যর্থ: "+(e.message?: "অজানা সমস্যা").take(120))}
            }.setNeutralButton("Config মুছুন"){_,_->try{AloProjectBackend.clear(this,slug);toast("Backend config মুছে ফেলা হয়েছে")}catch(_:Exception){toast("Config মুছতে ব্যর্থ")}}
            .setNegativeButton("বাতিল",null).show()
    }

'''
s=once(s,anchor,ui+anchor,"backend UI")
Path("app/src/main/java/com/alo/app/AloProjectBackend.kt").write_text("package com.alo.app\nimport android.content.Context\nimport android.security.keystore.KeyGenParameterSpec\nimport android.security.keystore.KeyProperties\nimport org.json.JSONObject\nimport java.io.File\nimport java.net.HttpURLConnection\nimport java.net.URL\nimport java.security.KeyStore\nimport javax.crypto.Cipher\nimport javax.crypto.KeyGenerator\nimport javax.crypto.SecretKey\nimport javax.crypto.spec.GCMParameterSpec\n\n/** Per-project Supabase profile. Stores only public anon/publishable keys, never service-role secrets. */\nobject AloProjectBackend {\n data class Config(val projectUrl:String,val anonKey:String)\n private const val ALIAS=\"alo_project_backend_v1\"\n private fun dir(c:Context,slug:String):File {\n  require(slug.matches(Regex(\"[a-zA-Z0-9_-]{1,60}\"))){\"Project slug সঠিক নয়\"}\n  val root=File(c.filesDir,\"alo-development-projects\").canonicalFile\n  val d=File(root,slug).canonicalFile\n  require(d.parentFile==root&&d.isDirectory){\"Project পাওয়া যায়নি\"}\n  return d\n }\n private fun key():SecretKey {\n  val ks=KeyStore.getInstance(\"AndroidKeyStore\").apply{load(null)}\n  (ks.getKey(ALIAS,null) as? SecretKey)?.let{return it}\n  val kg=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,\"AndroidKeyStore\")\n  kg.init(KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)\n   .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).setRandomizedEncryptionRequired(true).build())\n  return kg.generateKey()\n }\n fun save(c:Context,slug:String,url:String,anonKey:String) {\n  val u=URL(url.trim().trimEnd('/'))\n  require(u.protocol==\"https\"&&u.host.isNotBlank()&&u.userInfo==null&&u.query==null&&u.ref==null){\"HTTPS Supabase Project URL দিতে হবে\"}\n  require(anonKey.isNotBlank()&&anonKey.length<=4096){\"Public anon/publishable key দিতে হবে\"}\n  require(!anonKey.contains(\"service_role\",true)){\"Service-role key ব্যবহার করা যাবে না\"}\n  val plain=JSONObject().put(\"url\",u.toString().trimEnd('/')).put(\"key\",anonKey.trim()).toString().toByteArray()\n  val cipher=Cipher.getInstance(\"AES/GCM/NoPadding\");cipher.init(Cipher.ENCRYPT_MODE,key())\n  val enc=cipher.doFinal(plain);val out=ByteArray(cipher.iv.size+enc.size)\n  System.arraycopy(cipher.iv,0,out,0,cipher.iv.size);System.arraycopy(enc,0,out,cipher.iv.size,enc.size)\n  val target=File(dir(c,slug),\".alo-backend.enc\");val tmp=File(target.parentFile,\".alo-backend.tmp\")\n  tmp.writeBytes(out);if(target.exists())target.delete();check(tmp.renameTo(target)){\"Config save ব্যর্থ\"}\n }\n fun load(c:Context,slug:String):Config? {\n  val f=File(dir(c,slug),\".alo-backend.enc\");if(!f.isFile)return null\n  val b=f.readBytes();require(b.size>12){\"Encrypted config অসম্পূর্ণ\"}\n  val cipher=Cipher.getInstance(\"AES/GCM/NoPadding\")\n  cipher.init(Cipher.DECRYPT_MODE,key(),GCMParameterSpec(128,b.copyOfRange(0,12)))\n  val j=JSONObject(String(cipher.doFinal(b.copyOfRange(12,b.size)),Charsets.UTF_8))\n  return Config(j.getString(\"url\"),j.getString(\"key\"))\n }\n fun clear(c:Context,slug:String){File(dir(c,slug),\".alo-backend.enc\").delete()}\n fun test(config:Config):String {\n  val conn=URL(config.projectUrl.trimEnd('/')+\"/rest/v1/\").openConnection() as HttpURLConnection\n  return try {\n   conn.requestMethod=\"GET\";conn.connectTimeout=10000;conn.readTimeout=10000\n   conn.setRequestProperty(\"apikey\",config.anonKey);conn.setRequestProperty(\"Authorization\",\"Bearer \"+config.anonKey)\n   val code=conn.responseCode\n   when(code){in 200..299->\"Supabase সংযোগ সফল (HTTP $code)\";401,403->\"Key বা access policy যাচাই করো (HTTP $code)\";else->\"Supabase উত্তর দিয়েছে (HTTP $code)\"}\n  } finally {conn.disconnect()}\n }\n}\n",encoding="utf-8")
src.write_text(s,encoding="utf-8"); gradle.write_text(g,encoding="utf-8")
print("Build75 secure backend integration applied")

# CI activation touch after Build75 workflow registration.
