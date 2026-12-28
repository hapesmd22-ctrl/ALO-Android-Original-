# ALO Build 25 — Premium UI & Live Conversation

## Baseline and safety
- Parent branch: `alo-build-24-live-agent-intelligence`
- Parent commit: `c7b70e9ebe0775e2d5293655fb9c60337cf5f4e2`
- Package: `com.alo.app`
- Version: `36 / 25.0-Premium-UI-Live-Chat`
- Additive-only: preserve all existing Build 24 features, settings, permissions, data, account/session state, and signing identity.
- Keep the existing SharedPreferences namespace and keys. Do not clear, migrate, or rewrite user data.
- Existing saved theme selections must remain unchanged. Midnight Purple is the default only when no theme preference exists.

## Changes
1. Append Midnight Purple Luxe as a new theme without reindexing existing themes.
2. Replace the primary navigation with Home, Chat, Live, History, and Settings.
3. Move voice entry and screen sharing to a dedicated Live Conversation screen, reusing the existing LiveService and fallback speech engine.
4. Make Chat text-first; preserve message history, sending, attachments, screen-look, and task-stop behavior.
5. Add a Premium Settings landing page for themes, wallpapers, display/video backgrounds, Voice Studio, permissions, and the full original Settings screen.
6. Keep all original settings and feature destinations accessible.

## Validation
- Apply all previous safety/security and Build 17–24 patches before Build 25.
- Run all historical verifiers and the Build 25 verifier.
- Build, sign with the existing persistent development key, verify package/version/certificate, and upload the APK.
- CI is not physical-device validation; install over Build 24 and test on device before declaring Build 25 user-validated.
