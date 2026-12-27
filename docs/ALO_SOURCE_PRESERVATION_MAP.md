# ALO Source Preservation Map — Audit 1

Audit date: 2026-12-27
Repository: https://github.com/hapesmd22-ctrl/ALO-Android-Original-
Base: main @ 8850624e7024f4b0f8cbf7e757a0eea8579a1520
Working branch: alo-preservation-audit

## Preservation guarantee
- The original ZIP in the repository was not modified.
- No application source, manifest, Gradle, SQL, workflow, resource, or asset file was edited in this audit.
- This branch contains documentation only.
- The ZIP SHA-256 is recorded as: a8d0f60cb9c16140b21a749111f8f82e3812977d
- Archive has 53 ZIP entries, including directory entries, and 31 files.
- The archive was extracted into a temporary audit directory for inspection.

## Build identity
- applicationId / namespace: com.alo.app
- versionCode: 26
- versionName: 17.2-Premium-Voice-Permissions
- compileSdk: 34; targetSdk: 34; minSdk: 24
- Android Gradle Plugin: 8.5.2
- Kotlin Gradle Plugin: 1.9.24
- Java source/target and Kotlin JVM target: 17
- Dependencies explicitly declared: OkHttp 4.12.0; AndroidX Media3 ExoPlayer and Transformer 1.3.1

## Actual Gradle source selection
The app module uses the Android Gradle Plugin's default source sets. The primary Kotlin source is:
- app/src/main/java/com/alo/app/AloV6.kt (5,542 lines)
- app/src/main/java/com/alo/app/EntryActivity.kt
- app/src/main/java/com/alo/app/AloAgentTasks.kt
- app/src/main/java/com/alo/app/AloCreatorAgent.kt
- app/src/main/java/com/alo/app/AloGameActivity.kt
- app/src/main/java/com/alo/app/LiveOffice3DView.kt
- app/src/main/java/com/alo/app/LiveOfficeView.kt

The following are archive-level alternate/legacy files and are not in the default app/src/main/java source root:
- AloV6.kt (archive root; 1,057 lines)
- app/src/main/MainActivity (4).kt (606 lines)
These must be preserved and compared before any cleanup. They are not automatically compiled by the default Android source set merely because they are inside the project directory.

## Important file collision / divergence finding
There are three materially different MainActivity/AloV6 source candidates:
1. app/src/main/java/com/alo/app/AloV6.kt — current Gradle source candidate; 5,542 lines; SHA-256 2a1026cc9639f5fb09a904dfd57c9305967c10d9e9c96045350bbb878c43960b
2. app/src/main/MainActivity (4).kt — legacy candidate; 606 lines; SHA-256 301c2210eaaddf610bb49e3abc5ca2adbe588a7cab157cef40d12f9a51eee3b6
3. AloV6.kt — archive-root candidate; 1,057 lines; SHA-256 aee78cd0c646e95201a4875901db3e21c993600208ddebfafa09ca9b806e6151

These files are not identical. The active source contains many additional capabilities and imports, including Media3, WebView, screen capture, media editing, encrypted secret storage, and services. Do not overwrite the active 5,542-line file with either legacy candidate. A later semantic diff should map any legacy-only behavior before considering consolidation.

## Feature inventory from source inspection

### App shell and authentication
- EntryActivity launcher, splash/login flow, Supabase email/password authentication and OAuth callback structure.
- MainActivity is the primary application activity.
- Local preferences/session state also exists in the main application code; authentication paths should be reconciled and tested before redesign.
- Supabase setup SQL and README are present.
- Google OAuth is conditional on correct Supabase provider/dashboard configuration; source presence is not proof of a configured live provider.

### AI, chat, and secrets
- Gemini and Groq-related request/configuration code.
- Chat UI, message history/state, prompt/context and memory-related routines.
- Android Keystore-backed encrypted secret storage helper is present in active source; verify migration and error paths on device.
- API availability, quota, key correctness and provider behavior require live tests. Never commit private provider keys or service-role credentials.

### Voice and live services
- Android SpeechRecognizer and TextToSpeech usage.
- WakeWordService, LiveService and floating overlay service classes.
- Gemini Live / WebSocket-related code.
- Presence of service classes does not prove reliable background wake-word, full-duplex audio, or screen-off operation. Android version/OEM restrictions and explicit user permissions must be tested.

