from pathlib import Path

def once(t,o,n,label):
    if t.count(o)!=1:raise SystemExit(f"Build79 {label}: expected one anchor, found {t.count(o)}")
    return t.replace(o,n,1)

gradle=Path("app/build.gradle.kts");g=gradle.read_text(encoding="utf-8")
g=once(g,"versionCode = 89","versionCode = 90","versionCode")
g=once(g,'versionName = "78.0-Supabase-Auth-Sessions"','versionName = "79.0-Integrated-Supabase-Backend"',"versionName")
gradle.write_text(g,encoding="utf-8")

client=Path("app/src/main/java/com/alo/app/AloProjectDataClient.kt")
d=client.read_text(encoding="utf-8")
d=once(d,'contentType:String="application/json",prefer:String?=null):ByteArray {','contentType:String="application/json",prefer:String?=null,bearerToken:String?=null):ByteArray {',"request session parameter")
d=once(d,'c.setRequestProperty("Authorization","Bearer $key")','c.setRequestProperty("Authorization","Bearer "+(bearerToken?.takeIf{it.isNotBlank()}?:key))',"Authorization session token")
d=once(d,'fun listBuckets(base:String,key:String):String =\n        String(request(base,key,"/storage/v1/bucket"),Charsets.UTF_8)',
'fun listBuckets(base:String,key:String,bearerToken:String?=null):String =\n        String(request(base,key,"/storage/v1/bucket",bearerToken=bearerToken),Charsets.UTF_8)',"bucket session")
d=once(d,'fun deleteObject(base:String,key:String,bucket:String,path:String):String {\n        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),"DELETE")',
'fun deleteObject(base:String,key:String,bucket:String,path:String,bearerToken:String?=null):String {\n        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),"DELETE",bearerToken=bearerToken)',"delete session")
d=once(d,'fun listStorage(base:String,key:String,bucket:String):String {','fun listStorage(base:String,key:String,bucket:String,bearerToken:String?=null):String {',"list session")
d=once(d,'request(base,key,"/storage/v1/object/list/"+bucket(bucket),"POST",payload,"application/json")',
'request(base,key,"/storage/v1/object/list/"+bucket(bucket),"POST",payload,"application/json",bearerToken=bearerToken)',"list request session")
d=once(d,'fun select(base:String,key:String,table:String,query:String="select=*"):String {',
'fun select(base:String,key:String,table:String,query:String="select=*",bearerToken:String?=null):String {',"select signature")
d=once(d,'request(base,key,"/rest/v1/"+table(table)+"?"+q)','request(base,key,"/rest/v1/"+table(table)+"?"+q,bearerToken=bearerToken)',"select bearer")
d=once(d,'fun insert(base:String,key:String,table:String,json:String):String {','fun insert(base:String,key:String,table:String,json:String,bearerToken:String?=null):String {',"insert signature")
d=once(d,'request(base,key,"/rest/v1/"+table(table),"POST",arr.toString().toByteArray(),"application/json","return=representation")',
'request(base,key,"/rest/v1/"+table(table),"POST",arr.toString().toByteArray(),"application/json","return=representation",bearerToken)',"insert bearer")
d=once(d,'fun update(base:String,key:String,table:String,filter:String,json:String):String {',
'fun update(base:String,key:String,table:String,filter:String,json:String,bearerToken:String?=null):String {',"update signature")
d=once(d,'request(base,key,"/rest/v1/"+table(table)+filter,"PATCH",obj.toString().toByteArray(),"application/json","return=representation")',
'request(base,key,"/rest/v1/"+table(table)+filter,"PATCH",obj.toString().toByteArray(),"application/json","return=representation",bearerToken)',"update bearer")
d=once(d,'fun delete(base:String,key:String,table:String,filter:String):String {',
'fun delete(base:String,key:String,table:String,filter:String,bearerToken:String?=null):String {',"delete signature")
d=once(d,'request(base,key,"/rest/v1/"+table(table)+filter,"DELETE",null,"application/json","return=representation")',
'request(base,key,"/rest/v1/"+table(table)+filter,"DELETE",null,"application/json","return=representation",bearerToken)',"delete bearer")
d=once(d,'fun upload(base:String,key:String,bucket:String,path:String,bytes:ByteArray,mime:String="application/octet-stream"):String {',
'fun upload(base:String,key:String,bucket:String,path:String,bytes:ByteArray,mime:String="application/octet-stream",bearerToken:String?=null):String {',"upload signature")
d=once(d,'request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),"POST",bytes,mime,"x-upsert=false")',
'request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),"POST",bytes,mime,"x-upsert=false",bearerToken)',"upload bearer")
d=once(d,'fun download(base:String,key:String,bucket:String,path:String):ByteArray =\n        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path))',
'fun download(base:String,key:String,bucket:String,path:String,bearerToken:String?=null):ByteArray =\n        request(base,key,"/storage/v1/object/"+bucket(bucket)+"/"+objectPath(path),bearerToken=bearerToken)',"download bearer")
client.write_text(d,encoding="utf-8")

