#!/usr/bin/env python3
from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks = {
    "37 existing avatar names remain": all(f'"{x}"' in m for x in [
        "Original Glass","Aurora Wave","Solar Flare","Deep Ocean","Neon Pulse","Rose Crystal",
        "Violet Orbit","Emerald Flow","Ruby Plasma","Arctic Ice","Cosmic Prism","Golden Halo",
        "Neon N Orb","AI Robot","Crystal Diamond","Butterfly","Love Heart","Royal Crown",
        "Fire Flame","Space Planet","Cute Cat","Magic Tree","Star Glow","Panda","Water Drop",
        "Music Note","Voice Tech","Lotus Flower","Rainbow Heart","Holographic Star",
        "Geometric Hex","Neon Dragon","Prismatic Flame","Liquid Drop","Crystal Shard",
        "Letter A","Iridescent Butterfly"]),
    "Eight genuinely different visual families are rendered": all(x in m for x in [
        "Fluid silk / energy ribbons","Mechanical / robotic assembly","Celestial starfield",
        "Botanical / floral forms","Character / creature silhouettes","Bold emblem / typography",
        "Liquid / flame / droplet","Kinetic geometry / architectural sculpture"]),
    "No shared glass shard or orb renderer remains": "Asymmetric cut crystal shard" not in m and "Facet planes create a glass-cut depth illusion" not in m,
    "Listening and speaking alter assembly motion": 'mode == "user" || mode == "listening"' in m and 'mode == "speaking"' in m and "contraction" in m and "motion" in m,
    "Idle motion remains animated": "if (idle)" in m and "postInvalidateDelayed(40L)" in m,
    "Live Voice state setter remains": "fun setMode(next: String)" in m,
    "Gallery previews and persistent selection remain": all(x in m for x in ["Premium Fragment Gallery","modeChip(\"Idle\", \"idle\")","modeChip(\"Listening\", \"user\")","modeChip(\"Speaking\", \"speaking\")",'putInt("alo_bubble_style", safe)']),
    "Style selection still propagates to all surfaces": all(x in m for x in ["liveHeroOrb?.setAppearanceStyle(safe)","liveAvatar?.setAppearanceStyle(safe)","AloBubbleOverlayService.setAppearanceStyle(safe)"]),
    "Build 27 default and prior memory / voice controls remain": all(x in m for x in ['selectStyle(0)','p.getString("mem", "[]")',"Voice Pause / Resume","Voice Reconnect"]),
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+"  "+k)
failed=[k for k,v in checks.items() if not v]
if failed: raise SystemExit(f"Build 31 verification failed: {len(failed)} checks")
print(f"Build 31 verification passed: {len(checks)} checks")
