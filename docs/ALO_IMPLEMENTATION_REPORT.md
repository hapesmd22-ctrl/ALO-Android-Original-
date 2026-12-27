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

## Security hardening — 2026-12-27

### Supabase project verified
- The Android source points to Supabase project `xmouzhjpawygusdhvwzc` (`alo-android-ai`); a separate `alo-official-store` project was left untouched.
- `public.alo_profiles` has RLS enabled. The only current policy is authenticated SELECT of the caller's own row (`auth.uid() = id`). The Data API table grant for authenticated is SELECT only; no client UPDATE/INSERT/DELETE grant was found.
- The signup trigger `auth.users → public.alo_assign_first_admin()` remains installed.
- Replaced first-signup-admin assignment with a default `user` assignment for all new signups. Existing profile roles were not modified (one existing admin and one user were present at audit time).
- Revoked EXECUTE on `public.alo_assign_first_admin()` from PUBLIC, anon and authenticated. Verified all three cannot execute it directly, while the auth.users trigger remains installed.
- Revoked unnecessary REFERENCES, TRIGGER and TRUNCATE table privileges on `public.alo_profiles` from anon, authenticated and service_role. Authenticated SELECT remains.
- Post-change Supabase security scan reports one remaining warning: leaked-password protection is disabled. The connected Supabase tools available here do not expose Auth password-security settings, so this setting still requires a dashboard change.

### Android source hardening
- Secret Store decryption failures are now recorded as a visible recovery status rather than silently appearing as “not configured”.
- Truncated/corrupt encrypted payloads are treated as recovery errors.
- Legacy plaintext secrets are no longer returned for use if encryption migration fails; the old value is preserved for manual recovery, and the settings UI tells the user to re-enter the key. Successful encryption clears the status.
- Removed the legacy on-device account creation/login path from the authentication screen. It now redirects to the Supabase EntryActivity; local first-account Admin creation is no longer reachable through that screen.
- The API-key settings cards now show encryption/recovery errors.

### Validation and artifact
- Reproducible patch script applied successfully against the preserved ZIP source.
- GitHub Actions run 52107711606 completed successfully: archive verification, extraction, patch application, Gradle assembleDebug and artifact upload all passed.
- Artifact ID: 17975393381; APK size: 4,869,076 bytes.
- Downloaded APK local SHA-256: `db6a71f6678f01a2e44eb270deacb66a1ec7b0eae208447f0c9a832aeaa3b21a`.
- This is a Debug APK, not a production/release-signed APK.
- The new security build has not yet been physically tested. Previous notification Stop-control build was tested by the user; the new auth/secret recovery changes still need device validation.
- Main branch and original ZIP remain unchanged. No merge was performed.


## Permanent Admin identity — 2026-12-27

- Designated owner identity: `mdhapes60@gmail.com`.
- Verified the matching, confirmed Supabase Auth user ID `9073839e-db71-4c6f-8242-c7cfb96dde35`; the existing `alo_profiles` row was already `admin`.
- Updated the `auth.users` trigger to assign `admin` only when the confirmed Auth email matches the designated email (case-insensitive, trimmed); every other account is assigned `user`.
- The trigger synchronizes both `public.alo_profiles.role` and Supabase `raw_app_meta_data.role`. It runs on signup and changes to email/email confirmation. Direct execution remains revoked from PUBLIC, anon and authenticated.
- Re-evaluated existing Auth users. Verification confirmed the designated account has `admin` in both Auth app metadata and profile; the other existing account remains `user` in both.
- Updated Android Admin gating to require an active local session plus matching Supabase session UID/email/token and the fixed owner email. Admin-only settings and the Secret Admin Companion entry point now use this centralized guard.
- Updated Supabase profile sync to compare Auth email and profile email; reject an Admin role for any other email; and only persist the fixed account as Admin.
- No user profile display name, display label, or user metadata can assign Admin. Main branch remains unchanged.
- GitHub Actions build #8 succeeded (run 52108711054). Artifact ID 17975961278. Extracted APK size 4,869,508 bytes; SHA-256 `94089dec96d758328065fee6f1c102542c1a8eb27af80916375286b17946a7ea`.
- This is a Debug APK and the new Admin/session checks require physical-device testing before release.
- Future Admin-only features should use a central capability/permission check and server-side authorization; do not rely on a hidden UI button or client-side role string alone.
