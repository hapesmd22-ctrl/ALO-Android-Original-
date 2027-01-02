# ALO Build104 — Voice Reliability Upgrade

Base: Build103, package com.alo.app, versionCode 114.
Target: versionCode 115, versionName 104.0-Voice-Reliability-Upgrade.
Branch: alo-build-104-voice-reliability.

## Scope
- Preserve Build103 long-term memory and Shilpi personality continuity.
- Keep Bangla (Bangladesh) speech recognition and the existing confidence-ranked multi-hypothesis selection.
- Make SpeechRecognizer construction and start failures recover safely instead of leaving Live Voice stuck.
- Use one cancellable exponential-backoff retry task; cancel pending retries when Live Voice stops or the Activity is destroyed.
- Tune end-of-speech silence windows for more natural turn completion.
- Preserve existing Live PCM audio, echo cancellation, noise suppression, TTS voice settings, phone permissions and action confirmations.

## Validation
- Build103 patch and verifier run first, then Build104 patch and verifier.
- CI must compile, sign with the persistent development certificate, verify package/version/certificate, and upload the Build104 APK.
- Physical-device testing remains necessary for microphone permissions, Bangla speech recognition, network errors, Bluetooth/headset routing and Vivo Android 11 behavior.
