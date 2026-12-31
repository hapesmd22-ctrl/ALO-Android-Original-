# ALO Build90 — 3D Video Particle Bubble

Build90 is an additive upgrade on the user-validated Build89 baseline.

## New selectable bubble
- Adds a separate gallery entry: **3D Video Particle Sphere · Aurora**.
- Uses the existing AloWaterBubbleView renderer and existing appearance-style selection/persistence.
- Draws a glass sphere with layered radial lighting, moving fluid-like translucent ribbons, a drifting luminous core, three independently rotating orbital rings, and 42 depth-varying particles.
- Animated specular highlights and continuous redraw create a live-video-like motion effect.
- Existing voice-energy input subtly influences the sphere pulse and particle depth/size.

## Compatibility and preservation
- No new Android permissions, network requests, or third-party dependencies.
- Uses native Android Canvas drawing; no additional MP4 is downloaded or embedded for the bubble itself.
- Existing bubble gallery styles, Leda face bubble, cosmic bubble renderers, premium 3D renderer, Build89 screen video themes and SoundPool effects remain in place.
- Package remains com.alo.app; persistent signing configuration remains owned by the existing CI workflow.
- Version: 101 / 90.0-3D-Video-Particle-Bubble.

The renderer is an animated, procedural Canvas bubble rather than a prerecorded video texture. This keeps the effect offline and lightweight while giving it continuous video-like motion.

CI metadata and artifact verification are pinned to versionCode 101 and versionName 90.0-3D-Video-Particle-Bubble.
