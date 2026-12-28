#!/usr/bin/env python3
"""Static acceptance checks for ALO Build 24 live-agent task-plan integration."""
from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
plan = Path("app/src/main/java/com/alo/app/AloTaskPlan.kt").read_text(encoding="utf-8")
ledger = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt").read_text(encoding="utf-8")

checks = {
    "Build 23 bounded planner retained": "const val MAX_STEPS = 8" in plan,
    "planner creates bounded ordered steps": "fun create(instruction: String): Plan" in plan and "rawSteps.take(MAX_STEPS)" in plan,
    "sensitive-step metadata retained": "requiresConfirmation = sensitiveAction.containsMatchIn(text)" in plan,
    "safe retry policy retained": "fun mayRetry(step: Step)" in plan and "!step.requiresConfirmation" in plan,
    "terminal plan transitions remain blocked": "State.SUCCEEDED, State.FAILED, State.CANCELLED -> emptySet()" in plan,
    "active agent creates the plan": "val plan = AloTaskPlan.create(task)" in main,
    "ordered plan reaches the active agent prompt": "পরিকল্পিত ধাপগুলো ক্রমানুসারে অনুসরণ করো" in main,
    "step completion uses explicit protocol": '"STEP_DONE" -> {' in main and "markPlanStep(index, AloTaskPlan.State.SUCCEEDED)" in main,
    "out-of-order completion is rejected": "planSteps.take(index).any { it.state != AloTaskPlan.State.SUCCEEDED }" in main,
    "sensitive actions still require separate approval": "সংবেদনশীল কাজে আলাদা অনুমতি" in main and "confirmBlocking" in main,
    "final result still requires screen verification": "AloAccess.verifyGoal(this@MainActivity, task, finalScreen)" in main,
    "plan status is saved to task history": "planSummary()" in main and 'AloAgentTasks.finish(taskId, "succeeded"' in main,
    "Stop/cancel plan states are retained": "AloTaskPlan.State.CANCELLED" in main and "updateTerminalDetail(taskId, planSummary())" in main,
    "stale-action ownership guard is preserved": "!agentOn || !AloAgentTasks.isCurrentRunning(taskId)" in main,
    "single-send duplicate protection is preserved": "duplicate এড়াতে আর চাপা হবে না" in main,
    "terminal task-detail annotation is guarded": "if (old.id != id || old.state !in TERMINAL_STATES) return" in ledger,
    "task history remains bounded": "private const val MAX_HISTORY = 40" in ledger,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + "  " + name)
if failed:
    raise SystemExit(f"Build 24 verification failed: {len(failed)} check(s)")
print(f"Build 24 verification passed: {len(checks)} checks")
