#!/usr/bin/env python3
"""ALO Build 25 additive UI patch."""
from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
def once(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f"Build 25 {label}: expected one anchor, found {n}; refusing patch")
 s=s.replace(old,new,1)
once('''        ,AloTheme("41 · Spectrum Glass 12", 0xFF101426.toInt(), 0xFF27304A.toInt(), 0xFF8BE9FF.toInt(), 0xFFE7D8FF.toInt())
    )''','''        ,AloTheme("41 · Spectrum Glass 12", 0xFF101426.toInt(), 0xFF27304A.toInt(), 0xFF8BE9FF.toInt(), 0xFFE7D8FF.toInt())
        ,AloTheme("42 · Midnight Purple Luxe", 0xFF090817.toInt(), 0xFF1D1738.toInt(), 0xFFAA83FF.toInt(), 0xFFE2D7FF.toInt())
    )''',"append theme")
once('''        p = getSharedPreferences("alo", MODE_PRIVATE)
        AloAgentTasks.initialize(applicationContext)''','''        p = getSharedPreferences("alo", MODE_PRIVATE)
        if (!p.contains("alo_theme")) {
            val midnight = aloThemes.indexOfFirst { it.name.contains("Midnight Purple Luxe") }
            if (midnight >= 0) p.edit().putInt("alo_theme", midnight).apply()
        }
        AloAgentTasks.initialize(applicationContext)''',"theme default")
a=s.index("    private fun nav(): View {")
b=s.index("\n    private fun show(t: String) {",a)
s=s[:a]+'''    private fun nav(): View {
        val n = LinearLayout(this).apply {
            gravity = Gravity.CENTER
            background = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(mixColor(CARD, AC, .24f), BG)).apply {
                setCornerRadii(floatArrayOf(dp(22).toFloat(), dp(22).toFloat(), dp(22).toFloat(), dp(22).toFloat(), 0f, 0f, 0f, 0f))
                setStroke(dp(1), mixColor(AC, Color.WHITE, .28f))
            }
            setPadding(dp(4), dp(6), dp(4), dp(8)); elevation = dp(16).toFloat()
        }
        fun item(e: String,l: String,t: String,liveItem: Boolean=false) {
            val active=currentScreen==t || (t=="settings" && currentScreen=="premium")
            val v=tv("$e\\n$l",if(liveItem)11f else 10.5f,if(active)Color.WHITE else 0xFFB8A9D9.toInt(),active).apply {
                gravity=Gravity.CENTER; setPadding(dp(2),dp(5),dp(2),dp(5))
                if(active){background=bg(if(liveItem)0xFF7044C8.toInt() else 0xFF4A3478.toInt(),15);elevation=dp(8).toFloat()}
                if(liveItem) background=bg(if(active)0xFF7044C8.toInt() else AC,18)
                setOnClickListener { playUiClick();performHapticFeedback(android.view.HapticFeedbackConstants.VIRTUAL_KEY);animateTap(this);show(t) }
            }
            n.addView(v,LinearLayout.LayoutParams(0,dp(54),if(liveItem)1.12f else 1f))
        }
        item("🏠","হোম","home");item("💬","চ্যাট","chat");item("◉","লাইভ","live",true);item("🕘","হিস্ট্রি","history");item("⚙️","সেটিংস","settings")
        return n
    }
''' + s[b:]
once('''        val screen = when (destination) { "auth" -> authView(); "chat" -> chatView(); "history" -> historyView(); "settings" -> settingsView(); "voices" -> voiceStudioView(); "permissions" -> permissionHubView(); "studio" -> studioView(); "videos" -> videoGalleryView(); "office" -> liveOfficeView(); else -> homeView() }''','''        val screen = when (destination) { "auth" -> authView(); "chat" -> chatView(); "live" -> liveConversationView(); "premium" -> premiumSettingsView(); "history" -> historyView(); "settings" -> settingsView(); "voices" -> voiceStudioView(); "permissions" -> permissionHubView(); "studio" -> studioView(); "videos" -> videoGalleryView(); "office" -> liveOfficeView(); else -> homeView() }''',"screen routes")
once('''        val talk = btn("🎤 আলোর সাথে কথা বলো") { show("chat"); listen() }.apply { textSize = 17f; setPadding(dp(14), dp(18), dp(14), dp(18)); background = bg(AC, 24) }''','''        val talk = btn("◉  Live Conversation শুরু করো") { show("live") }.apply { textSize = 17f; setPadding(dp(14), dp(18), dp(14), dp(18)); background = bg(AC, 24) }''',"home live entry")
once('''        liveBtn = btn(if (live) "🔴 লাইভ" else "📞 লাইভ", CARD) { toggleLive() }
        top.addView(liveBtn, rlp())
        top.addView(btn("📺", CARD) { shareScreen() }, rlp())
        top.addView(btn("➕", CARD) { pickAttachment() })''','''        top.addView(btn("➕", CARD) { pickAttachment() })''',"chat header separation")
