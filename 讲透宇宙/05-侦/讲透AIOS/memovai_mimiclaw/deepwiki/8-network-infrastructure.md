<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 8 Network Infrastructure · fetched 2026-11-16 -->

# Network Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/wifi/wifi_manager.c](main/wifi/wifi_manager.c)
- [main/wifi/wifi_manager.h](main/wifi/wifi_manager.h)

</details>



This document describes MimiClaw's network connectivity layer, including WiFi management, protocol support, and network-dependent service initialization. Network infrastructure enables communication with external APIs (LLM providers, search engines, messaging platforms) and provides local access through WebSocket and serial interfaces.

For WiFi connection management and retry strategies, see [WiFi Manager](#8.1). For proxy configuration in restricted networks, see [HTTP Proxy Support](#8.2). For firmware updates over the network, see [OTA Updates](#8.3).

## Overview

MimiClaw's network infrastructure runs entirely on the ESP32-S3's built-in WiFi radio and TCP/IP stack provided by ESP-IDF. The system requires internet connectivity for LLM API calls, web search, and messaging platform integration, but also supports local-only operation through the Serial CLI and WebSocket gateway.

All network operations use non-blocking I/O with FreeRTOS task synchronization. Network-dependent services remain dormant until a WiFi connection is established [main/wifi/wifi_manager.c:134-145](), while the Serial CLI operates independently of network status.

**Sources:** [main/wifi/wifi_manager.c:134-145](), [main/wifi/wifi_manager.h:21-26]()

## Network Stack Architecture

The network infrastructure consists of multiple protocol layers. The `wifi_manager` handles the station (STA) interface [main/wifi/wifi_manager.c:127-129](), while `http_proxy` provides an optional tunneling layer for HTTPS traffic.

### Code-to-System Mapping

The following diagram associates system components with their primary implementation files and logic:

```mermaid
graph TB
    subgraph "Application Logic (Core 1)"
        AGENT["agent_loop_task"]
    end
    
    subgraph "Network Services (Core 0)"
        WIFI["wifi_manager.c"]
        PROXY["http_proxy.c"]
        TLS["esp_tls"]
    end

    subgraph "External Connectivity"
        LLM["LLM API (Anthropic/OpenAI)"]
        SEARCH["Search API (Tavily/Brave)"]
    end

    AGENT -->|"proxy_conn_open()"| PROXY
    PROXY -->|"open_connect_tunnel()"| WIFI
    PROXY -->|"esp_tls_conn_new_sync()"| TLS
    TLS --> LLM
    TLS --> SEARCH
    WIFI -->|"esp_wifi_connect()"| WIFI_CHIP["ESP32-S3 Radio"]
```

**Sources:** [main/wifi/wifi_manager.c:40-41](), [main/wifi/wifi_manager.c:127-129]()

## Protocol Support

### HTTP/HTTPS and Proxy Tunneling

All external API communication uses HTTPS. For environments requiring a proxy, MimiClaw implements `HTTP CONNECT` and `SOCKS5` tunneling within the proxy subsystem.

| Feature | Implementation | File Reference |
|---------|----------------|----------------|
| **WiFi STA** | `wifi_manager_init` | [main/wifi/wifi_manager.c:74-91]() |
| **WiFi Start** | `wifi_manager_start` | [main/wifi/wifi_manager.c:93-132]() |
| **Wait Connection** | `wifi_manager_wait_connected` | [main/wifi/wifi_manager.c:134-145]() |
| **Status Check** | `wifi_manager_is_connected` | [main/wifi/wifi_manager.c:147-150]() |

**Sources:** [main/wifi/wifi_manager.c:74-150]()

## Connection Initialization Sequence

The system initializes the network stack in a specific sequence to ensure credentials and proxy settings are loaded before the radio starts.

```mermaid
sequenceDiagram
    participant APP as "app_main"
    participant WIFI as "wifi_manager"
    participant NVS as "nvs_flash"

    APP->>NVS: nvs_flash_init()
    APP->>WIFI: wifi_manager_init()
    WIFI->>WIFI: esp_netif_create_default_wifi_sta()
    WIFI->>WIFI: esp_wifi_init()
    APP->>WIFI: wifi_manager_start()
    WIFI->>NVS: Load MIMI_NVS_WIFI credentials
    WIFI->>WIFI: esp_wifi_start()
    WIFI-->>APP: WIFI_CONNECTED_BIT
```

**Sources:** [main/wifi/wifi_manager.c:74-132]()

## Network Configuration Management

Network settings follow MimiClaw's two-tier configuration system:

### Build-Time Configuration
Default values are defined in `mimi_config.h` and secrets in `mimi_secrets.h`. The `wifi_manager` falls back to these if NVS is empty [main/wifi/wifi_manager.c:111-117]().

### Runtime Configuration (NVS)
CLI commands modify NVS storage, taking priority over build-time values:

| Command | Logic | NVS Namespace |
|---------|-------|---------------|
| `wifi_set` | `wifi_manager_set_credentials` | `MIMI_NVS_WIFI` |

**Sources:** [main/wifi/wifi_manager.c:98-117](), [main/wifi/wifi_manager.c:157-167]()

## Reliability and Resilience

### Exponential Backoff
The `wifi_manager` implements a retry strategy for disconnections. It uses a base delay of `MIMI_WIFI_RETRY_BASE_MS` (usually 1s) and doubles it per attempt, capped at `MIMI_WIFI_RETRY_MAX_MS` (usually 30s) [main/wifi/wifi_manager.c:48-58]().

### Connection Monitoring
The system uses an Event Group (`s_wifi_event_group`) to signal connection status across tasks [main/wifi/wifi_manager.c:14-17](). Tasks can block on `wifi_manager_wait_connected` to ensure the network is ready before proceeding [main/wifi/wifi_manager.c:134-145]().

**Sources:** [main/wifi/wifi_manager.c:48-71](), [main/wifi/wifi_manager.c:134-145]()

## Network Diagnostics

The Serial CLI provides commands for diagnosing network status. The `wifi_manager_scan_and_print` function allows developers to see available access points and their signal strengths (RSSI) [main/wifi/wifi_manager.c:174-210]().

**Sources:** [main/wifi/wifi_manager.c:174-210]()

---

