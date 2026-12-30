from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
"versionCode 84":"versionCode = 84" in g,
"versionName 73":"73.0-Website-Project-Management" in g,
"Build72 dedicated Live Voice website tool preserved":'"name":"website_build"' in s and '"website_build" -> {' in s,
"Build72 explicit confirmation gate preserved":'!confirmed -> "Website build শুরু করা হয়নি' in s,
"Build71 live preview preserved":"liveWebsitePreviewDocument" in s and "websitePreviewStatusView" in s,
"Build70 provider-backed website stream preserved":"private fun streamWebsiteHtml(prompt: String" in s,
"existing project persistence retained":'putString("websiteProjects", bounded.toString())' in s and "private fun websiteProjects(): JSONArray" in s,
"project creation timestamp stored":'put("createdAt", item.optLong("createdAt", now))' in s,
"project update timestamp stored":'put("updatedAt", now)' in s,
"project size metadata stored":'put("sizeBytes", html.toByteArray(Charsets.UTF_8).size)' in s,
"automatic versioned ZIP backup before overwrite":"backupWebsiteProject(slug, item.optString" in s,
"backup retention bounded to eight versions":"?.sortedByDescending { it.lastModified() }?.drop(8)?.forEach { it.delete() }" in s,
"backup restore UI available":"private fun showWebsiteBackups(slug: String)" in s and '"Backup Restore · "' in s,
"restore reuses validated project save":"saveWebsiteProject(title, slug, restored)" in s,
"project deletion requires confirmation":"private fun confirmDeleteWebsiteProject(slug: String, title: String)" in s and '.setPositiveButton("Delete")' in s,
"all projects ZIP export available":"private fun exportAllWebsiteProjectsZip()" in s and '"projects-manifest.json"' in s,
"export all button visible":'সব Website-এর Full Backup Export' in s,
"per-project backup restore action visible":'Backup / Restore Previous Version' in s,
"per-project delete action visible":'🗑 Delete Project' in s,
"project save date displayed":"সর্বশেষ Save: " in s,
"existing single-project ZIP export preserved":"private fun saveWebsiteZip()" in s,
"publish remains separately approval-gated":"confirmPublishActiveWebsite()" in s and '"Publish (approval required)"' in s,
"project limit remains bounded to 30":'val start = maxOf(0, next.length() - 30)' in s,
"persistent package identity preserved":'applicationId = "com.alo.app"' in g,
}
failed=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build73 verifier: {len(checks)-len(failed)}/{len(checks)} passed")
if failed: raise SystemExit("Build73 verification failed: "+", ".join(failed))
