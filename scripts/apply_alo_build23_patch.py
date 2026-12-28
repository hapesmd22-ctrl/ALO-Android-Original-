#!/usr/bin/env python3
"""ALO Build 23: add a bounded, deterministic task-plan model without replacing existing flows."""
from pathlib import Path

target = Path("app/src/main/java/com/alo/app/AloTaskPlan.kt")
if not target.parent.is_dir():
    raise SystemExit(f"Build 23: source package directory missing: {target.parent}")
if target.exists():
    raise SystemExit(f"Build 23: {target} already exists; refusing to overwrite")

source = r'''package com.alo.app

/**
 * Bounded task-plan primitives for ALO's multi-step agent.
 *
 * This component deliberately does not execute actions. It only structures
 * explicit user instructions; the existing agent remains responsible for
 * permissions, confirmations, dispatch, and cancellation.
 */
object AloTaskPlan {
    const val MAX_STEPS = 8
    const val MAX_INSTRUCTION_LENGTH = 2000
    const val MAX_STEP_LENGTH = 300

    enum class State { QUEUED, RUNNING, SUCCEEDED, FAILED, CANCELLED }

    data class Step(
        val index: Int,
        val instruction: String,
        val state: State = State.QUEUED,
        val requiresConfirmation: Boolean = false
    )

    data class Plan(
        val originalInstruction: String,
        val steps: List<Step>
    )

    private val sequenceMarkers = Regex(
        """(?i)\s*(?:,\s*তারপর\s+| তারপর\s+| এরপর\s+| এবং তারপর\s+| then\s+| after that\s+)"""
    )
    private val numberedMarker = Regex("""(?m)(?:^|\s)(?:\d{1,2}[.)]|[•▪])\s+""")
    private val sensitiveAction = Regex(
        """(?i)(?:send|পাঠা|প্রেরণ|কল কর|call |delete|মুছে|ডিলিট|পেমেন্ট|payment|pay |শেয়ার|share |post |প্রকাশ কর)"""
    )

    fun create(instruction: String): Plan {
        val normalized = instruction.trim().take(MAX_INSTRUCTION_LENGTH)
        if (normalized.isBlank()) return Plan("", emptyList())

        val numbered = numberedMarker.split(normalized)
            .map { it.trim().trim(',', ';', '।', '.') }
            .filter { it.isNotBlank() }
        val rawSteps = if (numbered.size > 1) numbered else
            sequenceMarkers.split(normalized).map { it.trim() }.filter { it.isNotBlank() }

        val bounded = rawSteps.take(MAX_STEPS).mapIndexed { index, raw ->
            val text = raw.take(MAX_STEP_LENGTH).trim()
            Step(
                index = index + 1,
                instruction = text,
                requiresConfirmation = sensitiveAction.containsMatchIn(text)
            )
        }.filter { it.instruction.isNotBlank() }

        return Plan(normalized, bounded)
    }

    /** Only safe, read-only steps may be considered retryable by callers. */
    fun mayRetry(step: Step): Boolean =
        step.state == State.FAILED && !step.requiresConfirmation &&
            !sensitiveAction.containsMatchIn(step.instruction)

    fun transition(step: Step, next: State): Step? {
        val allowed = when (step.state) {
            State.QUEUED -> setOf(State.RUNNING, State.CANCELLED)
            State.RUNNING -> setOf(State.SUCCEEDED, State.FAILED, State.CANCELLED)
            State.SUCCEEDED, State.FAILED, State.CANCELLED -> emptySet()
        }
        if (next !in allowed) return null
        return step.copy(state = next)
    }
}
'''
target.write_text(source, encoding="utf-8")
print("ALO Build 23 bounded task-plan model added")
