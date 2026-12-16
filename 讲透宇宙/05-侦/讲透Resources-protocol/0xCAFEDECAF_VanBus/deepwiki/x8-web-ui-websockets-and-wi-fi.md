<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page Web UI, WebSockets and Wi-Fi · fetched 2026-11-16 -->

# Web UI, WebSockets and Wi-Fi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/compile.yml](.github/workflows/compile.yml)
- [examples/LiveWebPage/Config.h](examples/LiveWebPage/Config.h)
- [examples/LiveWebPage/LiveWebPage.ino](examples/LiveWebPage/LiveWebPage.ino)
- [examples/LiveWebPage/Wifi.ino](examples/LiveWebPage/Wifi.ino)

</details>



This page details the implementation of the web user interface, WebSocket communication, and Wi-Fi connectivity within the `LiveWebPage` example sketch. It covers how the embedded HTML/JavaScript page is served, how real-time data updates are pushed via WebSockets, the structure of the client-side JavaScript for DOM manipulation, the HTTP endpoints provided by the web server, and the Wi-Fi connection setup.

## Embedded Web UI

The `LiveWebPage` example serves a web page directly from the ESP8266/ESP32 device. The entire HTML and JavaScript content is embedded as a C-style string literal in `webpage[] PROGMEM` [examples/LiveWebPage/LiveWebPage.ino:124-172](). This approach allows the web server to serve the UI without needing an external file system.

The web page includes:
*   **HTML Structure**: Defines the basic layout for displaying VAN bus data.
*   **JavaScript Logic**: Handles WebSocket communication and dynamic updates to the HTML Document Object Model (DOM).
*   **jQuery**: The page uses jQuery, which is loaded from `https://ajax.googleapis.com/ajax/libs/jquery/3.5.1/jquery.min.js` [examples/LiveWebPage/LiveWebPage.ino:48-51]().

### FancyWebSocket

A custom JavaScript class named `FancyWebSocket` is implemented to manage the WebSocket connection [examples/LiveWebPage/LiveWebPage.ino:132-164](). This class provides a simplified API for binding event handlers to WebSocket events (`open`, `close`, and custom events dispatched from incoming messages).

**`FancyWebSocket` Key Features:**
*   **Event Binding**: The `bind(event_name, callback)` method allows registering callback functions for specific events [examples/LiveWebPage/LiveWebPage.ino:138-143]().
*   **Message Dispatching**: The `conn.onmessage` handler parses incoming JSON messages, extracts an `event` field, and dispatches the `data` to registered callbacks for that event [examples/LiveWebPage/LiveWebPage.ino:147-150]().
*   **Connection State**: `onopen` and `onclose` handlers dispatch `open` and `close` events respectively [examples/LiveWebPage/LiveWebPage.ino:153-154]().

### DOM Updates with `writeToDom`

The `writeToDom` JavaScript function is responsible for updating the HTML elements on the page with incoming data [examples/LiveWebPage/LiveWebPage.ino:169-172](). It iterates through the properties of a JSON object received via WebSocket. For each property, it attempts to find an HTML element with an `id` matching the property name and updates its `innerHTML` with the corresponding value. This mechanism allows for dynamic, real-time display of VAN bus data.

Sources:
*   [examples/LiveWebPage/LiveWebPage.ino:124-172]()

## WebSockets for Live Data

The `LiveWebPage` sketch uses WebSockets to provide a "live" update experience for the web page. Data parsed from the VAN bus is converted into JSON format and sent over a WebSocket connection to the client-side JavaScript, which then updates the DOM.

### WebSocket Server Setup

The WebSocket server is initialized using the `WebSocketsServer` library [examples/LiveWebPage/LiveWebPage.ino:69-72](). The server listens on port 81 [examples/LiveWebPage/LiveWebPage.ino:167]().

### Data Flow

1.  **VAN Packet Reception**: The `VanBusRx` library receives VAN bus packets.
2.  **JSON Conversion**: Received packets are converted into JSON strings by the `PacketToJson.ino` module (as described in [3.4.1 Packet-to-JSON Conversion and Filtering]()). The `jsonBuffer` [examples/LiveWebPage/LiveWebPage.ino:115-116]() is used for this purpose.
3.  **WebSocket Transmission**: The generated JSON string is sent to all connected WebSocket clients. The client-side `FancyWebSocket` receives this JSON.
4.  **Client-Side Update**: The `FancyWebSocket` dispatches the JSON data, which is then processed by `writeToDom` to update the web page.

