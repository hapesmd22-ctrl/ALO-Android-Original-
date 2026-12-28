# ALO Build 19 — Task Intelligence & Voice Reliability

Status: planning and source review started from the user-accepted Build 18 baseline. This branch is isolated from main.

## Repository safety
- Repository: hapesmd22-ctrl/ALO-Android-Original-
- Base branch: alo-build-18-security-session
- Work branch: alo-build-19-task-intelligence
- Do not modify main or the original source ZIP.
- Do not merge this branch without separate explicit approval.
- Preserve package ID com.alo.app and the persistent Development signing certificate.
- Build 19 must use a versionCode greater than 29.

## Confirmed Build 18 acceptance
The owner reported successful physical-device checks for installing Build 18 over Build 17, login session persistence, logout/login, and token refresh. Treat these as owner-reported acceptance, not as automated device-lab evidence.

## Build 19 goals
1. Task intelligence: improve Bengali instruction parsing, task decomposition, explicit progress states, and bounded task history.
2. Voice reliability: improve recoverable speech errors, clear listening/working/stopped states, and cancellation behavior without silent background capture.
3. Action safety: require clear confirmation before sensitive actions; never silently send messages, place calls, or disclose private data.
4. Privacy and audit: minimize collected data, keep task logs bounded, and make cancellation/stop controls visible.
5. Compatibility: preserve all Build 17 voice/permission gates and Build 18 encrypted-token/session behavior.

## Supabase Free Plan security audit — read-only findings
Project ref: xmouzhjpawygusdhvwzc
Project state: ACTIVE_HEALTHY
Supabase Security Issues check: complete; one warning remains: auth_leaked_password_protection (Leaked Password Protection Disabled). This is a Free Plan feature limitation confirmed by the owner and is not represented as fixed.
- public.alo_profiles has RLS enabled.
- The only public policy found is SELECT for authenticated users where auth.uid() = id.
- All inspected storage tables have RLS enabled.
- No public views were found in the inspected catalog.
- public.alo_assign_first_admin() is SECURITY DEFINER, owned by postgres, has an empty search_path, and its ACL grants EXECUTE only to postgres (no PUBLIC/anon/authenticated execute grant). Its body assigns admin only to the verified, email-confirmed owner email and updates app_metadata.
- These are targeted catalog checks, not a complete penetration test or proof of every possible application-layer security property.

## Build 19 implementation gates
- Inspect task parser, task executor, cancellation, and voice lifecycle in the original source archive before changing code.
- Implement only minimal, exact-match, fail-closed patches; refuse ambiguous patch matches.
- Add static regression tests for Bengali task handling, task state transitions, cancellation, explicit confirmation gates, and no silent sensitive actions.
- Retain and run all existing Build 17 and Build 18 regression checks.
- Compile, sign with the same persistent Development Key, and verify package/version/certificate.
- Record APK SHA-256, artifact ID, workflow run, and expiry.
- Physical-device acceptance remains pending until the owner installs and tests the resulting APK.

## Explicitly out of scope
- No request for every Android permission at first launch.
- No silent microphone or screen capture.
- No autonomous calls, message sending, or private-data disclosure.
- No production Supabase schema/Auth changes without a separately reviewed change.
- No Pro Plan purchase or false claim that leaked-password protection has been enabled.
