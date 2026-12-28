#!/usr/bin/env python3
from pathlib import Path
import re
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
lines=s.splitlines()
patterns=[
 r"fun .*settings", r"private fun .*settings", r"Settings", r"settingsView",
 r"fun .*live", r"private fun .*live", r"heroOrb", r"class AloWaterBubbleView",
 r"lastBubbleMode", r"setLiveOrbMode", r"onBubbleState", r"SpeechRecognizer",
 r"TextToSpeech", r"livePaused", r"mood", r"SharedPreferences", r"addView\("
]
hits=[]
for i,line in enumerate(lines):
    if any(re.search(pat,line,re.I) for pat in patterns):
        hits.append(i)
# Print focused context around each hit, coalescing overlapping ranges.
ranges=[]
for i in hits:
    a=max(0,i-5); b=min(len(lines),i+9)
    if ranges and a<=ranges[-1][1]+2: ranges[-1]=(ranges[-1][0],max(ranges[-1][1],b))
    else: ranges.append((a,b))
print("BUILD28_SOURCE_INSPECTION_BEGIN")
for a,b in ranges:
    print(f"--- lines {a+1}-{b} ---")
    for j in range(a,b): print(f"{j+1}: {lines[j]}")
print("BUILD28_SOURCE_INSPECTION_END")