### WebSocket Library Compatibility

The sketch supports two WebSocket libraries:
*   "WebSockets" by Markus Sattler (`WebSocketsServer.h`) [examples/LiveWebPage/LiveWebPage.ino:69]()
*   "WebSockets_Generic" by Markus Sattler and Khoi Hoang (`WebSocketsServer_Generic.h`) [examples/LiveWebPage/LiveWebPage.ino:72]()

The `compile.yml` GitHub Actions workflow [/.github/workflows/compile.yml:32-48]() ensures compatibility across different ESP32 board package versions, specifically noting limitations for `esp32:esp32@1.0.6` with `WebSockets` library versions above 2.4.0 [examples/LiveWebPage/LiveWebPage.ino:83-87]().

Sources:
*   [examples/LiveWebPage/LiveWebPage.ino:69-72]()
*   [examples/LiveWebPage/LiveWebPage.ino:83-87]()
*   [examples/LiveWebPage/LiveWebPage.ino:115-116]()
*   [examples/LiveWebPage/LiveWebPage.ino:167]()
*   [/.github/workflows/compile.yml:32-48]()

## HTTP Endpoints

The `LiveWebPage` sketch implements a basic web server to serve the main HTML page and potentially other content. It uses either `WebServer` for ESP32 or `ESP8266WebServer` for ESP8266 [examples/LiveWebPage/LiveWebPage.ino:74-78]().

### Web Server Initialization

An instance of `WebServer` or `ESP8266WebServer` named `webServer` is created [examples/LiveWebPage/LiveWebPage.ino:118-121]().

### Root Endpoint (`/`)

The root endpoint (`/`) serves the main web page. When a client requests the root URL, the `webpage[] PROGMEM` content is sent as the HTTP response.

### `/dumpOnly` Endpoint

This endpoint is not explicitly shown in the provided `LiveWebPage.ino` snippet, but typically such an endpoint would be used to provide a raw data dump, perhaps in JSON format, without the full HTML UI. This could be useful for debugging or for other applications to consume the data directly.

### Web Server Request Handling Diagram

```mermaid
graph TD
    A[Client Browser] -- HTTP GET / --> B(ESP Web Server)
    B -- Serve webpage[] PROGMEM --> A
    A -- WebSocket Connection ws://hostname:81/ --> C(ESP WebSocket Server)
    D[VAN Bus] --> E(VanBusRx)
    E -- Packet Received --> F(PacketToJson)
    F -- JSON String --> C
    C -- WebSocket Message --> A
    A -- writeToDom() --> G[Web Page DOM]
```
**Diagram 1: Web UI and WebSocket Data Flow**

Sources:
*   [examples/LiveWebPage/LiveWebPage.ino:74-78]()
*   [examples/LiveWebPage/LiveWebPage.ino:118-121]()

## Wi-Fi Connectivity

The `LiveWebPage` example requires Wi-Fi connectivity to host the web server and WebSocket server. The Wi-Fi configuration is managed by `Wifi.ino` and `Config.h`.

### Wi-Fi Configuration (`Config.h`)

The `Config.h` file defines essential Wi-Fi parameters:
*   `HOST_NAME`: The hostname for the ESP device (e.g., "MyCarLive") [examples/LiveWebPage/Config.h:13]().
*   `WIFI_SSID`: The SSID of the Wi-Fi network to connect to [examples/LiveWebPage/Config.h:15]().
*   `WIFI_PASSWORD`: The password for the Wi-Fi network [examples/LiveWebPage/Config.h:16]().
*   `USE_DHCP`: A macro to enable DHCP. If commented out, a static IP configuration is used [examples/LiveWebPage/Config.h:19]().
*   **Static IP Configuration**: If `USE_DHCP` is not defined, `IP_ADDR`, `IP_GATEWAY`, and `IP_SUBNET` can be configured, with options for Windows ICS or Android hotspots [examples/LiveWebPage/Config.h:30-48]().
*   `WifiConfig()`: An inline function that applies the static IP configuration using `WiFi.config()` if DHCP is not used [examples/LiveWebPage/Config.h:53-62]().