once('''        micBtn = btn("🎤") { listen() }
        bar.addView(micBtn)
        l.addView(bar)''','''        l.addView(bar)''',"chat composer separation")
once('''        if (chat.size == ctx) bubble("model", "হ্যালো! আমি আলো ✨ মাইকে ট্যাপ করে কথা বলো, বা লাইভ চালু করো।")''','''        if (chat.size == ctx) bubble("model", "হ্যালো! আমি আলো ✨ লিখে চ্যাট করো। সরাসরি কথা বলতে নিচের Live সেকশন খোলো।")''',"chat welcome")
anchor='''    private fun pickAttachment() {'''
insert='''    private var liveStatusText: TextView? = null

    private fun liveConversationView(): View {
        val root=LinearLayout(this).apply { orientation=LinearLayout.VERTICAL;gravity=Gravity.CENTER_HORIZONTAL;setPadding(dp(20),dp(18),dp(20),dp(20));setBackgroundColor(Color.TRANSPARENT) }
        root.addView(tv("◉  LIVE CONVERSATION",12f,AC,true).apply { gravity=Gravity.CENTER;letterSpacing=.12f },lp(5))
        root.addView(tv("আলোর সঙ্গে সরাসরি কথা বলো",23f,TX,true).apply { gravity=Gravity.CENTER;textAlignment=View.TEXT_ALIGNMENT_CENTER },lp(5))
        root.addView(tv("লাইভ ভয়েসের জন্য আলাদা জায়গা · চ্যাটের লেখা ও ইতিহাস আলাদা থাকবে",13f,MUT).apply { gravity=Gravity.CENTER;textAlignment=View.TEXT_ALIGNMENT_CENTER },lp(10))
        root.addView(heroOrb(),LinearLayout.LayoutParams(-1,dp(205)))
        liveStatusText=tv(when { gl->"● লাইভ সংযুক্ত";live->"● ভয়েস ইনপুট চালু";else->"● কথোপকথনের জন্য প্রস্তুত" },14f,if(gl||live)0xFF65D6A5.toInt() else MUT,true).apply { gravity=Gravity.CENTER;setPadding(0,dp(8),0,dp(14)) }
        root.addView(liveStatusText)
        liveBtn=btn(if(gl||live)"⏹  লাইভ কথোপকথন বন্ধ করো" else "🎙  লাইভ কথোপকথন শুরু করো",AC) {
            toggleLive()
            ui.postDelayed({
                liveStatusText?.text=when { gl->"● লাইভ সংযুক্ত";live->"● শুনছি… কথা বলো";else->"● কথোপকথন বন্ধ" }
                liveBtn?.text=if(gl||live)"⏹  লাইভ কথোপকথন বন্ধ করো" else "🎙  আবার শুরু করো"
            },350)
        }.apply { textSize=16f;setPadding(dp(14),dp(16),dp(14),dp(16)) }
        root.addView(liveBtn,LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })
        root.addView(btn("📺  Live Screen Share",CARD){if(gl)shareScreen() else toast("আগে Live Conversation শুরু করো")},LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })
        root.addView(btn("⚙️  Voice Settings",CARD){show("settings")},LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(8) })
        root.addView(tv("লাইভ বন্ধ করলে চ্যাটের সংরক্ষিত বার্তা মুছে যাবে না।",11f,MUT).apply { gravity=Gravity.CENTER;textAlignment=View.TEXT_ALIGNMENT_CENTER;setPadding(0,dp(8),0,0) })
        return ScrollView(this).apply { isFillViewport=true;addView(root) }
    }

    private fun premiumSettingsView(): View {
        val theme=aloThemes[p.getInt("alo_theme",0).coerceIn(0,aloThemes.lastIndex)]
        val wallpaper=when(p.getString("alo_wallpaper","stars")){"nebula"->"Nebula Cloud";"aurora"->"Aurora Lights";"ocean"->"Deep Ocean";"sunset"->"Sunset Glow";"graphite"->"Graphite Minimal";"glass"->"Aqua Glass + Maroon";"maroon"->"Deep Maroon Crystal";else->"Cosmic Moving Stars"}
        fun premiumCard(title:String,detail:String,action:()->Unit):View=card().apply {
            background=GradientDrawable(GradientDrawable.Orientation.TL_BR,intArrayOf(mixColor(AC,Color.WHITE,.12f),mixColor(CARD,AC,.16f),CARD)).apply { cornerRadius=dp(23).toFloat();setStroke(dp(1),mixColor(AC,Color.WHITE,.35f)) }
            addView(tv(title,16f,TX,true));addView(tv(detail,12f,MUT).apply { setPadding(0,dp(5),0,dp(8)) });addView(tv("পরিবর্তন করো  →",12f,AC,true))
            setOnClickListener { playUiClick();action() }
        }
        return page(tv("✦  ALO PREMIUM SETTINGS",23f,TX,true),tv("থিম, ডিসপ্লে ও ব্যক্তিগত অভিজ্ঞতার নিয়ন্ত্রণ",13f,MUT),
            premiumCard("🎨  Premium Theme Gallery","বর্তমান: ${theme.name} · ${aloThemes.size}টি থিম",{chooseAloTheme()}),
            premiumCard("🌌  Premium Wallpaper","বর্তমান: $wallpaper · ভিডিও ও স্থির ব্যাকগ্রাউন্ড",{chooseAloWallpaper()}),
            premiumCard("✨  Display & Motion","স্ক্রিনের রং, ব্যাকগ্রাউন্ড, অ্যানিমেশন ও নেভিগেশন",{show("videos")}),
            premiumCard("🎙  Premium Voice Studio","ভয়েস প্রোফাইল, কণ্ঠের গতি ও ব্যক্তিত্ব",{show("voices")}),
            premiumCard("🛡  Permission & Privacy Center","প্রতিটি অনুমতি ও নিরাপত্তা নিয়ন্ত্রণ",{show("permissions")}),
            premiumCard("⚙️  All App Settings","API, অ্যাকাউন্ট, স্মৃতি ও আগের সব সেটিংস অপরিবর্তিত",{show("settings")}),
            btn("← মূল Settings-এ ফিরে যাও",CARD){show("settings")})
    }

'''
once(anchor,insert+anchor,"insert dedicated screens")
once('''            row("থিম ডিজাইন · " + aloThemes.size + "টি প্রিমিয়াম থিম", themeName + " · রং, টাইপোগ্রাফি, মোশন ও টাচ ইফেক্ট") { chooseAloTheme() },''','''            row("✦ Premium Settings", "থিম, ডিসপ্লে, ভয়েস ও প্রিমিয়াম অভিজ্ঞতার আলাদা নিয়ন্ত্রণ") { show("premium") },
            row("থিম ডিজাইন · " + aloThemes.size + "টি প্রিমিয়াম থিম", themeName + " · রং, টাইপোগ্রাফি, মোশন ও টাচ ইফেক্ট") { chooseAloTheme() },''',"premium settings entry")
p.write_text(s,encoding="utf-8")
print("Build 25 additive UI patch applied.")

# Trigger Build 25 CI after registration on the default branch.
