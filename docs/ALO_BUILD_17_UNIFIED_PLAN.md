# ALO Build 17 — Unified Upgrade Plan

Status: Build 17 CI Run #14 completed successfully: source checks, Gradle compile, persistent signing, APK package/version/certificate verification, and artifact upload all passed. Physical-device validation remains pending.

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

## Work started on 2026-12-28
- Added `scripts/apply_alo_build17_patch.py`: removes the first-launch blanket request for microphone, camera, SMS, calls, contacts and notifications; requests microphone permission only when Live Voice is explicitly started; rechecks microphone permission before speech recognition; and uses bounded exponential retry backoff for recoverable speech recognition errors.
- Added `scripts/verify_alo_build17.py` with static regression gates for permission timing, Bengali recognition, retry bounds, existing stop controls, task-history bounds, and package identity.
- Updated the persistent-signed workflow on this feature branch to set versionCode 28 / versionName `17.4-Premium-Voice-Permissions`, verify the preserved archive with its actual SHA-256 (`64019fc5b7e9529669a4a6cec3918c6768df956f281e7a7727b4e9732b0261a5`), apply the Build 17 patch, run static checks, compile and sign with the persistent Development Key. The previous expected value was a Git blob SHA-1, not a SHA-256; this caused the first CI run to stop at archive verification.
- The exact-match patch was applied successfully to a fresh extraction of the preserved source archive in the working environment.
- With the user's explicit approval, added only a minimal `workflow_dispatch` bootstrap file on `main`; no Android source or original ZIP was changed there.
- Build 17 Run #8 (`52204233452`) passed source verification, all static regression gates, Android APK compilation, persistent-key signing and artifact upload. The APK artifact was downloaded and inspected: 4,884,995-byte APK; SHA-256 `cc40630e61802318e0d2d4bd33e9b35265fce9f4bf8988efecaa12e5a98495ec`; signing certificate SHA-256 `0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac`; certificate subject `CN=ALO Development, OU=Android, O=ALO, L=Patharghata, ST=Barguna, C=BD`. The workflow's `apksigner verify --verbose` succeeded.
- Added a further CI gate to verify package `com.alo.app`, versionCode 28, versionName `17.4-Premium-Voice-Permissions`, and the pinned signing certificate SHA-256 before upload. Run #10 (`52204615729`) is currently rebuilding with this gate.
- Physical-device checks remain required: wake-word, Live Voice lifecycle, permission denial/regrant, accessibility stop/cancel, screen-share start/stop, and sensitive-action confirmation. These cannot be truthfully marked complete without testing on a real Android device.


## Final CI validation — 2026-12-28
- Run #14: https://github.com/hapesmd22-ctrl/ALO-Android-Original-/actions/runs/52205532001 — conclusion: success.
- Verified APK metadata: package `com.alo.app`, versionCode `28`, versionName `17.4-Premium-Voice-Permissions`.
- Verified signer certificate SHA-256: `0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac`; certificate subject identifies ALO Development.
- APK SHA-256: `03bf5d3f12db9e3a26e9a57ebe02354b504e99d586be9211ff943c94f9174994`; size 4,884,995 bytes.
- Artifact ID: `18013199653`; artifact expires 2027-01-27.
- Remaining acceptance work is device-only: install over the user's tested Build 16 to confirm update continuity, then test wake-word, Live Voice start/stop and permission denial/regrant, accessibility stop/cancel, screen-share consent/start/stop, and confirmation gates for sensitive actions. Do not claim these are passed until the user tests on a physical Android device.
