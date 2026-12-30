from pathlib import Path

src=Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle=Path("app/build.gradle.kts")
s=src.read_text(encoding="utf-8")
g=gradle.read_text(encoding="utf-8")

def once(text, old, new, label):
    count=text.count(old)
    if count != 1:
        raise SystemExit(f"Build72 {label}: expected one anchor, found {count}")
    return text.replace(old,new,1)

g=once(g,"versionCode = 82","versionCode = 83","versionCode")
g=once(g,'versionName = "71.0-True-Live-Website-Preview"',
       'versionName = "72.0-Voice-Triggered-Website-Builder"',"versionName")

# Give the Live model a dedicated, typed Website build function instead of
# depending on the generic phone_do tag router.
tool_decl='''{"name":"website_build","description":"Website বা Web App-এর সম্পূর্ণ brief পরিষ্কার এবং ব্যবহারকারী build শুরুতে স্পষ্ট সম্মতি দেওয়ার পরই এই dedicated tool call করো। এটি Website Studio খুলে প্রকৃত provider-backed HTML build শুরু করে। শুধু পরিকল্পনা, অস্পষ্ট অনুরোধ বা অসম্পূর্ণ brief থাকলে call কোরো না; আগে ব্যবহারকারীকে প্রশ্ন করো। কাজ শুরু না হলে কখনো চলছে বলবে না।","parameters":{"type":"OBJECT","properties":{"title":{"type":"STRING","description":"Website-এর নাম"},"brief":{"type":"STRING","description":"সম্পূর্ণ নিশ্চিত website specification: purpose, audience, pages/sections, features, visual design, language, content and behavior"},"update_slug":{"type":"STRING","description":"বিদ্যমান website update হলে তার exact slug; নতুন website হলে empty string"},"user_confirmed":{"type":"BOOLEAN","description":"ব্যবহারকারী এই সম্পূর্ণ brief অনুযায়ী এখনই build শুরু করতে স্পষ্ট সম্মতি দিয়েছেন কি না"}},"required":["title","brief","update_slug","user_confirmed"]}},
'''
anchor='''{"name":"phone_do","description":'''
s=once(s,anchor,tool_decl+anchor,"dedicated website tool declaration")

old='''            "phone_do" -> { val tg = args.optString("tag"); h.post { onAction?.invoke(tg) }; "কমান্ড পাঠানো হয়েছে; কাজ সম্পন্ন হয়েছে এমন নয়। screen_text দিয়ে নতুন স্ক্রিন পড়ে ফল যাচাই করো" }
'''
new='''            "website_build" -> {
                val title = args.optString("title").trim().ifBlank { "আমার Website" }
                val brief = args.optString("brief").trim()
                val updateSlug = args.optString("update_slug").trim()
                val confirmed = args.optBoolean("user_confirmed", false)
                when {
                    !confirmed -> "Website build শুরু করা হয়নি: ব্যবহারকারীর স্পষ্ট সম্মতি প্রয়োজন। আগে সম্পূর্ণ brief দেখিয়ে সম্মতি নাও।"
                    brief.length < 80 -> "Website build শুরু করা হয়নি: brief অসম্পূর্ণ। উদ্দেশ্য, audience, pages, features, design, language এবং content পরিষ্কার করো।"
                    else -> {
                        val tag = if (updateSlug.isNotBlank()) "[[site:update:$updateSlug|$brief]]" else "[[site:new:$title|$brief]]"
                        h.post { onAction?.invoke(tag) }
                        "Website Studio-তে প্রকৃত build command পাঠানো হয়েছে। এখন stream শুরু হয়েছে কি না UI status ও character count দিয়ে যাচাই করো; code chunk না এলে কাজ চলছে বলবে না।"
                    }
                }
            }
            "phone_do" -> { val tg = args.optString("tag"); h.post { onAction?.invoke(tg) }; "কমান্ড পাঠানো হয়েছে; কাজ সম্পন্ন হয়েছে এমন নয়। screen_text দিয়ে নতুন স্ক্রিন পড়ে ফল যাচাই করো" }
'''
s=once(s,old,new,"website tool dispatch")

old='''Website সম্পূর্ণ Live Voice থেকে: Website বা Web App বানাতে/আপডেট করতে brief পরিষ্কার করো; তারপর সত্যিকারের build শুরু করতে [[site:new:সাইটের নাম|সম্পূর্ণ brief]] অথবা [[site:update:সাইটের slug|নির্দিষ্ট পরিবর্তন]] tool tag চালাও। Tag চালানোর সঙ্গে Studio খুলবে এবং provider-backed live code stream শুরু হবে; আসা প্রতিটি code chunk Editor-এ যুক্ত হবে। কেবল tool call বাস্তবে শুরু হলে কাজ চলছে বলবে; পরিকল্পনাকে build বলবে না। বাস্তব code stream না এলে কাজ চলছে বা সম্পন্ন হয়েছে বলবে না। সম্পূর্ণ HTML যাচাই ও Project save না হওয়া পর্যন্ত সম্পন্ন বলবে না। ব্যর্থ হলে error জানাবে এবং আগের project code অক্ষত রাখবে। [[site:list]] দিয়ে project তালিকা, [[site:select:সাইটের slug]] দিয়ে project খোলো। Publish কেবল ব্যবহারকারীর স্পষ্ট নির্দেশ ও confirmation-এর পর [[publish]]।'''
new='''Website সম্পূর্ণ Live Voice থেকে: Website বা Web App বানাতে/আপডেট করতে আগে একবারে একটি করে প্রশ্ন করে purpose, audience, নাম, pages/sections, features, visual design, language ও content-সহ সম্পূর্ণ brief বোঝো। জরুরি তথ্য অনুপস্থিত থাকলে অনুমান কোরো না। সম্পূর্ণ brief সংক্ষেপে ব্যবহারকারীকে পড়ে শোনাও এবং ‘এই brief অনুযায়ী এখন Website build শুরু করব?’ বলে স্পষ্ট সম্মতি নাও। সম্মতি না পাওয়া পর্যন্ত কোনো build tool call কোরো না এবং কাজ চলছে বলো না। সম্মতি পেলে dedicated website_build function call করো; title, complete brief, update_slug (নতুন হলে empty string) এবং user_confirmed=true দাও। website_build tool response শুধু command পাঠানোর প্রমাণ; Studio-র build status ও বাস্তব character count দেখে stream শুরু নিশ্চিত করো। Stream শুরু হলে Studio খুলে code chunk Editor-এ আসছে কি না যাচাই করো; code chunk না এলে কাজ চলছে বলবে না, প্রকৃত error দেখাবে। HTML validate ও Project save না হওয়া পর্যন্ত complete বলবে না। failure হলে আগের project code অক্ষত রাখবে। [[site:list]] দিয়ে project তালিকা, [[site:select:সাইটের slug]] দিয়ে project খোলো। Publish কেবল ব্যবহারকারীর স্পষ্ট নির্দেশ ও confirmation-এর পর [[publish]]।'''
s=once(s,old,new,"voice website tool policy")

src.write_text(s,encoding="utf-8")
gradle.write_text(g,encoding="utf-8")
print("Build72 dedicated Live Voice website_build tool and explicit confirmation gate applied")
