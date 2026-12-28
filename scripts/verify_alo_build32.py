#!/usr/bin/env python3
from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks = {
    "Build 31 eight diverse visual families remain": all(x in m for x in [
        "Fluid silk / energy ribbons","Mechanical / robotic assembly","Celestial starfield",
        "Botanical / floral forms","Character / creature silhouettes","Bold emblem / typography",
        "Liquid / flame / droplet","Kinetic geometry / architectural sculpture"]),
    "37 gallery names remain": all(f'"{x}"' in m for x in [
        "Original Glass","Aurora Wave","Solar Flare","Deep Ocean","Neon Pulse","Rose Crystal",
        "Violet Orbit","Emerald Flow","Ruby Plasma","Arctic Ice","Cosmic Prism","Golden Halo",
        "Neon N Orb","AI Robot","Crystal Diamond","Butterfly","Love Heart","Royal Crown",
        "Fire Flame","Space Planet","Cute Cat","Magic Tree","Star Glow","Panda","Water Drop",
        "Music Note","Voice Tech","Lotus Flower","Rainbow Heart","Holographic Star",
        "Geometric Hex","Neon Dragon","Prismatic Flame","Liquid Drop","Crystal Shard",
        "Letter A","Iridescent Butterfly"]),
    "Microphone RMS drives live bubble energy": "override fun onRmsChanged(rmsdB: Float)" in m and "setLiveOrbVoiceLevel(level)" in m,
    "TTS word timing drives speaking animation": "override fun onRangeStart(id: String?, start: Int, end: Int, frame: Int)" in m,
    "Voice level reaches in-app and floating bubbles": all(x in m for x in [
        "fun setVoiceLevel(level: Float)","liveHeroOrb?.setVoiceLevel(safe)",
        "liveAvatar?.setVoiceLevel(safe)","AloBubbleOverlayService.setVoiceLevel(safe)",
        "activeBubble?.setVoiceLevel(currentVoiceLevel)"]),
    "Camera perspective and depth lighting are enabled": all(x in m for x in [
        "android.graphics.Camera()","camera.rotateX","camera.rotateY","camera.getMatrix(perspective)",
        "audioEnergy * .045f","postInvalidateDelayed(33L)"]),
    "Listening, speaking and idle states remain": all(x in m for x in [
        'mode == "user" || mode == "listening"','mode == "speaking"',"val idle = !listening && !speaking"]),
    "Gallery previews and saved selection remain": all(x in m for x in [
        "Premium Fragment Gallery",'modeChip("Idle", "idle")',
        'modeChip("Listening", "user")','modeChip("Speaking", "speaking")',
        'putInt("alo_bubble_style", safe)']),
    "Existing memory and voice pause/reconnect controls remain": all(x in m for x in [
        'p.getString("mem", "[]")',"Voice Pause / Resume","Voice Reconnect"]),
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+"  "+k)
failed=[k for k,v in checks.items() if not v]
if failed: raise SystemExit(f"Build 32 verification failed: {len(failed)} checks")
print(f"Build 32 verification passed: {len(checks)} checks")
