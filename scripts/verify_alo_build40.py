#!/usr/bin/env python3
from pathlib import Path

root = Path("app/src/main/java/com/alo/app")
main = (root / "AloV6.kt").read_text(encoding="utf-8")
core = (root / "AloIntelligenceCore.kt").read_text(encoding="utf-8")
memory = (root / "AloHybridMemory.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")
patch = Path("scripts/apply_alo_build40_patch.py").read_text(encoding="utf-8")
checks = {
    "Bangla digit and whitespace normalization is present": "banglaDigits" in core and "fun normalize" in core,
    "Multi-step instruction splitter is present": "fun splitSteps" in core and "তারপর" in core,
    "Voice candidates are ranked and low confidence is gated": "AloVoiceCandidateSelector.select" in main and "selection.requiresConfirmation" in main and "score < 0.48f" in core,
    "High-impact voice commands require stronger confidence": "riskyUncertain" in core and "score < 0.78f" in core and "score == null" in core,
    "Bangla speech recognition requests multiple hypotheses": "EXTRA_MAX_RESULTS, 5" in main and 'EXTRA_LANGUAGE, "bn-BD"' in main,
    "Navigation aliases are resolved without unsafe Home fallback": "AloNavigationResolver.resolve(t)" in main and "resolvedDestination == null" in main,
    "Unknown screen names do not silently route elsewhere": "এই স্ক্রিনটি শনাক্ত করতে পারিনি" in main,
    "Memory uses Android Keystore AES-GCM": "AndroidKeyStore" in memory and "AES/GCM/NoPadding" in memory,
    "Legacy memory is retained until encrypted write succeeds": 'if (saved) legacy.edit().remove("mem").commit()' in memory and "writeMem(emptyList())" in main,
    "Conversation continuity is bounded and compact": "takeLast(6)" in core and "পুরোনো বাক্য হুবহু পুনরাবৃত্তি করবে না" in core,
    "Chat and Live Voice receive explicit instruction reliability policy": "AloInstructionPolicy.CHAT" in main and "AloInstructionPolicy.LIVE" in main,
    "Multi-step actions are required to execute sequentially": "private val toolQueue = Executors.newSingleThreadExecutor()" in main and "toolQueue.execute" in main,
    "Tool execution is no longer launched in parallel threads": 'thread { tool(f.getString("id")' not in main,
    "Tool result is not described as completion proof": "tool dispatch" in core and "observable evidence" in core,
    "Original package identity is preserved": 'applicationId = "com.alo.app"' in gradle,
    "Build 40 version metadata is correct": "versionCode = 51" in gradle and 'versionName = "40.0-Personal-Intelligence-Reliability"' in gradle,
    "Build 40 patch introduces no destructive chat or preference reset": 'p.edit().clear()' not in patch and 'chat.clear()' not in patch and 'p.edit().putString("mem", "[]").apply()' not in main,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Build 40 verification failed: " + ", ".join(failed))
print(f"Build 40 verification passed: {len(checks)} checks")
# Re-run Build 40 after workflow registration.
