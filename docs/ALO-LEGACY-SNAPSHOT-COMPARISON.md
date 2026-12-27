# ALO Legacy Snapshot Comparison

Baseline commit: 8850624e7024f4b0f8cbf7e757a0eea8579a1520
Primary runtime file: app/src/main/java/com/alo/app/AloV6.kt (5,542 lines)

## Files compared
- Root AloV6.kt (1,058 lines)
- app/src/main/MainActivity (4).kt (606 lines)
- app/src/main/java/com/alo/app/AloV6.kt (5,542 lines)

## Results
- The active primary implementation is substantially larger and contains the current integrated feature set.
- Root AloV6.kt and active AloV6.kt have low line-based similarity (0.221). They are distinct snapshots, not safe replacements for one another.
- Root AloV6.kt and MainActivity (4).kt have 0.708 line-based similarity; they appear to be related earlier snapshots, but neither is the active Gradle source path.
- The older MainActivity (4).kt declarations are represented in the current primary implementation; do not remove the old file until its full semantic diff is reviewed.
- Root AloV6.kt has two declarations not present by exact name in the active implementation: setFlashlight() and onRequestPermissionsResult(). The current source contains setTorchAndVerify() and a Permission Hub with requestRuntime(), which may supersede those older paths. Verify behavior before treating them as equivalent.
- The active implementation adds major code paths not present in the root snapshot: Project ZIP/folder import, Android project build, website generation/publishing and GitHub operations, Video Studio timeline/export, Photo Studio and AI image operations, attachments/artifact ZIP, Supabase/local account screens, Permission Hub, voice profile catalog, admin companion gating, enhanced accessibility verification, WakeWordService, floating overlay/avatar, and expanded LiveService screen/audio handling.
- The active source includes classes AloSecretStore, AloVoiceProfileCatalog, WakeWordService, LiveService, AloBubbleOverlayService, AloWaterBubbleView, AloFallbackAvatarView, and AloV10AvatarView. The root snapshot does not include most of these later modules.

## Required preservation actions
1. Retain both legacy files in the archive/repository as historical reference.
2. Trace old setFlashlight() and permission-result handling against current torch and permission flows.
3. Compare user-visible commands in old runTags() with current runTags() and verify no command regression.
4. Compare old LiveService tool handling with current LiveService, especially audio lifecycle, MediaProjection start/stop, reconnect, and confirmation behavior.
5. Compare old Accessibility operations with the current AloAccess implementation; test only on a controlled device with user opt-in.
6. Do not copy whole legacy files over the active source. Port only a verified missing behavior as a minimal isolated change.

## Verification limitation
This is a declaration and source-structure comparison, not a complete semantic proof. Runtime behavior still needs tests on a real Android device.