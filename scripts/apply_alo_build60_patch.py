from pathlib import Path

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build60 {label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 70", "versionCode = 71", "versionCode")
g = once(g, 'versionName = "59.0-Intelligence-Performance-Upgrade"',
         'versionName = "60.0-Natural-Leda-Voice-Experience"', "versionName")

old = '            "নির্বাচিত নারী voice identity-র স্বাভাবিক বয়স ও স্বর অক্ষুণ্ণ রেখে বাংলাদেশি বাংলায় পরিষ্কার, কোমল, উষ্ণ ও স্বাভাবিকভাবে বলো। শব্দের উচ্চারণ স্পষ্ট রাখবে; কথার অর্থ অনুযায়ী সূক্ষ্ম pitch variation, স্বাভাবিক শ্বাস-প্রবাহ ও ছোট বিরতি রাখবে। কণ্ঠ যেন কৃত্রিম বা robotic না শোনায়; নির্বাচিত voice identity বদলাবে না। "'
new = '            "নির্বাচিত নারী voice identity-র স্বাভাবিক স্বর, timbre ও ব্যক্তিত্ব অক্ষুণ্ণ রেখে বাংলাদেশি বাংলায় সাবলীল, কোমল, উষ্ণ এবং কথোপকথনের মতো স্বাভাবিকভাবে বলো। প্রতিটি বাংলা শব্দের স্বরধ্বনি ও ব্যঞ্জনধ্বনি পরিষ্কার উচ্চারণ করো; যুক্তাক্ষর, নাসিক্য ধ্বনি, শব্দের শেষাংশ এবং বাংলা-ইংরেজি মিশ্র বাক্যের উচ্চারণে যত্ন নাও। বাক্যের অর্থ ও যতিচিহ্ন অনুযায়ী pitch, intonation, stress এবং speaking rate সূক্ষ্মভাবে বদলাও; প্রশ্নে স্বাভাবিক প্রশ্নসূচক সুর, ব্যাখ্যায় স্থির সুর, আনন্দে হালকা উচ্ছ্বাস এবং সংবেদনশীল কথায় কোমলতা রাখো। বাক্যের মাঝখানে ছোট স্বাভাবিক বিরতি এবং বাক্য শেষে উপযুক্ত বিরতি দাও; প্রতিটি শব্দ আলাদা করে পড়বে না, অযথা টেনে বলবে না, অতিরিক্ত মিষ্টি বা শিশুসুলভ করবে না। কণ্ঠকে অতিরিক্ত নাটকীয়, ফিসফিসে, robotic বা ঘোষণার মতো করবে না। নির্বাচিত voice identity বদলাবে না; লেখা বা তথ্যের অর্থও পরিবর্তন করবে না। "'
s = once(s, old, new, "natural Bangladeshi female delivery")

# Improve the Live API instruction while keeping the selected Leda identity and all existing voice choices.
old_live = 'তুমি কথা বললে শুনব, প্রশ্ন করলে উত্তর দেব এবং নির্দেশ দিলে শুধু সেই কাজের প্রাসঙ্গিক তথ্য বিশ্লেষণ করব। এখন আমি তোমার কথা শোনার জন্য প্রস্তুত।'
new_live = 'কণ্ঠে স্বাভাবিক বাংলাদেশি বাংলা উচ্চারণ, বাক্যের অর্থ অনুযায়ী সংযত স্বরভঙ্গি, পরিষ্কার শব্দ এবং স্বাভাবিক বিরতি বজায় রাখবে; প্রতিটি উত্তরে একই ছন্দে কথা বলবে না। নির্বাচিত Leda voice identity অক্ষুণ্ণ রাখবে এবং কৃত্রিমভাবে অতিরিক্ত আবেগ দেখাবে না। তুমি কথা বললে শুনব, প্রশ্ন করলে উত্তর দেব এবং নির্দেশ দিলে শুধু সেই কাজের প্রাসঙ্গিক তথ্য বিশ্লেষণ করব। এখন আমি তোমার কথা শোনার জন্য প্রস্তুত।'
s = once(s, old_live, new_live, "Live voice expression")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build60 natural Leda delivery and Live voice expression applied")
