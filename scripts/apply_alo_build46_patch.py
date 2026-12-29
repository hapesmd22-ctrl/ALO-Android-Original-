from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
def once(a,b,label):
 global s
 n=s.count(a)
 if n!=1: raise SystemExit(f"{label} anchor mismatch: {n}")
 s=s.replace(a,b,1)
once("""        background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
            intArrayOf(mixColor(CARD, Color.WHITE, 0.12f), CARD, mixColor(BG, Color.BLACK, 0.10f))).apply {
            cornerRadius = dp(22).toFloat()
            setStroke(dp(1), mixColor(AC, Color.WHITE, 0.32f))
        }
        elevation = dp(11).toFloat()
        translationZ = dp(2).toFloat()""","""        background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
            intArrayOf(mixColor(AC, Color.WHITE, 0.13f), mixColor(CARD, AC, 0.18f), CARD, mixColor(BG, Color.BLACK, 0.12f))).apply {
            cornerRadius = dp(24).toFloat()
            setStroke(dp(1), mixColor(AC, Color.WHITE, 0.42f))
        }
        elevation = dp(9).toFloat()
        translationZ = dp(1).toFloat()""","premium card")
once("""        v.forEach { l.addView(it, lp()) }
        return ScrollView(this).apply {""","""        l.addView(View(this).apply {
            background = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(0x0048D8FF, mixColor(AC, 0xFFB6A0FF.toInt(), .28f), AC, mixColor(AC, 0xFFB6A0FF.toInt(), .28f), 0x0048D8FF))
            alpha = .92f
        }, LinearLayout.LayoutParams(-1, dp(2)).apply { bottomMargin = dp(7) })
        v.forEach { l.addView(it, lp()) }
        return ScrollView(this).apply {""","shared page accent")
once("""                if(active){background=bg(if(liveItem)0xFF7044C8.toInt() else 0xFF4A3478.toInt(),15);elevation=dp(8).toFloat()}
                if(liveItem) background=bg(if(active)0xFF7044C8.toInt() else AC,18)""","""                if(active){
                    background=GradientDrawable(GradientDrawable.Orientation.TL_BR,
                        intArrayOf(mixColor(AC, Color.WHITE, .28f), mixColor(if(liveItem)0xFF7044C8.toInt() else 0xFF4A3478.toInt(), AC, .30f), mixColor(BG, AC, .32f))).apply {
                        cornerRadius=dp(16).toFloat(); setStroke(dp(1), mixColor(AC, Color.WHITE, .58f))
                    }
                    elevation=dp(7).toFloat(); translationZ=dp(2).toFloat()
                }
                if(liveItem && !active) background=bg(mixColor(AC, BG, .30f),18)""","nav glass")
once("""        val top = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(dp(16), 0, dp(16), dp(4)) }""","""        val top = LinearLayout(this).apply {
            gravity = Gravity.CENTER_VERTICAL; setPadding(dp(16), dp(8), dp(16), dp(8))
            background = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(mixColor(AC, BG, .48f), mixColor(CARD, AC, .16f), mixColor(AC, BG, .48f))).apply {
                cornerRadius = dp(20).toFloat(); setStroke(dp(1), mixColor(AC, Color.WHITE, .28f))
            }
            elevation = dp(4).toFloat()
        }""","chat header")
once("""        val bar = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(dp(12), dp(6), dp(12), dp(6)) }""","""        val bar = LinearLayout(this).apply {
            gravity = Gravity.CENTER_VERTICAL; setPadding(dp(10), dp(8), dp(10), dp(8))
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                intArrayOf(mixColor(CARD, AC, .22f), CARD)).apply { cornerRadius = dp(24).toFloat(); setStroke(dp(1), mixColor(AC, Color.WHITE, .34f)) }
            elevation = dp(5).toFloat()
        }""","chat composer")
once("""                cornerRadius = dp(28).toFloat()
                setStroke(dp(1), mixColor(AC, Color.WHITE, .48f))""","""                cornerRadius = dp(30).toFloat()
                setStroke(dp(1), mixColor(AC, Color.WHITE, .58f))""","live orb depth")
