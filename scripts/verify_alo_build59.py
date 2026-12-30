from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "Build59 versionCode 70":"versionCode = 70" in g,
 "Build59 versionName":"59.0-Intelligence-Performance-Upgrade" in g,
 "Package identity preserved":'applicationId = "com.alo.app"' in g,
 "42 bubble styles retained":'currentAppearanceStyle = style.coerceIn(0, 41)' in s and '"Premium 3D A Orbit"' in s and '"Premium 3D N Orbit"' in s,
 "Premium 3D Orbital Glass retained":'"Premium 3D Orbital Glass"' in s,
 "True 3D 16-panel renderer retained":'val panels = 16' in s and 'camera.rotateZ((t * (if (speaking) 76.0' in s,
 "Three independently rolling rings retained":'railCamera.rotateX((42.0' in s and 'railCamera.rotateY((58.0' in s and 'railCamera.rotateZ((spin * (if (i == 0) 126.0' in s,
 "Speech fragmentation and reassembly retained":'breakup * (.88f + .18f * depth)' in s and 'else if (listening) .06f + e * .18f' in s,
 "A/N 3D rotation retained":'letterCamera.rotateY((t * (if (speaking) 112.0' in s and 'letterCamera.rotateX((t * (if (speaking) -84.0' in s,
 "Adaptive main particle budget":"val particleCount = if (base < 112f) 12 else if (base < 176f) 17 else 22" in s,
 "Adaptive A/N particle budget":"val particleCount = if (base < 112f) 16 else if (base < 176f) 22 else 28" in s,
 "Salam-first varied greeting":'return "আসসালামু আলাইকুম! ALO Live-এ তোমাকে স্বাগতম। $entrance' in s and 'val entrance = when' in s,
 "Multi-step task planning guidance":"জটিল বা একাধিক ধাপের অনুরোধ পেলে প্রথমে লক্ষ্যটি নির্ধারণ করবে" in s,
 "One essential clarification question":"একবারে সবচেয়ে জরুরি একটি প্রশ্ন করবে" in s,
 "Verify and report task outcomes":"ফলাফল যাচাই করবে এবং কী সম্পন্ন হয়েছে" in s,
 "Explicit approval for consequential actions":"অপরিবর্তনীয় পরিবর্তন আনে—এমন কাজের আগে স্পষ্ট অনুমতি নেবে" in s,
 "Task-directed screen analysis":"শুধু সেই কাজের প্রয়োজনীয় অংশ বিশ্লেষণ করব" in s and "অদৃশ্য তথ্য অনুমান করব না" in s,
 "No unsolicited screen narration":"প্রতিটি স্ক্রিন পরিবর্তন নিজে থেকে বর্ণনা করবে না" in s,
 "Build54 idle check-in preserved":"h.postDelayed(task, 60_000L)" in s,
 "Build53 TTS models preserved":"gemini-3.8-flash-tts" in s and "gemini-3.8-flash-lite-tts" in s,
 "Leda preference preserved":'Profile("leda", "Leda"' in s,
}
for k,v in checks.items(): print(("PASS " if v else "FAIL ")+k)
failed=[k for k,v in checks.items() if not v]
print(f"RESULT: {len(checks)-len(failed)}/{len(checks)} checks passed")
if failed: raise SystemExit(1)
