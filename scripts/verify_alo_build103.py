# Build103 CI activation: long-term memory and Shilpi continuity regression checks.
from pathlib import Path

main = Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
core = Path("app/src/main/java/com/alo/app/AloIntelligenceCore.kt").read_text(encoding="utf-8")
gradle = Path("app/build.gradle.kts").read_text(encoding="utf-8")

checks = {
    "Build103 versionCode 114": "versionCode = 114" in gradle,
    "Build103 versionName": 'versionName = "103.0-Long-Term-Memory-Personality"' in gradle,
    "Package identity preserved": 'applicationId = "com.alo.app"' in gradle,
    "Encrypted memory API preserved": 'AloHybridMemory.read(this, p)' in main and 'AloHybridMemory.write(this, p, items)' in main,
    "Existing memory CRUD remains": all(x in main for x in ['private fun memAdd(s: String)', 'private fun memForget(query: String)', 'writeMem(emptyList())']),
    "Memory privacy controls remain": all(x in main for x in ['সংরক্ষিত স্মৃতি', '✎ সম্পাদনা', 'মুছে ফেলো', 'সব স্মৃতি মুছে ফেলো']),
    "Chat and Live use the enhanced relevance ranker": 'AloMemoryRelevance.rank(query, memList(), limit)' in main,
    "Topic-aware memory families exist": all(x in core for x in ['"profile" to setOf(', '"preference" to setOf(', '"project" to setOf(', '"routine" to setOf(', '"people" to setOf(']),
    "Relevance ranker includes phrase, overlap, category and recency": all(x in core for x in ['val phrase =', 'val overlap =', 'val familyMatch =', 'val recency =']),
    "Shilpi continuity uses saved context without inventing memories": 'অনুমানকে স্মৃতি হিসেবে উপস্থাপন করবে না' in main and 'বর্তমান বক্তব্যকে অগ্রাধিকার' in main,
    "Shilpi fictional companion boundaries preserved": 'তুমি ALO অ্যাপের একটি কাল্পনিক AI companion persona' in main and 'নিয়ন্ত্রণ, অপরাধবোধ, অপমান, হুমকি' in main,
    "Assistant capabilities and consent remain": all(x in main for x in ['[[open:youtube]]', '[[click:বাটনের লেখা]]', 'স্ক্রিন শেয়ার অনুমতি না থাকলে', 'Accessibility চালু না থাকলে']),
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
print(f"Build103 verifier: {sum(checks.values())}/{len(checks)} PASS")
if not all(checks.values()):
    raise SystemExit("Build103 verification failed")
