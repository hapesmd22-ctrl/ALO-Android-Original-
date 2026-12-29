from pathlib import Path
root=Path("app/src/main/java/com/alo/app")
main_path=root/"AloV6.kt"
s=main_path.read_text(encoding="utf-8")
def once(old,new,label):
 global s
 if s.count(old)!=1: raise SystemExit("Build 41 "+label+" anchor mismatch: "+str(s.count(old)))
 s=s.replace(old,new,1)
once('''        ,AloTheme("42 · Midnight Purple Luxe", 0xFF090817.toInt(), 0xFF1D1738.toInt(), 0xFFAA83FF.toInt(), 0xFFE2D7FF.toInt())
    )''','''        ,AloTheme("42 · Midnight Purple Luxe", 0xFF090817.toInt(), 0xFF1D1738.toInt(), 0xFFAA83FF.toInt(), 0xFFE2D7FF.toInt())
        ,AloTheme("43 · ARCHER Neon Glass", 0xFF050914.toInt(), 0xFF111B31.toInt(), 0xFF55D8FF.toInt(), 0xFFB9DDF4.toInt())
    )''',"theme")
once('''        if (!p.contains("alo_theme")) {
            val midnight = aloThemes.indexOfFirst { it.name.contains("Midnight Purple Luxe") }
            if (midnight >= 0) p.edit().putInt("alo_theme", midnight).apply()
        }
        AloAgentTasks.initialize(applicationContext)''','''        if (!p.contains("alo_theme")) {
            val midnight = aloThemes.indexOfFirst { it.name.contains("Midnight Purple Luxe") }
            if (midnight >= 0) p.edit().putInt("alo_theme", midnight).apply()
        }
        if (!p.getBoolean("build41_neon_theme_applied", false)) {
            val neon = aloThemes.indexOfFirst { it.name.contains("ARCHER Neon Glass") }
            if (neon >= 0) p.edit().putInt("alo_theme", neon).putBoolean("build41_neon_theme_applied", true).apply()
        }
        AloAgentTasks.initialize(applicationContext)''',"theme migration")
