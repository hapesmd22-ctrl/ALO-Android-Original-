#!/usr/bin/env python3
from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build 26 {label}: expected one anchor, found {count}")
    s = s.replace(old, new, 1)

once('''"office" -> liveOfficeView(); else -> homeView() }''',
     '''"office" -> liveOfficeView(); "health" -> systemHealthView(); "tasks" -> taskCenterView(); "privacy" -> privacyCenterView(); else -> homeView() }''',
     "route screens")

once('''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },''',
     '''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },
            row("📊 System Health Dashboard", "নেটওয়ার্ক, AI key configuration, ভয়েস, পারমিশন ও অ্যাপ রিসোর্সের অবস্থা") { show("health") },
            row("🧭 Advanced Task Center", "চলমান কাজ, বাস্তব অগ্রগতি, ফলাফল ও নিরাপদে কাজ থামানো") { show("tasks") },
            row("🔐 Memory & Privacy Center", "সংরক্ষিত স্মৃতি দেখা, সম্পাদনা, পৃথকভাবে মুছে ফেলা ও অনুমতি নিয়ন্ত্রণ") { show("privacy") },''',
     "settings entries")

once('''    /* ---------- memory & storage ---------- */
    private fun memList(): List<String> {''',
     '''    /* ---------- memory & storage ---------- */
    private fun memList(): List<String> {''',
     "memory anchor")

once('''            "ট্যাগ ছাড়া অন্য কিছু বানিয়ে বলবে না."''',
     '''            "ট্যাগ ছাড়া অন্য কিছু বানিয়ে বলবে না." +
            " Build 26 task intelligence: প্রথমে ব্যবহারকারীর প্রকৃত লক্ষ্য শনাক্ত করো; অস্পষ্টতা ফলাফল বদলে দিতে পারে এমন হলে একটি সংক্ষিপ্ত প্রশ্ন করো। বহু-ধাপের কাজ হলে সর্বোচ্চ আটটি বাস্তবসম্মত ধাপে পরিকল্পনা করো, প্রতিটি ধাপের ফল দৃশ্যমান স্ক্রিন বা টুলের ফল দিয়ে যাচাই করো, অনুমান করে সফল বলবে না। আগের কথোপকথনের প্রাসঙ্গিক তথ্যই ব্যবহার করো; অনিশ্চিত বা পুরোনো তথ্যকে সত্য ধরে নিও না। সংবেদনশীল কাজের আগে স্পষ্ট সম্মতি নাও। কাজ শেষ হলে সংক্ষিপ্ত ফলাফল ও অসম্পূর্ণ অংশ আলাদা করে জানাও."''',
     "AI intelligence prompt")

