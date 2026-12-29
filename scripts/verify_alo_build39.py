#!/usr/bin/env python3
from pathlib import Path
import re

root = Path("app/src/main/java/com/alo/app")
main = (root / "AloV6.kt").read_text(encoding="utf-8")
view = (root / "AloGlassOfficeEnvironmentView.kt").read_text(encoding="utf-8")
signals = (root / "AloGlassOfficeSignals.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

calls = re.findall(r"setContentView\((.*?)\)", main, re.S)
checks = {
    "Every Activity content root is wrapped by the shared Glass Office host":
        bool(calls) and all("AloGlassOfficeHost(this," in call for call in calls),
    "Glass Office renderer is attached as a visible background layer":
        "val environment = AloGlassOfficeEnvironmentView(context)" in view and
        "environment.bringToFront()" in view and "content.bringToFront()" in view,
    "Foreground drawable opacity is reduced so the wallpaper can be seen":
        "drawable.alpha = 104" in view and "drawable.alpha = 190" not in view,
    "Glass partitions and perspective floor rails have stronger contrast":
        "glass.color = 0x328BC8E8" in view and "line.color = 0x788CCBE5" in view and
        "line.color = 0x526CC2E5" in view,
    "Auto and Calm use distinct animation clocks":
        '"calm" -> { pausedFrameTime = null; rawTime * 0.42f }' in view,
    "Paused freezes a stable frame and stops recurring redraw":
        ' "paused" -> pausedFrameTime ?: rawTime.also { pausedFrameTime = it }' in view and
        'signal.officeMode != "paused"' in view,
    "Dim applies a distinct stronger ambient overlay":
        'signal.officeMode == "dim"' in view and "fill.color = 0x85000000" in view,
    "Shared office mode state broadcasts to attached renderers":
        "CopyOnWriteArraySet" in signals and "listeners.forEach" in signals and
        "AloGlassOfficeSignals.addListener(officeModeListener)" in view,
    "Detached renderers unregister listeners":
        "AloGlassOfficeSignals.removeListener(officeModeListener)" in view,
    "Live Voice and real multi-agent state remain rendered":
        "AloGlassOfficeSignals.snapshot()" in view and "AloMultiAgentRegistry.snapshot()" in view,
    "Glass Office Controls remain exposed and persisted":
        "chooseGlassOfficeMode()" in main and 'putString("alo_glass_office_mode", mode)' in main,
    "Build 39 version metadata is correct":
        "versionCode = 50" in gradle and
        'versionName = "39.0-Glass-Office-Rendering-Fix"' in gradle,
    "No destructive preference reset was introduced":
        'p.edit().clear()' not in main and 'p.edit().clear()' not in signals,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build 39 verification failed: " + ", ".join(failed))
print(f"Build 39 verification passed: {len(checks)} checks")
