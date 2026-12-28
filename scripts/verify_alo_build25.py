#!/usr/bin/env python3
from pathlib import Path
m=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
checks={
"old theme catalog retained and new Midnight Purple appended":'AloTheme("41 · Spectrum Glass 12"' in m and 'AloTheme("42 · Midnight Purple Luxe"' in m,
"existing theme selection not overwritten":'if (!p.contains("alo_theme"))' in m,
"existing SharedPreferences namespace retained":'getSharedPreferences("alo", MODE_PRIVATE)' in m,
"five main navigation destinations":all(x in m for x in ['item("🏠","হোম","home")','item("💬","চ্যাট","chat")','item("◉","লাইভ","live",true)','item("🕘","হিস্ট্রি","history")','item("⚙️","সেটিংস","settings")']),
"dedicated Live and Premium routes":'"live" -> liveConversationView()' in m and '"premium" -> premiumSettingsView()' in m,
"Live screen uses existing voice engine":'private fun liveConversationView(): View' in m and 'toggleLive()' in m and 'toggleGLive()' in m,
"Live screen retains screen sharing":'Live Screen Share' in m and 'if(gl)shareScreen()' in m,
"Chat no longer embeds Live button":'liveBtn = btn(if (live)' not in m,
"Chat composer remains text-first":'hint = "আলোকে কিছু বলো…"' in m and 'bar.addView(input' in m and 'bar.addView(btn("➤")' in m,
"Chat attachments retained":'top.addView(btn("➕", CARD) { pickAttachment() })' in m and 'bar.addView(btn("＋", CARD) { pickAttachment() }, rlp())' in m,
"Chat history and messages retained":'chat.drop(ctx).forEach { bubble(it.r, it.t) }' in m and 'private fun historyView(): View' in m,
"send and screen-look actions retained":'setOnEditorActionListener' in m and 'lookScreen(input?.text.toString())' in m,
"Premium Settings is additive":'private fun premiumSettingsView(): View' in m and 'All App Settings' in m,
"original Settings remains":'private fun settingsView(): View' in m and 'Premium Voice Studio' in m and 'Hey ALO Wake Word' in m,
"Voice Studio and permissions remain":'"voices" -> voiceStudioView()' in m and '"permissions" -> permissionHubView()' in m,
"account, memory, API and task systems remain":all(x in m for x in ['AloSecretStore.get(this, p, "key")','memList()','AloAgentTasks.initialize(applicationContext)','private fun liveOfficeView(): View']),
"no destructive reset added to new screens":'p.edit().clear()' not in m[m.find('private fun premiumSettingsView'):m.find('private fun apiKeysDialog')],
}
bad=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(("PASS" if v else "FAIL")+"  "+k)
if bad: raise SystemExit(f"Build 25 verification failed: {len(bad)}")
print(f"Build 25 verification passed: {len(checks)} checks")
