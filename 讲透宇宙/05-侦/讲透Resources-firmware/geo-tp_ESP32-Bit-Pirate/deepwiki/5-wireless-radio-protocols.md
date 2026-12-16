<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 5 Wireless & Radio Protocols · fetched 2026-11-16 -->

# Wireless & Radio Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/bit_pirate_uart.gif](images/bit_pirate_uart.gif)
- [images/bus_pirate_wiki.png](images/bus_pirate_wiki.png)
- [images/flasher.jpg](images/flasher.jpg)
- [images/m5sticks3.jpg](images/m5sticks3.jpg)
- [images/m5sticks3_s.jpg](images/m5sticks3_s.jpg)
- [images/pirate_assistant.gif](images/pirate_assistant.gif)
- [images/standalonemode_s.png](images/standalonemode_s.png)
- [images/t_displays3.jpg](images/t_displays3.jpg)
- [images/t_displays3_s.jpg](images/t_displays3_s.jpg)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)

</details>



The **ESP32 Bit Pirate** leverages the ESP32-S3's native wireless capabilities and external hardware modules to interact with a vast range of radio frequencies and protocols. This system allows for sniffing, analyzing, transmitting, and emulating various wireless signals across Sub-GHz, 2.4GHz (Wi-Fi, Bluetooth, NRF24), RFID/NFC, and Cellular bands.

## Architecture Overview

Wireless operations are managed by specific **Controllers** that interface with specialized **Services**. These services often wrap low-level hardware drivers (like the CC1101 SPI driver or the native ESP32 Wi-Fi stack) to provide high-level hacking tools such as deauthentication, signal replay, and packet sniffing.

### Wireless System Mapping
The following diagram bridges the high-level wireless features to the specific classes and files implementing them.

**Wireless Entity to Code Mapping**
```mermaid
graph TD
    subgraph "Radio Controllers"
        WC["WifiController"]
        BC["BluetoothController"]
        SGC["SubGhzController"]
        RC["RfidController"]
        RF24["Rf24Controller"]
        CC["CellController"]
    end

    subgraph "Core Services"
        WS["WifiService"]
        BS["BluetoothService"]
        SGS["SubGhzService"]
        RS["RfidService"]
        RF24S["Rf24Service"]
        CS["CellService"]
    end

    WC --> WS
    BC --> BS
    SGC --> SGS
    RC --> RS
    RF24 --> RF24S
    CC --> CS

    WS --- f1["src/Services/WifiService.cpp"]
    BS --- f2["src/Services/BluetoothService.cpp"]
    SGS --- f3["src/Services/SubGhzService.cpp"]
    RS --- f4["src/Services/RfidService.cpp"]
    CS --- f5["src/Services/CellService.cpp"]
```
Sources: [src/Providers/DependencyProvider.h:134-154](), [src/Providers/DependencyProvider.cpp:91-115]()

---

## Supported Protocol Modes

