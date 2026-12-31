# ALO Build85 Source Audit

Date: 2026-12-31
Target: Build85 New Year Celebration Edition
Audit branch: alo-build-85-new-year-celebration
Baseline: Build84, commit e08148d127bf48036e92b1aacf22b0018f3de5bc

## Baseline integrity

- The Build85 branch exists.
- Its current tree resolves to the exact Build84 baseline commit above.
- No application source or production workflow changes have been made during this audit.
- Build84 remains the user-validated baseline.

## Source layout and build provenance

- The repository stores the build workflow, patch scripts, verifier scripts, and selected Android support files.
- The main Android application source is reconstructed in CI from `Alo-android-alo-unified-703.zip`.
- The workflow verifies this archive against SHA-256:
  `64019fc5b7e9529669a4a6cec3918c6768df956f281e7a7727b4e9732b0261a5`.
- Build patches are applied to the extracted source in sequence, followed by verifier scripts, APK signing, and package/version/certificate checks.
- Therefore, Build85 changes must be implemented as an additive patch and verifier against the extracted source, not by assuming the repository's tracked Kotlin files alone are the complete app.

## Existing Build84 invariants

- Package identity: `com.alo.app`.
- Build84 version: versionCode 95; versionName `84.0-Shared-GitHub-Token-Integration`.
- Persistent signing certificate SHA-256 expected by the workflow:
  `0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac`.
- Build84 patch shares the Settings GitHub credential through `AloSecretStore` under key `github`.
- Build84 verifier checks shared token storage, removal of duplicate Build Studio token controls, improved GitHub error guidance, and version metadata.

## Integration risks found

1. The tracked `AloBuildPipeline.kt` still has an older hard-coded build branch, workflow name, and artifact lookup.
2. The tracked `AloBuildPipelineActivity.kt` still checks an older APK version and signing flow labels. Build85 must update these checks to match the Build85 artifact without weakening package or signing verification.
3. The workflow push trigger branch list does not include `alo-build-85-new-year-celebration`; manual dispatch is available, but the Build85 branch should be added to the intended trigger list.
4. The Build84 workflow name and APK artifact naming still refer to Build84. Build85 should use explicit Build85 naming so the app's Build Studio cannot mistake a prior artifact for the new build.
5. The base app source archive is immutable/pinned by checksum. Build85 should preserve that provenance and apply a new additive patch after Build84.

## Build85 implementation requirements

- Add a Build85 patch and a dedicated verifier.
- Add the New Year experience as a separate, dismissible/recallable entry point.
- Keep animation optional and lightweight; do not force the celebration screen on every launch.
- Implement countdown using Bangladesh local time and event-date logic, not a hard-coded remaining-time counter.
- Make greeting-card templates usable without a network or AI service; AI-assisted copy must have a graceful offline fallback.
- Store goals and celebration preferences without altering existing user data or Settings.
- Add no unnecessary Android permissions.
- Update Build Studio branch/workflow/artifact/version expectations to Build85 while preserving token storage and all existing build behavior.
- Verify package, versionCode 96, versionName `85.0-New-Year-Celebration-Edition`, and the existing signing certificate.
- Run the full existing regression suite plus new Build85-specific checks before distributing an APK.

## Audit decision

Proceed with Build85 implementation only on `alo-build-85-new-year-celebration`, starting from the exact Build84 commit. Do not modify Build84 or the default branch. Do not label the Build85 APK successful or phone-validated until CI and user installation tests pass.