insert = r'''
    private fun systemHealthView(): View {
        val body = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        fun statusCard(title: String, detail: String, ok: Boolean): View = card().apply {
            addView(tv(title, 15f, TX, true))
            addView(tv(detail, 12f, MUT).apply { setPadding(0, dp(5), 0, 0) })
            addView(tv(if (ok) "● উপলব্ধ / প্রস্তুত" else "● পরীক্ষা প্রয়োজন", 11f,
                if (ok) 0xFF65D6A5.toInt() else 0xFFFFC078.toInt(), true).apply { setPadding(0, dp(7), 0, 0) })
        }
        val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
        val network = cm.activeNetwork
        val caps = network?.let { cm.getNetworkCapabilities(it) }
        val online = caps?.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) == true
        val mic = checkSelfPermission(Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED
        val gemini = AloSecretStore.get(this, p, "key").isNotBlank()
        val groq = AloSecretStore.get(this, p, "groq").isNotBlank()
        val task = AloAgentTasks.current()
        val runtime = Runtime.getRuntime()
        val usedMb = (runtime.totalMemory() - runtime.freeMemory()) / (1024 * 1024)
        val maxMb = runtime.maxMemory() / (1024 * 1024)
        val accessibility = try {
            val enabled = Settings.Secure.getString(contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES).orEmpty()
            enabled.contains(packageName, true)
        } catch (_: Exception) { false }
        body.addView(tv("📊 ALO SYSTEM HEALTH", 23f, TX, true))
        body.addView(tv("ডিভাইসের বর্তমান অবস্থা · কোনো গোপন পরীক্ষা নয়", 12f, MUT))
        body.addView(statusCard("🌐 Network", if (online) "ইন্টারনেট capability পাওয়া গেছে; API response আলাদাভাবে যাচাই করা হয়নি" else "সক্রিয় নেটওয়ার্কে Internet capability পাওয়া যায়নি", online))
        body.addView(statusCard("🧠 AI Provider Setup", "Gemini key: " + (if (gemini) "সংরক্ষিত" else "নেই") + " · Groq key: " + (if (groq) "সংরক্ষিত" else "নেই") + " · key থাকা মানেই API সংযোগ সফল নয়", gemini || groq))
        body.addView(statusCard("🎙 Microphone Permission", if (mic) "মাইক্রোফোন অনুমতি দেওয়া আছে" else "মাইক্রোফোন অনুমতি দেওয়া নেই", mic))
        body.addView(statusCard("◉ Live Conversation", when { gl -> "Gemini Live session flag সক্রিয়"; live -> "Speech recognition session সক্রিয়"; else -> "বর্তমানে Live session সক্রিয় নয়" }, gl || live))
        body.addView(statusCard("♿ Accessibility", if (accessibility) "ALO accessibility service enabled তালিকায় আছে" else "ALO accessibility service enabled তালিকায় নেই", accessibility))
        body.addView(statusCard("🧭 Agent Task", task?.let { it.title + " · " + it.state + " · " + it.progress + "%" } ?: "বর্তমানে কোনো Agent task record নেই", task != null))
        body.addView(statusCard("⚡ App Memory", "প্রক্রিয়ার আনুমানিক heap ব্যবহার: " + usedMb + " MB / " + maxMb + " MB", usedMb < maxMb * 0.9))
        body.addView(btn("↻ অবস্থা আবার পরীক্ষা করো", AC) { show("health") }, lp(8))
        body.addView(btn("⚙️ Permission Center", CARD) { show("permissions") }, lp(5))
        body.addView(btn("← Settings", CARD) { show("settings") }, lp(5))
        return page(*Array(body.childCount) { body.getChildAt(it) })
    }

    private fun taskCenterView(): View {
        val items = (listOfNotNull(AloAgentTasks.current()) + AloAgentTasks.history())
            .distinctBy { it.id }.sortedByDescending { it.updatedAt }
        val body = mutableListOf<View>()
        body += tv("🧭 ADVANCED TASK CENTER", 23f, TX, true)
        body += tv("শুধু প্রকৃত Agent task record দেখানো হচ্ছে; কাল্পনিক অগ্রগতি নয়।", 12f, MUT)
        if (items.isEmpty()) {
            body += card().apply { addView(tv("এখনো কোনো Agent task record নেই।", 14f, MUT)) }
        }
        items.forEach { task ->
            body += card().apply {
                addView(tv(task.title, 15f, TX, true))
                addView(tv("রোল: " + task.role + " · অবস্থা: " + task.state + " · অগ্রগতি: " + task.progress + "%", 12f, AC))
                addView(tv(task.detail, 12f, MUT).apply { setPadding(0, dp(6), 0, 0) })
                if (task.state == "running" || task.state == "queued" || task.state == "waiting") {
                    addView(btn("⏹ এই কাজ থামাও", 0xFF9B3B55.toInt()) {
                        agentOn = false
                        AloAgentTasks.finish(task.id, "cancelled", "Task Center থেকে ব্যবহারকারী কাজ থামিয়েছেন")
                        stopSpeak()
                        show("tasks")
                    }, lp(7))
                }
            }
        }
        body += tv("নিরাপত্তা নোট: আগের কাজকে স্বয়ংক্রিয়ভাবে আবার চালু করা হয় না। নতুন করে চালাতে হলে Live Voice-এ নির্দেশ দাও।", 11f, MUT)
        body += btn("↻ Task list refresh", AC) { show("tasks") }
        body += btn("← Settings", CARD) { show("settings") }
        return page(*body.toTypedArray())
    }

    private fun privacyCenterView(): View {
        val body = mutableListOf<View>()
        body += tv("🔐 MEMORY & PRIVACY CENTER", 23f, TX, true)
        body += tv("ALO-এর স্থানীয় স্মৃতি পর্যালোচনা ও নিয়ন্ত্রণ", 12f, MUT)
        body += card().apply {
            addView(tv("সংরক্ষিত স্মৃতি · " + memList().size + "টি", 15f, TX, true))
            addView(tv("স্মৃতি এই ডিভাইসের ALO app storage-এ রাখা হয়।", 12f, MUT))
        }
        val memories = memList()
        if (memories.isEmpty()) body += tv("কোনো সংরক্ষিত স্মৃতি নেই।", 13f, MUT)
        memories.forEachIndexed { index, value ->
            body += card().apply {
                addView(tv(value, 13f, TX))
                addView(btn("✎ সম্পাদনা", CARD) {
                    val edit = EditText(this@MainActivity).apply {
                        setText(value); setTextColor(TX); setHintTextColor(MUT)
                    }
                    AlertDialog.Builder(this@MainActivity).setTitle("স্মৃতি সম্পাদনা")
                        .setView(edit).setNegativeButton("বাতিল", null)
                        .setPositiveButton("সংরক্ষণ") { _, _ ->
                            val current = memList().toMutableList()
                            val at = current.indexOf(value)
                            if (at >= 0) {
                                val replacement = edit.text.toString().trim().take(500)
                                if (replacement.isBlank()) current.removeAt(at) else current[at] = replacement
                                writeMem(current.distinct())
                            }
                            show("privacy")
                        }.show()
                }, lp(5))
                addView(btn("মুছে ফেলো", 0xFF8F344A.toInt()) {
                    val current = memList().toMutableList()
                    current.remove(value)
                    writeMem(current)
                    show("privacy")
                }, lp(4))
            }
        }
        body += btn("সব স্মৃতি মুছে ফেলো", 0xFF8F344A.toInt()) {
            AlertDialog.Builder(this).setTitle("সব স্মৃতি মুছবে?")
                .setMessage("শুধু ALO-এর সংরক্ষিত স্মৃতি মুছবে; চ্যাট ও অন্য অ্যাপ ডেটা অপরিবর্তিত থাকবে।")
                .setNegativeButton("বাতিল", null)
                .setPositiveButton("সব মুছুন") { _, _ -> writeMem(emptyList()); show("privacy") }
                .show()
        }
        body += btn("📱 Android App Settings", CARD) { try { startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + packageName))) } catch (_: Exception) { toast("App Settings খোলা যায়নি") } }
        body += btn("🛡 Permission Center", CARD) { show("permissions") }
        body += btn("← Settings", CARD) { show("settings") }
        return page(*body.toTypedArray())
    }

'''
once('''    private fun chooseAloTheme() {''', insert + '''    private fun chooseAloTheme() {''', "new Build 26 screens")

