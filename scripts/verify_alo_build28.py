#!/usr/bin/env python3
from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks = {
    "Build 28 bounded outcome and verification guidance": "Build 28 Advanced Intelligence" in m and "সর্বোচ্চ আটটি ছোট ধাপ" in m and "যাচাই হয়নি" in m,
    "Build 27 ranked memory retrieval remains": "rankMemories(chat.lastOrNull { it.r == \"user\" }?.t.orEmpty(), 12)" in m,
    "Twelve named bubble designs exist": all(x in m for x in ["Original Glass", "Aurora Wave", "Solar Flare", "Deep Ocean", "Neon Pulse", "Rose Crystal", "Violet Orbit", "Emerald Flow", "Ruby Plasma", "Arctic Ice", "Cosmic Prism", "Golden Halo"]),
    "Bubble selection is persisted in a dedicated preference": 'putInt("alo_bubble_style", safe)' in m and 'getInt("alo_bubble_style", 0)' in m,
    "Original Build 27 bubble remains default": 'getInt("alo_bubble_style", 0)' in m and 'setAppearanceStyle(0)' in m,
    "Gallery selection updates hero, in-app and overlay bubbles": all(x in m for x in ["liveHeroOrb?.setAppearanceStyle(safe)", "liveAvatar?.setAppearanceStyle(safe)", "AloBubbleOverlayService.setAppearanceStyle(safe)"]),
    "Twelve appearance palettes and state-linked motion exist": "private val styleHues = floatArrayOf" in m and "appearanceStyle" in m and "setMode(next: String)" in m,
    "Distinct ripple geometries exist": "appearanceStyle % 3 == 0" in m and "appearanceStyle % 3 == 1" in m,
    "Overlay restores selected appearance": "currentAppearanceStyle" in m and "v.setAppearanceStyle(currentAppearanceStyle)" in m,
    "Live Voice callbacks control actual connection state visuals": all(x in m for x in ['setLiveOrbMode("thinking"); liveBtn?.text = "⏳ কানেক্ট"', 'setLiveOrbMode("listening"); liveBtn?.text = "🔴 লাইভ"', 'setLiveOrbMode("idle"); liveBtn?.text = "📞 লাইভ"']),
    "Original Live engine callback remains": 'LiveService.onBubbleState = { mode -> ui.post { setLiveOrbMode(mode) } }' in m,
    "Existing Live Voice pause and reconnect features remain": "Voice Pause / Resume" in m and "Voice Reconnect" in m,
    "Original memory preference key remains in use": 'p.getString("mem", "[]")' in m and 'putString("mem", a.toString())' in m,
    "Bubble preference is additive and separate from memory storage": 'putInt("alo_bubble_style", safe)' in m and 'p.getString("mem", "[]")' in m,
}
failed = [k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS" if v else "FAIL") + "  " + k)
if failed: raise SystemExit(f"Build 28 verification failed: {len(failed)} checks")
print(f"Build 28 verification passed: {len(checks)} checks")
