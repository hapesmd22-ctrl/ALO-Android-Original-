# ALO Build102 — Shilpi Companion Mode

Base: Build101, package `com.alo.app`, versionCode 112.
Target: versionCode 113, versionName `102.0-Shilpi-Companion-Mode`.
Branch: `alo-build-102-shilpi-companion-mode`.

## Design
- Keep the installed app identity and display name ALO unchanged.
- Add a separately persisted Shilpi companion-mode preference and a Home screen toggle.
- Shilpi mode changes conversational persona, chat header, Live Voice identity and speech delivery only.
- Keep ALO's existing All-Agent, phone actions, screen sharing, Accessibility, file, app and task capabilities available.
- Preserve the existing mood selection and all existing settings.
- Keep confirmation requirements for messages, calls, publishing and destructive actions.
- Shilpi is a fictional AI companion persona, not the user's real-life former partner or a real human.

## Validation
- `scripts/apply_alo_build102_patch.py` applies guarded, single-match source edits after Build101.
- `scripts/verify_alo_build102.py` checks mode persistence, UI, chat/live/voice integration, unchanged package identity, and retained phone-action safeguards.
- GitHub Actions must compile, sign with the existing persistent development certificate, and verify package/version/certificate before the APK artifact is considered ready.
- Physical-device upgrade/install, voice and phone-action tests remain required; CI compilation does not replace them.
