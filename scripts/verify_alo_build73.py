from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
"versionCode 84":"versionCode = 84" in g,
"versionName 73":"73.0-Website-AutoSave-Import-Backup" in g,
"Build72 dedicated website tool preserved":'"name":"website_build"' in s and '"website_build" -> {' in s,
"existing Website project list preserved":"সংরক্ষিত Websites" in s and "websiteProjects()" in s,
"existing project open preserved":"private fun activateWebsiteProject(slug: String)" in s,
"existing AI project update preserved":"promptWebsite(true)" in s and "generateWebsite(title, brief" in s,
"debounced autosave handler":"private fun queueWebsiteAutoSave(" in s and "ui.postDelayed(task, 900L)" in s,
"saved project auto-updates":"saveWebsiteProject(title, slug, html)" in s,
"new draft persists across app restart":'putString("websiteDraftHtml", html)' in s and 'p.getString("websiteDraftHtml", "")' in s,
"autosave waits during active AI build":"if (websiteBuildRunning)" in s and "final validation পর্যন্ত Auto Save অপেক্ষা করছে" in s,
"autosave status is visible":"websiteAutoSaveStatusView" in s and "Auto Saved" in s,
"ZIP import control visible":"ZIP Backup Import / Restore" in s,
"ZIP import uses document picker":"private fun openWebsiteZipImport()" in s and "startActivityForResult(intent, 90)" in s,
"ZIP parser implemented":"ZipInputStream(raw)" in s,
"ZIP entry count bounded":"entryCount > 40" in s,
"ZIP uncompressed data bounded":"totalBytes > 2_000_000" in s and "entryBytes > 1_600_000" in s,
"index.html required for restore":'if (html.isBlank()) throw Exception("ZIP-এ index.html পাওয়া যায়নি")' in s,
"project metadata manifest exported":'ZipEntry("alo-project.json")' in s and "alo-website-project" in s,
"legacy index.html ZIP remains importable":'entry.name == "index.html"' in s,
"existing project replacement requires confirmation":'আগের Project আছে' in s and 'setPositiveButton("Replace")' in s,
"restore saves project through existing storage":"saveWebsiteProject(finalTitle, finalSlug, html)" in s,
"ZIP import activity result wired":"requestCode == 90" in s and "importWebsiteZip(uri)" in s,
"Live Voice backup and import commands":'"backup" -> { show("studio"); saveWebsiteZip()' in s and '"import" -> { show("studio"); openWebsiteZipImport()' in s,
"Build72 live preview preserved":"liveWebsitePreviewDocument" in s and "websitePreviewStatusView" in s,
"Build72 streaming provider preserved":"private fun streamWebsiteHtml(prompt: String" in s,
"Build cancellation and rollback preserved":"websiteBuildCancelled = true" in s and "htmlEditor?.setText(existing)" in s,
"publish still requires explicit confirmation":"confirmPublishActiveWebsite()" in s and "Publish (approval required)" in s,
}
failed=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build73 verifier: {len(checks)-len(failed)}/{len(checks)} passed")
if failed: raise SystemExit("Build73 verification failed: "+", ".join(failed))
# Build73 CI trigger: run only after both patch and verifier files are present.
