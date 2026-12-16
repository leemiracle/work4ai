<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 1 ESP32 Bit Pirate — Project Overview · fetched 2026-11-16 -->

# ESP32 Bit Pirate — Project Overview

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
- [src/Enums/TerminalModeEnum.h](src/Enums/TerminalModeEnum.h)
- [src/Enums/TerminalTypeEnum.h](src/Enums/TerminalTypeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)

</details>



**ESP32 Bit Pirate** is an open-source firmware that transforms an ESP32-S3 into a multi-protocol hardware hacking tool [README.md:1-8](). Inspired by the Bus Pirate, it enables users to sniff, send, and script digital and radio protocols through a unified interface [README.md:6-10]().

The project bridges the gap between low-level hardware interaction and high-level software analysis, supporting a wide array of interfaces including I2C, SPI, UART, CAN, Sub-GHz, and Wi-Fi [README.md:17-40]().

### System Architecture Overview

The firmware utilizes a layered architecture managed by a central dependency injection system [src/Providers/DependencyProvider.h:3-7]().

**Firmware Component Interaction**
```mermaid
graph TD
    subgraph "User Interface Layer"
        UI_Serial["Serial Terminal"]
        UI_Web["Web CLI / WebSocket"]
        UI_LCD["On-Device Display/Keys"]
    end

    subgraph "Dispatch & Logic Layer"
        AD["ActionDispatcher"]
        DP["DependencyProvider"]
        UC["UtilityController"]
        GS["GlobalState"]
    end

    subgraph "Protocol Controllers"
        PC_I2C["I2cController"]
        PC_UART["UartController"]
        PC_RF["SubGhzController"]
        PC_USB["UsbS3Controller"]
    end

    UI_Serial --> AD
    UI_Web --> AD
    UI_LCD --> AD
    AD --> DP
    AD --> GS
    DP --> UC
    DP --> PC_I2C
    DP --> PC_UART
    DP --> PC_RF
    DP --> PC_USB
```
Sources: [src/Dispatchers/ActionDispatcher.h:14-26](), [src/Providers/DependencyProvider.h:106-112](), [src/Dispatchers/ActionDispatcher.cpp:86-182]()

---

### Key Capabilities

*   **Multi-Protocol Interaction:** Supports standard wired protocols (I2C, SPI, UART, 1-Wire) and wireless stacks (Sub-GHz, BLE, Wi-Fi, Infrared) [README.md:17-40]().
*   **Unified CLI:** An interactive command-line interface available via USB Serial or a browser-based Web UI [README.md:19]().
*   **Scripting & Bytecode:** Execute complex sequences using Bus Pirate-style bytecode instructions [src/Dispatchers/ActionDispatcher.cpp:54-58]().
*   **Hardware Analysis:** Built-in logic analyzer, analog plotter, and pin analyzer tools [src/Providers/DependencyProvider.cpp:56-59]().
*   **USB Emulation:** Native ESP32-S3 USB support for HID keyboard/mouse emulation and specialized adapter modes like `flashrom` or `OpenOCD` [README.md:29-32]().

---

### Supported Hardware

The firmware is designed for the **ESP32-S3** SoC, requiring at least 8MB of Flash [README.md:74-76](). It includes specialized configurations for various commercial development boards:

| Device Category | Examples |
| :--- | :--- |
| **All-in-One Tools** | M5 Cardputer, LILYGO T-Embed (CC1101 version) |
| **Display Boards** | LILYGO T-Display S3, M5 Stick S3 |
| **Compact Modules** | M5 StampS3, Seeed Studio Xiao S3, M5 AtomS3 Lite |
| **Development** | ESP32-S3 DevKitC |

For a detailed list of GPIO mappings and device-specific features, see [Supported Hardware Targets](#1.2).

---

### Navigation & Workflow

The system follows a "Mode" based workflow. The `ActionDispatcher` maintains the `GlobalState` and routes user commands to the active `Controller` [src/Dispatchers/ActionDispatcher.cpp:107-182]().

**Command Dispatch Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant AD as ActionDispatcher
    participant CT as TerminalCommandTransformer
    participant UC as UtilityController
    participant PC as ProtocolController (e.g., I2cController)

    U->>AD: Enter "i2c"
    AD->>UC: handleModeChangeCommand()
    UC-->>AD: Switch to ModeEnum::I2C
    U->>AD: Enter "[ 0x50 r:1 ]"
    AD->>CT: transform()
    CT-->>AD: TerminalCommand
    AD->>PC: handleCommand(cmd)
    PC-->>U: Output Data
```
Sources: [src/Dispatchers/ActionDispatcher.cpp:32-42](), [src/Dispatchers/ActionDispatcher.cpp:86-104](), [src/Enums/ModeEnum.h:7-34]()

#### Major Wiki Sections:
*   **[Getting Started & Flashing Firmware](#1.1)**: Instructions for using the Web Flasher or PlatformIO to get the firmware running.
*   **[Core Architecture](#2)**: Deep dive into the `DependencyProvider`, `ActionDispatcher`, and how the system initializes.
*   **[Protocol Controllers](#4)**: Detailed guides for each communication mode (UART, I2C, SPI, etc.).
*   **[Wireless & Radio Protocols](#5)**: Documentation for Sub-GHz (CC1101), Wi-Fi, and Bluetooth operations.
*   **[USB Mode (ESP32-S3 Native USB)](#6)**: How to use the ESP32-S3 as a USB HID device or hardware adapter.

Sources: [src/Providers/DependencyProvider.cpp:91-115](), [src/Dispatchers/ActionDispatcher.h:14-71]()

---

