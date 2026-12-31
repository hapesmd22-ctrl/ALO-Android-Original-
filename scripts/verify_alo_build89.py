from pathlib import Path
import subprocess

root = Path(".")
gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
main = (root / "app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks = {
    "versionCode 100": "versionCode = 100" in gradle,
    "versionName 89": 'versionName = "89.0-Premium-Live-Video-SFX"' in gradle,
    "screen-specific video routing": 'alo_premium_video_auto' in main and '"chat" -> 1' in main and '"live" -> 2' in main,
    "SoundPool SFX": "android.media.SoundPool" in main and "R.raw.alo_sfx_click" in main,
    "transition and confirmation SFX": "playPremiumTransition" in main and "playPremiumConfirm" in main,
    "legacy backup preserved": "showBuild87BackupDialog" in main and "createBuild87Backup" in main,
    "immersive 3D renderer preserved": "AloImmersive3DView" in main,
    "launch experience preserved": "showLaunchExperience()" in main,
    "existing live conversation preserved": "liveConversationView()" in main,
    "existing creator studio preserved": "studioView()" in main,
    "New Year mode preserved": "showNewYearMode()" in main,
}
for i in range(4):
    p = root / f"app/src/main/res/raw/alo_video_{i:02d}.mp4"
    checks[f"bundled Pexels video {i:02d}"] = p.is_file() and p.stat().st_size > 50000
for name in ("alo_sfx_click.wav", "alo_sfx_transition.wav", "alo_sfx_confirm.wav"):
    p = root / "app/src/main/res/raw" / name
    checks[f"bundled SFX {name}"] = p.is_file() and p.stat().st_size > 2000
for i in range(4):
    p = root / f"app/src/main/res/raw/alo_video_{i:02d}.mp4"
    if p.is_file():
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=codec_name,width,height,pix_fmt", "-of", "default=noprint_wrappers=1", str(p)],
            capture_output=True, text=True
        )
        checks[f"video {i:02d} decodable H.264"] = probe.returncode == 0 and "codec_name=h264" in probe.stdout and "width=720" in probe.stdout and "height=1280" in probe.stdout and "pix_fmt=yuv420p" in probe.stdout
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
if failed:
    raise SystemExit("Build89 verification failed: " + ", ".join(failed))
print(f"Build89 verifier passed {len(checks)}/{len(checks)} checks")
