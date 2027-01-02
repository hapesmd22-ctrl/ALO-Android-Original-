from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build106 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

# Build106 extends the existing voice/chat local-command router with read-only
# device diagnostics and user-mediated Android settings. It does not bypass OS consent.
main = once(
    main,
    '        val dialMatch = Regex("^(?:নম্বর )?([+0-9০-৯][+0-9০-৯ -]{5,}) (?:ডায়াল করো|কলের জন্য খোলো|ডায়ালার খোলো)$").find(raw)', 
    '''        if (text in setOf("ব্যাটারি", "ব্যাটারির অবস্থা", "চার্জ কত", "battery", "battery status")) {
            val battery = getSystemService(Context.BATTERY_SERVICE) as android.os.BatteryManager
            val level = battery.getIntProperty(android.os.BatteryManager.BATTERY_PROPERTY_CAPACITY)
            announce(if (level in 0..100) "ফোনের ব্যাটারি এখন $level শতাংশ।" else "ব্যাটারির তথ্য এই মুহূর্তে পাওয়া যাচ্ছে না।")
            return true
        }
        if (text in setOf("নেটওয়ার্ক অবস্থা", "ইন্টারনেট আছে কি", "ইন্টারনেট অবস্থা", "network status", "internet status")) {
            val connectivity = getSystemService(Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
            @Suppress("DEPRECATION")
            val active = connectivity.activeNetworkInfo
            val connected = active?.isConnected == true
            val kind = when (active?.type) {
                android.net.ConnectivityManager.TYPE_WIFI -> "Wi-Fi"
                android.net.ConnectivityManager.TYPE_MOBILE -> "মোবাইল ডেটা"
                else -> "নেটওয়ার্ক"
            }
            announce(if (connected) "$kind সংযোগ আছে। তবে ইন্টারনেট সাইটে প্রবেশ নিশ্চিত করতে ব্রাউজার পরীক্ষা করো।" else "এই মুহূর্তে সক্রিয় নেটওয়ার্ক সংযোগ দেখা যাচ্ছে না।")
            return true
        }
        if (text in setOf("লোকেশন সেটিংস", "লোকেশন চালু করো", "location settings")) {
            startActivity(Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            announce("Location সেটিংস খুলেছি। অবস্থান চালু বা বন্ধ করার সিদ্ধান্ত তুমি নাও।")
            return true
        }
        if (text in setOf("অ্যাপ অনুমতি", "অ্যাপ পারমিশন", "অনুমতি সেটিংস", "app permissions", "app settings")) {
            startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            announce("ALO-এর Android App Info খুলেছি। Permissions থেকে অনুমতি পর্যালোচনা বা পরিবর্তন করতে পারো।")
            return true
        }

        val dialMatch = Regex("^(?:নম্বর )?([+0-9০-৯][+0-9০-৯ -]{5,}) (?:ডায়াল করো|কলের জন্য খোলো|ডায়ালার খোলো)$").find(raw)''',
    "insert battery/network/location/app-permission commands"
)

if gradle.count("versionCode = 116") != 1 or gradle.count('versionName = "105.0-3D-Avatar-Depth-Upgrade"') != 1:
    raise SystemExit("Build106 version anchor mismatch; refusing unsafe version update")
gradle = gradle.replace("versionCode = 116", "versionCode = 117", 1)
gradle = gradle.replace(
    'versionName = "105.0-3D-Avatar-Depth-Upgrade"',
    'versionName = "106.0-Phone-Capabilities-Upgrade"',
    1
)
MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build106: permission-aware phone status and Android settings commands applied.")
