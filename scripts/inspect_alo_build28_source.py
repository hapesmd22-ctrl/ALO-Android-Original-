#!/usr/bin/env python3
from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
lines=s.splitlines()
windows=[(390,455),(2140,2335),(2920,3060),(5555,5715),(5715,5765)]
print("BUILD28_FOCUSED_SOURCE_BEGIN")
for first,last in windows:
    print(f"--- lines {first}-{last} ---")
    for n in range(first,min(last,len(lines))+1):
        print(f"{n}: {lines[n-1]}")
print("BUILD28_FOCUSED_SOURCE_END")
