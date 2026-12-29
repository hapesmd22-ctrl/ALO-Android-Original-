from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
def once(a,b,label):
 global s
 n=s.count(a)
 if n!=1: raise SystemExit(f"{label} anchor mismatch: {n}")
 s=s.replace(a,b,1)

once("""        background = bg(c, 19)
        gravity = Gravity.CENTER""","""        background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
            intArrayOf(mixColor(c, Color.WHITE, .16f), c, mixColor(c, BG, .16f))).apply {
            cornerRadius = dp(20).toFloat()
            setStroke(dp(1), mixColor(c, Color.WHITE, .34f))
        }
        gravity = Gravity.CENTER""","premium action button")
once("""            intArrayOf(mixColor(AC, Color.WHITE, 0.13f), mixColor(CARD, AC, 0.18f), CARD, mixColor(BG, Color.BLACK, 0.12f))).apply {
            cornerRadius = dp(24).toFloat()
            setStroke(dp(1), mixColor(AC, Color.WHITE, 0.42f))
        }
        elevation = dp(9).toFloat()
        translationZ = dp(1).toFloat()""","""            intArrayOf(mixColor(AC, Color.WHITE, .18f), mixColor(CARD, AC, .24f), CARD,
                mixColor(BG, AC, .08f), mixColor(BG, Color.BLACK, .14f))).apply {
            cornerRadius = dp(26).toFloat()
            setStroke(dp(1), mixColor(AC, Color.WHITE, .48f))
        }
        elevation = dp(8).toFloat()
        translationZ = dp(1).toFloat()""","unified glass card")

once("""        l.addView(View(this).apply {
            background = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(0x0048D8FF, mixColor(AC, 0xFFB6A0FF.toInt(), .28f), AC, mixColor(AC, 0xFFB6A0FF.toInt(), .28f), 0x0048D8FF))
            alpha = .92f
        }, LinearLayout.LayoutParams(-1, dp(2)).apply { bottomMargin = dp(7) })
        v.forEach { l.addView(it, lp()) }
        return ScrollView(this).apply {""","""        l.addView(View(this).apply {
            background = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(0x0048D8FF, mixColor(AC, 0xFFB6A0FF.toInt(), .28f), AC, mixColor(AC, 0xFFB6A0FF.toInt(), .28f), 0x0048D8FF))
            alpha = .92f
        }, LinearLayout.LayoutParams(-1, dp(2)).apply { bottomMargin = dp(7) })
        if (currentScreen == "settings" && v.isNotEmpty()) {
            l.addView(v[0], lp(0))
            var group: LinearLayout? = null
            fun openGroup(title: String) {
                group = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(dp(11), dp(11), dp(11), dp(12))
                    background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                        intArrayOf(mixColor(CARD, AC, .20f), mixColor(BG, CARD, .12f), mixColor(CARD, AC, .10f))).apply {
                        cornerRadius = dp(25).toFloat()
                        setStroke(dp(1), mixColor(AC, Color.WHITE, .28f))
                    }
                    elevation = dp(3).toFloat()
                    addView(tv(title, 14f, AC, true).apply {
                        setPadding(dp(5), dp(2), dp(5), dp(8)); letterSpacing = .025f
                    })
                }
                l.addView(group, lp(12))
            }
            val sectionTitles = setOf("অ্যাকাউন্ট ও নিরাপত্তা", "API ও ডেভেলপার কী", "ফোন পারমিশন ও All-Agent", "ভয়েস ও ব্যক্তিত্ব", "স্মৃতি, ডেটা ও অ্যাপ")
            v.drop(1).forEach { child ->
                val heading = (child as? TextView)?.text?.toString()
                if (heading in sectionTitles) openGroup(heading!!)
                else {
                    if (group == null) openGroup("দ্রুত নিয়ন্ত্রণ ও অভিজ্ঞতা")
                    group!!.addView(child, lp(7))
                }
            }
        } else if (currentScreen == "home" && v.size > 1) {
            var group: LinearLayout? = null
            fun openHomeGroup(title: String) {
                group = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(dp(10), dp(10), dp(10), dp(11))
                    background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                        intArrayOf(mixColor(CARD, AC, .17f), mixColor(BG, CARD, .10f))).apply {
                        cornerRadius = dp(24).toFloat()
                        setStroke(dp(1), mixColor(AC, Color.WHITE, .24f))
                    }
                    addView(tv(title, 14f, AC, true).apply { setPadding(dp(5), dp(1), dp(5), dp(7)) })
                }
                l.addView(group, lp(10))
            }
            v.forEachIndexed { index, child ->
                val heading = (child as? TextView)?.text?.toString()
                if (heading == "⚡ দ্রুত অ্যাকশন" || heading == "✧ আলোর মুড বেছে নাও") openHomeGroup(heading!!)
                else if (index <= 6 || heading == "Background footage: Çağrı KANMAZ · Pexels")
                    l.addView(child, lp(if (index == 0) 0 else 8))
                else {
                    if (group == null) openHomeGroup("তোমার ALO অভিজ্ঞতা")
                    group!!.addView(child, lp(6))
                }
            }
        } else v.forEach { l.addView(it, lp()) }
        return ScrollView(this).apply {""","cohesive section layout")
once("""            setPadding(dp(16), dp(14), dp(16), dp(24))
            setBackgroundColor(Color.TRANSPARENT)
        }
        l.addView(View(this).apply {""","""            setPadding(dp(16), dp(14), dp(16), dp(24))
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                intArrayOf(0x123B82B8, 0x003B82B8, 0x102D1F66)).apply { cornerRadius = dp(18).toFloat() }
        }
        l.addView(View(this).apply {""","ambient page canvas")
p.write_text(s,encoding="utf-8")
g=Path("app/build.gradle.kts"); t=g.read_text(encoding="utf-8")
if t.count("versionCode = 57")!=1 or t.count('versionName = "46.0-Premium-Experience"')!=1:
 raise SystemExit("Unexpected Build46 version; refusing unsafe update")
t=t.replace("versionCode = 57","versionCode = 58",1).replace('versionName = "46.0-Premium-Experience"','versionName = "47.0-Cohesive-Premium-Experience"',1)
g.write_text(t,encoding="utf-8")
print("Build47 cohesive premium UI patch applied")

# Re-trigger Build 47 after correcting workflow step structure.
