from pathlib import Path
import hashlib

root=Path("app/src/main")
targets=[
 root/"java/com/alo/app/AloV6.kt",
 root/"AndroidManifest.xml",
 Path("app/build.gradle.kts"),
]
out=Path("/tmp/alo-build86-source")
out.mkdir(parents=True,exist_ok=True)
for src in targets:
    if not src.is_file():
        raise SystemExit(f"Missing required source: {src}")
    dest=out/src.name
    data=src.read_bytes()
    dest.write_bytes(data)
    print(f"{src}: {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")
main=(root/"java/com/alo/app/AloV6.kt").read_text(encoding="utf-8",errors="replace")
lines=main.splitlines()
report=["# Build86 exact source inspection",""]
for i,line in enumerate(lines,1):
    if any(k in line for k in ["class MainActivity","class AloV6","setContent","onCreate(","onResume(","onNewIntent(","@Composable","fun Home","fun Main","NavHost","Scaffold("]):
        report.append(f"L{i}: {line[:300]}")
(out/"integration-index.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print("Build86 source snapshot ready")
