from pathlib import Path
import re

ROOT=Path(".")
targets=[
 "app/src/main/AndroidManifest.xml",
 "app/src/main/java/com/alo/app/AloV6.kt",
 "app/src/main/java/com/alo/app/AloBuildPipelineActivity.kt",
 "app/build.gradle.kts",
]
lines=["# ALO Build85 Source Integration Map","",
       "Generated after the pinned source archive and Build84 patches are applied.",
       "This is a read-only source inspection; it does not modify application code.",""]
patterns={
 "AndroidManifest.xml":r"<activity|application|uses-permission",
 "AloV6.kt":r"^(class |object |private class |private object |@Composable|fun .*Screen|.*setContent\s*\{|.*NavHost|.*startActivity)",
 "AloBuildPipelineActivity.kt":r"BRANCH|WORKFLOW|Build Studio|class AloBuildPipelineActivity",
 "build.gradle.kts":r"applicationId|versionCode|versionName|minSdk|targetSdk",
}
for rel in targets:
 p=ROOT/rel
 if not p.is_file():
  raise SystemExit(f"Required integration source missing: {rel}")
 data=p.read_text(encoding="utf-8",errors="replace").splitlines()
 lines += [f"## {rel}",""]
 pat=re.compile(patterns[Path(rel).name])
 matches=[(i+1,x.rstrip()) for i,x in enumerate(data) if pat.search(x)]
 if rel.endswith("AloV6.kt"):
  matches=matches[:180]
 else:
  matches=matches[:120]
 if not matches:
  lines.append("No matching integration anchors found.")
 for no,text in matches:
  lines.append(f"- L{no}: {text[:260]}")
 lines.append("")
out=Path("/tmp/alo-build85-integration-map.md")
out.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(f"Build85 source integration map written: {out} ({len(lines)} lines)")
