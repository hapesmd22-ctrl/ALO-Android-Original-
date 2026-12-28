#!/usr/bin/env python3
"""Static acceptance checks for Build 23 task-plan primitives and preserved baselines."""
from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloTaskPlan.kt")
if not p.is_file():
    raise SystemExit("Build 23 task-plan model missing")
s = p.read_text(encoding="utf-8")
checks = {
    "bounded step count": "const val MAX_STEPS = 8",
    "bounded instruction": "const val MAX_INSTRUCTION_LENGTH = 2000",
    "bounded step text": "const val MAX_STEP_LENGTH = 300",
    "Bengali sequence parsing": "তারপর",
    "English sequence parsing": "after that",
    "sensitive action confirmation marker": "requiresConfirmation = sensitiveAction.containsMatchIn(text)",
    "no automatic side-effect retry": "step.state == State.FAILED && !step.requiresConfirmation",
    "terminal state transitions": "State.SUCCEEDED, State.FAILED, State.CANCELLED -> emptySet()",
    "planner does not execute actions": "It only structures",
}
for label, needle in checks.items():
    if needle not in s:
        raise SystemExit(f"Build 23 verification failed: {label}")

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
task = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt").read_text(encoding="utf-8")
preserved = {
    "Build 22 cancellation ownership": "fun isCurrentRunning(id: Long): Boolean" in task,
    "Build 22 stale action guard": "AloAgentTasks.isCurrentRunning(taskId)" in main,
    "Build 21 verified gesture": "private fun dispatchGestureAndWait(service: AloAccess" in main,
    "Build 21 single-send guard": 'val tapped = AloAccess.click("Send", true) || AloAccess.click("পাঠান", true)' in main,
    "task history screen": "private fun showAgentTaskHistory()" in main,
    "Live Office screen": "private fun liveOfficeView()" in main,
    "phone agent entry point": "private fun startAgent(task: String)" in main,
}
for label, ok in preserved.items():
    if not ok:
        raise SystemExit(f"Build 23 regression gate failed: {label}")
print("ALO Build 23 task-plan and selected Build 21/22 regression checks passed")
