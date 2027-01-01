# ALO Build98 — Reliable Voice and Quick Controls

This branch preserves the Build97 baseline and audits the exact Android source before integrating:
1. Verified screenshot, torch and notification shade results.
2. Natural Bengali device-command parsing.
3. A user-addable ALO Quick Settings tile for flashlight control.
4. Consent-based Hey ALO / Hey Hello wake listening and Live Voice handoff.
5. Regression checks for all previous features.

Android 11 and OEM lock-screen restrictions are treated as hard platform boundaries. Wake listening must be explicitly enabled, visibly disclosed, and must not claim always-on operation when the OS has stopped the microphone service.
