<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 7 Web UI & Server Infrastructure · fetched 2026-11-16 -->

# Web UI & Server Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Servers/DnsServer.cpp](src/Servers/DnsServer.cpp)
- [src/Servers/DnsServer.h](src/Servers/DnsServer.h)
- [src/Servers/HttpServer.cpp](src/Servers/HttpServer.cpp)
- [src/Servers/HttpServer.h](src/Servers/HttpServer.h)
- [src/Servers/WebSocketServer.cpp](src/Servers/WebSocketServer.cpp)
- [src/Servers/WebSocketServer.h](src/Servers/WebSocketServer.h)
- [src/States/GlobalState.h](src/States/GlobalState.h)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



The ESP32 Bit Pirate provides a comprehensive browser-based interface that mirrors the hardware's CLI capabilities while adding advanced features like file management and AI-assisted command generation. This infrastructure is powered by a multi-server stack running on the ESP32-S3, providing real-time terminal interaction via WebSockets and a RESTful API for file operations over HTTP.

### System Overview

The server infrastructure is built upon the ESP-IDF `httpd` component, shared between the `HttpServer` and `WebSocketServer` classes [src/Servers/WebSocketServer.cpp:6-7](). This architecture allows the device to serve static frontend assets, handle binary file transfers, and maintain a persistent full-duplex terminal session simultaneously.

#### Infrastructure Components

| Component | Responsibility | Key Entities |
|:---|:---|:---|
| **HTTP Server** | Serves Web UI assets and provides a REST API for LittleFS management. | `HttpServer`, `LittleFsService` |
| **WebSocket Server** | Relays real-time terminal I/O between the browser and the CLI engine. | `WebSocketServer`, `ITerminalView` |
| **DNS Server** | Handles captive portal redirection when in Access Point mode. | `DnsServer`, `DNSServer` |
| **Web UI** | Single-page application (SPA) providing the terminal emulator and file panel. | `index_html`, `scripts_js`, `style_css` |
| **Pirate Assistant** | AI integration using Gemini API for natural language to CLI translation. | `GEMINI_TRANSLATOR_CONTEXT` |

### Code-to-System Mapping

The following diagram illustrates the relationship between the C++ server classes and the frontend assets they serve.

**Server-Frontend Entity Mapping**
```mermaid
graph TD
    subgraph "ESP32 Firmware (C++)"
        DP["DependencyProvider"] --> HS["HttpServer"]
        DP --> WS["WebSocketServer"]
        HS --> LFS["LittleFsService"]
        WS --> BUF["std::deque&lt;char&gt; buffer"]
    end

    subgraph "Web UI Assets (webui/)"
        INDEX["index.h (index_html)"]
        JS["scripts.h (scripts_js)"]
        CSS["style.h (style_css)"]
    end

    HS -- "serves /" --> INDEX
    HS -- "serves /scripts.js" --> JS
    HS -- "serves /style.css" --> CSS
    WS -- "WebSocket /ws" --> JS
    HS -- "REST API /littlefs/*" --> LFS

    Sources: [src/Servers/HttpServer.cpp:3-35](), [src/Servers/WebSocketServer.h:25-27](), [webui/index.h:3-5]()
```

### HTTP & WebSocket Servers

The `HttpServer` manages the lifecycle of the Web UI and file operations. It includes a captive portal mechanism that redirects all unknown DNS requests to the root page when the device is in AP mode [src/Servers/HttpServer.cpp:87-106](). The `WebSocketServer` handles terminal data, utilizing a `std::deque` buffer to bridge the asynchronous nature of network packets with the synchronous requirements of the CLI engine's character input [src/Servers/WebSocketServer.cpp:65-81]().

**Key Features:**
*   **Static Asset Inlining:** HTML, CSS, and JS are stored as raw literals in header files to simplify the build process and ensure UI availability without external dependencies [webui/index.h:3]().
*   **LittleFS REST API:** Endpoints for listing (`/littlefs/list`), uploading (`/littlefs/upload`), and deleting (`/littlefs/delete`) files [src/Servers/HttpServer.cpp:41-71]().
*   **Echo Filtering:** A client-side mechanism in `scripts.js` that prevents local echoes from cluttering the terminal output [webui/scripts.h:15]().

For detailed implementation of the routing and relay logic, see **[HTTP & WebSocket Servers](#7.1)**.

### Web UI Frontend & Pirate Assistant

The frontend is a lightweight terminal emulator built with standard web technologies. It features a responsive design for mobile devices (like the M5 Cardputer) and a "Pirate Assistant" panel. The Assistant leverages the Google Gemini API to translate natural language prompts (e.g., "I want to read an I2C EEPROM") into specific firmware command sequences [webui/scripts.h:17-46]().

**Interaction Flow**
```mermaid
sequenceDiagram
    participant User
    participant UI as WebUI (Browser)
    participant AI as Gemini API
    participant ESP as ESP32-S3

    User->>UI: Enters natural language prompt
    UI->>AI: Sends prompt + GEMINI_TRANSLATOR_CONTEXT
    AI-->>UI: Returns JSON { "commands": [...] }
    UI->>User: Displays suggested commands
    User->>UI: Clicks "Send"
    UI->>ESP: WebSocket: "mode I2C || scan"
    ESP-->>UI: Terminal output (ANSI)
    UI->>User: Renders green terminal text

    Sources: [webui/scripts.h:17-52](), [webui/index.h:61-83](), [src/Servers/WebSocketServer.cpp:83-98]()
```

**Key Frontend Modules:**
*   **Terminal Emulator:** Handles ANSI color codes and scrollback history [webui/style.h:96-116]().
*   **File Manager:** A drag-and-drop interface for managing files stored on the internal LittleFS partition [webui/index.h:116-141]().
*   **AI Integration:** A prompt-engineered context that constrains the AI to output only valid firmware commands and safety notes [webui/scripts.h:104-121]().

For details on the frontend architecture and AI prompt engineering, see **[Web UI Frontend & Pirate Assistant](#7.2)**.

### Configuration & State

The server infrastructure relies on `GlobalState` for network credentials and IP configuration. By default, the Access Point uses the SSID `ESP32-Bit-Pirate` and password `readytoboard` [src/States/GlobalState.h:34-35]().

*   **IP Address:** Defaults to `0.0.0.0` until the network interface is initialized [src/States/GlobalState.h:43]().
*   **Terminal Mode:** The system can toggle between `SerialPort` and `WebTerminal` modes via `TerminalTypeEnum` [src/States/GlobalState.h:47]().

Sources: [src/Servers/HttpServer.cpp](), [src/Servers/WebSocketServer.cpp](), [src/Servers/DnsServer.cpp](), [src/States/GlobalState.h](), [webui/scripts.h](), [webui/index.h]()

---

