#!/usr/bin/env python3
"""ALO Build 24: integrate the bounded task planner into the active phone agent."""
from pathlib import Path

main_path = Path("app/src/main/java/com/alo/app/AloV6.kt")
ledger_path = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt")
if not main_path.is_file() or not ledger_path.is_file():
    raise SystemExit("Build 24: active agent/task-ledger source missing")
s = main_path.read_text(encoding="utf-8")
ledger = ledger_path.read_text(encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build 24 {label}: expected one match, found {count}; refusing patch")
    return source.replace(old, new, 1)

s = replace_once(s,
'''        val taskId = AloAgentTasks.begin(task, "Phone Control")
        setLiveWork("কাজ শুরু · $task")
        val log = mutableListOf<String>()
''',
'''        val plan = AloTaskPlan.create(task)
        if (plan.steps.isEmpty()) {
            agentOn = false
            toast("কাজের নির্দেশটি পড়তে পারিনি। আবার স্পষ্ট করে বলো।")
            return
        }
        val planSteps = plan.steps.toMutableList()
        val taskId = AloAgentTasks.begin(task, "Phone Control")
        fun planProgress(): Int = (planSteps.count { it.state == AloTaskPlan.State.SUCCEEDED } * 100 / planSteps.size).coerceIn(0, 99)
        fun planSummary(): String = planSteps.joinToString(" | ") { item ->
            val state = when (item.state) {
                AloTaskPlan.State.QUEUED -> "অপেক্ষমাণ"
                AloTaskPlan.State.RUNNING -> "চলছে"
                AloTaskPlan.State.SUCCEEDED -> "সম্পন্ন"
                AloTaskPlan.State.FAILED -> "ব্যর্থ"
                AloTaskPlan.State.CANCELLED -> "বাতিল"
            }
            "ধাপ ${item.index}: $state — ${item.instruction}"
        }.take(480)
        fun markPlanStep(index: Int, next: AloTaskPlan.State): Boolean {
            if (index !in planSteps.indices) return false
            val current = planSteps[index]
            val changed = if (next == AloTaskPlan.State.SUCCEEDED || next == AloTaskPlan.State.FAILED) {
                val running = if (current.state == AloTaskPlan.State.QUEUED)
                    AloTaskPlan.transition(current, AloTaskPlan.State.RUNNING) else current
                running?.let { AloTaskPlan.transition(it, next) }
            } else AloTaskPlan.transition(current, next)
            if (changed == null) return false
            planSteps[index] = changed
            return true
        }
        fun failPendingPlan() {
            val first = planSteps.indexOfFirst { it.state == AloTaskPlan.State.QUEUED || it.state == AloTaskPlan.State.RUNNING }
            if (first >= 0) markPlanStep(first, AloTaskPlan.State.FAILED)
            for (i in planSteps.indices) if (planSteps[i].state == AloTaskPlan.State.QUEUED || planSteps[i].state == AloTaskPlan.State.RUNNING)
                markPlanStep(i, AloTaskPlan.State.CANCELLED)
        }
        fun completeRemainingPlan() {
            for (i in planSteps.indices) if (planSteps[i].state == AloTaskPlan.State.QUEUED || planSteps[i].state == AloTaskPlan.State.RUNNING)
                markPlanStep(i, AloTaskPlan.State.SUCCEEDED)
        }
        setLiveWork("কাজ শুরু · ${plan.steps.size}টি পরিকল্পিত ধাপ · $task")
        val log = mutableListOf<String>()
''', "plan initialization")

s = replace_once(s,
'''                    AloAgentTasks.update(taskId, "running", ((step - 1) * 100 / 14), "ধাপ $step/14 · স্ক্রিন পড়া ও পরবর্তী কাজ")
                    setLiveWork("চলছে · ধাপ $step/14 · $task")
''',
'''                    val completedPlanSteps = planSteps.count { it.state == AloTaskPlan.State.SUCCEEDED }
                    val activePlanStep = planSteps.firstOrNull { it.state == AloTaskPlan.State.QUEUED || it.state == AloTaskPlan.State.RUNNING }
                    AloAgentTasks.update(taskId, "running", planProgress(),
                        "পরিকল্পিত ধাপ $completedPlanSteps/${planSteps.size} সম্পন্ন" +
                            (activePlanStep?.let { " · এখন: ${it.instruction}" } ?: "") + " · এজেন্ট চক্র $step/14")
                    setLiveWork("পরিকল্পিত ধাপ $completedPlanSteps/${planSteps.size} · $task")
''', "live progress")

s = replace_once(s,
'''                    val sysA = "তুমি একটি ফোন-চালানো এজেন্ট। ব্যবহারকারীর কাজ: " + task + "\\n" +
                        "আগের ধাপের ফলাফল: " + (if (log.isEmpty()) "এখনও কোনো ধাপ যাচাই হয়নি" else log.joinToString("; ")) + "\\n" +
''',
'''                    val planText = planSteps.joinToString("\\n") { item ->
                        val state = when (item.state) {
                            AloTaskPlan.State.SUCCEEDED -> "✓ সম্পন্ন"
                            AloTaskPlan.State.FAILED -> "✗ ব্যর্থ"
                            AloTaskPlan.State.CANCELLED -> "বাতিল"
                            else -> "বাকি"
                        }
                        "${item.index}. [$state] ${item.instruction}" +
                            if (item.requiresConfirmation) " (সংবেদনশীল কাজের জন্য আলাদা অনুমতি আবশ্যক)" else ""
                    }
                    val nextPlanStep = planSteps.firstOrNull { it.state == AloTaskPlan.State.QUEUED || it.state == AloTaskPlan.State.RUNNING }
                    val sysA = "তুমি একটি ফোন-চালানো এজেন্ট। ব্যবহারকারীর কাজ: " + task + "\\n" +
                        "পরিকল্পিত ধাপগুলো ক্রমানুসারে অনুসরণ করো:\\n" + planText + "\\n" +
                        "বর্তমান ধাপ: " + (nextPlanStep?.let { "${it.index}. ${it.instruction}" } ?: "সব ধাপ চিহ্নিত; চূড়ান্ত ফল যাচাই করো") + "\\n" +
                        "কোনো ধাপ সম্পন্ন হলে এবং পর্দা দেখে ফল যাচাই করতে পারলে STEP_DONE:<ধাপ নম্বর>|যাচাইয়ের ফল দেবে। অনুমান করে সম্পন্ন বলবে না। সংবেদনশীল কাজে আলাদা অনুমতি না পেলে ধাপ সম্পন্ন বলবে না। সব ধাপ যাচাই হলে DONE দেবে।\\n" +
                        "আগের ধাপের ফলাফল: " + (if (log.isEmpty()) "এখনও কোনো ধাপ যাচাই হয়নি" else log.joinToString("; ")) + "\\n" +
''', "planning prompt")

s = replace_once(s,
'''                    when (cmd) {
                        "DONE" -> {
''',
'''                    when (cmd) {
                        "STEP_DONE" -> {
                            val index = arg.toIntOrNull()?.minus(1)
                            if (index == null || index !in planSteps.indices ||
                                planSteps[index].state == AloTaskPlan.State.SUCCEEDED ||
                                planSteps[index].state == AloTaskPlan.State.FAILED ||
                                planSteps[index].state == AloTaskPlan.State.CANCELLED ||
                                planSteps.take(index).any { it.state != AloTaskPlan.State.SUCCEEDED } ||
                                !markPlanStep(index, AloTaskPlan.State.SUCCEEDED)) {
                                log.add("পরিকল্পনার ধাপ নম্বর/ক্রম যাচাই হয়নি; সম্পন্ন ধরা হয়নি")
                            } else {
                                log.add("যাচাই সফল: পরিকল্পিত ধাপ ${index + 1} সম্পন্ন")
                                AloAgentTasks.update(taskId, "running", planProgress(), planSummary())
                                setLiveWork("পরিকল্পিত ধাপ ${planSteps.count { it.state == AloTaskPlan.State.SUCCEEDED }}/${planSteps.size} সম্পন্ন · $task")
                            }
                        }
                        "DONE" -> {
''', "step completion")

s = replace_once(s,
'''                                agentSay("✅ " + (if (arg.isBlank()) "কাজটি সম্পন্ন হয়েছে।" else arg) + " স্ক্রিন দেখে যাচাই করেছি।")
                                AloAgentTasks.finish(taskId, "succeeded", arg.ifBlank { "স্ক্রিনে লক্ষ্য যাচাই হয়েছে" })
''',
'''                                completeRemainingPlan()
                                agentSay("✅ " + (if (arg.isBlank()) "কাজটি সম্পন্ন হয়েছে।" else arg) + " স্ক্রিন দেখে যাচাই করেছি।")
                                AloAgentTasks.finish(taskId, "succeeded", (arg.ifBlank { "স্ক্রিনে লক্ষ্য যাচাই হয়েছে" } + " · " + planSummary()).take(500))
''', "success history")

s = replace_once(s,
'''                                agentSay("⚠️ কাজটি শেষ হয়েছে বলে নিশ্চিত করতে পারছি না। বর্তমান স্ক্রিনে তোমার নির্দেশের চূড়ান্ত ফলাফল যাচাই করা যায়নি, তাই সফল বলছি না।")
                                AloAgentTasks.finish(taskId, "failed", "চূড়ান্ত ফলাফল যাচাই হয়নি")
''',
'''                                failPendingPlan()
                                agentSay("⚠️ কাজটি শেষ হয়েছে বলে নিশ্চিত করতে পারছি না। বর্তমান স্ক্রিনে তোমার নির্দেশের চূড়ান্ত ফলাফল যাচাই করা যায়নি, তাই সফল বলছি না।")
                                AloAgentTasks.finish(taskId, "failed", ("চূড়ান্ত ফলাফল যাচাই হয়নি · " + planSummary()).take(500))
''', "failed verification")

s = replace_once(s,
'''                            AloAgentTasks.update(taskId, "waiting", ((step - 1) * 100 / 14), "ব্যবহারকারীর উত্তর/অনুমতি অপেক্ষা")
''',
'''                            AloAgentTasks.update(taskId, "waiting", planProgress(), "ব্যবহারকারীর উত্তর/অনুমতি অপেক্ষা · " + planSummary())
''', "waiting history")

s = replace_once(s,
'''                    AloAgentTasks.finish(taskId, "failed", "নির্ধারিত ধাপে লক্ষ্য যাচাই হয়নি")
''',
'''                    failPendingPlan()
                    AloAgentTasks.finish(taskId, "failed", ("নির্ধারিত ধাপে লক্ষ্য যাচাই হয়নি · " + planSummary()).take(500))
''', "loop exhaustion")

s = replace_once(s,
'''                    AloAgentTasks.finish(taskId, "cancelled", "কাজ থামানো হয়েছে")
''',
'''                    for (i in planSteps.indices) if (planSteps[i].state == AloTaskPlan.State.QUEUED || planSteps[i].state == AloTaskPlan.State.RUNNING)
                        markPlanStep(i, AloTaskPlan.State.CANCELLED)
                    AloAgentTasks.finish(taskId, "cancelled", ("কাজ থামানো হয়েছে · " + planSummary()).take(500))
''', "cancel history")

s = replace_once(s,
'''                } else if (AloAgentTasks.current()?.id == taskId && AloAgentTasks.current()?.state == "running") {
                    AloAgentTasks.finish(taskId, "cancelled", "কাজ থামানো হয়েছে")
                    setLiveWork("থামানো হয়েছে · $task")
                }
''',
'''                } else if (AloAgentTasks.current()?.id == taskId && AloAgentTasks.current()?.state == "running") {
                    for (i in planSteps.indices) if (planSteps[i].state == AloTaskPlan.State.QUEUED || planSteps[i].state == AloTaskPlan.State.RUNNING)
                        markPlanStep(i, AloTaskPlan.State.CANCELLED)
                    AloAgentTasks.finish(taskId, "cancelled", ("কাজ থামানো হয়েছে · " + planSummary()).take(500))
                    setLiveWork("থামানো হয়েছে · $task")
                } else if (AloAgentTasks.current()?.id == taskId && AloAgentTasks.current()?.state == "cancelled") {
                    for (i in planSteps.indices) if (planSteps[i].state == AloTaskPlan.State.QUEUED || planSteps[i].state == AloTaskPlan.State.RUNNING)
                        markPlanStep(i, AloTaskPlan.State.CANCELLED)
                    AloAgentTasks.updateTerminalDetail(taskId, planSummary())
                }
''', "Stop path plan history")

s = replace_once(s,
'''                AloAgentTasks.finish(taskId, "failed", e.message ?: "অজানা সমস্যা")
''',
'''                failPendingPlan()
                AloAgentTasks.finish(taskId, "failed", ((e.message ?: "অজানা সমস্যা") + " · " + planSummary()).take(500))
''', "exception history")

main_path.write_text(s, encoding="utf-8")
ledger = replace_once(ledger,
'''    fun current(): Task? = active
''',
'''    /** Adds plan outcomes to a task already terminally stopped by the UI. */
    @Synchronized
    fun updateTerminalDetail(id: Long, detail: String) {
        val old = active ?: return
        if (old.id != id || old.state !in TERMINAL_STATES) return
        val updated = old.copy(
            detail = (old.detail + " · " + detail.trim()).take(MAX_DETAIL_LENGTH),
            updatedAt = System.currentTimeMillis()
        )
        active = updated
        history = history.map { if (it.id == id) updated else it }
        persistLocked()
    }

    fun current(): Task? = active
''', "task ledger terminal detail")
ledger_path.write_text(ledger, encoding="utf-8")
print("Build 24 task-plan integration patch applied.")
