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

# Additional bounded integration context for the actual Build 33 patch.
for label, pattern, before, after in [
    ("style selection and preference persistence", r"fun selectStyle|private fun selectStyle|alo_bubble_style", 18, 42),
    ("gallery style list and preview construction", r"styleNames|bubbleNames|bubbleStyles|styleHues", 18, 55),
    ("overlay service class and view lifecycle", r"class AloBubbleOverlayService", 8, 120),
    ("bubble mode and appearance style methods", r"fun setMode\(mode: String\)", 6, 45),
    ("bubble draw implementation", r"override fun onDraw\(canvas: Canvas\)", 8, 90),
    ("settings bubble entry", r"Bubble|bubble|বাবল", 5, 24),
    ("main activity declaration", r"class EntryActivity", 5, 30),
]:
    excerpt(label, pattern, before, after)
print("\\n--- source file totals ---")
print(f"Kotlin lines: {len(s.splitlines())}")
if manifest.is_file():
    print(f"Manifest bytes: {manifest.stat().st_size}")
gradle = root / "app/build.gradle.kts"
if gradle.is_file():
    print("\\n--- Gradle configuration ---")
    for i, line in enumerate(gradle.read_text(encoding="utf-8").splitlines()[:100], 1):
        print(f"{i}: {line}")

print("\nBuild 33 source reconnaissance passed.")

# Focused full integration windows for Build 33 patch authoring.
for label, lo, hi, path in [
    ("gallery and selection source", 2100, 2310, "app/src/main/java/com/alo/app/AloV6.kt"),
    ("bubble renderer source", 5680, 6098, "app/src/main/java/com/alo/app/AloV6.kt"),
    ("activity permission and lifecycle source", 214, 430, "app/src/main/java/com/alo/app/AloV6.kt"),
    ("manifest full source", 1, 240, "app/src/main/AndroidManifest.xml"),
]:
    q = Path(path)
    print(f"\\n--- {label} ---")
    if q.exists():
        lines = q.read_text(encoding="utf-8").splitlines()
        for n in range(max(0, lo-1), min(len(lines), hi)):
            print(f"{n+1}: {lines[n]}")

# Build 33 patch correction: trigger a fresh source-and-APK verification run.

# Trigger corrected Build 33 gallery integration run.

# Trigger final Build 33 palette index verification.
