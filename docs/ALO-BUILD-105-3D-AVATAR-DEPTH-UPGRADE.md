# ALO Build105 — 3D Avatar Depth Upgrade

- Base: successful Build104, package `com.alo.app`, versionCode 115.
- Target: versionCode 116, versionName `105.0-3D-Avatar-Depth-Upgrade`.
- Branch: `alo-build-105-3d-avatar-depth`.

## Scope
- Upgrade the existing Leda/Shilpi face renderer with Android Camera perspective projection.
- Add subtle animated X/Y head depth movement, lightly influenced by live audio energy.
- Add a drifting specular highlight for stronger facial volume.
- Preserve the existing face, hair, blink, gaze, audio-reactive mouth, orbit and particle rendering.
- Preserve Build103 long-term memory, Build104 Bengali voice reliability, Shilpi persona, package identity and persistent signing.

## Validation
- Run Build103 and Build104 patch/verifier first, then Build105 patch/verifier.
- CI must compile, sign with the persistent development certificate, verify package/version/certificate and upload the APK and complete source backup.
- Device testing is still required to confirm animation smoothness and thermal/battery behavior on the target Android phone.
