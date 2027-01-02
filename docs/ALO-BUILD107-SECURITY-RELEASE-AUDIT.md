# ALO Build107 — Security & Release Readiness Audit

**Audit baseline:** Build107, commit `1123345dc46c5e3e2367c288702545071cf0d353`  
**Audit branch:** `alo-build107-security-release-audit`  
**Scope:** Static review of the Build107 source backup, Android manifest, Gradle configuration, authentication/storage code, Supabase policy SQL, WebView use, and GitHub Actions workflow.  
**Status:** Initial static pass; not a penetration test, runtime security test, Play policy approval, or production release sign-off.

## Executive summary

Build107 has several good foundations: provider credentials and Supabase session tokens use AES-GCM with Android Keystore-backed keys; Supabase client code requires HTTPS and rejects service-role/secret keys; the workflow declares `contents: read`; the APK package/version/signing certificate were verified by the Build107 workflow; and the user has separately confirmed installation and functional testing on a phone.

**Release is not yet production-ready.** The current pipeline assembles the Debug variant and manually signs that APK with the persistent development key. The manifest also exposes powerful Accessibility, SMS, call, contacts, overlay, microphone, camera and location capabilities that need a distribution-policy and disclosure review. Backup rules omit the encrypted long-term-memory preference store and the encrypted project files, so Android device restore can leave ciphertext without the original Keystore key.

## Findings

### P1 — Production release variant is not built

**Evidence**
- `app/build.gradle.kts`: release signing is conditional on environment variables; `release` has minification disabled.
- `.github/workflows/alo-build74-multi-file-development-engine.yml`: the pipeline runs `gradle ... assembleDebug`, then signs the resulting Debug APK with a persistent development keystore.
- The workflow verifies package `com.alo.app`, versionCode 118, versionName `107.0-Premium-Experience-Final`, and the expected certificate fingerprint. This is useful identity verification, but does not turn a Debug variant into a production Release variant.

**Risk**  
The current artifact is a successfully built and signed test/debug APK, not a separately built production release. Do not label it as a Play-ready release or upload it as the production artifact.

**Recommended action**  
Create a dedicated release pipeline that builds `assembleRelease` (and `bundleRelease` if Play distribution is intended), uses a dedicated production signing configuration, verifies the resulting package/version/certificate, and publishes a checksum and release notes. Preserve the existing development key for continuity with the installed Build107 app; do not rotate it or replace the installed app's signing identity without an explicit migration plan.

### P1 — Accessibility Service is highly privileged; store-policy eligibility is unresolved

**Evidence**
- `app/src/main/AndroidManifest.xml` exports `.AloAccess` with `BIND_ACCESSIBILITY_SERVICE`.
- `app/src/main/res/xml/accessibility_config.xml` enables window-content retrieval, interactive-window retrieval, screenshots and gestures, and subscribes to multiple window/content/click/focus events.
- `AloV6.kt` reads `rootInActiveWindow`, dispatches gestures and invokes screenshot capability.

**Risk**  
This gives the app broad visibility into on-screen content and the ability to interact with other apps. Android's system-level enablement is a meaningful user control, but it does not by itself satisfy app-store disclosure, consent, data-minimization or Accessibility API eligibility requirements.

**Recommended action**  
Before public store distribution, document the exact user-facing feature that requires each capability, provide a prominent in-app disclosure before directing users to enable the service, explain what screen content is processed or transmitted, keep actions user-directed, and complete the applicable store declaration/policy review. If the intended general-purpose automation use is not eligible, do not ship this service through that store.

### P1 — Encrypted memory and project files are not covered by the backup exclusions

**Evidence**
- `alo_data_extraction_rules.xml` and `alo_backup_rules.xml` exclude `alo_secrets`, `alo_auth` and `alo_auth_secure`.
- `AloHybridMemory.kt` stores encrypted long-term memory in SharedPreferences named `alo_memory_secure_v1`; that preference file is not excluded.
- `AloProjectBackend.kt` and `AloProjectAuth.kt` store encrypted project configuration and auth-session files under `filesDir/alo-development-projects`; that directory is not excluded.
- These AES-GCM values are encrypted with Android Keystore keys. Keystore keys are not ordinarily transferred with Android Auto Backup/device transfer.

**Risk**  
A restored device may receive ciphertext without the key required to decrypt it. Long-term memory may silently fall back to an empty/legacy value, while project configuration/session files may become unreadable. This is a restore/reliability and privacy-data lifecycle issue.

