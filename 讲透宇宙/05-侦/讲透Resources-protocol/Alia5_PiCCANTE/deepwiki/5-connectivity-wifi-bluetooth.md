<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 5 Connectivity (WiFi & Bluetooth) · fetched 2026-11-16 -->

# Connectivity (WiFi & Bluetooth)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/btstack_config.h](src/config/btstack_config.h)
- [src/config/lwipopts.h](src/config/lwipopts.h)
- [src/wifi/bt_spp/bt_spp.cpp](src/wifi/bt_spp/bt_spp.cpp)
- [src/wifi/bt_spp/bt_spp.hpp](src/wifi/bt_spp/bt_spp.hpp)
- [src/wifi/wifi.cpp](src/wifi/wifi.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of the wireless communication stack implemented on the Raspberry Pi Pico W within the PiCCANTE codebase. The firmware leverages the onboard Infineon CYW43439 wireless chip to provide both Wi-Fi connectivity (via `cyw43` and `lwIP` networking stack) and Classic Bluetooth (via `BTstack` supporting Serial Port Profile). 

The wireless stack exposes services such as an embedded HTTP web server, a network Telnet shell, and a Bluetooth SPP interface for wireless ELM327 command emulation and telemetry streaming. 

```mermaid
graph TD
    subgraph "Wireless Stack"
        A["cyw43_arch_init()"] --> B["piccante::wifi::wifi_task()"]
        B --> C["lwIP Network Stack"]
        B --> D["BTstack Bluetooth Stack"]
        C --> E["HTTP Server /api/"]
        C --> F["Telnet Server"]
        D --> G["piccante::bluetooth::bt_task()"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/wifi/wifi.cpp:65-115](), [src/config/lwipopts.h:10-25](), [src/wifi/bt_spp/bt_spp.hpp:26-31]()*

---

## Architecture Overview

The wireless subsystems run concurrently inside dedicated FreeRTOS tasks initialized during startup. Wi-Fi management and network services operate over `lwIP`, while Bluetooth Classic runs through `BTstack` configured via `btstack_config.h`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        W["src/wifi/wifi.cpp"] -->|Initializes| C["cyw43_arch"]
        W -->|Configures| L["src/config/lwipopts.h"]
        B["src/wifi/bt_spp/bt_spp.cpp"] -->|Configures| BC["src/config/btstack_config.h"]
        B -->|Registers SPP Service| SPP["spp_create_sdp_record()"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/wifi/wifi.cpp:65-114](), [src/config/lwipopts.h:1-111](), [src/config/btstack_config.h:1-94](), [src/wifi/bt_spp/bt_spp.cpp:170-203]()*

---

## 5.1. WiFi Station/AP & DHCP

Wi-Fi operations are managed centrally in `src/wifi/wifi.cpp`, which supports dual operational modes: `Mode::CLIENT` (Station mode connecting to an existing access point) and `Mode::ACCESS_POINT` (AP mode hosting its own network). Network parameters and TCP/IP options are defined globally via `lwipopts.h`. When running in Access Point mode, a built-in lightweight DHCP server (`dhcpserver.h`) handles IP address assignment for connected clients.

For details, see [WiFi Station/AP & DHCP](#5.1).

*Sources: [src/wifi/wifi.cpp:45-114](), [src/config/lwipopts.h:1-111]() *

---

## 5.2. Telnet Server

The Telnet server provides a remote interactive command shell over TCP connections. Built on top of `lwIP` raw or socket APIs, it manages client sessions asynchronously, handles Telnet option negotiation (IAC), and multiplexes output streams to pipe system logs, shell responses, and diagnostic data directly to connected network clients.

For details, see [Telnet Server](#5.2).

*Sources: [src/wifi/wifi.cpp:147-151]()*

---

## 5.3. Bluetooth SPP

Classic Bluetooth connectivity is implemented using `BTstack` inside `src/wifi/bt_spp/bt_spp.cpp`. It registers an RFCOMM service and an SDP record identifying the device as "PiCCANTE ELM327" (`src/wifi/bt_spp/bt_spp.cpp:170-203`). A dedicated FreeRTOS task handles packet event callbacks, transmission buffering via `out::base_sink` (`src/wifi/bt_spp/bt_spp.cpp:205-224`), and flow control to prevent shared bus overruns on the CYW43 interface (`src/config/btstack_config.h:56-68`).

For details, see [Bluetooth SPP](#5.3).

*Sources: [src/wifi/bt_spp/bt_spp.cpp:1-233](), [src/config/btstack_config.h:31-75]() *

---

