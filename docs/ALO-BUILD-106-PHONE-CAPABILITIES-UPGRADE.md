# ALO Build106 — Permission-aware Phone Capabilities

Build106 extends the existing voice/chat phone-command router with practical device status and user-mediated settings.

## Added capabilities
- Read the current battery percentage through Android BatteryManager.
- Report the currently active Wi-Fi/mobile network type and connection state.
- Open Android Location settings without silently changing location permissions.
- Open ALO's Android App Info page so the user can review or change permissions.

## Safety and compatibility
- Does not silently enable/disable sensitive system settings.
- Does not claim that network connectivity guarantees internet access.
- Calls remain routed through the user-confirmed dialer flow.
- Existing volume, flashlight, app-launch, Home/Back/Recents, Build103 memory, Build104 Bengali Live Voice, and Build105 avatar features are preserved.
- Package ID remains com.alo.app; versionCode 117; versionName 106.0-Phone-Capabilities-Upgrade.
- Persistent signing remains controlled by the existing repository Actions secrets.

The workflow verifier and signed APK metadata check must pass before Build106 is considered complete.
