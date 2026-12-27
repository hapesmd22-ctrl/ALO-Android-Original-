# ALO Implementation Report — Notification Stop Controls

Date: 2026-12-27
Branch: alo-preservation-audit
Implementation commit: 30fd9c2ba1c2e95a007c4524cc491c6db0c426ee
Successful build run: 52103642513

## Changes implemented through a reproducible build patch

The repository stores the original Android project as a ZIP archive. To preserve that archive and avoid replacing the original source, the branch now contains scripts/apply_alo_safety_patch.py. The workflow extracts the ZIP, applies this exact-match patch, and then compiles the result. The script refuses to continue if any expected source block is missing or duplicated.

### Wake Word
- Foreground notification now includes a Wake Word Stop action.
- The Stop action clears the persisted wakeword preference and stops WakeWordService.
- The notification is ongoing while the service is active, with an explicit Stop action.

### Live Voice
- Foreground notification now includes a Live Stop action.
- The action routes to LiveService stopAll, which releases audio, WebSocket, screen-share, wake-lock and overlay resources.
- Stop intent returns START_NOT_STICKY so Android is not asked to restart a deliberately stopped session.

### Screen Share
- While sharing is active, the Live notification adds a separate Stop Screen Share action.
- Stopping screen share leaves Live Voice running and returns the foreground-service type to microphone only.
- Notification content/actions are refreshed as sharing starts and stops.
- Partial setup failures now call stopScreen cleanup.
- stopScreen snapshots and clears its resource references before releasing them, making repeated MediaProjection stop callbacks safer.

## Validation completed

- The patch script was run against the extracted original source in the audit container: all eight exact source replacements applied.
- Static checks confirmed the PendingIntent import, Wake Word Stop action, preference clearing, Live Stop action, Screen Share Stop action, screen_stop intent and projection cleanup code.
- GitHub Actions run 52103642513 completed successfully. Archive verification, extraction, patch application, Gradle assembleDebug and artifact upload all succeeded.
- Artifact ALO-debug-apk was created (4,793,932 bytes; artifact ID 17972764690).
- The APK was downloaded and verified as a valid Android package archive. Local copy SHA-256: 3a091c12a791452023b530e03bacbd89f529492e916bc724847ec83efb5a76ca.
- This is a Debug APK. It is not a production/release-signed build and has not yet been tested on a physical phone.

## Safety and preservation boundary

- Original ZIP archive remains unchanged.
- Main branch remains unchanged.
- Only the preservation branch contains the patch script and workflow change.
- These controls provide explicit user stop affordances; they do not grant extra permissions or enable hidden screen capture.
- Physical-device validation is still required, especially Android notification actions, Wake Word microphone shutdown, Live stop, and stopping screen projection while Live remains active.

## Next

1. Install and test the Debug APK on a physical Android device.
2. Test notification Stop actions and verify microphone/screen capture stop immediately.
3. Continue with secret-store recovery messaging and local-auth/admin-role audit after this patch is validated.
4. Do not merge into main without explicit user approval.