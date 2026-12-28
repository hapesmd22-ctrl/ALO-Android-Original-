#!/usr/bin/env python3
"""Static regression gates for ALO Build 19 task lifecycle safety."""
from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt")
if not p.is_file():
    raise SystemExit(f"Missing expected task ledger: {p}")
s = p.read_text(encoding="utf-8")
checks = {
    "bounded history": "private const val MAX_HISTORY = 40",
    "bounded title": "private const val MAX_TITLE_LENGTH = 180",
    "bounded role": "private const val MAX_ROLE_LENGTH = 60",
    "bounded detail": "private const val MAX_DETAIL_LENGTH = 500",
    "explicit active states": 'private val ACTIVE_STATES = setOf("queued", "running", "waiting")',
    "explicit terminal states": 'private val TERMINAL_STATES = setOf("succeeded", "failed", "cancelled", "interrupted")',
    "unknown updates rejected": "if (old.state !in ACTIVE_STATES || state !in UPDATE_STATES) return",
    "monotonic progress": "maxOf(old.progress, progress.coerceIn(0, 99))",
    "terminal finish gate": "if (old.state !in ACTIVE_STATES || state !in TERMINAL_STATES) return",
    "successful task reaches 100": 'progress = if (state == "succeeded") 100 else old.progress',
    "bounded history retention": ".take(MAX_HISTORY)",
    "restart interruption": 'state = "interrupted"',
    "waiting task restart handling": "if (old != null && old.state in ACTIVE_STATES)",
}
for label, needle in checks.items():
    if needle not in s:
        raise SystemExit(f"Build 19 verification failed: {label}")
print("ALO Build 19 task lifecycle regression checks passed")
