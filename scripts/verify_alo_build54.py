from pathlib import Path
root=Path.cwd()
if (root/'app/src/main/java/com/alo/app/AloV6.kt').exists():
    s=(root/'app/src/main/java/com/alo/app/AloV6.kt').read_text()
    g=(root/'app/build.gradle.kts').read_text()
else:
    s=(root/'src/main/java/com/alo/app/AloV6.kt').read_text()
    g=(root/'build.gradle.kts').read_text()
checks={
 'Build54 versionCode': 'versionCode = 65' in g,
 'Build54 versionName': '54.0-Premium-Live-Companion' in g,
 'Premium Bengali salam greeting': 'আসসালামু আলাইকুম! ALO-তে আপনাকে স্বাগতম।' in s,
 'ALO identity greeting retained': 'আমি আলো, তোমার AI সহকারী।' in s,
 'Contextual permission explanation': 'কোনো নির্দিষ্ট কাজের জন্য অতিরিক্ত অনুমতি দরকার হলে' in s,
 'Permission is not auto-granted': 'ব্যবহারকারীর স্পষ্ট সম্মতি ছাড়া কোনো অনুমতি চালু' in s,
 'Screen share one-time announcement': 'স্ক্রিন শেয়ার চালু হয়েছে—এখন তুমি চাইলে স্ক্রিনের কোনো কাজ করতে আমাকে বলতে পারো।' in s,
 'Screen transitions not proactively announced': 'val currentWindowSeq = AloAccess.windowChangeSeq' not in s and 'Android একটি বড় window/app transition' not in s,
 'Task-gated screen inspection preserved': 'isScreenTaskActive(frameAt)' in s and 'activateScreenTask()' in s,
 'Idle timer exactly 60 seconds': 'h.postDelayed(task, 60_000L)' in s,
 'Idle timer starts after Live setup': 'ready = true\n                resetLiveIdleTimer()' in s,
 'Idle timer resets on user interruption': 'if (sc.optBoolean("interrupted")) {\n                resetLiveIdleTimer()' in s,
 'Idle timer resets on user transcription': 'if (it.isNotBlank()) {\n                    resetLiveIdleTimer()' in s,
 'One nudge per idle period': 'if (!run || !ready || inMandatoryBreak || idleNudgeSent)' in s and 'idleNudgeSent = true' in s,
 'No repeated nudges until user activity': 'u.isNotEmpty() || (m.isNotEmpty() && !idleNudgeSent)' in s,
 'Nudge waits while assistant audio is active': 'if (assistantAudioActive)' in s,
 'Assistant audio active tracking': 'assistantAudioActive = true' in s and 'assistantAudioActive = false' in s and 'm.isNotEmpty() || assistantAudioActive' in s,
 'Idle callbacks cleaned on stop': 'idleCheckTask?.let { h.removeCallbacks(it) }; idleCheckTask = null' in s,
 'Screen sharing still uses MediaProjection': 'getMediaProjection(rc, data)' in s and 'screenShareAnnouncementPending = true' in s,
 'Build53 Gemini 3.8 TTS retained': 'gemini-3.8-flash-tts' in s and 'gemini-3.8-flash-lite-tts' in s,
 'Build52 screen intelligence and permission hub retained': 'private fun permissionHubView()' in s and 'private fun activateScreenTask()' in s,
}
for name, ok in checks.items(): print(('PASS' if ok else 'FAIL')+' '+name)
print(f'RESULT: {sum(checks.values())}/{len(checks)} checks passed')
if not all(checks.values()): raise SystemExit(1)
