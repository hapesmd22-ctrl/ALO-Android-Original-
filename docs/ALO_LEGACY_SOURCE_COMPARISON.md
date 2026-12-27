# ALO Legacy Source Comparison — Pass 4

Date: 2026-12-27
Branch: alo-preservation-audit

## Pass 3 carry-forward
- Earlier root AloV6.kt requests six runtime permissions together at startup and resumes torch after a permission grant.
- Active source has a separate Permission Center and a torch state-verification callback. Keep the active path; do not restore the old implementation.
- Active launcher manifest is app/src/main/AndroidManifest.xml. The similarly named file under app/src/main/java is not the standard merged manifest path.
- Active torch helper returns observed state after a CameraManager callback; old helper only reported command success.

## Authentication path — source trace

### Launcher flow
- app/src/main/AndroidManifest.xml declares EntryActivity as the exported MAIN/LAUNCHER activity. MainActivity is declared exported=false.
- EntryActivity uses Supabase email/password sign-up and password sign-in. It stores access_token, refresh_token, user_id and email in the alo_auth preferences.
- EntryActivity saveSession also sets localSession=true and copies the Supabase user ID, email and server-derived role into the alo preferences before starting MainActivity.
- EntryActivity syncRole reads alo_profiles.role using the authenticated bearer token and accepts only admin or user. Missing profile or failed role lookup prevents a successful saveSession call from completing.
- Existing sessions are checked against Supabase /auth/v1/user and refreshed through the refresh_token endpoint when needed.

### Legacy local-account flow still compiled in MainActivity
- MainActivity still contains localAccounts(), localPasswordHash(), authView() and authFlow().
- This path stores accounts in local SharedPreferences and uses salted SHA-256 for password verification; it is not a server-backed account or a cross-device identity.
- Its first locally created account receives role=admin. This must not be treated as authoritative owner/admin identity for server-side privileges.
- The normal launcher path sets localSession before entering MainActivity, so the local auth screen appears to be a legacy fallback rather than the intended primary login. However, it remains compiled and must be traced through every internal navigation/service entry before removal.
- Logout clears both localSession identity fields and alo_auth preferences, then returns to EntryActivity.
- Do not merge or trust local role values for privileged server operations. Server authorization must remain enforced by Supabase RLS/verified claims.

## Secret storage — source trace

- AloSecretStore uses AndroidKeyStore AES/GCM/NoPadding with a non-exportable AES key and a random 12-byte IV. This is a sound baseline for locally stored provider credentials.
- Existing plaintext values in the alo preferences are lazily migrated to the alo_secrets preferences on first read. The old plaintext preference is removed only after encrypted storage succeeds; if migration fails, the legacy value is retained.
- Blank values remove both encrypted and legacy copies.
- If an encrypted value exists but decryption fails, get() currently returns an empty string without distinguishing key invalidation, corrupt ciphertext or other crypto failure. This can make a saved API key appear missing with no actionable explanation.
- Recommended next change: return a typed result (available / missing / recovery-required), preserve ciphertext until explicit user replacement, show a clear recovery prompt and never silently downgrade to plaintext. Test key invalidation and corrupted ciphertext before implementing.
- Never put actual user API keys or tokens in repository code, logs or audit docs. The Supabase publishable key is client configuration, not a substitute for server-side authorization.

## Findings requiring follow-up
1. Verify all internal callers that can open MainActivity without passing through EntryActivity; decide whether the local auth route is dead code or an unintended alternate login.
2. Check every use of role=admin and confirm privileged actions are authorized server-side, not from locally editable SharedPreferences.
3. Improve secret decryption failure reporting and recovery without exposing or logging credential contents.
4. Inspect session refresh, logout, password recovery and profile-role sync with a configured Supabase project.
5. Run a fresh branch build and device tests; source inspection is not runtime proof.

## Change boundary
This pass was read-only. No application Kotlin, manifest, Gradle, resource, database or workflow file was changed. Only this documentation file is being updated on alo-preservation-audit. The main branch remains untouched.