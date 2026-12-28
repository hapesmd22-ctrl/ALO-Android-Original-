#!/usr/bin/env python3
from pathlib import Path
root=Path("app/src/main/java/com/alo/app")
for name in ["LiveOffice3DView.kt","LiveOfficeView.kt","AloAgentTasks.kt","AloCreatorAgent.kt"]:
 p=root/name
 print("\\n===== "+name+" =====")
 if p.exists():
  lines=p.read_text(encoding="utf-8").splitlines()
  for i,line in enumerate(lines[:520],1): print(f"{i}: {line}")
 else: print("MISSING")
p=root/"AloV6.kt"
lines=p.read_text(encoding="utf-8").splitlines()
for label,lo,hi in [("MainActivity declarations and time/system prompt",210,350),("Live Office implementation",760,940),("main prompt builders",2800,2950),("ask request builder",3300,3650)]:
 print("\\n===== "+label+" =====")
 for i in range(lo-1,min(hi,len(lines))): print(f"{i+1}: {lines[i]}")
