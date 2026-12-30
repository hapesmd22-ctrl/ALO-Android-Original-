from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
b=Path("app/src/main/java/com/alo/app/AloProjectBackend.kt").read_text(encoding="utf-8")
w=Path("app/src/main/java/com/alo/app/AloProjectWorkspace.kt").read_text(encoding="utf-8")
checks={
"versionCode 86":"versionCode = 86" in g,
"versionName 75":"75.0-Secure-Backend-Foundation" in g,
"Build74 workspace preserved":"showDevelopmentWorkspace()" in s and "AloProjectWorkspace.create" in s,
"Website stream preserved":"streamWebsiteHtml(prompt: String" in s,
"Live Voice build preserved":'"name":"website_build"' in s,
"Build73 backups preserved":"showWebsiteBackups" in s and "exportAllWebsiteProjectsZip" in s,
"Backend UI":"showDevelopmentBackend(slug)" in s,
"HTTPS validation":'u.protocol=="https"' in b,
"No service role key":"Service-role key ব্যবহার করা যাবে না" in b,
"Android Keystore AES-GCM":"AndroidKeyStore" in b and "AES/GCM/NoPadding" in b,
"Encrypted project config":'".alo-backend.enc"' in b,
"Supabase REST check":'"/rest/v1/"' in b and 'setRequestProperty("apikey"' in b,
"Network timeouts":"connectTimeout=10000" in b and "readTimeout=10000" in b,
"Path traversal protections":'it==".."' in w and "canonicalFile" in w,
"Atomic file writes":"tmp.renameTo(f)" in w,
"Package identity":'applicationId = "com.alo.app"' in g,
}
bad=[k for k,v in checks.items() if not v]
for k,v in checks.items():print(("PASS " if v else "FAIL ")+k)
print(f"Build75 verifier: {len(checks)-len(bad)}/{len(checks)} passed")
if bad:raise SystemExit("Build75 verification failed: "+", ".join(bad))
