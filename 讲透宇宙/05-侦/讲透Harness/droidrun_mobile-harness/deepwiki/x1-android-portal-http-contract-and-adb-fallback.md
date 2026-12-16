<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · extra page Android Portal HTTP Contract and ADB Fallback · fetched 2026-11-13 -->

# Android Portal HTTP Contract and ADB Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/android/GUIDE.md](platforms/android/GUIDE.md)
- [platforms/android/recovery/GUIDE.md](platforms/android/recovery/GUIDE.md)

</details>



## Purpose and Scope

This page defines the technical contract for the Android Portal HTTP API (`com.mobilerun.portal`), authentication mechanics via bearer tokens, network exposure via ADB port forwarding, content provider toggles, and raw ADB fallback commands used when Portal-enhanced services are partially or fully unavailable. It serves as the deep-dive reference for `local-android-http` and `local-android-adb` backends implemented in `mobilerun-core`.

Sources: `platforms/android/GUIDE.md:1-19`, `platforms/android/recovery/GUIDE.md:1-20`

---

## 1. Portal HTTP API Contract and Endpoints

The Mobilerun Android Portal exposes an HTTP server on the device (typically default port `8080`) that enables high-performance accessibility tree reading, screenshot capture, and device control. When operating via `backend="local-android-http"`, the harness communicates directly with these endpoints using the configured environment variables or explicit parameters `url=` and `token=` [platforms/android/GUIDE.md:33-38].

### Core Endpoints

- **`GET /ping`**: Verifies that the Portal HTTP server is running and reachable. Returns a basic liveness indicator. Failure to reach `/ping` indicates a network routing failure, missing port forwarding, or a disabled socket server [platforms/android/recovery/GUIDE.md:15, 71].
- **`GET /version`**: Returns the version payload of the installed `com.mobilerun.portal` package. This endpoint requires a valid bearer token; unauthenticated requests receive an HTTP `401 Unauthorized` response [platforms/android/recovery/GUIDE.md:16, 73].
- **`GET /state_full`**: Fetches the complete accessibility tree and full device structural state. If this fails while `/version` succeeds, it indicates missing device permissions (such as the Accessibility Service being disabled) [platforms/android/recovery/GUIDE.md:17, 75].
- **`GET /screenshot`**: Captures and returns the raw image frame of the current device screen buffer.

### Bearer Token Authentication

All requests past `/ping` require authorization via an HTTP Bearer token matching the active session configuration. When `/version` returns HTTP `401`, the agent must request the correct token from the user rather than attempting to guess or brute-force credentials [platforms/android/recovery/GUIDE.md:73]. In code and configuration, this is provided via `MOBILERUN_ANDROID_PORTAL_TOKEN` or the `token=` parameter [platforms/android/GUIDE.md:34-38, 134].

```mermaid
graph TD
    Client["MobilerunCoreClient"] -->|"GET /ping"| Ping["/ping Endpoint"]
    Client -->|"GET /version (Bearer Token)"| Version["/version Endpoint"]
    Client -->|"GET /state_full"| State["/state_full Endpoint"]
    Client -->|"GET /screenshot"| Screen["/screenshot Endpoint"]
    
    Version -->|"HTTP 401 Unauthorized"| TokenError["Bad Token Recovery Flow"]
    State -->|"Missing Permissions"| PermError["Accessibility Recovery Flow"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Figure 1**: Portal HTTP Request Routing and Authentication Contract.

Sources: `platforms/android/GUIDE.md:33-38`, `platforms/android/recovery/GUIDE.md:15-17, 71-75`

---

## 2. Port Forwarding and Content Provider Toggling

When the Portal app is installed locally on an ADB-connected device, its internal HTTP server and socket binding can be managed directly via Android Content Providers and host-to-device ADB port forwarding rules.

### Content Provider Socket Toggle

If the Portal app package `com.mobilerun.portal` is installed but the HTTP server is not actively listening, the agent or recovery sequence activates it using the content provider URI `content://com.mobilerun.portal/toggle_socket_server` [platforms/android/recovery/GUIDE.md:13-14, 28]:

```bash
adb -s <serial> shell content insert --uri content://com.mobilerun.portal/toggle_socket_server --bind enabled:b:true --bind port:i:8080
```[platforms/android/recovery/GUIDE.md:28]

### ADB Port Forwarding

To bridge host-side HTTP clients (such as `mobilerun-core` connecting to `http://127.0.0.1:18080`) to the device's internal port `8080`, establish an ADB TCP forward [platforms/android/recovery/GUIDE.md:29]:

```bash
adb -s <serial> forward tcp:18080 tcp:8080
```[platforms/android/recovery/GUIDE.md:29]

```mermaid
graph TD
    HostClient["MobilerunCore (LocalHost:18080)"] -->|"ADB Forward"| AdbBridge["adb forward tcp:18080 tcp:8080"]
    AdbBridge -->|"Device Socket"| PortalServer["com.mobilerun.portal HTTP Server (Port 8080)"]
    PortalServer -->|"Content Provider"| Toggle["content://com.mobilerun.portal/toggle_socket_server"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Figure 2**: Local Port Forwarding and Socket Activation Architecture.

Sources: `platforms/android/recovery/GUIDE.md:25-30`

---

## 3. Raw ADB Fallback Commands

When Portal HTTP connectivity is missing or unavailable, `mobilerun-core` drops back to ADB-native operations via `backend="local-android-adb"` [platforms/android/GUIDE.md:31, 118]. Direct raw ADB commands are also utilized during diagnostics and setup recovery.

### Device Inspection and Package Verification
- **Device Enumeration**: `adb devices -l` [platforms/android/GUIDE.md:144]
- **Package Check**: `adb -s <serial> shell pm list packages com.mobilerun.portal` [platforms/android/GUIDE.md:145]

### Accessibility Service Recovery
If accessibility services are missing or disabled, the Portal accessibility service must be appended to secure settings without overwriting existing services [platforms/android/recovery/GUIDE.md:32-38]:

```bash
adb -s <serial> shell settings get secure enabled_accessibility_services
adb -s <serial> shell settings put secure enabled_accessibility_services '<existing-list>:com.mobilerun.portal/.service.MobilerunAccessibilityService'
adb -s <serial> shell settings put secure accessibility_enabled 1
```[platforms/android/recovery/GUIDE.md:36, 46-47]

### Keyboard IME Substitution
For text injection fallback workflows requiring `MobilerunKeyboardIME`, the current keyboard input method is queried, temporarily enabled, and then restored after execution [platforms/android/recovery/GUIDE.md:53-66]:

```bash
adb -s <serial> shell settings get secure default_input_method
adb -s <serial> shell ime enable com.mobilerun.portal/.input.MobilerunKeyboardIME
adb -s <serial> shell ime set com.mobilerun.portal/.input.MobilerunKeyboardIME
# ... input execution ...
adb -s <serial> shell ime set '<previous-ime-id>'
```[platforms/android/recovery/GUIDE.md:57-66]

Sources: `platforms/android/GUIDE.md:144-145`, `platforms/android/recovery/GUIDE.md:32-67`

---

