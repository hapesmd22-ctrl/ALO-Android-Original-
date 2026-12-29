from pathlib import Path
p=Path('app/src/main/java/com/alo/app/AloV6.kt')
s=p.read_text(encoding='utf-8')
def once(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f'Build43 {label} anchor mismatch: {n}')
 s=s.replace(old,new,1)
once('''                    "yt" -> {
                        val before = AloAccess.dump()
                        val appSearch = Intent(Intent.ACTION_SEARCH).setPackage("com.google.android.youtube").putExtra("query", a)
                        val target = if (appSearch.resolveActivity(packageManager) != null) appSearch
                            else Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/results?search_query=" + Uri.encode(a)))
                        val expectedPackage = target.resolveActivity(packageManager)?.packageName
                        startActivity(target.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        verifyTagResult("YouTube অনুসন্ধান পেজ খোলা", before) {
                            it.isNotBlank() && expectedPackage != null && AloAccess.isPackageActive(expectedPackage)
                        }
                    }''','''                    "yt" -> {
                        if (a.isBlank()) agentSay("YouTube-এ কী খুঁজব? সার্চের শব্দ বলো।")
                        else thread {
                            val ok = AloAccess.searchYouTube(this, a)
                            agentSay(if (ok) "YouTube-এ ‘$a’ সার্চ চালানো হয়েছে। ফলাফল স্ক্রিনে যাচাই করে নাও।"
                                else "YouTube সার্চ সম্পন্ন করা যায়নি। Search field বা ফলাফল স্ক্রিন শনাক্ত করা যায়নি; অ্যাপটি খুলে আছে কি না দেখে আবার চেষ্টা করো।")
                        }
                    }''','YouTube native search')
once('''        // Retry briefly during app/window transitions; never wait indefinitely.
        private fun actionRoot(service: AloAccess, attempts: Int = 3): AccessibilityNodeInfo? {
            var last: AccessibilityNodeInfo? = null
            repeat(attempts.coerceIn(1, 4)) { index ->
                val candidate = activeRoot(service)
                if (candidate != null && candidate.isVisibleToUser) return candidate
                last = candidate
                if (index < attempts - 1) SystemClock.sleep(90L)
            }
            return last
        }''','''        private fun visibleRoots(service: AloAccess): List<AccessibilityNodeInfo> {
            return try {
                val roots = service.windows.sortedByDescending { it.isFocused || it.isActive }.mapNotNull { w ->
                    try { w.root?.takeIf { it.isVisibleToUser } } catch (_: Exception) { null }
                }
                (roots + listOfNotNull(activeRoot(service))).distinctBy { it.windowId }
            } catch (_: Exception) { listOfNotNull(activeRoot(service)) }
        }

        private fun actionRoot(service: AloAccess, attempts: Int = 3): AccessibilityNodeInfo? {
            var last: AccessibilityNodeInfo? = null
            repeat(attempts.coerceIn(1, 4)) { index ->
                val candidate = visibleRoots(service).firstOrNull()
                if (candidate != null && candidate.isVisibleToUser) return candidate
                last = candidate
                if (index < attempts - 1) SystemClock.sleep(120L)
            }
            return last
        }''','multi-window root access')
