from pathlib import Path
r=Path('app/src/main/java/com/alo/app')
m=(r/'AloV6.kt').read_text(encoding='utf-8')
manifest=Path('app/src/main/AndroidManifest.xml').read_text(encoding='utf-8')
g=Path('app/build.gradle.kts').read_text(encoding='utf-8')
checks={
'User-selected video picker':'startActivityForResult(intent,89)' in m,
'YouTube native share handoff':'setPackage("com.google.android.youtube")' in m and 'Intent.ACTION_SEND' in m,
'Chooser fallback':'Intent.createChooser(send.setPackage(null)' in m,
'Creator Agent analysis offered':'.setNeutralButton("AI বিশ্লেষণ")' in m and 'runCreatorAgent()' in m,
'User controls final upload':'চূড়ান্ত তথ্য যাচাই ও Upload ব্যবহারকারী নিজে করবেন' in m,
'No YouTube Data API integration':'youtube.googleapis.com' not in m,
'Voice upload route':'"ytupload", "youtubeupload" -> beginYouTubeUpload()' in m and '[[ytupload]]' in m,
'Creator Studio preserved':'fun pickVideoClips()' in m and 'fun manageVideoTimeline()' in m and 'fun runCreatorAgent()' in m,
'WhatsApp guarded send preserved':'sendOwnerWhatsAppAfterApproval' in m and 'clickSendButton()' in m,
'Accessibility Service preserved':'class AloAccess : AccessibilityService()' in m and 'android.permission.BIND_ACCESSIBILITY_SERVICE' in manifest,
'MediaProjection permission preserved':'FOREGROUND_SERVICE_MEDIA_PROJECTION' in manifest,
'Package identity preserved':'applicationId = "com.alo.app"' in g,
'Build 42 metadata':'versionCode = 53' in g and '42.0-Universal-App-Agent' in g,
'No destructive preference reset':'p.edit().clear()' not in m}
for k,v in checks.items(): print(('PASS ' if v else 'FAIL ')+k)
bad=[k for k,v in checks.items() if not v]
if bad: raise SystemExit('Build 42 verification failed: '+', '.join(bad))
print('Build 42 verification passed: '+str(len(checks))+' checks')
