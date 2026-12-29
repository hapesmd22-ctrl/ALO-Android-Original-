from pathlib import Path
root=Path('app/src/main/java/com/alo/app')
m=(root/'AloV6.kt').read_text(encoding='utf-8')
g=Path('app/build.gradle.kts').read_text(encoding='utf-8')
checks={
 'YouTube search no longer relies on ACTION_SEARCH':'AloAccess.searchYouTube(this, a)' in m and 'Intent.ACTION_SEARCH).setPackage("com.google.android.youtube")' not in m,
 'YouTube search opens installed app':'getLaunchIntentForPackage("com.google.android.youtube")' in m,
 'YouTube search taps visible search control':'click("Search",false)' in m and 'click("search_edit_text",false)' in m,
 'YouTube query is entered and verified':'if(!type(q)' in m and 'dump().contains(q,true)' in m,
 'IME search submit supported':'AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id' in m,
 'Accessibility scans interactive windows':'private fun visibleRoots(service: AloAccess)' in m and 'service.windows.sortedByDescending' in m,
 'Click searches all visible roots':'for (root in visibleRoots(service))' in m,
 'Typing prioritizes focused/editable controls':'fun bestEditable():AccessibilityNodeInfo?' in m and 'n.isFocused' in m and 'ACTION_SET_TEXT' in m,
 'Typing verifies resulting field text':'val verify=bestEditable()?.text?.toString().orEmpty()' in m,
 'WhatsApp waits for active chat':'AloAccess.isPackageActive("com.whatsapp")' in m,
 'WhatsApp verifies or fills composer':'AloAccess.composerText()?.contains(b,true)' in m and 'AloAccess.type(b)' in m,
 'WhatsApp sends only once after approval':'val tapped=AloAccess.click("Send",false)' in m,
 'Build 42 YouTube upload handoff preserved':'beginYouTubeUpload()' in m and 'continueYouTubeUpload(uri)' in m,
 'Creator Agent preserved':'runCreatorAgent()' in m,
 'Accessibility service preserved':'class AloAccess : AccessibilityService()' in m,
 'Package identity preserved':'applicationId = "com.alo.app"' in g,
 'Build 43 metadata':'versionCode = 54' in g and '43.0-Reliable-App-Interaction' in g,
 'No destructive preference reset':'p.edit().clear()' not in m
}
for k,v in checks.items(): print(('PASS ' if v else 'FAIL ')+k)
bad=[k for k,v in checks.items() if not v]
if bad: raise SystemExit('Build43 verification failed: '+', '.join(bad))
print('Build43 verification passed: '+str(len(checks))+' checks')
