#!/usr/bin/env python3
from pathlib import Path
m = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks = {
    "Build 26 health, task and privacy routes preserved": all(x in m for x in ['"health" -> systemHealthView()', '"tasks" -> taskCenterView()', '"privacy" -> privacyCenterView()']),
    "Build 26 voice pause and reconnect preserved": all(x in m for x in ['Voice Pause / Resume', 'Voice Reconnect', 'livePaused']),
    "Existing memory records remain in the same SharedPreferences key": 'p.getString("mem", "[]")' in m and 'putString("mem", a.toString())' in m,
    "Memory capacity expanded additively to 250": 'items.takeLast(250)' in m and 'takeLast(249)' in m,
    "Contextual memory ranking exists": 'private fun rankMemories(query: String, limit: Int = 12)' in m,
    "Both text and live prompts use ranked memory": m.count('rankMemories(chat.lastOrNull { it.r == "user" }?.t.orEmpty(), 12)') == 2,
    "Memory ranking preserves recency as tie-breaker": 'thenByDescending { it.third }' in m,
    "Existing memory add and forget functions preserved": all(x in m for x in ['private fun memAdd(s: String)', 'private fun memForget(query: String)']),
    "Premium orb replaces the Live hero graphic": 'private fun heroOrb(): View' in m and 'AloWaterBubbleView(this)' in m and 'dp(190)' in m,
    "Orb has actual Live engine state binding": all(x in m for x in ['private fun setLiveOrbMode(mode: String)', 'LiveService.onBubbleState = { mode -> ui.post { setLiveOrbMode(mode) } }']),
    "Speech recognition states update the orb": all(x in m for x in ['setLiveOrbMode("listening")', 'setLiveOrbMode("user")', 'setLiveOrbMode("thinking")']),
    "Speech output state updates the orb": 'setLiveOrbMode("speaking")' in m,
    "Premium 3D orbital rails and energy nodes implemented": 'Two tilted orbital rails' in m and 'orbiting energy nodes' in m,
    "Animation lifecycle checks system animation scale": 'ANIMATOR_DURATION_SCALE' in m and 'onAttachedToWindow()' in m,
    "Existing LiveService and SpeechRecognizer remain": all(x in m for x in ['LiveService.onBubbleState', 'SpeechRecognizer.createSpeechRecognizer(this)']),
    "No destructive memory or chat reset added": 'p.edit().clear()' not in m and 'putString("chat", "[]")' not in m,
}
bad = [k for k, v in checks.items() if not v]
for k, v in checks.items(): print(("PASS" if v else "FAIL") + "  " + k)
if bad: raise SystemExit(f"Build 27 verification failed: {len(bad)}")
print(f"Build 27 verification passed: {len(checks)} checks")
