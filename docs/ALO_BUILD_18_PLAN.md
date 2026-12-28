# ALO Build 18 — Secure Session & Reliability

Status: implementation branch created from the fully tested Build 17 baseline. Build 17 device acceptance was reported successful by the owner on 2026-12-28.

## Preservation and versioning
- Repository: hapesmd22-ctrl/ALO-Android-Original-
- Base: alo-build-17-unified
- Work branch: alo-build-18-security-session
- Preserve main and the original ZIP byte-for-byte.
- Package: com.alo.app
- Build 17: versionCode 28 / versionName 17.4-Premium-Voice-Permissions
- Build 18 target: versionCode 29 / versionName 18.0-Secure-Session-Reliability
- Reuse the existing persistent Development Key; pin the known Build 17 certificate SHA-256.
- Do not merge into main without separate explicit approval.

## Baseline already present in Build 17
- On-demand microphone permission and bounded speech-recognition retry.
- Foreground Stop controls for Wake Word, Live Voice and Screen Share.
- Fixed owner/Admin identity checks tied to the authenticated account.
- Android Keystore AES-GCM storage for Supabase access and refresh tokens.
- Secret Store encryption/recovery messaging and static security regression checks.
- User-reported physical-device validation of Build 17, including upgrade from Build 16, Live Voice/Wake Word, permission revoke/regrant, Accessibility Stop/Cancel and Screen Share start/stop.

## Build 18 implementation
1. Fail-closed token migration: check that legacy plaintext token removal actually commits after encryption. If cleanup fails, persist a recovery status and do not return/use the token from the migration path.
2. Credential write consistency: record legacy-cleanup failures after encrypted token writes, rather than silently ignoring SharedPreferences commit results.
3. Session integrity: reject incomplete Supabase session responses (missing access token, user ID or email); commit user/session metadata synchronously and clear partial token writes if persistence fails.
4. Regression gates: statically verify AES-GCM/Keystore use, cleanup failure handling, no plaintext token reads, backup exclusions and stable package identity.
5. Build and signing: compile Debug APK, sign with the existing persistent Development Key, verify package/version/certificate and publish a 30-day CI artifact.

## Explicitly out of scope
- No broad new Android permissions.
- No silent background microphone or screen capture.
- No autonomous sending of messages, calls, or disclosure of personal data.
- No changes to Supabase schema, Admin assignment, production Auth settings, original archive or main.
- Leaked-password protection remains a Supabase Dashboard Auth setting; current project audit reports it disabled and available Supabase tools do not expose a supported write for that setting. It must not be represented as fixed by Android code.

## Acceptance gates
- Original ZIP SHA-256 remains 64019fc5b7e9529669a4a6cec3918c6768df956f281e7a7727b4e9732b0261a5.
- Build 17 patch sequence and Build 18 patch apply without fuzzy edits.
- Build 17 and Build 18 static regression checks pass.
- Gradle assembleDebug succeeds.
- APK package com.alo.app, versionCode 29, versionName 18.0-Secure-Session-Reliability verified.
- Signing certificate SHA-256 equals 0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac.
- APK checksum, artifact ID, workflow run and expiry recorded.
- Build 18 physical-device checks remain pending until owner installs and tests this new build, especially existing-session upgrade, sign-in, token refresh, logout and re-login recovery.

## Supabase audit
The project is currently ACTIVE_HEALTHY. Security lint currently reports one warning: Leaked Password Protection is disabled. This is a Dashboard Auth setting, not a SQL or APK patch; no change is made in this branch.
