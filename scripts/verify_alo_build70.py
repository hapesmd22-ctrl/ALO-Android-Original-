from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "versionCode 80":"versionCode = 81" in g,
 "versionName 69":"70.0-Live-Code-Streaming-Studio" in g,
 "strict user-initiated speech policy":"USER-INITIATED SPEECH ONLY (STRICT)" in s,
 "passive frames are silent":"Live Screen Share frames are silent visual context only" in s,
 "automatic Live greeting disabled":"if (run && ready) { /* wait silently for the user's first request */ }" in s,
 "screen-share spoken announcement disabled":"screenShareAnnouncementPending = false" in s,
 "automatic screen-task narration disabled":"if (false && (firstTaskReadReady || stableTaskChangeReady)" in s,
 "automatic idle check-in disabled":"val sent = false // user-initiated speech only; no idle check-in" in s,
 "live camera stream preserved":"sendCameraStreamFrame(encoded)" in s,
 "camera pause/resume preserved":"userPaused" in s and "লাইভ স্ট্রিম বিরতি / আবার চালু" in s,
 "Bengali OCR preserved":"sendCameraOcrText" in s and "prepareBengaliOcr" in s,
 "Build68 Leda renderer preserved":"private fun drawVoiceFaceBubble(" in s,
 "Build68 expressive mouth preserved":"val articulation" in s and "val vowelShape" in s,
 "three avatar styles preserved":"Voice Face · Leda" in s and "Living Cosmic Bubble · Aurora" in s and "Living Cosmic Bubble · Rose Nebula" in s,
 "Website Studio UI present":"private fun websiteStudioPanel(): View" in s,
 "Website editor connected":"htmlEditor = editor" in s,
 "Website live preview connected":"htmlPreview = preview" in s and "loadDataWithBaseURL(\"https://alo.local/\"" in s,
 "saved website project list":"websiteProjects()" in s and "সংরক্ষিত Websites" in s,
 "project open and preview control":"Open / Preview" in s,
 "project AI update control":"Edit / Update with AI" in s,
 "project ZIP export/share control":"Export / Share ZIP" in s,
 "publish requires explicit confirmation":"confirmPublishActiveWebsite()" in s and "Publish নিশ্চিত করো" in s,
 "voice briefing and real stream tool gate":"brief পরিষ্কার করো" in s and "provider-backed live code stream" in s and "বাস্তব code stream না এলে" in s,
 "existing ZIP import preserved":"private fun openProjectZip()" in s,
 "existing folder import preserved":"private fun openProjectFolder()" in s,
 "existing project scan preserved":"private fun inspectProject(" in s,
 "existing GitHub Pages publish preserved":"private fun publishImportedWebsite(" in s,
 "real SSE stream function":"private fun streamWebsiteHtml(prompt: String" in s and "streamGenerateContent?alt=sse" in s and '"stream", true' in s,
 "live streamed code appended to editor":"htmlEditor?.append(chunk)" in s,
 "live character counter":"websiteBuildCountView?.text" in s and "characters received" in s,
 "visible build progress":"websiteBuildProgress" in s and "progressBarStyleHorizontal" in s,
 "user can cancel active build":"websiteBuildCancelled = true" in s,
 "build state persisted":"websiteBuildState" in s and '"running"' in s and '"completed"' in s,
 "save only after valid complete HTML":"if (!html.contains(\"<html\", true)" in s and "saveWebsiteProject(title, siteSlug, html)" in s,
 "failed build restores existing source":"htmlEditor?.setText(existing)" in s,
 "no success claim without streamed code":"AI streaming থেকে কোনো code chunk আসেনি" in s,
 "voice claims require actual tool start":"provider-backed live code stream" in s and "বাস্তব code stream না এলে" in s,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
failed=[k for k,v in checks.items() if not v]
print(f"Build70 verifier: {len(checks)-len(failed)}/{len(checks)} PASS")
if failed: raise SystemExit(1)
