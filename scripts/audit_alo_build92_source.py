#!/usr/bin/env python3
"""Read-only Build92 source inventory; reports authorization and renderer touchpoints.

The report is a discovery aid; it never treats keyword presence as proof of security.
"""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
extensions = {".kt", ".java", ".xml", ".json", ".gradle", ".kts"}
files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in extensions]
if not files:
    raise SystemExit(f"FAIL: no Android source/config files found under {root}")

patterns = {
    "admin_identity_or_role": re.compile(r"(?i)\b(admin|isAdmin|is_admin|admin_id|userRole|user_role)\b"),
    "auth_and_session": re.compile(r"(?i)\b(auth|session|supabase|currentUser|userId|uid)\b"),
    "sensitive_settings_or_actions": re.compile(r"(?i)(backup|restore|developer|debug|token|secret|credential|publish|delete.?account|admin.?panel)"),
    "bubble_and_renderer": re.compile(r"(?i)(draw3DVideoParticleBubble|AloWaterBubbleView|appearanceStyle|postInvalidateDelayed|onTouchEvent)"),
    "email_confirmation_or_notifications": re.compile(r"(?i)(email.?confirm|confirm.?email|email.?verified|verified.?at|smtp|send.?email|notification)"),
    "lifecycle_or_performance": re.compile(r"(?i)(onPause|onResume|onDestroy|Choreographer|postInvalidate|removeCallbacks|recycle\(\))"),
}
counts = {name: 0 for name in patterns}
files_with = {name: set() for name in patterns}
for path in files:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        continue
    for name, pattern in patterns.items():
        hits = len(pattern.findall(content))
        if hits:
            counts[name] += hits
            files_with[name].add(str(path.relative_to(root)))

print("ALO Build92 read-only source inventory")
print(f"Source/config files scanned: {len(files)}")
for name in patterns:
    print(f"{name}: {counts[name]} matches across {len(files_with[name])} files")
    for item in sorted(files_with[name])[:20]:
        print(f"  - {item}")
print("NOTE: match counts are discovery hints, not proof of authorization correctness.")
print("A human/security review must inspect each sensitive call path before changes.")
if counts["admin_identity_or_role"] == 0:
    raise SystemExit("FAIL: no Admin identity/role markers found; source audit is incomplete")
if counts["bubble_and_renderer"] == 0:
    raise SystemExit("FAIL: no known Bubble renderer markers found; source baseline may be incomplete")
print("PASS: source inventory completed; missing app-side role markers are a backend-review item, not a client-side authorization failure.")
