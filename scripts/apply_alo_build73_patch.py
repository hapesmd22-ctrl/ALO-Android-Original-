from pathlib import Path
src=Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle=Path("app/build.gradle.kts")
s=src.read_text(encoding="utf-8"); g=gradle.read_text(encoding="utf-8")
def once(t,o,n,label):
    c=t.count(o)
    if c!=1: raise SystemExit(f"Build73 {label}: expected one anchor, found {c}")
    return t.replace(o,n,1)
g=once(g,"versionCode = 83","versionCode = 84","versionCode")
g=once(g,'versionName = "72.0-Voice-Triggered-Website-Builder"','versionName = "73.0-Website-AutoSave-Import-Backup"',"versionName")
s=once(s,"import android.text.InputType\n","import android.text.InputType\nimport android.text.TextWatcher\nimport android.text.Editable\n","text watcher imports")
s=once(s,"import java.util.zip.ZipOutputStream\n","import java.util.zip.ZipOutputStream\nimport java.util.zip.ZipInputStream\n","zip input import")
s=once(s,"    private var htmlDraft: String? = null\n","    private var htmlDraft: String? = null\n    private var websiteAutoSaveStatusView: TextView? = null\n    private var websiteAutoSaveTask: Runnable? = null\n","autosave state")
s=once(s,'        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))\n','        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))\n        panel.addView(btn("⇧ ZIP Backup Import / Restore", CARD) { openWebsiteZipImport() }, lp(5))\n',"ZIP import control")
s=once(s,"        htmlEditor = editor\n",'''        htmlEditor = editor
        websiteAutoSaveStatusView = tv("Auto Save প্রস্তুত · পরিবর্তন হলে স্বয়ংক্রিয়ভাবে সংরক্ষণ হবে", 10f, MUT)
        fun queueEditorAutoSave() {
            queueWebsiteAutoSave(
                titleField.text?.toString()?.trim().orEmpty().ifBlank { "আমার Website" },
                activeSlug,
                editor.text?.toString().orEmpty()
            )
        }
        editor.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: Editable?) { queueEditorAutoSave() }
        })
        titleField.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: Editable?) { if (!editor.text.isNullOrBlank()) queueEditorAutoSave() }
        })
''',"editor autosave listeners")
s=once(s,"            setSingleLine(true); setText(active?.optString(\"title\") ?: p.getString(\"activeWebsiteTitle\", \"আমার Website\"))","            setSingleLine(true); setText(active?.optString(\"title\") ?: p.getString(\"websiteDraftTitle\", p.getString(\"activeWebsiteTitle\", \"আমার Website\")))","restore autosaved draft title")
s=once(s,"            setText(active?.optString(\"html\")?.takeIf { it.isNotBlank() } ?: htmlDraft.orEmpty())","            setText(active?.optString(\"html\")?.takeIf { it.isNotBlank() } ?: (htmlDraft ?: p.getString(\"websiteDraftHtml\", \"\").orEmpty()))","restore autosaved draft HTML")
s=once(s,"        panel.addView(editor, lp(5))\n","        panel.addView(editor, lp(5))\n        panel.addView(websiteAutoSaveStatusView!!)\n","autosave status placement")
s=once(s,'    private fun websiteProjects(): JSONArray = try { JSONArray(p.getString("websiteProjects", "[]") ?: "[]") } catch (e: Exception) { JSONArray() }\n','''    private fun queueWebsiteAutoSave(title: String, slug: String, html: String) {
        htmlDraft = html
        p.edit().putString("websiteDraftTitle", title.take(100)).putString("websiteDraftSlug", slug).apply()
        websiteAutoSaveStatusView?.text = "● পরিবর্তন হয়েছে · Auto Save হচ্ছে…"
        websiteAutoSaveTask?.let { ui.removeCallbacks(it) }
        val task = Runnable {
            try {
                val exists = websiteProjects().let { arr ->
                    (0 until arr.length()).mapNotNull { arr.optJSONObject(it) }.any { it.optString("slug") == slug }
                }
                if (websiteBuildRunning) {
                    websiteAutoSaveStatusView?.text = "● Build stream চলছে · final validation পর্যন্ত Auto Save অপেক্ষা করছে"
                } else if (html.isNotBlank() && exists && slug.isNotBlank() && slug != "main") {
                    saveWebsiteProject(title, slug, html)
                    p.edit().remove("websiteDraftHtml").apply()
                    websiteAutoSaveStatusView?.text = "✓ Auto Saved · " + SimpleDateFormat("HH:mm:ss", Locale.getDefault()).format(Date())
                } else {
                    p.edit().putString("websiteDraftHtml", html).apply()
                    websiteAutoSaveStatusView?.text = "✓ Draft Auto Saved · Project Save চাপলে তালিকায় যোগ হবে"
                }
            } catch (e: Exception) {
                websiteAutoSaveStatusView?.text = "⚠ Auto Save ব্যর্থ · " + (e.message ?: "ত্রুটি").take(80)
            }
        }
        websiteAutoSaveTask = task
        ui.postDelayed(task, 900L)
    }

    private fun websiteProjects(): JSONArray = try { JSONArray(p.getString("websiteProjects", "[]") ?: "[]") } catch (e: Exception) { JSONArray() }
''',"debounced autosave helper")
s=once(s,".putString(\"websiteProjects\", bounded.toString()).putString(\"activeWebsiteSlug\", slug).putString(\"activeWebsiteTitle\", title.take(100)).apply()",".putString(\"websiteProjects\", bounded.toString()).putString(\"activeWebsiteSlug\", slug).putString(\"activeWebsiteTitle\", title.take(100)).remove(\"websiteDraftHtml\").apply()","clear restored draft after project save")
s=once(s,'''                zip.putNextEntry(ZipEntry("index.html"))
                zip.write(html.toByteArray(Charsets.UTF_8)); zip.closeEntry()
                zip.putNextEntry(ZipEntry("README.txt"))
                zip.write(("ALO Creator Studio website project: " + (p.getString("activeWebsiteTitle", "Website") ?: "Website")).toByteArray(Charsets.UTF_8)); zip.closeEntry()
''','''                val projectTitle = p.getString("activeWebsiteTitle", "Website") ?: "Website"
                val projectSlug = p.getString("activeWebsiteSlug", "website") ?: "website"
                zip.putNextEntry(ZipEntry("index.html"))
                zip.write(html.toByteArray(Charsets.UTF_8)); zip.closeEntry()
                zip.putNextEntry(ZipEntry("alo-project.json"))
                zip.write(JSONObject().put("format", "alo-website-project").put("version", 1)
                    .put("title", projectTitle).put("slug", projectSlug).toString().toByteArray(Charsets.UTF_8)); zip.closeEntry()
                zip.putNextEntry(ZipEntry("README.txt"))
                zip.write(("ALO Creator Studio website project: " + projectTitle + "\\nImport this ZIP in Website Studio to restore the project.").toByteArray(Charsets.UTF_8)); zip.closeEntry()
''',"ZIP export manifest")
s=once(s,"    private fun publishWebsite() {\n",'''    private fun openWebsiteZipImport() {
        try {
            val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).setType("application/zip")
                .addCategory(Intent.CATEGORY_OPENABLE)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
            startActivityForResult(intent, 90)
        } catch (e: Exception) { toast("ZIP Import খোলা যায়নি: " + (e.message ?: "ত্রুটি")) }
    }

    private fun importWebsiteZip(uri: Uri) {
        var html = ""
        var title = "Imported Website"
        var slug = ""
        var totalBytes = 0
        var entryCount = 0
        contentResolver.openInputStream(uri)?.use { raw ->
            ZipInputStream(raw).use { zip ->
                while (true) {
                    val entry = zip.nextEntry ?: break
                    entryCount += 1
                    if (entryCount > 40) throw Exception("ZIP-এ অতিরিক্ত ফাইল আছে")
                    val out = ByteArrayOutputStream()
                    val buffer = ByteArray(8192)
                    var entryBytes = 0
                    while (true) {
                        val count = zip.read(buffer)
                        if (count < 0) break
                        entryBytes += count
                        totalBytes += count
                        if (entryBytes > 1_600_000 || totalBytes > 2_000_000)
                            throw Exception("ZIP-এর uncompressed data সীমার বেশি")
                        if (entry.name == "index.html" || entry.name == "alo-project.json") out.write(buffer, 0, count)
                    }
                    if (entry.name == "index.html") html = String(out.toByteArray(), Charsets.UTF_8)
                    if (entry.name == "alo-project.json") {
                        val manifest = try { JSONObject(String(out.toByteArray(), Charsets.UTF_8)) } catch (_: Exception) { JSONObject() }
                        if (manifest.optString("format") == "alo-website-project") {
                            title = manifest.optString("title", title)
                            slug = manifest.optString("slug", "")
                        }
                    }
                    zip.closeEntry()
                }
            }
        } ?: throw Exception("ZIP ফাইল খোলা যায়নি")
        if (html.isBlank()) throw Exception("ZIP-এ index.html পাওয়া যায়নি")
        if (title.isBlank() || title == "Imported Website") {
            title = (uri.lastPathSegment ?: "Imported Website").substringAfterLast(':').substringAfterLast('/').removeSuffix(".zip").ifBlank { "Imported Website" }
        }
        if (!slug.matches(Regex("[a-zA-Z0-9_-]{1,60}"))) {
            slug = title.lowercase(Locale.ROOT).replace(Regex("[^a-z0-9]+"), "-").trim('-').take(35)
                .ifBlank { "imported-website" } + "-" + (System.currentTimeMillis() % 100000)
        }
        val finalTitle = title.take(100)
        val finalSlug = slug
        ui.post {
            val exists = websiteProjects().let { arr ->
                (0 until arr.length()).mapNotNull { arr.optJSONObject(it) }.any { it.optString("slug") == finalSlug }
            }
            val restore = {
                try {
                    saveWebsiteProject(finalTitle, finalSlug, html)
                    p.edit().putString("websiteDraftTitle", finalTitle).putString("websiteDraftSlug", finalSlug).remove("websiteDraftHtml").apply()
                    show("studio")
                    htmlEditor?.setText(html)
                    htmlPreview?.loadDataWithBaseURL("https://alo.local/", html, "text/html", "UTF-8", null)
                    websiteAutoSaveStatusView?.text = "✓ ZIP Restore সম্পন্ন · " + finalTitle
                    setLiveWork("Website ZIP Import ও Restore সম্পন্ন")
                    toast("Website Restore হয়েছে: " + finalTitle)
                } catch (e: Exception) { toast("Website Restore ব্যর্থ: " + (e.message ?: "ত্রুটি")) }
            }
            if (exists) AlertDialog.Builder(this).setTitle("আগের Project আছে")
                .setMessage("এই ZIP-এর slug-এ একটি Website আছে। আগের Project-টি Replace করবে?")
                .setNegativeButton("রাখো", null).setPositiveButton("Replace") { _, _ -> restore() }.show()
            else restore()
        }
    }

    private fun publishWebsite() {
''',"ZIP import and restore implementation")
s=once(s,"        if (requestCode == 88) {\n",'''        if (requestCode == 90 && resultCode == RESULT_OK && data?.data != null) {
            val uri = data.data!!
            try { contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch (_: Exception) {}
            setLiveWork("Website ZIP যাচাই ও Restore হচ্ছে…")
            thread {
                try { importWebsiteZip(uri) }
                catch (e: Exception) { ui.post { setLiveWork("Website ZIP Restore ব্যর্থ"); toast("ZIP Import: " + (e.message ?: "ত্রুটি")) } }
            }
        }
        if (requestCode == 88) {
''',"ZIP import activity result")
s=once(s,'                            "list" -> {\n','''                            "import" -> { show("studio"); openWebsiteZipImport(); agentSay("Website ZIP বেছে নাও; ফাইল যাচাই করে Project List-এ Restore করব।") }
                            "backup" -> { show("studio"); saveWebsiteZip(); agentSay("বর্তমান Website-এর ZIP Backup তৈরি করার জন্য Save location বেছে নাও।") }
                            "list" -> {
''',"Live Voice ZIP commands")
s=once(s,"[[site:list]] দিয়ে project তালিকা, [[site:select:সাইটের slug]] দিয়ে project খোলো। Publish কেবল","[[site:list]] দিয়ে project তালিকা, [[site:select:সাইটের slug]] দিয়ে project খোলো; পরিবর্তন Auto Save হবে। [[site:backup]] দিয়ে ZIP Backup এবং [[site:import]] দিয়ে ZIP Restore করো। Publish কেবল","Live Voice project management guidance")
src.write_text(s,encoding="utf-8"); gradle.write_text(g,encoding="utf-8")
print("Build73 Website Auto Save, ZIP manifest and guarded ZIP Import/Restore patch applied")