from pathlib import Path
src=Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle=Path("app/build.gradle.kts")
s=src.read_text(encoding="utf-8")
g=gradle.read_text(encoding="utf-8")
def once(t,o,n,label):
    c=t.count(o)
    if c != 1: raise SystemExit(f"Build73 {label}: expected one anchor, found {c}")
    return t.replace(o,n,1)

g=once(g,"versionCode = 83","versionCode = 84","versionCode")
g=once(g,'versionName = "72.0-Voice-Triggered-Website-Builder"',
       'versionName = "73.0-Website-Project-Management"',"versionName")
s=once(s,"import java.util.zip.ZipEntry\nimport java.util.zip.ZipOutputStream",
       "import java.util.zip.ZipEntry\nimport java.util.zip.ZipInputStream\nimport java.util.zip.ZipOutputStream","ZipInputStream import")

old='''    private fun websiteProjects(): JSONArray = try { JSONArray(p.getString("websiteProjects", "[]") ?: "[]") } catch (e: Exception) { JSONArray() }
    private fun saveWebsiteProject(title: String, slug: String, html: String) {
        require(title.isNotBlank()) { "Website-এর নাম ফাঁকা রাখা যাবে না" }
        require(slug.isNotBlank() && slug.length <= 60 && slug.matches(Regex("[a-zA-Z0-9_-]+"))) { "Website slug সঠিক নয়" }
        require(html.isNotBlank() && html.toByteArray(Charsets.UTF_8).size <= 1_500_000) { "Website HTML ফাঁকা বা ১.৫ MB-এর বেশি" }
        val old = websiteProjects(); val next = JSONArray(); var replaced = false
        for (i in 0 until old.length()) {
            val item = old.optJSONObject(i) ?: continue
            if (item.optString("slug") == slug) {
                next.put(JSONObject().put("title", title.take(100)).put("slug", slug).put("html", html)); replaced = true
            } else next.put(item)
        }
        if (!replaced) next.put(JSONObject().put("title", title.take(100)).put("slug", slug).put("html", html))
        val bounded = JSONArray()
        val start = maxOf(0, next.length() - 30)
        for (i in start until next.length()) bounded.put(next.getJSONObject(i))
        p.edit().putString("websiteProjects", bounded.toString()).putString("activeWebsiteSlug", slug).putString("activeWebsiteTitle", title.take(100)).apply()
        activeWebsiteSlug = slug; htmlDraft = html
    }
'''
new='''    private fun websiteProjects(): JSONArray = try { JSONArray(p.getString("websiteProjects", "[]") ?: "[]") } catch (e: Exception) { JSONArray() }

    private fun websiteBackupDirectory(): File = File(filesDir, "website-project-backups").apply { if (!exists()) mkdirs() }

    private fun backupWebsiteProject(slug: String, title: String, html: String) {
        if (html.isBlank()) return
        val safeSlug = slug.replace(Regex("[^a-zA-Z0-9_-]"), "_").take(60).ifBlank { "website" }
        val dir = websiteBackupDirectory()
        if (!dir.isDirectory) throw IllegalStateException("Project backup folder তৈরি করা যায়নি")
        val target = File(dir, safeSlug + "-" + System.currentTimeMillis() + ".zip")
        ZipOutputStream(target.outputStream().buffered()).use { zip ->
            zip.putNextEntry(ZipEntry("index.html"))
            zip.write(html.toByteArray(Charsets.UTF_8))
            zip.closeEntry()
            zip.putNextEntry(ZipEntry("README.txt"))
            zip.write(("ALO Website backup\\nProject: " + title + "\\nSlug: " + slug).toByteArray(Charsets.UTF_8))
            zip.closeEntry()
        }
        dir.listFiles { file -> file.isFile && file.name.startsWith(safeSlug + "-") && file.extension == "zip" }
            ?.sortedByDescending { it.lastModified() }?.drop(8)?.forEach { it.delete() }
    }

    private fun showWebsiteBackups(slug: String) {
        val safeSlug = slug.replace(Regex("[^a-zA-Z0-9_-]"), "_").take(60).ifBlank { "website" }
        val backups = websiteBackupDirectory().listFiles { file ->
            file.isFile && file.name.startsWith(safeSlug + "-") && file.extension == "zip"
        }?.sortedByDescending { it.lastModified() } ?: emptyList()
        if (backups.isEmpty()) {
            AlertDialog.Builder(this).setTitle("Project Backup").setMessage("এই Project-এর কোনো আগের version backup নেই। পরবর্তী Save বা AI Update-এর আগে স্বয়ংক্রিয় backup তৈরি হবে।")
                .setPositiveButton("ঠিক আছে", null).show()
            return
        }
        val labels = backups.map { SimpleDateFormat("dd MMM yyyy · hh:mm a", Locale.getDefault()).format(Date(it.lastModified())) + " · " + (it.length() / 1024) + " KB" }
        AlertDialog.Builder(this).setTitle("Backup Restore · " + backups.size + "টি")
            .setItems(labels.toTypedArray()) { _, which ->
                val file = backups.getOrNull(which) ?: return@setItems
                AlertDialog.Builder(this).setTitle("এই Backup Restore করবে?")
                    .setMessage("বর্তমান Project আগে স্বয়ংক্রিয়ভাবে backup হবে, তারপর নির্বাচিত version restore হবে।")
                    .setNegativeButton("বাতিল", null)
                    .setPositiveButton("Restore") { _, _ ->
                        try {
                            var restored = ""
                            ZipInputStream(file.inputStream().buffered()).use { zip ->
                                var entry = zip.nextEntry
                                while (entry != null) {
                                    if (entry.name == "index.html") { restored = zip.readBytes().toString(Charsets.UTF_8); break }
                                    entry = zip.nextEntry
                                }
                            }
                            if (restored.isBlank()) throw IllegalStateException("Backup-এর index.html পাওয়া যায়নি")
                            val item = websiteProjects().let { arr -> (0 until arr.length()).mapNotNull { arr.optJSONObject(it) }.firstOrNull { it.optString("slug") == slug } }
                            val title = item?.optString("title", "আমার Website") ?: "আমার Website"
                            saveWebsiteProject(title, slug, restored)
                            activateWebsiteProject(slug)
                            toast("Backup restore হয়েছে")
                        } catch (e: Exception) { toast("Restore ব্যর্থ: " + (e.message ?: "অজানা সমস্যা").take(100)) }
                    }.show()
            }.setNegativeButton("বন্ধ", null).show()
    }

    private fun confirmDeleteWebsiteProject(slug: String, title: String) {
        AlertDialog.Builder(this).setTitle("Project Delete করবে?")
            .setMessage("‘" + title + "’ Project এবং তার সংরক্ষিত HTML তালিকা থেকে মুছে যাবে। আগে তৈরি ZIP backups আলাদা থাকবে।")
            .setNegativeButton("বাতিল", null)
            .setPositiveButton("Delete") { _, _ ->
                val old = websiteProjects(); val next = JSONArray()
                for (i in 0 until old.length()) {
                    val item = old.optJSONObject(i) ?: continue
                    if (!item.optString("slug").equals(slug, true)) next.put(item)
                }
                p.edit().putString("websiteProjects", next.toString()).apply()
                if ((p.getString("activeWebsiteSlug", "main") ?: "main") == slug) {
                    p.edit().putString("activeWebsiteSlug", "main").putString("activeWebsiteTitle", "আমার Website").apply()
                    activeWebsiteSlug = "main"; htmlDraft = ""
                }
                setLiveWork("Website Project তালিকা আপডেট হয়েছে")
                show("studio")
                toast("Project মুছে ফেলা হয়েছে")
            }.show()
    }

    private fun exportAllWebsiteProjectsZip() {
        val projects = websiteProjects()
        if (projects.length() == 0) { toast("Export করার মতো কোনো Website নেই"); return }
        try {
            val bytes = ByteArrayOutputStream()
            val manifest = JSONArray()
            ZipOutputStream(bytes).use { zip ->
                for (i in 0 until projects.length()) {
                    val item = projects.optJSONObject(i) ?: continue
                    val slug = item.optString("slug").replace(Regex("[^a-zA-Z0-9_-]"), "_").ifBlank { "website-" + i }
                    val html = item.optString("html")
                    zip.putNextEntry(ZipEntry(slug + "/index.html"))
                    zip.write(html.toByteArray(Charsets.UTF_8)); zip.closeEntry()
                    manifest.put(JSONObject().put("title", item.optString("title")).put("slug", item.optString("slug"))
                        .put("createdAt", item.optLong("createdAt", 0L)).put("updatedAt", item.optLong("updatedAt", 0L)))
                }
                zip.putNextEntry(ZipEntry("projects-manifest.json"))
                zip.write(manifest.toString(2).toByteArray(Charsets.UTF_8)); zip.closeEntry()
                zip.putNextEntry(ZipEntry("README.txt"))
                zip.write("ALO Website Studio · Complete project backup".toByteArray(Charsets.UTF_8)); zip.closeEntry()
            }
            pendingZipBytes = bytes.toByteArray()
            val save = Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip").addCategory(Intent.CATEGORY_OPENABLE)
                .putExtra(Intent.EXTRA_TITLE, "ALO-all-website-projects-backup.zip")
            startActivityForResult(save, 81)
        } catch (e: Exception) { pendingZipBytes = null; toast("সব Project export ব্যর্থ: " + (e.message ?: "অজানা সমস্যা").take(100)) }
    }

    private fun saveWebsiteProject(title: String, slug: String, html: String) {
        require(title.isNotBlank()) { "Website-এর নাম ফাঁকা রাখা যাবে না" }
        require(slug.isNotBlank() && slug.length <= 60 && slug.matches(Regex("[a-zA-Z0-9_-]+"))) { "Website slug সঠিক নয়" }
        require(html.isNotBlank() && html.toByteArray(Charsets.UTF_8).size <= 1_500_000) { "Website HTML ফাঁকা বা ১.৫ MB-এর বেশি" }
        val old = websiteProjects(); val next = JSONArray(); var replaced = false
        val now = System.currentTimeMillis()
        for (i in 0 until old.length()) {
            val item = old.optJSONObject(i) ?: continue
            if (item.optString("slug") == slug) {
                val previous = item.optString("html", "")
                if (previous.isNotBlank() && previous != html) backupWebsiteProject(slug, item.optString("title", title), previous)
                next.put(JSONObject().put("title", title.take(100)).put("slug", slug).put("html", html)
                    .put("createdAt", item.optLong("createdAt", now)).put("updatedAt", now)
                    .put("sizeBytes", html.toByteArray(Charsets.UTF_8).size))
                replaced = true
            } else next.put(item)
        }
        if (!replaced) next.put(JSONObject().put("title", title.take(100)).put("slug", slug).put("html", html)
            .put("createdAt", now).put("updatedAt", now).put("sizeBytes", html.toByteArray(Charsets.UTF_8).size))
        val bounded = JSONArray()
        val start = maxOf(0, next.length() - 30)
        for (i in start until next.length()) bounded.put(next.getJSONObject(i))
        p.edit().putString("websiteProjects", bounded.toString()).putString("activeWebsiteSlug", slug).putString("activeWebsiteTitle", title.take(100)).apply()
        activeWebsiteSlug = slug; htmlDraft = html
    }
'''
s=once(s,old,new,"project storage and backup manager")

