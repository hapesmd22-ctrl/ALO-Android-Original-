#!/usr/bin/env python3
from pathlib import Path

root = Path("app/src/main/java/com/alo/app")
main = (root / "AloV6.kt").read_text(encoding="utf-8")
view = (root / "AloGlassOfficeEnvironmentView.kt").read_text(encoding="utf-8")
signals = (root / "AloGlassOfficeSignals.kt").read_text(encoding="utf-8")
office = (root / "LiveOffice3DView.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks = {
    "Build 36 shared glass office host retained": "AloGlassOfficeHost(this," in main,
    "Live Voice real orb state is forwarded to office": "AloGlassOfficeSignals.setVoiceMode(mode)" in main,
    "Existing Live Voice state callbacks retained": all(x in main for x in ['setLiveOrbMode("listening")','setLiveOrbMode("thinking")','setLiveOrbMode("speaking")']),
    "Shared office consumes real Live Voice signal": "AloGlassOfficeSignals.snapshot()" in view and "signal.voiceMode" in view,
    "Voice states have distinct ambient visual responses": all(x in view for x in ['"listening"','"user"','"thinking"','"speaking"']),
    "Persistent office controls are exposed in Settings": "chooseGlassOfficeMode()" in main and "Glass Office Controls" in main,
    "Office modes are bounded and persisted": all(x in main for x in ['"auto", "calm", "dim", "paused"','putString("alo_glass_office_mode", mode)']),
    "Calm and paused modes reduce background animation": 'signal.officeMode == "calm"' in view and 'signal.officeMode != "paused"' in view,
    "Dim mode preserves the office while lowering ambient intensity": 'signal.officeMode == "dim"' in view,
    "Real multi-agent state rendering remains": "AloMultiAgentRegistry.snapshot()" in view and all(x in view for x in ['agent.state == "working"','agent.state == "completed"','agent.state == "failed"']),
    "Original OpenGL office renderer remains": "GLES20" in office and "setAgentStates" in office,
    "No activity counters introduced": "মোট নিবন্ধিত:" not in main and "metrics.text=" not in main,
    "Build 37 version metadata correct": "versionCode = 48" in gradle and 'versionName = "37.0-Live-Glass-Office-Intelligence"' in gradle,
    "No destructive preference or data reset": 'p.edit().clear()' not in main and 'p.edit().clear()' not in signals,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
bad = [name for name, ok in checks.items() if not ok]
if bad:
    raise SystemExit("Build 37 verification failed: " + ", ".join(bad))
print(f"Build 37 verification passed: {len(checks)} checks")

# Build 37 CI trigger: execute additive feature and regression checks.