### Phone control and permissions
Manifest declares INTERNET, ACCESS_NETWORK_STATE, RECORD_AUDIO, CAMERA, MODIFY_AUDIO_SETTINGS, SEND_SMS, CALL_PHONE, READ_CONTACTS, POST_NOTIFICATIONS, SYSTEM_ALERT_WINDOW, FOREGROUND_SERVICE, WAKE_LOCK, FOREGROUND_SERVICE_MICROPHONE, FOREGROUND_SERVICE_MEDIA_PROJECTION, FOREGROUND_SERVICE_SPECIAL_USE, and SET_ALARM.
- AccessibilityService class AloAccess and accessibility configuration are present.
- Screen reading, node interaction and related automation routines exist in active source.
- MediaProjection-related capture/service code exists.
- Permission declaration is not proof of runtime functionality. Use least privilege, explain each permission, obtain explicit opt-in, provide visible status/stop controls, and require confirmation before sensitive actions such as sending messages or initiating calls.

### Office and agent orchestration
- LiveOfficeView.kt and LiveOffice3DView.kt provide 2D/3D office representations.
- AloAgentTasks.kt contains task/department orchestration structures.
- Code comments and implementation indicate departments are represented in the office, but execution is coordinator-led; do not market these as independent autonomous agents without implementing and verifying separate agent workers.

### Creator and project tools
- AloCreatorAgent.kt includes metadata/content-brief and sampled-frame/contact-sheet analysis helpers.
- Main activity includes project ZIP/folder inspection, website project/editor/preview and GitHub publishing-related code.
- Importing or inspecting a project archive is not the same as building arbitrary Android projects on-device.
- Publishing/build actions need valid tokens, permissions, remote configuration and end-to-end tests.

### Media and games
- Media3 ExoPlayer/Transformer dependencies and video timeline/export routines.
- Photo selection, image generation/edit/enhancement and local image adjustment routines.
- Theme definitions and game activity code (including Ludo / Snake and Ladder related UI/logic).
- The archive has no obvious bundled set of 24 theme video assets; UI/theme definitions should not be treated as proof that all video backgrounds are packaged and playable.
- Image generation, enhancement, export codecs and Gallery saving require real device/API tests.

### External services
- Supabase Auth, GitHub API, Gemini, Groq and external-app launching/action code are present.
- YouTube/Facebook/TikTok/other app automation references do not establish official API integration or successful automatic publishing. Verify each supported official API and platform policy before enabling account actions.

## Archive inventory (31 files)
- .github/workflows/app/src/main/res/xml/accessibility_config.xml
- .github/workflows/generate-signing-key.yml
- .github/workflows/main.yml
- AloV6.kt
- app/build.gradle.kts
- app/src/main/AndroidManifest.xml
- app/src/main/MainActivity (4).kt
- app/src/main/java/com/alo/app/AloAgentTasks.kt
- app/src/main/java/com/alo/app/AloCreatorAgent.kt
- app/src/main/java/com/alo/app/AloGameActivity.kt
- app/src/main/java/com/alo/app/AloV6.kt
- app/src/main/java/com/alo/app/AndroidManifest.xml
- app/src/main/java/com/alo/app/EntryActivity.kt
- app/src/main/java/com/alo/app/LiveOffice3DView.kt
- app/src/main/java/com/alo/app/LiveOfficeView.kt
- app/src/main/res/drawable/ic_alo_launcher_foreground.xml
- app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml
- app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml
- app/src/main/res/mipmap-xxxhdpi/ic_launcher.jpg
- app/src/main/res/values/alo_brand.xml
- app/src/main/res/values/strings.xml
- app/src/main/res/xml/accessibility_config.xml
- app/src/main/res/xml/alo_backup_rules.xml
- app/src/main/res/xml/alo_data_extraction_rules.xml
- build.gradle.kts
- build.yml
- database.rules.json
- gradle.properties
- settings.gradle.kts
- supabase/README.md
- supabase/alo_profiles_setup.sql

