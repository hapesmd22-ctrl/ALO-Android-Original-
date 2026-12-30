from pathlib import Path

src = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle = Path("app/build.gradle.kts")
s = src.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build69 {label}: expected one anchor, found {n}")
    return text.replace(old, new, 1)

# Build69 is based on Build67 and replays Build68 before applying this patch.
g = once(g, "versionCode = 79", "versionCode = 80", "versionCode")
g = once(g, 'versionName = "68.0-Natural-Avatar-Articulation"',
         'versionName = "69.0-User-Directed-Live-Builder"', "versionName")

# The Live model may still inspect every shared frame, but it must never narrate
# passively. It answers when the user speaks/asks, and uses the visual context then.
policy = (
    "USER-INITIATED SPEECH ONLY (STRICT): Speak only as a direct response to "
    "the user's explicit voice/text request. Never start a greeting, status update, "
    "screen description, app/window announcement, progress narration, reminder, "
    "or follow-up question on your own. Live Screen Share frames are silent visual "
    "context only. Keep listening silently until the user asks something. When asked "
    "about the screen, inspect the latest visible frame and answer only the exact "
    "question in concise Bangla; do not add unrelated observations, assumptions, "
    "offers, or explanations. During a user-requested task, perform the requested "
    "work silently and give only the concise final result when the user asks or "
    "when a response is required to complete the conversation. Never speak merely "
    "because a frame, app, window, or screen changes.\\n\\n"
)
marker = "SCREEN SPEECH GATE (STRICT):"
if s.count(marker) != 1:
    raise SystemExit(f"Build69 speech policy anchor mismatch: {s.count(marker)}")
s = s.replace(marker, policy + marker, 1)

# Suppress the automatic Live greeting on connection.
s = once(s,
'''if (run && ready) sendProactivePrompt(liveWelcomePrompt(p))''',
'''if (run && ready) { /* wait silently for the user's first request */ }''',
"automatic Live greeting")

# Suppress the spoken confirmation when screen sharing starts.
s = once(s, "screenShareAnnouncementPending = true",
         "screenShareAnnouncementPending = false", "screen-share auto announcement state")

# Suppress automatic narration from screen-task frame changes. The live video
# remains available as context when the user asks a question or requests a task.
s = once(s,
'''if ((firstTaskReadReady || stableTaskChangeReady) && frameAt - lastScreenPromptAt >= 8000L) {''',
'''if (false && (firstTaskReadReady || stableTaskChangeReady) && frameAt - lastScreenPromptAt >= 8000L) {''',
"automatic task-frame narration")

# Disable the unsolicited idle check-in; it must not generate speech when the
# user has not asked anything.
s = once(s,
'''val sent = sendProactivePrompt("ব্যবহারকারী প্রায় এক মিনিট ধরে কোনো সাড়া দেননি। খুব স্বাভাবিক, সংক্ষিপ্ত ও ভদ্র বাংলাদেশি বাংলায় একবার খোঁজ নাও—যেমন, ‘সব ঠিক আছে তো? আমি শুনছি—যখন দরকার, বলো।’ কোনো চাপ দেবে না, জরুরি কিছু অনুমান করবে না এবং একই নীরবতার জন্য আরেকবার জিজ্ঞেস করবে না।")''',
'''val sent = false // user-initiated speech only; no idle check-in''',
"automatic idle nudge")

src.write_text(s, encoding="utf-8")
gradle.write_text(g, encoding="utf-8")
print("Build69 user-initiated speech gate applied; passive screen narration disabled")

# Build69 CI trigger after workflow registration.
