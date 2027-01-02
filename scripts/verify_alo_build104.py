from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
    "Build104 versionCode 115": "versionCode = 115" in gradle,
    "Build104 versionName": 'versionName = "104.0-Voice-Reliability-Upgrade"' in gradle,
    "Package identity preserved": 'applicationId = "com.alo.app"' in gradle,
    "Bangla Bangladesh recognition retained": '.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "bn-BD")' in main,
    "Multi-candidate confidence selector retained": "AloVoiceCandidateSelector.select(candidates" in main,
    "Partial transcript display retained": "override fun onPartialResults(r: Bundle)" in main,
    "Retry is single-instance and cancellable": "private var speechRetryTask: Runnable? = null" in main and "private fun cancelSpeechRetry()" in main and "ui.removeCallbacks(it)" in main,
    "Retry uses bounded exponential backoff": "coerceAtMost(6)" in main and "minOf(8000L, 500L * (1 shl (speechRetryCount - 1)))" in main,
    "Recognizer construction failure recovers": "ভয়েস ইনপুট প্রস্তুত হচ্ছে না; আবার চেষ্টা করছি।" in main and "scheduleSpeechRetry()" in main,
    "Recognition start exceptions recover": "মাইক্রোফোন সেশন শুরু হয়নি; আবার চেষ্টা করছি।" in main and "RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 1100L" in main,
    "Unavailable recognition service is reported honestly": "Google Speech Services পরীক্ষা করো" in main,
    "Live stop cancels pending retries": "cancelSpeechRetry()" in main and "sr?.cancel()" in main,
    "Activity destruction releases recognizer and retry": "cancelSpeechRetry(); renderLiveAvatar(false)" in main and "sr?.destroy(); sr = null" in main,
    "Shilpi voice mode remains": "else if (isShilpiMode()) { tts.setSpeechRate(0.97f)" in main,
    "Live PCM audio and effects remain": "AudioRecord(MediaRecorder.AudioSource.VOICE_COMMUNICATION" in main and "AcousticEchoCanceler.create" in main and "NoiseSuppressor.create" in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build104 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build104 verification failed")
