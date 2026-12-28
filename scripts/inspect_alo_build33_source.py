#!/usr/bin/env python3
"""Read-only Build 33 source reconnaissance.

This step deliberately does not modify app sources. It verifies that the Build 32
source contains the integration points needed for a safe additive Build 33 patch.
"""
from pathlib import Path
import re

p = Path("app/src/main/java/com/alo/app/AloV6.kt")
if not p.is_file():
    raise SystemExit("Build 33 inspection: primary Kotlin source is missing")
s = p.read_text(encoding="utf-8")
checks = {
    "existing bubble renderer": "class Alo" in s and "setAppearanceStyle" in s,
    "voice state propagation": "setLiveOrbMode" in s and "setLiveOrbVoiceLevel" in s,
    "bubble gallery and existing style catalogue": "Premium Fragment Gallery" in s and "styleHues" in s,
    "persistent bubble selection": "alo_bubble_style" in s,
    "existing overlay service": "AloBubbleOverlayService" in s,
    "Android activity entry point": bool(re.search(r"\bclass\s+AloV6\b", s)),
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + "  " + label)
failed = [label for label, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build 33 source reconnaissance failed: " + ", ".join(failed))
print("Build 33 source reconnaissance passed. No application source was modified.")
