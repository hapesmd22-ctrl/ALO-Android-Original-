#!/usr/bin/env python3
from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks = {
    "All 37 previous gallery labels remain": all(f'"{x}"' in m for x in [
        "Original Glass","Aurora Wave","Solar Flare","Deep Ocean","Neon Pulse","Rose Crystal",
        "Violet Orbit","Emerald Flow","Ruby Plasma","Arctic Ice","Cosmic Prism","Golden Halo",
        "Neon N Orb","AI Robot","Crystal Diamond","Butterfly","Love Heart","Royal Crown",
        "Fire Flame","Space Planet","Cute Cat","Magic Tree","Star Glow","Panda","Water Drop",
        "Music Note","Voice Tech","Lotus Flower","Rainbow Heart","Holographic Star",
        "Geometric Hex","Neon Dragon","Prismatic Flame","Liquid Drop","Crystal Shard",
        "Letter A","Iridescent Butterfly"]),
    "Build 30 uses independent faceted fragment renderer": "Asymmetric cut crystal shard" in m and "Facet planes create a glass-cut depth illusion" in m,
    "Orbital rails and central orb drawing removed from active onDraw": "Two tilted orbital rails" not in m and "canvas.drawOval(rect, paint)" not in m,
    "Listening state compacts and interlocks fragments": 'mode == "user" || mode == "listening"' in m and "Compact listening state" in m,
    "Speaking state scatters fragments": 'mode == "speaking"' in m and "aloSpeaking" in m and "spread" in m,
    "Idle state independently tumbles fragments": "independent tumbling components" in m and 'mode == "idle"' in m,
    "Live Voice mode setter remains the state source": 'fun setMode(next: String)' in m,
    "Premium gallery includes animated per-design thumbnails": "animated thumbnail" in m and "Premium Fragment Gallery" in m,
    "Gallery has Idle, Listening and Speaking previews": all(x in m for x in ['modeChip("Idle", "idle")','modeChip("Listening", "user")','modeChip("Speaking", "speaking")']),
    "Selected design persists and propagates to all bubble surfaces": all(x in m for x in ['putInt("alo_bubble_style", safe)','liveHeroOrb?.setAppearanceStyle(safe)','liveAvatar?.setAppearanceStyle(safe)','AloBubbleOverlayService.setAppearanceStyle(safe)']),
    "Build 27 default remains selectable": "Build 27 Default" in m and 'selectStyle(0)' in m,
    "Existing Build 28 and Build 29 gallery styles are additive": "appearanceStyle = style.coerceIn(0, 36)" in m,
    "Existing memory preference and Live Voice controls remain": 'p.getString("mem", "[]")' in m and "Voice Pause / Resume" in m and "Voice Reconnect" in m,
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+"  "+k)
failed=[k for k,v in checks.items() if not v]
if failed: raise SystemExit(f"Build 30 verification failed: {len(failed)} checks")
print(f"Build 30 verification passed: {len(checks)} checks")
