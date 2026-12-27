# ALO Source Preservation Map

Status: read-only inventory. Original archive and main branch are unchanged.

## Baseline
- Original archive: Alo-android-alo-unified-703.zip (187,033 bytes; 53 ZIP entries including directories).
- Baseline branch: main, commit 8850624e7024f4b0f8cbf7e757a0eea8579a1520.
- App ID / namespace: com.alo.app.
- Version: versionCode 26; versionName 17.2-Premium-Voice-Permissions.
- SDK: compile/target 34, min 24; Java 17; Kotlin 1.9.24; AGP 8.5.2; Gradle 8.7 in Actions.
- Dependencies: OkHttp 4.12.0; Media3 ExoPlayer and Transformer 1.3.1.
- Build #2 completed successfully; artifact ALO-debug-apk uploaded. This proves compilation/build, not device runtime correctness.

## Preservation rules
1. Treat the uploaded ZIP and main branch as immutable baselines.
2. Do not delete, rename, or overwrite duplicate/legacy files until content and references are compared.
3. Make changes only on a separate feature branch; keep main unchanged.
4. Record affected paths and SHA-256 before each change; run build and focused tests after it.
5. Never commit API keys, signing keys, passwords, or private credentials.

## Runtime source of truth
- Gradle module source root: app/src/main/java/
- Android resources: app/src/main/res/
- Active module manifest: app/src/main/AndroidManifest.xml
- MainActivity and core implementation: app/src/main/java/com/alo/app/AloV6.kt (5,542 lines).
- app/src/main/java/com/alo/app/AndroidManifest.xml is misplaced in the Kotlin source tree, not the active module manifest.
- Root AloV6.kt, app/src/main/MainActivity (4).kt and .github/workflows/app/... are outside normal Gradle source/resource roots. Preserve pending comparison.

## Feature-to-code map
- Main UI, navigation, home, settings, history: AloV6.kt; MainActivity, nav(), show(), homeView(), settingsView(), historyView().
- Project Builder, ZIP/folder import, Android build, website generation/publishing, GitHub API: AloV6.kt; projectBuilderView(), buildAndroidProject(), publishImportedWebsite(), generateWebsite(), publishWebsite(), githubRequest().
- Video Studio/timeline/export: AloV6.kt; studioView(), pickVideoClips(), manageVideoTimeline(), exportVideoTimeline().
- Photo Studio/AI image generation/editing/enhancement: AloV6.kt; runPhotoPreset(), promptPhotoEdit(), aiGenerateImage(), aiEnhancePhoto(), savePhoto().
- AI Chat, attachments, memory, model discovery, Gemini/Groq: AloV6.kt; chatView(), memDialog(), memAdd(), memForget(), ask(), send(), sys().
- Voice, Live Voice, screen share: AloV6.kt; voiceStudioView(), toggleGLive(), shareScreen(), toggleLive(), listen(), LiveService, startScreen().
- Phone actions and accessibility: AloV6.kt; startAgent(), confirm(), guard(), AloAccess, runTags().
- Wake word and floating assistant: AloV6.kt; WakeWordService, AloBubbleOverlayService, AloWaterBubbleView, AloV10AvatarView.
- Office and agent task history: AloV6.kt; liveOfficeView(), showAgentTaskHistory().
- Supabase login/session/password recovery/role sync: EntryActivity.kt.
- Agent task ledger/progress/history: AloAgentTasks.kt.
- Creator media brief/contact sheet: AloCreatorAgent.kt.
- Ludo and Snake-and-Ladder: AloGameActivity.kt.
- 2D office visualization: LiveOfficeView.kt.
- OpenGL 3D office: LiveOffice3DView.kt.

## Duplicate / misplaced files
| Path | Finding | Action |
|---|---|---|
| app/src/main/java/com/alo/app/AloV6.kt | Active primary implementation | Preserve |
| AloV6.kt | 1,058-line alternate snapshot | Compare; do not delete |
| app/src/main/MainActivity (4).kt | 606-line alternate MainActivity | Compare; do not delete |
| app/src/main/AndroidManifest.xml | Active module manifest | Preserve; audit permissions |
| app/src/main/java/com/alo/app/AndroidManifest.xml | Misplaced duplicate manifest | Preserve pending comparison |
| .github/workflows/app/src/main/res/xml/accessibility_config.xml | Misplaced resource copy | Compare with active resource |
| app/src/main/res/xml/accessibility_config.xml | Active accessibility config | Preserve |
| .github/workflows/main.yml | Legacy workflow with old signing-key assumptions | Do not use for ordinary debug builds |
| .github/workflows/generate-signing-key.yml | Signing workflow | Review securely; never publish key material |
| build.yml | Root workflow-like file, not under .github/workflows | Preserve and document intended use |

Line-based comparison is indicative: root AloV6.kt vs active AloV6.kt similarity 0.221; root AloV6.kt vs MainActivity (4).kt 0.708; two manifest files 0.541. They are not interchangeable.

## Security and reliability queue
- Manifest declares Internet, network state, microphone, camera, audio settings, SMS, call, contacts, notifications, overlay, foreground service types, wake lock and alarm permissions. Verify each is needed and request just-in-time.
- Accessibility requires deliberate Android Settings opt-in, clear purpose, visible state and stop control.
- Screen capture must use Android MediaProjection consent for every session.
- SMS, calls, posting and account changes require preview and explicit confirmation.
- Check for hard-coded/logged/bundled API keys; keep signing keys and credentials out of source control and APK.
- Review local password hashing, Supabase session lifecycle, encrypted preferences, backup rules and hard-coded personal profile/prompt data.
- Review allowBackup and data-extraction rules for chat, tokens and settings.

## Runtime validation still required
No physical-device end-to-end test is implied for wake word, Live Voice full duplex, screen sharing, overlay, Accessibility, SMS/calls, image APIs, video export, GitHub publishing or social actions. UI presence or a successful compile is not proof of working behavior.

## Next safe sequence
1. Complete line-level mapping and call-site tracing for each feature.
2. Compare alternate snapshots and capture features found only in legacy files.
3. Work on this separate audit branch; keep main immutable.
4. Fix only confirmed defects with small reversible commits.
5. Build and run focused Android device tests with explicit user consent.
6. Sign off feature preservation before adding new modules.

This document is a preservation baseline, not a claim that every listed feature is fully functional.