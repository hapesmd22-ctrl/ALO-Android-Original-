# ALO Build99 — Live Voice Quick Panel

Build99 corrects the Build98 Quick Settings tile so it controls ALO Live Voice rather than the flashlight.

## User-visible behavior
- Tapping the ALO Live tile starts Live Voice through the existing `LiveService`, without launching the main activity.
- Starting Live Voice automatically requests the existing ALO floating bubble service when Android's overlay permission is already granted.
- Tapping the tile again stops Live Voice and removes the bubble.
- The existing Hey ALO / Hey Hello wake-word service uses the same LiveService start path, so it also receives the bubble lifecycle.
- A short Bengali startup greeting is selected by time of day and rotated to avoid immediately repeating the previous phrase.
- Flashlight voice commands remain available; the ALO Quick Settings tile is dedicated to Live Voice.

## Android constraints
- The user must add the ALO Live tile once from Quick Settings > Edit tiles.
- Microphone, overlay and relevant ALO login/API configuration must already be granted or completed.
- Android/OEM policy can restrict microphone foreground services and wake-word listening while locked or after the app is force-stopped. Build99 does not bypass those platform restrictions.
- If overlay permission is not granted, Live Voice can start but Android will not display the floating bubble until the user grants Display over other apps permission.

## Build metadata
- versionCode: 110
- versionName: 99.0-Live-Voice-Quick-Panel
