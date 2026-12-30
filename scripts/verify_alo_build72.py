from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
"versionCode 83":"versionCode = 83" in g,
"versionName 72":"72.0-Voice-Triggered-Website-Builder" in g,
"dedicated website_build function declared":'"name":"website_build"' in s,
"structured title argument":'"title":{"type":"STRING"' in s,
"structured full brief argument":'"brief":{"type":"STRING"' in s,
"structured update slug argument":'"update_slug":{"type":"STRING"' in s,
"explicit user confirmation argument":'"user_confirmed":{"type":"BOOLEAN"' in s,
"tool handler implemented":'"website_build" -> {' in s,
"confirmation gate enforced":'!confirmed -> "Website build শুরু করা হয়নি' in s,
"short brief rejected":'brief.length < 80' in s,
"new website routes to real site:new handler":'[[site:new:$title|$brief]]' in s,
"updates route to real site:update handler":'[[site:update:$updateSlug|$brief]]' in s,
"command dispatched into MainActivity tag router":'h.post { onAction?.invoke(tag) }' in s,
"existing site tool calls generateWebsite":'"new" -> {' in s and 'generateWebsite(title, b, "")' in s,
"actual stream still required for success":'code chunk না এলে কাজ চলছে বলবে না' in s,
"Build71 live preview preserved":"liveWebsitePreviewDocument" in s and "websitePreviewStatusView" in s,
"Build70 stream provider preserved":"private fun streamWebsiteHtml(prompt: String" in s,
"Build cancellation preserved":"websiteBuildCancelled = true" in s,
"previous code rollback preserved":"htmlEditor?.setText(existing)" in s,
"project save after validation preserved":"saveWebsiteProject(title, siteSlug, html)" in s,
"publish approval preserved":"Publish (approval required)" in s,
}
failed=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
print(f"Build72 verifier: {len(checks)-len(failed)}/{len(checks)} passed")
if failed: raise SystemExit("Build72 verification failed: "+", ".join(failed))
