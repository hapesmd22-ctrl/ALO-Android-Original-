from pathlib import Path
import re
ROOT=Path.cwd()
if (ROOT/'app/src/main/java/com/alo/app/AloV6.kt').exists():
    SRC=ROOT/'app/src/main/java/com/alo/app/AloV6.kt'
    GRADLE=ROOT/'app/build.gradle.kts'
else:
    SRC=ROOT/'src/main/java/com/alo/app/AloV6.kt'
    GRADLE=ROOT/'build.gradle.kts'
s=SRC.read_text(); g=GRADLE.read_text()
def once(t,a,b,label):
    n=t.count(a)
    if n!=1: raise SystemExit(f'{label}: expected 1, found {n}')
    return t.replace(a,b,1)
g=once(g,'versionCode = 64','versionCode = 65','versionCode')
g=once(g,'versionName = "53.0-Natural-Bengali-Female-Voice"','versionName = "54.0-Premium-Live-Companion"','versionName')
s=once(s,'    private var lastMajorWindowPromptAt = 0L\n','''    @Volatile private var lastConversationActivityAt = 0L
    @Volatile private var idleNudgeSent = false
    @Volatile private var assistantAudioActive = false
    private var idleCheckTask: Runnable? = null
''','idle fields')
s=once(s,'        readyAnnouncementSent = false\n        modelDiscoveryAttempted = false\n','''        readyAnnouncementSent = false
        lastConversationActivityAt = 0L
        idleNudgeSent = false
        assistantAudioActive = false
        idleCheckTask?.let { h.removeCallbacks(it) }; idleCheckTask = null
        modelDiscoveryAttempted = false
''','start reset')
s=once(s,'                ready = true\n                reconnectAttempts = 0\n','                ready = true\n                resetLiveIdleTimer()\n                reconnectAttempts = 0\n','start idle timer')
start=s.index('    private fun liveWelcomePrompt(p: SharedPreferences): String {')
end=s.index('    private fun handle(t: String, key: String, p: SharedPreferences, gen: Int) {',start)
new='''    /** One gentle check-in after 60 seconds of user inactivity; never nags repeatedly. */
    private fun resetLiveIdleTimer() {
        h.post {
            if (!run || !ready || inMandatoryBreak) return@post
            lastConversationActivityAt = System.currentTimeMillis()
            idleNudgeSent = false
            idleCheckTask?.let { h.removeCallbacks(it) }
            val task = Runnable {
                if (!run || !ready || inMandatoryBreak || idleNudgeSent) return@Runnable
                val elapsed = System.currentTimeMillis() - lastConversationActivityAt
                if (elapsed < 60_000L) {
                    idleCheckTask?.let { h.postDelayed(it, 60_000L - elapsed) }
                    return@Runnable
                }
                if (assistantAudioActive) {
                    idleCheckTask?.let { h.postDelayed(it, 5_000L) }
                    return@Runnable
                }
                idleNudgeSent = true
                val sent = sendProactivePrompt("ব্যবহারকারী প্রায় এক মিনিট ধরে কোনো সাড়া দেননি। খুব স্বাভাবিক, সংক্ষিপ্ত ও ভদ্র বাংলাদেশি বাংলায় একবার খোঁজ নাও—যেমন, ‘সব ঠিক আছে তো? আমি শুনছি—যখন দরকার, বলো।’ কোনো চাপ দেবে না, জরুরি কিছু অনুমান করবে না এবং একই নীরবতার জন্য আরেকবার জিজ্ঞেস করবে না।")
                if (!sent) {
                    idleNudgeSent = false
                    idleCheckTask?.let { h.postDelayed(it, 5_000L) }
                }
            }
            idleCheckTask = task
            h.postDelayed(task, 60_000L)
        }
    }

    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val nameLine = if (displayName.isNotBlank()) "এরপর তাকে নাম ধরে স্বাভাবিকভাবে সম্বোধন করো: $displayName।" else "ব্যবহারকারীর নাম সংরক্ষিত নেই, তাই কোনো নাম অনুমান বা বানিয়ে বলবে না।"
        val permissionLine = "কোনো নির্দিষ্ট কাজের জন্য অতিরিক্ত অনুমতি দরকার হলে কাজটি করার আগে কোন অনুমতি, কেন দরকার এবং কোথায় দিতে হবে তা সংক্ষেপে জানাবে; ব্যবহারকারীর স্পষ্ট সম্মতি ছাড়া কোনো অনুমতি চালু বা সেটিংস পরিবর্তন করবে না। অপ্রয়োজনীয় সব অনুমতির তালিকা অভ্যর্থনায় দেবে না।"
        return "Live Voice এখন সংযুক্ত এবং মাইক্রোফোন প্রস্তুত। ব্যবহারকারী এখনো কথা বলেনি। এখনই একবার পরিমিত, পেশাদার, প্রিমিয়াম ও আন্তরিক বাংলাদেশি বাংলায় অভ্যর্থনা জানাও। প্রথম বাক্য হবে ‘আসসালামু আলাইকুম! ALO-তে আপনাকে স্বাগতম।’ এরপর বলো ‘আমি আলো, তোমার AI সহকারী।’ $nameLine তারপর সংক্ষেপে বলো যে কথা বলা, তথ্য খোঁজা এবং ব্যবহারকারীর অনুমোদিত ফোনের কাজে সাহায্য করবে। $permissionLine স্ক্রিন শেয়ার চালু হলে আলাদা করে নিশ্চিত করবে যে স্ক্রিন শেয়ার চালু হয়েছে। স্ক্রিনের প্রতিটি পরিবর্তন, অ্যাপ বদল বা উইন্ডো ট্রানজিশন নিজে থেকে ঘোষণা করবে না; ব্যবহারকারী নির্দিষ্ট কাজ চাইলে শুধু সেই কাজের জন্য প্রাসঙ্গিক স্ক্রিন তথ্য ব্যবহার করবে। অভ্যর্থনা একবারই বলবে, পুনরাবৃত্তি করবে না; তারপর ব্যবহারকারীর কথা শোনার জন্য অপেক্ষা করবে।"
    }

'''
s=s[:start]+new+s[end:]
pattern=r'            val currentWindowSeq = AloAccess\.windowChangeSeq\n.*?(?=            if \(frameSent && isScreenTaskActive\(frameAt\)\))'
s,n=re.subn(pattern,'',s,count=1,flags=re.S)
if n!=1: raise SystemExit(f'window transition block: expected 1, found {n}')
s=once(s,
'''                if (sendProactivePrompt("ব্যবহারকারী এইমাত্র Android-এর সম্মতি দিয়ে Live Screen Share চালু করেছেন। সংক্ষেপে বাংলায় জানাও: ‘স্ক্রিন শেয়ার চালু হয়েছে—এখন আমি তোমার দৃশ্যমান স্ক্রিন দেখতে পাচ্ছি।’ এরপর শুধু গুরুত্বপূর্ণ অ্যাপ/উইন্ডো পরিবর্তন বা কাজের প্রয়োজনীয় ধাপেই কথা বলবে; সাধারণ স্ক্রল বা অ্যানিমেশন বর্ণনা করবে না।")) {
''',
'''                if (sendProactivePrompt("ব্যবহারকারী Android-এর সম্মতি দিয়ে Live Screen Share চালু করেছেন। সংক্ষেপে ও পরিষ্কারভাবে জানাও: ‘স্ক্রিন শেয়ার চালু হয়েছে—এখন তুমি চাইলে স্ক্রিনের কোনো কাজ করতে আমাকে বলতে পারো।’ এরপর স্ক্রিনের প্রতিটি পরিবর্তন, অ্যাপ বদল বা উইন্ডো ট্রানজিশন নিজে থেকে ঘোষণা করবে না; ব্যবহারকারী নির্দিষ্ট কাজ চাইলে শুধু কাজটির প্রয়োজনীয় স্ক্রিন তথ্য ব্যবহার করবে।")) {
''','screen share prompt')
s=s.replace('    private var lastHandledWindowChangeSeq = 0\n','')
s=s.replace('        lastHandledWindowChangeSeq = AloAccess.windowChangeSeq\n','')
s=s.replace('            lastHandledWindowChangeSeq = AloAccess.windowChangeSeq\n','')
s=s.replace('        lastMajorWindowPromptAt = 0L\n','')
s=s.replace('            lastMajorWindowPromptAt = 0L\n','')
s=once(s,
'''            if (sc.optBoolean("interrupted")) {
                onBubbleState?.invoke("user")
''',
'''            if (sc.optBoolean("interrupted")) {
                resetLiveIdleTimer()
                assistantAudioActive = false
                onBubbleState?.invoke("user")
''','interruption reset')
s=once(s,
'''            sc.optJSONObject("inputTranscription")?.optString("text")?.let {
                if (it.isNotBlank()) onBubbleState?.invoke("user")
                userBuf.append(it)
            }
''',
'''            sc.optJSONObject("inputTranscription")?.optString("text")?.let {
                if (it.isNotBlank()) {
                    resetLiveIdleTimer()
                    onBubbleState?.invoke("user")
                }
                userBuf.append(it)
            }
''','transcription reset')
s=once(s,
'''                if (u.isNotEmpty() || m.isNotEmpty()) synchronized(recentLiveTurns) {
''',
'''                if (u.isNotEmpty() || (m.isNotEmpty() && !idleNudgeSent)) resetLiveIdleTimer()
                if (u.isNotEmpty() || m.isNotEmpty()) synchronized(recentLiveTurns) {
''','turn complete reset')
s=once(s,
'''    private fun play(b: ByteArray) {
        if (b.isEmpty() || !run) return
        h.post { if (run) onBubbleState?.invoke("speaking") }
''',
'''    private fun play(b: ByteArray) {
        if (b.isEmpty() || !run) return
        assistantAudioActive = true
        h.post { if (run) onBubbleState?.invoke("speaking") }
''','assistant audio active')
s=once(s,
'''                if (m.isNotEmpty()) {
                    // Keep the playback writer free: wait for queued PCM writes to finish on
''',
'''                if (m.isNotEmpty() || assistantAudioActive) {
                    // Keep the playback writer free: wait for queued PCM writes to finish on
''','audio-only completion drain')
s=once(s,
'''                                if (run && completedGeneration == pgen) h.post { onBubbleState?.invoke("idle") }
''',
'''                                if (run && completedGeneration == pgen) h.post {
                                    assistantAudioActive = false
                                    onBubbleState?.invoke("idle")
                                }
''','assistant audio drained')
s=s.replace('''        livePlaybackStarted = false
        livePrebufferBytes = 0
        ready = false
''','''        livePlaybackStarted = false
        livePrebufferBytes = 0
        assistantAudioActive = false
        ready = false
''')
s=once(s,
'''        run = false; ready = false; audioStarted = false; inMandatoryBreak = false
''',
'''        run = false; ready = false; audioStarted = false; inMandatoryBreak = false
        assistantAudioActive = false
        idleCheckTask?.let { h.removeCallbacks(it) }; idleCheckTask = null
        lastConversationActivityAt = 0L
        idleNudgeSent = false
''','stop reset')
SRC.write_text(s); GRADLE.write_text(g)
print('Build54 patch applied')
