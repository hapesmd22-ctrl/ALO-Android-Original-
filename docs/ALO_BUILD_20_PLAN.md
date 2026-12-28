# ALO Build 20 — Premium Experience

## Release identity
- Version code: 31
- Version name: 20.0-Premium-Experience
- Package: com.alo.app
- Base: alo-build-19-task-intelligence
- Delivery: separately signed development APK; Build 19 remains unchanged.

## Scope
1. Rework the native ALO home feed with a premium hero panel, live voice entry, quick actions, weather, interactive map, news, and a clear product-benefits section.
2. Add current weather using Open-Meteo geocoding and forecast endpoints. The default area is Patharghata; users can change the area in Settings. No precise-location permission is required.
3. Add an embedded Leaflet/OpenStreetMap map centered on the selected area, plus an external map-opening action.
4. Add recent Bangladesh news headlines from Google News RSS. Headlines open the publisher's original page. Show a source label and a fallback when network data is unavailable.
5. Load current weather and recent headlines when the home feed opens. Network requests run off the UI thread and have connection/read timeouts; returning to the home feed refreshes the information.
6. Expand the home-feed product explanation: education, writing/translation, technical support, supported Android actions, planning, research, and business productivity.
7. Improve conversational style choices to friendly, cheerful, calm, encouraging, and professional. Migrate legacy mood values to the safe default and disable the legacy companion persona path.
8. Preserve existing app features and Build 17–19 regression gates.

## Data and capability boundaries
- Weather is current public forecast data from Open-Meteo; it requires internet access.
- News headlines are sourced from Google News RSS and may be delayed, unavailable, or regionally incomplete.
- Map tiles are supplied by OpenStreetMap through Leaflet; external network access is required.
- The selected map/weather area is user-configurable. The build does not request precise location permission.
- Android actions are described as supported/permission-dependent, not universal phone control.
- No new secrets or API keys are introduced for the home feed.

## Verification
- Static checks cover every home-feed section, data endpoint, source label, refresh control, and safe conversation style.
- Existing safety, Build 17 voice permission, Build 18 secure-session, and Build 19 task lifecycle checks must pass.
- CI must compile, sign with the persistent development key, and verify package, version, and pinned signing certificate.
- Real-device checks remain required for rendering, network fallback, map gestures, news links, and existing ALO features.
