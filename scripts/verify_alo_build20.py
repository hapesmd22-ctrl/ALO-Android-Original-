#!/usr/bin/env python3
"""Static regression gates for ALO Build 20 Premium Experience."""
from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloV6.kt")
if not p.is_file():
    raise SystemExit(f"Missing active ALO source: {p}")
s = p.read_text(encoding="utf-8")
checks = {
    "premium home identity": "ALO PREMIUM EXPERIENCE",
    "live voice entry point": "আলোর সাথে লাইভ কথা বলুন",
    "live weather section": "লাইভ আবহাওয়া",
    "Open-Meteo current weather": "https://api.open-meteo.com/v1/forecast",
    "Open-Meteo geocoding": "https://geocoding-api.open-meteo.com/v1/search",
    "live news section": "সর্বশেষ খবর",
    "Google News RSS source": "https://news.google.com/rss/search",
    "interactive map section": "লাইভ ম্যাপ",
    "Leaflet map engine": "leaflet@1.9.4/dist/leaflet.js",
    "OpenStreetMap tile source": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    "city setting": "হোম ফিডের আবহাওয়া ও ম্যাপের এলাকা",
    "study benefit": "পড়াশোনা ও শেখার সহায়তা",
    "writing and translation benefit": "লেখালেখি ও অনুবাদ",
    "technical support benefit": "প্রযুক্তিগত সমস্যা সমাধান",
    "Android support benefit": "Android ফোনের কাজে সহায়তা",
    "daily planning benefit": "দৈনন্দিন পরিকল্পনা",
    "research benefit": "তথ্য অনুসন্ধান ও বিশ্লেষণ",
    "business benefit": "ব্যবসা ও উৎপাদনশীলতা",
    "safe conversation mood": "বন্ধুসুলভ",
    "legacy companion disabled": "private fun adminCompanionEnabled(): Boolean =" in s and "        false" in s,
    "live voice uses safe mood list": "কথার ধরন বদলাতে [[mood:বন্ধুসুলভ]]",
    "legacy girlfriend direction disabled": 'val girlfriendDirection = ""',
    "legacy relationship settings entry removed": 'row("🔒 Secret Admin Companion"' not in s,
    "legacy companion prompt disabled": 'private fun adminCompanionPrompt(): String = ""' in s,
}
for label, expected in checks.items():
    if isinstance(expected, bool):
        ok = expected
    else:
        ok = expected in s
    if not ok:
        raise SystemExit(f"Build 20 verification failed: {label}")

start = s.index("    private val moods = linkedMapOf(")
end = s.index("\n    private lateinit var tts", start)
moods = s[start:end]
for forbidden in ("রোমান্টিক", "গার্লফ্রেন্ড", "প্রেমিকা"):
    if forbidden in moods:
        raise SystemExit(f"Build 20 verification failed: unsafe mood remains: {forbidden}")

refresh = s.index("private fun refreshHomeData")
if "        thread {" not in s[refresh:refresh + 500]:
    raise SystemExit("Build 20 verification failed: live home data is not off the UI thread")
print("ALO Build 20 premium feed, live data and conversation regression checks passed")