storage=Path("app/src/main/java/com/alo/app/AloProjectStorageActivity.kt")
a=storage.read_text(encoding="utf-8")
a=once(a,'private fun cfg()=AloProjectBackend.load(this,slug) ?: error("Supabase config পাওয়া যায়নি")',
'''private fun cfg()=AloProjectBackend.load(this,slug) ?: error("Supabase config পাওয়া যায়নি")
    private fun bearer()=AloProjectAuthStore.load(this,slug)?.accessToken''',"storage bearer helper")
a=once(a,'AloProjectDataClient.listBuckets(c.projectUrl,c.anonKey)','AloProjectDataClient.listBuckets(c.projectUrl,c.anonKey,bearer())',"storage bucket bearer")
a=once(a,'AloProjectDataClient.listStorage(c.projectUrl,c.anonKey,bucket.text.toString())','AloProjectDataClient.listStorage(c.projectUrl,c.anonKey,bucket.text.toString(),bearer())',"storage list bearer")
a=once(a,'AloProjectDataClient.download(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString())','AloProjectDataClient.download(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString(),bearer())',"storage download bearer")
a=once(a,'AloProjectDataClient.deleteObject(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString())','AloProjectDataClient.deleteObject(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString(),bearer())',"storage delete bearer")
a=once(a,'AloProjectDataClient.upload(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString(),bytes,contentResolver.getType(uri)?: "application/octet-stream")',
'AloProjectDataClient.upload(c.projectUrl,c.anonKey,bucket.text.toString(),path.text.toString(),bytes,contentResolver.getType(uri)?: "application/octet-stream",bearer())',"storage upload bearer")
storage.write_text(a,encoding="utf-8")

src=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=src.read_text(encoding="utf-8")
s=once(s,'AloProjectDataClient.select(cfg.projectUrl,cfg.anonKey,t)','AloProjectDataClient.select(cfg.projectUrl,cfg.anonKey,t,bearerToken=AloProjectAuthStore.load(this,slug)?.accessToken)',"database select session")
s=once(s,'AloProjectDataClient.insert(cfg.projectUrl,cfg.anonKey,t,j)','AloProjectDataClient.insert(cfg.projectUrl,cfg.anonKey,t,j,bearerToken=AloProjectAuthStore.load(this,slug)?.accessToken)',"database insert session")
s=once(s,'AloProjectDataClient.update(cfg.projectUrl,cfg.anonKey,t,f,j)','AloProjectDataClient.update(cfg.projectUrl,cfg.anonKey,t,f,j,bearerToken=AloProjectAuthStore.load(this,slug)?.accessToken)',"database update session")
s=once(s,'AloProjectDataClient.delete(cfg.projectUrl,cfg.anonKey,t,f)','AloProjectDataClient.delete(cfg.projectUrl,cfg.anonKey,t,f,bearerToken=AloProjectAuthStore.load(this,slug)?.accessToken)',"database delete session")
s=once(s,'AlertDialog.Builder(this).setTitle("Supabase Project Console").setView(box)',
'''AlertDialog.Builder(this).setTitle("Supabase Project Console · "+(AloProjectAuthStore.load(this,slug)?.email?: "Signed out")).setView(box)''',"backend session status")
src.write_text(s,encoding="utf-8")
backend=Path("app/src/main/java/com/alo/app/AloProjectBackend.kt")
b=backend.read_text(encoding="utf-8")
b=once(b,'require(!anonKey.contains("service_role",true)){',
' require(!anonKey.contains("service_role",true)&&!anonKey.startsWith("sb_secret_",true)){',"secret key rejection")
backend.write_text(b,encoding="utf-8")

auth=Path("app/src/main/java/com/alo/app/AloProjectAuth.kt")
au=auth.read_text(encoding="utf-8")
au=once(au,'!key.contains("service_role",true)',
'!key.contains("service_role",true)&&!key.startsWith("sb_secret_",true)',"Auth secret key rejection")
au=once(au,'call(base,key,"/auth/v1/logout",null,accessToken)',
'call(base,key,"/auth/v1/logout",JSONObject(),accessToken)',"logout POST method")
auth.write_text(au,encoding="utf-8")

print("Build79 unified Database + Storage + Auth session integration applied")
