# ALO Build100 — Natural Live Greeting and Screen Share Consent

- Base: Build99 validated commit `43b8d6fcdd5f292fb986bd882f625dd3ed113afb`.
- versionCode: 111
- versionName: `100.0-Live-Voice-Natural-Greeting-Screen-Share`

## Changes
- Remove Wake Word service, settings entry and foreground restart hook. The ALO Live Quick Settings tile remains.
- Replace startup Android TextToSpeech with Gemini TTS using the selected voice identity and existing natural/fast preference. If Gemini TTS fails, skip the greeting rather than play the unwanted robotic system voice.
- When Live Voice starts from Quick Settings, open Android's MediaProjection consent UI. On approval, pass the consent result to the existing LiveService screen action. On denial, keep Live Voice running with screen sharing off.
- Add a Screen Share action to the Live foreground notification for retry after denial or OEM launch restrictions.
- Stop screen sharing through the existing LiveService lifecycle; do not bypass Android's consent model.

## Validation
The source verifier checks wake-word removal, retained Quick Settings behavior, Gemini TTS use, Android consent handling, existing MediaProjection path, package/version metadata and preserved manifest declarations. CI must additionally compile, sign and verify the APK with the existing certificate.

CI trigger: Build100 source patch and verifier are registered in the preserved APK pipeline.