start=s.index("    private fun liveConversationView(): View {")
end=s.index("    private fun premiumSettingsView(): View {",start)
new_live = '''    private fun liveConversationView(): View {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(18), dp(14), dp(18), dp(18))
            setBackgroundColor(Color.TRANSPARENT)
        }
        root.addView(tv("◉  ALO LIVE INTELLIGENCE", 12f, AC, true).apply { gravity = Gravity.CENTER; letterSpacing = .16f }, lp(4))
        root.addView(tv("সরাসরি কথা বলো", 25f, TX, true).apply { gravity = Gravity.CENTER; textAlignment = View.TEXT_ALIGNMENT_CENTER }, lp(4))
        root.addView(tv("ভয়েস, কথোপকথন ও ফোন-অ্যাকশন একই জায়গায়", 12f, MUT).apply { gravity = Gravity.CENTER; textAlignment = View.TEXT_ALIGNMENT_CENTER }, lp(6))
        val orbPanel = card().apply {
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(mixColor(AC, Color.WHITE, .14f), CARD, mixColor(BG, AC, .18f))).apply {
                cornerRadius = dp(28).toFloat()
                setStroke(dp(1), mixColor(AC, Color.WHITE, .48f))
            }
            addView(heroOrb(), LinearLayout.LayoutParams(-1, dp(220)))
            addView(tv("●  " + if (gl) "LIVE CONNECTED" else if (live) "LISTENING" else "READY TO CONNECT", 11f,
                if (gl || live) 0xFF69E6C0.toInt() else MUT, true).apply { gravity = Gravity.CENTER; setPadding(0, 0, 0, dp(12)) })
        }
        root.addView(orbPanel, lp(8))
        liveStatusText = tv(when { gl -> "● লাইভ সংযুক্ত"; live -> "● ভয়েস ইনপুট চালু"; else -> "● কথোপকথনের জন্য প্রস্তুত" },
            13f, if (gl || live) 0xFF69E6C0.toInt() else MUT, true).apply { gravity = Gravity.CENTER; setPadding(0, dp(5), 0, dp(10)) }
        root.addView(liveStatusText)
        liveBtn = btn(if (gl || live) "⏹  Live Conversation বন্ধ করো" else "🎙  Live Conversation শুরু করো", AC) {
            toggleLive()
            ui.postDelayed({
                liveStatusText?.text = when { gl -> "● লাইভ সংযুক্ত"; live -> "● শুনছি… কথা বলো"; else -> "● কথোপকথন বন্ধ" }
                liveBtn?.text = if (gl || live) "⏹  Live Conversation বন্ধ করো" else "🎙  আবার শুরু করো"
            }, 350)
        }.apply { textSize = 16f; setPadding(dp(14), dp(17), dp(14), dp(17)) }
        root.addView(liveBtn, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8) })
        val transcript = card().apply {
            addView(tv("✦  RECENT CONVERSATION", 11f, AC, true))
            val recent = chat.takeLast(6)
            if (recent.isEmpty()) addView(tv("এখনো কোনো কথোপকথন নেই। Live শুরু করে কথা বলো।", 12f, MUT).apply { setPadding(0, dp(7), 0, dp(2)) })
            else recent.forEach { message ->
                addView(tv((if (message.r == "user") "তুমি  ·  " else "ALO  ·  ") + message.t.take(220), 12f,
                    if (message.r == "user") TX else MUT).apply { setPadding(0, dp(6), 0, dp(2)) })
            }
        }
        root.addView(transcript, lp(8))
        root.addView(btn("⏸ / ▶  Voice Pause / Resume", CARD) {
            if (gl) toast("Gemini Live session-এ আলাদা pause সমর্থিত নয়; Stop করে আবার Start করো")
            else if (live) {
                livePaused = !livePaused
                if (livePaused) { try { sr?.cancel() } catch (_: Exception) {}; liveStatusText?.text = "Ⅱ ভয়েস সাময়িক বিরতিতে" }
                else { liveStatusText?.text = "● আবার শুনছি…"; listen() }
            } else toast("আগে Live Conversation শুরু করো")
        }, lp(6))
        root.addView(btn("↻  Voice Reconnect", CARD) {
            if (gl) { toggleGLive(); ui.postDelayed({ toggleGLive() }, 700) }
            else if (live) { try { sr?.cancel() } catch (_: Exception) {}; ui.postDelayed({ if (live && !livePaused) listen() }, 400) }
            else toggleLive()
        }, lp(6))
        root.addView(btn("▣  Live Screen Share", CARD) { if (gl) shareScreen() else toast("আগে Gemini Live Conversation শুরু করো") }, lp(6))
        root.addView(btn("⚙️  Voice & Privacy Settings", CARD) { show("settings") }, lp(6))
        root.addView(tv("মাইক্রোফোন, স্ক্রিন শেয়ার ও ফোন-অ্যাকশন Android permission অনুযায়ী কাজ করবে।", 10.5f, MUT).apply {
            gravity = Gravity.CENTER; textAlignment = View.TEXT_ALIGNMENT_CENTER; setPadding(0, dp(9), 0, 0)
        })
        return ScrollView(this).apply { isFillViewport = true; addView(root) }
    }

'''
s=s[:start]+new_live+s[end:]
main_path.write_text(s,encoding="utf-8")
core_path=root/"AloIntelligenceCore.kt"
core=core_path.read_text(encoding="utf-8")
anchor='''        "chat" to "chat", "চ্যাট" to "chat", "কথোপকথন" to "chat",
        "history" to "history",'''
replacement='''        "chat" to "chat", "চ্যাট" to "chat", "কথোপকথন" to "chat",
        "live" to "live", "লাইভ" to "live", "live conversation" to "live", "সরাসরি কথা" to "live",
        "history" to "history",'''
if core.count(anchor)!=1: raise SystemExit("Build 41 Live resolver anchor mismatch")
core_path.write_text(core.replace(anchor,replacement,1),encoding="utf-8")
gradle=Path("app/build.gradle.kts")
g=gradle.read_text(encoding="utf-8")
if g.count("versionCode = 51")!=1 or g.count('versionName = "40.0-Personal-Intelligence-Reliability"')!=1: raise SystemExit("Unexpected Build 40 metadata")
g=g.replace("versionCode = 51","versionCode = 52",1).replace('versionName = "40.0-Personal-Intelligence-Reliability"','versionName = "41.0-Neon-Live-Agent-Experience"',1)
gradle.write_text(g,encoding="utf-8")
print("Build 41 Live route, neon theme and Live UI applied")
