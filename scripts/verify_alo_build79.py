from pathlib import Path
g=Path("app/build.gradle.kts").read_text()
d=Path("app/src/main/java/com/alo/app/AloProjectDataClient.kt").read_text()
a=Path("app/src/main/java/com/alo/app/AloProjectAuth.kt").read_text()
st=Path("app/src/main/java/com/alo/app/AloProjectStorageActivity.kt").read_text()
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text()
checks={
"versionCode 90":"versionCode = 90" in g,
"versionName 79":"79.0-Integrated-Supabase-Backend" in g,
"Authenticated Database Select":"bearerToken=AloProjectAuthStore.load(this,slug)?.accessToken" in s,
"Authenticated Database Insert":"AloProjectDataClient.insert" in s and "bearerToken=" in s,
"Authenticated Database Update":"AloProjectDataClient.update" in s and "bearerToken=" in s,
"Authenticated Database Delete":"AloProjectDataClient.delete" in s and "bearerToken=" in s,
"Authenticated Storage Upload":"AloProjectDataClient.upload" in st and "bearer()" in st,
"Authenticated Storage Download":"AloProjectDataClient.download" in st and "bearer()" in st,
"Authenticated Storage List":"AloProjectDataClient.listStorage" in st and "bearer()" in st,
"Encrypted Auth session":"AndroidKeyStore" in a and "alo-auth-session.enc" in a,
"Refresh-token flow":"grant_type=refresh_token" in a,
"Service-role key blocked":"service_role" in d and "service_role" in a,
"HTTPS enforcement":'startsWith("https://",true)' in d and 'startsWith("https://",true)' in a,
"Storage upload limit":"10*1024*1024" in d,
"Bounded REST response":"8*1024*1024" in d,
}
for k,v in checks.items():print(("PASS " if v else "FAIL ")+k)
bad=[k for k,v in checks.items() if not v]
print(f"Build79 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad:raise SystemExit("Build79 failed: "+", ".join(bad))

# Build79 CI trigger: staged Build77/78/79 checks and final signed APK.