### 5.1 Sub-GHz (CC1101)
Utilizes the CC1101 transceiver via SPI to interact with frequencies below 1GHz (315MHz, 433MHz, 868MHz, 915MHz). It supports OOK/FSK modulation, RMT-based signal capture, and raw replay.
*   **Key Capabilities:** Frequency scanning, waterfall visualization, jamming, and `.sub` file management.
*   **Details:** See [Sub-GHz (CC1101)](#5.1).
*   **Source:** [src/Controllers/SubGhzController.h](), [src/Services/SubGhzService.h]()

### 5.2 Wi-Fi
Leverages the ESP32-S3 internal radio for 2.4GHz operations. It supports standard Station (STA) and Access Point (AP) modes, as well as offensive security features.
*   **Key Capabilities:** Deauth attacks, beacon spamming, passive sniffing, and NAT repeater functionality.
*   **Details:** See [Wi-Fi](#5.2).
*   **Source:** [src/Controllers/WifiController.h](), [src/Services/WifiService.h]()

### 5.3 Network Utilities
A suite of tools for interacting with IP-based networks over Wi-Fi or Ethernet.
*   **Key Capabilities:** ICMP Ping, TCP/UDP port scanning (Nmap-style), HTTP/HTTPS requests, and raw Netcat sockets.
*   **Details:** See [Network Utilities (Ping, Nmap, HTTP, Netcat)](#5.3).
*   **Source:** [src/Services/HttpService.h](), [src/Services/TelnetService.h]()

### 5.4 Bluetooth (BLE HID & Sniffing)
Supports Bluetooth Low Energy (BLE) for device discovery and human interface device (HID) emulation.
*   **Key Capabilities:** BLE HID keyboard/mouse server, advertisement sniffing, and MAC spoofing.
*   **Details:** See [Bluetooth (BLE HID & Sniffing)](#5.4).
*   **Source:** [src/Controllers/BluetoothController.h](), [src/Services/BluetoothService.h]()

### 5.5 Infrared
Uses IR LEDs and receivers to interact with consumer electronics.
*   **Key Capabilities:** Decoding 80+ protocols, raw signal recording/replay, and the "Device-B-Gone" universal remote.
*   **Details:** See [Infrared](#5.5).
*   **Source:** [src/Controllers/InfraredController.h](), [src/Services/InfraredService.h]()

### 5.6 RFID & NRF24
Support for Near-Field Communication and proprietary 2.4GHz protocols.
*   **RFID:** Uses PN532 for 13.56MHz tag reading, writing, and cloning.
*   **NRF24:** Interacts with NRF24L01+ transceivers for sniffing and hijacking 2.4GHz proprietary links.
*   **Details:** See [RFID & NRF24](#5.6).
*   **Source:** [src/Controllers/RfidController.h](), [src/Controllers/Rf24Controller.h]()

### 5.7 Cellular (SIM/GSM)
Interfaces with external GSM/LTE modules via AT commands.
*   **Key Capabilities:** SMS reading/sending, call management, and SIM card data dumping.
*   **Details:** See [Cellular (SIM/GSM)](#5.7).
*   **Source:** [src/Controllers/CellController.h](), [src/Services/CellService.h]()

---

## Command Dispatch Pipeline

Wireless commands are routed through the `ActionDispatcher` based on the active `ModeEnum`. When a user enters a command in a wireless mode, the dispatcher calls the corresponding controller's `handleCommand` method.

**Wireless Mode Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant AD["ActionDispatcher"]
    participant DP["DependencyProvider"]
    participant Ctrl["Wireless Controller"]

    User->>AD: Enter "scan"
    AD->>AD: check currentMode (e.g., ModeEnum::WiFi)
    AD->>DP: getWifiController()
    DP-->>AD: return WifiController instance
    AD->>Ctrl: handleCommand(TerminalCommand)
    Ctrl->>Ctrl: Execute logic (e.g., wifiService.scan())
```
Sources: [src/Dispatchers/ActionDispatcher.cpp:107-182](), [src/Enums/ModeEnum.h:7-34]()

## Mode Availability by Hardware

Wireless features vary depending on the connected hardware or internal ESP32-S3 peripherals.

| Mode | Hardware Required | File References |
| :--- | :--- | :--- |
| **Wi-Fi** | Internal ESP32-S3 Radio | `src/Services/WifiService.h` |
| **Bluetooth** | Internal ESP32-S3 Radio | `src/Services/BluetoothService.h` |
| **Sub-GHz** | CC1101 Module (SPI) | `src/Services/SubGhzService.h` |
| **Infrared** | IR LED / TSOP Receiver | `src/Services/InfraredService.h` |
| **RFID** | PN532 Module (I2C/SPI) | `src/Services/RfidService.h` |
| **NRF24** | NRF24L01 Module (SPI) | `src/Services/Rf24Service.h` |
| **Cellular** | SIM800/SIM7000 (UART) | `src/Services/CellService.h` |

Sources: [src/Providers/DependencyProvider.cpp:12-41](), [README.md:60-72]()

---

