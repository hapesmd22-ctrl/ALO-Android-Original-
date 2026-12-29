from pathlib import Path
root=Path("app/src/main/java/com/alo/app")
main=(root/"AloV6.kt").read_text(encoding="utf-8")
core=(root/"AloIntelligenceCore.kt").read_text(encoding="utf-8")
gradle=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
"Live tab alias":"\"live\" to \"live\"" in core and "\"লাইভ\" to \"live\"" in core,
"Live destination mapping":"\"live\" -> liveConversationView()" in main,
"Additive ARCHER theme":"43 · ARCHER Neon Glass" in main and "42 · Midnight Purple Luxe" in main,
"One-time theme migration":"build41_neon_theme_applied" in main,
"Orb and live status UI":"heroOrb()" in main and "ALO LIVE INTELLIGENCE" in main,
"Recent conversation display":"RECENT CONVERSATION" in main and "chat.takeLast(6)" in main,
"Live start and stop":"toggleLive()" in main and "Live Conversation বন্ধ করো" in main,
"Pause and reconnect":"livePaused = !livePaused" in main and "Voice Reconnect" in main,
"Screen share action":"shareScreen()" in main,
"Existing screens retained":"\"chat\" -> chatView()" in main and "\"settings\" -> settingsView()" in main and "\"history\" -> historyView()" in main,
"Package identity":"applicationId = \"com.alo.app\"" in gradle,
"Build 41 metadata":"versionCode = 52" in gradle and "41.0-Neon-Live-Agent-Experience" in gradle,
"Build 40 intelligence retained":"AloVoiceCandidateSelector.select" in main and "AloHybridMemory.read(this, p)" in main
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
failed=[name for name,ok in checks.items() if not ok]
if failed: raise SystemExit("Build 41 verification failed: "+", ".join(failed))
print("Build 41 verification passed: "+str(len(checks))+" checks")
