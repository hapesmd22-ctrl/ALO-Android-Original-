# ALO Build89 — Premium Live Video & Sound Effects

Build89 is an additive upgrade on top of the user-tested Build88 baseline.

## Embedded video themes
Four real Pexels video clips are downloaded during CI, transcoded to portrait 720×1280 H.264/yuv420p and packaged as Android raw resources. Runtime playback uses the existing Jetpack Media3 ExoPlayer integration and local android.resource URIs; it does not stream these backgrounds from the network.

- https://www.pexels.com/video/abstract-neon-light-geometry-in-virtual-space-30064802/
- https://www.pexels.com/video/futuristic-neon-digital-abstract-animation-30064799/
- https://www.pexels.com/video/abstract-neon-particle-wave-motion-background-29298412/
- https://www.pexels.com/video/abstract-3d-particle-explosion-with-neon-colors-36247481/

Pexels license: https://www.pexels.com/license/
Pexels terms: https://www.pexels.com/terms-of-service/

The footage is used as integrated app UI backgrounds, not redistributed as standalone stock media. Video backgrounds are muted; the separate UI sound effects are original synthesized audio generated during CI.

## Screen routing
- Home: Neon Prism
- Chat: Particle Wave
- Live: Cosmic Burst
- Settings: Geometry Tunnel

The Settings control can switch between automatic screen-specific themes and the existing manual Video Gallery selection. Existing 24-slot gallery behavior remains; only the first four bundled video resources are replaced by the new footage.

## Sound effects
CI generates original 48 kHz stereo WAV assets for UI click, screen transition and apply confirmation. SoundPool plays them using the existing sfx preference; the previous ToneGenerator remains as fallback. The SoundPool is released with the Activity lifecycle.

## Performance and compatibility
- Portrait 720×1280, H.264 baseline, yuv420p, 24 fps, 8-second clips.
- No new Android permissions.
- Videos are muted and looped by the existing Media3 player.
- Android 11 / API 30 compatibility retained (app minSdk 24).
- Existing package, signing identity, backups, chat, Live Voice, settings and other features remain unchanged.
