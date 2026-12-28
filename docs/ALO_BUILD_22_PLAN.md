# ALO Build 22 — Additive Reliability Plan

## Baseline and preservation contract
- Base branch: \`alo-build-21-preserve-build19\` (Build 21).
- Build 20 is not used.
- Build 19 and Build 21 source, branches, and release artifacts remain untouched.
- The original source archive is retained and verified by SHA-256 before every build.
- Build 22 applies the existing safety, token-security, Build 17, Build 18, Build 19, and Build 21 patch chain before the new Build 22 patch.
- No existing feature, setting, screen, or user-facing entry point is intentionally removed or disabled.

## Build 22 implementation
1. Add an explicit task ownership/running-state query to the existing task ledger.
2. Reject a delayed AI action if the user pressed Stop while the model request was in flight.
3. Re-check cancellation after confirmation dialogs and immediately before confirmed click/Send actions.
4. Persist the user's Stop action as a terminal cancelled task immediately, rather than waiting for a worker thread to return.
5. Retain Build 21's verified Accessibility gestures and single-attempt Send behavior.

## Verification gates
- Existing safety/security and Build 17/18/19/21 verifiers must pass.
- Build 22 cancellation and feature-preservation verifier must pass.
- Gradle assembleDebug must succeed.
- APK package must remain \`com.alo.app\`, versionCode 33, versionName \`22.0-Cancellable-Agent-Reliability\`.
- Persistent signing certificate SHA-256 must match the pinned Build 21 certificate.
- CI success is not a substitute for physical-device testing.

## Known limits
Android Accessibility, foreground-service, and application lifecycle restrictions remain in force. A cancellation request cannot undo an external action already completed before Stop was received. The new guards prevent queued/stale actions from being dispatched after cancellation is observed; they do not claim to reverse an action already sent to another app.
