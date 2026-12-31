from pathlib import Path
g=Path("app/build.gradle.kts").read_text()
d=Path("app/src/main/java/com/alo/app/AloProjectDataClient.kt").read_text()
a=Path("app/src/main/java/com/alo/app/AloProjectStorageActivity.kt").read_text()
m=Path("app/src/main/AndroidManifest.xml").read_text()
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text()
checks={
"versionCode 88":"versionCode = 88" in g,
"versionName 77":"77.0-Supabase-Storage-Management" in g,
"Bucket list API":"fun listBuckets(" in d,
"Object listing API":"fun listStorage(" in d,
"Object upload API":"fun upload(" in d,
"Object download API":"fun download(" in d,
"Object delete API":"fun deleteObject(" in d,
"Local document picker":"ACTION_OPEN_DOCUMENT" in a,
"User-selected download destination":"ACTION_CREATE_DOCUMENT" in a,
"10 MB upload cap":"10*1024*1024" in a,
"Delete confirmation":"ফাইল মুছবে?" in a,
"Storage activity declared":".AloProjectStorageActivity" in m,
"Storage Manager entry":"AloProjectStorageActivity::class.java" in s,
"HTTPS-only client":'startsWith("https://",true)' in d,
"Public key only":"service_role" in d,
}
for k,v in checks.items():print(("PASS " if v else "FAIL ")+k)
bad=[k for k,v in checks.items() if not v]
print(f"Build77 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad:raise SystemExit("Build77 failed: "+", ".join(bad))
