#!/usr/bin/env python3
from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
lines=s.splitlines()
terms=["class AloWaterBubbleView","private val bubbleAppearanceNames","private fun settingsView","private fun liveSys","class AloBubbleOverlayService","private fun setLiveOrbMode","fun setMode(next: String)","fun setMode(mode: String)"]
for term in terms:
    hits=[i for i,line in enumerate(lines) if term in line]
    print("\\n### "+term+" => "+str([x+1 for x in hits]))
    for hit in hits[:2]:
        a=max(0,hit-12); b=min(len(lines),hit+45)
        for n in range(a,b): print(f"{n+1}: {lines[n]}")
for name in ["app/src/main/AndroidManifest.xml","app/build.gradle.kts"]:
    q=Path(name)
    print("\\n### "+name)
    if q.exists():
        data=q.read_text(encoding="utf-8").splitlines()
        for i,line in enumerate(data):
            if name.endswith("AndroidManifest.xml") or any(k in line for k in ["dependencies","implementation","versionCode","versionName","minSdk","targetSdk"]):
                print(f"{i+1}: {line}")
