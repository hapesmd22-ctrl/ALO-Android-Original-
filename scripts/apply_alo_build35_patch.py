#!/usr/bin/env python3
from pathlib import Path
import re

root=Path("app/src/main/java/com/alo/app")
main=root/"AloV6.kt"
s=main.read_text(encoding="utf-8")

# Replace the crash-prone dashboard with isolated, non-fatal probes.
pattern=r"    private fun systemHealthView\(\): View \{.*?(?=\n    private fun |\Z)"
m=re.search(pattern,s,re.S)
if not m:
    raise SystemExit("Build35: systemHealthView method not found")
health=r'''
    private fun systemHealthView(): View {
        val body = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(14), dp(12), dp(14), dp(18))
            setBackgroundColor(Color.TRANSPARENT)
        }
        fun safe(label: String, fallback: String = "তথ্য পাওয়া যায়নি", probe: () -> String): String =
            try { probe().takeIf { it.isNotBlank() } ?: fallback } catch (_: Throwable) { fallback }
        fun statusCard(title: String, detail: String, state: String = "পরীক্ষা সম্পন্ন"): View =
            card().apply {
                addView(tv(title, 15f, TX, true))
                addView(tv(detail, 12f, MUT).apply { setPadding(0, dp(5), 0, 0) })
                addView(tv("● " + state, 11f, 0xFF65D6A5.toInt(), true)
                    .apply { setPadding(0, dp(7), 0, 0) })
            }
        body.addView(tv("📊 ALO SYSTEM HEALTH", 23f, TX, true))
        body.addView(tv("প্রতিটি পরীক্ষা আলাদাভাবে চলে; একটি পরীক্ষা ব্যর্থ হলেও ড্যাশবোর্ড বন্ধ হবে না।", 12f, MUT))
        val network = safe("network") {
            val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as? android.net.ConnectivityManager
                ?: return@safe "নেটওয়ার্ক সার্ভিস পাওয়া যায়নি"
            val active = cm.activeNetwork
            val caps = active?.let { cm.getNetworkCapabilities(it) }
            if (caps?.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) == true)
                "ইন্টারনেট capability পাওয়া গেছে; API response আলাদাভাবে যাচাই করা হয়নি"
            else "সক্রিয় নেটওয়ার্কে Internet capability পাওয়া যায়নি"
        }
        body.addView(statusCard("🌐 Network", network))
        val provider = safe("provider") {
            val gemini = runCatching { AloSecretStore.get(this, p, "key").orEmpty().isNotBlank() }.getOrDefault(false)
            val groq = runCatching { AloSecretStore.get(this, p, "groq").orEmpty().isNotBlank() }.getOrDefault(false)
            "Gemini key: " + (if (gemini) "সংরক্ষিত" else "নেই") +
                " · Groq key: " + (if (groq) "সংরক্ষিত" else "নেই") +
                " · key থাকা মানেই API সংযোগ সফল নয়"
        }
        body.addView(statusCard("🧠 AI Provider Setup", provider))
        val mic = safe("microphone") {
            if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED)
                "মাইক্রোফোন অনুমতি দেওয়া আছে" else "মাইক্রোফোন অনুমতি দেওয়া নেই"
        }
        body.addView(statusCard("🎙 Microphone Permission", mic))
        val voice = safe("voice") {
            when { gl -> "Gemini Live session flag সক্রিয়"; live -> "Speech recognition session সক্রিয়"; else -> "বর্তমানে Live session সক্রিয় নয়" }
        }
        body.addView(statusCard("◉ Live Conversation", voice))
        val accessibility = safe("accessibility") {
            val enabled = Settings.Secure.getString(contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES).orEmpty()
            if (enabled.contains(packageName, true)) "ALO accessibility service enabled তালিকায় আছে"
            else "ALO accessibility service enabled তালিকায় নেই"
        }
        body.addView(statusCard("♿ Accessibility", accessibility))
        val taskText = safe("agent task") {
            val task = AloAgentTasks.current()
            task?.let { it.title + " · " + it.state + " · " + it.progress + "%" } ?: "বর্তমানে কোনো Agent task record নেই"
        }
        body.addView(statusCard("🧭 Agent Task", taskText))
        val memory = safe("memory") {
            val runtime = Runtime.getRuntime()
            val used = (runtime.totalMemory() - runtime.freeMemory()) / (1024 * 1024)
            val max = runtime.maxMemory() / (1024 * 1024)
            "প্রক্রিয়ার আনুমানিক heap ব্যবহার: " + used + " MB / " + max + " MB"
        }
        body.addView(statusCard("⚡ App Memory", memory))
        body.addView(btn("↻ অবস্থা আবার পরীক্ষা করো", AC) { show("health") }, lp(8))
        body.addView(btn("⚙️ Permission Center", CARD) { show("permissions") }, lp(5))
        body.addView(btn("← Settings", CARD) { show("settings") }, lp(5))
        return try { page(*Array(body.childCount) { body.getChildAt(it) }) }
        catch (_: Throwable) {
            ScrollView(this).apply { addView(body) }
        }
    }
'''
s=s[:m.start()]+health+s[m.end():]