**Recommended action**  
Choose an explicit backup policy. For a strict no-cloud-backup posture, exclude `alo_memory_secure_v1` and `files/alo-development-projects` from both cloud backup and device transfer. If memory continuity is required, implement a separately designed, user-controlled encrypted export/import flow with a recovery secret; do not back up raw tokens or rely on transferring Android Keystore keys.

### P2 — Sensitive permissions need minimization and distribution review

**Evidence**
- Manifest declares `SEND_SMS`, `CALL_PHONE`, `READ_CONTACTS`, location, camera, microphone, notifications, overlay and foreground-service permissions.
- The app contains explicit UI entries for Contacts, SMS and Phone calls; SMS sends after a confirmation guard, contact lookup reads the contact provider, and a separate voice command path uses `ACTION_CALL` after confirmation. Another dial path uses `ACTION_DIAL`.

**Risk**  
These permissions expand the app's impact if compromised and can trigger additional store declaration/review requirements, particularly SMS/call-related permissions and Accessibility use.

**Recommended action**  
Keep only permissions needed by shipped features, request them just in time, maintain clear purpose text and consent, and verify the current distribution channel's restricted-permission rules. Prefer `ACTION_DIAL` where direct calling is not essential.

### P2 — Remote JavaScript and 3D assets are runtime supply-chain dependencies

**Evidence**
- `AloV10AvatarView` enables JavaScript in a WebView and loads Three.js modules from jsDelivr plus a GLB model from an external GitHub Pages host.
- The website code preview WebView enables JavaScript for user-provided HTML; file/content access is disabled and no `addJavascriptInterface` use was found in the reviewed sources.

**Risk**  
The 3D avatar can change or fail independently of the APK if remote assets or CDN content change. User-provided preview HTML can execute script and make network requests inside the preview context, even though the reviewed preview does not expose a native JavaScript bridge.

**Recommended action**  
Pin and preferably self-host reviewed avatar assets and libraries, document external network destinations, and keep the preview WebView isolated from local files and native bridges. Consider a network allowlist or a clear preview warning for untrusted HTML.

### P2 — Automated test and dependency-integrity coverage is thin

**Evidence**
- No app unit/instrumentation test source directories or test classes were present in the inspected source snapshot.
- No Gradle wrapper, dependency lockfile or Gradle dependency-verification metadata was found.
- CI uses Gradle 8.7 and version-tagged GitHub Actions such as `actions/checkout@v4` and `actions/upload-artifact@v4`.

**Risk**  
The successful Build103–107 verifier scripts and phone smoke test are valuable, but they do not provide repeatable unit, integration, permission-flow or regression coverage. Floating action tags and unlocked dependencies leave less supply-chain reproducibility than a pinned setup.

**Recommended action**  
Add a Gradle wrapper, dependency locking/verification, pin third-party Actions to reviewed commit SHAs, and add tests for auth/session lifecycle, encrypted-memory migration and restore behavior, permission-denied paths, SMS/call confirmation, and core voice/memory flows.

## Positive controls observed

- Provider secrets use AES/GCM/NoPadding and an Android Keystore key; failed decryption does not return plaintext.
- Supabase project configuration and session tokens are stored encrypted with Android Keystore-backed keys.
- Supabase client paths require HTTPS and reject service-role/secret credentials; the embedded Supabase key is a publishable/anon key, not a service-role secret.
- Supabase profile SQL enables RLS and permits authenticated users to read only their own profile; the Firebase RTDB rules default to deny at the root.
- No private keystore, `.env` file, private-key block, or recognizable GitHub/AWS secret-token pattern was found in the inspected Build107 source backup.
- Workflow permissions are explicitly limited to `contents: read`.
- Build107's workflow verified package identity, version and signing certificate; the user has confirmed a successful on-device install and functional test.

## Required next gates

1. Decide the backup/recovery policy for long-term memory and encrypted project data.
2. Complete Accessibility/SMS/Call/Contacts permission and store-policy review.
3. Implement a dedicated Release build/signing pipeline without changing the current installed app's signing identity unexpectedly.
4. Add automated regression/security tests and dependency-integrity controls.
5. Run a release-candidate audit on the actual Release APK/AAB, including manifest inspection, certificate/checksum verification and device testing.

**Conclusion:** Build107 is a user-tested, signed debug APK with useful local encryption controls. The current evidence does not support calling it production-release-ready yet. No application code or signing configuration was changed as part of this initial audit.