start=s.index('        fun click(t: String, exact: Boolean): Boolean {')
end=s.index('        fun type(t: String): Boolean {', start)
s=s[:start]+'''        fun click(t: String, exact: Boolean): Boolean {
            val service = inst ?: return false
            if (t.isBlank()) return false
            for (root in visibleRoots(service)) {
                var tapped = false
                walk(root) { n ->
                    if (n.isPassword || !n.isVisibleToUser || !n.isEnabled) return@walk false
                    val x1=n.text?.toString()?.trim().orEmpty()
                    val x2=n.contentDescription?.toString()?.trim().orEmpty()
                    val x3=n.viewIdResourceName?.substringAfterLast('/')?.trim().orEmpty()
                    val hit=if(exact) x1.equals(t,true)||x2.equals(t,true)||x3.equals(t,true)
                        else x1.contains(t,true)||x2.contains(t,true)||x3.contains(t,true)
                    if(!hit)return@walk false
                    var parent:AccessibilityNodeInfo?=n
                    while(parent!=null){
                        if(parent.isVisibleToUser&&parent.isEnabled&&parent.isClickable&&parent.performAction(AccessibilityNodeInfo.ACTION_CLICK)){
                            tapped=true;return@walk true
                        }
                        parent=parent.parent
                    }
                    val b=android.graphics.Rect();n.getBoundsInScreen(b)
                    val m=service.resources.displayMetrics
                    if(b.width()>0&&b.height()>0&&b.right>0&&b.bottom>0&&b.left<m.widthPixels&&b.top<m.heightPixels)
                        tapped=tap(b.exactCenterX(),b.exactCenterY())
                    tapped
                }
                if(tapped)return true
            }
            return false
        }
        /** Use the visible YouTube search UI; ACTION_SEARCH is not consistently handled by YouTube releases. */
        fun searchYouTube(context: Context, query: String): Boolean {
            val service=inst?:return false
            val q=query.trim()
            if(q.isEmpty())return false
            return try{
                val launch=context.packageManager.getLaunchIntentForPackage("com.google.android.youtube")?:return false
                launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);context.startActivity(launch)
                val until=SystemClock.uptimeMillis()+9000L
                while(SystemClock.uptimeMillis()<until&&!isPackageActive("com.google.android.youtube"))Thread.sleep(180L)
                if(!isPackageActive("com.google.android.youtube"))return false
                Thread.sleep(700L)
                var opened=click("Search",false)||click("অনুসন্ধান",false)||click("সার্চ",false)
                if(!opened)opened=click("search_edit_text",false)||click("search_bar",false)
                if(!opened)return false
                Thread.sleep(350L)
                if(!type(q)&&(!click("search_edit_text",false)||!type(q)))return false
                Thread.sleep(250L)
                var input:AccessibilityNodeInfo?=actionRoot(service)?.findFocus(AccessibilityNodeInfo.FOCUS_INPUT)
                if(input==null)walk(actionRoot(service)){n->
                    val id=n.viewIdResourceName.orEmpty().lowercase(Locale.ROOT)
                    if(n.isVisibleToUser&&n.isEnabled&&!n.isPassword&&(n.isEditable||id.contains("search"))){input=n;true}else false
                }
                var submitted=if(Build.VERSION.SDK_INT>=30&&input!=null)try{input!!.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id)}catch(_:Exception){false}else false
                if(!submitted)submitted=click("Search",false)||click("সার্চ",false)||click("অনুসন্ধান",false)
                if(!submitted)return false
                val verifyUntil=SystemClock.uptimeMillis()+8000L
                while(SystemClock.uptimeMillis()<verifyUntil){
                    Thread.sleep(300L)
                    if(isPackageActive("com.google.android.youtube")&&dump().contains(q,true))return true
                }
                false
            }catch(_:Exception){false}
        }
''' + s[end:]
start=s.index('        fun type(t: String): Boolean {')
end=s.index('        fun scroll(fwd: Boolean): Boolean', start)
s=s[:start]+'''        fun type(t: String): Boolean {
            val service=inst?:return false
            if(t.isEmpty())return false
            fun bestEditable():AccessibilityNodeInfo?{
                val roots=visibleRoots(service)
                for(root in roots){
                    val focused=try{root.findFocus(AccessibilityNodeInfo.FOCUS_INPUT)}catch(_:Exception){null}
                    if(focused!=null&&focused.isVisibleToUser&&focused.isEnabled&&!focused.isPassword&&
                        (focused.isEditable||focused.className?.toString()?.contains("EditText",true)==true))return focused
                }
                var best:AccessibilityNodeInfo?=null
                var bestScore=Int.MIN_VALUE
                for(root in roots)walk(root){n->
                    if(!n.isVisibleToUser||!n.isEnabled||n.isPassword)return@walk false
                    val cls=n.className?.toString().orEmpty()
                    val desc=n.contentDescription?.toString().orEmpty()
                    val hint=try{n.hintText?.toString().orEmpty()}catch(_:Exception){""}
                    val id=n.viewIdResourceName.orEmpty()
                    val editable=n.isEditable||cls.contains("EditText",true)||cls.contains("TextInput",true)
                    val semantic=desc.contains("message",true)||desc.contains("মেসেজ")||hint.contains("message",true)||
                        id.contains("entry",true)||id.contains("input",true)||id.contains("compose",true)||id.contains("editor",true)||id.contains("search",true)
                    if(!editable&&!semantic)return@walk false
                    val r=android.graphics.Rect();n.getBoundsInScreen(r)
                    if(r.width()<=0||r.height()<=0)return@walk false
                    var score=0
                    if(n.isFocused)score+=100
                    if(n.isAccessibilityFocused)score+=20
                    if(n.isEditable)score+=40
                    if(cls.contains("EditText",true))score+=25
                    if(semantic)score+=15
                    if(id.contains("entry",true)||id.contains("compose",true)||id.contains("search",true))score+=20
                    if(score>bestScore){best=n;bestScore=score}
                    false
                }
                return best
            }
            var node=bestEditable()?:return false
            if(!node.isFocused){
                try{node.performAction(AccessibilityNodeInfo.ACTION_FOCUS)}catch(_:Exception){}
                try{node.performAction(AccessibilityNodeInfo.ACTION_CLICK)}catch(_:Exception){}
                Thread.sleep(220L);node=bestEditable()?:node
            }
            if(!node.isVisibleToUser||!node.isEnabled||node.isPassword)return false
            val args=Bundle().apply{putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,t)}
            var accepted=try{node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT,args)}catch(_:Exception){false}
            if(!accepted)accepted=try{
                val clipboard=service.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                clipboard.setPrimaryClip(ClipData.newPlainText("ALO text",t));node.performAction(AccessibilityNodeInfo.ACTION_FOCUS)
                val len=node.text?.length?:0
                if(len>0)node.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION,Bundle().apply{
                    putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT,0)
                    putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT,len)})
                node.performAction(AccessibilityNodeInfo.ACTION_PASTE)
            }catch(_:Exception){false}
            if(!accepted)return false
            Thread.sleep(450L)
            val verify=bestEditable()?.text?.toString().orEmpty()
            return verify==t||verify.contains(t)
        }
''' + s[end:]
once('''                val tapped = AloAccess.click("Send", true) || AloAccess.click("পাঠান", true) ||
                    AloAccess.click("Send", false) || AloAccess.click("পাঠান", false)''','''                val tapped = AloAccess.click("Send", false) || AloAccess.click("পাঠান", false) ||
                    AloAccess.click("send_button", false) || AloAccess.click("send", false)''','WhatsApp send matching')
