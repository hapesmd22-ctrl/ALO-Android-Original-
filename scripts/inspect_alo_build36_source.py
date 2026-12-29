from pathlib import Path
p=Path("app/src/main/java/com/alo/app/AloV6.kt")
s=p.read_text(encoding="utf-8")
needle="private fun show(t: String)"
a=s.find(needle)
if a<0: raise SystemExit("show method not found")
brace=s.find("{",a)
depth=0; end=None
for i in range(brace,len(s)):
    if s[i]=="{": depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0: end=i+1; break
if end is None: raise SystemExit("show method braces not balanced")
print("===== BUILD36 SHOW METHOD =====")
print(s[a:end])
print("===== BUILD36 SET CONTENT CALLS =====")
for line_no,line in enumerate(s.splitlines(),1):
    if "setContentView(" in line or "private fun page(" in line or "private fun card(" in line:
        print(f"{line_no}: {line}")
