#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build 32 {label}: expected one anchor, found {n}; refusing patch")
    s = s.replace(old, new, 1)

# Continuous voice energy is a presentation signal only; it does not store audio.
once('''    private var appearanceStyle = 0
    fun setAppearanceStyle(style: Int) {
        appearanceStyle = style.coerceIn(0, 36)
        invalidate()
    }''',
'''    private var appearanceStyle = 0
    @Volatile private var voiceLevel = 0f
    fun setVoiceLevel(level: Float) {
        voiceLevel = level.coerceIn(0f, 1f)
        postInvalidateOnAnimation()
    }
    fun setAppearanceStyle(style: Int) {
        appearanceStyle = style.coerceIn(0, styleHues.lastIndex)
        invalidate()
    }''', "view voice-energy state")

# Feed microphone RMS and TTS word timing to all visible bubble surfaces.
once('''    private fun setLiveOrbMode(mode: String) {
        lastBubbleMode = mode
        liveHeroOrb?.setMode(mode)
        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)
    }''',
'''    private fun setLiveOrbMode(mode: String) {
        lastBubbleMode = mode
        liveHeroOrb?.setMode(mode)
        liveAvatar?.setMode(mode)
        AloBubbleOverlayService.setMode(mode)
    }

    private fun setLiveOrbVoiceLevel(level: Float) {
        val safe = level.coerceIn(0f, 1f)
        liveHeroOrb?.setVoiceLevel(safe)
        liveAvatar?.setVoiceLevel(safe)
        AloBubbleOverlayService.setVoiceLevel(safe)
    }''', "shared voice-energy propagation")

# Reuse the existing SpeechRecognizer RMS callback; do not declare a duplicate override.
once('''            override fun onBeginningOfSpeech() { setLiveOrbMode("user") }''',
'''            override fun onBeginningOfSpeech() { setLiveOrbMode("user"); setLiveOrbVoiceLevel(0.18f) }''',
     "microphone speech-start state")

import re
speech_anchor = s.index('override fun onBeginningOfSpeech() { setLiveOrbMode("user"); setLiveOrbVoiceLevel(0.18f) }')
pattern = r'(override fun onRmsChanged\((\w+): Float\)\s*\{)([^{}]*)(\})'
m = re.search(pattern, s[speech_anchor:])
if not m:
    raise SystemExit("Build 32 microphone RMS callback: existing callback not found after speech start")
param = m.group(2)
body = m.group(3)
if "setLiveOrbVoiceLevel" not in body:
    replacement = m.group(1) + body + f"\n                val level = (({param} + 2f) / 14f).coerceIn(0f, 1f)\n                setLiveOrbVoiceLevel(level)\n            " + m.group(4)
    absolute_start = speech_anchor + m.start()
    absolute_end = speech_anchor + m.end()
    s = s[:absolute_start] + replacement + s[absolute_end:]


# TTS range callbacks track spoken word timing; no microphone recording or playback capture.
once('''            override fun onStart(id: String?) { setLiveOrbMode("speaking") }''',
'''            override fun onStart(id: String?) { setLiveOrbMode("speaking"); setLiveOrbVoiceLevel(0.42f) }
            override fun onRangeStart(id: String?, start: Int, end: Int, frame: Int) {
                val span = (end - start).coerceAtLeast(1)
                val level = (0.30f + (span / 14f).coerceAtMost(0.65f))
                setLiveOrbVoiceLevel(level)
            }''', "TTS word-timing callback")
once('''            override fun onDone(id: String?) { if (id == "last") ui.post { if (live && !busy && !livePaused) { setLiveOrbMode("listening"); listen() } else setLiveOrbMode("idle") } }''',
'''            override fun onDone(id: String?) { if (id == "last") ui.post { setLiveOrbVoiceLevel(0f); if (live && !busy && !livePaused) { setLiveOrbMode("listening"); listen() } else setLiveOrbMode("idle") } }''',
     "TTS voice-energy reset")

# Keep the overlay synchronized even when it is created after a voice callback.
once('''        @Volatile private var currentAppearanceStyle = 0
        fun setAppearanceStyle(style: Int) {''',
'''        @Volatile private var currentAppearanceStyle = 0
        @Volatile private var currentVoiceLevel = 0f
        fun setVoiceLevel(level: Float) {
            currentVoiceLevel = level.coerceIn(0f, 1f)
            activeBubble?.post { activeBubble?.setVoiceLevel(currentVoiceLevel) }
        }
        fun setAppearanceStyle(style: Int) {''', "overlay voice-energy state")
once('''            v.setAppearanceStyle(currentAppearanceStyle)
            v.setMode(currentMode)''',
'''            v.setAppearanceStyle(currentAppearanceStyle)
            v.setVoiceLevel(currentVoiceLevel)
            v.setMode(currentMode)''', "overlay voice-energy restore")

# Make every existing design react to real voice level with perspective, depth and kinetic deformation.
once('''        val idle = !listening && !speaking
        val styleIndex = appearanceStyle.coerceIn(0, styleHues.lastIndex)''',
'''        val idle = !listening && !speaking
        val audioEnergy = if (speaking) maxOf(voiceLevel, .24f + .46f * (0.5f + 0.5f * kotlin.math.sin(t * 2.7).toFloat()))
                          else if (listening) voiceLevel else .08f
        val styleIndex = appearanceStyle.coerceIn(0, styleHues.lastIndex)''', "audio energy in renderer")
once('''        val contraction = if (listening) .48f else if (speaking) 1.42f else 1f
        val motion = if (speaking) 1.35f else if (listening) .38f else .62f''',
'''        val contraction = if (listening) .76f - audioEnergy * .12f else if (speaking) 1.08f + audioEnergy * .24f else 1f
        val motion = if (speaking) 1.35f + audioEnergy * 1.65f else if (listening) .38f + audioEnergy * 1.85f else .62f''',
     "voice-driven scale and motion")
once('''        canvas.translate(0f, bob)
        canvas.scale(contraction, contraction, cx, cy)''',
'''        canvas.translate(0f, bob)
        // Camera projection adds perspective parallax and changing face angles to each chosen design.
        val camera = android.graphics.Camera()
        camera.rotateX((kotlin.math.sin(t * .83).toFloat() * (5f + audioEnergy * 16f)))
        camera.rotateY((kotlin.math.cos(t * .71).toFloat() * (8f + audioEnergy * 22f)))
        camera.rotateZ((kotlin.math.sin(t * .43).toFloat() * (2f + audioEnergy * 5f)))
        val perspective = android.graphics.Matrix()
        camera.getMatrix(perspective)
        perspective.preTranslate(-cx, -cy)
        perspective.postTranslate(cx, cy)
        canvas.concat(perspective)
        canvas.scale(contraction, contraction, cx, cy)''', "3D camera perspective")
once('''        val base = minOf(w, h) * .245f''',
'''        val base = minOf(w, h) * .245f * (1f + audioEnergy * .045f)''',
     "voice-driven design scale")
once('''        if (isShown) postInvalidateDelayed(40L)''',
'''        if (isShown) postInvalidateDelayed(33L)''', "smooth 30fps animation")

p.write_text(s, encoding="utf-8")
print("Build 32 voice-reactive perspective/depth animation patch applied.")
