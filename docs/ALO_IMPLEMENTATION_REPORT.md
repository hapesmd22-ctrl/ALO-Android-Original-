# ALO Implementation Report — Notification Stop Controls

Date: 2026-12-27
Branch: alo-preservation-audit
Implementation commit: 30fd9c2ba1c2e95a007c4524cc491c6db0c426ee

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
- GitHub Actions run 52103642513 was triggered by the preservation-branch workflow update. Archive verification, extraction and patch-application steps completed successfully. Build Debug APK was still running at the time this report was written; compile result and artifact availability are not yet confirmed.

## Safety and preservation boundary

- Original ZIP archive remains unchanged.
- Main branch remains unchanged.
- Only the preservation branch contains the patch script and workflow change.
- These controls provide explicit user stop affordances; they do not grant extra permissions or enable hidden screen capture.
- Physical-device validation is still required, especially Android notification actions, Wake Word microphone shutdown, Live stop, and stopping screen projection while Live remains active.

## Next

1. Confirm GitHub Actions build result and inspect any compiler errors.
2. Download and install the Debug APK only after a successful build; test on a physical Android device.
3. Test notification Stop actions and verify microphone/screen capture stop immediately.
4. Continue with secret-store recovery messaging and local-auth/admin-role audit after this patch is validated.
5. Do not merge into main without explicit user approval.