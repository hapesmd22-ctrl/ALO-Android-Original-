# ALO Build95 — Mood Personality & Live Voice Integration

## Baseline protection
- Build94 remains the validated stable baseline at parent commit `5e54418aa0258830c86c0b9bdc801b061bf0f361`.
- Work only on branch `alo-build-95-performance-smart-experience`.
- Do not modify or remove existing Build94 features, settings, navigation, identity, signing, data, permissions, or provider contracts.
- This document records the additive Mood/Voice scope; it does not claim implementation or device validation.

## Mood profiles
1. **Romantic Mood** — warm, expressive, poetic and theatrical conversation; romantic fiction and relationship discussion, without sexual content.
2. **Girlfriend Mood** — friendly, caring, playful companion-style dialogue while remaining transparent that the assistant is AI and avoiding immersive romantic-partner simulation.
3. **Bold Mood** — confident, lively, dramatic and witty conversation with light, non-sexual teasing. No erotic or sexually arousing dialogue.

## Shared text and voice behavior
- Chat and Live Voice must consume the same selected mood profile.
- Selecting a mood updates the active conversation instructions and the next Live Voice session.
- Existing voice-mode selection remains unchanged; mood controls style, while voice-mode selection controls the existing voice configuration.
- Mood changes during an active session must be applied only through a safe, explicit session update or at the next turn; avoid stale callbacks and duplicate session starts.
- Preserve existing language selection and Bengali-first behavior.
- Mood selection must persist only according to existing settings/privacy conventions; do not add new sensitive data collection.

## Implementation sequence
1. Inspect current mood selectors, prompt construction, Live Voice lifecycle, and existing tests before editing.
2. Map existing Romantic and Girlfriend behavior; preserve all current capabilities and improve only additive personality guidance.
3. Add Bold Mood as a separate profile and UI option.
4. Route both text and Live Voice through one shared mood-profile resolver.
5. Add tests for profile selection, prompt isolation, mood switching, voice lifecycle, cancellation, and fallback behavior.
6. Run the full existing regression suite and GitHub Actions build.
7. Verify APK package, version, signing certificate, and SHA-256 before publishing.

## Acceptance criteria
- All pre-existing Build94 features remain available and pass regression checks.
- Each mood produces distinguishable, consistent Bengali-first responses in text and Live Voice.
- Changing mood does not change the selected voice engine or break existing voice settings.
- No mood produces sexual/erotic content.
- No feature is marked complete until source-level tests and CI pass; real-device Live Voice behavior still requires device validation.