once('''                            if (AloAccess.inst != null) thread {
                                // The user approved this send action. Tap once only; a lagging UI
                                // must not cause repeated Send taps and duplicate messages.
                                Thread.sleep(700L)
                                val tapped = AloAccess.click("Send", true) || AloAccess.click("পাঠান", true)
                                agentSay(if (tapped) "⚠️ WhatsApp Send বাটনে একবার চাপ দেওয়া হয়েছে; বার্তা পৌঁছেছে কি না নিশ্চিত করতে পারছি না।"
                                    else "❌ WhatsApp Send বাটন পাওয়া যায়নি; বার্তা পাঠানো নিশ্চিত নয়।")
                            }''','''                            if (AloAccess.inst != null) thread {
                                var active=false
                                for(i in 1..20){Thread.sleep(300L);if(AloAccess.isPackageActive("com.whatsapp")||AloAccess.isPackageActive("com.whatsapp.w4b")){active=true;break}}
                                if(!active){agentSay("WhatsApp চ্যাট সক্রিয় হয়নি; কোনো মেসেজ পাঠানো হয়নি।");return@thread}
                                var prepared=AloAccess.dump().contains(b,true)||AloAccess.composerText()?.contains(b,true)==true
                                if(!prepared)prepared=AloAccess.type(b)
                                if(!prepared||!(AloAccess.dump().contains(b,true)||AloAccess.composerText()?.contains(b,true)==true)){
                                    agentSay("WhatsApp-এর লেখার ঘরে মেসেজ বসানো যায়নি; কোনো মেসেজ পাঠানো হয়নি।");return@thread}
                                val tapped=AloAccess.click("Send",false)||AloAccess.click("পাঠান",false)||
                                    AloAccess.click("send_button",false)||AloAccess.click("send",false)
                                agentSay(if(tapped)"⚠️ WhatsApp Send একবার চাপানো হয়েছে; ডেলিভারি নিশ্চিত করা যাচ্ছে না। চ্যাটে ফলাফল যাচাই করো."
                                    else "❌ WhatsApp Send বাটন পাওয়া যায়নি; বার্তা পাঠানো হয়নি।")
                            }''','WhatsApp verified single send')
once('''        fun isPackageActive(packageName: String): Boolean {
            val service = inst ?: return false
            return activeRoot(service)?.packageName?.toString() == packageName
        }''','''        fun isPackageActive(packageName: String): Boolean {
            val service = inst ?: return false
            return visibleRoots(service).any { it.packageName?.toString() == packageName }
        }''','multi-window app verification')
once('''            val root = actionRoot(service) ?: return null
            var value: String? = null
            walk(root) { node ->''','''            val roots = visibleRoots(service)
            if (roots.isEmpty()) return null
            var value: String? = null
            for (root in roots) walk(root) { node ->''','multi-window composer inspection')
p.write_text(s,encoding='utf-8')
g=Path('app/build.gradle.kts'); t=g.read_text(encoding='utf-8')
if t.count('versionCode = 53')!=1 or t.count('versionName = "42.0-Universal-App-Agent"')!=1: raise SystemExit('Build43 expected Build42 metadata')
t=t.replace('versionCode = 53','versionCode = 54',1).replace('versionName = "42.0-Universal-App-Agent"','versionName = "43.0-Reliable-App-Interaction"',1)
g.write_text(t,encoding='utf-8')
print('Build 43 reliability patch applied')
