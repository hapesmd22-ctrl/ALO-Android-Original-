# ALO Legacy Source Comparison — Pass 5

Date: 2026-12-27
Branch: alo-preservation-audit

## Voice and Wake Word lifecycle — source review

- WakeWordService starts a foreground notification titled “Hey Alo সক্রিয়” and uses Android SpeechRecognizer for the wake phrase. It checks localSession, the user's wakeword toggle and RECORD_AUDIO permission before listening.
- Wake Word is opt-in through the Settings row. The row turns the stored preference off and calls stopService; it also refuses to enable the feature without microphone permission and a local session.
- When ALO returns to the foreground, MainActivity restarts WakeWordService only if the saved opt-in flag and microphone permission are still present.
- On insufficient microphone permission, WakeWordService clears the opt-in flag and stops itself. On ordinary recognition errors it retries after a delay.
- The Wake Word notification currently has no explicit Stop action and is not marked ongoing. The user can stop it from ALO Settings, but a direct notification stop control would make microphone use more transparent and easier to end.
- LiveService checks the login/session marker, microphone permission and Gemini key before starting microphone foreground work. It acquires a bounded partial WakeLock and restores audio mode/focus during shutdown.
- LiveService stopAll releases AudioRecord, AudioTrack, audio effects, WebSocket, screen capture resources, wake lock/audio focus, floating bubble service and foreground notification.
- The Live Voice foreground notification currently has no direct Stop action. Add a visible stop affordance in a future minimal UI/service patch; do not rely only on returning to the app.

## Screen-share lifecycle — source review

- Screen sharing starts only after the activity launches Android's MediaProjection consent UI. The result is passed to LiveService, which checks the live session before starting capture.
- LiveService registers MediaProjection.Callback and releases VirtualDisplay, ImageReader and MediaProjection in stopScreen; stopAll also calls stopScreen.
- The Permission Center entry starts a new share request when live is active; it does not provide a dedicated in-app Stop Screen Share control. The Android system's projection controls remain available, but ALO should expose an explicit stop control too.
- startScreen catches setup exceptions but does not call stopScreen in the catch path. If setup partially allocates resources before failing, a cleanup path should be added.
- Frame capture sends downscaled JPEG frames over the active Live connection. This must remain explicit, session-bound and user-revocable; do not add silent/background capture.

## Android foreground-service notes

- Manifest declares LiveService as microphone|mediaProjection, WakeWordService as microphone and AloBubbleOverlayService as specialUse, with the corresponding foreground-service permissions in the authoritative manifest.
- The source calls startForeground with microphone type for Live Voice and microphone|mediaProjection types for screen share on Android 10+.
- These source declarations look aligned at a high level, but target Android 14+ runtime behavior still needs device/API-level verification; source inspection is not proof of policy compliance or successful service startup.

## Priority follow-up before code changes
1. Add Stop actions to Wake Word and Live Voice foreground notifications, with explicit PendingIntent handling and safe service shutdown.
2. Add a dedicated Stop Screen Share control and invoke the same cleanup path used by MediaProjection.Callback.
3. Ensure startScreen failure always releases any partially allocated projection/display/reader resources.
4. Test wake word on/off, app background, screen lock, microphone revocation, notification dismissal, network loss, Live stop and logout.
5. Test screen-share consent, user stop from Android system UI, app Live stop, activity recreation, rotation and partial setup failure.

## Change boundary
This pass was read-only. No application Kotlin, manifest, Gradle, resource, database or workflow file was changed. Only this audit document is being updated on alo-preservation-audit. Main remains untouched.