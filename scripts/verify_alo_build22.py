#!/usr/bin/env python3
"""Static regression gates for Build 22 additive cancellation safety."""
from pathlib import Path

tasks = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt").read_text(encoding="utf-8")
main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
task_checks = {
    "task ownership guard exists": "fun isCurrentRunning(id: Long): Boolean",
    "task ID ownership checked": 'return task.id == id && task.state == "running"',
}
main_checks = {
    "stale model response cannot dispatch": "if (!agentOn || !AloAgentTasks.isCurrentRunning(taskId)) break",
    "confirmed click rechecks cancellation": 'if (!agentOn || !AloAgentTasks.isCurrentRunning(taskId)) break\n                                val sent = AloAccess.click(arg, false)',
    "Send rechecks cancellation after confirmation": 'if (!agentOn || !AloAgentTasks.isCurrentRunning(taskId)) break\n                                agentSay("▶ মেসেজ পাঠানোর বাটন খুঁজছি")',
    "Stop button persists cancellation": 'AloAgentTasks.finish(it.id, "cancelled", "ব্যবহারকারী কাজ থামিয়েছেন")',
    "Build 21 verified gestures preserved": "private fun dispatchGestureAndWait(service: AloAccess",
    "Build 21 single-send protection preserved": 'val tapped = AloAccess.click("Send", true) || AloAccess.click("পাঠান", true)',
    "task history entry point preserved": "private fun showAgentTaskHistory()",
    "Live Office entry point preserved": "private fun liveOfficeView()",
    "phone agent entry point preserved": "private fun startAgent(task: String)",
}
for label, needle in task_checks.items():
    if needle not in tasks:
        raise SystemExit(f"Build 22 verification failed: {label}")
for label, needle in main_checks.items():
    if needle not in main:
        raise SystemExit(f"Build 22 verification failed: {label}")
print("ALO Build 22 additive cancellation and feature-preservation checks passed")
