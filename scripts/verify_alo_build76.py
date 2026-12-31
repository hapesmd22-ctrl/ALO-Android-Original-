from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
b=Path("app/src/main/java/com/alo/app/AloProjectBackend.kt").read_text(encoding="utf-8")
d=Path("app/src/main/java/com/alo/app/AloProjectDataClient.kt").read_text(encoding="utf-8")
w=Path("app/src/main/java/com/alo/app/AloProjectWorkspace.kt").read_text(encoding="utf-8")
checks={
"versionCode 87":"versionCode = 87" in g,
"versionName 76":"76.0-Supabase-Database-Storage" in g,
"Build75 secure config preserved":"AndroidKeyStore" in b and "AES/GCM/NoPadding" in b,
"Build75 backend entry preserved":"showDevelopmentBackend(slug)" in s,
"Database console UI":"showProjectBackendConsole(slug)" in s,
"Database select":"fun select(" in d and "/rest/v1/" in d,
"Database insert":"fun insert(" in d and '"POST"' in d,
"Database update":"fun update(" in d and '"PATCH"' in d,
"Database delete":"fun delete(" in d and '"DELETE"' in d,
"Storage upload API":"fun upload(" in d and "/storage/v1/object/" in d,
"Storage download API":"fun download(" in d,
"Storage listing API":"fun listStorage(" in d,
"Public key only":"service_role" in d and "Only public anon/publishable key" in d,
"HTTPS only":'startsWith("https://",true)' in d,
"Bounded responses":"8*1024*1024" in d,
"Upload size limit":"10*1024*1024" in d,
"Safe table and object paths":"Invalid table name" in d and "Unsafe storage path" in d,
"Timeouts":"connectTimeout=15000" in d and "readTimeout=20000" in d,
"Build74 workspace preserved":"AloProjectWorkspace.create" in s and "canonicalFile" in w,
"Package identity":'applicationId = "com.alo.app"' in g,
}
bad=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build76 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad: raise SystemExit("Build76 verification failed: "+", ".join(bad))

# CI retry after correcting Build76 workflow APK identity assertions.
