# ALO Build92 — Admin Security, Auth Email Alerts, Bubble & Stability

## Baseline and change policy
- Branch: `alo-build-92-auth-admin-email-alert`.
- Base: user-validated Build91 commit `99d47b742b086ea2f1a65a280b6e7945daf53c3d`.
- Build91 remains unchanged. All Build92 work is isolated on this branch.
- Preserve package `com.alo.app`, the persistent signing identity, existing data, permissions, navigation, settings and working features.
- Changes are additive and must be regression-verified before a release APK is considered.

## Work stages

### 1. Source and authorization audit (first gate)
- Verify the source archive before extraction.
- Map Admin identity/role checks and all sensitive settings, developer, backup/restore, project-publishing and account-management entry points.
- Check that UI visibility is not the only protection: sensitive operations must also enforce authorization at the action/data boundary.
- Confirm ordinary users cannot gain Admin by changing a display name, profile metadata or local preference.
- Produce a source-audit report. Do not change authorization behavior until the existing implementation is understood.

### 2. Auth and email-notification design
- Preserve email confirmation and existing authentication protections.
- Desired flow: Supabase sends the user's confirmation message; only after a verified confirmation event does a server-side function send a separate Admin alert to the configured Admin inbox.
- Never send Admin alerts from the Android client. Never embed service-role keys, SMTP passwords, OAuth refresh tokens or other secrets in the APK or repository.
- No paid service, billing activation, or provider switch without explicit approval.
- Do not deploy a mail sender until a supported provider is securely authorized and its credentials are stored server-side.
- A Gmail inbox can receive alerts independently of the sender. Gmail SMTP is not guaranteed to be a suitable transactional provider and remains subject to provider limits/policies.
- If secure provider authorization is unavailable, leave email sending unchanged and document the exact blocker; do not weaken confirmation or RLS to work around it.

### 3. 3D Bubble and performance
- Inspect the Build91 renderer, lifecycle, invalidation cadence, allocations, touch handling and style persistence.
- Optimize only where source evidence demonstrates a safe improvement.
- Preserve the current visual behavior and selection semantics; no feature removal or permission expansion.

### 4. Regression and release gate
- Run source audit, static checks, Gradle build and existing project verifiers.
- Verify package/version and the existing signing certificate fingerprint.
- Inspect workflow logs and artifact metadata before presenting an APK.
- APK is not considered phone-tested until the user installs it and confirms.

## Acceptance criteria
- Build91 branch/base commit remains untouched.
- Every sensitive operation has a server/data/action-level Admin authorization check, not merely a hidden menu item.
- No unverified email sender or client-side secret is introduced.
- Existing Bubble gallery, drag interaction, Live Voice, chat, video/SFX, settings and all established flows remain intact.
- Build92 APK only after CI passes all applicable checks and persistent signing verification.


## Build93 retry note
- Corrected final APK metadata verification to expect versionCode 104 and versionName 93.0-Startup-Admin-Guard-Fix after the Build93 patch.
- Re-run the full Build93 pipeline and require persistent signing-certificate verification before artifact publication.
