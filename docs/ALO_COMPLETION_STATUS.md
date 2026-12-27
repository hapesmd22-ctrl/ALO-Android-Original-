# ALO Completion Status

Audit date: 2026-12-27  
Working branch: `alo-preservation-audit`  
Main branch: unchanged  
Original archive: unchanged

## Progress estimate

**Estimated overall completion: 70%**  
**Estimated remaining work: 30%**

This is a planning estimate, not a measured test-coverage score. The original project does not yet have a finalized acceptance checklist, and several features are present in source without verified end-to-end behavior.

## Implemented and verified in repository / backend

- Original Android project ZIP is preserved with its recorded SHA-256.
- Reproducible GitHub Actions Debug APK workflow exists.
- Wake Word, Live Voice, and Screen Share notifications include explicit stop actions.
- Screen Share cleanup handles partial setup failures and repeated stop callbacks.
- Supabase owner/Admin identity is bound to the designated authenticated account; local profile labels cannot grant Admin.
- Legacy local account creation path is disabled in the patched build.
- Supabase `alo_profiles` has RLS enabled with authenticated users restricted to reading their own row.
- Database grants for `authenticated` on `alo_profiles` are SELECT-only.
- Supabase project is currently ACTIVE_HEALTHY.
- Secret Store recovery states are surfaced instead of silently treating unreadable values as absent.
- Supabase access/refresh tokens are stored using Android Keystore AES-GCM encryption in the patched build.
- The build workflow now runs static security regression checks before Gradle compilation.
- Refresh-token corruption now triggers recovery even if the access token is still present.
- Successful encrypted-token reads also attempt to remove any legacy plaintext token copy; cleanup failure is fail-closed.

## Outstanding work

### Must complete before release
- Complete Debug APK build after the latest token-recovery changes.
- Physical-device validation of login, app restart, token refresh, logout, token recovery, and Admin-only controls.
- Physical-device validation of Wake Word, Live Voice, notification stop actions, and Screen Share shutdown.
- Verify Android permissions and privacy controls on the target Android version/device.
- Resolve the remaining Supabase warning: leaked-password protection is disabled. The connected Supabase tools do not expose this Auth setting.
- Add/execute regression tests for major existing feature groups.
- Prepare a production Release build and confirm signing configuration. The previous APK is Debug, not release-signed.

### Feature verification still required
- Gemini/Groq API calls, quota/error handling, and key recovery.
- Voice recognition, text-to-speech, Live Voice/WebSocket reliability, and background restrictions.
- Accessibility actions and user-confirmed sensitive actions.
- Media import/export, gallery saving, and video transformation.
- Project import/editor/preview and any publishing integrations.
- 2D/3D office, agent orchestration, and game logic.
- Backup/restore behavior and data retention.

## Current CI runs

- Run 11: `52118540717` — static security checks passed; Gradle build was in progress at the last check.
- Run 12: `52118628181` — queued after the legacy-token cleanup hardening change.

## Preservation boundaries

- Do not merge this branch into `main` without explicit user approval.
- Do not modify or replace the original ZIP archive.
- Do not mark a feature complete based only on source-code presence or a successful APK compilation.
- Do not claim physical-device validation unless the user reports the result or an actual device test is available.