once("""        root.addView(tv("◉  ALO LIVE INTELLIGENCE", 12f, AC, true).apply { gravity = Gravity.CENTER; letterSpacing = .16f }, lp(4))""","""        root.addView(tv("◉  ALO LIVE INTELLIGENCE  ·  IMMERSIVE MODE", 11f, AC, true).apply {
            gravity = Gravity.CENTER; letterSpacing = .18f; setPadding(dp(12), dp(7), dp(12), dp(7))
            background = bg(mixColor(CARD, AC, .22f), 18)
        }, lp(4))""","live eyebrow")
once("""        val views = mutableListOf<View>(tv("🕘 কথোপকথনের ইতিহাস", 24f, TX, true),
            tv("পুরোনো আলাপ বেছে নিলে সেই জায়গা থেকে সম্পূর্ণ পরের কথাগুলো চ্যাটে খুলবে। আলো সেই আলাপের সাম্প্রতিক ৩০টি বার্তা প্রসঙ্গে নেবে।", 13f, MUT),""","""        val views = mutableListOf<View>(card().apply {
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                intArrayOf(mixColor(AC, Color.WHITE, .20f), mixColor(CARD, AC, .24f), CARD)).apply {
                cornerRadius = dp(26).toFloat(); setStroke(dp(1), mixColor(AC, Color.WHITE, .46f))
            }
            addView(tv("✦  YOUR CONVERSATION ARCHIVE", 10f, AC, true))
            addView(tv("🕘 কথোপকথনের ইতিহাস", 24f, TX, true).apply { setPadding(0, dp(5), 0, dp(2)) })
            addView(tv("পুরোনো আলাপ বেছে নিলে সেই জায়গা থেকে সম্পূর্ণ পরের কথাগুলো চ্যাটে খুলবে। আলো সেই আলাপের সাম্প্রতিক ৩০টি বার্তা প্রসঙ্গে নেবে।", 13f, MUT))
        },""","history hero")
once("""        return page(
            tv("⚙️ ALO Control Center", 25f, TX, true), tv("সব নিয়ন্ত্রণ এখন বিভাগ অনুযায়ী সাজানো", 13f, MUT),""","""        return page(
            card().apply {
                background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                    intArrayOf(mixColor(AC, Color.WHITE, .18f), mixColor(CARD, AC, .22f), CARD)).apply {
                    cornerRadius = dp(26).toFloat(); setStroke(dp(1), mixColor(AC, Color.WHITE, .48f))
                }
                addView(tv("✦  ALO PREMIUM CONTROL CENTER", 10f, AC, true))
                addView(tv("⚙️ ALO Control Center", 25f, TX, true).apply { setPadding(0, dp(5), 0, dp(2)) })
                addView(tv("সব নিয়ন্ত্রণ এখন বিভাগ অনুযায়ী সাজানো", 13f, MUT))
            },""","settings hero")
once("""            background=GradientDrawable(GradientDrawable.Orientation.TL_BR,intArrayOf(mixColor(AC,Color.WHITE,.12f),mixColor(CARD,AC,.16f),CARD)).apply { cornerRadius=dp(23).toFloat();setStroke(dp(1),mixColor(AC,Color.WHITE,.35f)) }""","""            background=GradientDrawable(GradientDrawable.Orientation.TL_BR,intArrayOf(mixColor(AC,Color.WHITE,.20f),mixColor(CARD,AC,.24f),CARD)).apply { cornerRadius=dp(25).toFloat();setStroke(dp(1),mixColor(AC,Color.WHITE,.48f)) }""","premium settings card")
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle.kts"); t=g.read_text(encoding="utf-8")
if t.count("versionCode = 56")!=1 or t.count('versionName = "45.0-Visual-Screen-Intelligence"')!=1: raise SystemExit("Unexpected Build45 version")
t=t.replace("versionCode = 56","versionCode = 57",1).replace('versionName = "45.0-Visual-Screen-Intelligence"','versionName = "46.0-Premium-Experience"',1)
g.write_text(t,encoding="utf-8")
print("Build46 premium UI patch applied")
