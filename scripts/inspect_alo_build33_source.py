#!/usr/bin/env python3
"""Read-only Build 33 integration inspection; emits bounded source excerpts for CI review."""
from pathlib import Path
import re

root = Path(".")
main = root / "app/src/main/java/com/alo/app/AloV6.kt"
manifest = root / "app/src/main/AndroidManifest.xml"
if not main.is_file():
    raise SystemExit("Build 33 inspection: primary Kotlin source is missing")
s = main.read_text(encoding="utf-8")
checks = {
    "existing bubble renderer": "class AloWaterBubbleView" in s and "setAppearanceStyle" in s,
    "voice state propagation": "setLiveOrbMode" in s and "setLiveOrbVoiceLevel" in s,
    "bubble gallery and existing style catalogue": "Premium Fragment Gallery" in s and "styleHues" in s,
    "persistent bubble selection": "alo_bubble_style" in s,
    "existing overlay service": "AloBubbleOverlayService" in s,
    "Kotlin activity/class declarations exist": bool(re.search(r"\bclass\s+\w+", s)),
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + "  " + label)
failed = [label for label, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build 33 source reconnaissance failed: " + ", ".join(failed))

def excerpt(label, pattern, before=8, after=18):
    m = re.search(pattern, s, re.MULTILINE)
    print(f"\n--- {label} ---")
    if not m:
        print("NOT FOUND")
        return
    lines = s[:m.start()].count("\n")
    all_lines = s.splitlines()
    lo, hi = max(0, lines-before), min(len(all_lines), lines+after)
    for n in range(lo, hi):
        print(f"{n+1}: {all_lines[n]}")

excerpt("bubble class and style declarations", r"class AloWaterBubbleView")
excerpt("gallery implementation", r"Premium Fragment Gallery")
excerpt("activity class and UI setup", r"class\s+\w*(?:Activity|AloV6)\w*")
excerpt("permission and location existing references", r"ACCESS_FINE_LOCATION|FusedLocation|LocationManager")
excerpt("network/weather existing references", r"Weather|weather|OkHttp|HttpURLConnection")
excerpt("OpenGL existing references", r"GLSurfaceView|GLES20|OpenGL")
if manifest.is_file():
    print("\n--- Android manifest permission/activity context ---")
    ml = manifest.read_text(encoding="utf-8").splitlines()
    for i,line in enumerate(ml):
        if "uses-permission" in line or "<application" in line or "AloV6" in line or "EntryActivity" in line:
            for j in range(max(0,i-1), min(len(ml),i+3)):
                print(f"{j+1}: {ml[j]}")
print("\nBuild 33 source reconnaissance passed.")
