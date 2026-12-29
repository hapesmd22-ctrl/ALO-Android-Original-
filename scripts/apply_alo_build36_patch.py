#!/usr/bin/env python3
from pathlib import Path
import re

main_path=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=main_path.read_text(encoding="utf-8")

# Wrap the Activity's content root regardless of how the screen router composes it.
matches=list(re.finditer(r"\\bsetContentView\\s*\\(",s))
if not matches:
    raise SystemExit("Build36: no setContentView call found in AloV6.kt")
for match in reversed(matches):
    open_pos=s.find("(",match.start())
    level=0; close_pos=None
    for j in range(open_pos,len(s)):
        if s[j]=="(": level+=1
        elif s[j]==")":
            level-=1
            if level==0: close_pos=j; break
    if close_pos is None: raise SystemExit("Build36: unbalanced setContentView call")
    s=s[:match.start()]+"setContentView(AloGlassOfficeHost(this, "+s[open_pos+1:close_pos]+"))"+s[close_pos+1:]

# The old standalone office destination now returns to the regular screen; the office is persistent wallpaper.
body=body.replace('"office" -> liveOfficeView()', '"office" -> homeView()')
s=s[:a]+body+s[end:]

# Remove the Build35 decorative wallpaper assignment; Build36 replaces it with the shared live office environment.
s=s.replace('        runCatching { window.decorView.background = AloOfficeWallpaperDrawable(this) }\n','')
main_path.write_text(s,encoding="utf-8")
print("Build 36: MainActivity screen root is now wrapped by the persistent glass office host.")
