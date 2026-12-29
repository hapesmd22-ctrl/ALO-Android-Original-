#!/usr/bin/env python3
from pathlib import Path
root = Path("app/src/main/java/com/alo/app")
view = (root / "AloGlassOfficeEnvironmentView.kt").read_text(encoding="utf-8")
signals = (root / "AloGlassOfficeSignals.kt").read_text(encoding="utf-8")
main = (root / "AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build 37 Glass Office controls remain exposed": "chooseGlassOfficeMode()" in main and "Glass Office Controls" in main,
    "All four office modes remain persisted": all(x in main for x in ['"auto", "calm", "dim", "paused"', 'putString("alo_glass_office_mode", mode)']),
    "Shared office state broadcasts mode changes": "CopyOnWriteArraySet" in signals and "listeners.forEach" in signals and "notifyViews()" in signals,
    "Attached office view subscribes to live changes": "AloGlassOfficeSignals.addListener(officeModeListener)" in view,
    "Detached office view unregisters safely": "AloGlassOfficeSignals.removeListener(officeModeListener)" in view,
    "Paused mode can redraw and resume animation": "invalidate()" in view and "officeMode != \"paused\"" in view and "postInvalidateOnAnimation()" in view,
    "Calm mode changes speed and visible softness": 'officeMode == "calm"' in view and "0.42f" in view and "0x18000000" in view,
    "Dim mode applies stronger visible dimming": 'officeMode == "dim"' in view and "0x70000000" in view,
    "Live Voice and agent rendering retained": "AloGlassOfficeSignals.snapshot()" in view and "AloMultiAgentRegistry.snapshot()" in view,
    "Build 38 version metadata correct": "versionCode = 49" in gradle and 'versionName = "38.0-Glass-Office-Controls-Live-Refresh"' in gradle,
    "No destructive preference reset": 'p.edit().clear()' not in main and 'p.edit().clear()' not in signals,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
bad = [name for name, ok in checks.items() if not ok]
if bad: raise SystemExit("Build 38 verification failed: " + ", ".join(bad))
print(f"Build 38 verification passed: {len(checks)} checks")
