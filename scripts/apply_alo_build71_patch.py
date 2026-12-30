from pathlib import Path
src=Path('app/src/main/java/com/alo/app/AloV6.kt'); gradle=Path('app/build.gradle.kts')
s=src.read_text(encoding='utf-8'); g=gradle.read_text(encoding='utf-8')
def once(t,o,n,label):
 c=t.count(o)
 if c!=1: raise SystemExit(f'Build71 {label}: expected one anchor, found {c}')
 return t.replace(o,n,1)
g=once(g,'versionCode = 81','versionCode = 82','versionCode')
g=once(g,'versionName = "70.0-Live-Code-Streaming-Studio"','versionName = "71.0-True-Live-Website-Preview"','versionName')
s=once(s,'    private var websiteBuildCountView: TextView? = null\n','    private var websiteBuildCountView: TextView? = null\n    private var websitePreviewStatusView: TextView? = null\n','preview status field')
old='''            settings.allowFileAccess = false
            settings.allowContentAccess = false
            val html = editor.text?.toString().orEmpty()
            if (html.isNotBlank()) loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
            minimumHeight = dp(260)
        }
        htmlPreview = preview
'''
new='''            settings.allowFileAccess = false
            settings.allowContentAccess = false
            webViewClient = object : WebViewClient() {
                override fun onPageFinished(view: WebView?, url: String?) {
                    websitePreviewStatusView?.text = if (websiteBuildRunning)
                        "● Live Preview · সর্বশেষ code render হয়েছে; stream চলমান"
                    else "✓ Preview render সম্পন্ন · Local only"
                }
            }
            val html = editor.text?.toString().orEmpty()
            if (html.isNotBlank()) {
                loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
            } else {
                loadDataWithBaseURL("https://alo.local/", "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head><body style='font:16px sans-serif;background:#fff;color:#444;display:grid;place-items:center;min-height:90vh;text-align:center;padding:24px;box-sizing:border-box'><main><h2>Live Preview প্রস্তুত</h2><p>Website build শুরু হলে code আসার সঙ্গে সঙ্গে এখানে page দেখা যাবে।</p></main></body></html>", "text/html", "UTF-8", null)
            }
            minimumHeight = dp(260)
        }
        htmlPreview = preview
        websitePreviewStatusView = tv("Preview প্রস্তুত · build শুরু হলে live render হবে", 11f, 0xFF34D399.toInt(), true)
'''
s=once(s,old,new,'WebView client and empty preview state')
old='''        panel.addView(tv("Live Preview · Local only (এখনো Public নয়)", 14f, TX, true).apply { setPadding(0, dp(8), 0, dp(3)) })
        panel.addView(preview, LinearLayout.LayoutParams(-1, dp(300)).apply { topMargin = dp(4); bottomMargin = dp(8) })
'''
new='''        panel.addView(tv("Live Preview · Local only (এখনো Public নয়)", 14f, TX, true).apply { setPadding(0, dp(8), 0, dp(3)) })
        panel.addView(websitePreviewStatusView!!)
        panel.addView(preview, LinearLayout.LayoutParams(-1, dp(300)).apply { topMargin = dp(4); bottomMargin = dp(8) })
'''
s=once(s,old,new,'preview status placement')
helper='''    // Temporary closing tags are added only to preview snapshots, never the saved stream.
    private fun liveWebsitePreviewDocument(raw: String): String {
        var html = cleanStreamedHtml(raw)
        if (html.isBlank()) return ""
        if (!Regex("(?i)<html\\\\\\\\b").containsMatchIn(html))
            html = "<!doctype html><html><head><meta name=\\\\\\"viewport\\\\\\" content=\\\\\\"width=device-width,initial-scale=1\\\\\\"></head><body>" + html
        if (!Regex("(?i)<body\\\\\\\\b[^>]*>").containsMatchIn(html)) return ""
        if (!Regex("(?i)</head\\\\\\\\s*>").containsMatchIn(html)) {
            val bodyTag = Regex("(?i)<body\\\\\\\\b[^>]*>").find(html)
            if (bodyTag != null) html = html.substring(0, bodyTag.range.first) + "</head>" + html.substring(bodyTag.range.first)
        }
        if (!Regex("(?i)</body\\\\\\\\s*>").containsMatchIn(html)) html += "</body>"
        if (!Regex("(?i)</html\\\\\\\\s*>").containsMatchIn(html)) html += "</html>"
        return html
    }

'''
s=once(s,'    private fun updateWebsiteBuildUi(sequence: Int, status: String, count: Int, active: Boolean) {',helper+'    private fun updateWebsiteBuildUi(sequence: Int, status: String, count: Int, active: Boolean) {','partial preview document helper')
old='''        p.edit().putString("websiteBuildState", "running").putString("websiteBuildTitle", title).putString("websiteBuildSlug", siteSlug).putLong("websiteBuildStartedAt", System.currentTimeMillis()).apply()
        show("studio")
'''
new='''        p.edit().putString("websiteBuildState", "running").putString("websiteBuildTitle", title).putString("websiteBuildSlug", siteSlug)
            .putString("activeWebsiteTitle", title).putString("activeWebsiteSlug", siteSlug)
            .putLong("websiteBuildStartedAt", System.currentTimeMillis()).apply()
        activeWebsiteSlug = siteSlug
        show("studio")
'''
s=once(s,old,new,'active project state before Studio rebuild')
old='''        websiteBuildProgress?.visibility = View.VISIBLE
        htmlEditor?.setText("")
        toast("Website Studio খুলেছি · Live code stream শুরু হচ্ছে")
        thread {
            val streamed = StringBuilder()
            try {
'''
new='''        websiteBuildProgress?.visibility = View.VISIBLE
        websitePreviewStatusView?.text = "● Provider connection হচ্ছে · code এলেই preview render হবে"
        htmlEditor?.setText("")
        htmlPreview?.loadDataWithBaseURL("https://alo.local/", "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head><body style='font:16px sans-serif;background:#fff;color:#444;display:grid;place-items:center;min-height:90vh;text-align:center;padding:24px;box-sizing:border-box'><main><h2>Code stream অপেক্ষায়</h2><p>প্রথম HTML body আসার সঙ্গে সঙ্গে live preview দেখানো হবে।</p></main></body></html>", "text/html", "UTF-8", null)
        toast("Website Studio খুলেছি · Live code stream শুরু হচ্ছে")
        thread {
            val streamed = StringBuilder()
            var lastPreviewRefreshAt = 0L
            try {
'''
s=once(s,old,new,'stream start preview placeholder')
old='''                val raw = streamWebsiteHtml(prompt) { chunk ->
                    streamed.append(chunk)
                    val count = streamed.length
                    val partialSnapshot = streamed.toString()
                    ui.post {
                        if (sequence == websiteBuildSequence && websiteBuildRunning) {
                            htmlEditor?.append(chunk)
                            updateWebsiteBuildUi(sequence, "● Live code stream · লেখা আসছে", count, true)
                            val partial = partialSnapshot
                            if (partial.contains("<html", true) && partial.contains("</body>", true))
                                htmlPreview?.loadDataWithBaseURL("https://alo.local/", cleanStreamedHtml(partial), "text/html", "UTF-8", null)
                        }
                    }
                }
'''
new='''                val raw = streamWebsiteHtml(prompt) { chunk ->
                    streamed.append(chunk)
                    val count = streamed.length
                    val partialSnapshot = streamed.toString()
                    ui.post {
                        if (sequence == websiteBuildSequence && websiteBuildRunning) {
                            htmlEditor?.append(chunk)
                            updateWebsiteBuildUi(sequence, "● Live code stream · লেখা আসছে", count, true)
                        }
                    }
                    val now = System.currentTimeMillis()
                    if (now - lastPreviewRefreshAt >= 700L) {
                        val previewSnapshot = liveWebsitePreviewDocument(partialSnapshot)
                        if (previewSnapshot.isNotBlank()) {
                            lastPreviewRefreshAt = now
                            ui.post {
                                if (sequence == websiteBuildSequence && websiteBuildRunning) {
                                    htmlPreview?.loadDataWithBaseURL("https://alo.local/", previewSnapshot, "text/html", "UTF-8", null)
                                    websitePreviewStatusView?.text = "● Live Preview · \${count} characters থেকে render হচ্ছে"
                                }
                            }
                        }
                    }
                }
'''
s=once(s,old,new,'throttled live preview during stream')
s=once(s,'                    htmlPreview?.loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)\n                    websiteBuildRunning = false',
'                    htmlPreview?.loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)\n                    websitePreviewStatusView?.text = "✓ Final HTML render হয়েছে · Local preview"\n                    websiteBuildRunning = false','final preview status')
s=once(s,'                    if (existing.isNotBlank()) htmlPreview?.loadDataWithBaseURL("https://alo.local/", existing, "text/html", "UTF-8", null)\n                    updateWebsiteBuildUi(sequence, "✕ Build ব্যর্থ · আগের code ফিরিয়ে আনা হয়েছে", streamed.length, false)',
'                    if (existing.isNotBlank()) htmlPreview?.loadDataWithBaseURL("https://alo.local/", existing, "text/html", "UTF-8", null)\n                    websitePreviewStatusView?.text = if (existing.isNotBlank()) "⚠ Build ব্যর্থ · আগের preview ফিরিয়ে আনা হয়েছে" else "⚠ Preview তৈরি হয়নি · build error দেখো"\n                    updateWebsiteBuildUi(sequence, "✕ Build ব্যর্থ · আগের code ফিরিয়ে আনা হয়েছে", streamed.length, false)','failure preview status')
src.write_text(s,encoding='utf-8'); gradle.write_text(g,encoding='utf-8')
print('Build71 live preview patch applied')
