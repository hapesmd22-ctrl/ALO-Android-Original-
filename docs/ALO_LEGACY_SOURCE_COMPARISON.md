# ALO Legacy Source Comparison — Pass 3

Date: 2026-12-27
Branch: alo-preservation-audit
Compared files:
- Archive root: AloV6.kt (1,058 lines)
- Legacy nested: app/src/main/MainActivity (4).kt (606 lines)
- Active Gradle source: app/src/main/java/com/alo/app/AloV6.kt (5,542 lines)
- Active manifest: app/src/main/AndroidManifest.xml
- Secondary manifest-like file: app/src/main/java/com/alo/app/AndroidManifest.xml

## Kotlin declaration comparison

Approximate declaration scan:
- Archive-root AloV6.kt: 115 declarations, 110 unique names.
- Legacy MainActivity (4).kt: 77 declarations, 76 unique names.
- Active AloV6.kt: 279 declarations, 244 unique names.

The legacy nested file's scanned function names are all represented in the active source by name. This is not proof of behavioral equivalence.

## Permission-flow comparison — verified from source

### Earlier archive-root implementation
- Requests RECORD_AUDIO, CAMERA, SEND_SMS, CALL_PHONE, READ_CONTACTS and POST_NOTIFICATIONS together during MainActivity.onCreate.
- setFlashlight requests CAMERA when missing, stores the requested torch state in pendingTorch, then resumes the flashlight operation from onRequestPermissionsResult after a grant.
- This is a broad, front-loaded permission request. Do not restore it as-is.

### Active Gradle implementation
- The launcher is EntryActivity; MainActivity is non-exported and is entered after the auth gate.
- The active permissionHubView presents separate entries for Accessibility, overlay, microphone, camera, contacts, SMS, calls, notifications and per-session screen share.
- Its local requestRuntime helper requests one permission at a time. If already granted or the OS version does not require a runtime prompt, it opens App Details rather than pretending to grant it.
- There is no onRequestPermissionsResult override in the active 5,542-line source. After a permission prompt, the user may need to repeat the original action. This is a UX gap, not a reason to bring back the old all-at-once permission prompt.
- The active AI torch command explicitly checks CAMERA permission, asks the user to grant it, and instructs them to repeat the torch command afterward.

## Flashlight behavior — verified from source

- Old setFlashlight selects the first camera with flash and calls setTorchMode; it then reports success through a Toast if no exception occurs. It does not verify the resulting torch state.
- Active AI torch flow calls AloAccess.setTorchAndVerify.
- The active helper prefers a rear-facing flash camera, registers a CameraManager.TorchCallback, sends the command, waits up to 2.2 seconds for the requested state, unregisters the callback and returns true/false/null. This is materially stronger state verification.
- Preserve the active helper. Future improvement: handle callback registration cleanup if early return occurs after starting the HandlerThread, and test concurrent camera use/no-flash hardware on devices.

## Manifest and source-set findings

- Gradle uses the standard Android application plugin and does not declare custom Kotlin/Java source sets. Therefore the active source is under app/src/main/java.
- The authoritative manifest is app/src/main/AndroidManifest.xml; it declares EntryActivity as launcher and MainActivity as non-exported.
- app/src/main/java/com/alo/app/AndroidManifest.xml is nested under the Java source directory and is not the normal manifest path. It should be treated as a stale/stray file, not a second merged manifest. Do not delete it until repository cleanup is explicitly approved.
- The authoritative manifest currently declares microphone, camera, SMS, phone-call, contacts, notification, overlay, foreground-service, wake-lock and alarm permissions. Each must be justified by a feature and requested only when needed.
- Accessibility service can read visible window content and perform gestures. This requires explicit user opt-in in Android Settings and must remain transparent, revocable and limited to user-directed actions.

## Authentication and sensitive-data review still pending

- EntryActivity is the launcher and uses Supabase email/password authentication with locally stored access/refresh tokens in the alo_auth preferences.
- It then enters MainActivity. A second local account/session path exists in the active source and must be traced before deciding whether it is redundant, legacy compatibility or a security bypass.
- Supabase profile-role verification and API secret storage/migration need a separate pass. Never publish private API keys or user secrets in source or audit documentation.

## Material differences and preservation

- Root-level AloV6.kt and app/src/main/MainActivity (4).kt are alternate historical candidates, not active Gradle source.
- Keep the active source and both historical candidates unchanged until behavior comparison is complete.
- The active source includes substantial additional Live Voice, screen capture, accessibility, project tools, Media3, photo, theme and encrypted-secret features.

## No application-source changes

This pass was read-only. No app Kotlin, manifest, Gradle, resource, database or workflow file was changed. Only this audit document is being updated on the preservation branch.

## Validation limitation

No local Gradle executable is installed in the audit container. The earlier successful GitHub Actions run proves only that the workflow built that earlier commit; it does not prove this branch or physical-device behavior. A fresh build and device tests remain required.

## Next work

1. Trace both auth/session paths and ensure there is no login bypass.
2. Inspect AloSecretStore migration, encryption and failure recovery.
3. Review Live Voice/Wake Word service lifecycle and user-visible stop controls.
4. Review MediaProjection consent and foreground-service compliance.
5. Add targeted tests, then make only minimal reviewed changes and run a fresh Actions build.
6. Keep the preservation branch separate; do not merge without explicit user approval and test evidence.