from pathlib import Path
s=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text(encoding="utf-8")
g=Path("app/build.gradle.kts").read_text(encoding="utf-8")
checks={
 "versionCode 77":"versionCode = 77" in g,
 "versionName 66":"66.0-Living-Cosmic-Bubbles" in g,
 "two separate gallery choices":s.count("Living Cosmic Bubble ·")==2,
 "Aurora renderer style 42":"appearanceStyle == 42" in s,
 "Rose Nebula renderer style 43":"appearanceStyle == 43" in s,
 "separate palette argument":"if (appearanceStyle == 42) 0 else 1" in s,
 "breathing pulse":"sin(t * 2.1)" in s,
 "animated blink":"cos(t*1.15)" in s,
 "rotating orbital rails":"for(i in 0..2)" in s,
 "floating crystals":"for(i in 0 until 18)" in s,
 "existing premium orbital glass retained":"drawPremiumOrbitalGlass(canvas,cx,cy,base,t,audioEnergy,hue)" in s,
 "existing A/N orbit retained":"drawPremiumLetterOrbit(canvas,cx,cy,base,t,if (appearanceStyle == 40) \"A\" else \"N\",audioEnergy,hue)" in s,
 "Build65 Bengali OCR retained":"sendCameraOcrText" in s and "prepareBengaliOcr" in s,
}
for name,ok in checks.items(): print(("PASS " if ok else "FAIL ")+name)
if not all(checks.values()): raise SystemExit("Build66 verifier failed")
print(f"Build66 verifier: {sum(checks.values())}/{len(checks)} PASS")