s=once(s,'''        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))

        val saved = websiteProjects()
''','''        panel.addView(btn("＋ নতুন Website brief", AC) { promptWebsite(false) }, lp(6))
        panel.addView(btn("⇩ সব Website-এর Full Backup Export", CARD) { exportAllWebsiteProjectsZip() }, lp(4))

        val saved = websiteProjects()
''',"export all projects control")

s=once(s,'''                    addView(tv("Project: " + slug + " · " + (html.toByteArray(Charsets.UTF_8).size / 1024) + " KB", 11f, MUT))
                    addView(btn("↗ Open / Preview", CARD) { activateWebsiteProject(slug) })
''','''                    val updatedAt = item.optLong("updatedAt", 0L)
                    val savedLabel = if (updatedAt > 0L) SimpleDateFormat("dd MMM yyyy · hh:mm a", Locale.getDefault()).format(Date(updatedAt)) else "পুরোনো Project"
                    addView(tv("Project: " + slug + " · " + (html.toByteArray(Charsets.UTF_8).size / 1024) + " KB · সর্বশেষ Save: " + savedLabel, 11f, MUT))
                    addView(btn("↗ Open / Preview", CARD) { activateWebsiteProject(slug) })
''',"project metadata label")

s=once(s,'''                    addView(btn("⇩ Export / Share ZIP", CARD) {
                        activateWebsiteProject(slug)
                        saveWebsiteZip()
                    })
                    addView(btn("🌐 Publish Website", AC) {
''','''                    addView(btn("⇩ Export / Share ZIP", CARD) {
                        activateWebsiteProject(slug)
                        saveWebsiteZip()
                    })
                    addView(btn("↶ Backup / Restore Previous Version", CARD) { showWebsiteBackups(slug) })
                    addView(btn("🗑 Delete Project", CARD) { confirmDeleteWebsiteProject(slug, title) })
                    addView(btn("🌐 Publish Website", AC) {
''',"backup and delete project actions")

src.write_text(s,encoding="utf-8")
gradle.write_text(g,encoding="utf-8")
print("Build73 project metadata, automatic versioned ZIP backups, restore, delete and all-project export applied")
