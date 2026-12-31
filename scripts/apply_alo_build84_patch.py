from pathlib import Path

def once(path, old, new, label):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build84 {label}: expected one match, found {n}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# Reuse the exact GitHub credential already stored by Settings in AloSecretStore.
main = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = main.read_text(encoding="utf-8")
if s.count("private object AloSecretStore") != 1:
    raise SystemExit("Build84 shared store: AloSecretStore declaration not unique")
main.write_text(s.replace("private object AloSecretStore", "internal object AloSecretStore", 1), encoding="utf-8")

pipeline = "app/src/main/java/com/alo/app/AloBuildPipeline.kt"
once(pipeline,
''' private const val PREF="alo_build_pipeline_secure"; private const val TOKEN="github_pat"; private const val ALIAS="alo_build_pipeline_github_pat_v1"''',
''' private fun settingsPrefs(c:Context)=c.getSharedPreferences("alo",Context.MODE_PRIVATE)''',
"remove duplicate token storage")
once(pipeline,
''' private fun key():javax.crypto.SecretKey {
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
 }''',
''' fun saveToken(c:Context,raw:String) {
  val value=raw.trim()
  require((value.startsWith("github_pat_")||value.startsWith("ghp_"))&&value.length in 30..300){"GitHub Personal Access Token সঠিক নয়"}
  AloSecretStore.put(c,settingsPrefs(c),"github",value)
 }
 fun hasToken(c:Context)=AloSecretStore.get(c,settingsPrefs(c),"github").isNotBlank()
 private fun token(c:Context):String {
  return AloSecretStore.get(c,settingsPrefs(c),"github").takeIf{it.isNotBlank()}
   ?:error("Settings-এ GitHub Personal Access Token সংরক্ষণ করো")
 }''',
"reuse Settings encrypted token")
once(pipeline,
'''  if(code !in 200..299)error("GitHub API HTTP $code: "+out.take(400));return out''',
'''  if(code !in 200..299) {
   val detail=out.take(300)
   when(code) {
    403 -> error("GitHub permission denied (HTTP 403). Settings-এর GitHub Token-এ এই repository-র access এবং Actions: write / Contents: read-write permission যাচাই করো। API: "+detail)
    404 -> error("GitHub resource পাওয়া যায়নি (HTTP 404)। Token-টি hapesmd22-ctrl/ALO-Android-Original- repository দেখতে/পরিবর্তন করতে পারে কি না এবং branch/path ঠিক কি না যাচাই করো। API: "+detail)
    else -> error("GitHub API HTTP $code: "+detail)
   }
  }
  return out''',
"actionable GitHub API errors")

activity = "app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt"
once(activity,''' private lateinit var tokenInput:EditText
 private lateinit var saveButton:Button
''',"","remove duplicate token controls")
once(activity,
'''  root.addView(label("GitHub Personal Access Token",14f))
  tokenInput=EditText(this).apply{hint="github_pat_…";setSingleLine(true);inputType=android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD;setTextColor(0xFFFFFFFF.toInt());setHintTextColor(0xFF91A0B8.toInt())}
  root.addView(tokenInput)
  saveButton=Button(this).apply{text="Token নিরাপদে সংরক্ষণ";setOnClickListener{saveToken()}}
  root.addView(saveButton)
  status=label(if(AloBuildPipeline.hasToken(this))"GitHub Token সংরক্ষিত · Android Keystore" else "প্রথমে GitHub Token সংরক্ষণ করো")''',
'''  status=label(if(AloBuildPipeline.hasToken(this))"GitHub Token সংযুক্ত · Settings-এর নিরাপদ Storage" else "Settings-এ GitHub Token সংরক্ষণ করো")''',
"remove Studio token entry")
once(activity,
''' private fun saveToken(){
  try{AloBuildPipeline.saveToken(this,tokenInput.text.toString());tokenInput.setText("");status.text="Token নিরাপদে সংরক্ষিত";runButton.isEnabled=true;toast("GitHub Token সংরক্ষিত")}
  catch(e:Exception){toast(e.message?:"Token সংরক্ষণ ব্যর্থ")}
 }
''',"","remove Studio save handler")

gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 94") != 1 or g.count('versionName = "83.0-Durable-Live-Project-Studio"') != 1:
    raise SystemExit("Build84 version anchor mismatch")
g = g.replace("versionCode = 94", "versionCode = 95", 1)
g = g.replace('versionName = "83.0-Durable-Live-Project-Studio"', 'versionName = "84.0-Shared-GitHub-Token-Integration"', 1)
gradle.write_text(g, encoding="utf-8")

print("Build84 shared GitHub Settings token patch applied")