once('''    private var liveStatusText: TextView? = null

    private fun liveConversationView(): View {''',
     '''    private var liveStatusText: TextView? = null
    private var livePaused = false

    private fun liveConversationView(): View {''',
     "Live pause state")

once('''    private fun listen() {
        if (!live || busy) return''',
     '''    private fun listen() {
        if (!live || busy || livePaused) return''',
     "Live pause guard")

once('''        if (!live || busy) return
        speechRetryCount = (speechRetryCount + 1).coerceAtMost(6)''',
     '''        if (!live || busy || livePaused) return
        speechRetryCount = (speechRetryCount + 1).coerceAtMost(6)''',
     "Live retry pause guard")

once('''        ui.postDelayed({ if (live && !busy) listen() }, delayMs)''',
     '''        ui.postDelayed({ if (live && !busy && !livePaused) listen() }, delayMs)''',
     "Live retry pause guard callback")

once('''            override fun onDone(id: String?) { if (id == "last" && live && !busy) ui.post { listen() } }''',
     '''            override fun onDone(id: String?) { if (id == "last" && live && !busy && !livePaused) ui.post { listen() } }''',
     "Live TTS resume pause guard")

once('''        root.addView(btn("📺  Live Screen Share",CARD){if(gl)shareScreen() else toast("আগে Live Conversation শুরু করো")},LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })''',
     '''        root.addView(btn("⏸ / ▶  Voice Pause / Resume",CARD){
            if (gl) toast("Gemini Live session-এ আলাদা pause সমর্থিত নয়; Stop করে আবার Start করো")
            else if (live) {
                livePaused = !livePaused
                if (livePaused) { try { sr?.cancel() } catch (_: Exception) {}; liveStatusText?.text = "Ⅱ ভয়েস সাময়িক বিরতিতে" }
                else { liveStatusText?.text = "● আবার শুনছি…"; listen() }
            } else toast("আগে Live Conversation শুরু করো")
        },LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })
        root.addView(btn("↻  Voice Reconnect",CARD){
            if (gl) { toggleGLive(); ui.postDelayed({ toggleGLive() },700) }
            else if (live) { try { sr?.cancel() } catch (_: Exception) {}; ui.postDelayed({ if (live && !livePaused) listen() },400) }
            else toggleLive()
        },LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })
        root.addView(btn("📺  Live Screen Share",CARD){if(gl)shareScreen() else toast("আগে Live Conversation শুরু করো")},LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })''',
     "Live pause and reconnect controls")

p.write_text(s, encoding="utf-8")
print("Build 26 additive feature patch applied.")