### Wi-Fi Connection Setup (`Wifi.ino`)

The `SetupWifi()` function in `Wifi.ino` handles the Wi-Fi connection process:
1.  **Hostname Setting**: Sets the device hostname using `WiFi.hostname(GetHostname())` [examples/LiveWebPage/Wifi.ino:18]().
2.  **Sleep Mode**: Disables Wi-Fi sleep mode (`WIFI_PS_NONE` for ESP32, `NONE_SLEEP_T` for ESP8266) to potentially reduce jitter on bit timings [examples/LiveWebPage/Wifi.ino:21-24]().
3.  **Station Mode**: Sets Wi-Fi mode to `WIFI_STA` (station mode) to connect to an existing network [examples/LiveWebPage/Wifi.ino:27]().
4.  **Disconnect/Persistent**: Calls `WiFi.disconnect()` and `WiFi.persistent(false)` for reliable connection behavior [examples/LiveWebPage/Wifi.ino:28-29]().
5.  **Auto-Reconnect**: Configures `WiFi.setAutoConnect(true)` (or `WiFi.setAutoReconnect(true)` for ESP32 Arduino Core v3.0.0+) [examples/LiveWebPage/Wifi.ino:30-38]().
6.  **PHY Mode/Output Power (ESP8266)**: Sets `WIFI_PHY_MODE_11N` and `WiFi.setOutputPower(20.5)` for ESP8266 [examples/LiveWebPage/Wifi.ino:40-43]().
7.  **Connection Attempt**: Initiates the connection with `WiFi.begin(ssid, password)` and waits until `WL_CONNECTED` status is achieved [examples/LiveWebPage/Wifi.ino:47-53]().
8.  **RSSI Reporting**: Prints the Wi-Fi signal strength (RSSI) to the serial monitor [examples/LiveWebPage/Wifi.ino:56]().

**Impact of Wi-Fi on VAN Bus**: The documentation notes that using Wi-Fi can detrimentally affect the VAN bus packet CRC error rate, increasing it from ~0.006% to 0.1% or more due to varying interrupt latency [examples/LiveWebPage/Wifi.ino:45-47]().

### Wi-Fi Connection Flow Diagram

```mermaid
graph TD
    A[Start SetupWifi()] --> B{Is USE_DHCP defined?};
    B -- No --> C[Call WifiConfig() for static IP];
    B -- Yes --> D[No static IP config];
    C --> E[Set WiFi.hostname(HOST_NAME)];
    D --> E;
    E --> F[Set WiFi sleep mode to NONE];
    F --> G[Set WiFi.mode(WIFI_STA)];
    G --> H[WiFi.disconnect() & WiFi.persistent(false)];
    H --> I[Set WiFi.setAutoConnect(true)];
    I --> J[WiFi.begin(WIFI_SSID, WIFI_PASSWORD)];
    J --> K{Is WiFi.status() == WL_CONNECTED?};
    K -- No --> L[Delay 500ms, print ".", loop];
    L --> K;
    K -- Yes --> M[Print "OK", RSSI];
    M --> N[End SetupWifi()];
```
**Diagram 2: Wi-Fi Connection Setup Process**

Sources:
*   [examples/LiveWebPage/Config.h:13]()
*   [examples/LiveWebPage/Config.h:15]()
*   [examples/LiveWebPage/Config.h:16]()
*   [examples/LiveWebPage/Config.h:19]()
*   [examples/LiveWebPage/Config.h:30-48]()
*   [examples/LiveWebPage/Config.h:53-62]()
*   [examples/LiveWebPage/Wifi.ino:18]()
*   [examples/LiveWebPage/Wifi.ino:21-24]()
*   [examples/LiveWebPage/Wifi.ino:27]()
*   [examples/LiveWebPage/Wifi.ino:28-29]()
*   [examples/LiveWebPage/Wifi.ino:30-38]()
*   [examples/LiveWebPage/Wifi.ino:40-43]()
*   [examples/LiveWebPage/Wifi.ino:45-47]()
*   [examples/LiveWebPage/Wifi.ino:47-53]()
*   [examples/LiveWebPage/Wifi.ino:56]()

---

