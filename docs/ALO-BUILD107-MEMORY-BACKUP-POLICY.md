# ALO Build107 — Memory Backup and Recovery Policy

**Baseline:** Build107, commit `1123345dc46c5e3e2367c288702545071cf0d353`  
**Policy status:** Approved conservative interim policy for the next engineering change.  
**Signing constraint:** Do not change the existing Build107 package identity or development signing certificate. Any future release signing migration requires a separate, explicit plan.

## Decision

Until a tested encrypted export/import feature exists, Android Auto Backup and device-to-device transfer must not copy encrypted app data whose decryption key is bound to the source device's Android Keystore.

The following stores are in scope for exclusion from both cloud backup and device transfer:

- SharedPreferences file `alo_memory_secure_v1` (encrypted long-term memory).
- `files/alo-development-projects` (encrypted project configuration and session data).
- Existing auth/session and secret stores already excluded by the current backup rules must remain excluded.

This is an interim confidentiality and data-integrity policy. It prevents a restore from silently placing undecryptable ciphertext on another device; it does **not** provide cross-device memory continuity.

## User-visible behavior and data lifecycle

1. On the current device, local encrypted memory remains available as long as the app data and the matching Android Keystore key remain intact.
2. Reinstalling the app, clearing app data, losing the device, or moving to a new device may make this local memory unrecoverable.
3. The app must not imply that memory is cloud-backed or safely transferable until export/import is implemented and tested.
4. Do not upload raw memory, auth tokens, project secrets, or Keystore material to GitHub Actions artifacts, logs, or ordinary cloud backups.

## Required implementation

Update both backup configuration formats used by the app:

- Android 12+ `data-extraction-rules`: exclude the above preference and file paths from both `cloud-backup` and `device-transfer`.
- Legacy `full-backup-content`: exclude the same paths.

Preserve the existing exclusions. Confirm the manifest references the intended XML resources and that backup behavior matches the app's supported Android versions.

## Cross-device continuity — future feature

Implement a user-initiated encrypted export/import flow before claiming memory portability:

- Explicit user action and clear explanation of what is exported.
- User-chosen recovery passphrase; never transmit it to the server.
- Authenticated encryption with a versioned envelope and KDF parameters suitable for offline password-based recovery.
- Import confirmation, integrity/authentication failure handling, schema migration, and duplicate/conflict policy.
- No silent overwrite of existing memory.
- Automated tests for wrong passphrase, tampering, interrupted export/import, empty archive, version migration, and large memory sets.
- Do not export access tokens, refresh tokens, API keys, or device-bound credentials with memory.

## Acceptance gates

- Both backup XML formats contain matching exclusions.
- Manifest resource references are valid.
- A static test asserts that sensitive stores remain excluded in cloud backup and device transfer.
- Existing Build107 signing certificate and package identity are unchanged.
- A device test confirms local memory still works after an in-place update.
- A separate restore test confirms excluded ciphertext is not restored to a different device.
- Cross-device memory continuity is not marked complete until the encrypted export/import feature passes its own tests.

## Current limitation

The audit branch currently contains the audit notes and selected scripts, but not the complete Android project tree needed to safely patch and build the manifest/backup XML files. Therefore this policy document records the decision only; it does not claim that app backup behavior has already changed. The next code change must be made against the exact Build107 full-source snapshot and verified in CI.
