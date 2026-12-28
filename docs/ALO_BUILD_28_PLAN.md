# ALO Build 28 — Intelligence, Live Voice 2.0 & Avatar Gallery

## Baseline and release identity
- Base: `alo-build-27-memory-intelligence-3d-live` (user-installed and validated)
- New branch: `alo-build-28-intelligence-avatar-gallery`
- VersionCode: `39`
- VersionName: `28.0-Intelligence-Live-Avatar-Gallery`
- Package: `com.alo.app`
- Preserve the Build 27 signing certificate and signing configuration.

## Scope (single additive release)
1. Advanced AI Intelligence
   - Improve conversational context continuity and query-aware memory use.
   - Improve bounded task decomposition, progress reporting, and outcome verification.
   - Do not claim task completion unless the app can verify it.
2. Live Voice 2.0
   - Improve state transitions for Listening, user speech, Thinking, Speaking, Standby, Pause, Resume, and Reconnect.
   - Keep actual voice-engine callbacks as the source of truth.
   - Preserve provider-specific capability boundaries.
3. Bubble appearance gallery
   - Keep the Build 27 bubble as the default and preserve its existing behavior.
   - Add 10–12 selectable, lightweight premium animated bubble designs.
   - Include previews, persistent selection, and a safe fallback to the Build 27 default.
4. Custom N Avatar mode
   - Use the user's supplied reference artwork as the visual identity.
   - Add an optional avatar appearance beside the bubble gallery; never replace the default bubble.
   - Synchronize avatar animation with actual Live Voice states.
   - Use a true 3D rig/model if a compatible asset can be produced; otherwise use a clearly bounded 2.5D/parallax treatment rather than claiming full 3D articulation.
   - Preserve the reference artwork's N mark, dark suit, and cyan/blue visual identity.
5. Performance and regression
   - Optimize for Android 11 and modest hardware; pause animation when not visible and honor system animation scale.
   - Preserve all Build 27 and earlier screens, settings, data, permissions, navigation, and behaviors.
   - No destructive migrations, preference resets, or signing identity changes.

## Release gates
- Inspect the exact Build 27 source and patch anchors before implementation.
- Add focused source verifiers for all new features and preservation invariants.
- Run the full existing security + Build 17–27 patch/verifier chain, then Build 28 checks.
- Build APK, verify package/version, verify signing certificate matches Build 27, and publish artifact only after CI succeeds.
- Do not call Build 28 stable until the user installs and tests it.
