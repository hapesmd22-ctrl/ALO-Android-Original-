#!/usr/bin/env python3
"""Build 21 Accessibility action reliability hardening. Exact-match edits only."""
from pathlib import Path

p = Path("app/src/main/java/com/alo/app/AloV6.kt")
if not p.is_file():
    raise SystemExit(f"Build 21: active source missing: {p}")
s = p.read_text(encoding="utf-8")

def patch(old: str, new: str, label: str) -> None:
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {n}; refusing unsafe patch")
    s = s.replace(old, new, 1)

patch(
'''        private fun activeRoot(service: AloAccess): AccessibilityNodeInfo? {
            return try {
                service.rootInActiveWindow
                    ?: service.windows.firstOrNull { it.isFocused }?.root
                    ?: service.windows.firstOrNull { it.isActive }?.root
            } catch (_: Exception) { null }
        }
''',
'''        private fun activeRoot(service: AloAccess): AccessibilityNodeInfo? {
            return try {
                service.rootInActiveWindow
                    ?: service.windows.firstOrNull { it.isFocused }?.root
                    ?: service.windows.firstOrNull { it.isActive }?.root
            } catch (_: Exception) { null }
        }

        // Retry briefly during app/window transitions; never wait indefinitely.
        private fun actionRoot(service: AloAccess, attempts: Int = 3): AccessibilityNodeInfo? {
            var last: AccessibilityNodeInfo? = null
            repeat(attempts.coerceIn(1, 4)) { index ->
                val candidate = activeRoot(service)
                if (candidate != null && candidate.isVisibleToUser) return candidate
                last = candidate
                if (index < attempts - 1) SystemClock.sleep(90L)
            }
            return last
        }
''',
    "bounded active-window recovery")

patch(
'''        private fun walk(n: AccessibilityNodeInfo?, f: (AccessibilityNodeInfo) -> Boolean): Boolean {
            if (n == null) return false
            if (f(n)) return true
            for (i in 0 until n.childCount) if (walk(n.getChild(i), f)) return true
            return false
        }
        fun tap(x: Float, y: Float): Boolean {
''',
'''        private fun walk(n: AccessibilityNodeInfo?, f: (AccessibilityNodeInfo) -> Boolean): Boolean {
            if (n == null) return false
            if (f(n)) return true
            for (i in 0 until n.childCount) if (walk(n.getChild(i), f)) return true
            return false
        }

        // A true dispatchGesture() return only means accepted. Confirm completion
        // on a dedicated callback looper to avoid blocking the main-thread callback.
        private fun dispatchGestureAndWait(service: AloAccess, path: android.graphics.Path, durationMs: Long): Boolean {
            val callbackThread = HandlerThread("ALO-Gesture-Verify").apply { start() }
            val finished = CountDownLatch(1)
            val completed = AtomicBoolean(false)
            return try {
                val gesture = android.accessibilityservice.GestureDescription.Builder()
                    .addStroke(android.accessibilityservice.GestureDescription.StrokeDescription(path, 0, durationMs.coerceIn(50L, 1000L))).build()
                val accepted = service.dispatchGesture(gesture,
                    object : AccessibilityService.GestureResultCallback() {
                        override fun onCompleted(gestureDescription: android.accessibilityservice.GestureDescription) {
                            completed.set(true); finished.countDown()
                        }
                        override fun onCancelled(gestureDescription: android.accessibilityservice.GestureDescription) {
                            finished.countDown()
                        }
                    }, Handler(callbackThread.looper))
                accepted && finished.await(2500L, TimeUnit.MILLISECONDS) && completed.get()
            } catch (_: Exception) { false }
            finally { callbackThread.quitSafely() }
        }

        fun tap(x: Float, y: Float): Boolean {
''',
    "gesture completion verifier")

patch(
'''            val path = android.graphics.Path().apply { moveTo(x, y) }
            val gesture = android.accessibilityservice.GestureDescription.Builder()
                .addStroke(android.accessibilityservice.GestureDescription.StrokeDescription(path, 0, 90)).build()
            return service.dispatchGesture(gesture, null, null)
''',
'''            val path = android.graphics.Path().apply { moveTo(x, y) }
            return dispatchGestureAndWait(service, path, 90L)
''', "verified coordinate tap")

