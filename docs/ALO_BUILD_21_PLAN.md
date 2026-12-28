# ALO Build 21 — Build 19 Based Phone-Agent Reliability

## Baseline and preservation
- Base branch: `alo-build-19-task-intelligence`
- Isolated work branch: `alo-build-21-preserve-build19`
- Build 20 is not used as a base.
- Original source archive is preserved byte-for-byte; expected SHA-256: `64019fc5b7e9529669a4a6cec3918c6768df956f281e7a7727b4e9732b0261a5`.
- Package: `com.alo.app`.
- Build 21 target: versionCode 32 / versionName `21.0-Phone-Agent-Reliability`.
- Signing certificate remains pinned to the Build 19 development certificate SHA-256: `0eec1ad3de4da3cd708bfdff8631e58b58b43a9a670200fa752e8f950d92cfac`.
- Build 19 source patches and their regression gates are applied before the Build 21 patch.
- No existing source files, screens, or feature modules are removed by the Build 21 patch. The Build 21 patch is limited to Accessibility window recovery and gesture-completion reliability.

## Build 21 implementation
1. Add bounded active-window root recovery during app/window transitions.
2. Wait for Android's Accessibility gesture completion callback instead of treating `dispatchGesture()` request acceptance as proof that a tap or swipe completed.
3. Apply verified gesture completion to coordinate taps, click fallbacks, Send-button fallback, and scroll fallback.
4. Preserve the existing explicit confirmation gate for sending messages. Never retry a Send action automatically when its result is uncertain.
5. Preserve screen-reading, text-entry verification, Home/Recents, app launching, and the existing agent task lifecycle.

## Platform and safety limits
- Phone control still requires the user to enable Android Accessibility access.
- Android/OEM restrictions can limit background process behavior and some app UI trees.
- Accessibility cannot guarantee access to protected/password content or every custom-rendered UI.
- Sensitive actions continue to require explicit confirmation; this update does not bypass Android permission or app security boundaries.

## CI acceptance gates
- Verify source archive checksum and ZIP integrity.
- Apply the existing security, Build 17, Build 18, and Build 19 patch sequence.
- Run all previous regression checks plus `scripts/verify_alo_build21.py`.
- Run Gradle `assembleDebug`.
- Sign with the existing persistent development key.
- Verify package, versionCode/versionName, and pinned signing certificate.
- Record APK checksum and CI artifact details after a successful workflow run.
- Physical-device acceptance is pending until the owner installs and tests the APK.
