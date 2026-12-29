#!/usr/bin/env python3
from pathlib import Path
import re

main_path=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=main_path.read_text(encoding="utf-8")

# Locate the actual screen router and wrap its one content root in the persistent glass office host.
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
calls=list(re.finditer(r"setContentView\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",body))
if len(calls)!=1:
    raise SystemExit("Build36: expected exactly one simple setContentView(root) in show(); found "+str(len(calls)))
root_name=calls[0].group(1)
replacement=f"setContentView(AloGlassOfficeHost(this, {root_name}))"
body=body[:calls[0].start()]+replacement+body[calls[0].end():]

# The old standalone office destination now returns to the regular screen; the office is persistent wallpaper.
body=body.replace('"office" -> liveOfficeView()', '"office" -> homeView()')
s=s[:a]+body+s[end:]

# Remove the Build35 decorative wallpaper assignment; Build36 replaces it with the shared live office environment.
s=s.replace('        runCatching { window.decorView.background = AloOfficeWallpaperDrawable(this) }\n','')
main_path.write_text(s,encoding="utf-8")
print("Build 36: MainActivity screen root is now wrapped by the persistent glass office host.")
