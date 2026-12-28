#!/usr/bin/env python3
"""Build 19 task-ledger hardening. Exact-match edits; abort on drift."""
from pathlib import Path

path = Path("app/src/main/java/com/alo/app/AloAgentTasks.kt")
if not path.is_file():
    raise SystemExit(f"Build 19: missing task ledger: {path}")
s = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}; refusing unsafe patch")
    s = s.replace(old, new, 1)

replace_once(
'''    private const val MAX_HISTORY = 40
''',
'''    private const val MAX_HISTORY = 40
    private const val MAX_TITLE_LENGTH = 180
    private const val MAX_ROLE_LENGTH = 60
    private const val MAX_DETAIL_LENGTH = 500
    private val ACTIVE_STATES = setOf("queued", "running", "waiting")
    private val UPDATE_STATES = setOf("running", "waiting")
    private val TERMINAL_STATES = setOf("succeeded", "failed", "cancelled", "interrupted")
''',
"Add bounded task fields and explicit state sets")

replace_once(
'''        val id = ++sequence
        active = Task(id, title, role, "queued", 0, "কাজ কিউতে যোগ হয়েছে", System.currentTimeMillis())
''',
'''        val id = ++sequence
        val safeTitle = title.trim().replace(Regex("[\\\\p{Cntrl}&&[^\\\\n\\\\t]]"), " ").take(MAX_TITLE_LENGTH)
        val safeRole = role.trim().take(MAX_ROLE_LENGTH)
        active = Task(id, safeTitle.ifBlank { "নতুন কাজ" }, safeRole.ifBlank { "Assistant" }, "queued", 0, "কাজ কিউতে যোগ হয়েছে", System.currentTimeMillis())
''',
"Bound task title and role before persistence")

replace_once(
'''        if (old != null && (old.state == "running" || old.state == "queued")) {
''',
'''        if (old != null && old.state in ACTIVE_STATES) {
''',
"Mark waiting tasks interrupted after process restart")

replace_once(
'''    fun update(id: Long, state: String, progress: Int, detail: String) {
        val old = active ?: return
        if (old.id != id) return
        active = old.copy(
            state = state,
            progress = progress.coerceIn(0, 100),
            detail = detail,
            updatedAt = System.currentTimeMillis()
        )
        persistLocked()
    }
''',
'''    fun update(id: Long, state: String, progress: Int, detail: String) {
        val old = active ?: return
        if (old.id != id) return
        // Ignore stale, unknown, or terminal-state updates. A completed/cancelled
        // task must never be resurrected by a late worker callback.
        if (old.state !in ACTIVE_STATES || state !in UPDATE_STATES) return
        active = old.copy(
            state = state,
            progress = maxOf(old.progress, progress.coerceIn(0, 99)),
            detail = detail.trim().take(MAX_DETAIL_LENGTH),
            updatedAt = System.currentTimeMillis()
        )
        persistLocked()
    }
''',
"Reject stale task updates and prevent progress regression")

replace_once(
'''    fun finish(id: Long, state: String, detail: String) {
        val old = active ?: return
        if (old.id != id) return
        active = old.copy(
            state = state,
            progress = if (state == "succeeded") 100 else old.progress,
            detail = detail,
            updatedAt = System.currentTimeMillis()
        )
        if (state in listOf("succeeded", "failed", "cancelled", "interrupted")) {
            appendHistoryLocked(active!!)
        }
        persistLocked()
    }
''',
'''    fun finish(id: Long, state: String, detail: String) {
        val old = active ?: return
        if (old.id != id) return
        // Terminal transitions are one-way. Duplicate or late completion signals
        // cannot overwrite the first final result.
        if (old.state !in ACTIVE_STATES || state !in TERMINAL_STATES) return
        active = old.copy(
            state = state,
            progress = if (state == "succeeded") 100 else old.progress,
            detail = detail.trim().take(MAX_DETAIL_LENGTH),
            updatedAt = System.currentTimeMillis()
        )
        appendHistoryLocked(active!!)
        persistLocked()
    }
''',
"Make task completion terminal and immutable")

replace_once(
'''                it.optString("title"),
                it.optString("role"),
                it.optString("state", "unknown"),
                it.optInt("progress").coerceIn(0, 100),
                it.optString("detail"),
''',
'''                it.optString("title").take(MAX_TITLE_LENGTH),
                it.optString("role").take(MAX_ROLE_LENGTH),
                it.optString("state", "unknown").let { state -> if (state in ACTIVE_STATES || state in TERMINAL_STATES) state else "interrupted" },
                it.optInt("progress").coerceIn(0, 100),
                it.optString("detail").take(MAX_DETAIL_LENGTH),
''',
"Bound and normalize restored task records")

path.write_text(s, encoding="utf-8")
print("ALO Build 19 task-ledger hardening patch applied")
