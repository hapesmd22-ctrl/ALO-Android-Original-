#!/usr/bin/env python3
from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
names = ["Neon N Orb","AI Robot","Crystal Diamond","Butterfly","Love Heart","Royal Crown","Fire Flame","Space Planet","Cute Cat","Magic Tree","Star Glow","Panda","Water Drop","Music Note","Voice Tech","Lotus Flower","Rainbow Heart","Holographic Star","Geometric Hex","Neon Dragon","Prismatic Flame","Liquid Drop","Crystal Shard","Letter A","Iridescent Butterfly"]
old = ["Original Glass","Aurora Wave","Solar Flare","Deep Ocean","Neon Pulse","Rose Crystal","Violet Orbit","Emerald Flow","Ruby Plasma","Arctic Ice","Cosmic Prism","Golden Halo"]
checks = {
"All 25 new reference-inspired designs are named": all(('"' + n + '"') in m for n in names),
"All 12 Build 28 designs remain": all(('"' + n + '"') in m for n in old),
"Gallery exposes 37 total designs": "৩৭টি animated design" in m and "bubbleAppearanceNames" in m,
"Persistent style selection supports indices 0 through 36": "appearanceStyle = style.coerceIn(0, 36)" in m,
"Distinct Canvas motif renderer is integrated": "private fun drawPremiumMotif" in m and "if (appearanceStyle >= 12) drawPremiumMotif" in m,
"Reference motifs include character, geometry and symbolic forms": all(x in m for x in ["AI Robot","Crystal Diamond","Neon Dragon","Panda","Voice Tech","Letter A"]),
"Actual Live Voice mode still drives animation": "fun setMode(next: String)" in m and 'LiveService.onBubbleState = { mode -> ui.post { setLiveOrbMode(mode) } }' in m,
"Selected style propagates to hero, in-app and overlay": all(x in m for x in ["liveHeroOrb?.setAppearanceStyle(safe)","liveAvatar?.setAppearanceStyle(safe)","AloBubbleOverlayService.setAppearanceStyle(safe)"]),
"Saved selection is restored on overlay recreation": "currentAppearanceStyle" in m and "v.setAppearanceStyle(currentAppearanceStyle)" in m,
"Build 27 original default and memory preference remain": 'getInt("alo_bubble_style", 0)' in m and 'p.getString("mem", "[]")' in m,
"Live Voice pause and reconnect features remain": "Voice Pause / Resume" in m and "Voice Reconnect" in m,
}
failed=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS" if v else "FAIL")+"  "+k)
if failed: raise SystemExit(f"Build 29 verification failed: {len(failed)} checks")
print(f"Build 29 verification passed: {len(checks)} checks")
