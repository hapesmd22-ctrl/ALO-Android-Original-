# ALO Build96 — Voice Device Control

## Baseline
- Preserve user-validated ALO Build95 completely.
- Package: `com.alo.app`
- Version: `96.0-Voice-Device-Control` / versionCode 107.
- Primary language: Bangla (Bangladesh).

## Scope
1. Keep Build95 AI, Chat, Live Voice, mood profiles, visual design, security and existing automation.
2. Route clear, deterministic phone commands locally before sending them to the AI provider.
3. Support Home, Back, Recent Apps, app launch, Wi-Fi/Bluetooth/Display settings, media volume and flashlight.
4. Open the dialer for phone numbers; never place a call automatically.
5. Keep permission-gated and verified actions; do not claim success without checking.
6. Ambiguous, destructive, privacy-sensitive, financial or external-send actions remain behind explicit confirmation or are not automated.
7. Keep the existing Accessibility service opt-in and Android-controlled; do not bypass Android permission or user-consent surfaces.

## Validation
- Build95 regression verifier runs first.
- Build96 verifier checks command routing, permissions, safe dialer behavior, mood and encrypted-session invariants.
- CI must compile, sign, verify package/version/certificate and upload the Build96 APK.
- Physical-device checks are still required for OEM-specific Accessibility and settings behavior.
