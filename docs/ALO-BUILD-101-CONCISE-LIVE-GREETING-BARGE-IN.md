# ALO Build101 — Concise Live Greeting and Barge-in

Base: ALO Build100, branch `alo-build-100-live-voice-screen-share`.
New branch: `alo-build-101-live-greeting-barge-in`.

## Changes
- Replaces the overlong and variable Live welcome instructions with one consistent, concise Bengali greeting.
- Limits the opening to two or three short sentences and avoids unsolicited permission, feature, settings and screen explanations.
- Explicitly prioritizes the user's speech: if the user starts speaking during the greeting, ALO must stop speaking immediately and listen.
- Keeps screen-share confirmation to one brief notice.
- Preserves existing voice, mood, settings, permissions, navigation and Live session behavior.

## Validation
- Build101 source verifier checks the greeting contract and confirms the existing Live interruption/transcription event handlers remain present.
- Build100 verifier remains in the CI pipeline.
- APK build, persistent signing, package/version and certificate checks must pass before release.
- Physical-device interruption behavior still requires user testing after APK installation.
