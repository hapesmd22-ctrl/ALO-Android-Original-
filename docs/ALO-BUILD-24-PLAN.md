# ALO Build 24 — Live Conversation & Agent Intelligence

## Baseline
- Parent: user-validated Build 23
- Parent commit: 2b214b0dfd6646ffb3f01d68bb8e6fccefda0403
- Branch: alo-build-24-live-agent-intelligence
- Package: com.alo.app
- Target versionCode: 35
- Target versionName: 24.0-Live-Agent-Intelligence
- Preserve every Build 23 feature, setting, screen, permission, voice control, and signing identity.
- Additive changes only. Do not use Build 20 or replace the validated baseline.

## Implementation goals
1. Integrate the bounded Build 23 task planner into the active agent execution path, rather than leaving it as an isolated model.
2. Carry live voice-session context across follow-up instructions while retaining existing voice controls.
3. Make multi-step task progress and outcomes visible in the existing task history.
4. Ask for clarification when a task is ambiguous or incomplete; never infer missing high-impact details.
5. Permit retries only for safe, idempotent operations. Never automatically repeat sends, calls, payments, deletes, posts, or sharing.
6. Preserve immediate Stop/Cancel, task ownership checks, stale-action rejection, and existing confirmation gates.
7. Keep Android permissions and user confirmation boundaries intact.

## Engineering requirements
- Start from the exact Build 23 branch head and retain its source archive checksum.
- Inspect the active agent and voice-session source before patching. Use exact-match patching; abort on source drift.
- Do not change or remove existing voice UI/control paths.
- Add focused tests for planner-to-agent integration, task lifecycle, cancellation, confirmation boundaries, and selected Build 17/18/19/21/22/23 regressions.
- Build versionCode 35 / versionName 24.0-Live-Agent-Intelligence.
- Sign with the same persistent development key and verify the certificate fingerprint before artifact upload.
- Device validation remains required; CI success is not proof of on-device behavior.

## Acceptance criteria
- The active agent receives a bounded, explicit step plan for multi-step user instructions.
- Task history reflects the actual step states, not just a separately generated plan.
- Follow-up voice turns preserve relevant task context without confusing separate tasks.
- Stop/Cancel prevents queued and stale actions from dispatching.
- Side-effecting actions require the existing confirmation path and are never automatically retried.
- Existing Build 23 behavior remains available and passes regression checks.
