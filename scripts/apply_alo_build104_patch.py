from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build104 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

main = once(
    main,
    "    private var speechRetryCount = 0\n\n    private fun scheduleSpeechRetry() {\n        if (!live || busy || livePaused) return\n        speechRetryCount = (speechRetryCount + 1).coerceAtMost(6)\n        val delayMs = minOf(8000L, 500L * (1 shl (speechRetryCount - 1)))\n        ui.postDelayed({ if (live && !busy && !livePaused) listen() }, delayMs)\n    }",
    "    private var speechRetryCount = 0\n    private var speechRetryTask: Runnable? = null\n\n    private fun cancelSpeechRetry() {\n        speechRetryTask?.let { ui.removeCallbacks(it) }\n        speechRetryTask = null\n    }\n\n    private fun scheduleSpeechRetry() {\n        if (!live || busy || livePaused) return\n        cancelSpeechRetry()\n        speechRetryCount = (speechRetryCount + 1).coerceAtMost(6)\n        val delayMs = minOf(8000L, 500L * (1 shl (speechRetryCount - 1)))\n        val task = Runnable {\n            speechRetryTask = null\n            if (live && !busy && !livePaused) listen()\n        }\n        speechRetryTask = task\n        ui.postDelayed(task, delayMs)\n    }",
    "single cancellable retry"
)

main = once(
    main,
    "        if (live) {\n            live = false\n            liveBtn?.text = \"📞 লাইভ\"\n            sr?.cancel()\n            stopSpeak()\n            return\n        }",
    "        if (live) {\n            live = false\n            liveBtn?.text = \"📞 লাইভ\"\n            cancelSpeechRetry()\n            sr?.cancel()\n            stopSpeak()\n            return\n        }",
    "stop Live Voice retry cancellation"
)

main = once(
    main,
    "    private fun listen() {\n        if (!live || busy || livePaused) return\n        setLiveOrbMode(\"listening\")",
    "    private fun listen() {\n        if (!live || busy || livePaused) return\n        cancelSpeechRetry()\n        setLiveOrbMode(\"listening\")",
    "retry cancellation before listen"
)

main = once(
    main,
    "        if (!SpeechRecognizer.isRecognitionAvailable(this)) { toast(\"এই ফোনে ভয়েস ইনপুট নেই, লিখে বলো\"); return }\n        sr?.destroy(); sr = SpeechRecognizer.createSpeechRecognizer(this)\n        sr!!.setRecognitionListener(object : RecognitionListener {",
    "        if (!SpeechRecognizer.isRecognitionAvailable(this)) {\n            live = false\n            liveBtn?.text = \"📞 লাইভ\"\n            toast(\"এই ফোনে ভয়েস ইনপুট সেবা পাওয়া যাচ্ছে না। Google Speech Services পরীক্ষা করো বা লিখে বলো।\")\n            return\n        }\n        try {\n            sr?.cancel()\n            sr?.destroy()\n            sr = SpeechRecognizer.createSpeechRecognizer(this)\n        } catch (e: Exception) {\n            sr = null\n            toast(\"ভয়েস ইনপুট প্রস্তুত হচ্ছে না; আবার চেষ্টা করছি।\")\n            scheduleSpeechRetry()\n            return\n        }\n        sr!!.setRecognitionListener(object : RecognitionListener {",
    "recognizer creation recovery"
)

main = once(
    main,
    "        sr!!.startListening(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)\n            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)\n            .putExtra(RecognizerIntent.EXTRA_LANGUAGE, \"bn-BD\")\n            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, \"bn-BD\")\n            .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5)\n            .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true))",
    "        try {\n            sr!!.startListening(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)\n                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)\n                .putExtra(RecognizerIntent.EXTRA_LANGUAGE, \"bn-BD\")\n                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, \"bn-BD\")\n                .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5)\n                .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)\n                .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 1100L)\n                .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 650L))\n        } catch (e: Exception) {\n            try { sr?.destroy() } catch (_: Exception) {}\n            sr = null\n            toast(\"মাইক্রোফোন সেশন শুরু হয়নি; আবার চেষ্টা করছি।\")\n            scheduleSpeechRetry()\n        }",
    "safe recognition start and Bengali silence tuning"
)

main = once(
    main,
    "        live = false; renderLiveAvatar(false); stopSpeak(); sr?.destroy(); tts.shutdown()",
    "        live = false; cancelSpeechRetry(); renderLiveAvatar(false); stopSpeak(); sr?.cancel(); sr?.destroy(); sr = null; tts.shutdown()",
    "Activity destruction cleanup"
)

if gradle.count("versionCode = 114") != 1 or gradle.count('versionName = "103.0-Long-Term-Memory-Personality"') != 1:
    raise SystemExit("Build104 version anchor mismatch; refusing unsafe version update")
gradle = gradle.replace("versionCode = 114", "versionCode = 115", 1)
gradle = gradle.replace('versionName = "103.0-Long-Term-Memory-Personality"',
                        'versionName = "104.0-Voice-Reliability-Upgrade"', 1)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build104 resilient Bengali Live Voice recognition patch applied.")