# Replace the dashboard route with a last-resort error boundary as well.
route='''"health" -> systemHealthView()'''
if route not in s:
    raise SystemExit("Build35: health route not found")
s=s.replace(route, '''"health" -> try { systemHealthView() } catch (_: Throwable) { LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(16), dp(16), dp(16))
            addView(tv("System Health সাময়িকভাবে লোড করা যায়নি", 17f, TX, true))
            addView(tv("অন্য ফিচারগুলো ব্যবহার করা যাবে। আবার চেষ্টা করো অথবা Settings থেকে ফিরে এসো।", 13f, MUT))
            addView(btn("↻ আবার চেষ্টা", AC) { show("health") })
            addView(btn("← Settings", CARD) { show("settings") })
        } }''',1)

# Make the 3D office scene and the wallpaper use one live state source; remove the separate numeric panel.
s=s.replace('''        val metrics=tv("",13f,0xFF62E7B2.toInt(),true).apply{setPadding(dp(10),dp(10),dp(10),dp(10));background=bg(CARD,12)}
        root.addView(metrics,lp(7))''','''        val ambient=tv("একই ALO অফিস পরিবেশ · রুমের চরিত্রের অবস্থা বাস্তব Agent activity অনুযায়ী বদলায়",12f,MUT,true)
            .apply { setPadding(dp(10),dp(8),dp(10),dp(8)); background=bg(CARD,12) }
        root.addView(ambient,lp(7))''',1)
s=s.replace('''                val working=agents.count{it.state=="working"};val done=agents.count{it.state=="completed"};val failed=agents.count{it.state=="failed"}
                metrics.text="মোট নিবন্ধিত: ${agents.size}  ·  এখন কাজ করছে: $working  ·  সম্পন্ন: $done  ·  ব্যর্থ: $failed"
                scene.setAgentStates(agents);roomList.removeAllViews()''','''                scene.setAgentStates(agents)
                roomList.removeAllViews()''',1)
# Keep the ambient panel descriptive, never a fabricated progress counter.
if 'metrics.text=' in s:
    raise SystemExit("Build35: old office counter remains")

# Install a theme-aware animated office atmosphere behind transparent sections.
anchor='''        AloAgentTasks.initialize(applicationContext)'''
if s.count(anchor)!=1:
    raise SystemExit("Build35: app initialization anchor mismatch")
s=s.replace(anchor,anchor+'''
        runCatching { window.decorView.background = AloOfficeWallpaperDrawable(this) }
''',1)

main.write_text(s,encoding="utf-8")
print("Build 35 dashboard crash guards and shared office atmosphere applied.")
