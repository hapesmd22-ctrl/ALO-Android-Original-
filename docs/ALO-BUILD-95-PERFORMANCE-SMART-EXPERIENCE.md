# ALO Build95 — Performance & Smart Experience

## Baseline and release identity
- Parent: Build94 commit `5e54418aa0258830c86c0b9bdc801b061bf0f361`.
- Branch: `alo-build-95-performance-smart-experience`.
- Package identity must remain `com.alo.app`.
- Target version: `versionCode = 106`, `versionName = "95.0-Performance-Smart-Experience"`.
- Preserve the existing signing identity, Admin identity, encrypted token/session handling, app data, permissions, navigation and all Build94 features.

## Scope
1. **Performance:** profile startup and main-thread work before changing it; remove only verified redundant work, keep network and disk operations off the UI thread, and avoid speculative caching.
2. **AI Assistant:** improve responsiveness and state handling without changing provider/API contracts or existing conversation behavior.
3. **Live Voice:** inspect lifecycle, permission, audio focus and cancellation paths; prevent duplicate starts and stale callbacks while preserving current voice modes.
4. **Security:** retain Build92–94 encrypted-token and UID checks; add regression assertions rather than weakening authentication.
5. **Battery:** audit timers, handlers, observers and background work; ensure work is lifecycle-bound and does not run unnecessarily while the app is not visible.
6. **UI/UX:** make only additive, low-risk feedback improvements after performance and lifecycle checks.
7. **Regression:** verify package/version, Admin UID/email, encrypted token access, startup path, key navigation and Build91 3D particle/bubble entry points.

## Delivery gates
- Source inspection first; no blind mass replacement.
- Every patch must have a matching verifier and fail closed if an expected source anchor is missing or duplicated.
- Build and signing must complete in GitHub Actions.
- Verify APK package, version, signing certificate and SHA-256 before publishing any download link.
- A successful CI build is not proof of real-device end-to-end voice/backend behavior; those require device validation.
- Do not merge into `main` or replace the Build94 baseline during development.

## Initial work
This branch and plan establish the isolated Build95 workstream. Feature implementation follows source inspection and measurable regression checks; no feature is marked complete until its verifier passes.
