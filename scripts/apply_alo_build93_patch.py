from pathlib import Path

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build93 {label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)

entry_path = Path("app/src/main/java/com/alo/app/EntryActivity.kt")
gradle_path = Path("app/build.gradle.kts")
entry = entry_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

# Bound each Supabase request so startup cannot remain on the spinner for multiple long socket timeouts.
if entry.count("c.connectTimeout = 12000; c.readTimeout = 15000") != 2:
    raise SystemExit("Build93 expected exactly two long Supabase timeout declarations")
entry = entry.replace("c.connectTimeout = 12000; c.readTimeout = 15000",
                      "c.connectTimeout = 4000; c.readTimeout = 6000")

# Match both the one permitted email and the permanent Auth UID.
entry = once(entry, 'val isFixedAdmin = authEmail.equals("mdhapes60@gmail.com", ignoreCase = true)',
             'val isFixedAdmin = authEmail.equals("mdhapes60@gmail.com", ignoreCase = true) &&\n            userId == "9073839e-db71-4c6f-8242-c7cfb96dde35"', "fixed Admin Auth UID")

# A temporary network outage must not erase the user's saved session or trap the app on a spinner.
old = '''            ui.post { if (refreshed) enterApp() else { clearSession(); showLogin() } }'''
new = '''            ui.post {
                if (refreshed) enterApp()
                else showLogin("সেশন যাচাই করা যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার লগইন করো। তোমার সংরক্ষিত সেশন মুছে ফেলা হয়নি।")
            }'''
entry = once(entry, old, new, "network-safe startup failure handling")

gradle = once(gradle, "versionCode = 103", "versionCode = 104", "versionCode")
gradle = once(gradle, 'versionName = "92.0-Admin-Security-Auth-Guard"',
              'versionName = "93.0-Startup-Admin-Guard-Fix"', "versionName")

pipeline_path = Path("app/src/main/java/com/alo/app/AloBuildPipeline.kt")
if pipeline_path.exists():
    p = pipeline_path.read_text(encoding="utf-8")
    p = once(p, 'BRANCH="alo-build-92-auth-admin-email-alert"',
             'BRANCH="alo-build-92-auth-admin-email-alert"', "Build Studio branch remains source branch")
    p = once(p, "ALO-Build92-Admin-Security-Auth-Guard-APK",
             "ALO-Build93-Startup-Admin-Guard-Fix-APK", "Build Studio artifact")
    pipeline_path.write_text(p, encoding="utf-8")

activity_path = Path("app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt")
if activity_path.exists():
    a = activity_path.read_text(encoding="utf-8")
    replacements = [
        ('DISPLAY_NAME,"ALO-Build92-Admin-Security-Auth-Guard.apk"',
         'DISPLAY_NAME,"ALO-Build93-Startup-Admin-Guard-Fix.apk"'),
        ("Build92 APK Download সম্পন্ন", "Build93 APK Download সম্পন্ন"),
        ("versionCode==103L", "versionCode==104L"),
        ("92.0-Admin-Security-Auth-Guard", "93.0-Startup-Admin-Guard-Fix"),
        ("alo-build92-verify.apk", "alo-build93-verify.apk"),
    ]
    for old, new in replacements:
        a = once(a, old, new, "Build Studio metadata " + old)
    activity_path.write_text(a, encoding="utf-8")

entry_path.write_text(entry, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("Build93 startup timeouts bounded; network failure preserves session; Build92 Admin identity guard retained.")
