#!/usr/bin/env python3
"""Static regression gates for Build 21 Accessibility action reliability."""
from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloV6.kt")
if not p.is_file():
    raise SystemExit(f"Missing active source: {p}")
s = p.read_text(encoding="utf-8")
checks = {
    "bounded active-root retry": "private fun actionRoot(service: AloAccess, attempts: Int = 3)",
    "bounded retry count": "repeat(attempts.coerceIn(1, 4))",
    "gesture completion callback": "override fun onCompleted(gestureDescription:",
    "gesture cancellation callback": "override fun onCancelled(gestureDescription:",
    "gesture callback timeout": "finished.await(2500L, TimeUnit.MILLISECONDS)",
    "dedicated callback looper": "Handler(callbackThread.looper)",
    "verified tap": "return dispatchGestureAndWait(service, path, 90L)",
    "verified Send fallback": "clicked = dispatchGestureAndWait(service, path, 90L)",
    "verified click fallback": "tapped = dispatchGestureAndWait(service, path, 80L)",
    "verified scroll": "return dispatchGestureAndWait(service, path, 420L)",
    "screen-read root retry": "val root = actionRoot(service)",
    "typing root retry": "var root=actionRoot(service)",
    "post-type verification root retry": "val checkRoot=actionRoot(service) ?: return false",
    "explicit Send confirmation retained": 'confirmBlocking("তুমি যে মেসেজটি লিখিয়েছ, সেটি এখন পাঠাব?")',
    "duplicate Send protection retained": "duplicate এড়াতে আর চাপা হবে না",
    "WhatsApp Send is attempted once": 'val tapped = AloAccess.click("Send", true) || AloAccess.click("পাঠান", true)',
}
for label, needle in checks.items():
    if needle not in s:
        raise SystemExit(f"Build 21 verification failed: {label}")
if "service.dispatchGesture(gesture, null, null)" in s:
    raise SystemExit("Build 21 verification failed: unverified gesture dispatch remains")
if "for (i in 1..14)" in s:
    raise SystemExit("Build 21 verification failed: repeated WhatsApp Send loop remains")
print("ALO Build 21 Accessibility reliability regression checks passed")
