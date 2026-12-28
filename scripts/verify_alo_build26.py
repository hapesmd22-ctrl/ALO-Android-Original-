#!/usr/bin/env python3
from pathlib import Path
main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
tasks = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt").read_text(encoding="utf-8")
checks = {
    "Build 25 navigation destinations preserved": all(x in main for x in ['item("🏠","হোম","home")','item("💬","চ্যাট","chat")','item("◉","লাইভ","live",true)','item("🕘","হিস্ট্রি","history")','item("⚙️","সেটিংস","settings")']),
    "Build 25 original routes preserved": all(x in main for x in ['"auth" -> authView()','"chat" -> chatView()','"live" -> liveConversationView()','"premium" -> premiumSettingsView()','"history" -> historyView()','"settings" -> settingsView()','"voices" -> voiceStudioView()','"permissions" -> permissionHubView()','"studio" -> studioView()','"videos" -> videoGalleryView()','"office" -> liveOfficeView()']),
    "Build 26 health/task/privacy routes": all(x in main for x in ['"health" -> systemHealthView()','"tasks" -> taskCenterView()','"privacy" -> privacyCenterView()']),
    "System Health checks network capability": 'ConnectivityManager' in main and 'NET_CAPABILITY_INTERNET' in main,
    "System Health checks provider configuration honestly": 'AI Provider Setup' in main and 'key থাকা মানেই API সংযোগ সফল নয়' in main,
    "System Health checks microphone and accessibility": 'RECORD_AUDIO' in main and 'ENABLED_ACCESSIBILITY_SERVICES' in main,
    "System Health reports real task and memory data": 'AloAgentTasks.current()' in main and 'Runtime.getRuntime()' in main,
    "Live Conversation has pause/resume and reconnect controls": 'livePaused' in main and 'Voice Pause / Resume' in main and 'Voice Reconnect' in main,
    "Task Center uses persistent real task ledger": 'AloAgentTasks.history()' in main and 'AloAgentTasks.finish(task.id, "cancelled"' in main,
    "Task Center does not claim automatic retry": 'নতুন করে চালাতে হলে Live Voice-এ নির্দেশ দাও' in main,
    "Privacy Center supports review and edit": 'MEMORY & PRIVACY CENTER' in main and 'স্মৃতি সম্পাদনা' in main,
    "Privacy Center supports individual deletion": 'current.remove(value)' in main,
    "Privacy Center confirms full memory deletion": 'শুধু ALO-এর সংরক্ষিত স্মৃতি মুছবে' in main,
    "Privacy Center links to Android app settings and permission center": 'Settings.ACTION_APPLICATION_DETAILS_SETTINGS' in main and 'show("permissions")' in main,
    "AI task intelligence guidance appended": 'Build 26 task intelligence' in main and 'সর্বোচ্চ আটটি বাস্তবসম্মত ধাপে পরিকল্পনা করো' in main,
    "Original task lifecycle implementation preserved": all(x in tasks for x in ['fun begin(', 'fun update(', 'fun finish(', 'fun isCurrentRunning(', 'fun history()']),
    "Original task cancellation terminal states preserved": '"cancelled"' in tasks and 'TERMINAL_STATES' in tasks,
    "No preference or chat reset added": 'p.edit().clear()' not in main and 'chat.clear()' not in main[main.find('private fun systemHealthView'):main.find('private fun chooseAloTheme')],
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + "  " + name)
if failed:
    raise SystemExit(f"Build 26 regression verification failed: {len(failed)} checks")
print(f"Build 26 regression verification passed: {len(checks)} checks")
