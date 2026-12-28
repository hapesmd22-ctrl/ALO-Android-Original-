from pathlib import Path
m=Path("app/src/main/java/com/alo/app/AloV6.kt").read_text()
w=Path("app/src/main/java/com/alo/app/WeatherActivity.kt").read_text()
x=Path("app/src/main/AndroidManifest.xml").read_text()
checks={"old bubble catalogue retained":all(k in m for k in ["Original Glass","Neon Dragon","Iridescent Butterfly"]),"N and A options":'"Premium 3D N", "Premium 3D A"' in m,"N/A distinct renderer":"drawPremiumLetter" in m and 'if(appearanceStyle==37) "N" else "A"' in m,"weather settings entry":"WeatherActivity::class.java" in m,"foreground permissions only":"ACCESS_COARSE_LOCATION" in x and "ACCESS_FINE_LOCATION" in x and "ACCESS_BACKGROUND_LOCATION" not in x,"weather fields and city fallback":all(k in w for k in ["temperature_2m","apparent_temperature","precipitation","wind_speed_10m","geocoding-api.open-meteo.com"]),"activity registered":".WeatherActivity" in x}
for k,v in checks.items():print(("PASS " if v else "FAIL ")+k)
if not all(checks.values()):raise SystemExit("Build 33 verification failed")
