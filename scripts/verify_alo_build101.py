from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
    "Build101 versionCode 112": "versionCode = 112" in gradle,
    "Build101 versionName": 'versionName = "101.0-Concise-Live-Greeting-Barge-In"' in gradle,
    "Concise fixed Bengali greeting": "আসসালামু আলাইকুম! আমি আলো, তোমার AI সহকারী।" in main,
    "Greeting limited to two or three short sentences": "সর্বোচ্চ দুই বা তিনটি ছোট বাক্যে" in main,
    "No random or long startup introduction": "এলোমেলো পরিচিতি বা দীর্ঘ বক্তৃতা তৈরি করবে না" in main,
    "User speech takes priority and interrupts greeting": "সঙ্গে সঙ্গে নিজের কথা ও অডিও থামিয়ে" in main and "ব্যবহারকারীর কথা সবসময় অগ্রাধিকার পাবে" in main,
    "Existing Live interruption event handling retained": 'sc.optBoolean("interrupted")' in main and 'onBubbleState?.invoke("user")' in main,
    "Gemini startup greeting stops on Live interruption": 'if (sc.optBoolean("interrupted")) {\n                resetLiveIdleTimer()\n                AloLiveGreeting.stop()' in main,
    "Gemini startup greeting stops on user transcription": 'if (it.isNotBlank()) {\n                    resetLiveIdleTimer()\n                    AloLiveGreeting.stop()' in main,
    "Screen-share announcement remains concise": "স্ক্রিন শেয়ার চালু হলে কেবল একবার সংক্ষেপে নিশ্চিত করবে" in main,
    "Existing mood, voice and settings preserved": "resolveMoodProfile()" in main and "gv" in main,
    "Existing Live startup and shutdown lifecycle retained": "private fun startLive()" in main and "AloLiveGreeting.stop()" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build101 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build101 verification failed")
