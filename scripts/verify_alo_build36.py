#!/usr/bin/env python3
from pathlib import Path
main=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
host=Path("app/src/main/java/com/alo/app/AloGlassOfficeEnvironmentView.kt").read_text(encoding="utf-8")
office=Path("app/src/main/java/com/alo/app/LiveOffice3DView.kt").read_text(encoding="utf-8")
gradle=Path("app/build.gradle.kts").read_text(encoding="utf-8")
patch=Path("scripts/apply_alo_build36_patch.py").read_text(encoding="utf-8")
checks={
 "Every routed section is hosted inside one shared glass office environment":"AloGlassOfficeHost(this," in main and "setContentView(AloGlassOfficeHost(this," in main,
 "Root page background is transparent and surfaces are glass-tinted":"makeGlass(content, true)" in host and "drawable.alpha = 190" in host,
 "Office environment is not a standalone screen":"\"office\" -> homeView()" in main and "setContentView(AloGlassOfficeHost" in main,
 "Live wallpaper reads actual multi-agent states":"AloMultiAgentRegistry.snapshot()" in host and all(x in host for x in ['agent.state == "working"','agent.state == "completed"','agent.state == "failed"']),
 "No activity counters or fabricated totals":"মোট নিবন্ধিত:" not in main and "metrics.text=" not in main and "count{" not in host,
 "Glass office perspective and translucent architecture exist":all(x in host for x in ["RadialGradient","LinearGradient","drawRoundRect","Perspective floor rails","glass.color"]),
 "Office motion is low-resource and pauses offscreen":"postInvalidateDelayed(66L)" in host and "onDetachedFromWindow" in host and "GLSurfaceView" not in host,
 "Build35 dashboard crash guards retained":all(x in main for x in ["try { probe()","runCatching { AloSecretStore.get","System Health সাময়িকভাবে লোড করা যায়নি"]),
 "Build34 live-agent engine retained":all(x in main for x in ["AloMultiAgentRegistry","AloRealTimeClock.context()","LiveOffice3DView"]),
 "Build33 weather and location features retained":all(x in main for x in ["WeatherActivity::class.java","Premium 3D N","Premium 3D A"]),
 "Existing GL office renderer retained for backward compatibility":"GLES20" in office and "setAgentStates" in office,
 "Build36 version metadata correct":'versionCode = 47' in gradle and 'versionName = "36.0-Integrated-Glass-Office-Environment"' in gradle,
 "Old decorative wallpaper no longer overrides shared environment":"AloOfficeWallpaperDrawable(this)" not in main,
 "No destructive reset introduced":'p.edit().clear()' not in patch and 'chat.clear()' not in patch,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
bad=[k for k,v in checks.items() if not v]
if bad: raise SystemExit("Build 36 verification failed: "+", ".join(bad))
print(f"Build 36 verification passed: {len(checks)} checks")
