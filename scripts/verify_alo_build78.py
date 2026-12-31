from pathlib import Path
g=Path("app/build.gradle.kts").read_text()
a=Path("app/src/main/java/com/alo/app/AloProjectAuth.kt").read_text()
ui=Path("app/src/main/java/com/alo/app/AloProjectAuthActivity.kt").read_text()
m=Path("app/src/main/AndroidManifest.xml").read_text()
st=Path("app/src/main/java/com/alo/app/AloProjectStorageActivity.kt").read_text()
checks={
"versionCode 89":"versionCode = 89" in g,
"versionName 78":"78.0-Supabase-Auth-Sessions" in g,
"Signup endpoint":"/auth/v1/signup" in a,
"Password login endpoint":"grant_type=password" in a,
"Refresh token endpoint":"grant_type=refresh_token" in a,
"Logout endpoint":"/auth/v1/logout" in a,
"Encrypted session storage":"AndroidKeyStore" in a and "AES/GCM/NoPadding" in a,
"Session persisted":"alo-auth-session.enc" in a,
"Session refresh UI":"Refresh session" in ui,
"Logout UI":"Logout" in ui,
"Password not persisted":"password.text.clear()" in ui,
"Auth activity declared":".AloProjectAuthActivity" in m,
"Auth accessible from Storage UI":"Auth & Session" in st,
"HTTPS and public key enforcement":'base.startsWith("https://",true)' in a and "service_role" in a,
"Bounded Auth response":"take(32768)" in a,
}
for k,v in checks.items():print(("PASS " if v else "FAIL ")+k)
bad=[k for k,v in checks.items() if not v]
print(f"Build78 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad:raise SystemExit("Build78 failed: "+", ".join(bad))
