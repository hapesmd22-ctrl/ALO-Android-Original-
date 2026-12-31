from pathlib import Path

ROOT = Path('.')
def once(path, old, new, label):
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    count = s.count(old)
    if count != 1: raise SystemExit(f'Build87 {label}: expected one anchor, found {count}')
    p.write_text(s.replace(old, new, 1), encoding='utf-8')

once('app/build.gradle.kts', 'versionCode = 97', 'versionCode = 98', 'versionCode')
once('app/build.gradle.kts', 'versionName = "86.0-Repeating-New-Year-Mode"', 'versionName = "87.0-AI-Voice-Studio-Backup-Security"', 'versionName')
main = 'app/src/main/java/com/alo/app/AloV6.kt'
settings_anchor = '            row("📊 System Health Dashboard", "নেটওয়ার্ক, AI key configuration, ভয়েস, পারমিশন ও অ্যাপ রিসোর্সের অবস্থা") { show("health") },'
once(main, settings_anchor, settings_anchor + '''
            row("🛡️ Full App Backup & Restore", "চ্যাট, নিরাপদ সেটিংস ও লোকাল Project ZIP হিসেবে Export / Restore") { showBuild87BackupDialog() },''', 'backup settings entry')
old = 'Build 28 Advanced Intelligence: ব্যবহারকারীর লক্ষ্যকে আগে একটি যাচাইযোগ্য outcome-এ রূপ দাও। বহু-ধাপের কাজে সর্বোচ্চ আটটি ছোট ধাপ নির্ধারণ করো; প্রতিটি ধাপের আগে প্রয়োজনীয়তা যাচাই, কাজের পরে tool result বা দৃশ্যমান screen state দিয়ে ফল পরীক্ষা করো। বাস্তব কাজ শুরু না হলে progress বাড়াবে না। কাজ চললে কোন ধাপ চলছে তা সংক্ষেপে জানাও। কোনো tool unavailable, permission denied, network error বা user confirmation প্রয়োজন হলে সেটি স্পষ্ট করে থামো; সফলতার ভান করবে না। শেষ ফল যাচাই না হলে status হবে অসম্পূর্ণ/যাচাই হয়নি। আগের কথোপকথন ও query-aware memory থেকে কেবল বর্তমান অনুরোধের সঙ্গে প্রাসঙ্গিক তথ্য ব্যবহার করো; বিরোধ বা অনিশ্চয়তা থাকলে অনুমান না করে প্রশ্ন করো। '
new = old + 'Build87 Intelligence: জটিল অনুরোধে আগে লক্ষ্য, সীমাবদ্ধতা, নির্ভরতা ও ঝুঁকি আলাদা করো; কাজকে ছোট যাচাইযোগ্য পর্যায়ে ভাগ করো। প্রতিটি পর্যায়ে প্রকৃত tool response, file state, build log বা screen state ছাড়া সফলতার দাবি করবে না। একই কাজের পুনরাবৃত্তি এড়াও; ব্যর্থ হলে কারণ ও নিরাপদ বিকল্প নির্ধারণ করো, আগের ব্যবহারকারী-ডেটা অক্ষত রাখো। API provider unavailable, quota শেষ বা key invalid হলে অন্য সংরক্ষিত provider থাকলে কেবল অনুমোদিতভাবে fallback করো; কোনো key বা গোপন তথ্য উত্তর/লগে প্রকাশ করবে না। ভয়েসে পাওয়া নির্দেশ অস্পষ্ট বা confidence কম হলে destructive, external-send, publish, purchase বা account action করার আগে ব্যবহারকারীর স্পষ্ট নিশ্চিতকরণ নাও। Build Studio-তে build চালানোর আগে branch, version, artifact ও signing invariants যাচাই করো; build ব্যর্থ হলে পুরোনো APK বা artifact-কে নতুন build বলে দেখাবে না। Backup restore-এর আগে archive format, manifest, path traversal ও size limit যাচাই করো; secret, session, token, password, permission বা signing key কখনো export/restore করবে না। ব্যবহারকারীর ভাষা বাংলা হলে অগ্রগতি ও ফলাফল সহজ, স্বাভাবিক বাংলাদেশি বাংলায় জানাও। '
once(main, old, new, 'AI intelligence policy')
marker = '    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {'
methods = r'''    private fun showBuild87BackupDialog() {
        AlertDialog.Builder(this).setTitle("ALO · Full App Backup & Restore")
            .setMessage("Backup-এ থাকবে চ্যাট, নিরাপদ অ্যাপ সেটিংস এবং লোকাল Project/Website backup files। API key, GitHub token, password, login/session, permission ও signing key কখনো ZIP-এ রাখা হবে না। Restore করলে নিরাপদ সেটিংস merge হবে এবং Project files ফেরত আসবে; আগে বর্তমান Project files-এর safety copy তৈরি হবে।")
            .setPositiveButton("Backup Export") { _, _ ->
                try {
                    pendingZipBytes = createBuild87Backup()
                    val intent = Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip")
                        .addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE, "ALO-Full-Backup-87.zip")
                    startActivityForResult(intent, 90)
                } catch (e: Exception) { pendingZipBytes = null; toast("Backup তৈরি হয়নি: " + (e.message ?: "অজানা সমস্যা").take(120)) }
            }
            .setNeutralButton("Backup Restore") { _, _ ->
                try {
                    val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).setType("application/zip")
                        .addCategory(Intent.CATEGORY_OPENABLE).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    startActivityForResult(intent, 91)
                } catch (e: Exception) { toast("Backup বাছাই খোলা যায়নি") }
            }
            .setNegativeButton("বন্ধ", null).show()
    }

    private fun build87SafePreferenceKey(key: String): Boolean {
        val k = key.lowercase(Locale.ROOT)
        if (listOf("token", "secret", "password", "passwd", "apikey", "api_key", "auth", "session", "uid", "email", "role", "owner_verified", "github_pat", "credential").any { k.contains(it) }) return false
        return key == "chat" || key == "chat_start" || key == "websiteProjects" || key == "activeWebsiteSlug" ||
            key == "activeWebsiteTitle" || key == "mood" || key == "name" || key.startsWith("alo_") ||
            key in setOf("bargein", "sysvoice", "wakeword", "gv", "pitch", "speed")
    }

    private fun createBuild87Backup(): ByteArray {
        val prefsJson = JSONObject()
        p.all.forEach { (key, value) ->
            if (!build87SafePreferenceKey(key)) return@forEach
            when (value) {
                is String, is Boolean, is Int, is Long, is Float -> prefsJson.put(key, value)
                else -> Unit
            }
        }
        val manifest = JSONObject().put("format", "ALO_FULL_BACKUP").put("version", 1)
            .put("createdAt", System.currentTimeMillis()).put("preferences", prefsJson)
        val roots = listOf("alo-projects", "website-project-backups")
        val out = ByteArrayOutputStream()
        ZipOutputStream(out).use { zip ->
            zip.putNextEntry(ZipEntry("manifest.json")); zip.write(manifest.toString().toByteArray(Charsets.UTF_8)); zip.closeEntry()
            var count = 0
            roots.forEach rootLoop@ { rootName ->
                val root = File(filesDir, rootName)
                if (!root.exists()) return@rootLoop
                val base = root.canonicalFile
                root.walkTopDown().filter { it.isFile }.forEach fileLoop@ { file ->
                    val canonical = file.canonicalFile
                    if (!canonical.path.startsWith(base.path + File.separator)) return@fileLoop
                    val relative = canonical.relativeTo(base).invariantSeparatorsPath
                    if (relative.split('/').any { it == ".." || it.isBlank() }) return@fileLoop
                    if (++count > 2000) throw IllegalStateException("Backup-এ ২০০০টির বেশি file; আগে Project files কমাও")
                    zip.putNextEntry(ZipEntry("files/$rootName/$relative"))
                    file.inputStream().use { input -> input.copyTo(zip) }
                    zip.closeEntry()
                }
            }
        }
        val bytes = out.toByteArray()
        if (bytes.size > 100 * 1024 * 1024) throw IllegalStateException("Backup ১০০ MB সীমা ছাড়িয়েছে")
        return bytes
    }

    private fun restoreBuild87Backup(uri: Uri) {
        thread {
            try {
                val bytes = contentResolver.openInputStream(uri)?.use { input ->
                    val out = ByteArrayOutputStream(); val buffer = ByteArray(8192); var total = 0
                    while (true) { val n = input.read(buffer); if (n < 0) break; total += n
                        if (total > 100 * 1024 * 1024) throw IllegalStateException("Backup ১০০ MB সীমা ছাড়িয়েছে")
                        out.write(buffer, 0, n) }
                    out.toByteArray()
                } ?: throw IllegalStateException("Backup file পড়া যায়নি")
                val entries = LinkedHashMap<String, ByteArray>()
                var total = 0L
                ZipInputStream(bytes.inputStream()).use { zip ->
                    var entry = zip.nextEntry
                    while (entry != null) {
                        val name = entry.name.replace('\\', '/')
                        if (name.startsWith("/") || name.split('/').any { it == ".." }) throw IllegalStateException("Backup-এ অনিরাপদ path পাওয়া গেছে")
                        if (!entry.isDirectory) {
                            val data = zip.readBytes(); total += data.size
                            if (total > 100L * 1024L * 1024L || entries.size >= 2000) throw IllegalStateException("Backup size/file limit অতিক্রম করেছে")
                            entries[name] = data
                        }
                        entry = zip.nextEntry
                    }
                }
                val manifestBytes = entries["manifest.json"] ?: throw IllegalStateException("Backup manifest পাওয়া যায়নি")
                val manifest = JSONObject(manifestBytes.toString(Charsets.UTF_8))
                if (manifest.optString("format") != "ALO_FULL_BACKUP" || manifest.optInt("version") != 1) throw IllegalStateException("এই Backup format সমর্থিত নয়")
                val prefsJson = manifest.optJSONObject("preferences") ?: throw IllegalStateException("Backup settings পাওয়া যায়নি")
                val restoreFiles = entries.filterKeys { it.startsWith("files/alo-projects/") || it.startsWith("files/website-project-backups/") }
                ui.post {
                    AlertDialog.Builder(this).setTitle("ALO Backup Restore নিশ্চিত করো")
                        .setMessage("\${restoreFiles.size}টি Project file এবং নিরাপদ preference restore হবে। বর্তমান Project files আগে safety backup-এ রাখা হবে। Secret, login ও permission restore হবে না।")
                        .setNegativeButton("বাতিল", null)
                        .setPositiveButton("Restore") { _, _ ->
                            thread {
                                try {
                                    val safety = File(filesDir, "alo-backup-safety").apply { mkdirs() }
                                    val safetyFile = File(safety, "before-restore-\${System.currentTimeMillis()}.zip")
                                    safetyFile.writeBytes(createBuild87Backup())
                                    val editor = p.edit()
                                    for (i in 0 until prefsJson.length()) {
                                        val key = prefsJson.names()?.optString(i) ?: continue
                                        if (!build87SafePreferenceKey(key)) continue
                                        val value = prefsJson.opt(key)
                                        when (value) {
                                            is String -> editor.putString(key, value)
                                            is Boolean -> editor.putBoolean(key, value)
                                            is Int -> editor.putInt(key, value)
                                            is Long -> editor.putLong(key, value)
                                            is Double -> editor.putFloat(key, value.toFloat())
                                        }
                                    }
                                    editor.apply()
                                    restoreFiles.forEach { (entryName, data) ->
                                        val relative = entryName.removePrefix("files/")
                                        val rootName = relative.substringBefore('/')
                                        if (rootName !in setOf("alo-projects", "website-project-backups")) throw IllegalStateException("অনুমোদিত নয় এমন restore path")
                                        val sub = relative.substringAfter('/', "")
                                        if (sub.isBlank() || sub.split('/').any { it == ".." || it.isBlank() }) throw IllegalStateException("অনিরাপদ restore path")
                                        val root = File(filesDir, rootName).canonicalFile
                                        val target = File(root, sub).canonicalFile
                                        if (!target.path.startsWith(root.path + File.separator)) throw IllegalStateException("Restore path app storage-এর বাইরে")
                                        target.parentFile?.mkdirs(); target.writeBytes(data)
                                    }
                                    ui.post { toast("Backup Restore সম্পন্ন · safety copy রাখা হয়েছে"); show("settings") }
                                } catch (e: Exception) { ui.post { toast("Restore ব্যর্থ: " + (e.message ?: "অজানা সমস্যা").take(140)) } }
                            }
                        }.show()
                }
            } catch (e: Exception) { ui.post { toast("Backup যাচাই ব্যর্থ: " + (e.message ?: "অজানা সমস্যা").take(140)) } }
        }
    }

'''
once(main, marker, methods + marker, 'backup restore implementation')
activity_anchor = '        if (requestCode == 77 && resultCode == RESULT_OK && data != null)'
activity_new = '''        if (requestCode == 90) {
            if (resultCode == RESULT_OK && data?.data != null) {
                try { contentResolver.openOutputStream(data.data!!)?.use { it.write(pendingZipBytes ?: byteArrayOf()) } ?: throw Exception("Save location খোলা যায়নি"); toast("ALO Full Backup সংরক্ষিত হয়েছে") }
                catch (e: Exception) { toast("Backup save ব্যর্থ: " + (e.message ?: "Error").take(100)) }
            }
            pendingZipBytes = null
        }
        if (requestCode == 91 && resultCode == RESULT_OK && data?.data != null) {
            try { contentResolver.takePersistableUriPermission(data.data!!, Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch (_: Exception) {}
            restoreBuild87Backup(data.data!!)
        }
''' + activity_anchor
once(main, activity_anchor, activity_new, 'backup SAF result handlers')
pipeline = 'app/src/main/java/com/alo/app/AloBuildPipeline.kt'
once(pipeline, 'BRANCH="alo-build-86-repeat-new-year-mode"', 'BRANCH="alo-build-87-full-capability-upgrade"', 'Build Studio branch')
once(pipeline, 'ALO-Build86-Repeating-New-Year-Mode-APK', 'ALO-Build87-Full-Capability-Upgrade-APK', 'Build Studio artifact')
activity = 'app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt'
once(activity, 'ALO-Build85-New-Year-Celebration-Edition.apk', 'ALO-Build87-Full-Capability-Upgrade.apk', 'Build Studio download filename')
once(activity, 'Build86 APK Download সম্পন্ন', 'Build87 APK Download সম্পন্ন', 'Build Studio completion label')
once(activity, 'require(versionCode==97L){"APK versionCode mismatch"}', 'require(versionCode==98L){"APK versionCode mismatch"}', 'Build Studio versionCode verifier')
once(activity, 'require(info.versionName=="86.0-Repeating-New-Year-Mode"){"APK versionName mismatch"}', 'require(info.versionName=="87.0-AI-Voice-Studio-Backup-Security"){"APK versionName mismatch"}', 'Build Studio versionName verifier')
once(activity, 'alo-build85-verify.apk', 'alo-build87-verify.apk', 'Build Studio temp filename')
print('Build87 additive intelligence, backup/restore and Build Studio patch applied')
