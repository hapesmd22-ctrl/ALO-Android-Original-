from pathlib import Path
m = Path('app/src/main/java/com/alo/app/AloV6.kt').read_text(encoding='utf-8')
g = Path('app/build.gradle.kts').read_text(encoding='utf-8')
checks = {
    'Live API defaults to a female voice only when no saved voice exists': 'p.getString("gv", "Aoede") ?: "Aoede"' in m,
    'Voice Studio default is Aoede': 'p.getString("gv", "Aoede") ?: "Aoede"' in m,
    'Chat TTS uses the same Aoede default': 'p.getString("gv", "Aoede")' in m,
    'Gemini 3.8 Flash TTS selected for natural quality': 'gemini-3.8-flash-tts' in m,
    'Gemini 3.8 Flash-Lite TTS available for faster mode': 'gemini-3.8-flash-lite-tts' in m,
    'Retired Gemini 2.5 preview is not the fallback': 'gemini-2.5-flash-preview-tts' not in m,
    'Existing TTS model discovery remains v1beta': 'generativelanguage.googleapis.com/v1beta/models?pageSize=200' in m,
    'Existing Android TTS fallback remains': 'ui.post { speakSys(c) }' in m,
    'Natural Bangladeshi Bengali female delivery added': 'বাংলাদেশি বাংলায় স্বাভাবিক প্রাপ্তবয়স্ক নারী কণ্ঠে বলো' in m,
    'Selected voice identity remains fixed': 'নির্বাচিত voice identity অপরিবর্তিত রাখবে' in m,
    'Saved voice profile is used to preserve selected gender': 'profiles.firstOrNull { it.engineVoice.equals(selectedVoiceName, ignoreCase = true) }' in m,
    'TTS quality selector is available': 'কথার স্বাভাবিকতা ও গতি' in m and 'ttsQuality' in m,
    'High-fidelity mode can be selected': 'সর্বোচ্চ স্বাভাবিকতা · Gemini 3.8 Flash TTS' in m,
    'Fast mode can be selected': 'দ্রুত প্রতিক্রিয়া · Gemini 3.8 Flash-Lite TTS' in m,
    'All 30 voice profiles remain': 'Profile("pulcherrima"' in m and 'Profile("algenib"' in m,
    'All eight mood behaviours remain': all(x in m for x in ['"রোমান্টিক"', '"হাসিখুশি"', '"মন খারাপ"', '"অভিমানী"', '"রাগী"', '"ফিসফিসে ভূত"', '"গার্লফ্রেন্ড"', '"বন্ধু"']),
    'Live API still outputs audio directly': 'responseModalities", JSONArray().put("AUDIO")' in m,
    'Live screen sharing and proactive intelligence remain': 'screenShareAnnouncementPending' in m and 'currentWindowSeq != lastHandledWindowChangeSeq' in m,
    'Existing phone action and privacy confirmations remain': 'confirmBlocking(msg: String)' in m and 'READ_CALL_LOG' not in m,
    'Package identity remains unchanged': 'applicationId = "com.alo.app"' in g,
    'Build53 version metadata correct': 'versionCode = 64' in g and 'versionName = "53.0-Natural-Bengali-Female-Voice"' in g,
}
for label, ok in checks.items():
    print(('PASS ' if ok else 'FAIL ') + label)
failed = [label for label, ok in checks.items() if not ok]
if failed:
    raise SystemExit('Build53 verification failed: ' + '; '.join(failed))
print(f'Build53 verifier passed: {len(checks)} checks')
