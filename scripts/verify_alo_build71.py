from pathlib import Path
s=Path('app/src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8')
g=Path('app/build.gradle.kts').read_text(encoding='utf-8')
checks={
'versionCode 82':'versionCode = 82' in g,
'versionName 71':'71.0-True-Live-Website-Preview' in g,
'Build70 streaming preserved':'private fun streamWebsiteHtml(' in s and 'onChunk(text)' in s,
'live preview status field':'websitePreviewStatusView' in s,
'WebView load completion status':'override fun onPageFinished' in s,
'non-empty preview placeholder':'Live Preview প্রস্তুত' in s,
'preview placeholder while stream connects':'Code stream অপেক্ষায়' in s,
'partial document preview helper':'private fun liveWebsitePreviewDocument(raw: String)' in s,
'partial preview closes body for render':'html += "</body>"' in s,
'preview refresh throttled during streaming':'lastPreviewRefreshAt >= 700L' in s,
'preview no longer waits for streamed closing body':'partial.contains("</body>", true)' not in s,
'preview renders as soon as body is usable':'val previewSnapshot = liveWebsitePreviewDocument(partialSnapshot)' in s,
'new project selected before Studio rebuild':'putString("activeWebsiteTitle", title).putString("activeWebsiteSlug", siteSlug)' in s,
'final preview status':'Final HTML render হয়েছে' in s,
'failure preview status':'আগের preview ফিরিয়ে আনা হয়েছে' in s,
'stream cancellation preserved':'websiteBuildCancelled' in s,
'previous code restoration preserved':'htmlEditor?.setText(existing)' in s,
'project save after validation preserved':'saveWebsiteProject(title, siteSlug, html)' in s,
'publish approval preserved':'Publish (approval required)' in s,
'live stream character count preserved':'characters received' in s,
}
failed=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(('PASS ' if v else 'FAIL ')+k)
print(f'Build71 verifier: {len(checks)-len(failed)}/{len(checks)} passed')
if failed: raise SystemExit('Build71 verification failed: '+', '.join(failed))
