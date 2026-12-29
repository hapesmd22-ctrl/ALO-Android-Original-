#!/usr/bin/env python3
from pathlib import Path
import re

main_path=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=main_path.read_text(encoding="utf-8")

# Locate the actual screen router and wrap its content root in the persistent glass office host.
needle="private fun show(t: String)"
a=s.find(needle)
if a<0: raise SystemExit("Build36: MainActivity.show(t) not found")
brace=s.find("{",a)
depth=0; end=None
for i in range(brace,len(s)):
    if s[i]=="{": depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0: end=i+1; break
if end is None: raise SystemExit("Build36: show() braces are unbalanced")
body=s[a:end]
matches=list(re.finditer(r"\\bsetContentView\\s*\\(",body))
if not matches:
    raise SystemExit("Build36: no setContentView call found inside show(); inspect screen host before patching")
# Balance each call's parentheses so arbitrary root expressions remain intact.
for match in reversed(matches):
    open_pos=body.find("(",match.start())
    level=0; close_pos=None
    for j in range(open_pos,len(body)):
        if body[j]=="(": level+=1
        elif body[j]==")":
            level-=1
            if level==0: close_pos=j; break
    if close_pos is None: raise SystemExit("Build36: unbalanced setContentView call")
    body=body[:match.start()]+"setContentView(AloGlassOfficeHost(this, "+body[open_pos+1:close_pos]+"))"+body[close_pos+1:]
s=s[:a]+body+s[end:]

# The old standalone office destination now returns to the regular screen; the office is persistent wallpaper.
body=body.replace('"office" -> liveOfficeView()', '"office" -> homeView()')
s=s[:a]+body+s[end:]

# Remove the Build35 decorative wallpaper assignment; Build36 replaces it with the shared live office environment.
s=s.replace('        runCatching { window.decorView.background = AloOfficeWallpaperDrawable(this) }\n','')
main_path.write_text(s,encoding="utf-8")
print("Build 36: MainActivity screen root is now wrapped by the persistent glass office host.")
