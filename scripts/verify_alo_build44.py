from pathlib import Path
m=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "YouTube results are verified separately from query entry":"youtubeResultsVisible(q)" in m and "visibleTextCount >= 5" in m,
 "YouTube search uses installed app":"getLaunchIntentForPackage(\"com.google.android.youtube\")" in m,
 "YouTube search waits for results":"resultDeadline" in m and "youtubeResultsVisible(q)" in m,
 "YouTube playback has a dedicated command":"fun playYouTubeResult(title: String)" in m and '"ytplay" ->' in m,
 "YouTube playback requires user-selected title":"দৃশ্যমান সঠিক শিরোনাম" in m,
 "WhatsApp UI is package scoped":"fun whatsappRoots()" in m and 'pkg == \"com.whatsapp\"' in m,
 "WhatsApp composer has dedicated text entry":"fun typeWhatsAppComposer(message: String)" in m,
 "WhatsApp composer text is verified":"whatsAppComposerText()?.trim() == message.trim()" in m,
 "WhatsApp Send button is app scoped":"fun clickWhatsAppSendButton()" in m,
 "WhatsApp sends through one central path":"private fun sendWhatsAppAfterApproval(number: String, message: String)" in m,
 "Number-based WhatsApp tag uses central path":"sendWhatsAppAfterApproval(n, b)" in m,
 "Owner WhatsApp uses central path":"sendWhatsAppAfterApproval(\"8801339748934\", message)" in m,
 "Agent Send uses WhatsApp-specific control":"AloAccess.clickWhatsAppSendButton() else AloAccess.clickSendButton()" in m,
 "No duplicate Send retry after uncertain outcome":"ডুপ্লিকেট এড়াতে আর চাপ দিচ্ছি না" in m,
 "Build42 upload handoff retained":"beginYouTubeUpload()" in m and "continueYouTubeUpload(uri)" in m,
 "Creator Agent retained":"runCreatorAgent()" in m,
 "Accessibility service retained":"class AloAccess : AccessibilityService()" in m,
 "Package identity retained":'applicationId = "com.alo.app"' in g,
 "Build44 version metadata":"versionCode = 55" in g and 'versionName = "44.0-Verified-YouTube-WhatsApp"' in g,
 "No destructive preference reset":"p.edit().clear()" not in m
}
for name,ok in checks.items():
 print(("PASS " if ok else "FAIL ")+name)
failed=[name for name,ok in checks.items() if not ok]
if failed: raise SystemExit("Build44 verification failed: "+", ".join(failed))
print("Build44 verification passed: "+str(len(checks))+" checks")

# Re-run Build44 after restoring the Build43 prerequisite stage.
