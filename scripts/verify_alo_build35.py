#!/usr/bin/env python3
from pathlib import Path
import re
root=Path("app/src/main/java/com/alo/app")
main=(root/"AloV6.kt").read_text(encoding="utf-8")
wall=(root/"AloOfficeWallpaperDrawable.kt").read_text(encoding="utf-8")
office=(root/"LiveOffice3DView.kt").read_text(encoding="utf-8")
gradle=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "Dashboard method replaced with independently guarded probes":"private fun systemHealthView(): View" in main and "try { probe()" in main and "runCatching { AloSecretStore.get" in main,
 "Network and permission probes are isolated":"ConnectivityManager" in main and "checkSelfPermission(Manifest.permission.RECORD_AUDIO)" in main,
 "Agent task and accessibility probes are non-fatal":"AloAgentTasks.current()" in main and "ENABLED_ACCESSIBILITY_SERVICES" in main and "catch (_: Throwable)" in main,
 "Dashboard route has an outer fallback":"System Health সাময়িকভাবে লোড করা যায়নি" in main,
 "Office numeric counter removed":"metrics.text=" not in main and "মোট নিবন্ধিত:" not in main,
 "Shared wallpaper is theme-aware and animated":"AloOfficeWallpaperDrawable(this)" in main and "scheduleSelf(tick" in wall,
 "Wallpaper draws coherent multi-room ambient environment":all(x in wall for x in ["LinearGradient","RadialGradient","drawRoundRect","alo_theme"]),
 "Wallpaper avoids extra rendering surface and permissions":"GLSurfaceView" not in wall and "requestPermissions" not in wall,
 "3D office still uses OpenGL ES and live agent states":all(x in office for x in ["GLES20","setAgentStates","st?.state==\"working\"","st?.state==\"completed\"","st?.state==\"failed\""]),
 "Build 34 agent registry, clock and office retained":all(x in main for x in ["AloMultiAgentRegistry","AloRealTimeClock.context()","LiveOffice3DView"]),
 "Build 33 weather and location baseline retained":all(x in main for x in ["WeatherActivity::class.java","Premium 3D N","Premium 3D A"]),
 "Build 35 baseline or Build 36 successor version": ("versionCode = 46" in gradle and 'versionName = "35.0-Dashboard-Stability-Office-Wallpaper"' in gradle) or ("versionCode = 47" in gradle and 'versionName = "36.0-Integrated-Glass-Office-Environment"' in gradle),
 "No destructive data or preference reset added by Build 35":'p.edit().clear()' not in main and 'chat.clear()' not in Path("scripts/apply_alo_build35_patch.py").read_text(encoding="utf-8"),
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
failed=[k for k,v in checks.items() if not v]
if failed: raise SystemExit("Build 35 verification failed: "+", ".join(failed))
print(f"Build 35 verification passed: {len(checks)} checks")
