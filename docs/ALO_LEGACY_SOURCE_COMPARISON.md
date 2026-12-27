# ALO Legacy Source Comparison — Pass 2

Date: 2026-12-27
Branch: alo-preservation-audit
Compared files:
- Archive root: AloV6.kt (1,058 lines after extraction)
- Legacy nested: app/src/main/MainActivity (4).kt (606 lines)
- Active Gradle source: app/src/main/java/com/alo/app/AloV6.kt (5,542 lines)

## Kotlin declaration comparison

Approximate declaration scan (top-level/member `fun name(` patterns; overloads and nested declarations are counted by name):
- Archive-root AloV6.kt: 115 function declarations, 110 unique names.
- Legacy MainActivity (4).kt: 77 declarations, 76 unique names.
- Active AloV6.kt: 279 declarations, 244 unique names.

The legacy nested file's scanned function names are all represented in the active source by name. This is a useful compatibility signal, not proof that every implementation behaves identically.

The archive-root file has two scanned function names not present by name in the active source:
- `onRequestPermissionsResult`
- `setFlashlight`

Potential replacements/related current paths:
- Runtime permission handling in active source includes `requestRuntime` and related permission UI.
- Flashlight handling in active source includes `setTorchAndVerify` and camera torch callbacks.
These are candidate replacements only; behavior still needs targeted verification.

## Material differences
- The active source is substantially larger and includes additional Media3, WebView, project import/export, image/photo, theme, screen-capture, encrypted secret storage, WakeWordService, overlay and LiveService code.
- Root-level AloV6.kt is an earlier/alternate implementation. It must not overwrite the active source.
- app/src/main/MainActivity (4).kt is an earlier/alternate implementation outside the default app/src/main/java source root. It must not be deleted until its behavior has been compared.
- The current active source is the file selected by the normal Gradle Java/Kotlin source layout. The two alternate files are retained as historical references.

## No source changes
This comparison was read-only. No application code, Gradle file, manifest, database file, workflow or resource was changed. The only repository addition so far is documentation under docs/ on this branch.

## Validation limitation
The audit container does not have a local `gradle` executable installed, so a fresh local compile was not possible here. The previously completed GitHub Actions Debug APK run is evidence that the repository's build workflow succeeded at that point, but it does not substitute for running the new branch or testing the APK on a physical phone.

## Next test matrix
1. Permission replacement: compare old `onRequestPermissionsResult` behavior with active `requestRuntime`, including denial and permanent denial.
2. Torch replacement: compare old `setFlashlight` with active `setTorchAndVerify`, including no-flash hardware and camera-in-use errors.
3. Voice lifecycle: foreground/background, screen off, notification stop, microphone permission denial, network loss and reconnect.
4. Screen capture: explicit MediaProjection consent, start/stop, rotation, app background and Android 14+ foreground service requirements.
5. Project import: malformed ZIP, traversal paths, size/file-count/depth limits and unsupported project structures.
6. Video export: multiple clips, mixed dimensions/codecs, export cancellation, storage failure and Gallery visibility.
7. Auth/session: email sign-up/sign-in, Google OAuth only when provider is configured, session refresh, logout and offline startup.
8. Secret migration: legacy plaintext preference migration to Android Keystore, key invalidation and corrupted ciphertext recovery.
9. Backup/restore: verify user data is retained or intentionally excluded according to backup rules.
10. Device test: at least one Android 11 device and one newer Android version if available.

## Decision
Preserve all three candidates. Keep active Gradle source unchanged until the above behavior-level comparisons are complete. Any later change should be minimal, separately committed, and validated by a fresh GitHub Actions build.
