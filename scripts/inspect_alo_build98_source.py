from pathlib import Path
import re

root = Path("app/src/main")
targets = [
    root / "java/com/alo/app/AloV6.kt",
    root / "AndroidManifest.xml",
    root / "res/xml/accessibility_config.xml",
    Path("app/build.gradle.kts"),
]
patterns = re.compile(r"wake.?word|hey alo|hey hello|hot.?word|recognition|SpeechRecognizer|startListening|Live Voice|live voice|microphone|foregroundService|onServiceConnected|takeScreenshot|setTorch|TileService|notification shade|GLOBAL_ACTION_NOTIFICATIONS", re.I)
out = []
for path in targets:
    if not path.exists():
        out.append(f"## MISSING {path}")
        continue
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    out.append(f"## {path} ({len(lines)} lines)")
    hits = [i for i, line in enumerate(lines) if patterns.search(line)]
    selected = set()
    for i in hits:
        selected.update(range(max(0, i-5), min(len(lines), i+8)))
    if not selected:
        out.append("(no keyword matches)")
    last = -2
    for i in sorted(selected):
        if i > last + 1:
            out.append("...")
        out.append(f"{i+1}: {lines[i]}")
        last = i
Path("/tmp/alo-build98-source-audit.txt").write_text("\n".join(out), encoding="utf-8")
print("Build98 source audit created; matching source sections captured.")

print('Build98 audit trigger refreshed.')
