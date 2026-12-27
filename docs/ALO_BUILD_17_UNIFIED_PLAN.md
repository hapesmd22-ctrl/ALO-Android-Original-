# ALO Build 17 — Unified Upgrade Plan

Status: implementation branch prepared; source audit completed; feature implementation and Build 17 validation pending.

## Baseline and versioning
- Repository: hapesmd22-ctrl/ALO-Android-Original-
- Base branch: alo-preservation-audit
- Work branch: alo-build-17-unified
- Preserve `main` and the original source archive unchanged.
- Package: `com.alo.app`
- Current source archive baseline: versionCode 26 / versionName `17.2-Premium-Voice-Permissions`.
- Build 16 baseline is expected to be versionCode 27 / versionName `17.3-Premium-Voice-Permissions`.
- Proposed Build 17 target: versionCode 28 / versionName `17.4-Premium-Voice-Permissions`.
- Do not merge this branch into `main` without separate explicit approval.

## Existing implementation discovered
The active source already contains SpeechRecognizer-based voice input, WakeWordService, LiveService with live audio/TTS, MediaProjection screen sharing, AloAccess accessibility automation, AloAgentTasks, and AloCreatorAgent. Build 17 should harden and integrate these systems rather than create duplicate services.

## Unified workstreams
1. Voice intelligence: Bengali speech recognition, intent parsing, conversation continuity, interruption/stop behavior, clear failure recovery.
2. Phone control: permission-gated actions, visible status, explicit confirmation for sensitive actions, and reliable cancellation.
3. Smart automation: task planning, bounded steps/timeouts, state checks before and after actions, safe failure handling, and task history.
4. Screen sharing: Android consent flow, visible foreground notification, session-bound capture, explicit stop, cleanup on all failure paths.
5. Security and privacy: least-privilege permission requests, no silent background capture, no automatic SMS/call/contact actions, protected secrets/tokens, fixed owner identity checks, and no secret values in logs.
6. Quality: add automated regression checks and execute compile/static checks before APK signing; device-dependent behavior must remain marked unverified until tested on a real device.

## Mandatory safety rules
- Ask for each sensitive Android permission only when the related feature is first used, explain its purpose, and allow denial without breaking unrelated features.
- Never request every permission at first launch.
- Require user confirmation before sending a message, placing a call, sharing personal/contact data, or performing an irreversible action.
- Screen capture must begin only after Android's user-visible MediaProjection consent and must have a persistent stop control.
- Accessibility automation must act only on the user's explicit task and provide a clear stop/cancel path.
- Do not store provider keys, access tokens, signing material, or passwords in source files, logs, or documentation.

## Validation gates
- Static source/manifest regression checks pass.
- Gradle Debug build succeeds.
- APK is signed with the same persistent Development Signing Key as the tested Build 16; verify certificate SHA-256 equality before release.
- APK package/version metadata is verified.
- Artifact filename, size, checksum, expiry, and workflow logs are recorded.
- Physical-device checks are required for wake-word, Live Voice lifecycle, permission denial/regrant, accessibility stop/cancel, screen-share start/stop, and sensitive-action confirmation.
- Do not claim full completion or provide a final APK until all CI gates pass. Report device-only checks separately.

## Source preservation
The repository ZIP is the source of truth. Keep it byte-identical and implement changes through reviewed, exact-match, fail-closed patch scripts in `scripts/`. Any patch must stop if its expected source context is not found exactly once. Treat `app/src/main/java/com/alo/app/AloV6.kt` as the active Gradle source; do not overwrite it with legacy duplicate files.