## SHA-256 inventory
```
f99ac992f2eddafc61584981b05920d14d5cd1deb0ef0be68fc62b324139a15e  .github/workflows/app/src/main/res/xml/accessibility_config.xml
b28f56a1a067af8ef623cf08a53cb698135646ba8395d61075dc2a917ada15d3  .github/workflows/generate-signing-key.yml
1dfe5396e4fdfd24715b2172edb7bd91ceb8fea3579c9bf08f1d529aae2a2dc5  .github/workflows/main.yml
aee78cd0c646e95201a4875901db3e21c993600208ddebfafa09ca9b806e6151  AloV6.kt
c701f86a5d734be9f572c75cab9d0a14d6c7a565b31cb0f315cec78fc98cbde2  app/build.gradle.kts
1df5c9aabc1cd86898ad30798267f80ede93cb2f2f4b1595bf3ace8441c0ecaa  app/src/main/AndroidManifest.xml
301c2210eaaddf610bb49e3abc5ca2adbe588a7cab157cef40d12f9a51eee3b6  app/src/main/MainActivity (4).kt
f17ae93884b69b2c6ed187d00cc3c76ab4e1921b6f90c198be2e508efed0e823  app/src/main/java/com/alo/app/AloAgentTasks.kt
f993c14535d6945cc7acac9deabaf88c6350d1da82a98b9c819f1ce30aa4141c  app/src/main/java/com/alo/app/AloCreatorAgent.kt
99f3cbd7162fbcad04103794a8e0d94fc0c89585f272d202981c970ffba1836f  app/src/main/java/com/alo/app/AloGameActivity.kt
2a1026cc9639f5fb09a904dfd57c9305967c10d9e9c96045350bbb878c43960b  app/src/main/java/com/alo/app/AloV6.kt
1dfe9f1af93d6a37a2aa9050655c1471e5edf09cf4d6878f6cf8790f74b75fe3  app/src/main/java/com/alo/app/AndroidManifest.xml
0d1bb7b23bf547cc0fa679e45395ef3f6eac4ae0a3c4fec486f1e3a2876b47a5  app/src/main/java/com/alo/app/EntryActivity.kt
420f05e68d87c9fd0db6c50cef98ef1e3de5f5ed96b86d0f32edc0f44a49e0b0  app/src/main/java/com/alo/app/LiveOffice3DView.kt
df109258e0ef2295ebcb9de1020b46e0e2c28be3efc517c24ecd65317c63e1a3  app/src/main/java/com/alo/app/LiveOfficeView.kt
e43f28ddcef9dc89daf3e210346387cd51c86f661ed56360c9b9eb655c20dd18  app/src/main/res/drawable/ic_alo_launcher_foreground.xml
02f480aed8df30e6bd905722ee8dfa9059a267b60f219cb24862b05d7af490fb  app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml
02f480aed8df30e6bd905722ee8dfa9059a267b60f219cb24862b05d7af490fb  app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml
3aeb96fb5269be09cce2db6d07ffc8c4bd53cb70a4f1f39dbfd4fc63abc901ad  app/src/main/res/mipmap-xxxhdpi/ic_launcher.jpg
cc216fe96fdc8060a797e8d52015c94329b8768fbba52b1574c35aa6c2dc8b9b  app/src/main/res/values/alo_brand.xml
bb149703f7f52b84f7aa0669e8a98e3f320cea8ba4ec7eff93a687425a933e96  app/src/main/res/values/strings.xml
ee70539d297222c6d8b425f64b0a59bc2272dbad8ef62d6ac8ca7ac6e2640505  app/src/main/res/xml/accessibility_config.xml
155892f00cecc300cea27609a2464e9c42efb3c3a3869671a4a59d2c303623b8  app/src/main/res/xml/alo_backup_rules.xml
e80acf183026e95e86e0aa3283c139b4b4a2ae819061294137f8b872cf7fe042  app/src/main/res/xml/alo_data_extraction_rules.xml
4ecc62433103c5faaf3839652d32df96f6220b66544e107d38048c2b56fdbd34  build.gradle.kts
c053b740ae8eef3e9b6dbf3397b1d4086e2f11718a6a1973a914a803e527a78d  build.yml
7c4c0820b5faed93d30f88111800f6afe04ca119bc9b3badb389a98e7778e490  database.rules.json
fe81585cf15cb3086f6ffdc0fca532f88d350cf2c56cb2b20e68e765207cc955  gradle.properties
42a4717fee5e047169849f83a813402875efd55d07ed2ccec506bb43decaaf3a  settings.gradle.kts
7a78ca92c647fbbbd55ed2e3907035282ec47f1c83ae04517483f5f016b562d3  supabase/README.md
3317d125c92a96bd78d3c9678d557c0d4aa26cd5494245daac615bb4a33c17ae  supabase/alo_profiles_setup.sql
```

## Next safe steps
1. Run a semantic symbol/function diff across the three MainActivity/AloV6 candidates. Do not merge or delete any candidate until legacy-only capabilities are mapped.
2. Validate the active Gradle build on the audit branch without modifying application sources.
3. Add tests for authentication/session transitions, provider secret migration, Live Voice lifecycle, permissions, project import limits, media export and data backup.
4. Perform device testing on the user's Android device before marking any feature as working.
5. Only after the preservation map is complete, make minimal, reviewable feature changes on this branch. Keep main untouched until user-approved.