patch(
'''            val root = activeRoot(service) ?: return false
            val labels = listOf("send", "send message", "পাঠান", "পাঠিয়ে দিন", "প্রেরণ", "মেসেজ পাঠান")
''',
'''            val root = actionRoot(service) ?: return false
            val labels = listOf("send", "send message", "পাঠান", "পাঠিয়ে দিন", "প্রেরণ", "মেসেজ পাঠান")
''', "Send control root recovery")

patch(
'''                    clicked = service.dispatchGesture(
                        android.accessibilityservice.GestureDescription.Builder()
                            .addStroke(android.accessibilityservice.GestureDescription.StrokeDescription(path, 0, 90)).build(),
                        null, null)
''',
'''                    clicked = dispatchGestureAndWait(service, path, 90L)
''', "verified Send fallback gesture")

patch(
'''            val root = activeRoot(service) ?: return null
            var value: String? = null
''',
'''            val root = actionRoot(service) ?: return null
            var value: String? = null
''', "composer root recovery")

patch(
'''            val root = activeRoot(service)
                ?: return "বর্তমান স্ক্রিনের তথ্য পাওয়া যাচ্ছে না। অন্য অ্যাপের স্ক্রিনে ফিরে আবার চেষ্টা করো।"
''',
'''            val root = actionRoot(service)
                ?: return "বর্তমান স্ক্রিনের তথ্য পাওয়া যাচ্ছে না। অন্য অ্যাপের স্ক্রিনে ফিরে আবার চেষ্টা করো।"
''', "screen dump root recovery")

patch(
'''            val root = activeRoot(service) ?: return false
            var tapped = false
''',
'''            val root = actionRoot(service) ?: return false
            var tapped = false
''', "click root recovery")

patch(
'''                    tapped = service.dispatchGesture(gesture, null, null)
''',
'''                    tapped = dispatchGestureAndWait(service, path, 80L)
''', "verified click fallback gesture")

patch(
'''            var root=activeRoot(service) ?: return false
''',
'''            var root=actionRoot(service) ?: return false
''', "type root recovery")

patch(
'''                Thread.sleep(250L);root=activeRoot(service) ?: root;node=editable(root) ?: node}
''',
'''                Thread.sleep(250L);root=actionRoot(service) ?: root;node=editable(root) ?: node}
''', "type focus transition recovery")

patch(
'''            val checkRoot=activeRoot(service) ?: return false
''',
'''            val checkRoot=actionRoot(service) ?: return false
''', "type post-action verification root recovery")

patch(
'''            val root=activeRoot(service) ?: return false
            val d=direction.trim().lowercase(Locale.ROOT)
''',
'''            val root=actionRoot(service) ?: return false
            val d=direction.trim().lowercase(Locale.ROOT)
''', "scroll root recovery")

patch(
'''            return try{service.dispatchGesture(android.accessibilityservice.GestureDescription.Builder()
                .addStroke(android.accessibilityservice.GestureDescription.StrokeDescription(path,0,420)).build(),null,null)}catch(_:Exception){false}
''',
'''            return dispatchGestureAndWait(service, path, 420L)
''', "verified scroll gesture")

patch(
'''                            if (AloAccess.inst != null) thread {
                                var tapped = false
                                for (i in 1..14) { Thread.sleep(700); if (AloAccess.click("Send", true) || AloAccess.click("পাঠান", true)) { tapped = true; break } }
                                agentSay(if (tapped) "⚠️ WhatsApp Send বাটনে চাপ দেওয়া হয়েছে; বার্তা পৌঁছেছে কি না নিশ্চিত করতে পারছি না।"
                                    else "❌ WhatsApp Send বাটন পাওয়া যায়নি; বার্তা পাঠানো নিশ্চিত নয়।")
                            }
''',
'''                            if (AloAccess.inst != null) thread {
                                // The user approved this send action. Tap once only; a lagging UI
                                // must not cause repeated Send taps and duplicate messages.
                                Thread.sleep(700L)
                                val tapped = AloAccess.click("Send", true) || AloAccess.click("পাঠান", true)
                                agentSay(if (tapped) "⚠️ WhatsApp Send বাটনে একবার চাপ দেওয়া হয়েছে; বার্তা পৌঁছেছে কি না নিশ্চিত করতে পারছি না।"
                                    else "❌ WhatsApp Send বাটন পাওয়া যায়নি; বার্তা পাঠানো নিশ্চিত নয়।")
                            }
''',
    "single-attempt WhatsApp Send protection")

p.write_text(s, encoding="utf-8")
print("ALO Build 21 Accessibility reliability patch applied")
