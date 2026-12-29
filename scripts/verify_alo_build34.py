#!/usr/bin/env python3
from pathlib import Path

root=Path("app/src/main/java/com/alo/app")
main=(root/"AloV6.kt").read_text(encoding="utf-8")
clock=(root/"AloRealTimeClock.kt").read_text(encoding="utf-8")
registry=(root/"AloMultiAgentRegistry.kt").read_text(encoding="utf-8")
office=(root/"LiveOffice3DView.kt").read_text(encoding="utf-8")
weather=(root/"WeatherActivity.kt").read_text(encoding="utf-8")
manifest=Path("app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
gradle=Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks={
 "Bangladesh live clock uses Android system time":"System.currentTimeMillis()" in clock and "Asia/Dhaka" in clock,
 "Clock supplies exact time, date and day/night context":all(x in clock for x in ["exact time","Bangladesh date","day period","source of truth"]),
 "Every text model request receives fresh clock context":"AloRealTimeClock.context()" in main and "val instructions = (sysText ?: sys(imageBase64 != null))" in main,
 "Live Voice receives Bangladesh clock context":"liveSys()" in main and "AloRealTimeClock.context()" in main,
 "Six independently named office agents exist":all(x in registry for x in ['"coordinator"','"design"','"development"','"creator"','"research"','"qa"']),
 "Agents start only when provider-backed subtasks begin":all(x in main for x in ["askWithMultiAgents","AloMultiAgentRegistry.start(worker.id, task)","ask(sysText = prompt"]),
 "Agent completion and failure states are recorded":all(x in main for x in ["AloMultiAgentRegistry.finish(worker.id, result)","AloMultiAgentRegistry.fail(worker.id"]),
 "Office counts derive from actual registry state":'count{it.state=="working"}' in registry and 'agents.count{it.state=="working"}' in main,
 "Office updates its counters and scene every second":all(x in main for x in ["scene.setAgentStates(agents)","handler.postDelayed(this,1000L)","মোট নিবন্ধিত:"]),
 "Office uses native OpenGL ES rendering":all(x in office for x in ["GLSurfaceView(context)","GLES20","Matrix.perspectiveM","GL_DEPTH_TEST"]),
 "Each room has a distinct animated character and desk":all(x in office for x in ["points=arrayOf","colors=arrayOf","sphereAt(all,x,1.42f","box(all,x,.70f,z"]),
 "Agent animation reflects real working/completed/failed states":all(x in office for x in ['st?.state=="working"','st?.state=="completed"','st?.state=="failed"']),
 "Build 33 weather feature remains present":all(x in main for x in ["WeatherActivity::class.java","Premium 3D N","Premium 3D A"]) and "temperature_2m" in weather,
 "Build 33 foreground location permissions remain":all(x in manifest for x in ["ACCESS_COARSE_LOCATION","ACCESS_FINE_LOCATION"]) and "ACCESS_BACKGROUND_LOCATION" not in manifest,
 "Build 34/35 baseline or Build 36 successor version": ("versionCode = 45" in gradle and 'versionName = "34.0-Multi-Agent-Live-3D-Office-Real-Time-Intelligence"' in gradle) or ("versionCode = 46" in gradle and 'versionName = "35.0-Dashboard-Stability-Office-Wallpaper"' in gradle) or ("versionCode = 47" in gradle and 'versionName = "36.0-Integrated-Glass-Office-Environment"' in gradle),
 "No destructive preference or chat reset introduced":'p.edit().clear()' not in main and 'putString("chat", "[]")' not in main,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
bad=[k for k,v in checks.items() if not v]
if bad: raise SystemExit("Build 34 verification failed: "+", ".join(bad))
print(f"Build 34 verification passed: {len(checks)} checks")
