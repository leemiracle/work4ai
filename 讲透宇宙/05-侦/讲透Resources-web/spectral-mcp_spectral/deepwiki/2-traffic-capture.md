<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 2 Traffic Capture · fetched 2026-11-16 -->

# Traffic Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/capture/proxy.py](cli/commands/capture/proxy.py)
- [cli/commands/capture/types.py](cli/commands/capture/types.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [extension/background/network.js](extension/background/network.js)
- [tests/capture/test_proxy.py](tests/capture/test_proxy.py)
- [tests/capture/test_types.py](tests/capture/test_types.py)

</details>



Spectral provides multiple capture methods to observe and record network traffic from web browsers, mobile applications, and system-level processes. This traffic is collected into standardized `CaptureBundle` objects, which serve as the ground truth for subsequent analysis and tool generation.

The capture subsystem is designed to be extensible, supporting everything from high-level browser extensions to low-level VPN-based interception.

### Capture Pipeline Overview

The capture process follows a consistent lifecycle regardless of the method used:
1.  **Interception**: Traffic is intercepted via a proxy, debugger, or VPN.
2.  **Normalization**: Raw network events are converted into a unified `Trace` model [cli/commands/capture/types.py:27-33]().
3.  **Enrichment**: Metadata such as `__typename` for GraphQL [cli/commands/capture/proxy.py:94-99]() or UI context for browser actions [extension/background/network.js:119-122]() is injected or associated.
4.  **Bundling**: Traces, WebSocket connections, and UI contexts are packaged into a `.zip` bundle containing a `CaptureManifest` [cli/formats/capture_bundle.py:31-41]().

### Code Entity Space: Capture Components

The following diagram maps the logical capture components to their corresponding code entities and data models.

**Diagram: Capture Component Mapping**
```mermaid
graph TD
    subgraph "Capture Methods"
        Proxy["MITM Proxy"] -- "uses" --> CA["CaptureAddon"]
        WG["WireGuard VPN"] -- "uses" --> CA
        Chrome["Chrome Extension"] -- "uses" --> BG["background/network.js"]
        Android["Android Pipeline"] -- "uses" --> ADB["adb.py / patch.py"]
    end

    subgraph "Data Normalization"
        CA -- "produces" --> T1["Trace (Pydantic)"]
        BG -- "produces" --> T2["Trace (JSON)"]
        T1 -- "persisted in" --> CB["CaptureBundle"]
        T2 -- "persisted in" --> CB
    end

    subgraph "Entities (cli/formats/capture_bundle.py)"
        CB -- "has" --> Manifest["CaptureManifest"]
        CB -- "has" --> Trace["TraceMeta"]
        CB -- "has" --> WS["WsConnectionMeta"]
        CB -- "has" --> Context["ContextMeta"]
    end

    style Proxy stroke-width:2px
    style Chrome stroke-width:2px
    style CB stroke-dasharray: 5 5
```
Sources: [cli/commands/capture/proxy.py:94-107](), [extension/background/network.js:97-124](), [cli/formats/capture_bundle.py:31-108](), [cli/commands/capture/types.py:59-69]()

---

### Available Capture Methods

#### 1. MITM Proxy and WireGuard Capture
The primary capture engine uses `mitmproxy` to intercept HTTP and WebSocket traffic. It supports a "regular" proxy mode and a "WireGuard" mode for capturing traffic from devices or applications that ignore system proxy settings (e.g., Flutter apps).

*   **Key Class**: `CaptureAddon` [cli/commands/capture/proxy.py:94-105]() handles the conversion of `HTTPFlow` objects to `Trace` objects.
*   **GQL Injection**: Automatically injects `__typename` into GraphQL queries to aid in schema discovery [cli/commands/capture/_mitm_gql_injection.py:1-10]().
*   **Discovery**: A specialized `DiscoveryAddon` allows for domain discovery using TLS SNI passthrough without active interception [cli/commands/capture/discover.py:16-30]().

For details, see [MITM Proxy and WireGuard Capture](#2.1).

#### 2. Chrome Extension Capture
A Manifest V3 extension that uses the `chrome.debugger` API to capture traffic directly from the browser's DevTools Protocol. This method is ideal for web applications as it captures rich UI context (clicks, inputs) alongside network traces.

*   **Filtering**: Automatically skips static assets (images, CSS, JS) to reduce noise [extension/background/network.js:18-28]().
*   **Context Linking**: Associates network traces with the specific UI element that initiated them using `findContextRefs` [extension/background/network.js:119]().

For details, see [Chrome Extension Capture](#2.2).

#### 3. Android APK Capture
A specialized pipeline for capturing traffic from Android applications. It automates the process of pulling an APK via ADB, patching it to bypass certificate pinning, and reinstalling it to route traffic through the Spectral proxy.

*   **Tooling**: Utilizes `adb.py` for device interaction [cli/commands/android/external_tools/adb.py]() and `patch.py` for APK modification.
*   **App Identification**: Uses `ForegroundAppPoller` to track which application is currently active on the device during capture [cli/commands/capture/proxy.py:50-57]().

For details, see [Android APK Capture](#2.3).

---

### Data Model and Persistence

All capture methods converge on the `CaptureBundle` format. This format is designed to be portable and mergeable.

**Diagram: Trace Lifecycle to Persistence**
```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Interceptor as "CaptureAddon / Extension"
    participant Normalizer as "flow_to_trace()"
    participant Storage as "CaptureBundle (.zip)"

    App->>Interceptor: HTTP Request/Response
    Interceptor->>Normalizer: raw flow data
    Note over Normalizer: maps to TraceMeta [cli/formats/capture_bundle.py:77]
    Normalizer->>Storage: Trace + Binary Payloads
    Note over Storage: stored in ~/.local/share/spectral/
```
Sources: [cli/commands/capture/_mitmproxy.py:35-79](), [cli/formats/capture_bundle.py:77-87](), [cli/commands/capture/types.py:59-69]()

#### Capture Bundle Format
The bundle is a ZIP file containing:
*   `manifest.json`: Metadata about the capture session [cli/formats/capture_bundle.py:31]().
*   `traces/`: Individual JSON files for trace metadata and `.bin` files for request/response bodies.
*   `timeline.json`: A chronological sequence of all events (traces, UI contexts, WebSocket messages) [cli/formats/capture_bundle.py:157-159]().

When multiple captures are combined, Spectral uses `merge_bundles` to deconflict IDs by applying a 3-digit capture index prefix (e.g., `t_0001` becomes `t_001_0001`) [cli/commands/capture/types.py:195-202]().

For details, see [Capture Bundle Format](#2.4).

### Summary Table: Capture Method Comparison

| Feature | MITM Proxy | WireGuard VPN | Chrome Extension | Android Pipeline |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Use** | Generic API traffic | Proxy-unaware apps | Web applications | Mobile apps |
| **UI Context** | No | No | Yes (Rich) | No |
| **Interception** | System Proxy | TUN Interface | DevTools Protocol | Patched APK + Proxy |
| **Auth Capture** | Yes | Yes | Yes | Yes |

Sources: [cli/commands/capture/proxy.py:188-209](), [cli/commands/capture/discover.py:52-69](), [extension/background/network.js:135-185](), [cli/commands/capture/types.py:59-69]()

---

