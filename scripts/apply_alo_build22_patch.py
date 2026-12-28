#!/usr/bin/env python3
"""ALO Build 22: additive task-cancellation boundary hardening."""
from pathlib import Path

tasks = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt")
main = Path("app/src/main/java/com/alo/app/AloV6.kt")
if not tasks.is_file() or not main.is_file():
    raise SystemExit("Build 22: required active source files are missing; refusing patch")
ts = tasks.read_text(encoding="utf-8")
ms = main.read_text(encoding="utf-8")

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}; refusing unsafe patch")
    return source.replace(old, new, 1)

ts = replace_once(
    ts,
    "    fun current(): Task? = active\n",
    """    /** True only while this exact task still owns the active running slot. */
    @Synchronized
    fun isCurrentRunning(id: Long): Boolean {
        val task = active ?: return false
        return task.id == id && task.state == "running"
    }

    fun current(): Task? = active
""",
    "Add task ownership and running-state check"
)

ms = replace_once(
    ms,
    """                    val cmd = act.substringBefore(":").trim().uppercase()
                    val arg = act.substringAfter(":", "").trim()
                    when (cmd) {
""",
    """                    val cmd = act.substringBefore(":").trim().uppercase()
                    val arg = act.substringAfter(":", "").trim()
                    // The model call may finish after the user presses Stop. Never
                    // dispatch a stale action for a task that no longer owns the slot.
                    if (!agentOn || !AloAgentTasks.isCurrentRunning(taskId)) break
                    when (cmd) {
""",
    "Reject stale model action after cancellation"
)

ms = replace_once(
    ms,
    """                            } else {
                                val sent = AloAccess.click(arg, false)
""",
    """                            } else {
                                if (!agentOn || !AloAgentTasks.isCurrentRunning(taskId)) break
                                val sent = AloAccess.click(arg, false)
""",
    "Re-check cancellation before confirmed click"
)

ms = replace_once(
    ms,
    """                            } else {
                                agentSay("▶ মেসেজ পাঠানোর বাটন খুঁজছি")
""",
    """                            } else {
                                if (!agentOn || !AloAgentTasks.isCurrentRunning(taskId)) break
                                agentSay("▶ মেসেজ পাঠানোর বাটন খুঁজছি")
""",
    "Re-check cancellation before Send action"
)

ms = replace_once(
    ms,
    """        top.addView(btn("⏹", CARD) { agentOn = false; stopSpeak(); if (gl) toggleGLive() }, rlp())
""",
    """        top.addView(btn("⏹", CARD) {
            agentOn = false
            AloAgentTasks.current()?.takeIf { it.state == "running" || it.state == "queued" }?.let {
                AloAgentTasks.finish(it.id, "cancelled", "ব্যবহারকারী কাজ থামিয়েছেন")
            }
            stopSpeak()
            if (gl) toggleGLive()
        }, rlp())
""",
    "Persist immediate user cancellation from Stop control"
)

tasks.write_text(ts, encoding="utf-8")
main.write_text(ms, encoding="utf-8")
print("ALO Build 22 additive cancellation-boundary patch applied")
