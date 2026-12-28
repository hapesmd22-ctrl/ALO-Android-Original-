# ALO Build 23 — Task Intelligence

## Baseline
- Parent: Build 22 commit a1a7a1b3b6ca98b60cc665dd133fe97e92daa609
- Branch: alo-build-23-task-intelligence
- Package: com.alo.app
- Target versionCode: 34
- Target versionName: 23.0-Task-Intelligence
- Preserve all Build 22 behavior, settings, screens, permissions, and signing identity.
- Do not use Build 20 as a source.

## Scope
1. Improve Bengali natural-language instruction interpretation.
2. Add bounded multi-step task planning with explicit step states.
3. Keep task context and progress visible in task history.
4. Improve voice-session context continuity without changing existing voice controls.
5. Add retry only for safe, idempotent steps; never automatically repeat sends, calls, payments, deletes, or sharing.
6. Preserve immediate Stop/Cancel and stale-action rejection from Build 22.

## Engineering constraints
- Patch the original source archive through exact-match scripts; abort on source drift.
- Do not replace existing flows or remove UI.
- Add focused static checks and regression checks for Build 17, 18, 19, 21, and 22.
- Build and sign with the existing persistent development key.
- Verify package, version, and certificate before artifact upload.
- Physical-device validation remains required after CI.

## Acceptance criteria
- Ambiguous or incomplete instructions ask for clarification rather than guessing.
- Multi-step plans have bounded step count and bounded text sizes.
- Each step has a deterministic state transition and cannot be resurrected after terminal completion or cancellation.
- Side-effecting actions require the existing confirmation path and are never retried automatically.
- Stop/Cancel prevents queued or stale actions from dispatching.
- Existing features remain available and regression checks pass.
