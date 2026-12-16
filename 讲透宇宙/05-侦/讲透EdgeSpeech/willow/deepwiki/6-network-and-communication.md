<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 6 Network and Communication · fetched 2026-11-25 -->

# Network and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/net/ethernet.c](main/net/ethernet.c)
- [main/network.c](main/network.c)
- [main/network.h](main/network.h)
- [main/ui.c](main/ui.c)
- [main/was.c](main/was.c)
- [main/was.h](main/was.h)

</details>



This document covers Willow's network connectivity, server communication protocols, and integration with external services. The network and communication system enables Willow to connect to WiFi or Ethernet networks, communicate with the Willow Application Server (WAS) via WebSocket, and integrate with external automation platforms.

For hardware-level peripheral management including I2C and GPIO configuration, see [Hardware and Peripherals](#7). For audio streaming and speech recognition server communication, see [Audio System](#4).

## Network Connectivity Architecture

Willow supports both WiFi and Ethernet connectivity through a unified network interface abstraction. The system automatically handles network initialization, IP configuration, and maintains persistent connections.

```mermaid
graph TB
    subgraph "Network Interfaces"
        WiFi["init_wifi()"]
        Ethernet["init_ethernet()"]
    end
    
    subgraph "Network Stack"
        NETIF["esp_netif_t *hdl_netif"]
        IP_HANDLER["hdlr_ev_ip()"]
        WIFI_HANDLER["hdlr_ev_wifi()"]
        ETH_HANDLER["eth_event_handler()"]
    end
    
    subgraph "Network Services"
        SNTP["SNTP Client<br/>init_sntp()"]
        HOSTNAME["set_hostname()<br/>willow-MACADDR"]
        MAC["get_mac_address()"]
    end
    
    WiFi --> NETIF
    Ethernet --> NETIF
    NETIF --> IP_HANDLER
    WiFi --> WIFI_HANDLER
    Ethernet --> ETH_HANDLER
    
    IP_HANDLER --> SNTP
    NETIF --> HOSTNAME
    WiFi --> MAC
```

Sources: [main/network.c:164-253](), [main/net/ethernet.c:80-192](), [main/network.h:1-6]()

### WiFi Configuration

WiFi connectivity uses ESP-IDF's WiFi station mode with advanced features including BTM (BSS Transition Management), MBO (Multiband Operation), and automatic channel scanning for optimal AP selection.

| Configuration | Default Value | Purpose |
|--------------|---------------|---------|
| `btm_enabled` | 1 | Enable BSS Transition Management |
| `failure_retry_cnt` | 3 | Connection retry attempts |
| `mbo_enabled` | 1 | Enable Multiband Operation |
| `scan_method` | `WIFI_ALL_CHANNEL_SCAN` | Comprehensive channel scanning |
| `sort_method` | `WIFI_CONNECT_AP_BY_SIGNAL` | Connect to strongest signal |
| `authmode` | `WIFI_AUTH_WPA2_PSK` | Minimum security threshold |

Sources: [main/network.c:205-217]()

### Ethernet Configuration

Ethernet support uses the W5500 SPI-to-Ethernet controller with dedicated GPIO pins and SPI bus configuration. The system supports full-duplex communication at 36 MHz SPI clock speed.

```mermaid
graph LR
    subgraph "W5500 Hardware"
        W5500["W5500 Controller"]
        SPI_PINS["SPI Pins<br/>CS: 10, INT: 14<br/>RST: 9, MISO: 13<br/>MOSI: 11, SCLK: 12"]
    end
    
    subgraph "ESP32 SPI Bus"
        SPI_BUS["SPI Bus 2<br/>36MHz Clock"]
        SPI_DEVICE["spi_device_handle_t"]
    end
    
    subgraph "Ethernet Driver"
        MAC_CONFIG["eth_mac_config_t"]
        PHY_CONFIG["eth_phy_config_t"]
        ETH_HANDLE["esp_eth_handle_t"]
    end
    
    W5500 --> SPI_PINS
    SPI_PINS --> SPI_BUS
    SPI_BUS --> SPI_DEVICE
    SPI_DEVICE --> MAC_CONFIG
    MAC_CONFIG --> ETH_HANDLE
    PHY_CONFIG --> ETH_HANDLE
```

Sources: [main/net/ethernet.c:13-29](), [main/net/ethernet.c:114-156]()

## WAS Integration

The Willow Application Server (WAS) integration provides real-time bidirectional communication via WebSocket protocol. This enables voice command processing, device management, configuration updates, and notification delivery.

### WebSocket Client Architecture

```mermaid
graph TB
    subgraph "WebSocket Client"
        WS_CLIENT["esp_websocket_client_handle_t hdl_wc"]
        WS_CONFIG["esp_websocket_client_config_t<br/>buffer_size: 4096<br/>reconnect_timeout_ms: 10000<br/>task_stack: 6144"]
        WS_EVENTS["cb_ws_event()<br/>Event Handler"]
    end
    
    subgraph "Message Processing"
        JSON_PARSER["cJSON Parser"]
        WAKE_RESULT["wake_result Handler"]
        COMMAND_RESULT["result Handler"]
        CONFIG_UPDATE["config Handler"]
        NVS_UPDATE["nvs Handler"]
        COMMANDS["cmd Handler<br/>notify, identify, ota_start, restart"]
    end
    
    subgraph "WAS Protocol"
        HELLO_GOODBYE["send_hello_goodbye()<br/>Device Registration"]
        WAKE_MSGS["send_wake_start()<br/>send_wake_end()"]
        ENDPOINT_RELAY["was_send_endpoint()<br/>External Service Relay"]
        CONFIG_REQUEST["request_config()"]
    end
    
    WS_CLIENT --> WS_EVENTS
    WS_EVENTS --> JSON_PARSER
    JSON_PARSER --> WAKE_RESULT
    JSON_PARSER --> COMMAND_RESULT
    JSON_PARSER --> CONFIG_UPDATE
    JSON_PARSER --> NVS_UPDATE
    JSON_PARSER --> COMMANDS
    
    WS_CLIENT --> HELLO_GOODBYE
    WS_CLIENT --> WAKE_MSGS
    WS_CLIENT --> ENDPOINT_RELAY
    WS_CLIENT --> CONFIG_REQUEST
```

Sources: [main/was.c:48-351](), [main/was.c:382-421](), [main/was.h:1-9]()

### WAS Message Types

The WebSocket communication handles multiple message types for different system functions:

| Message Type | Direction | Purpose | Handler Function |
|-------------|-----------|---------|------------------|
| `hello`/`goodbye` | Device → WAS | Device registration/deregistration | `send_hello_goodbye()` |
| `wake_start`/`wake_end` | Device → WAS | Multi-device wake coordination | `send_wake_start()`, `send_wake_end()` |
| `wake_result` | WAS → Device | Wake word arbitration result | Event handler line 74-88 |
| `result` | WAS → Device | Command execution result | Event handler line 90-117 |
| `config` | WAS → Device | Configuration updates | Event handler line 119-126 |
| `nvs` | WAS → Device | Network credential updates | Event handler line 128-200 |
| `cmd` | WAS → Device | Remote commands | Event handler line 202-333 |
| `endpoint` | Device → WAS | External service integration | `was_send_endpoint()` |

Sources: [main/was.c:514-570](), [main/was.c:444-484]()

## External Service Integration

Willow integrates with external automation platforms and services through the WAS server as a relay. The `was_send_endpoint()` function enables communication with Home Assistant, REST APIs, and other services.

```mermaid
graph LR
    subgraph "Willow Device"
        VOICE_CMD["Voice Command"]
        ENDPOINT_FUNC["was_send_endpoint()"]
        WS_CLIENT_INT["WebSocket Client"]
    end
    
    subgraph "WAS Server"
        WS_SERVER["WebSocket Server"]
        ENDPOINT_ROUTER["Endpoint Router"]
    end
    
    subgraph "External Services"
        HASS["Home Assistant<br/>WebSocket/REST"]
        REST_API["REST APIs<br/>HTTP"]
        OPENHAB["OpenHAB<br/>HTTP"]
        CUSTOM["Custom Endpoints"]
    end
    
    VOICE_CMD --> ENDPOINT_FUNC
    ENDPOINT_FUNC --> WS_CLIENT_INT
    WS_CLIENT_INT --> WS_SERVER
    WS_SERVER --> ENDPOINT_ROUTER
    ENDPOINT_ROUTER --> HASS
    ENDPOINT_ROUTER --> REST_API
    ENDPOINT_ROUTER --> OPENHAB
    ENDPOINT_ROUTER --> CUSTOM
```

Sources: [main/was.c:444-484]()

## Time Synchronization

Network time synchronization uses SNTP (Simple Network Time Protocol) to maintain accurate system time. The implementation supports both DHCP-provided NTP servers and manually configured hosts.

```mermaid
graph TB
    subgraph "SNTP Configuration"
        SNTP_CONFIG["esp_sntp_config_t<br/>sync_cb: cb_sntp"]
        NTP_SOURCE["NTP Source Selection"]
        DHCP_NTP["DHCP NTP Servers<br/>esp_sntp_servermode_dhcp()"]
        MANUAL_NTP["Manual NTP Host<br/>esp_sntp_setservername()"]
    end
    
    subgraph "Time Management"
        TIMEZONE["Timezone Configuration<br/>setenv('TZ')"]
        TIME_SYNC["cb_sntp()<br/>Sync Callback"]
        NTP_SERVERS["CONFIG_LWIP_SNTP_MAX_SERVERS"]
    end
    
    NTP_SOURCE --> DHCP_NTP
    NTP_SOURCE --> MANUAL_NTP
    SNTP_CONFIG --> TIME_SYNC
    TIMEZONE --> TIME_SYNC
    TIME_SYNC --> NTP_SERVERS
```

The default configuration uses `pool.ntp.org` as the NTP host with timezone `CST6CDT,M3.2.0,M11.1.0` (Central Time with DST transitions).

Sources: [main/network.c:79-117](), [main/network.c:35-50]()

## Notification System

The WAS integration includes a comprehensive notification system that handles audio playback, display updates, and device control for remote notifications and alerts.

```mermaid
graph TB
    subgraph "Notification Data Structure"
        NOTIFY_DATA["struct notify_data<br/>id, audio_url, text<br/>backlight, volume, repeat"]
    end
    
    subgraph "Notification Processing"
        NOTIFY_CMD["'notify' Command Handler"]
        NOTIFY_TASK["notify_task()<br/>FreeRTOS Task"]
        NOTIFY_ACTIVE["notify_active<br/>Global State"]
    end
    
    subgraph "Notification Actions"
        AUDIO_PLAY["Audio Playback<br/>esp_audio_sync_play()"]
        DISPLAY_UPDATE["Display Updates<br/>LVGL UI"]
        BACKLIGHT_STROBE["Backlight Strobe<br/>display_backlight_strobe_task"]
        CANCEL_BTN["Cancel Button<br/>cb_btn_cancel_notify()"]
    end
    
    NOTIFY_CMD --> NOTIFY_DATA
    NOTIFY_DATA --> NOTIFY_TASK
    NOTIFY_TASK --> NOTIFY_ACTIVE
    NOTIFY_TASK --> AUDIO_PLAY
    NOTIFY_TASK --> DISPLAY_UPDATE
    NOTIFY_TASK --> BACKLIGHT_STROBE
    NOTIFY_TASK --> CANCEL_BTN
```

Sources: [main/was.c:33-43](), [main/was.c:205-304](), [main/was.c:650-764]()

## Network Status Management

Network connectivity status is tracked through event handlers and reflected in the user interface. Connection state changes trigger appropriate UI updates and system responses.

| Network Event | Handler Function | UI Response |
|--------------|------------------|-------------|
| WiFi Connected | `hdlr_ev_wifi()` | Log connection details |
| WiFi Disconnected | `hdlr_ev_wifi()` | Auto-reconnect if not restarting |
| IP Obtained | `hdlr_ev_ip()` | Set connected bit, start SNTP |
| Ethernet Link Up | `eth_event_handler()` | Log MAC address |
| Ethernet IP | `got_ip_event_handler()` | Log IP configuration |

The system maintains persistent connections and automatically handles reconnection scenarios, ensuring robust network connectivity for voice assistant functionality.

Sources: [main/network.c:119-161](), [main/net/ethernet.c:41-78]()

---

