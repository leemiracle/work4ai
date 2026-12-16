# Page: ESP32 Bit Pirate — Project Overview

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

# Page: Getting Started & Flashing Firmware

# Getting Started & Flashing Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Config/BootModeConfigurator.cpp](src/Config/BootModeConfigurator.cpp)
- [src/Config/BootModeConfigurator.h](src/Config/BootModeConfigurator.h)
- [src/Config/TerminalTypeConfigurator.cpp](src/Config/TerminalTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.cpp](src/Config/WifiTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.h](src/Config/WifiTypeConfigurator.h)
- [src/Models/Instruction.h](src/Models/Instruction.h)
- [src/Services/NvsService.cpp](src/Services/NvsService.cpp)
- [src/Services/NvsService.h](src/Services/NvsService.h)
- [src/main.cpp](src/main.cpp)
- [webflasher/firmwares/bit_pirate_16_atoms3lite.bin](webflasher/firmwares/bit_pirate_16_atoms3lite.bin)
- [webflasher/firmwares/bit_pirate_16_cardputer.bin](webflasher/firmwares/bit_pirate_16_cardputer.bin)
- [webflasher/firmwares/bit_pirate_16_cardputeradv.bin](webflasher/firmwares/bit_pirate_16_cardputeradv.bin)
- [webflasher/firmwares/bit_pirate_16_s3devkit.bin](webflasher/firmwares/bit_pirate_16_s3devkit.bin)
- [webflasher/firmwares/bit_pirate_16_s3devkitn16r8.bin](webflasher/firmwares/bit_pirate_16_s3devkitn16r8.bin)
- [webflasher/firmwares/bit_pirate_16_stamps3.bin](webflasher/firmwares/bit_pirate_16_stamps3.bin)
- [webflasher/firmwares/bit_pirate_16_sticks3.bin](webflasher/firmwares/bit_pirate_16_sticks3.bin)
- [webflasher/firmwares/bit_pirate_16_tdisplays3.bin](webflasher/firmwares/bit_pirate_16_tdisplays3.bin)
- [webflasher/firmwares/bit_pirate_16_tembedcc1101.bin](webflasher/firmwares/bit_pirate_16_tembedcc1101.bin)
- [webflasher/firmwares/bit_pirate_16_tembedcc1101plus.bin](webflasher/firmwares/bit_pirate_16_tembedcc1101plus.bin)
- [webflasher/firmwares/bit_pirate_16_tembeds3.bin](webflasher/firmwares/bit_pirate_16_tembeds3.bin)
- [webflasher/firmwares/bus_expander_boot_app0.bin](webflasher/firmwares/bus_expander_boot_app0.bin)
- [webflasher/firmwares/bus_expander_bootloader.bin](webflasher/firmwares/bus_expander_bootloader.bin)
- [webflasher/firmwares/bus_expander_firmware.bin](webflasher/firmwares/bus_expander_firmware.bin)
- [webflasher/firmwares/bus_expander_partitions.bin](webflasher/firmwares/bus_expander_partitions.bin)
- [webflasher/index.html](webflasher/index.html)
- [webflasher/manifests/atoms3lite.json](webflasher/manifests/atoms3lite.json)
- [webflasher/manifests/c5expander.json](webflasher/manifests/c5expander.json)
- [webflasher/manifests/cardputer.json](webflasher/manifests/cardputer.json)
- [webflasher/manifests/cardputeradv.json](webflasher/manifests/cardputeradv.json)
- [webflasher/manifests/s3devkit.json](webflasher/manifests/s3devkit.json)
- [webflasher/manifests/s3devkitn16r8.json](webflasher/manifests/s3devkitn16r8.json)
- [webflasher/manifests/stamps3.json](webflasher/manifests/stamps3.json)
- [webflasher/manifests/sticks3.json](webflasher/manifests/sticks3.json)
- [webflasher/manifests/tdisplays3.json](webflasher/manifests/tdisplays3.json)
- [webflasher/manifests/tembed.json](webflasher/manifests/tembed.json)
- [webflasher/manifests/tembedcc1101.json](webflasher/manifests/tembedcc1101.json)
- [webflasher/manifests/tembedcc1101plus.json](webflasher/manifests/tembedcc1101plus.json)
- [webflasher/manifests/xiaoesp32s3.json](webflasher/manifests/xiaoesp32s3.json)
- [webflasher/scripts.js](webflasher/scripts.js)
- [webflasher/style.css](webflasher/style.css)

</details>



This page provides technical instructions for flashing the ESP32 Bit Pirate firmware onto supported ESP32-S3 hardware and details the initial configuration sequence required to establish a terminal session.

## Flashing the Firmware

The firmware can be flashed using the integrated Web Flasher or via PlatformIO for development purposes.

### Web Flasher
The project includes a web-based utility [webflasher/index.html:1-10]() that utilizes the `esp-web-tools` library [webflasher/index.html:9-9]() to provide a browser-based flashing experience over Web Serial.

**Flashing Procedure:**
1.  **Select Hardware:** Choose the target board from the `boards-grid` [webflasher/index.html:24-38](). This loads the corresponding JSON manifest (e.g., `stamps3.json` [webflasher/manifests/stamps3.json:1-14]()) which defines the chip family and firmware binary path.
2.  **Enter Bootloader Mode:** Each board requires a specific physical sequence to enter the ESP32-S3 ROM bootloader [webflasher/index.html:54-64]().
3.  **Flash:** Click the **⚡ Flash** button [webflasher/index.html:46-50](). The tool will erase (if selected) and write the binary to the device.

### Supported Boot Sequences
| Device | Sequence |
| :--- | :--- |
| **Cardputer** | Hold **G0**, then plug in USB [webflasher/index.html:56-56](). |
| **Stamp-S3** | Hold **BOOT** button before powering on [webflasher/index.html:57-57](). |
| **Stick-S3** | Hold **POWER** until LED blinks green [webflasher/index.html:59-59](). |
| **T-Embed** | Hold encoder **center button**, then press **RESET** [webflasher/index.html:60-60](). |
| **S3 DevKit** | Hold **BOOT** and power on via COM port [webflasher/index.html:61-61](). |

**Sources:** [webflasher/index.html:1-76](), [webflasher/manifests/stamps3.json:1-14](), [webflasher/manifests/atoms3lite.json:1-14]().

---

## Startup Pipeline & Boot Modes

Upon power-on, `src/main.cpp` executes the initialization sequence. The system first checks for "One-Shot" boot modes stored in Non-Volatile Storage (NVS) before proceeding to the interactive terminal selection.

### Initialization Data Flow
The following diagram illustrates how hardware-specific classes are instantiated and handed over to the `BootModeConfigurator` and `ActionDispatcher`.

**Firmware Startup Flow**
```mermaid
graph TD
    subgraph "Hardware Initialization (main.cpp)"
        START["setup()"] --> HW_DET["Compile-time Macro Check"]
        HW_DET -- "DEVICE_CARDPUTER" --> CP_INIT["Init M5Cardputer"]
        HW_DET -- "DEVICE_TEMBEDS3" --> TE_INIT["Init TembedDeviceView"]
        HW_DET -- "Default" --> DK_INIT["Init NoScreenDeviceView"]
    end

    subgraph "Boot Configuration"
        CP_INIT & TE_INIT & DK_INIT --> BMC_INIT["BootModeConfigurator::configure()"]
        BMC_INIT --> NVS_CHECK["NvsService::getOneShotBootMode()"]
        NVS_CHECK -- "Mode != None" --> ADAPTER["Launch USB Adapter Mode"]
        NVS_CHECK -- "Mode == None" --> TERM_SEL["Terminal Selection"]
    end

    subgraph "Execution"
        TERM_SEL --> DP_INIT["DependencyProvider Wiring"]
        DP_INIT --> DISPATCH["ActionDispatcher::run()"]
    end
```
**Sources:** [src/main.cpp:89-144](), [src/Services/NvsService.cpp:51-55](), [src/Config/BootModeConfigurator.cpp:1-20]().

### One-Shot Boot Modes
The `NvsService` manages `OneShotBootMode` flags [src/Services/NvsService.h:9-18](). If a specific mode (like `UsbUartBridge` or `FlashromSerprog`) is set in NVS, the `BootModeConfigurator` intercepts the boot process [src/main.cpp:141-144](). This allows the device to reboot into a dedicated USB class (e.g., a logic analyzer or JTAG adapter) without user intervention.

**Key Functions:**
- `NvsService::consumeOneShotBootMode()`: Reads the mode and immediately clears it to ensure the next boot returns to the terminal [src/Services/NvsService.cpp:61-67]().
- `BootModeConfigurator::configure()`: Checks the consumed mode and initializes the specific adapter service [src/Config/BootModeConfigurator.cpp:10-30]().

**Sources:** [src/Services/NvsService.h:1-74](), [src/Services/NvsService.cpp:47-67]().

---

## Terminal Selection & Network Setup

If no one-shot mode is active, the system enters the `TerminalTypeConfigurator` to determine how the user will interact with the CLI.

### Terminal Types
Users select the terminal interface via `HorizontalSelector` [src/main.cpp:150-152]().

| Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Serial Port** | `TerminalTypeEnum::SerialPort` | Standard CLI over USB CDC [src/main.cpp:169-186](). |
| **Wi-Fi Client** | `TerminalTypeEnum::WiFiClient` | Connects to an AP; CLI via Web UI [src/main.cpp:188-210](). |
| **Wi-Fi AP** | `TerminalTypeEnum::WiFiAp` | Creates an AP (192.168.4.1); Captive Portal CLI [src/Config/WifiTypeConfigurator.cpp:26-49](). |
| **Standalone** | `TerminalTypeEnum::Standalone` | (Cardputer only) CLI on local LCD [src/Config/TerminalTypeConfigurator.cpp:11-13](). |

### Wi-Fi Configuration Logic
If a Wi-Fi mode is selected, `WifiTypeConfigurator` manages the connection [src/Config/WifiTypeConfigurator.cpp:4-55]().

- **AP Mode:** Configures `WiFi.softAP` using credentials from `GlobalState` [src/Config/WifiTypeConfigurator.cpp:27-44](). It also initializes the `DnsServer` to handle captive portal redirects [src/main.cpp:197-200]().
- **Client Mode:** Invokes hardware-specific setup routines (e.g., `setupCardputerWifi`) to scan and connect to local networks [src/Config/WifiTypeConfigurator.cpp:7-22]().

**Sources:** [src/Config/TerminalTypeConfigurator.cpp:6-36](), [src/Config/WifiTypeConfigurator.cpp:4-55](), [src/main.cpp:156-167]().

---

## First-Run Terminal Wiring

Once the terminal type is selected, the `DependencyProvider` wires the polymorphic interfaces for Input and View.

**Terminal Interaction Model**
```mermaid
classDiagram
    class ITerminalView {
        <<interface>>
        +print()
        +println()
    }
    class IInput {
        <<interface>>
        +read()
    }
    class DependencyProvider {
        -ITerminalView terminalView
        -IInput terminalInput
        +getTerminalView()
        +getTerminalInput()
    }
    class ActionDispatcher {
        +run()
    }

    ITerminalView <|-- SerialTerminalView
    ITerminalView <|-- WebTerminalView
    ITerminalView <|-- CardputerTerminalView
    IInput <|-- SerialTerminalInput
    IInput <|-- WebTerminalInput
    
    DependencyProvider o-- ITerminalView
    DependencyProvider o-- IInput
    ActionDispatcher --> DependencyProvider : "Requests IO"
```

**Implementation Detail:**
- For `SerialPort`, the system instantiates `SerialTerminalView` and `SerialTerminalInput` [src/main.cpp:171-172]().
- For Wi-Fi modes, it initializes the `HttpServer` and `WebSocketServer`, then uses `WebTerminalView` and `WebTerminalInput` to bridge the WebSocket traffic to the CLI engine [src/main.cpp:188-210]().
- The `ActionDispatcher` then takes control, entering the main execution loop [src/main.cpp:184]().

**Sources:** [src/main.cpp:1-87](), [src/main.cpp:168-210]().

---

# Page: Supported Hardware Targets

# Supported Hardware Targets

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
- [platformio.ini](platformio.ini)
- [src/Inputs/CardputerInput.cpp](src/Inputs/CardputerInput.cpp)
- [src/Inputs/CardputerInput.h](src/Inputs/CardputerInput.h)
- [src/Inputs/InputKeys.h](src/Inputs/InputKeys.h)
- [src/Inputs/S3DevKitInput.cpp](src/Inputs/S3DevKitInput.cpp)
- [src/Inputs/S3DevKitInput.h](src/Inputs/S3DevKitInput.h)
- [src/Inputs/SerialTerminalInput.cpp](src/Inputs/SerialTerminalInput.cpp)
- [src/Inputs/SerialTerminalInput.h](src/Inputs/SerialTerminalInput.h)
- [src/Inputs/StampS3Input.cpp](src/Inputs/StampS3Input.cpp)
- [src/Inputs/StampS3Input.h](src/Inputs/StampS3Input.h)
- [src/Inputs/StickInput.cpp](src/Inputs/StickInput.cpp)
- [src/Inputs/StickInput.h](src/Inputs/StickInput.h)
- [src/Inputs/TembedInput.cpp](src/Inputs/TembedInput.cpp)
- [src/Inputs/TembedInput.h](src/Inputs/TembedInput.h)
- [src/Inputs/WebTerminalInput.h](src/Inputs/WebTerminalInput.h)
- [src/Interfaces/IDeviceView.h](src/Interfaces/IDeviceView.h)
- [src/Interfaces/IInput.h](src/Interfaces/IInput.h)
- [src/Views/CardputerDeviceView.cpp](src/Views/CardputerDeviceView.cpp)
- [src/Views/CardputerDeviceView.h](src/Views/CardputerDeviceView.h)
- [src/Views/CardputerTerminalView.cpp](src/Views/CardputerTerminalView.cpp)
- [src/Views/CardputerTerminalView.h](src/Views/CardputerTerminalView.h)
- [src/Views/M5DeviceView.cpp](src/Views/M5DeviceView.cpp)
- [src/Views/M5DeviceView.h](src/Views/M5DeviceView.h)
- [src/Views/NoScreenDeviceView.cpp](src/Views/NoScreenDeviceView.cpp)
- [src/Views/NoScreenDeviceView.h](src/Views/NoScreenDeviceView.h)
- [src/Views/TdisplayDeviceView.cpp](src/Views/TdisplayDeviceView.cpp)
- [src/Views/TdisplayDeviceView.h](src/Views/TdisplayDeviceView.h)
- [src/Views/TembedDeviceView.cpp](src/Views/TembedDeviceView.cpp)
- [src/Views/TembedDeviceView.h](src/Views/TembedDeviceView.h)

</details>



This page describes the supported ESP32-S3 hardware targets for the ESP32 Bit Pirate firmware. The project leverages the ESP32-S3's native USB capabilities and flexible GPIO matrix to provide a multi-protocol tool across various form factors, from pocketable devices with screens and keyboards to minimal development modules.

## Hardware Support Overview

The firmware is designed for ESP32-S3 boards with at least 8MB of Flash [README.md:76-76](). While any S3-based board can run the "S3 Dev Kit" firmware, specific environments in `platformio.ini` provide optimized pin mappings and peripheral drivers for popular devices [platformio.ini:15-15]().

### Hardware-to-Code Mapping

The following diagram illustrates how physical hardware targets are mapped to specific implementation classes and build configurations within the codebase.

**Hardware Implementation Map**
```mermaid
graph TD
    subgraph "Code Entities"
        GS["GlobalState (Singleton)"]
        DP["DependencyProvider"]
        IDV["IDeviceView (Interface)"]
        II["IInput (Interface)"]
    end

    subgraph "Build Targets (platformio.ini)"
        CARD["env:cardputer"]
        TEMB["env:tembed-cc1101"]
        STK["env:m5stack-sticks3"]
        DEV["env:esp32-s3-devkitc-1"]
    end

    subgraph "Implementation Classes"
        M5V["M5DeviceView"]
        TEV["TembedDeviceView"]
        NSV["NoScreenDeviceView"]
        CI["CardputerInput"]
        TI["TembedInput"]
        SI["StickInput"]
    end

    CARD -->|"-DDEVICE_CARDPUTER"| M5V
    CARD --> CI
    TEMB -->|"-DDEVICE_TEMBEDS3"| TEV
    TEMB --> TI
    STK -->|"-DDEVICE_STICKS3"| M5V
    STK --> SI
    DEV --> NSV
    
    M5V --|> IDV
    TEV --|> IDV
    NSV --|> IDV
    CI --|> II
    TI --|> II
    SI --|> II

    GS -->|Uses Macro Overrides| BuildFlags["platformio.ini Build Flags"]
```
**Sources:** [platformio.ini:50-281](), [src/Interfaces/IDeviceView.h:11-77](), [src/Views/M5DeviceView.h:26-69](), [src/Views/TembedDeviceView.h:93-137]().

---

## Supported Devices & Technical Specifications

### M5Stack Cardputer / Cardputer ADV
The Cardputer is the flagship portable target, featuring a full keyboard and a 1.14" LCD.
*   **Implementation:** Uses `M5DeviceView` for screen rendering [src/Views/M5DeviceView.cpp:1-1]() and `CardputerInput` for the matrix keyboard.
*   **Key Features:** Integrated IR transmitter (GPIO 44), SD Card support, and built-in speaker/mic via I2S [platformio.ini:109-122]().
*   **GPIO Availability:** 
    *   Standard: 2 GPIOs via Grove (G1, G2).
    *   ADV Version: 12 GPIOs via expanded headers [README.md:63-64]().

### LILYGO T-Embed & T-Embed CC1101
A rotary-encoder based device with a wide 1.9" ST7789 display.
*   **Implementation:** Uses `TembedDeviceView` for display [src/Views/TembedDeviceView.h:93-93]() and `TembedInput` for the rotary encoder [src/Inputs/TembedInput.cpp:8-18]().
*   **Power Management:** Requires specific power-on sequencing for peripherals like the CC1101 and internal LCD [src/Views/TembedDeviceView.cpp:25-34]().
*   **Input:** The encoder provides `KEY_ARROW_LEFT`, `KEY_ARROW_RIGHT`, and `KEY_OK` via the push button [src/Inputs/TembedInput.cpp:23-35]().

### M5Stack StickS3
A compact stick with a 0.96" LCD and multiple buttons.
*   **Implementation:** Shared `M5DeviceView` logic with Cardputer [src/Views/M5DeviceView.h:3-3]().
*   **GPIO:** 13 available GPIOs via the Grove port and top headers [README.md:65-65]().
*   **Built-in Peripherals:** Includes an IR transmitter and receiver, IMU, and 3 user buttons [platformio.ini:283-303]().

### ESP32-S3 DevKit / Xiao S3 / StampS3
Minimalist boards usually lacking a built-in display.
*   **Implementation:** Uses `NoScreenDeviceView`, which provides null implementations for all UI methods [src/Views/NoScreenDeviceView.cpp:1-53]().
*   **Interaction:** Primarily via Serial Terminal or Web CLI.
*   **GPIO:** Maximum availability (up to 20+ pins on DevKit) [README.md:62-62]().

---

## GPIO Pin Mapping & Protection

Pin assignments are defined at compile-time via build flags in `platformio.ini`. To prevent accidental hardware damage, the firmware uses a `PROTECTED_PINS` list for each device.

### Default Pin Configurations (Examples)

| Protocol | Cardputer (GPIO) | StickS3 (GPIO) | T-Embed CC1101 (GPIO) |
| :--- | :--- | :--- | :--- |
| **I2C SDA/SCL** | 2 / 1 | 38 / 39 | 18 / 8 |
| **UART TX/RX** | 2 / 1 | 5 / 4 | 18 / 17 |
| **SPI (MOSI/MISO/CLK)** | 14 / 39 / 40 | 6 / 5 / 7 | 11 / 10 / 9 |
| **IR TX** | 44 | 2 | 4 |

**Sources:** [platformio.ini:82-110](), [platformio.ini:293-303]().

### Pin Protection Mechanism
The `GlobalState` singleton checks the `PROTECTED_PINS` macro to prevent the user from reassigning core peripheral pins (like those used for the internal LCD or Flash) to protocol modes.

**Pin Validation Flow**
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant GS as GlobalState
    participant PC as PinoutConfig

    U->>GS: setPin(Protocol_SPI, PIN_19)
    GS->>GS: checkProtected(19)
    Note over GS: Matches PROTECTED_PINS macro?
    alt Is Protected
        GS-->>U: Error: Pin Reserved
    else Is Safe
        GS->>PC: updateMapping()
        PC-->>U: Success
    end
```
**Sources:** [platformio.ini:62-62](), [platformio.ini:171-171](), [src/Interfaces/IDeviceView.h:31-31]().

---

## Device-Specific View Implementation

The `IDeviceView` interface [src/Interfaces/IDeviceView.h:11-11]() abstracts the hardware-specific display logic. This allows the core logic to render complex visualizations like the Logic Analyzer or RF Waterfall regardless of the screen driver used.

### Key View Functions
*   `drawLogicTrace()`: Renders a digital waveform for the Logic Analyzer [src/Views/TembedDeviceView.cpp:89-121]().
*   `drawWaterfall()`: Renders a scrolling frequency spectrum for Sub-GHz or Wi-Fi analysis [src/Views/TdisplayDeviceView.cpp:134-223]().
*   `adapterMode()`: Displays a dedicated UI when the device is acting as a USB-to-Serial or USB-to-JTAG bridge [src/Views/M5DeviceView.cpp:209-220]().

### Display Drivers
*   **M5Unified:** Used for Cardputer and StickS3 to handle LCD and internal peripherals [src/Views/M5DeviceView.h:6-6]().
*   **LovyanGFX:** Used for T-Embed and T-Display S3 for high-performance parallel/SPI display driving [src/Views/TembedDeviceView.h:9-36](), [src/Views/TdisplayDeviceView.h:18-73]().

**Sources:** [src/Views/M5DeviceView.cpp:59-97](), [src/Views/TembedDeviceView.cpp:146-235](), [src/Views/TdisplayDeviceView.cpp:134-223]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Config/TerminalTypeConfigurator.cpp](src/Config/TerminalTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.cpp](src/Config/WifiTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.h](src/Config/WifiTypeConfigurator.h)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Models/Instruction.h](src/Models/Instruction.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/States/GlobalState.h](src/States/GlobalState.h)
- [src/main.cpp](src/main.cpp)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



The ESP32 Bit Pirate firmware follows a layered architecture designed for modularity and hardware abstraction. It decouples the user interface (Terminal and Device views) from the protocol logic (Services) through a central dispatching mechanism.

### High-Level System Flow

A typical command interaction follows a specific pipeline from input to hardware execution:

1.  **Input Capture**: `IInput` implementations (Serial, Web, or Physical Keyboard) capture raw keystrokes.
2.  **Dispatching**: `ActionDispatcher` reads the input, expands aliases, and identifies if the input is a CLI command or a ByteCode instruction.
3.  **Control**: The appropriate `Controller` (e.g., `I2cController`) parses arguments and validates the state.
4.  **Service Execution**: The `Service` (e.g., `I2cService`) performs the low-level hardware bit-banging or peripheral interaction.
5.  **View Update**: Results are sent back to `ITerminalView` (text output) and `IDeviceView` (graphical feedback/pinout).

**Sources:** [src/main.cpp:59-87](), [src/Dispatchers/ActionDispatcher.cpp:32-42]()

---

### System Component Map

The following diagram bridges the conceptual layers to the specific classes and files that implement them.

**Diagram: Entity Relationship & Data Flow**
```mermaid
graph TD
    subgraph "Input Layer"
        Input["IInput Interface"]
        SI["SerialTerminalInput"]
        WI["WebTerminalInput"]
        KI["CardputerInput"]
    end

    subgraph "Core Engine"
        AD["ActionDispatcher"]
        DP["DependencyProvider"]
        GS["GlobalState (Singleton)"]
    end

    subgraph "Logic Layer"
        UC["UtilityController"]
        PC["Protocol Controllers (I2C, SPI, etc.)"]
        SH["Shells (SpiFlashShell, etc.)"]
    end

    subgraph "Hardware Layer"
        SVC["Services (PinService, UartService)"]
        HAL["ESP-IDF / Arduino HAL"]
    end

    subgraph "View Layer"
        TV["ITerminalView (CLI Output)"]
        DV["IDeviceView (TFT/LCD)"]
    end

    SI & WI & KI --> Input
    Input -- "getUserAction()" --> AD
    AD -- "getService/Controller" --> DP
    AD -- "handleCommand()" --> UC & PC
    PC --> SH
    UC & PC & SH -- "Hardware Access" --> SVC
    SVC --> HAL
    GS -- "Config/Pins" --> SVC & PC
    UC & PC -- "print/display" --> TV & DV
```
**Sources:** [src/main.cpp:32-57](), [src/Providers/DependencyProvider.h:106-180](), [src/Dispatchers/ActionDispatcher.h:14-71]()

---

### 2.1 Startup & Initialization Pipeline
The firmware begins in `main.cpp`, where it detects the hardware target via compile-time macros (e.g., `DEVICE_CARDPUTER`). It runs a series of configurators to determine how the user will interact with the device.

*   **BootModeConfigurator**: Checks if the device should enter a specialized USB adapter mode (e.g., `flashrom`).
*   **TerminalTypeConfigurator**: Prompts the user to select between Serial, Wi-Fi AP, Wi-Fi Client, or Standalone modes.
*   **WifiTypeConfigurator**: Handles SSID/Password entry and connection if a wireless terminal is selected.

For details, see [Startup & Initialization Pipeline](#2.1).

**Sources:** [src/main.cpp:89-165](), [src/Config/TerminalTypeConfigurator.cpp:6-36](), [src/Config/WifiTypeConfigurator.cpp:4-55]()

---

### 2.2 DependencyProvider & Dependency Injection
The `DependencyProvider` is the central registry for the application. It instantiates all services, controllers, and shells, wiring them together by passing references through constructors. This ensures that every component has access to the `ITerminalView` for output and `GlobalState` for configuration without relying on global variables.

For details, see [DependencyProvider & Dependency Injection](#2.2).

**Sources:** [src/Providers/DependencyProvider.h:106-111](), [src/Providers/DependencyProvider.cpp:3-113]()

---

### 2.3 ActionDispatcher & Command Execution Pipeline
The `ActionDispatcher` contains the main `run()` loop. It is responsible for:
1.  **Input Normalization**: Handling ANSI escape sequences and backspaces.
2.  **Alias Expansion**: Replacing user-defined shortcuts with full commands via `AliasManager`.
3.  **Execution Routing**:
    *   **ByteCode**: Commands wrapped in `[]` or `{}` are sent to the `InstructionTransformer`.
    *   **Pipelines**: Commands separated by `||` are split and executed sequentially.
    *   **Global Commands**: Handled by `UtilityController` (e.g., `help`, `mode`, `logic`).
    *   **Mode Commands**: Dispatched to the currently active protocol controller.

For details, see [ActionDispatcher & Command Execution Pipeline](#2.3).

**Sources:** [src/Dispatchers/ActionDispatcher.cpp:32-81](), [src/Dispatchers/ActionDispatcher.cpp:107-182]()

---

### 2.4 GlobalState & Configuration Management
`GlobalState` is a singleton that holds the runtime configuration of the device, including:
*   **Pin Assignments**: Current GPIOs for MOSI, MISO, SCL, SDA, etc.
*   **Protocol Settings**: Baud rates, frequencies, and data polarities.
*   **Security**: `protectedPins` list to prevent interfering with internal flash or display pins.
*   **Persistence**: Integration with `NvsService` to save settings across reboots.

For details, see [GlobalState & Configuration Management](#2.4).

**Sources:** [src/States/GlobalState.h:11-181]()

---

### 2.5 Terminal & Device View Abstractions
The system supports multiple concurrent UI targets through polymorphic interfaces:
*   **ITerminalView**: Abstract interface for the CLI. Implementations include `SerialTerminalView` and `WebTerminalView`.
*   **IDeviceView**: Abstract interface for the physical screen. Handles drawing the "Live Pinout", "Logic Trace", and "Waterfall" displays.
*   **IInput**: Abstract interface for receiving characters.

For details, see [Terminal & Device View Abstractions](#2.5).

**Sources:** [src/main.cpp:37-52](), [src/Providers/DependencyProvider.h:9-11]()

---

# Page: Startup & Initialization Pipeline

# Startup & Initialization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Config/BootModeConfigurator.cpp](src/Config/BootModeConfigurator.cpp)
- [src/Config/BootModeConfigurator.h](src/Config/BootModeConfigurator.h)
- [src/Config/TerminalTypeConfigurator.cpp](src/Config/TerminalTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.cpp](src/Config/WifiTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.h](src/Config/WifiTypeConfigurator.h)
- [src/Inputs/TdisplayInput.cpp](src/Inputs/TdisplayInput.cpp)
- [src/Inputs/TdisplayInput.h](src/Inputs/TdisplayInput.h)
- [src/Models/Instruction.h](src/Models/Instruction.h)
- [src/Selectors/HorizontalSelector.cpp](src/Selectors/HorizontalSelector.cpp)
- [src/Selectors/HorizontalSelector.h](src/Selectors/HorizontalSelector.h)
- [src/Services/NvsService.cpp](src/Services/NvsService.cpp)
- [src/Services/NvsService.h](src/Services/NvsService.h)
- [src/Vendors/CardWifiSetup.cpp](src/Vendors/CardWifiSetup.cpp)
- [src/Vendors/CardWifiSetup.h](src/Vendors/CardWifiSetup.h)
- [src/Vendors/StickWifiSetup.cpp](src/Vendors/StickWifiSetup.cpp)
- [src/Vendors/StickWifiSetup.h](src/Vendors/StickWifiSetup.h)
- [src/Vendors/TdisplayWifiSetup.cpp](src/Vendors/TdisplayWifiSetup.cpp)
- [src/Vendors/TdisplayWifiSetup.h](src/Vendors/TdisplayWifiSetup.h)
- [src/Vendors/TembedWifiSetup.cpp](src/Vendors/TembedWifiSetup.cpp)
- [src/Vendors/TembedWifiSetup.h](src/Vendors/TembedWifiSetup.h)
- [src/Views/SerialTerminalView.cpp](src/Views/SerialTerminalView.cpp)
- [src/main.cpp](src/main.cpp)

</details>



The startup pipeline in the ESP32 Bit Pirate firmware is responsible for hardware abstraction, configuration of the user interface (Terminal and Device views), and the transition into the main command execution loop. This process is managed primarily within `src/main.cpp`.

## Hardware Detection & View Initialization

The firmware uses compile-time macros (e.g., `DEVICE_CARDPUTER`, `DEVICE_STICKS3`) to detect the target hardware and instantiate the appropriate `IDeviceView` and `IInput` implementations. This ensures that UI elements like pinout diagrams and logic traces are rendered correctly for the specific screen and input capabilities of the device [src/main.cpp:89-137]().

### Hardware Mapping Table
| Macro | Device View | Device Input | Initial Rotation |
| :--- | :--- | :--- | :--- |
| `DEVICE_STICKS3` | `M5DeviceView` | `StickInput` | 3 |
| `DEVICE_CARDPUTER` | `M5DeviceView` | `CardputerInput` | 1 |
| `DEVICE_M5STAMPS3` | `NoScreenDeviceView` | `StampS3Input` | N/A |
| `DEVICE_TEMBEDS3` | `TembedDeviceView` | `TembedInput` | Managed in `initialize()` |
| `DEVICE_TDISPLAYS3` | `TdisplayDeviceView` | `TdisplayInput` | Managed in `initialize()` |
| *Default* | `NoScreenDeviceView` | `S3DevKitInput` | N/A |

**Sources:** [src/main.cpp:89-137](), [src/Config/TerminalTypeConfigurator.cpp:18-27]()

## Boot Mode Configuration

Immediately after hardware initialization, the system checks for "One-Shot" boot modes. These are specialized adapter modes (like `UsbUartBridge` or `FlashromSerprog`) that bypass the standard CLI to turn the ESP32 into a dedicated hardware peripheral [src/main.cpp:140-144]().

The `BootModeConfigurator` queries `NvsService` for a stored `OneShotBootMode`. If a mode is found, it is "consumed" (deleted from NVS to prevent boot loops) and the system hands over control to the corresponding adapter class [src/Config/BootModeConfigurator.cpp:87-188]().

### Startup Flow Diagram
This diagram illustrates the progression from physical hardware to the software entry point.

```mermaid
graph TD
    subgraph "Hardware Space"
        HW["Physical ESP32-S3 Target"]
    end

    subgraph "main.cpp : setup()"
        INIT["Hardware Macro Detection"]
        NVS["NvsService::open()"]
        BMC["BootModeConfigurator::configure()"]
        TTC["TerminalTypeConfigurator::configure()"]
        WTC["WifiTypeConfigurator::configure()"]
    end

    subgraph "Code Entity Space"
        HW -->|Defines| INIT
        INIT -->|Instantiates| DV["IDeviceView (e.g. TembedDeviceView)"]
        INIT -->|Instantiates| DI["IInput (e.g. TembedInput)"]
        DV --> BMC
        DI --> BMC
        BMC -->|Check oneshot_boot| NVS
        NVS -->|OneShotBootMode::None| TTC
        TTC -->|TerminalTypeEnum| WTC
    end
```
**Sources:** [src/main.cpp:89-158](), [src/Config/BootModeConfigurator.cpp:28-188](), [src/Services/NvsService.h:9-18]()

## Terminal & Wi-Fi Configuration

If no one-shot mode is active, the `TerminalTypeConfigurator` uses a `HorizontalSelector` to prompt the user to choose how they will interact with the device [src/main.cpp:150-152]().

1.  **Terminal Selection**: Options include `SerialPort`, `WiFiClient`, `WiFiAp`, and `Standalone` (Cardputer only) [src/Config/TerminalTypeConfigurator.cpp:7-14]().
2.  **Wi-Fi Setup**: If a Wi-Fi mode is selected, `WifiTypeConfigurator` triggers device-specific setup routines (e.g., `setupCardputerWifi`, `setupTembedWifi`) which handle SSID scanning and credential entry via the device screen [src/Config/WifiTypeConfigurator.cpp:4-24]().
3.  **GlobalState Update**: The selected terminal type and assigned IP address are stored in the `GlobalState` singleton [src/main.cpp:163-166]().

**Sources:** [src/main.cpp:149-167](), [src/Config/TerminalTypeConfigurator.cpp:6-36](), [src/Config/WifiTypeConfigurator.cpp:4-55]()

## Dependency Injection & Dispatcher Handover

The final stage of initialization involves wiring the chosen views and inputs into the `DependencyProvider`. This class acts as a central registry for all controllers and services [src/main.cpp:180-181]().

The `ActionDispatcher` is then instantiated with the populated `DependencyProvider`. It performs a final `setup()` (which includes starting servers like `HttpServer` or `WebSocketServer` if Wi-Fi was selected) and enters the `run()` loop [src/main.cpp:182-184]().

### Initialization Pipeline Wiring
This diagram shows how different configurators result in the final system state.

```mermaid
graph LR
    subgraph "Configurators"
        TTC["TerminalTypeConfigurator"]
        WTC["WifiTypeConfigurator"]
    end

    subgraph "Dependency Injection"
        DP["DependencyProvider"]
        TV["ITerminalView (Serial/Web/Cardputer)"]
        TI["ITerminalInput (Serial/Web)"]
    end

    subgraph "Execution"
        AD["ActionDispatcher"]
    end

    TTC -->|Returns TerminalTypeEnum| TV
    TTC -->|Returns TerminalTypeEnum| TI
    WTC -->|Sets IP/SSID| DP
    TV --> DP
    TI --> DP
    DP --> AD
    AD -->|dispatcher.run()| LOOP["Main Run Loop"]
```

**Sources:** [src/main.cpp:168-230](), [src/Providers/DependencyProvider.h]() (implied by usage)

## Key Classes & Implementation Details

### NvsService
Manages persistent storage using the ESP32 Preferences library. It is crucial for the "One-Shot" boot system, storing configuration for pins and frequencies that persist across a single reboot [src/Services/NvsService.cpp:47-67]().

### HorizontalSelector
A UI utility that takes an `IDeviceView` and `IInput` to render a scrollable list of options on the device's physical screen. It supports "Headless" selection for devices without screens (like StampS3) by monitoring long-presses on the main button [src/Selectors/HorizontalSelector.cpp:6-65]().

### TerminalTypeConfigurator
Maps the user's physical selection to the `TerminalTypeEnum`. On headless devices, it defaults to `SerialPort` unless the button is held during boot to trigger Wi-Fi modes [src/Config/TerminalTypeConfigurator.cpp:18-27]().

**Sources:** [src/Services/NvsService.h:20-71](), [src/Selectors/HorizontalSelector.cpp:3-66](), [src/Config/TerminalTypeConfigurator.cpp:1-37]()

---

# Page: DependencyProvider & Dependency Injection

# DependencyProvider & Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)

</details>



The `DependencyProvider` acts as the central singleton registry and factory for the ESP32 Bit Pirate firmware. It is responsible for the instantiation, lifecycle management, and wiring of all services, controllers, shells, and transformers. By utilizing Dependency Injection (DI), the system ensures that components remain decoupled and testable, with shared resources (like hardware views and input handlers) being passed into constructors rather than being globally accessed.

## Implementation & Registry Role

The `DependencyProvider` class holds private instances of every major component in the system. Upon construction, it executes a complex initialization sequence where lower-level services are injected into higher-level managers and controllers.

### Core Lifecycle
1.  **Instantiation**: The `DependencyProvider` is instantiated in the startup pipeline (typically within `main.cpp`) [src/Providers/DependencyProvider.cpp:3-10]().
2.  **Wiring**: It takes references to core interfaces (`ITerminalView`, `IDeviceView`, `IInput`) and the `LittleFsService` as constructor arguments [src/Providers/DependencyProvider.h:109-111]().
3.  **Service Initialization**: Internal service objects (e.g., `UartService`, `SpiService`) are initialized first as they have the fewest dependencies [src/Providers/DependencyProvider.cpp:12-41]().
4.  **Controller & Shell Assembly**: Complex objects like `UartController` or `SpiFlashShell` are constructed by passing the previously created services and views into their constructors [src/Providers/DependencyProvider.cpp:63-113]().

### Registry Structure
The provider exposes getter methods for every registered component, allowing the `ActionDispatcher` and other orchestrators to retrieve the necessary logic for a specific mode or command.

| Component Category | Purpose | Example Code Entities |
| :--- | :--- | :--- |
| **Core Views** | Abstract hardware interaction (Screen/Serial) | `terminalView`, `deviceView` |
| **Services** | Low-level hardware drivers/wrappers | `UartService`, `SpiService`, `WifiService` |
| **Controllers** | High-level mode logic and command handling | `UartController`, `I2cController`, `SubGhzController` |
| **Shells** | Interactive sub-menus and specialized tools | `SpiFlashShell`, `HelpShell`, `UartAtShell` |
| **Transformers** | Data conversion and command parsing | `ArgTransformer`, `TerminalCommandTransformer` |

**Sources:** [src/Providers/DependencyProvider.h:106-191](), [src/Providers/DependencyProvider.cpp:1-115]()

## Component Wiring Diagram

The following diagram illustrates how `DependencyProvider` wires different layers together, using `UartController` as a representative example of the dependency chain.

**Dependency Wiring for UartController**
```mermaid
graph TD
    subgraph "Interfaces (Injected at Boot)"
        TV["ITerminalView"]
        DV["IDeviceView"]
        TI["IInput (Terminal)"]
        DI["IInput (Device)"]
    end

    subgraph "DependencyProvider Registry"
        US["UartService"]
        AT["ArgTransformer"]
        UIM["UserInputManager"]
        HS["HelpShell"]
        UAS["UartAtShell"]
        UES["UartEmulationShell"]
        
        UC["UartController"]
    end

    TV --> UC
    TI --> UC
    DV --> UC
    DI --> UC
    US --> UC
    AT --> UC
    UIM --> UC
    HS --> UC
    UAS --> UC
    UES --> UC

    subgraph "Internal Shell Wiring"
        UIM --> UAS
        US --> UAS
        TV --> UAS
    end
```
**Sources:** [src/Providers/DependencyProvider.cpp:92]()

## Data Flow & Command Dispatch

The `ActionDispatcher` is the primary consumer of the `DependencyProvider`. It uses the provider to route commands to the active controller based on the current system state.

1.  **Input Acquisition**: `ActionDispatcher` uses `provider.getTerminalInput()` to capture raw strings [src/Dispatchers/ActionDispatcher.cpp:21-22]().
2.  **Transformation**: The raw string is passed to `provider.getCommandTransformer()` to generate a `TerminalCommand` [src/Dispatchers/ActionDispatcher.cpp:79]().
3.  **Routing**: Based on the `GlobalState` mode, the dispatcher calls the appropriate controller from the provider (e.g., `provider.getUartController().handleCommand(cmd)`) [src/Dispatchers/ActionDispatcher.cpp:115]().

**Command Routing Architecture**
```mermaid
sequenceDiagram
    participant AD as ActionDispatcher
    participant DP as DependencyProvider
    participant CT as TerminalCommandTransformer
    participant UC as UartController

    AD->>DP: getCommandTransformer()
    DP-->>AD: TerminalCommandTransformer&
    AD->>CT: transform(rawInput)
    CT-->>AD: TerminalCommand object
    
    Note over AD: Check ModeEnum (e.g., UART)
    
    AD->>DP: getUartController()
    DP-->>AD: UartController&
    AD->>UC: handleCommand(cmd)
```
**Sources:** [src/Dispatchers/ActionDispatcher.cpp:79-115](), [src/Providers/DependencyProvider.h:157-183]()

## Key Classes and Functions

### DependencyProvider Class
*   `DependencyProvider(...)`: Constructor that performs the static wiring of all system components [src/Providers/DependencyProvider.cpp:3-115]().
*   `getTerminalView() / getDeviceView()`: Returns the polymorphic view implementations used for rendering UI [src/Providers/DependencyProvider.h:114-116]().
*   `get[Protocol]Controller()`: Returns the singleton controller for a specific protocol mode (e.g., `getI2cController`, `getSpiController`) [src/Providers/DependencyProvider.h:157-180]().

### ActionDispatcher Interaction
The `ActionDispatcher` holds a reference to the `DependencyProvider` and acts as the "Glue" that connects user input to the logic registered in the provider [src/Dispatchers/ActionDispatcher.h:30]().

*   `ActionDispatcher::dispatch(raw)`: Uses transformers from the provider to interpret strings [src/Dispatchers/ActionDispatcher.cpp:47-81]().
*   `ActionDispatcher::dispatchCommand(cmd)`: Routes the command to the controller retrieved from the provider [src/Dispatchers/ActionDispatcher.cpp:86-188]().

**Sources:** [src/Providers/DependencyProvider.h:1-191](), [src/Dispatchers/ActionDispatcher.cpp:7-188](), [src/Enums/ModeEnum.h:7-34]()

---

# Page: ActionDispatcher & Command Execution Pipeline

# ActionDispatcher & Command Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Managers/AliasManager.cpp](src/Managers/AliasManager.cpp)
- [src/Managers/AliasManager.h](src/Managers/AliasManager.h)
- [src/Managers/CommandHistoryManager.cpp](src/Managers/CommandHistoryManager.cpp)
- [src/Managers/CommandHistoryManager.h](src/Managers/CommandHistoryManager.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Transformers/InstructionTransformer.cpp](src/Transformers/InstructionTransformer.cpp)
- [src/Transformers/InstructionTransformer.h](src/Transformers/InstructionTransformer.h)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)

</details>



The `ActionDispatcher` is the central orchestration engine of the ESP32 Bit Pirate. It manages the lifecycle of the firmware's execution, transitioning between protocol modes, and processing user input through a multi-stage pipeline that includes alias expansion, macro detection, repeat loops, and bytecode instruction dispatching.

## Main Run Loop & User Input

The execution entry point is the `ActionDispatcher::run()` method, which implements a blocking infinite loop [src/Dispatchers/ActionDispatcher.cpp:32-42]().

### Input Lifecycle
1.  **Prompt Rendering**: The terminal view prints the current mode prompt (e.g., `I2C>`) [src/Dispatchers/ActionDispatcher.cpp:34-35]().
2.  **`getUserAction()`**: A blocking call that captures characters from the configured `ITerminalInput`. This method handles:
    *   **ANSI Escape Sequences**: Processing arrow keys for history navigation [src/Dispatchers/ActionDispatcher.h:55]().
    *   **Tab Completion**: Invoking the `handleTabCompletion` logic against `AutoCompleteWords.h` [src/Dispatchers/ActionDispatcher.h:57-58]().
    *   **Line Editing**: Handling backspaces and character insertion [src/Dispatchers/ActionDispatcher.h:63-67]().
3.  **Dispatch**: Once "Enter" is pressed, the raw string is passed to the `dispatch()` method [src/Dispatchers/ActionDispatcher.cpp:40]().

### Action Processing Flow
The following diagram illustrates the transition from a raw string input to the execution of a specific command or instruction.

**Natural Language to Code Execution Flow**
```mermaid
graph TD
    User["User Input String"] --> AD_Dispatch["ActionDispatcher::dispatch()"]
    AD_Dispatch --> AliasExp["AliasManager::expand()"]
    AliasExp --> InstrCheck{"isInstructionCommand?"}
    
    InstrCheck -- "Yes (e.g. '[ 0x55 ]')" --> InstrTrans["InstructionTransformer::transform()"]
    InstrTrans --> InstrDisp["ActionDispatcher::dispatchInstructions()"]
    
    InstrCheck -- "No" --> RepeatCheck{"isRepeatCommand?"}
    RepeatCheck -- "Yes (e.g. 'repeat 5 ...')" --> RepeatDisp["ActionDispatcher::dispatchRepeatCommands()"]
    
    RepeatCheck -- "No" --> PipeCheck{"isPipelineCommand?"}
    PipeCheck -- "Yes (e.g. 'cmd1 || cmd2')" --> PipeDisp["ActionDispatcher::dispatchPipelineCommands()"]
    
    PipeCheck -- "No" --> SingleCmd["TerminalCommandTransformer::transform()"]
    SingleCmd --> CmdDisp["ActionDispatcher::dispatchCommand()"]
    
    CmdDisp --> ModeCheck{"Is Global Command?"}
    ModeCheck -- "Yes" --> UtilCtrl["UtilityController::handleCommand()"]
    ModeCheck -- "No" --> SpecificCtrl["Protocol Controller (e.g. I2cController)"]
```
**Sources:** [src/Dispatchers/ActionDispatcher.cpp:47-81](), [src/Transformers/TerminalCommandTransformer.cpp:143-211](), [src/Managers/AliasManager.cpp:35-43]()

---

## Command Pipeline & Alias Expansion

The system supports several pre-processing layers before a command reaches a controller.

### Alias Expansion
The `AliasManager` allows users to map short strings to complex command sequences. The `ActionDispatcher` calls `expand()` at the very beginning of the dispatch cycle [src/Dispatchers/ActionDispatcher.cpp:51](). If a match is found in the `unordered_map`, the entire line is replaced [src/Managers/AliasManager.cpp:35-43]().

### Pipeline Execution (`||`)
The `TerminalCommandTransformer` identifies pipeline commands by searching for the `||` delimiter [src/Transformers/TerminalCommandTransformer.cpp:151]().
*   **`transformMany()`**: Splits the raw string into a `std::vector<TerminalCommand>` [src/Transformers/TerminalCommandTransformer.cpp:30-84]().
*   **Execution**: `ActionDispatcher::dispatchPipelineCommands` iterates through the vector and executes each `TerminalCommand` sequentially [src/Dispatchers/ActionDispatcher.cpp:211-224]().

### Repeat Commands
The `repeat` keyword allows for automated loops.
*   **Format**: `repeat <count> <command_or_pipeline>` [src/Dispatchers/ActionDispatcher.cpp:197-198]().
*   **Logic**: The `TerminalCommandTransformer` parses the count (max 100) and replicates the nested commands into a flat list [src/Transformers/TerminalCommandTransformer.cpp:86-141]().

---

## Instruction (ByteCode) Dispatch

When the input starts with instruction tokens (e.g., `[` for start, `]` for stop, or hex values like `0x55`), the system enters the **ByteCode Pipeline**.

1.  **Transformation**: The `InstructionTransformer` converts the bracket-notation string into a vector of `Instruction` objects [src/Dispatchers/ActionDispatcher.cpp:55]().
2.  **Dispatch**: `ActionDispatcher::dispatchInstructions()` routes these to the currently active controller [src/Dispatchers/ActionDispatcher.cpp:229-270]().
3.  **Execution**: Protocol controllers (like `I2cController` or `SpiController`) implement specific logic for `ByteCodeEnum` values (START, STOP, WRITE, READ) [src/Dispatchers/ActionDispatcher.h:10]().

---

## Mode Lifecycle Management

The `ActionDispatcher` is responsible for switching between different hardware modes (e.g., UART to I2C). This involves releasing resources from the old mode and initializing the new one.

### Mode Transition Logic
When a `mode` or `m` command is detected [src/Dispatchers/ActionDispatcher.cpp:88](), the `UtilityController` handles the selection [src/Controllers/UtilityController.cpp:66-85](). Once a new mode is selected, `setCurrentMode()` is called.

**Mode Transition Sequence**
```mermaid
sequenceDiagram
    participant AD as ActionDispatcher
    participant UC as UtilityController
    participant GS as GlobalState
    participant DV as IDeviceView
    
    AD->>UC: handleModeChangeCommand(cmd)
    UC-->>AD: returns ModeEnum::I2C
    AD->>AD: setCurrentMode(ModeEnum::I2C)
    AD->>AD: releaseMode(oldMode, newMode)
    Note over AD: Resets pins/services for old mode
    AD->>GS: setCurrentMode(ModeEnum::I2C)
    AD->>DV: rerender UI for new mode
```
**Sources:** [src/Dispatchers/ActionDispatcher.cpp:86-94](), [src/Dispatchers/ActionDispatcher.cpp:275-295](), [src/Controllers/UtilityController.cpp:66-85]()

### Global vs. Mode-Specific Commands
The `ActionDispatcher` distinguishes between commands that work everywhere and those unique to a protocol:
*   **Global Commands**: Handled by `UtilityController`. Includes `help`, `logic`, `system`, `alias`, and `pullup` control (`P`/`p`) [src/Controllers/UtilityController.cpp:41-61]().
*   **Mode-Specific Commands**: Routed via a large `switch` statement in `dispatchCommand()` to the appropriate controller (e.g., `UartController`, `SpiController`) [src/Dispatchers/ActionDispatcher.cpp:107-182]().

---

## Summary of Key Entities

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `ActionDispatcher` | Main loop and high-level routing. | [src/Dispatchers/ActionDispatcher.h:14]() |
| `TerminalCommandTransformer` | Parses strings into `TerminalCommand` objects. | [src/Transformers/TerminalCommandTransformer.h:6]() |
| `InstructionTransformer` | Parses bracket notation into `ByteCode`. | [src/Transformers/InstructionTransformer.h:1]() |
| `UtilityController` | Executes global/system commands. | [src/Controllers/UtilityController.h:26]() |
| `AliasManager` | Manages and expands user-defined shortcuts. | [src/Managers/AliasManager.h:6]() |
| `ModeEnum` | Enumeration of all supported hardware modes. | [src/Enums/ModeEnum.h:7]() |

**Sources:** [src/Providers/DependencyProvider.cpp:91-115](), [src/Dispatchers/ActionDispatcher.cpp:1-20]()

---

# Page: GlobalState & Configuration Management

# GlobalState & Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Config/BootModeConfigurator.cpp](src/Config/BootModeConfigurator.cpp)
- [src/Config/BootModeConfigurator.h](src/Config/BootModeConfigurator.h)
- [src/Enums/TerminalModeEnum.h](src/Enums/TerminalModeEnum.h)
- [src/Enums/TerminalTypeEnum.h](src/Enums/TerminalTypeEnum.h)
- [src/Services/NvsService.cpp](src/Services/NvsService.cpp)
- [src/Services/NvsService.h](src/Services/NvsService.h)
- [src/States/GlobalState.h](src/States/GlobalState.h)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



The `GlobalState` class is a central singleton responsible for maintaining the runtime configuration of the ESP32 Bit Pirate firmware. It serves as the "Source of Truth" for pin assignments, protocol parameters (baud rates, frequencies), and system-wide settings like WiFi credentials and terminal modes.

## Core Architecture

`GlobalState` is implemented as a thread-safe singleton [src/States/GlobalState.h:186-189](). It stores the default hardware configuration, which can be overridden at compile-time via hardware-specific macros or at runtime via CLI commands.

### System Configuration Flow
The following diagram illustrates how `GlobalState` interacts with the initialization sequence and persistent storage.

**Configuration Initialization and Data Flow**
```mermaid
graph TD
    subgraph "Compile-Time"
        [platformio.ini] -- "Macros (e.g. LED_PIN)" --> [GlobalState_h]
    end

    subgraph "Runtime Initialization"
        [main_cpp] -- "Initialize" --> [DependencyProvider]
        [DependencyProvider] -- "Inject" --> [GlobalState]
        [NvsService] -- "Read Settings" --> [GlobalState]
    end

    subgraph "State Management"
        [GlobalState] -- "Provides Pinout" --> [ProtocolControllers]
        [GlobalState] -- "Provides Baud/Freq" --> [ProtocolServices]
        [UtilityController] -- "Update Config" --> [GlobalState]
    end

    [GlobalState] -- "Persist" --> [NvsService]
```
**Sources:** [src/States/GlobalState.h:11-189](), [src/Services/NvsService.h:20-71]()

## Pin Management & Protection

`GlobalState` manages GPIO assignments for all supported protocols. It also maintains a list of `protectedPins` to prevent protocol controllers from accidentally seizing pins reserved for system functions (like the built-in status LED or display backlights).

### Default Pin Assignments
The class defines defaults for a wide array of protocols:
*   **SPI:** CS (12), CLK (40), MISO (39), MOSI (14) [src/States/GlobalState.h:27-30]().
*   **I2C:** SCL (1), SDA (2) [src/States/GlobalState.h:93-94]().
*   **UART:** RX (1), TX (2) [src/States/GlobalState.h:75-76]().
*   **Sub-GHz (CC1101):** SCK (12), MISO (13), MOSI (14), CS (15), GDO (27) [src/States/GlobalState.h:135-139]().

### Compile-Time Overrides
For hardware targets with different layouts (e.g., M5 Cardputer vs. T-Embed), `GlobalState` uses preprocessor macros to adjust defaults:
*   **LED Pin:** Uses `LED_PIN` macro if defined, otherwise defaults to GPIO 21 [src/States/GlobalState.h:20-24]().
*   **SD Card:** Detects internal SD card presence via `SDCARD_CS_PIN` [src/States/GlobalState.h:165-169]().

**Sources:** [src/States/GlobalState.h:17-170]()

## Protocol Parameters

Beyond pins, `GlobalState` stores operational parameters that define how the hardware interfaces behave:

| Protocol | Parameter | Default Value | Code Reference |
| :--- | :--- | :--- | :--- |
| **SPI** | Frequency | 20 MHz | [src/States/GlobalState.h:31]() |
| **UART** | Baud Rate | 9600 | [src/States/GlobalState.h:72]() |
| **UART** | Config | SERIAL_8N1 | [src/States/GlobalState.h:73]() |
| **I2C** | Frequency | 100 kHz | [src/States/GlobalState.h:95]() |
| **Sub-GHz** | Frequency | 433.92 MHz | [src/States/GlobalState.h:140]() |
| **I2S** | Sample Rate | 44100 Hz | [src/States/GlobalState.h:113]() |

**Sources:** [src/States/GlobalState.h:71-144]()

## NVS Persistence & One-Shot Modes

The `NvsService` interacts with `GlobalState` to persist settings across reboots using the ESP32 Non-Volatile Storage (NVS) library. It specifically handles "One-Shot" boot modes, which allow the device to reboot into specialized adapter modes (e.g., Flashrom, OpenOCD).

### One-Shot Boot Mechanism
The `OneShotBootMode` enum [src/Services/NvsService.h:9-18]() defines specialized states that bypass the standard CLI to act as a dedicated hardware bridge.

**One-Shot Configuration Logic**
```mermaid
sequenceDiagram
    participant U as UtilityController
    participant N as NvsService
    participant B as BootModeConfigurator
    participant G as GlobalState

    U->>N: saveOneShotBootMode(FlashromSerprog)
    U->>N: saveOneShotFlashromSerprogConfig(pins, freq)
    U->>G: Reboot ESP32
    Note over B: System Restart
    B->>N: consumeOneShotBootMode()
    N-->>B: OneShotBootMode::FlashromSerprog
    B->>N: getOneShotFlashromSerprogConfig()
    B->>G: Apply Pins to SPI Bus
    Note over B: Enter FlashromSerprogAdapter::run()
```

### Persistent Fields
`NvsService` manages the following categories of data:
1.  **WiFi Credentials:** SSID and Password stored in the `wifi_settings` namespace [src/States/GlobalState.h:38-40]().
2.  **Adapter Configs:** Pin mappings for `UsbUartBridge`, `FlashromSerprog`, `SumpLogicAnalyzer`, and `OpenOcdBusPirate` [src/Services/NvsService.h:46-60]().

**Sources:** [src/Services/NvsService.cpp:7-101](), [src/Config/BootModeConfigurator.cpp:87-186]()

## Terminal & Mode State

`GlobalState` tracks the active communication channel and the current operational mode of the device:
*   **TerminalType:** Determines if the user is connected via `SerialPort`, `WiFiAp`, or `WiFiClient` [src/Enums/TerminalTypeEnum.h:4-10]().
*   **CurrentMode:** Tracks the active protocol mode (e.g., `HIZ`, `I2C`, `SPI`) [src/States/GlobalState.h:50]().
*   **IP Address:** Stores the local IP when in WiFi mode for the Web UI [src/States/GlobalState.h:43]().

**Sources:** [src/States/GlobalState.h:42-53](), [src/Enums/TerminalTypeEnum.h:4-10]()

---

# Page: Terminal & Device View Abstractions

# Terminal & Device View Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platformio.ini](platformio.ini)
- [src/Interfaces/IDeviceView.h](src/Interfaces/IDeviceView.h)
- [src/Interfaces/ITerminalView.h](src/Interfaces/ITerminalView.h)
- [src/Transformers/PinoutTransformer.cpp](src/Transformers/PinoutTransformer.cpp)
- [src/Transformers/PinoutTransformer.h](src/Transformers/PinoutTransformer.h)
- [src/Vendors/TembedWifiSetup.cpp](src/Vendors/TembedWifiSetup.cpp)
- [src/Vendors/TembedWifiSetup.h](src/Vendors/TembedWifiSetup.h)
- [src/Views/CardputerDeviceView.cpp](src/Views/CardputerDeviceView.cpp)
- [src/Views/CardputerDeviceView.h](src/Views/CardputerDeviceView.h)
- [src/Views/CardputerTerminalView.cpp](src/Views/CardputerTerminalView.cpp)
- [src/Views/CardputerTerminalView.h](src/Views/CardputerTerminalView.h)
- [src/Views/M5DeviceView.cpp](src/Views/M5DeviceView.cpp)
- [src/Views/M5DeviceView.h](src/Views/M5DeviceView.h)
- [src/Views/NoScreenDeviceView.cpp](src/Views/NoScreenDeviceView.cpp)
- [src/Views/NoScreenDeviceView.h](src/Views/NoScreenDeviceView.h)
- [src/Views/SerialTerminalView.cpp](src/Views/SerialTerminalView.cpp)
- [src/Views/SerialTerminalView.h](src/Views/SerialTerminalView.h)
- [src/Views/TdisplayDeviceView.cpp](src/Views/TdisplayDeviceView.cpp)
- [src/Views/TdisplayDeviceView.h](src/Views/TdisplayDeviceView.h)
- [src/Views/TembedDeviceView.cpp](src/Views/TembedDeviceView.cpp)
- [src/Views/TembedDeviceView.h](src/Views/TembedDeviceView.h)
- [src/Views/WebTerminalView.cpp](src/Views/WebTerminalView.cpp)
- [src/Views/WebTerminalView.h](src/Views/WebTerminalView.h)

</details>



The ESP32 Bit Pirate firmware separates user interaction into two distinct layers: the **Terminal View** (textual CLI interface) and the **Device View** (physical hardware display and specialized visualizations). These are governed by the `ITerminalView` and `IDeviceView` interfaces, allowing the system to remain agnostic of the specific hardware target (e.g., M5 Cardputer, T-Embed, or a headless DevKit).

## 1. Interface Definitions

The core of the abstraction layer resides in two pure virtual interfaces that define how the firmware communicates with the user and the hardware.

### ITerminalView
Defines the standard CLI interaction methods. Implementations handle raw character output, ANSI escape sequences for colors/clearing, and prompt rendering.
*   **Key Methods**: `print()`, `println()`, `clear()`, and `printPrompt()`.
*   **Sources**: `src/Interfaces/ITerminalView.h`

### IDeviceView
Defines the graphical and hardware-specific capabilities. This interface is responsible for rendering the pinout configuration, logic traces, and the RF waterfall.
*   **Initialization**: `initialize()` sets up display drivers (e.g., LovyanGFX or M5Unified) [src/Interfaces/IDeviceView.h:16]().
*   **Visualization**: `drawLogicTrace()`, `drawAnalogicTrace()`, and `drawWaterfall()` provide the rendering pipeline for diagnostic tools [src/Interfaces/IDeviceView.h:43-57]().
*   **Hardware Control**: `setBrightness()` and `getSharedSpiInstance()` (to prevent bus contention between the screen and external peripherals) [src/Interfaces/IDeviceView.h:19,63]().

### IInput
While not a view, the `IInput` interface (implemented by classes like `CardputerInput` or `SerialInput`) works in tandem with the views to provide a unified way for the `ActionDispatcher` to retrieve user commands via `getUserAction()`.

---

## 2. View Implementation Architecture

The firmware uses a polymorphic approach, where the `DependencyProvider` instantiates the correct implementation based on compile-time macros defined in `platformio.ini`.

### View Mapping Table

| Hardware Target | `IDeviceView` Implementation | `ITerminalView` Implementation | Drivers Used |
| :--- | :--- | :--- | :--- |
| **M5 Cardputer** | `M5DeviceView` | `CardputerTerminalView` | `M5Unified` |
| **T-Embed S3** | `TembedDeviceView` | `SerialTerminalView` | `LovyanGFX` |
| **T-Display S3** | `TdisplayDeviceView` | `SerialTerminalView` | `LovyanGFX` |
| **S3 DevKit** | `NoScreenDeviceView` | `SerialTerminalView` | Standard `Serial` |
| **Web UI** | N/A | `WebTerminalView` | WebSockets |

### Class Relationship Diagram
This diagram bridges the conceptual interfaces to the concrete entities found in the source code.

**Interface to Implementation Mapping**
```mermaid
classDiagram
    class IDeviceView {
        <<interface>>
        +initialize()*
        +show(PinoutConfig)*
        +drawLogicTrace()*
        +drawWaterfall()*
    }
    class ITerminalView {
        <<interface>>
        +print(string)*
        +println(string)*
        +printPrompt(string)*
    }

    IDeviceView <|-- M5DeviceView
    IDeviceView <|-- TembedDeviceView
    IDeviceView <|-- TdisplayDeviceView
    IDeviceView <|-- NoScreenDeviceView

    ITerminalView <|-- SerialTerminalView
    ITerminalView <|-- WebTerminalView
    ITerminalView <|-- CardputerTerminalView

    M5DeviceView : +M5.Lcd
    TembedDeviceView : +LGFX_Tembed tft
    TdisplayDeviceView : +LGFX_Tdisplay tft
    SerialTerminalView : +HardwareSerial
```
**Sources**: [src/Interfaces/IDeviceView.h:11-77](), [src/Views/M5DeviceView.h:26-59](), [src/Views/TembedDeviceView.h:93-137](), [src/Views/NoScreenDeviceView.h:7-38]()

---

## 3. Device View Rendering Pipeline

The `IDeviceView` implementations provide specialized rendering logic for various system states.

### Pinout Rendering
When a protocol mode (e.g., I2C, SPI) is activated, the `show(PinoutConfig& config)` method is called.
*   **Logic**: It retrieves mappings from `PinoutConfig::getMappings()` and renders them as labeled boxes on the screen [src/Views/M5DeviceView.cpp:59-97]().
*   **Detail View**: If more than 4 pins are mapped, the view switches to `showDetailedConfig()` to handle the list [src/Views/M5DeviceView.cpp:68-71]().

### Logic Trace & Analog Plotter
The logic analyzer and analog plotter use a buffer-based rendering pipeline.
*   **Logic Trace**: `drawLogicTrace()` iterates through a `std::vector<uint8_t>` buffer, drawing horizontal lines for state and vertical lines for transitions (edges) [src/Views/TembedDeviceView.cpp:89-121]().
*   **Analog Trace**: `drawAnalogicTrace()` scales 8-bit values to the display height and connects points using `tft.drawLine()` [src/Views/TdisplayDeviceView.cpp:111-132]().

### Waterfall Spectrum
Used primarily in Sub-GHz and Wi-Fi modes, the waterfall renders a scrolling history of signal levels.
*   **Data Flow**: The `drawWaterfall()` function is called per row. If `rowIndex == 0`, it clears the screen and draws the header/footer (start/end frequencies and units) [src/Views/TembedDeviceView.cpp:160-208]().
*   **Visualization**: It draws a horizontal green line whose width is proportional to the `level` (0-100) centered on the `midX` axis [src/Views/TembedDeviceView.cpp:224-234]().

**Rendering Data Flow**
```mermaid
graph TD
    subgraph "Data Source"
        A["LogicService/SubGhzService"] -- "buffer/level" --> B["ActionDispatcher"]
    end
    subgraph "Abstraction Layer"
        B -- "IDeviceView::draw..." --> C["Concrete View (e.g. TembedDeviceView)"]
    end
    subgraph "Hardware Layer"
        C -- "tft.drawFastHLine()" --> D["ST7789 Display"]
        C -- "M5.Lcd.pushImage()" --> E["Cardputer Screen"]
    end
```
**Sources**: [src/Views/TembedDeviceView.cpp:146-235](), [src/Views/M5DeviceView.cpp:115-149]()

---

## 4. Terminal View Implementations

### SerialTerminalView
The primary interface for PC-based interaction. It initializes the ESP32-S3 USB CDC Serial port [src/Views/SerialTerminalView.cpp:4-8](). It uses standard ANSI escape codes for screen management:
*   `ESC[2J`: Erase screen [src/Views/SerialTerminalView.cpp:53]().
*   `ESC[H`: Move cursor to home [src/Views/SerialTerminalView.cpp:55]().

### WebTerminalView
Relays all terminal output to connected WebSocket clients. This allows the browser-based CLI to stay in sync with the physical device. It utilizes an "echo filter" to prevent commands sent from the web from being printed back to the web terminal twice.

### CardputerTerminalView
A specialized implementation for the M5 Cardputer that renders the CLI directly on the built-in 240x135 screen, handling font scaling and line wrapping to ensure readability on the small form factor.

---

## 5. Hardware-Specific Drivers

The firmware leverages `LovyanGFX` for T-Embed and T-Display targets to achieve high-performance rendering.

*   **T-Embed (LGFX_Tembed)**: Configures a 170x320 ST7789 panel using `SPI2_HOST` with a write frequency of 40MHz [src/Views/TembedDeviceView.h:46-49]().
*   **T-Display (LGFX_Tdisplay)**: Configures the same panel type but uses an 8-bit parallel bus (`Bus_Parallel8`) for significantly higher throughput [src/Views/TdisplayDeviceView.h:18-44]().
*   **M5 Cardputer**: Uses the `M5Unified` library which abstracts the screen, speaker, and buttons into a single global `M5` object [src/Views/M5DeviceView.h:6]().

**Sources**: [src/Views/TembedDeviceView.h:36-91](), [src/Views/TdisplayDeviceView.h:18-73](), [platformio.ini:50-60]()

---

# Page: CLI Engine & Utility Commands

# CLI Engine & Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)

</details>



The CLI Engine is the primary interface for user interaction in the ESP32 Bit Pirate firmware. It is responsible for transforming raw text input into executable `TerminalCommand` objects, managing command pipelines, and providing a suite of global utility tools that transcend specific protocol modes.

### System Overview

The engine operates as a pipeline that bridges user input (from Serial, Web, or local keyboard) to the appropriate controller logic. It utilizes a sophisticated parsing layer that supports command chaining and fuzzy matching to improve user experience on resource-constrained hardware.

#### Command Execution Flow
The following diagram illustrates how a raw string is processed by the system:

```mermaid
graph TD
    User["User Input String"] --> TCT["TerminalCommandTransformer::transform()"]
    TCT --> Norm["normalizeRaw()"]
    Norm --> AC["autoCorrectRoot() / autoCorrectSubCommand()"]
    AC --> CMD["TerminalCommand Object"]
    CMD --> AD["ActionDispatcher::execute()"]
    AD --> UC{"Is Global Command?"}
    UC -- "Yes" --> Util["UtilityController::handleCommand()"]
    UC -- "No" --> Mode["Current Protocol Controller"]
```
**Sources:** [src/Transformers/TerminalCommandTransformer.cpp:7-28](), [src/Controllers/UtilityController.cpp:41-61]()

---

### TerminalCommandTransformer & Command Parsing

The `TerminalCommandTransformer` is the core parsing engine. It handles more than just simple string splitting; it manages the lifecycle of a command from raw text to structured data.

*   **Normalization:** Converts input to lowercase and handles common protocol aliases (e.g., `onewire` to `1wire`) [src/Transformers/TerminalCommandTransformer.h:25-48]().
*   **Autocorrection:** Uses a Levenshtein-style edit distance algorithm (`scoreTightEditDistance`) to suggest or correct mistyped commands against the `autoCompleteWords` database [src/Transformers/TerminalCommandTransformer.cpp:213-233]().
*   **Pipelines:** Supports command chaining using the `||` operator, allowing multiple commands to be queued in a single line via `transformMany()` [src/Transformers/TerminalCommandTransformer.cpp:30-84]().
*   **Repetition:** The `repeat` command allows batch execution of commands (e.g., `repeat 10 write 0xAA`) [src/Transformers/TerminalCommandTransformer.cpp:86-141]().

For details, see [TerminalCommandTransformer & Command Parsing](#3.1).

---

### UtilityController — Global Commands

The `UtilityController` manages "Global Commands"—actions that are available regardless of the current protocol mode (UART, I2C, SPI, etc.). These commands typically interact with system-wide resources like GPIOs, the built-in screen, or NVS storage.

| Command | Function | Code Entity |
| :--- | :--- | :--- |
| `logic` | Real-time logic analyzer on device screen | `UtilityController::handleLogicAnalyzer` |
| `analogic` | Analog signal plotter | `UtilityController::handleAnalogic` |
| `wizard` | GPIO activity and protocol detection | `UtilityController::handleWizard` |
| `P / p` | Global Pull-up Enable/Disable | `UtilityController::handleEnablePullups` |
| `system` | Display hardware/firmware metadata | `UtilityController::handleSystem` |
| `alias` | Create custom command shortcuts | `UtilityController::handleAlias` |
| `profile` | Save/Load pin configurations | `UtilityController::handleProfile` |

**Sources:** [src/Controllers/UtilityController.cpp:41-61](), [src/Controllers/UtilityController.h:52-93]()

For details, see [UtilityController — Global Commands](#3.2).

---

### HelpShell & AutoComplete

The help system is context-aware. The `HelpShell` class provides documentation based on the active `ModeEnum`, ensuring the user only sees relevant commands for the protocol they are currently using.

*   **Mode-Specific Help:** When `help` is called, the system identifies the current mode and triggers specific help routines (e.g., `cmdUart()`, `cmdI2c()`) [src/Shells/HelpShell.cpp:48-75]().
*   **Tab Completion:** The engine utilizes a static dictionary defined in `AutoCompleteWords.h` to power tab-completion in both the serial terminal and the Web UI [src/Data/AutoCompleteWords.h:1-82]().
*   **Instruction Syntax:** Help screens provide examples of the "Bracket Notation" used for raw bus interaction (e.g., `[0xAA r:8]`) [src/Shells/HelpShell.cpp:136-161]().

#### Help System Architecture

```mermaid
graph LR
    subgraph "Shell Space"
        HS["HelpShell::run()"]
        MEM["ModeEnumMapper"]
    end

    subgraph "Data Space"
        ACW["autoCompleteWords[]"]
        GCMDS["General Commands List"]
    end

    HS --> MEM
    HS --> GCMDS
    ACW -.-> "Terminal Input Logic"
```
**Sources:** [src/Shells/HelpShell.cpp:11-43](), [src/Data/AutoCompleteWords.h:1-10]()

For details, see [HelpShell & AutoComplete](#3.3).

---

### Related Entities

*   **`TerminalCommand`**: The data model representing a parsed command [src/Models/TerminalCommand.h]().
*   **`ArgTransformer`**: Utility for converting string arguments into hex, decimal, or binary data [src/Transformers/ArgTransformer.h]().
*   **`AliasManager`**: Persists and expands user-defined command aliases [src/Managers/AliasManager.h]().

**Sources:** [src/Controllers/UtilityController.cpp:1-36](), [src/Transformers/TerminalCommandTransformer.h:1-16]()

---

# Page: TerminalCommandTransformer & Command Parsing

# TerminalCommandTransformer & Command Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)
- [src/Transformers/AtTransformer.cpp](src/Transformers/AtTransformer.cpp)
- [src/Transformers/AtTransformer.h](src/Transformers/AtTransformer.h)
- [src/Transformers/JsonTransformer.cpp](src/Transformers/JsonTransformer.cpp)
- [src/Transformers/JsonTransformer.h](src/Transformers/JsonTransformer.h)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)

</details>



The command parsing engine is responsible for converting raw string input from the user into structured `TerminalCommand` objects. This process involves normalization, autocorrection using edit distance algorithms, expansion of pipeline operators, and data type conversion via the `ArgTransformer`.

## Command Transformation Pipeline

The transformation process begins when raw input is passed to the `TerminalCommandTransformer`. This class handles the structural parsing of commands, including subcommands and arguments.

### Data Flow: String to TerminalCommand

The system follows a linear path to resolve a command:

1.  **Normalization**: Trimming whitespace and converting the "root" command to lowercase [src/Transformers/TerminalCommandTransformer.cpp:213-233]().
2.  **Structural Splitting**: The string is split into `root`, `subcommand`, and `args` [src/Transformers/TerminalCommandTransformer.cpp:11-22]().
3.  **Autocorrection**: The root and subcommands are compared against known valid keywords using a "Tight Edit Distance" (Levenshtein-based) to fix typos [src/Transformers/TerminalCommandTransformer.cpp:24-25]().
4.  **Alias Expansion**: Protocol aliases (e.g., `serial` → `uart`, `bt` → `bluetooth`) are resolved [src/Transformers/TerminalCommandTransformer.h:25-48]().

### Parsing Architecture Diagram

The following diagram illustrates how the `TerminalCommandTransformer` bridges the gap between raw user input and the internal `TerminalCommand` model.

**Command Normalization and Correction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        Raw["'  UART sniff  '"]
        Typo["'uort sniff'"]
    end

    subgraph "Code Entity Space (Processing)"
        TCT["TerminalCommandTransformer::transform()"]
        Norm["normalizeRaw()"]
        AC["autoCorrectRoot()"]
        Aliases["Alias Table Mapping"]
    end

    subgraph "TerminalCommand Object"
        Root["setRoot('uart')"]
        Sub["setSubcommand('sniff')"]
    end

    Raw --> TCT
    Typo --> TCT
    TCT --> Norm
    Norm --> AC
    AC --> Aliases
    Aliases --> Root
    Root --> Sub
```
Sources: [src/Transformers/TerminalCommandTransformer.cpp:7-28](), [src/Transformers/TerminalCommandTransformer.h:25-48]()

---

## Pipeline and Repeat Execution

The firmware supports advanced CLI features such as command chaining (pipelining) and loops.

### Command Pipelining (`||`)
The `transformMany` function identifies the pipeline operator `||` and splits the input into a vector of discrete `TerminalCommand` objects [src/Transformers/TerminalCommandTransformer.cpp:30-84](). This allows users to execute multiple operations in sequence (e.g., `m uart || config || sniff`).

### Repeat Commands
The `repeat` command allows a sequence of commands to be executed multiple times. The `transformRepeatCommand` function parses the iteration count and the nested command string, then expands them into a flat vector of commands [src/Transformers/TerminalCommandTransformer.cpp:86-141]().
*   **Max Iterations**: 100 [src/Transformers/TerminalCommandTransformer.cpp:107]().
*   **Nesting**: Recursive repeat commands are prohibited to prevent stack overflows [src/Transformers/TerminalCommandTransformer.cpp:123-125]().

---

## ArgTransformer: Data Conversion

While `TerminalCommandTransformer` handles command structure, the `ArgTransformer` is used by Controllers (like `SpiController` or `UtilityController`) to convert the `args` string into usable C++ types.

### Key Conversion Functions

| Function | Purpose | Example |
| :--- | :--- | :--- |
| `parseByte` | Parses hex (0x) or decimal byte | `"0xFF"` → `255` |
| `parseByteList` | Converts space-separated string to byte vector | `"0x01 10 0xAA"` → `{0x01, 0x0A, 0xAA}` |
| `parseHexOrDec32` | Parses 32-bit integers in various bases | `"0x12345678"` → `305419896` |
| `parseHexBytes` | Extracts raw bytes from a hex string | `"AABBCC"` → `{0xAA, 0xBB, 0xCC}` |
| `formatHexAscii` | Formats a buffer into a standard hex-dump view | `[0x41, 0x42]` → `"41 42  AB"` |

Sources: [src/Transformers/ArgTransformer.cpp:4-18](), [src/Transformers/ArgTransformer.cpp:20-36](), [src/Transformers/ArgTransformer.cpp:111-132](), [src/Transformers/ArgTransformer.cpp:165-194]()

---

## Command Dispatch Integration

The `UtilityController` acts as the primary consumer of these transformed commands for global system actions. It uses the `TerminalCommand` root to route to specific handlers.

**Utility Command Routing**
```mermaid
graph LR
    subgraph "Input Source"
        TC["TerminalCommand"]
    end

    subgraph "UtilityController::handleCommand"
        Root{"cmd.getRoot()"}
        H_Help["handleHelp()"]
        H_Mode["handleModeChangeCommand()"]
        H_Logic["handleLogicAnalyzer()"]
        H_Sys["handleSystem()"]
    end

    TC --> Root
    Root -- "'help' / '?'" --> H_Help
    Root -- "'mode' / 'm'" --> H_Mode
    Root -- "'logic'" --> H_Logic
    Root -- "'system'" --> H_Sys
```
Sources: [src/Controllers/UtilityController.cpp:41-61](), [src/Controllers/UtilityController.cpp:66-85]()

### Mode Change Logic
When a mode change is requested (e.g., `m spi`), the `UtilityController` uses the `ModeEnumMapper` to convert the subcommand string into a `ModeEnum` [src/Controllers/UtilityController.cpp:72-73](). If no subcommand is provided, it triggers an interactive selection menu [src/Controllers/UtilityController.cpp:90-128]().

### Implementation Details: Edit Distance
The autocorrection logic uses `scoreTightEditDistance` to find the closest match in `AutoCompleteWords.h` [src/Transformers/TerminalCommandTransformer.cpp:25](). This allows the system to remain user-friendly on small keyboards (like the M5 Cardputer) where typos are common.

Sources: [src/Transformers/TerminalCommandTransformer.cpp:1-28](), [src/Controllers/UtilityController.cpp:1-61](), [src/Transformers/ArgTransformer.h:1-58]()

---

# Page: UtilityController — Global Commands

# UtilityController — Global Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Analyzers/BinaryAnalyzer.cpp](src/Analyzers/BinaryAnalyzer.cpp)
- [src/Analyzers/BinaryAnalyzer.h](src/Analyzers/BinaryAnalyzer.h)
- [src/Analyzers/PinAnalyzer.cpp](src/Analyzers/PinAnalyzer.cpp)
- [src/Analyzers/PinAnalyzer.h](src/Analyzers/PinAnalyzer.h)
- [src/Analyzers/SubGhzAnalyzer.cpp](src/Analyzers/SubGhzAnalyzer.cpp)
- [src/Analyzers/SubGhzAnalyzer.h](src/Analyzers/SubGhzAnalyzer.h)
- [src/Controllers/ExpanderController.cpp](src/Controllers/ExpanderController.cpp)
- [src/Controllers/FmController.cpp](src/Controllers/FmController.cpp)
- [src/Controllers/FmController.h](src/Controllers/FmController.h)
- [src/Controllers/I2sController.cpp](src/Controllers/I2sController.cpp)
- [src/Controllers/I2sController.h](src/Controllers/I2sController.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Services/I2sService.cpp](src/Services/I2sService.cpp)
- [src/Services/I2sService.h](src/Services/I2sService.h)
- [src/Services/SystemService.cpp](src/Services/SystemService.cpp)
- [src/Services/SystemService.h](src/Services/SystemService.h)
- [src/Shells/GuideShell.cpp](src/Shells/GuideShell.cpp)
- [src/Shells/GuideShell.h](src/Shells/GuideShell.h)
- [src/Shells/ProfileShell.cpp](src/Shells/ProfileShell.cpp)
- [src/Shells/ProfileShell.h](src/Shells/ProfileShell.h)
- [src/Shells/SysInfoShell.cpp](src/Shells/SysInfoShell.cpp)
- [src/Shells/SysInfoShell.h](src/Shells/SysInfoShell.h)
- [src/Transformers/ProfileTransformer.cpp](src/Transformers/ProfileTransformer.cpp)
- [src/Transformers/ProfileTransformer.h](src/Transformers/ProfileTransformer.h)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)

</details>



The `UtilityController` acts as the primary dispatcher for global system commands that are available across all protocol modes. It manages hardware-level utilities such as logic analysis, analog plotting, pin diagnostics, pull-up resistor control, and system information shells.

## Command Dispatch Pipeline

Global commands are intercepted by the `ActionDispatcher` and routed to `UtilityController::handleCommand`. The controller uses the root string of a `TerminalCommand` to delegate execution to specific handlers or sub-shells.

### Logic & Command Mapping

| Command Root | Function | Description |
|:---|:---|:---|
| `help`, `h`, `?` | `handleHelp()` | Displays global utility help via `HelpShell`. |
| `mode`, `m` | `handleModeChangeCommand()` | Transitions the firmware between protocol modes. |
| `P` / `p` | `handleEnablePullups()` / `handleDisablePullups()` | Toggles internal pull-up resistors for the active mode's pins. |
| `logic` | `handleLogicAnalyzer()` | Activates the digital logic analyzer view on the device screen. |
| `analogic` | `handleAnalogic()` | Activates the analog plotter/oscilloscope view. |
| `system`, `sys` | `handleSystem()` | Launches the `SysInfoShell` for hardware/memory diagnostics. |
| `guide`, `man` | `handleGuide()` | Launches the `GuideShell` for interactive documentation. |
| `wizard` | `handleWizard()` | Starts the `PinAnalyzer` to detect activity on all available GPIOs. |
| `listen` | `handleListen()` | Uses I2S to convert digital pin transitions into audible frequencies. |
| `alias` | `handleAlias()` | Manages command shortcuts via the `AliasManager`. |
| `hex`, `dec` | `handleHex()` | Performs base conversion for user-provided values. |
| `delay`, `delayms` | `handleDelay()` | Blocks execution (useful in command pipelines `||`). |

**Sources:** [src/Controllers/UtilityController.cpp:41-61](), [src/Controllers/UtilityController.h:47-60]()

## Implementation Architecture

The `UtilityController` utilizes dependency injection to interact with various hardware services and interactive shells.

### Utility Command Flow
Title: Global Command Routing Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input: 'logic 500'"]
    end

    subgraph "Code Entity Space"
        TCT["TerminalCommandTransformer"]
        UC["UtilityController"]
        DV["IDeviceView"]
        PS["PinService"]
        GS["GlobalState"]

        Input --> TCT
        TCT -- "TerminalCommand{root: 'logic'}" --> UC
        UC -- "handleLogicAnalyzer()" --> DV
        UC -- "getCurrentMode()" --> GS
        UC -- "setInputPullup()" --> PS
    end
```
**Sources:** [src/Controllers/UtilityController.cpp:6-36](), [src/Transformers/TerminalCommandTransformer.cpp:7-28]()

## Logic Analyzer & Analog Plotter

These commands leverage the `IDeviceView` abstraction to render real-time waveforms on the physical screen (e.g., M5 Cardputer or T-Display S3).

- **`logic [freq]`**: Configures the digital logic analyzer. It reads the pins associated with the current `ModeEnum` and displays transitions.
- **`analogic`**: Uses the ESP32-S3 ADC to sample pins and render a scrolling waveform.
- **`listen`**: Routed to `I2sController`, this command initializes the `I2sService` to map GPIO state changes to the onboard speaker or buzzer, allowing "auditory sniffing" of bus activity.

**Sources:** [src/Controllers/UtilityController.cpp:45-46](), [src/Controllers/I2sController.cpp:72-122](), [src/Services/I2sService.cpp:37-63]()

## System Diagnostics (SysInfoShell)

The `handleSystem()` method invokes the `SysInfoShell::run()` loop. This interactive shell provides deep visibility into the ESP32-S3 SoC and the firmware's runtime state.

### Key Diagnostic Areas
- **Memory**: Reports Stack usage (via `uxTaskGetStackHighWaterMark`), Heap free/total, and PSRAM availability.
- **Hardware**: Displays Chip model, revision, CPU frequency, and internal temperature.
- **Storage**: Lists partitions, LittleFS filesystem usage, and NVS (Non-Volatile Storage) entry statistics.
- **Network**: Displays MAC addresses and current WiFi/IP status.

Title: System Information Data Flow
```mermaid
graph LR
    subgraph "Shell Layer"
        SIS["SysInfoShell"]
    end

    subgraph "Service Layer"
        SS["SystemService"]
        LFS["LittleFsService"]
        WS["WifiService"]
    end

    subgraph "Hardware Layer"
        ESP["esp_system.h"]
        PART["esp_partition.h"]
        NVS["nvs.h"]
    end

    SIS -- "getChipModel()" --> SS
    SIS -- "getPartitions()" --> SS
    SS -- "esp_chip_info()" --> ESP
    SS -- "esp_partition_find()" --> PART
    SS -- "nvs_get_stats()" --> NVS
```
**Sources:** [src/Shells/SysInfoShell.cpp:23-50](), [src/Services/SystemService.cpp:50-100](), [src/Services/SystemService.cpp:274-300]()

## Pin Analyzer (Wizard)

The `wizard` command starts the `PinAnalyzer`. This utility scans all GPIOs defined in the `GlobalState` for the current hardware target and reports:
1. **Static State**: Whether a pin is High or Low.
2. **Activity**: Frequency of transitions (PWM, data clocks, etc.).
3. **Protocol Guessing**: Attempts to identify likely protocols based on pin behavior.

**Sources:** [src/Controllers/UtilityController.cpp:50](), [src/Analyzers/PinAnalyzer.cpp:10-40]()

## Pull-up Control

The `P` (Enable) and `p` (Disable) commands provide a quick way to toggle internal pull-up resistors. The specific pins affected depend on the active `ModeEnum`.

| Mode | Pins Affected |
|:---|:---|
| **I2C** | SDA, SCL |
| **SPI** | MISO |
| **UART** | RX |
| **1-Wire** | DQ |
| **JTAG** | All scan pins |

**Sources:** [src/Controllers/UtilityController.cpp:133-178](), [src/Controllers/UtilityController.cpp:183-210]()

## Alias Management

The `alias` command triggers the `AliasManager` via `handleAlias()`. This allows users to map complex command chains (pipelines) to a single keyword.
- **Data Flow**: Aliases are stored in the `GlobalState` and persisted to NVS.
- **Expansion**: During command parsing in `ActionDispatcher`, the `AliasManager` expands the root command before it reaches the `TerminalCommandTransformer`.

**Sources:** [src/Controllers/UtilityController.cpp:56](), [src/Managers/AliasManager.cpp:15-35]()

---

# Page: HelpShell & AutoComplete

# HelpShell & AutoComplete

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Managers/UserInputManager.cpp](src/Managers/UserInputManager.cpp)
- [src/Managers/UserInputManager.h](src/Managers/UserInputManager.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)

</details>



The ESP32 Bit Pirate provides a comprehensive assistance system designed to guide users through the various protocol modes and command syntax. This is achieved through two primary mechanisms: the `HelpShell`, which provides context-aware documentation, and the `AutoCompleteWords.h` data table, which enables tab-completion within the terminal interface.

## HelpShell

The `HelpShell` class is a specialized interactive component responsible for displaying command documentation. It is designed to be context-aware, automatically suggesting help for the currently active protocol mode while allowing the user to browse documentation for other modes [src/Shells/HelpShell.cpp:11-24]().

### Implementation & Logic Flow

When `HelpShell::run` is invoked, it retrieves a list of all available protocol modes using the `ModeEnumMapper` [src/Shells/HelpShell.cpp:12-13](). It then presents an interactive selection menu via the `UserInputManager` [src/Shells/HelpShell.cpp:38-42]().

The documentation is organized into static string arrays for each mode, ensuring minimal memory overhead while providing detailed descriptions of command arguments and syntax [src/Shells/HelpShell.cpp:101-137]().

#### HelpShell Execution Pipeline

The following diagram illustrates how the `HelpShell` interacts with the terminal and user input to display documentation.

**HelpShell Data Flow**
```mermaid
graph TD
    A["ActionDispatcher"] -- "calls" --> B["HelpShell::run(currentMode)"]
    B -- "ModeEnumMapper::getProtocolNames" --> C["Generate Menu List"]
    C -- "userInputManager.readValidatedChoiceIndex" --> D["User Selection"]
    D -- "switch(choice)" --> E["cmdUart()"]
    D -- "switch(choice)" --> F["cmdI2c()"]
    D -- "switch(choice)" --> G["cmdSpi()"]
    E -- "printLines()" --> H["terminalView.println()"]
    F -- "printLines()" --> H
    G -- "printLines()" --> H
```
*Sources: [src/Shells/HelpShell.cpp:11-78](), [src/Shells/HelpShell.h:20-40]()*

### Per-Mode Documentation
Each protocol controller (e.g., `UartController`) contains a reference to the `HelpShell` and delegates help requests to it [src/Controllers/UartController.cpp:31, 60](). This ensures that the documentation remains consistent across the entire system.

| Method | Purpose | Example Commands Documented |
| :--- | :--- | :--- |
| `cmdGeneral()` | Global system commands | `mode`, `alias`, `logic`, `wizard`, `pullup` |
| `cmdUart()` | UART specific operations | `autobaud`, `bridge`, `at`, `xmodem`, `sniff` |
| `cmdI2c()` | I2C bus operations | `scan`, `identify`, `glitch`, `flood`, `monitor` |
| `cmdDio()` | Digital I/O control | `set`, `pulse`, `servo`, `pwm`, `toggle` |

*Sources: [src/Shells/HelpShell.cpp:98-194]()*

---

## AutoComplete

The AutoComplete system enhances the CLI experience by allowing users to complete commands using the `Tab` key. This system relies on a centralized static table of strings defined in `AutoCompleteWords.h`.

### AutoCompleteWords.h Structure
The file `src/Data/AutoCompleteWords.h` contains a null-terminated array of C-strings (`autoCompleteWords`) [src/Data/AutoCompleteWords.h:1-82](). This table includes:
1.  **Global Commands**: `help`, `mode`, `man`, `system`, etc. [src/Data/AutoCompleteWords.h:4-5]()
2.  **Protocol-Specific Commands**: `autobaud` (UART), `discovery` (I2C), `sdcard` (SPI), `deauth` (WiFi) [src/Data/AutoCompleteWords.h:11-41]()
3.  **Mode Shortcuts**: Pre-defined strings for quick mode switching like `m uart` or `mode i2c` [src/Data/AutoCompleteWords.h:69-79]()

### User Input Integration
The `UserInputManager` handles the low-level logic for capturing keypresses. While the specific tab-completion matching logic often resides in the terminal implementation (Web or Serial), the `UserInputManager::getLine` function provides the foundation for interactive character handling, including backspace and arrow key navigation [src/Managers/UserInputManager.cpp:3-91]().

**Input & AutoComplete Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User types 'autob' + TAB"]
    end

    subgraph "Code Entity Space"
        Table["autoCompleteWords[] in AutoCompleteWords.h"]
        Manager["UserInputManager::getLine()"]
        View["ITerminalView / WebUI"]
    end

    Input --> Manager
    Manager -- "matches prefix" --> Table
    Table -- "returns 'autobaud'" --> View
```
*Sources: [src/Data/AutoCompleteWords.h:1-82](), [src/Managers/UserInputManager.cpp:3-91]()*

### Key Functions and Classes

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `HelpShell` | Class managing the help menu and per-mode text output. | [src/Shells/HelpShell.h:12-25]() |
| `autoCompleteWords` | Static array of all valid CLI tokens for tab-completion. | [src/Data/AutoCompleteWords.h:1-82]() |
| `UserInputManager` | Provides `getLine()` and validated input methods used by HelpShell. | [src/Managers/UserInputManager.cpp:3-95]() |
| `ModeEnumMapper` | Utility used by HelpShell to resolve mode names for the menu. | [src/Shells/HelpShell.cpp:12-13]() |

*Sources: [src/Shells/HelpShell.cpp:3-8](), [src/Managers/UserInputManager.h:12-41](), [src/Data/AutoCompleteWords.h:1-82]()*

---

# Page: Protocol Controllers

# Protocol Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Transformers/InstructionTransformer.cpp](src/Transformers/InstructionTransformer.cpp)
- [src/Transformers/InstructionTransformer.h](src/Transformers/InstructionTransformer.h)

</details>



Protocol Controllers are the specialized handlers responsible for managing specific communication modes (e.g., UART, SPI, I2C). When the `ActionDispatcher` identifies a command intended for the active mode, it delegates execution to the corresponding controller [src/Dispatchers/ActionDispatcher.cpp:107-182](). These controllers orchestrate interactions between the user terminal, hardware services, and specialized shells.

## System Overview

The firmware operates as a multi-mode system where only one protocol mode is active at a time. Modes are defined in the `ModeEnum` [src/Enums/ModeEnum.h:7-34]() and mapped to human-readable strings via `ModeEnumMapper` [src/Enums/ModeEnum.h:36-118]().

### Mode Selection and Lifecycle
Users switch modes using the `mode` or `m` command. This process is handled by the `UtilityController` and managed by the `ActionDispatcher` [src/Dispatchers/ActionDispatcher.cpp:88-94](). 

1. **De-configuration**: The system releases resources from the current mode (e.g., detaching interrupts or releasing pins).
2. **Re-configuration**: The new controller initializes its required pins and hardware peripherals through its associated Service.
3. **UI Update**: The terminal prompt and device view (pinout display) are updated to reflect the new mode [src/Dispatchers/ActionDispatcher.cpp:149-151]().

### Controller Hierarchy
The following diagram illustrates how the `DependencyProvider` wires controllers to their respective services and shells.

**Protocol Controller Architecture**
```mermaid
graph TD
    DP["DependencyProvider"] -- "instantiates" --> UC["UartController"]
    DP -- "instantiates" --> SC["SpiController"]
    DP -- "instantiates" --> IC["I2cController"]
    
    UC -- "uses" --> US["UartService"]
    UC -- "uses" --> UAS["UartAtShell"]
    
    SC -- "uses" --> SS["SpiService"]
    SC -- "uses" --> SFS["SpiFlashShell"]
    
    IC -- "uses" --> IS["I2cService"]
    IC -- "uses" --> IES["I2cEepromShell"]
    
    US -- "interacts" --> Hardware["ESP32-S3 Peripherals"]
    SS -- "interacts" --> Hardware
    IS -- "interacts" --> Hardware

    subgraph "Code Entities"
    UC
    SC
    IC
    US
    SS
    IS
    end
```
**Sources:** [src/Providers/DependencyProvider.cpp:91-115](), [src/Providers/DependencyProvider.h:156-181]()

---

## ByteCode Instruction Interface

A core feature of the Bit Pirate is the ability to execute low-level bus operations using "Instruction" syntax (e.g., `[ 0x55 r:4 ]`).

### Instruction Parsing
The `InstructionTransformer` identifies commands starting with `[` (Bus Start), `{` (Macro), or `>` (Bus Write) [src/Transformers/InstructionTransformer.cpp:159-168](). It tokenizes the input and converts it into a vector of `ByteCode` objects [src/Transformers/InstructionTransformer.cpp:97-146]().

### Supported Syntax
* **Data**: Hex (`0xAA`), Decimal (`170`), or String literals (`"Hello"`).
* **Repetition**: Symbols followed by a colon (e.g., `r:10` to read 10 bytes) [src/Transformers/InstructionTransformer.cpp:207-228]().
* **Bus Syntax**: `[` and `]` typically represent Start and Stop conditions for protocols like I2C or SPI CS assertions [src/Transformers/InstructionTransformer.cpp:100-143]().

**Sources:** [src/Transformers/InstructionTransformer.h:12-32](), [src/Transformers/InstructionTransformer.cpp:3-95]()

---

## Protocol Groups

The following protocol groups are implemented as distinct controllers. Each group provides a standard set of commands for bus interaction, sniffing, and device-specific shells.

### 4.1 [UART & Half-Duplex UART](#4.1)
Managed by `UartController` and `HdUartController`. Supports standard asynchronous serial communication, autobaud detection, and XMODEM transfers. It includes an `UartAtShell` for interacting with Hayes-compatible modems and an `UartEmulationShell`.
**Sources:** [src/Providers/DependencyProvider.cpp:92,97](), [src/Shells/HelpShell.h:23-24]()

### 4.2 [SPI & SPI Flash/EEPROM](#4.2)
Managed by `SpiController`. Provides master/slave transactions and passive sniffing. It features specialized shells for JEDEC ID detection and raw hex editing of SPI Flash and EEPROM chips.
**Sources:** [src/Providers/DependencyProvider.cpp:98](), [src/Shells/HelpShell.h:26]()

### 4.3 [I2C](#4.3)
Managed by `I2cController`. Features include bus scanning, address identification, and a dedicated `I2cEepromShell`. It also supports advanced features like bus jamming and health analysis.
**Sources:** [src/Providers/DependencyProvider.cpp:93](), [src/Shells/HelpShell.h:25]()

### 4.4 [1-Wire, 2-Wire & 3-Wire Protocols](#4.4)
Includes `OneWireController` (for iButton and DS2431), `TwoWireController` (SmartCards), and `ThreeWireController` (93C46 series EEPROMs). Each includes specialized shells for reading and cloning device data.
**Sources:** [src/Providers/DependencyProvider.cpp:94,100,101](), [src/Shells/HelpShell.h:22,27,28]()

### 4.5 [Digital I/O & LED Control](#4.5)
`DioController` provides direct GPIO manipulation, PWM, and servo control. `LedController` manages addressable LED strips (WS2812B, SK6812) using the `LedService`.
**Sources:** [src/Providers/DependencyProvider.cpp:102,103](), [src/Shells/HelpShell.h:29,30]()

### 4.6 [CAN Bus, JTAG & Miscellaneous Protocols](#4.6)
Covers industrial and debug protocols:
* **CAN**: `CanController` for automotive bus interaction.
* **JTAG**: `JtagController` for boundary scan and hardware debugging.
* **Expander**: `ExpanderController` for controlling external GPIO expanders via UART [src/Controllers/ExpanderController.h:13-28]().
**Sources:** [src/Providers/DependencyProvider.cpp:99,107](), [src/Shells/HelpShell.h:35,37,44]()

---

# Page: UART & Half-Duplex UART

# UART & Half-Duplex UART

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/HdUartController.cpp](src/Controllers/HdUartController.cpp)
- [src/Controllers/HdUartController.h](src/Controllers/HdUartController.h)
- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Data/UartAtCommands.h](src/Data/UartAtCommands.h)
- [src/Data/WelcomeScreen.h](src/Data/WelcomeScreen.h)
- [src/Services/HdUartService.cpp](src/Services/HdUartService.cpp)
- [src/Services/HdUartService.h](src/Services/HdUartService.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)
- [src/Shells/UartAtShell.cpp](src/Shells/UartAtShell.cpp)
- [src/Shells/UartAtShell.h](src/Shells/UartAtShell.h)
- [src/Shells/UartEmulationShell.cpp](src/Shells/UartEmulationShell.cpp)
- [src/Shells/UartEmulationShell.h](src/Shells/UartEmulationShell.h)

</details>



This section provides a technical deep dive into the UART (Universal Asynchronous Receiver-Transmitter) and HDUART (Half-Duplex UART) subsystems. These components facilitate asynchronous serial communication, protocol sniffing, automated baud rate detection, and advanced terminal-based emulation and file transfers.

## System Architecture

The UART subsystem is built on a layered architecture where the `UartController` manages user interaction and command orchestration, while the `UartService` handles the low-level hardware abstraction using the ESP32-S3's `HardwareSerial` and `driver/uart` components.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level UART features map to specific classes and methods within the codebase.

| Feature | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Baud Rate Detection** | `UartService::detectBaudByEdge` | Uses ISR-based edge counting [src/Services/UartService.h:62](). |
| **Command Shell** | `UartController::handleCommand` | Dispatches CLI strings to specific handlers [src/Controllers/UartController.cpp:39-61](). |
| **AT Commands** | `UartAtShell` | Interactive shell for modem/GSM testing [src/Shells/UartAtShell.cpp:17-31](). |
| **File Transfer** | `XModem` | Integrated via `UartService` for Y/XMODEM support [src/Services/UartService.h:45-47](). |
| **Emulation** | `UartEmulationShell` | Generates synthetic NMEA, Boot, or Shell data [src/Shells/UartEmulationShell.cpp:20-54](). |

**Sources:** [src/Controllers/UartController.h:22-146](), [src/Services/UartService.h:17-105](), [src/Shells/UartAtShell.h:1-20]().

### Data Flow Diagram

This diagram shows the flow of data during a `bridge` operation, where the Bit Pirate acts as a transparent serial relay.

```mermaid
graph TD
    subgraph "User Interface"
        A["ITerminalView (CLI)"]
        B["IInput (Keyboard)"]
    end

    subgraph "Controller Layer"
        C["UartController::handleBridge"]
    end

    subgraph "Service Layer"
        D["UartService::read/write"]
        E["HardwareSerial (Serial1)"]
    end

    subgraph "External Hardware"
        F["Target Device (TX/RX)"]
    end

    B -- "User Typed Char" --> C
    C -- "uartService.write()" --> D
    D -- "bit-bang/UART HW" --> E
    E -- "Physical Signal" --> F
    F -- "Serial Data" --> E
    E -- "uartService.available()" --> D
    D -- "uartService.read()" --> C
    C -- "terminalView.print()" --> A
```
**Sources:** [src/Controllers/UartController.cpp:84-106](), [src/Services/UartService.cpp:124-138]().

---

## UartController & UartService

The `UartController` is the primary entry point for all UART-related CLI commands. It maintains the state of the UART configuration and delegates hardware operations to the `UartService`.

### Key Functions
- **`handleAutoBaud()`**: Triggers the baud rate detection logic. It uses a list of standard baud rates defined in `kBaudRates` [src/Services/UartService.h:81-100]() and attempts to find the best match by measuring signal edge intervals.
- **`handleSniff()`**: Monitors serial lines. It supports both `sniffraw` (Hexdump via `ArgTransformer::formatHexAscii`) and `snifftxt` (ASCII display) [src/Controllers/UartController.cpp:56-58]().
- **`handleInstruction()`**: Executes a sequence of `ByteCode` objects, allowing for scripted interactions like "Write 'AT', then read 64 bytes" [src/Controllers/UartController.cpp:66-79]().

### Configuration Logic
UART configuration is persistent and managed through `GlobalState`. The `ensureConfigured()` method [src/Controllers/UartController.h:45]() checks if the current hardware settings match the requested parameters (Baud, Data Bits, Parity, Stop Bits) before executing any bus-destructive commands.

**Sources:** [src/Controllers/UartController.cpp:39-61](), [src/Services/UartService.cpp:6-54]().

---

## Autobaud Detection (ISR-based)

The Bit Pirate implements a high-precision autobaud detection mechanism. Instead of simple sampling, it uses Interrupt Service Routines (ISRs) to count signal edges and measure the time between them.

```mermaid
sequenceDiagram
    participant HW as "GPIO (RX Pin)"
    participant ISR as "UartService::onGpioEdge"
    participant SVC as "UartService::detectBaudByEdge"
    
    SVC->>ISR: Attach Interrupt (CHANGE)
    Note over HW, ISR: Target device starts sending data
    HW->>ISR: Signal Edge Detected
    ISR->>ISR: Store micros() in edgeIntervals
    ISR->>ISR: Increment intervalCount
    Note over SVC: Window (300ms) expires
    SVC->>SVC: Calculate median/min interval
    SVC->>SVC: Match against kBaudRates
    SVC->>ISR: Detach Interrupt
    SVC-->>User: Return Detected Baud
```
**Sources:** [src/Services/UartService.h:62-79](), [src/Services/UartService.cpp:24-52]().

---

## Half-Duplex UART (HDUART)

The `HdUartController` and `HdUartService` provide support for single-wire serial communication where TX and RX share the same GPIO.

- **Echo Cancellation**: Since TX and RX are physically tied, the ESP32 "hears" its own transmissions. The `handleBridge` function in `HdUartController` implements an `echoBuffer` to filter out local transmissions from the terminal view [src/Controllers/HdUartController.cpp:36-66]().
- **Dynamic Pin Reconfiguration**: The service handles the rapid switching of GPIO modes or uses the ESP32's internal loopback/half-duplex UART features to manage the single-line bus [src/Services/HdUartService.cpp:1-40]().

**Sources:** [src/Controllers/HdUartController.h:14-50](), [src/Services/HdUartService.h:1-25]().

---

## Specialized Shells

### UART AT Shell
The `UartAtShell` provides a structured environment for interacting with modems and ESP-AT compatible devices. It utilizes a static database of commands defined in `UartAtCommands.h`.

- **Mode Selection**: Users can select profiles like `SimPin`, `Network`, or `Gps_Vendor` [src/Data/UartAtCommands.h:84-104]().
- **Argument Validation**: The shell prompts for required arguments and validates them against types like `AtArgType::Phone` or `AtArgType::HexBytes` [src/Shells/UartAtShell.cpp:169-222]().

### UART Emulation Shell
The `UartEmulationShell` allows the Bit Pirate to mimic other devices. This is useful for testing host software without having the actual hardware.
- **GPS Emulation**: Generates valid NMEA sentences (`GNRMC`, `GNGGA`, etc.) with incrementing coordinates and time [src/Shells/UartEmulationShell.cpp:62-201]().
- **Boot Emulation**: Mimics a U-Boot sequence to test automated terminal scrapers [src/Shells/UartEmulationShell.cpp:203-230]().

**Sources:** [src/Shells/UartAtShell.cpp:17-75](), [src/Shells/UartEmulationShell.cpp:20-54](), [src/Data/UartAtCommands.h:27-80]().

---

## XMODEM File Transfer

The system supports XMODEM for sending and receiving files to/from the target device's serial console.

| Function | Description |
| :--- | :--- |
| `handleXmodemSend` | Reads a file from the Bit Pirate SD card/LittleFS and transmits it using the XMODEM protocol [src/Controllers/UartController.cpp:54](). |
| `handleXmodemReceive` | Receives a binary stream and saves it to a local path [src/Controllers/UartController.cpp:91](). |
| `initXmodem` | Configures the `XModem` library with specific block sizes (128 or 1024) and CRC settings [src/Services/UartService.cpp:260-264](). |

**Sources:** [src/Services/UartService.cpp:227-270](), [src/Controllers/UartController.h:88-94]().

---

# Page: SPI & SPI Flash/EEPROM

# SPI & SPI Flash/EEPROM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Services/SdService.cpp](src/Services/SdService.cpp)
- [src/Services/SdService.h](src/Services/SdService.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Shells/I2cEepromShell.cpp](src/Shells/I2cEepromShell.cpp)
- [src/Shells/I2cEepromShell.h](src/Shells/I2cEepromShell.h)
- [src/Shells/OneWireEepromShell.cpp](src/Shells/OneWireEepromShell.cpp)
- [src/Shells/OneWireEepromShell.h](src/Shells/OneWireEepromShell.h)
- [src/Shells/SdCardShell.cpp](src/Shells/SdCardShell.cpp)
- [src/Shells/SdCardShell.h](src/Shells/SdCardShell.h)
- [src/Shells/SpiEepromShell.cpp](src/Shells/SpiEepromShell.cpp)
- [src/Shells/SpiEepromShell.h](src/Shells/SpiEepromShell.h)
- [src/Shells/SpiFlashShell.cpp](src/Shells/SpiFlashShell.cpp)
- [src/Shells/SpiFlashShell.h](src/Shells/SpiFlashShell.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)

</details>



The SPI subsystem provides a comprehensive suite for interacting with Serial Peripheral Interface devices. It includes a high-level `SpiController` for user interaction, a `SpiService` for hardware abstraction, specialized shells for SPI Flash and EEPROM chips, and a ByteCode engine for executing complex bus transactions.

## Architecture & Data Flow

The SPI implementation is divided into three layers: the **Controller** (command routing), the **Shells** (domain-specific logic for Flash/EEPROM/SD), and the **Service** (low-level hardware interaction and ByteCode execution).

### SPI System Overview
This diagram illustrates the relationship between the CLI input, the specialized shells, and the underlying hardware service.

```mermaid
graph TD
    subgraph "CLI Layer"
        A["SpiController::handleCommand()"]
        B["SpiController::handleInstruction()"]
    end

    subgraph "Shell Layer"
        C["SpiFlashShell"]
        D["SpiEepromShell"]
        E["SdCardShell"]
    end

    subgraph "Service Layer"
        F["SpiService"]
        G["SdService"]
        H["ByteCode Engine"]
    end

    A -->|"flash"| C
    A -->|"eeprom"| D
    A -->|"sdcard"| E
    B --> H
    C & D --> F
    E --> G
    H --> F
    F -->|"SPI.h"| I["ESP32 Hardware SPI"]
```
Sources: [src/Controllers/SpiController.cpp:27-47](), [src/Controllers/SpiController.h:45-56]()

## SpiService: Hardware Abstraction

`SpiService` manages the physical SPI bus. It handles standard master transactions, specialized flash commands (JEDEC ID, page programming), and passive sniffing via a slave-mode implementation.

### Key Capabilities
*   **Master Transactions**: Managed via `beginTransaction()` and `endTransaction()`, utilizing `SPISettings` with user-defined frequencies [src/Services/SpiService.cpp:18-26]().
*   **Flash Operations**: Implementation of standard JEDEC commands such as `0x9F` (Read ID), `0x03` (Read Data), `0x06` (Write Enable), and `0x20` (Sector Erase) [src/Services/SpiService.cpp:32-103]().
*   **Passive Sniffing (Slave Mode)**: Uses `ESP32SPISlave` to listen on the bus. It captures data into a `std::deque<std::vector<uint8_t>>` which is then retrieved by the controller [src/Services/SpiService.cpp:235-244]().

### ByteCode Execution Engine
The `executeByteCode` function allows the execution of arbitrary SPI sequences defined by the `ByteCode` model.

| Instruction | Action | Implementation |
| :--- | :--- | :--- |
| `Start` | Pull CS Low | `beginTransaction()` [src/Services/SpiService.cpp:183-188]() |
| `Stop` | Pull CS High | `endTransaction()` [src/Services/SpiService.cpp:190-195]() |
| `Write` | Send Data | `SPI.transfer(data)` repeated $N$ times [src/Services/SpiService.cpp:197-201]() |
| `Read` | Receive Data | `SPI.transfer(0x00)` repeated $N$ times [src/Services/SpiService.cpp:203-209]() |
| `DelayMs/Us` | Wait | `delay()` or `delayMicroseconds()` [src/Services/SpiService.cpp:212-218]() |

Sources: [src/Services/SpiService.cpp:177-231](), [src/Services/SpiService.h:13-66]()

## SPI Flash & EEPROM Shells

### SpiFlashShell
Dedicated to NOR Flash memory chips. It provides tools for reverse engineering and patching firmware.
*   **Probing**: Reads the JEDEC ID and matches it against `FlashDatabase.h` to identify manufacturer and capacity [src/Shells/SpiFlashShell.cpp:55-84]().
*   **Analysis**: Integrates with `BinaryAnalyzer` to scan for file signatures (e.g., JFIF, ELF) and secrets (e.g., Private Keys) [src/Shells/SpiFlashShell.cpp:105-150]().
*   **Patching**: The `writeFlashPatch` function performs a Read-Modify-Write operation: it reads a 4KB sector, modifies the specific bytes in RAM, erases the sector, and rewrites the modified data [src/Services/SpiService.cpp:151-176]().

### SpiEepromShell
Interfaces with SPI EEPROMs (e.g., 25LCxxx series) using the `EEPROM_SPI_WE` library.
*   **Initialization**: Configures page size and memory density based on user selection from `models` array [src/Shells/SpiEepromShell.cpp:21-48]().
*   **Data Access**: Provides high-level methods for reading/writing ASCII strings or raw hex bytes [src/Shells/SpiEepromShell.cpp:132-149]().

Sources: [src/Shells/SpiFlashShell.cpp:21-50](), [src/Shells/SpiEepromShell.cpp:20-78](), [src/Services/SpiService.cpp:151-176]()

## SD Card Integration

The `handleSdCard` function in `SpiController` facilitates mounting SD cards using either the global SPI pins or internal SD-specific pins defined in `GlobalState` [src/Controllers/SpiController.cpp:170-186]().

1.  **Selection**: The user is prompted to use internal pins (if available on the hardware target) or current SPI pins.
2.  **Mounting**: `SdService::configure` initializes the filesystem [src/Controllers/SpiController.cpp:193-198]().
3.  **Shell**: Handover to `SdCardShell` for file operations (ls, cd, cat, etc.) [src/Controllers/SpiController.cpp:207]().

Sources: [src/Controllers/SpiController.cpp:170-213]()

## Sniffer & Slave Mode Implementation

The sniffer allows passive monitoring of an existing SPI bus by acting as a high-speed slave.

```mermaid
sequenceDiagram
    participant U as User/Input
    participant C as SpiController
    participant S as SpiService
    participant H as ESP32 Hardware (Slave)

    U->>C: "sniff" command
    C->>S: startSlave(sclk, miso, mosi, cs)
    S->>H: Configure SPI Slave ISR
    Note over H: Captures data when CS is LOW
    loop Until [ENTER]
        C->>S: getSlaveData()
        S->>C: std::vector<uint8_t> packets
        C->>U: Print Hex Dump
    end
    C->>S: stopSlave()
    S->>C: end()
```

The `handleSniff` method allows the user to select whether to sniff the `MOSI` or `MISO` line by remapping the slave's input pin [src/Controllers/SpiController.cpp:52-81](). Data is captured into a thread-safe `slaveBuffer` via an Interrupt Service Routine (ISR) callback [src/Services/SpiService.cpp:242-245]().

Sources: [src/Controllers/SpiController.cpp:52-107](), [src/Services/SpiService.cpp:233-260]()

---

# Page: I2C

# I2C

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/I2cController.cpp](src/Controllers/I2cController.cpp)
- [src/Controllers/I2cController.h](src/Controllers/I2cController.h)
- [src/Data/AsciiHid.h](src/Data/AsciiHid.h)
- [src/Data/FlashDatabase.h](src/Data/FlashDatabase.h)
- [src/Data/I2cKnownAdresses.h](src/Data/I2cKnownAdresses.h)
- [src/Data/InfraredProtocolDefinitions.h](src/Data/InfraredProtocolDefinitions.h)
- [src/Data/NmapUtils.h](src/Data/NmapUtils.h)
- [src/Data/PcmSoundTestComplete.h](src/Data/PcmSoundTestComplete.h)
- [src/Services/I2cService.cpp](src/Services/I2cService.cpp)
- [src/Services/I2cService.h](src/Services/I2cService.h)
- [src/Shells/I2cEepromShell.cpp](src/Shells/I2cEepromShell.cpp)
- [src/Shells/I2cEepromShell.h](src/Shells/I2cEepromShell.h)
- [src/Shells/OneWireEepromShell.cpp](src/Shells/OneWireEepromShell.cpp)
- [src/Shells/OneWireEepromShell.h](src/Shells/OneWireEepromShell.h)
- [src/Shells/SpiEepromShell.cpp](src/Shells/SpiEepromShell.cpp)
- [src/Shells/SpiEepromShell.h](src/Shells/SpiEepromShell.h)
- [src/Shells/SpiFlashShell.cpp](src/Shells/SpiFlashShell.cpp)
- [src/Shells/SpiFlashShell.h](src/Shells/SpiFlashShell.h)
- [src/Vendors/i2c_sniffer.cpp](src/Vendors/i2c_sniffer.cpp)
- [src/Vendors/i2c_sniffer.h](src/Vendors/i2c_sniffer.h)

</details>



The I2C subsystem provides a comprehensive toolset for interacting with Inter-Integrated Circuit buses. It includes standard master operations (scanning, reading, writing), passive sniffing via high-speed interrupts, slave emulation for logging master commands, and advanced security-oriented features such as glitching and bus jamming.

## System Architecture

The I2C implementation is split into a controller-service pattern. The `I2cController` manages user interaction and CLI command parsing, while the `I2cService` handles low-level hardware abstraction using the ESP32 `Wire` library and custom bit-banging routines.

### Code Entity Map

| System Component | Code Entity | Responsibility |
|:---|:---|:---|
| **Command Handler** | `I2cController` | Dispatches CLI commands like `scan`, `sniff`, `write`. [src/Controllers/I2cController.cpp:28-50]() |
| **Bus Logic** | `I2cService` | Wraps `Wire.h` and implements bit-bang recovery/glitching. [src/Services/I2cService.h:19-103]() |
| **Passive Sniffer** | `i2c_sniffer` | ISR-based non-intrusive bus monitoring. [src/Vendors/i2c_sniffer.cpp:167-218]() |
| **EEPROM Logic** | `I2cEepromShell` | Interactive shell for 24-series EEPROMs. [src/Shells/I2cEepromShell.cpp:17-58]() |
| **Address Database** | `i2cKnownAddresses` | Static lookup table for device identification. [src/Data/I2cKnownAdresses.h:11-191]() |

### Data Flow Diagram

This diagram illustrates how a user command flows through the I2C subsystem to the physical hardware.

```mermaid
graph TD
    User["User Input"] --> AC["ActionDispatcher"]
    AC --> IC["I2cController::handleCommand"]
    
    subgraph "Execution Layer"
        IC -->|"Standard Ops"| IS["I2cService"]
        IC -->|"Sniffing"| SN["i2c_sniffer (ISR)"]
        IC -->|"EEPROM"| ES["I2cEepromShell"]
    end
    
    IS -->|"Wire.h"| HW["Physical I2C Bus"]
    IS -->|"gpio_set_level"| BB["Bit-Bang Glitching"]
    SN -->|"AttachInterrupt"| ISR["GPIO ISR"]
```
Sources: [src/Controllers/I2cController.cpp:28-50](), [src/Services/I2cService.cpp:4-18](), [src/Vendors/i2c_sniffer.cpp:207-218]()

## Passive Sniffing (i2c_sniffer)

The I2C sniffer is implemented as a non-intrusive listener that does not join the bus as a master or slave [src/Vendors/i2c_sniffer.cpp:4-7](). It uses high-speed GPIO interrupts to capture transitions on SCL and SDA.

### Implementation Details
- **Interrupts**: `i2cTriggerOnRaisingSCL` captures data bits on SCL rising edges [src/Vendors/i2c_sniffer.cpp:108-134](). `i2cTriggerOnChangeSDA` detects START and STOP conditions by checking SDA state when SCL is high [src/Vendors/i2c_sniffer.cpp:136-164]().
- **Buffering**: Uses a dual-ring buffer system. An `eventRing` (2048 entries) stores compact 16-bit events from the ISR [src/Vendors/i2c_sniffer.cpp:61-66](). A `charRing` (8192 entries) stores the formatted ASCII output for the terminal [src/Vendors/i2c_sniffer.cpp:69-74]().
- **Performance**: Optimized for 400kHz buses on the ESP32-S3's 240MHz core [src/Vendors/i2c_sniffer.cpp:10-14]().

Sources: [src/Vendors/i2c_sniffer.cpp:10-14](), [src/Vendors/i2c_sniffer.cpp:61-74](), [src/Vendors/i2c_sniffer.cpp:108-164]()

## I2C EEPROM Shell

The `I2cEepromShell` provides specialized functions for 24-series I2C EEPROMs (e.g., 24LC256). It supports chips from 1 Kbit to 2 Mbit [src/Shells/I2cEepromShell.h:37-52]().

### Key Features
- **Binary Analysis**: Integrates with `BinaryAnalyzer` to detect file signatures and secrets within the memory dump [src/Shells/I2cEepromShell.cpp:75-110]().
- **Page Management**: Handles page-aligned writes and timing via the `SparkFun_External_EEPROM` library [src/Services/I2cService.h:94]().
- **Raw Dumping**: Provides a raw binary dump mode specifically for Python scripting and data extraction [src/Shells/I2cEepromShell.cpp:162-167]().

Sources: [src/Shells/I2cEepromShell.cpp:75-110](), [src/Shells/I2cEepromShell.h:37-52](), [src/Services/I2cService.h:94]()

## Security & Analysis Tools

### Glitch and Jam Attacks
The `I2cService` implements several "attacks" to test device robustness:
- **`rapidStartStop`**: Floods the bus with START/STOP conditions to confuse device state machines [src/Services/I2cService.cpp:57-57]().
- **`overReadAttack`**: Requests more data than a device expects to check for buffer overflows [src/Services/I2cService.cpp:60-60]().
- **`jam`**: Uses bit-banging to hold the bus or inject noise, effectively performing a Denial of Service on the I2C bus [src/Controllers/I2cController.cpp:41-41]().

### Bus Health Analysis
The `handleHealth` function in `I2cController` performs timing analysis [src/Controllers/I2cController.cpp:47-47](). It tracks:
- **ACK/NACK ratios**: Percentage of successful transmissions [src/Controllers/I2cController.h:39-40]().
- **Timing Statistics**: Minimum, maximum, and average response times in microseconds, including jitter analysis [src/Controllers/I2cController.h:41-58]().

Sources: [src/Services/I2cService.h:57-66](), [src/Controllers/I2cController.h:37-59](), [src/Controllers/I2cController.cpp:41-47]()

## Slave Emulation

The firmware can emulate an I2C slave to log what a master device is attempting to do.
- **Hardware**: Uses the second I2C peripheral (`Wire1`) to act as a slave [src/Services/I2cService.cpp:131-138]().
- **Logging**: Captures master writes and read requests into a thread-safe `slaveLog` vector [src/Services/I2cService.cpp:165-205]().
- **Response**: By default, the slave responds with an incrementing counter for read requests [src/Services/I2cService.cpp:202-204]().

Sources: [src/Services/I2cService.cpp:131-142](), [src/Services/I2cService.cpp:165-205]()

## Command Reference Summary

| Command | Function | Description |
|:---|:---|:---|
| `scan` | `handleScan` | Brute-force address scan (1-127). [src/Controllers/I2cController.cpp:66-91]() |
| `identify` | `handleIdentify` | Cross-references address against `I2cKnownAdresses.h`. [src/Controllers/I2cController.cpp:33-33]() |
| `sniff` | `handleSniff` | Starts the ISR-based passive sniffer. [src/Controllers/I2cController.cpp:96-128]() |
| `write` | `handleWrite` | Write `[val]` to `[reg]` at `[addr]`. [src/Controllers/I2cController.cpp:177-225]() |
| `monitor` | `handleMonitor` | Continuously polls all registers to detect changes. [src/Controllers/I2cController.cpp:44-44]() |
| `recover` | `handleRecover` | Bit-bangs 9 clock pulses to release stuck SDA lines. [src/Services/I2cService.cpp:253-253]() |

Sources: [src/Controllers/I2cController.cpp:28-50](), [src/Data/I2cKnownAdresses.h:11-191]()

---

# Page: 1-Wire, 2-Wire & 3-Wire Protocols

# 1-Wire, 2-Wire & 3-Wire Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/demo5.gif](images/demo5.gif)
- [src/Controllers/CanController.cpp](src/Controllers/CanController.cpp)
- [src/Controllers/OneWireController.cpp](src/Controllers/OneWireController.cpp)
- [src/Controllers/OneWireController.h](src/Controllers/OneWireController.h)
- [src/Controllers/RfidController.cpp](src/Controllers/RfidController.cpp)
- [src/Controllers/ThreeWireController.cpp](src/Controllers/ThreeWireController.cpp)
- [src/Controllers/ThreeWireController.h](src/Controllers/ThreeWireController.h)
- [src/Controllers/TwoWireController.cpp](src/Controllers/TwoWireController.cpp)
- [src/Controllers/TwoWireController.h](src/Controllers/TwoWireController.h)
- [src/Services/OneWireService.cpp](src/Services/OneWireService.cpp)
- [src/Services/OneWireService.h](src/Services/OneWireService.h)
- [src/Services/ThreeWireService.cpp](src/Services/ThreeWireService.cpp)
- [src/Services/ThreeWireService.h](src/Services/ThreeWireService.h)
- [src/Services/TwoWireService.cpp](src/Services/TwoWireService.cpp)
- [src/Services/TwoWireService.h](src/Services/TwoWireService.h)
- [src/Shells/IbuttonShell.cpp](src/Shells/IbuttonShell.cpp)
- [src/Shells/IbuttonShell.h](src/Shells/IbuttonShell.h)
- [src/Shells/SmartCardShell.cpp](src/Shells/SmartCardShell.cpp)
- [src/Shells/SmartCardShell.h](src/Shells/SmartCardShell.h)
- [src/Shells/ThreeWireEepromShell.cpp](src/Shells/ThreeWireEepromShell.cpp)
- [src/Shells/ThreeWireEepromShell.h](src/Shells/ThreeWireEepromShell.h)

</details>



This section documents the implementation of low-pin-count serial protocols within the ESP32 Bit Pirate. These include the Dallas 1-Wire bus (used for iButtons and DS24xx series EEPROMs), a custom 2-Wire implementation (primarily for SLE44xx smartcards), and the 3-Wire (Microwire) protocol used by 93xx series EEPROMs.

## 1-Wire Protocol

The 1-Wire implementation supports device discovery (ROM scanning), memory access, and specialized shells for iButton cloning and DS2431 EEPROM management.

### Architecture & Data Flow

The `OneWireController` acts as the command dispatcher, while `OneWireService` wraps the low-level bus timing. The system supports both direct CLI commands and `ByteCode` execution for automated scripts.

1.  **Command Handling**: `OneWireController::handleCommand` routes user input to specific handlers like `handleScan`, `handleRead`, or `handleIbutton` [src/Controllers/OneWireController.cpp:29-40]().
2.  **ByteCode Execution**: The `OneWireService::executeByteCode` function translates standard Bit Pirate instructions (Start, Stop, Read, Write) into 1-Wire bus operations [src/Services/OneWireService.cpp:107-146]().
3.  **Specialized Shells**: For complex interactions, the controller hands off control to `IbuttonShell` or `OneWireEepromShell` [src/Controllers/OneWireController.cpp:35-36]().

### ROM Scanning and Identification
The `handleScan` function performs a bus search to identify all connected devices, calculating the CRC8 for each ROM ID to ensure data integrity [src/Controllers/OneWireController.cpp:56-83]().

### iButton Writing (RW1990)
A specialized function `OneWireService::writeRw1990` implements the specific bit-banging timing required to program write-once or rewritable iButton clones by toggling pin modes between `INPUT_PULLUP` and `OUTPUT` [src/Services/OneWireService.cpp:34-84]().

### 1-Wire Entity Map
The following diagram maps the logical 1-Wire components to their implementation classes.

Title: 1-Wire Code Entity Map
```mermaid
graph TD
    subgraph "Controller Layer"
        OWC["OneWireController"]
    end

    subgraph "Service Layer"
        OWS["OneWireService"]
        OW_LIB["OneWire (Library)"]
    end

    subgraph "Shell Layer"
        IBS["IbuttonShell"]
        OWES["OneWireEepromShell"]
    end

    OWC -->|dispatch| OWS
    OWC -->|handover| IBS
    OWC -->|handover| OWES
    OWS -->|wraps| OW_LIB
    OWES -->|uses| OWS
    IBS -->|uses| OWS
```
Sources: [src/Controllers/OneWireController.h:16-47](), [src/Services/OneWireService.h:7-110](), [src/Controllers/OneWireController.cpp:29-40]()

---

## 2-Wire Protocol (Smartcards)

The 2-Wire mode is specifically designed for synchronous protocols like those used in SLE4442/SLE4428 smartcards. It features a software-based sniffer and a dedicated `SmartCardShell`.

### Implementation Details
*   **Pin Configuration**: Uses CLK, IO, and RST pins [src/Controllers/TwoWireController.cpp:125-144]().
*   **Sniffer**: Implements an ISR-based sniffer that captures transitions on the CLK and IO lines. It uses a ring buffer (`SniffEvent`) to store events for later processing in the main loop [src/Services/TwoWireService.h:79-109]().
*   **ATR (Answer To Reset)**: The `TwoWireService::performSmartCardAtr` function handles the specific power-on/reset sequence required to wake smartcards and read their 4-byte header [src/Services/TwoWireService.cpp:140-157]().

### Smartcard Operations
The `TwoWireService` provides high-level methods for:
*   `unlockSmartCard`: Comparing a 3-byte PSC (Programmable Security Code) [src/Services/TwoWireService.h:55]().
*   `dumpSmartCardFullMemory`: Reading the 256-byte main memory, 4-byte security memory, and 4-byte protection memory [src/Services/TwoWireService.cpp:229-252]().

Title: 2-Wire Sniffer Data Flow
```mermaid
graph LR
    subgraph "Hardware"
        CLK_PIN["CLK GPIO"]
        IO_PIN["IO GPIO"]
    end

    subgraph "ISR Context"
        CLK_ISR["onClkRisingISR"]
        IO_ISR["onIoChangeISR"]
        Q["SniffEvent Ring Buffer"]
    end

    subgraph "Main Loop"
        TWC["TwoWireController::handleSniff"]
        TWS["TwoWireService::getNextSniffEvent"]
    end

    CLK_PIN --> CLK_ISR
    IO_PIN --> IO_ISR
    CLK_ISR --> Q
    IO_ISR --> Q
    TWC --> TWS
    TWS --> Q
```
Sources: [src/Services/TwoWireService.h:79-109](), [src/Controllers/TwoWireController.cpp:43-113](), [src/Services/TwoWireService.cpp:55-108]()

---

## 3-Wire Protocol (Microwire EEPROM)

The 3-Wire implementation supports the Microwire protocol (CS, SK, DI, DO) commonly used by 93C46 through 93C86 EEPROMs.

### EEPROM Shell Features
The `ThreeWireEepromShell` provides an interactive interface for managing these chips [src/Shells/ThreeWireEepromShell.cpp:15-71]():
1.  **Model Selection**: Supports 93C46, 93C56, 93C66, 93C76, and 93C86 [src/Services/ThreeWireService.cpp:80-87]().
2.  **Organization Support**: Allows switching between 8-bit and 16-bit modes, which affects addressing and data width [src/Shells/ThreeWireEepromShell.cpp:33-42]().
3.  **Operations**: Includes Probing (blank check), Reading, Writing, Dumping, and Erasing [src/Shells/ThreeWireEepromShell.cpp:63-69]().

### Service Logic
The `ThreeWireService` abstracts the bit-banging logic via an internal `eeprom` structure [src/Services/ThreeWireService.cpp:3-8](). It manages the `Write Enable` (EWEN) and `Write Disable` (EWDS) instructions required before any modification of the memory [src/Services/ThreeWireService.cpp:67-73]().

| Feature | 1-Wire | 2-Wire | 3-Wire |
| :--- | :--- | :--- | :--- |
| **Controller** | `OneWireController` | `TwoWireController` | `ThreeWireController` |
| **Primary Service** | `OneWireService` | `TwoWireService` | `ThreeWireService` |
| **Pins Required** | 1 (Data) | 3 (CLK, IO, RST) | 4 (CS, SK, DI, DO) |
| **Sniffer Support** | Yes (Software) | Yes (ISR-based) | No |
| **Specialized Shell** | iButton, EEPROM | Smartcard | 93xx EEPROM |

### Protocol Interaction Diagram
This diagram shows how user commands travel through the system to the physical pins.

Title: Protocol Command Execution Flow
```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant C as ProtocolController
    participant S as ProtocolService
    participant H as ESP32 GPIO

    U->>C: handleCommand("read")
    C->>C: ensureConfigured()
    C->>S: readByte() / read8()
    S->>H: gpio_set_level(CLK, 1)
    S->>H: gpio_get_level(IO/DO)
    H-->>S: Bit State
    S-->>C: Data Byte
    C-->>U: Display Hex/ASCII
```
Sources: [src/Controllers/ThreeWireController.cpp:83-97](), [src/Services/TwoWireService.cpp:68-90](), [src/Shells/ThreeWireEepromShell.cpp:108-161]()

---

# Page: Digital I/O & LED Control

# Digital I/O & LED Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/DioController.cpp](src/Controllers/DioController.cpp)
- [src/Controllers/DioController.h](src/Controllers/DioController.h)
- [src/Controllers/LedController.cpp](src/Controllers/LedController.cpp)
- [src/Controllers/LedController.h](src/Controllers/LedController.h)
- [src/Enums/LedChipsetEnum.h](src/Enums/LedChipsetEnum.h)
- [src/Enums/LedProtocolEnum.h](src/Enums/LedProtocolEnum.h)
- [src/Services/LedService.cpp](src/Services/LedService.cpp)
- [src/Services/LedService.h](src/Services/LedService.h)
- [src/Services/PinService.cpp](src/Services/PinService.cpp)
- [src/Services/PinService.h](src/Services/PinService.h)

</details>



This section covers the implementation of Digital Input/Output (DIO) operations and addressable LED control. These systems provide the fundamental ability to interact with hardware pins at a low level (GPIO, PWM, Servos) and a high level (FastLED-driven strip control).

## DioController & PinService

The `DioController` acts as the CLI interface for GPIO operations, while `PinService` provides a hardware abstraction layer over the ESP32-S3's peripheral drivers, including GPIO, LEDC (for PWM/Servo), and ADC.

### Implementation Details
The `DioController` dispatches commands to specialized handlers for reading, setting, and monitoring pins [src/Controllers/DioController.cpp:29-46](). It relies on `PinService` to perform the actual hardware state changes [src/Controllers/DioController.cpp:13-24]().

Key capabilities include:
*   **Pin Monitoring**: The `handleScan` function provides real-time activity detection across multiple GPIOs, calculating edge counts and high/low sample ratios [src/Controllers/DioController.cpp:112-202]().
*   **Signal Generation**: Supports PWM frequency and duty cycle configuration [src/Services/PinService.cpp:71-102](), as well as Servo angle mapping (typically 50Hz with 1ms-2ms pulses) [src/Services/PinService.cpp:104-127]().
*   **Internal Resistors**: Manages `INPUT_PULLUP` and `INPUT_PULLDOWN` states, tracking the current configuration in a `pullState` map [src/Services/PinService.cpp:4-17]().

### DIO Data Flow and Entity Mapping

The following diagram illustrates how CLI commands are transformed into hardware signals through the controller and service layers.

**DIO Entity Interaction**
```mermaid
graph TD
    subgraph "CLI Space"
        A["TerminalCommand"] --> B["DioController::handleCommand"]
    end

    subgraph "Logic Space"
        B -- "set/read/pwm" --> C["PinService"]
        C -- "track state" --> D["pullState Map"]
        C -- "track active" --> E["activePwmPins Vector"]
    end

    subgraph "Hardware Space (ESP32-S3)"
        C -- "gpio_get_level" --> F["GPIO Peripheral"]
        C -- "ledcWrite" --> G["LEDC Peripheral (PWM)"]
        C -- "pinMode" --> H["IOMUX / GPIO Matrix"]
    end

    style A stroke-dasharray: 5 5
    style F stroke-width:2px
    style G stroke-width:2px
```
Sources: [src/Controllers/DioController.cpp:29-46](), [src/Services/PinService.cpp:34-35](), [src/Services/PinService.cpp:71-102](), [src/Services/PinService.h:27-31]().

### GPIO Command Summary
| Command | Class Method | Service Call | Description |
| :--- | :--- | :--- | :--- |
| `read` | `handleReadPin` | `pinService.read()` | Reads digital state (0/1) [src/Controllers/DioController.cpp:51-61](). |
| `set` | `handleSetPin` | `pinService.setHigh/Low()` | Sets pin direction and state [src/Controllers/DioController.cpp:66-107](). |
| `pwm` | `handlePwm` | `pinService.setupPwm()` | Configures frequency and duty cycle [src/Services/PinService.cpp:71-102](). |
| `servo` | `handleServo` | `pinService.setServoAngle()` | Maps 0-180° to 50Hz PWM pulse [src/Services/PinService.cpp:104-127](). |
| `scan` | `handleScan` | `pinService.read()` | Monitors activity on a group of pins [src/Controllers/DioController.cpp:112-149](). |

Sources: [src/Controllers/DioController.cpp:29-43](), [src/Services/PinService.cpp:4-35]().

---

## LedController & LedService

The LED subsystem manages addressable LED strips using the FastLED library. It supports a wide array of single-wire (RMT-based) and clocked (SPI-based) protocols.

### Protocol Management
Because FastLED requires pin assignments and protocol types at compile-time for optimization, the `LedService` uses a large switch-case block wrapped in an `ENABLE_FASTLED_PROTOCOL_SWITCHES` macro to instantiate the correct template-based driver [src/Services/LedService.cpp:44-156]().

*   **Single-Wire**: Supports protocols like WS2812B, NeoPixel, and SK6812 [src/Enums/LedProtocolEnum.h:7-12]().
*   **Clocked (SPI)**: Supports chipsets like APA102, DotStar, and WS2801 [src/Enums/LedChipsetEnum.h:78-93]().

### LED Control Pipeline
The `LedController` handles user requests for color manipulation (fill, set, reset) and animations (blink, rainbow, chase) [src/Controllers/LedController.cpp:18-35](). Colors can be provided as Hex strings, RGB triplets, or CSS color names [src/Controllers/LedController.cpp:108-128]().

**LED Entity Space Mapping**
```mermaid
graph TD
    subgraph "User Interface"
        UI["LedController::handleCommand"]
    end

    subgraph "Service Layer"
        UI --> LS["LedService::configure"]
        UI --> LA["LedService::runAnimation"]
        LS --> FB["CRGB* leds buffer"]
    end

    subgraph "Protocol Mapping"
        LS --> LP["LedProtocolEnumMapper"]
        LS --> LC["LedChipsetMapper"]
    end

    subgraph "Driver Layer (FastLED)"
        LP -- "Template Instantiation" --> FL["FastLED.addLeds<...>"]
        LC -- "Template Instantiation" --> FL
        FB --> FL
    end

    style FL stroke-width:2px
```
Sources: [src/Controllers/LedController.cpp:18-35](), [src/Services/LedService.cpp:10-40](), [src/Enums/LedProtocolEnum.h:17-25](), [src/Enums/LedChipsetEnum.h:10-25]().

### Technical Constraints
*   **Memory**: The system allocates a static buffer for up to 128 LEDs (`MAX_LEDS`) to prevent heap fragmentation during runtime protocol switching [src/Services/LedService.h:34]().
*   **RMT Channels**: On the ESP32-S3, single-wire protocols consume RMT channels. Due to resource limitations in the core, protocol scanning is currently restricted [src/Controllers/LedController.h:31-32]().
*   **Pin Locking**: FastLED requires pins to be defined at compile-time via macros like `LED_DATA_PIN` and `LED_CLOCK_PIN` [src/Services/LedService.cpp:50-52]().

Sources: [src/Services/LedService.h:27-34](), [src/Services/LedService.cpp:36-40]().

---

# Page: CAN Bus, JTAG & Miscellaneous Protocols

# CAN Bus, JTAG & Miscellaneous Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/ExpanderController.cpp](src/Controllers/ExpanderController.cpp)
- [src/Controllers/FmController.cpp](src/Controllers/FmController.cpp)
- [src/Controllers/FmController.h](src/Controllers/FmController.h)
- [src/Controllers/JtagController.cpp](src/Controllers/JtagController.cpp)
- [src/Controllers/JtagController.h](src/Controllers/JtagController.h)
- [src/Services/CanService.cpp](src/Services/CanService.cpp)
- [src/Services/CanService.h](src/Services/CanService.h)
- [src/Services/FmService.cpp](src/Services/FmService.cpp)
- [src/Services/FmService.h](src/Services/FmService.h)
- [src/Services/JtagService.cpp](src/Services/JtagService.cpp)
- [src/Services/JtagService.h](src/Services/JtagService.h)
- [src/Shells/GuideShell.cpp](src/Shells/GuideShell.cpp)
- [src/Shells/GuideShell.h](src/Shells/GuideShell.h)

</details>



This page details the implementation of several distinct protocols: CAN Bus, JTAG, FM Radio, and the ESP32 Bus Expander. Each protocol is managed by its own Controller and Service pair, providing a structured approach to configuration, interaction, and data handling.

## CAN Bus

The CAN Bus functionality is handled by `CanController` and `CanService`. This allows for interaction with CAN networks, including sending and receiving frames, configuring bitrates, and applying filters. The implementation relies on the MCP2515 CAN controller chip, typically connected via SPI.

### Implementation Details

The `CanService` [src/Services/CanService.h:15-15]() utilizes the `MCP2515` library for low-level CAN communication. The `mcp2515` object is instantiated globally, with its Chip Select (CS) pin potentially configured at compile time based on the target device [src/Services/CanService.h:9-13]().

#### Key Functions in `CanService`

*   `configure(uint8_t cs, uint8_t sck, uint8_t miso, uint8_t mosi, uint32_t bitrateKbps)`: Initializes the SPI bus and the MCP2515 controller with the specified pins and bitrate [src/Services/CanService.cpp:6-15]().
*   `reset()`: Re-initializes the SPI bus and the MCP2515, setting it to normal mode [src/Services/CanService.cpp:17-24]().
*   `sendFrame(uint32_t id, const std::vector<uint8_t>& data)`: Constructs a `can_frame` and sends it over the CAN bus [src/Services/CanService.cpp:31-35]().
*   `readFrame(struct can_frame& outFrame)`: Checks for and reads an incoming CAN frame [src/Services/CanService.cpp:38-41]().
*   `readFrameAsString()`: Reads a CAN frame and formats its ID, DLC, and data into a human-readable string [src/Services/CanService.cpp:43-56]().
*   `setBitrate(uint32_t bitrateKbps)`: Sets the CAN bus bitrate [src/Services/CanService.cpp:140-142]().
*   `setFilter(uint32_t id)`: Configures the MCP2515 to filter incoming messages, accepting only frames with the specified ID [src/Services/CanService.cpp:116-134]().
*   `getStatus()`: Retrieves and formats the status, interrupt, and error flags from the MCP2515 controller [src/Services/CanService.cpp:59-112]().
*   `probe()`: Performs a loopback test to verify the MCP2515's functionality [src/Services/CanService.cpp:193-210]().
*   `resolveBitrate(uint32_t kbps)`: Maps a given bitrate in kbps to the corresponding `CAN_SPEED` enum for the MCP2515 library [src/Services/CanService.cpp:155-171]().
*   `closestSupportedBitrate(uint32_t kbps)`: Finds the closest supported bitrate by the MCP2515 controller [src/Services/CanService.cpp:173-191]().

### Data Flow

The `CanService` interacts directly with the `MCP2515` library, which in turn communicates with the MCP2515 hardware via SPI.

```mermaid
graph TD
    A[CanController] --> B{CanService};
    B --> C[MCP2515 Library];
    C --> D[SPI Bus];
    D --> E[MCP2515 Hardware];
    E --> F[CAN Bus];

    subgraph "ESP32 Bit Pirate Firmware"
        A
        B
        C
        D
    end

    subgraph "External Hardware"
        E
        F
    end
```
Sources: [src/Services/CanService.h:15-15](), [src/Services/CanService.h:9-13](), [src/Services/CanService.cpp:6-15](), [src/Services/CanService.cpp:17-24](), [src/Services/CanService.cpp:31-35](), [src/Services/CanService.cpp:38-41](), [src/Services/CanService.cpp:43-56](), [src/Services/CanService.cpp:140-142](), [src/Services/CanService.cpp:116-134](), [src/Services/CanService.cpp:59-112](), [src/Services/CanService.cpp:193-210](), [src/Services/CanService.cpp:155-171](), [src/Services/CanService.cpp:173-191]()

## JTAG

The JTAG protocol is managed by `JtagController` and `JtagService`. This module provides functionality for scanning JTAG and SWD devices, configuring scan pins, and initiating OpenOCD adapter mode.

### Implementation Details

The `JtagController` [src/Controllers/JtagController.h:12-20]() handles user commands related to JTAG. It interacts with `JtagService` for the actual hardware operations and `GlobalState` to manage pin configurations.

#### Key Functions in `JtagController`

*   `handleCommand(const TerminalCommand& cmd)`: Dispatches JTAG commands such as `scan`, `config`, and `openocd` [src/Controllers/JtagController.cpp:23-28]().
*   `handleScan(const TerminalCommand& cmd)`: Determines whether to perform an SWD or JTAG scan based on the subcommand [src/Controllers/JtagController.cpp:33-39]().
*   `handleScanSwd()`: Initiates an SWD device scan using `jtagService.scanSwdDevice()` [src/Controllers/JtagController.cpp:44-61](). It retrieves candidate pins from `GlobalState` [src/Controllers/JtagController.cpp:49-49]().
*   `handleScanJtag()`: Initiates a JTAG device scan using `jtagService.scanJtagDevice()` [src/Controllers/JtagController.cpp:67-103](). It also retrieves candidate pins from `GlobalState` [src/Controllers/JtagController.cpp:70-70]().
*   `handleConfig()`: Allows the user to configure the GPIO pins used for JTAG/SWD scanning and saves them to `GlobalState` [src/Controllers/JtagController.cpp:108-133]().
*   `handleOpenOcd()`: Prompts the user to reboot the device into OpenOCD Bus Pirate adapter mode, leveraging `UsbAdapterShell` [src/Controllers/JtagController.cpp:138-146]().
*   `ensureConfigured()`: Ensures that JTAG pins are configured before executing commands, calling `handleConfig()` if not already set [src/Controllers/JtagController.cpp:159-164]().

The `JtagService` [src/Services/JtagService.h:42-42]() provides the low-level JTAG and SWD scanning capabilities. It's a port of the `blueTag` project to ESP32 [src/Services/JtagService.h:3-3]().

#### Key Functions in `JtagService`

*   `configureJtag(uint8_t tck, uint8_t tms, uint8_t tdi, uint8_t tdo, int trst = -1)`: Configures the GPIO pins for JTAG communication [src/Services/JtagService.h:44-44]().
*   `scanJtagDevice(...)`: Attempts to detect JTAG devices by iterating through pin combinations and identifying IDCODEs [src/Services/JtagService.h:46-54]().
*   `scanSwdDevice(...)`: Attempts to detect SWD devices by iterating through pin combinations and identifying IDCODEs [src/Services/JtagService.h:56-56]().
*   Helper functions like `tckPulse()`, `tdiWrite()`, `tmsWrite()`, `tdoRead()`, `swdClockPulse()`, `swdWriteBit()`, `swdReadAck()` handle the bit-level JTAG/SWD operations [src/Services/JtagService.h:70-100]().

### Data Flow

```mermaid
graph TD
    A[User Input] --> B{JtagController};
    B -- "scan jtag" --> C[handleScanJtag];
    B -- "scan swd" --> D[handleScanSwd];
    B -- "config" --> E[handleConfig];
    B -- "openocd" --> F[handleOpenOcd];

    C --> G[GlobalState.getJtagScanPins];
    D --> G;
    E --> G;
    E --> H[GlobalState.setJtagScanPins];

    C --> I{JtagService.scanJtagDevice};
    D --> J{JtagService.scanSwdDevice};

    F --> K[UsbAdapterShell.rebootOpenOcdBusPirate];

    I -- "Found IDCODEs" --> B;
    J -- "Found SWD Device" --> B;
```
Sources: [src/Controllers/JtagController.h:12-20](), [src/Controllers/JtagController.cpp:23-28](), [src/Controllers/JtagController.cpp:33-39](), [src/Controllers/JtagController.cpp:44-61](), [src/Controllers/JtagController.cpp:49-49](), [src/Controllers/JtagController.cpp:67-103](), [src/Controllers/JtagController.cpp:70-70](), [src/Controllers/JtagController.cpp:108-133](), [src/Controllers/JtagController.cpp:138-146](), [src/Controllers/JtagController.cpp:159-164](), [src/Services/JtagService.h:42-42](), [src/Services/JtagService.h:3-3](), [src/Services/JtagService.h:44-44](), [src/Services/JtagService.h:46-54](), [src/Services/JtagService.h:56-56](), [src/Services/JtagService.h:70-100]()

## FM Radio

The FM Radio functionality is managed by `FmController` and `FmService`. This module allows for interaction with an SI4713 FM transmitter chip, enabling frequency sweeping, signal tracing, and broadcasting.

### Implementation Details

The `FmController` [src/Controllers/FmController.h:14-25]() handles user commands for FM radio operations. It uses `FmService` for hardware interaction and `GlobalState` for pin configuration.

#### Key Functions in `FmController`

*   `handleCommand(const TerminalCommand& cmd)`: Dispatches FM commands like `config`, `sweep`, `trace`, `waterfall`, `broadcast`, and `reset` [src/Controllers/FmController.cpp:31-41]().
*   `ensureConfigured()`: Ensures the SI4713 is configured, calling `handleConfig()` if necessary, and re-configures the `FmService` [src/Controllers/FmController.cpp:46-52]().
*   `ensurePresent_()`: Checks if the SI4713 chip is detected on the I2C bus after configuration [src/Controllers/FmController.cpp:56-65]().
*   `handleConfig()`: Guides the user through configuring the I2C SDA, SCL, and Reset GPIO pins for the SI4713, saving them to `GlobalState` [src/Controllers/FmController.cpp:70-114](). It also performs a hard reset and attempts to initialize the `FmService`.
*   `handleSweep()`: Performs a frequency sweep, measuring noise levels across a specified range and displaying the results [src/Controllers/FmController.cpp:119-225](). It allows stopping the sweep with `[ENTER]`.
*   `handleTrace(const TerminalCommand& cmd)`: (Truncated in provided code, but likely traces signal strength or noise at a specific frequency).
*   `handleWaterfall()`: (Truncated in provided code, but likely visualizes frequency activity over time).
*   `handleBroadcast()`: (Truncated in provided code, but likely enters a sub-shell for FM broadcasting).
*   `handleReset()`: (Truncated in provided code, but likely performs a software reset of the SI4713).

The `FmService` [src/Services/FmService.h:6-6]() encapsulates the interaction with the Adafruit SI4713 library.

#### Key Functions in `FmService`

*   `configure(int8_t resetPin, int8_t sdaPin, int8_t sclPin, uint32_t i2cFreqHz)`: Initializes the I2C bus and the `Adafruit_Si4713` object with the provided pins and frequency [src/Services/FmService.cpp:11-36]().
*   `begin()`: Calls the `radio_->begin()` method to initialize the SI4713 chip [src/Services/FmService.cpp:38-45]().
*   `stop()`: Sets TX power to 0 and performs a soft reset of the radio [src/Services/FmService.cpp:47-57]().
*   `reset(uint8_t pin)`: Performs a hard reset of the SI4713 chip by toggling its reset pin [src/Services/FmService.cpp:59-75]().
*   `setTxPower(uint8_t dbuV, uint8_t antCap)`: Sets the FM transmitter's output power [src/Services/FmService.cpp:77-83]().
*   `tune(uint16_t freq10kHz)`: Tunes the transmitter to a specific frequency [src/Services/FmService.cpp:85-90]().
*   `beginRds()`, `setRdsStation(const char* ps8)`, `setRdsText(const char* radiotext)`, `setTrafficAnnouncement(bool enabled)`: Functions for configuring RDS (Radio Data System) and TA (Traffic Announcement) features [src/Services/FmService.cpp:92-126]().
*   `measureAt(uint16_t freq10kHz, uint8_t& noiseLevel)`: Measures the noise level at a given frequency [src/Services/FmService.cpp:128-136]().
*   `scanBestFrequency(...)`: Scans a frequency range to find the frequency with the lowest noise level [src/Services/FmService.cpp:138-156]().
*   `sweepActivity(...)`: Performs a detailed sweep, collecting noise levels across a frequency range [src/Services/FmService.cpp:158-195]().

### Data Flow

```mermaid
graph TD
    A[User Input] --> B{FmController};
    B -- "config" --> C[handleConfig];
    B -- "sweep" --> D[handleSweep];
    B -- "trace" --> E[handleTrace];
    B -- "broadcast" --> F[handleBroadcast];

    C --> G[GlobalState.getTwoWireRstPin];
    C --> H[GlobalState.setTwoWireRstPin];
    C --> I{FmService.configure};
    C --> J{FmService.begin};

    D --> K{FmService.measureAt};
    D --> L[terminalView.println];

    F --> M[FmBroadcastShell.run];

    I -- "I2C Pins, Freq" --> N[Wire.begin];
    I -- "Reset Pin" --> O[Adafruit_Si4713];
    J -- "SI4713 detected?" --> B;
    K -- "Noise Level" --> D;
```
Sources: [src/Controllers/FmController.h:14-25](), [src/Controllers/FmController.cpp:31-41](), [src/Controllers/FmController.cpp:46-52](), [src/Controllers/FmController.cpp:56-65](), [src/Controllers/FmController.cpp:70-114](), [src/Controllers/FmController.cpp:119-225](), [src/Services/FmService.h:6-6](), [src/Services/FmService.cpp:11-36](), [src/Services/FmService.cpp:38-45](), [src/Services/FmService.cpp:47-57](), [src/Services/FmService.cpp:59-75](), [src/Services/FmService.cpp:77-83](), [src/Services/FmService.cpp:85-90](), [src/Services/FmService.cpp:92-126](), [src/Services/FmService.cpp:128-136](), [src/Services/FmService.cpp:138-156](), [src/Services/FmService.cpp:158-195]()

## ESP32 Bus Expander

The `ExpanderController` facilitates communication with an external ESP32 Bus Expander board, typically over UART. It acts as a bridge, forwarding commands to the expander and displaying its output.

### Implementation Details

The `ExpanderController` [src/Controllers/ExpanderController.h:6-11]() uses `UartService` to establish and manage the serial connection to the expander.

#### Key Functions in `ExpanderController`

*   `handleCommand(const TerminalCommand& cmd)`: If not configured, it calls `handleConfig()`. Otherwise, it directly calls `handleBridge()` [src/Controllers/ExpanderController.cpp:23-28]().
*   `ensureConfigured()`: Similar to `handleCommand`, it ensures configuration and then enters bridge mode [src/Controllers/ExpanderController.cpp:33-41]().
*   `handleBridge()`: Enters a continuous loop, reading characters from the `UartService` (expander's output) and printing them to the terminal, while also sending user input from the terminal to the `UartService` (expander's input). It exits when the user types "exit" [src/Controllers/ExpanderController.cpp:47-105]().
*   `handleConfig()`: Guides the user to configure the RX and TX GPIO pins for the UART connection to the expander. It then attempts a handshake with the expander by sending "handshake\\n" and waiting for "[[BP-HANDSHAKE-OK]]" [src/Controllers/ExpanderController.cpp:111-203](). If the handshake fails, it informs the user and reverts to `HIZ` mode.

### Data Flow

```mermaid
graph TD
    A[User Input] --> B{ExpanderController};
    B -- "expander" --> C{handleCommand};
    C -- "Not configured" --> D[handleConfig];
    C -- "Configured" --> E[handleBridge];

    D --> F[UserInputManager.readValidatedPinNumber];
    F --> G[GlobalState.setUartRxPin];
    F --> H[GlobalState.setUartTxPin];
    D --> I{UartService.configure};
    D --> J{UartService.write("handshake\n")};
    D --> K{UartService.read};
    K -- "[[BP-HANDSHAKE-OK]]" --> L[Configured = true];
    K -- "Handshake failed" --> M[GlobalState.setCurrentMode(HIZ)];

    E --> N{UartService.available};
    N -- "Data available" --> O{UartService.read};
    O --> P[terminalView.print];

    E --> Q[terminalInput.readChar];
    Q -- "User input" --> R{UartService.write};
    Q -- "'exit'" --> S[Exit bridge mode];
```
Sources: [src/Controllers/ExpanderController.h:6-11](), [src/Controllers/ExpanderController.cpp:23-28](), [src/Controllers/ExpanderController.cpp:33-41](), [src/Controllers/ExpanderController.cpp:47-105](), [src/Controllers/ExpanderController.cpp:111-203]()

---

# Page: Wireless & Radio Protocols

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

# Page: Sub-GHz (CC1101)

# Sub-GHz (CC1101)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp](lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp)
- [lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.h](lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.h)
- [lib/SmartRC-CC1101-Driver-Lib/LICENSE.txt](lib/SmartRC-CC1101-Driver-Lib/LICENSE.txt)
- [lib/SmartRC-CC1101-Driver-Lib/README.md](lib/SmartRC-CC1101-Driver-Lib/README.md)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Receive_method_advanced/cc1101_New_Receive_method_advanced.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Receive_method_advanced/cc1101_New_Receive_method_advanced.ino)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Receive_method_minimal/cc1101_New_Receive_method_minimal.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Receive_method_minimal/cc1101_New_Receive_method_minimal.ino)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Hello_World_advanced/cc1101_New_Transmitt_method_Hello_World_advanced.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Hello_World_advanced/cc1101_New_Transmitt_method_Hello_World_advanced.ino)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Hello_World_minimal/cc1101_New_Transmitt_method_Hello_World_minimal.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Hello_World_minimal/cc1101_New_Transmitt_method_Hello_World_minimal.ino)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Serial_advanced/cc1101_New_Transmitt_method_Serial_advanced.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Serial_advanced/cc1101_New_Transmitt_method_Serial_advanced.ino)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Serial_minimal/cc1101_New_Transmitt_method_Serial_minimal.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/New_Method_without_GDO/cc1101_New_Transmitt_method_Serial_minimal/cc1101_New_Transmitt_method_Serial_minimal.ino)
- [lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/Old_Method_with_GDO/cc1101_Receive_advanced/cc1101_Receive_advanced.ino](lib/SmartRC-CC1101-Driver-Lib/examples/CC1101 default examples/Old_Method_with_GDO/cc1101_Receive_advanced/cc1101_Receive_advanced.ino)
- [partitions/app4M_spiffs_4M_8MB.csv](partitions/app4M_spiffs_4M_8MB.csv)
- [src/Adapters/SubGhzRawCdcAdapter.cpp](src/Adapters/SubGhzRawCdcAdapter.cpp)
- [src/Adapters/SubGhzRawCdcAdapter.h](src/Adapters/SubGhzRawCdcAdapter.h)
- [src/Controllers/SubGhzController.cpp](src/Controllers/SubGhzController.cpp)
- [src/Controllers/SubGhzController.h](src/Controllers/SubGhzController.h)
- [src/Models/SubghzFileCommand.h](src/Models/SubghzFileCommand.h)
- [src/Services/SubGhzService.cpp](src/Services/SubGhzService.cpp)
- [src/Services/SubGhzService.h](src/Services/SubGhzService.h)
- [src/Transformers/SubGhzTransformer.cpp](src/Transformers/SubGhzTransformer.cpp)
- [src/Transformers/SubGhzTransformer.h](src/Transformers/SubGhzTransformer.h)

</details>



The Sub-GHz subsystem provides comprehensive tools for interacting with radio frequencies below 1 GHz using the TI CC1101 transceiver. It supports signal capture via the ESP32-S3 Remote Control Peripheral (RMT), raw and decoded replay, jamming, bruteforce attacks, and frequency analysis through scanning and waterfall visualizations.

## Architecture Overview

The Sub-GHz implementation is split between the `SubGhzController`, which manages user interaction and command logic, and the `SubGhzService`, which handles low-level SPI communication with the CC1101 and precise timing operations via the ESP32 RMT driver.

### System Components and Code Entities

The following diagram maps high-level functional requirements to the specific classes and methods responsible for their implementation.

**Component Mapping**
```mermaid
graph TD
    subgraph "User Interface"
        A["CLI Command"] --> B["SubGhzController::handleCommand"]
    end

    subgraph "Logic Layer"
        B --> C["SubGhzService"]
        B --> D["SubGhzAnalyzer"]
        B --> E["SubGhzTransformer"]
    end

    subgraph "Hardware Drivers"
        C --> F["ELECHOUSE_cc1101 (SPI)"]
        C --> G["ESP32 RMT Driver (RX/TX)"]
    end

    subgraph "Data Storage"
        E --> H[".sub File (LittleFS)"]
    end

    style A stroke-dasharray: 5 5
```
**Sources:** [src/Controllers/SubGhzController.h:25-53](), [src/Services/SubGhzService.h:27-77]()

## SubGhzService: Driver & Signal Handling

The `SubGhzService` is the core driver for the CC1101. It initializes the chip via SPI and manages RF profiles for different operational modes (OOK/FSK).

### RF Profile Management
The service applies specific registers to the CC1101 based on the intended action:
*   **Sniff Profile:** Configures the chip for high-sensitivity reception [src/Services/SubGhzService.cpp:156-159]().
*   **Scan Profile:** Optimized for rapid RSSI measurement across frequency bands [src/Services/SubGhzService.cpp:46-49]().
*   **Send Profile:** Configures the CC1101 for transmission of bit-banged or RMT-generated signals [src/Services/SubGhzService.cpp:69-74]().

### RMT-Based Capture and Replay
To achieve microsecond precision without blocking the CPU, the system utilizes the ESP32-S3 RMT (Remote Control) peripheral.
*   **Reception:** `startRawSniffer` initializes an RMT RX channel with a 1us resolution [src/Services/SubGhzService.cpp:150-165](). An internal task `rxTaskEntry` handles the continuous stream of `rmt_symbol_word_t` from the DMA buffers into a ring buffer [src/Services/SubGhzService.cpp:219-232]().
*   **Transmission:** `sendRawFrame` takes a vector of RMT symbols and transmits them via the RMT TX channel [src/Services/SubGhzService.h:53-55]().

**Signal Flow: Capture to Replay**
```mermaid
sequenceDiagram
    participant User
    participant Controller as SubGhzController
    participant Service as SubGhzService
    participant RMT as ESP32 RMT Driver
    participant CC1101 as CC1101 Transceiver

    User->>Controller: "replay"
    Controller->>Service: applySniffProfile(freq)
    Service->>CC1101: Set SPI Registers
    Controller->>Service: startRawSniffer(gdoPin)
    Service->>RMT: rmt_new_rx_channel
    RMT-->>Service: Symbols (DMA)
    Service->>Controller: vector<rmt_symbol_word_t>
    Controller->>Service: sendRawFrame(symbols)
    Service->>RMT: rmt_transmit
    RMT->>CC1101: Bitstream via GDO0
```
**Sources:** [src/Controllers/SubGhzController.cpp:144-175](), [src/Services/SubGhzService.cpp:150-234]()

## Command Implementation

### Frequency Scanning and Analysis
*   **Scan (`handleScan`):** Iterates through predefined frequency bands, measuring the peak RSSI at each step using `measurePeakRssi` [src/Controllers/SubGhzController.cpp:32-81](). It identifies the strongest signal and offers to tune the device to that frequency [src/Controllers/SubGhzController.cpp:95-103]().
*   **Waterfall (`handleWaterfall`):** Provides a real-time visual representation of signal intensity across the spectrum [src/Controllers/SubGhzController.cpp:20]().
*   **Ear (`handleEar`):** Maps RSSI levels to audible frequencies via the `I2sService`, allowing users to "hear" signal strength [src/Controllers/SubGhzController.cpp:21]().

### Attacks and Tools
*   **Jamming (`handleJam`):** Configures the CC1101 to transmit a continuous random bitstream or high-power carrier to disrupt communications on a specific frequency [src/Controllers/SubGhzController.cpp:14]().
*   **Bruteforce (`handleBruteforce`):** Iterates through common protocol keys (e.g., Princeton, RcSwitch) to attempt unauthorized access [src/Controllers/SubGhzController.cpp:15]().

**Sources:** [src/Controllers/SubGhzController.cpp:6-27](), [src/Services/SubGhzService.cpp:75-88]()

## Data Formats (.sub)

The system is compatible with the Flipper Zero `.sub` file format, managed by the `SubGhzTransformer`.

### Supported Protocols
The `SubGhzFileCommand` structure supports:
*   **RAW:** Direct signed timings in microseconds [src/Models/SubghzFileCommand.h:19]().
*   **BinRAW:** Hexadecimal bitstream bytes [src/Models/SubghzFileCommand.h:22]().
*   **Decoded:** Protocol-specific keys (RcSwitch, Princeton) with bit length and Pulse Length (TE) [src/Models/SubghzFileCommand.h:14-16]().

### File Transformation
The `SubGhzTransformer` parses these files into `SubGhzFileCommand` objects and vice versa:
*   `transformFromFileFormat`: Parses the multi-line key-value format [src/Transformers/SubGhzTransformer.cpp:39-117]().
*   `transformToFileFormat`: Serializes a command into a `.sub` compatible string, including splitting long `RAW_Data` lines for readability [src/Transformers/SubGhzTransformer.cpp:119-189]().

**Sources:** [src/Transformers/SubGhzTransformer.h:12-28](), [src/Models/SubghzFileCommand.h:8-25]()

## Hardware Abstraction: SubGhzRawCdcAdapter

For external software integration, the `SubGhzRawCdcAdapter` provides a dedicated USB CDC mode. This adapter exposes the CC1101 as a raw OOK device over a serial port, supporting commands for frequency tuning, RSSI polling, and raw timing transmission [src/Adapters/SubGhzRawCdcAdapter.cpp:142-207]().

**Sources:** [src/Adapters/SubGhzRawCdcAdapter.h:23-69](), [src/Adapters/SubGhzRawCdcAdapter.cpp:9-38]()

---

# Page: Wi-Fi

# Wi-Fi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/Controllers/WifiController.cpp](src/Controllers/WifiController.cpp)
- [src/Controllers/WifiController.h](src/Controllers/WifiController.h)
- [src/Services/NetcatService.cpp](src/Services/NetcatService.cpp)
- [src/Services/NetcatService.h](src/Services/NetcatService.h)
- [src/Services/WifiOpenScannerService.cpp](src/Services/WifiOpenScannerService.cpp)
- [src/Services/WifiOpenScannerService.h](src/Services/WifiOpenScannerService.h)
- [src/Services/WifiService.cpp](src/Services/WifiService.cpp)
- [src/Services/WifiService.h](src/Services/WifiService.h)
- [src/Vendors/S3WifiSetup.cpp](src/Vendors/S3WifiSetup.cpp)
- [src/Vendors/S3WifiSetup.h](src/Vendors/S3WifiSetup.h)
- [src/Vendors/wifi_atks.cpp](src/Vendors/wifi_atks.cpp)
- [src/Vendors/wifi_atks.h](src/Vendors/wifi_atks.h)

</details>



The Wi-Fi subsystem in the ESP32 Bit Pirate provides a comprehensive suite of tools for network interaction, security auditing, and RF analysis. It is implemented through a controller-service architecture that leverages the ESP32-S3's native Wi-Fi capabilities, including promiscuous mode for sniffing and low-level frame injection for attacks.

## Architecture & Data Flow

The Wi-Fi functionality is divided between `WifiController`, which manages CLI interaction and high-level logic, and `WifiService`, which interfaces with the `esp_wifi` and Arduino `WiFi` libraries.

### Wi-Fi Component Interaction
This diagram illustrates the relationship between the user interface, the controller, and the underlying services.

| Component | Role |
| :--- | :--- |
| `WifiController` | Entry point for commands; manages state transitions and user input [src/Controllers/WifiController.h:19-87](). |
| `WifiService` | Core abstraction for connection, AP management, and low-level packet operations [src/Services/WifiService.h:32-154](). |
| `WifiOpenScannerService` | Background task for scanning and probing open networks [src/Services/WifiOpenScannerService.h:8-52](). |
| `NetcatService` | Provides raw socket interaction for the `nc` command [src/Services/NetcatService.h:5-25](). |

**Wi-Fi System Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["WifiController::handleCommand()"] -- "calls" --> B["WifiService::connect()"]
        A -- "starts task" --> C["WifiOpenScannerService::startOpenProbe()"]
        A -- "uses" --> D["NetcatService::startTask()"]
        B -- "wraps" --> E["esp_wifi_connect()"]
        F["wifi_atks.cpp"] -- "injects" --> G["esp_wifi_80211_tx()"]
    end

    subgraph "Natural Language Space"
        "User CLI Input" --> A
        "Network Scanning" --> B
        "Open Probe Attack" --> C
        "Packet Sniffing" --> G
    end
```
Sources: [src/Controllers/WifiController.cpp:7-36](), [src/Services/WifiService.cpp:9-19](), [src/Services/WifiOpenScannerService.cpp:6-27](), [src/Vendors/wifi_atks.cpp:91-105]()

---

## Operational Modes

The system supports standard Wi-Fi modes and specialized security modes.

### STA / AP / AP+STA
The `WifiService` manages transitions between station (STA) and access point (AP) modes.
- **STA Mode**: Used for connecting to existing infrastructure via `WifiService::connect()` [src/Services/WifiService.cpp:9-19]().
- **AP Mode**: Created using `WifiService::startAccessPoint()`, supporting both open and encrypted networks [src/Services/WifiService.cpp:94-101]().
- **AP+STA**: Enabled via `WifiService::setModeApSta()` to allow simultaneous connection to a network and hosting a local WebUI or repeater [src/Services/WifiService.cpp:128-130]().

### NAT Repeater
The `repeater` command initiates a NAT-based extension of an existing network.
- **Implementation**: Managed by `WifiService::startRepeater()`, which routes traffic between the station interface and the local access point [src/Services/WifiService.h:117-123]().
- **Command**: Handled in `WifiController::handleRepeater()` [src/Controllers/WifiController.cpp:32]().

---

## Security Auditing & Attacks

The Bit Pirate includes several specialized modules for Wi-Fi penetration testing and auditing.

### Network Scanning & Probing
Beyond standard scanning, the system can actively probe for vulnerabilities.
- **Detailed Scan**: `WifiService::scanDetailedNetworks()` retrieves RSSI, BSSID, and encryption types, flagging WEP or WPA-PSK as "vulnerable" [src/Services/WifiService.cpp:153-180](), [src/Services/WifiService.cpp:191-193]().
- **Open Probe**: The `WifiOpenScannerService` runs a background FreeRTOS task (`openProbeTask`) that automatically attempts to connect to open networks and performs an HTTP connectivity check to verify internet access [src/Services/WifiOpenScannerService.cpp:51-77](), [src/Services/WifiOpenScannerService.cpp:184-206]().

### Deauthentication & Beacon Spam
Low-level frame injection is implemented in `wifi_atks.cpp`.
- **Deauth Attack**: `WifiService::deauthAttack()` constructs and sends deauthentication frames using `esp_wifi_80211_tx()` [src/Services/WifiService.h:105]().
- **Beacon Spam**: `beaconCreate()` generates management frames to broadcast fake SSIDs. It uses a predefined list of humorous or deceptive SSIDs found in `Beacons[]` [src/Vendors/wifi_atks.cpp:91-163](), [src/Vendors/wifi_atks.cpp:18-66]().

### MAC Spoofing
The system can change the hardware MAC address for both STA and AP interfaces.
- **Function**: `WifiService::spoofMacAddress()` uses `esp_wifi_set_mac()` to override the factory-burned address [src/Services/WifiService.h:78]().

---

## Passive Sniffing & RF Analysis

The ESP32-S3's promiscuous mode is used for non-intrusive monitoring.

### Sniffing Logic
- **Initialization**: `WifiService::startPassiveSniffing()` enables the hardware promiscuous mode [src/Services/WifiService.h:94]().
- **Callback**: `snifferCallback()` processes incoming packets, extracting frame types (Management, Data, Control) and subtypes (Beacon, Probe Request, etc.) [src/Services/WifiService.h:108]().
- **Data Extraction**: `parseSsidFromPacket()` parses the SSID field from raw 802.11 management frames [src/Services/WifiService.h:99]().

### Waterfall RF Analysis
The `waterfall` command provides a visual representation of channel congestion.
- **Logic**: `WifiService::countPacketsOnChannel()` dwells on a specific channel for a set duration and counts all received packets via `pktCountCb` [src/Services/WifiService.cpp:89-91]().
- **Visualization**: `WifiController::handleWaterfall()` iterates through channels 1-14 to build a spectral density map [src/Controllers/WifiController.cpp:18]().

---

## Integration & Connectivity Utilities

The Wi-Fi subsystem integrates with the Web CLI and provides several networking tools.

### Web CLI & Provisioning
- **WebUI Integration**: Once connected via `handleConnect()`, the system displays the local IP and enables the WebSocket-based CLI [src/Controllers/WifiController.cpp:143-146]().
- **NVS Persistence**: Credentials for the last successful connection are stored in NVS via `nvsService` for automatic reconnection [src/Controllers/WifiController.cpp:148-152]().

### Network Utilities
The `WifiController` inherits from `ANetworkController` and provides wrappers for various networking services:
- **Netcat**: `NetcatService` handles raw TCP connections in a dedicated task to prevent stack overflow in the main loop [src/Services/NetcatService.cpp:17-22]().
- **Nmap**: Port scanning via `NmapService` [src/Controllers/WifiController.h:9]().
- **HTTP/SSH/Telnet**: Integration for high-level protocol interaction [src/Controllers/WifiController.cpp:22-28]().

**Service Dependency Diagram**
```mermaid
graph LR
    subgraph "WifiController [src/Controllers/WifiController.h]"
        CTRL["WifiController"]
    end

    subgraph "Services"
        WS["WifiService [src/Services/WifiService.h]"]
        WOS["WifiOpenScannerService [src/Services/WifiOpenScannerService.h]"]
        NCS["NetcatService [src/Services/NetcatService.h]"]
        NMS["NmapService"]
    end

    CTRL --> WS
    CTRL --> WOS
    CTRL --> NCS
    CTRL --> NMS
```
Sources: [src/Controllers/WifiController.h:5-16](), [src/Controllers/WifiController.cpp:7-36]()

---

# Page: Network Utilities (Ping, Nmap, HTTP, Netcat)

# Network Utilities (Ping, Nmap, HTTP, Netcat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Abstracts/ANetworkController.cpp](src/Abstracts/ANetworkController.cpp)
- [src/Abstracts/ANetworkController.h](src/Abstracts/ANetworkController.h)
- [src/Services/HttpService.cpp](src/Services/HttpService.cpp)
- [src/Services/HttpService.h](src/Services/HttpService.h)
- [src/Services/ICMPService.cpp](src/Services/ICMPService.cpp)
- [src/Services/ICMPService.h](src/Services/ICMPService.h)
- [src/Services/ModbusService.cpp](src/Services/ModbusService.cpp)
- [src/Services/ModbusService.h](src/Services/ModbusService.h)
- [src/Services/NmapService.cpp](src/Services/NmapService.cpp)
- [src/Services/NmapService.h](src/Services/NmapService.h)
- [src/Services/TelnetService.cpp](src/Services/TelnetService.cpp)
- [src/Services/TelnetService.h](src/Services/TelnetService.h)
- [src/Shells/ModbusShell.cpp](src/Shells/ModbusShell.cpp)
- [src/Shells/ModbusShell.h](src/Shells/ModbusShell.h)

</details>



The Bit Pirate firmware provides a comprehensive suite of network diagnostic and interaction utilities via the `ANetworkController`. These utilities allow for active network reconnaissance, protocol-specific interactions (HTTP, Modbus, SSH, Telnet), and raw socket manipulation. All utilities are designed to work over both Wi-Fi and Ethernet interfaces.

## Architecture & Controller Logic

The `ANetworkController` acts as the primary orchestrator for network-based commands. It depends on several specialized services to execute asynchronous tasks, such as ICMP pinging or port scanning, ensuring the main terminal loop remains responsive.

### Data Flow: Command to Execution

The following diagram illustrates how a user command in the terminal is dispatched through the `ANetworkController` to specialized background services.

**Network Utility Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Command Space"
        TC["TerminalCommand"]
    end

    subgraph "Controller Layer"
        NC["ANetworkController"]
    end

    subgraph "Service Layer (FreeRTOS Tasks)"
        ICMP["ICMPService"]
        NMAP["NmapService"]
        HTTP["HttpService"]
        NCAT["NetcatService"]
        MODB["ModbusService"]
    end

    TC -->|"handlePing()"| NC
    TC -->|"handleNmap()"| NC
    TC -->|"handleHttp()"| NC
    TC -->|"handleNetcat()"| NC
    TC -->|"handleModbus()"| NC

    NC -->|"startPingTask()"| ICMP
    NC -->|"scanTask()"| NMAP
    NC -->|"startGetTask()"| HTTP
    NC -->|"startTask()"| NCAT
    NC -->|"readHolding()"| MODB
```
**Sources:** [src/Abstracts/ANetworkController.h:27-50](), [src/Abstracts/ANetworkController.cpp:52-103](), [src/Services/NmapService.h:9-26]()

---

## ICMP Utilities (Ping & Discovery)

The `ICMPService` utilizes the ESP32's `esp_ping` component to perform network reachability tests.

### Ping Implementation
The `handlePing` function parses standard CLI arguments (`-c` for count, `-t` for timeout, `-i` for interval) using `ArgTransformer` [src/Abstracts/ANetworkController.cpp:65-96](). It then triggers `ICMPService::startPingTask`, which spawns a FreeRTOS task named `ICMPPing` [src/Services/ICMPService.cpp:181-186]().

### Network Discovery
The `discovery` command performs an ICMP sweep of the local subnet.
1. It identifies the local IP via `wifiService` or `ethernetService` [src/Abstracts/ANetworkController.cpp:148-151]().
2. It iterates through all 254 possible addresses in the `/24` subnet [src/Services/ICMPService.cpp:120-134]().
3. It launches individual ping attempts for each IP and logs responders to an internal buffer `icmpLog` [src/Services/ICMPService.cpp:142-153]().

**Sources:** [src/Services/ICMPService.cpp:96-163](), [src/Abstracts/ANetworkController.cpp:108-188]()

---

## Port Scanning (NmapService)

The `NmapService` provides a subset of Nmap functionality, including TCP Connect scans and UDP probes.

### Scan Mechanisms
- **TCP Connect Scan (`-sT`)**: Uses non-blocking sockets (`FIONBIO`) and `select()` to check for `ESTABLISHED` status within a timeout [src/Services/NmapService.cpp:203-230]().
- **UDP Scan (`-sU`)**: Sends a "probe" packet and listens for a response or an ICMP "Destination Unreachable" error (`ECONNREFUSED`) [src/Services/NmapService.cpp:128-201]().

### Configuration
The service uses a built-in database of common ports (`TOP_100_TCP_PORTS`, `TOP_100_UDP_PORTS`) defined in `NmapUtils.h` [src/Services/NmapService.cpp:24-30](). Users can specify custom port ranges (e.g., `80,443,8000-8010`) which are parsed by `NmapService::parsePorts` [src/Services/NmapService.h:14]().

**Sources:** [src/Services/NmapService.cpp:36-112](), [src/Services/NmapService.h:28-44]()

---

## HTTP/HTTPS Client (HttpService)

The `HttpService` wraps `HTTPClient.h` and provides asynchronous fetching of web content and JSON APIs.

### Key Features
- **TLS Support**: Automatically switches between `WiFiClient` and `WiFiClientSecure` based on the URL scheme [src/Services/HttpService.cpp:4-26]().
- **Header Inspection**: Collects standard security and performance headers (e.g., `Strict-Transport-Security`, `X-RateLimit-Limit`) [src/Services/HttpService.h:59-78]().
- **Payload Handling**: Includes specialized logic for `getJsonBody` and `getTextBody` to handle streaming data and prevent memory exhaustion via `bodyMaxBytes` limits [src/Services/HttpService.cpp:147-219]().

**Sources:** [src/Services/HttpService.cpp:36-118](), [src/Services/HttpService.h:15-31]()

---

## Modbus TCP Shell

The `ModbusShell` provides an interactive menu for interacting with industrial PLC devices over Modbus TCP.

### Implementation Details
It uses `ModbusClientTCPasync` to perform non-blocking requests [src/Services/ModbusService.h:82](). The shell implements several standard Function Codes (FC):

| Function Code | Description | Method |
|:---|:---|:---|
| FC01 | Read Coils | `cmdReadCoils()` |
| FC02 | Read Discrete Inputs | `cmdReadDiscreteInputs()` |
| FC03 | Read Holding Registers | `cmdReadHolding()` |
| FC04 | Read Input Registers | `cmdReadInputRegisters()` |
| FC05/0F | Write Coils | `cmdWriteCoils()` |
| FC06/16 | Write Holding Registers | `cmdWriteHolding()` |

**Monitoring Mode**: The `cmdMonitorHolding()` function polls a range of registers at a user-defined interval and only prints updates when the register values change [src/Shells/ModbusShell.cpp:151-187]().

**Sources:** [src/Shells/ModbusShell.cpp:37-49](), [src/Services/ModbusService.cpp:38-92]()

---

## Technical Entity Mapping

The following diagram maps CLI commands to their internal class implementations and the underlying LwIP/Socket resources they consume.

**Code Entity Association Map**
```mermaid
graph LR
    subgraph "CLI Commands"
        C_PING["ping"]
        C_NMAP["nmap"]
        C_HTTP["http"]
        C_NC["nc / netcat"]
        C_MB["modbus"]
    end

    subgraph "Service Entities"
        S_ICMP["ICMPService.cpp"]
        S_NMAP["NmapService.cpp"]
        S_HTTP["HttpService.cpp"]
        S_NC["NetcatService.cpp"]
        S_MB["ModbusService.cpp"]
    end

    subgraph "System Resources"
        R_PING["esp_ping_handle_t"]
        R_SOCK["lwip_socket (SOCK_STREAM/DGRAM)"]
        R_TLS["WiFiClientSecure"]
        R_MB["ModbusClientTCPasync"]
    end

    C_PING --> S_ICMP
    C_NMAP --> S_NMAP
    C_HTTP --> S_HTTP
    C_NC --> S_NC
    C_MB --> S_MB

    S_ICMP --> R_PING
    S_NMAP --> R_SOCK
    S_HTTP --> R_TLS
    S_NC --> R_SOCK
    S_MB --> R_MB
```
**Sources:** [src/Services/ICMPService.cpp:224-230](), [src/Services/NmapService.cpp:131-140](), [src/Services/HttpService.h:54-57](), [src/Services/ModbusService.h:82]()

---

# Page: Bluetooth (BLE HID & Sniffing)

# Bluetooth (BLE HID & Sniffing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/BluetoothController.cpp](src/Controllers/BluetoothController.cpp)
- [src/Controllers/BluetoothController.h](src/Controllers/BluetoothController.h)
- [src/Controllers/UsbS3Controller.h](src/Controllers/UsbS3Controller.h)
- [src/Services/BluetoothService.cpp](src/Services/BluetoothService.cpp)
- [src/Services/BluetoothService.h](src/Services/BluetoothService.h)
- [src/Shells/MouseShell.cpp](src/Shells/MouseShell.cpp)
- [src/Shells/MouseShell.h](src/Shells/MouseShell.h)

</details>



The Bluetooth subsystem in the ESP32 Bit Pirate provides capabilities for Bluetooth Low Energy (BLE) interaction, ranging from Human Interface Device (HID) emulation to passive advertisement sniffing. It utilizes the ESP32-S3's integrated radio to act as either a BLE Server (for keyboard/mouse injection) or a BLE Client (for scanning and connecting to peripherals).

## Architecture Overview

The Bluetooth functionality is split between `BluetoothController`, which manages user interaction and command routing, and `BluetoothService`, which handles the low-level NimBLE/ESP-BLE stack operations.

### Component Interaction Diagram
This diagram illustrates how user commands flow from the terminal through the controller to the BLE stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Terminal"]
    end

    subgraph "Code Entity Space"
        BC["BluetoothController"]
        BS["BluetoothService"]
        MS["MouseShell"]
        BLE["ESP32 BLE Stack"]
        
        User -- "bt keyboard 'hello'" --> BC
        BC -- "handleKeyboard()" --> BS
        BS -- "sendKeyboardText()" --> BLE
        
        User -- "bt mouse" --> BC
        BC -- "handleMouse()" --> MS
        MS -- "MoveFn/ClickFn" --> BS
        BS -- "mouseMove() / clickMouse()" --> BLE
    end
```
Sources: [src/Controllers/BluetoothController.cpp:27-40](), [src/Services/BluetoothService.h:26-93](), [src/Shells/MouseShell.h:11-24]()

## BluetoothService Implementation

The `BluetoothService` manages the lifecycle of the BLE stack, including initialization, mode switching, and HID report generation.

### BLE HID Server
When started as a server, the device emulates a standard HID device with a report map defining both keyboard and mouse capabilities [src/Services/BluetoothService.cpp:38-41]().

*   **Initialization**: `startServer()` initializes `BLEDevice`, creates a HID device, and sets up security parameters (Bonding, No IO capabilities) [src/Services/BluetoothService.cpp:29-63]().
*   **Keyboard Emulation**: `sendKeyboardText()` maps ASCII characters to HID keycodes using the `asciiHid` lookup table [src/Services/BluetoothService.cpp:128-150]().
*   **Mouse Emulation**: `sendMouseReport()` constructs 12-byte HID reports to transmit X/Y offsets and button states [src/Services/BluetoothService.cpp:179-185]().

### Passive Sniffing & Scanning
The service supports two types of discovery:
1.  **Active Scanning**: `scanDevices()` performs a standard BLE scan for a set duration, returning names, MAC addresses, and RSSI [src/Services/BluetoothService.cpp:208-232]().
2.  **Passive Sniffing**: `startPassiveBluetoothSniffing()` attaches a callback to the scanner to log advertisement packets without interacting with the target [src/Services/BluetoothService.cpp:116-117]().

### Data Flow: HID Injection
```mermaid
sequenceDiagram
    participant C as BluetoothController
    participant S as BluetoothService
    participant H as BLEHIDDevice
    participant K as BLECharacteristic (Keyboard)

    C->>S: sendKeyboardText("A")
    S->>S: lookup asciiHid['A']
    Note right of S: Result: Keycode 0x04, Shift True
    S->>S: sendKeyboardReport(0x02, {0x04, 0, 0, 0, 0, 0})
    S->>K: setValue(report)
    S->>K: notify()
    Note over S,K: Wait 10ms
    S->>S: sendKeyboardReport(0, {0, 0, 0, 0, 0, 0})
    S->>K: setValue(emptyReport)
    S->>K: notify()
```
Sources: [src/Services/BluetoothService.cpp:128-150](), [src/Services/BluetoothService.cpp:120-126]()

## BluetoothController Commands

The `BluetoothController` exposes the service functionality via the CLI.

| Command | Function | Description |
| :--- | :--- | :--- |
| `scan` | `handleScan()` | Scans for nearby BLE devices for 10 seconds [src/Controllers/BluetoothController.cpp:45-57](). |
| `pair <mac>` | `handlePair()` | Attempts to connect to a specific MAC and discover services [src/Controllers/BluetoothController.cpp:62-82](). |
| `server [name]` | `handleServer()` | Starts the BLE HID server (default name: "Bit-Pirate-Bluetooth") [src/Controllers/BluetoothController.cpp:144-158](). |
| `keyboard <msg>` | `handleKeyboard()` | Sends text as keyboard strokes to the connected host [src/Controllers/BluetoothController.cpp:163-184](). |
| `keyboard bridge`| `handleKeyboardBridge()` | Forwards terminal input directly to the BLE HID server [src/Controllers/BluetoothController.cpp:189-224](). |
| `mouse` | `handleMouse()` | Launches the `MouseShell` for interactive cursor control [src/Controllers/BluetoothController.cpp:37](). |
| `sniff` | `handleSniff()` | Displays live BLE advertisement logs until [ENTER] is pressed [src/Controllers/BluetoothController.cpp:112-139](). |
| `status` | `handleStatus()` | Shows current mode, connection state, and local MAC [src/Controllers/BluetoothController.cpp:87-107](). |

Sources: [src/Controllers/BluetoothController.cpp:27-40](), [src/Controllers/BluetoothController.h:48-85]()

## Advanced Features

### Keyboard Bridge
The `handleKeyboardBridge` function creates a real-time link between the user's terminal and the BLE HID host. It includes a safety check to prevent loops if the ESP32 is connected to the same host via serial and BLE simultaneously [src/Controllers/BluetoothController.cpp:192-204](). It reads characters from `terminalInput` and relays them to `bluetoothService.sendKeyboardText()` [src/Controllers/BluetoothController.cpp:217-222]().

### MouseShell Integration
The `MouseShell` provides a standardized UI for mouse manipulation. It takes `MoveFn` and `ClickFn` lambdas that wrap `BluetoothService::mouseMove` and `BluetoothService::clickMouse` [src/Shells/MouseShell.h:20-23]().
*   **Jiggle Mode**: `runJiggle()` moves the mouse by random offsets at 1-second intervals to prevent host sleep [src/Shells/MouseShell.cpp:52-76]().
*   **Step Configuration**: Users can adjust the pixel distance for directional moves [src/Shells/MouseShell.cpp:36-39]().

### MAC Spoofing
The system supports spoofing the Bluetooth MAC address via `esp_base_mac_addr_set`. This is handled by `BluetoothService::spoofMacAddress` (logic typically involving deinitializing the stack, setting the base MAC, and reinitializing) [src/Services/BluetoothService.h:75]().

Sources: [src/Controllers/BluetoothController.cpp:189-224](), [src/Shells/MouseShell.cpp:12-50](), [src/Services/BluetoothService.cpp:114-118]()

---

# Page: Infrared

# Infrared

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Adapters/InfraredToyAdapter.cpp](src/Adapters/InfraredToyAdapter.cpp)
- [src/Adapters/InfraredToyAdapter.h](src/Adapters/InfraredToyAdapter.h)
- [src/Controllers/InfraredController.cpp](src/Controllers/InfraredController.cpp)
- [src/Controllers/InfraredController.h](src/Controllers/InfraredController.h)
- [src/Data/UniversalRemoteCommands.h](src/Data/UniversalRemoteCommands.h)
- [src/Enums/InfraredProtocolEnum.h](src/Enums/InfraredProtocolEnum.h)
- [src/Models/InfraredCommand.h](src/Models/InfraredCommand.h)
- [src/Models/InfraredFileRemoteCommand.h](src/Models/InfraredFileRemoteCommand.h)
- [src/Services/InfraredService.cpp](src/Services/InfraredService.cpp)
- [src/Services/InfraredService.h](src/Services/InfraredService.h)
- [src/Shells/UniversalRemoteShell.cpp](src/Shells/UniversalRemoteShell.cpp)
- [src/Shells/UniversalRemoteShell.h](src/Shells/UniversalRemoteShell.h)
- [src/Transformers/InfraredRemoteTransformer.cpp](src/Transformers/InfraredRemoteTransformer.cpp)
- [src/Transformers/InfraredRemoteTransformer.h](src/Transformers/InfraredRemoteTransformer.h)
- [src/Vendors/MakeHex.cpp](src/Vendors/MakeHex.cpp)

</details>



The Infrared subsystem provides a comprehensive suite for interacting with IR-based devices. It supports over 80 protocols through the `IRremote` library integration, raw signal capture/replay, and a "Device-B-Gone" style universal power-off feature. The system is designed to handle both decoded protocol data (address/command) and raw timing sequences for unsupported or complex signals.

## System Architecture

The Infrared functionality is split between a controller that manages the user interface and logic flow, and a service that abstracts the hardware-specific IR timing and protocol encoding/decoding.

### Infrared Entity Relationship

This diagram illustrates how the `InfraredController` coordinates various services and shells to provide IR functionality.

```mermaid
graph TD
    subgraph "Controllers & Shells"
        IC["InfraredController"]
        URS["UniversalRemoteShell"]
        HS["HelpShell"]
    end

    subgraph "Services"
        IS["InfraredService"]
        LFS["LittleFsService"]
        UIM["UserInputManager"]
    end

    subgraph "Transformers & Data"
        IRT["InfraredRemoteTransformer"]
        URC["UniversalRemoteCommands.h"]
        IPM["InfraredProtocolMapper"]
    end

    IC -->|"delegates remote UI"| URS
    IC -->|"uses"| IS
    IC -->|"loads/saves .ir files"| LFS
    IC -->|"parses .ir format"| IRT
    URS -->|"reads commands"| URC
    IS -->|"maps protocols"| IPM
    IC -->|"validates args"| UIM
```
**Sources:** [src/Controllers/InfraredController.h:24-50](), [src/Shells/UniversalRemoteShell.h:11-21](), [src/Services/InfraredService.h:23-59]()

## InfraredService

`InfraredService` acts as the hardware abstraction layer. Depending on the build configuration (e.g., `INFRARED_IREMOTE_ESP8266`), it utilizes either `IRremoteESP8266` or `Arduino-IRremote` backends [src/Services/InfraredService.h:12-18]().

### Key Capabilities
- **Protocol Encoding**: For popular protocols (NEC, Samsung, Sony, LG), it uses native library encoders [src/Services/InfraredService.cpp:56-113]().
- **MakeHex Fallback**: For the 80+ protocols not natively supported by the IR library's high-level API, it utilizes a `MakeHex` implementation to generate raw timing sequences from protocol definitions [src/Services/InfraredService.cpp:116-128]().
- **Raw I/O**: Supports sending and receiving raw pulse/space timings in microseconds [src/Services/InfraredService.cpp:152-155](), [src/Services/InfraredService.cpp:206-224]().
- **Jamming**: Implements IR jamming via carrier frequency flooding, frequency sweeping, or random noise [src/Services/InfraredService.h:37-40]().

**Sources:** [src/Services/InfraredService.cpp:17-42](), [src/Services/InfraredService.cpp:44-129](), [src/Services/InfraredService.h:23-59]()

## InfraredController Logic Flow

The `InfraredController` handles command dispatching and the user-facing lifecycle of IR operations.

### Command Execution Pipeline

```mermaid
sequenceDiagram
    participant User
    participant IC as InfraredController
    participant IS as InfraredService
    participant DV as IDeviceView

    User->>IC: handleCommand("receive")
    IC->>IS: startReceiver()
    loop Until ENTER pressed
        IS->>IC: receiveInfraredCommand()
        Note over IC: If signal detected
        IC->>DV: show(PinoutConfig)
        IC->>User: Print Protocol/Addr/Cmd
    end
    IC->>IS: stopReceiver()
```
**Sources:** [src/Controllers/InfraredController.cpp:39-51](), [src/Controllers/InfraredController.cpp:92-164]()

### Key Functions
- `handleSend()`: Parses device, subdevice, and function arguments (decimal or hex) and transmits via the service [src/Controllers/InfraredController.cpp:56-87]().
- `handleReceive()`: Offers a choice between decoded protocol view or raw timing view [src/Controllers/InfraredController.cpp:92-114]().
- `handleReplay()`: Implements a "tape recorder" mechanism where multiple IR frames (timings + carrier freq + gap) can be recorded into RAM and played back in sequence [src/Controllers/InfraredController.h:56-60](), [src/Controllers/InfraredController.cpp:45]().

## Universal Remote & Device-B-Gone

The system includes a `UniversalRemoteShell` and a `handleDeviceBgone` feature that leverage a large database of known power/mute/volume codes for various manufacturers.

- **Device-B-Gone**: Iterates through the `universalOnOff` array in `UniversalRemoteCommands.h`, sending every known "Power" command in sequence to turn off surrounding TVs/appliances [src/Controllers/InfraredController.cpp:169-203]().
- **Universal Remote Shell**: An interactive menu allowing users to select an action (e.g., "VOL UP") and blast all corresponding codes for that action across all supported protocols [src/Shells/UniversalRemoteShell.cpp:15-59]().

**Sources:** [src/Data/UniversalRemoteCommands.h:17-251](), [src/Shells/UniversalRemoteShell.cpp:62-85]()

## File Format (.ir)

The firmware supports the `.ir` file format (compatible with Flipper Zero) for storing and loading IR remotes. This is handled by the `InfraredRemoteTransformer`.

### Transformer Logic
- **Parsing**: `transformFromFileFormat` reads the text-based IR file, extracting `name`, `type` (parsed/raw), `protocol`, `address`, and `command` (or `data` for raw types) [src/Transformers/InfraredRemoteTransformer.cpp:32-109]().
- **Serialization**: `transformToFileFormat` converts a vector of `InfraredFileRemoteCommand` objects back into the `.ir` string format for saving to LittleFS [src/Transformers/InfraredRemoteTransformer.cpp:111-151]().

**Sources:** [src/Transformers/InfraredRemoteTransformer.h:9-20](), [src/Models/InfraredFileRemoteCommand.h:1-20]()

## USB IR Toy Emulation

The `InfraredToyAdapter` provides a one-shot mode that makes the ESP32 Bit Pirate compatible with the **USB IR Toy v2** protocol. This allows the device to be used with PC-side software like LIRC or WinLIRC.

- **Protocol States**: Manages transitions between `COMMAND_MODE`, `SAMPLE_RX_MODE`, and `TX_RECEIVE_CHUNKS` [src/Adapters/InfraredToyAdapter.h:25-30]().
- **RMT Integration**: Uses the ESP32 RMT (Remote Control) peripheral to handle high-precision IR timing required by the IR Toy protocol [src/Adapters/InfraredToyAdapter.cpp:129-131]().

**Sources:** [src/Adapters/InfraredToyAdapter.cpp:5-33](), [src/Adapters/InfraredToyAdapter.h:15-150]()

---

# Page: RFID & NRF24

# RFID & NRF24

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/Rf24Controller.cpp](src/Controllers/Rf24Controller.cpp)
- [src/Controllers/Rf24Controller.h](src/Controllers/Rf24Controller.h)
- [src/Services/Rf24Service.cpp](src/Services/Rf24Service.cpp)
- [src/Services/Rf24Service.h](src/Services/Rf24Service.h)
- [src/Services/RfidService.cpp](src/Services/RfidService.cpp)
- [src/Services/RfidService.h](src/Services/RfidService.h)
- [src/Vendors/PN532.cpp](src/Vendors/PN532.cpp)
- [src/Vendors/PN532.h](src/Vendors/PN532.h)
- [src/Vendors/RFIDInterface.h](src/Vendors/RFIDInterface.h)

</details>



The ESP32 Bit Pirate provides comprehensive support for short-range wireless protocols, specifically targeting 13.56 MHz RFID/NFC via the PN532 controller and 2.4 GHz radio communication via the NRF24L01+ transceiver. These modules are integrated through dedicated service layers that abstract hardware-specific SPI/I2C interactions into high-level operations like tag cloning or radio spectrum sweeping.

## RFID & NFC (PN532)

The RFID subsystem is built around the `RfidService` and the `PN532` vendor class. It supports ISO14443A (MIFARE) and FeliCa protocols. The implementation allows for reading UIDs, dumping full tag contents, writing NDEF messages, and cloning tags to "magic" Chinese Backdoor (CUID/UID) cards.

### Architecture and Data Flow

The `RfidService` acts as a bridge between the CLI controller and the `PN532` driver. It manages the I2C lifecycle and provides formatted strings for terminal output.

| Class | Responsibility |
|:---|:---|
| `RfidController` | Handles CLI commands, user prompts for hex data, and terminal rendering. |
| `RfidService` | Manages the `PN532` instance lifecycle and I2C bus initialization [src/Services/RfidService.cpp:5-16](). |
| `PN532` | Implements the `RFIDInterface` and handles low-level protocol logic (MIFARE Classic, Ultralight, NTAG, FeliCa) [src/Vendors/PN532.cpp:25-30](). |
| `RFIDInterface` | Defines the standard structure for `Uid`, `PrintableUID`, and `ReturnCode` [src/Vendors/RFIDInterface.h:17-52](). |

### Key Features
*   **Tag Identification**: Automatically detects tag type (e.g., MIFARE 1K, NTAG213, FeliCa) based on SAK and capacity [src/Vendors/PN532.cpp:157-170]().
*   **Mifare Authentication**: Uses a hardcoded dictionary of 16 common keys to attempt sector authentication [src/Vendors/RFIDInterface.h:56-73]().
*   **Cloning**: Supports cloning MIFARE UIDs by attempting a "backdoor" write to Block 0, falling back to a direct write if the tag is already unlocked [src/Vendors/PN532.cpp:81-115]().

### RFID System Interaction Diagram

This diagram illustrates the flow from a user command to the physical PN532 hardware.

```mermaid
graph TD
    subgraph "CLI Layer"
        A["RfidController"]
    end

    subgraph "Service Layer"
        B["RfidService"]
    end

    subgraph "Hardware Abstraction Layer"
        C["PN532 Class"]
        D["Adafruit_PN532"]
    end

    A -- "read/write/clone" --> B
    B -- "begin(sda, scl)" --> C
    C -- "mifareclassic_WriteBlock0" --> D
    D -- "I2C Transaction" --> E["PN532 Module"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [src/Services/RfidService.h:9-54](), [src/Vendors/PN532.h:17-83](), [src/Vendors/RFIDInterface.h:17-112]()

---

## NRF24L01 (2.4 GHz Radio)

The NRF24 implementation provides a versatile toolset for interacting with NRF24L01+ transceivers over SPI. Beyond standard packet transmission and reception, it includes diagnostic tools like carrier detection and spectrum analysis.

### Implementation Details

The `Rf24Service` wraps the `RF24` library, providing a stateful interface for configuring channels, data rates, and CRC lengths.

*   **Initialization**: The service handles SPI bus setup and radio object instantiation [src/Services/Rf24Service.cpp:3-43]().
*   **Dynamic Payloads**: Supports both fixed-length and dynamic payload lengths (DPL), which are common in different NRF24 implementations [src/Services/Rf24Service.cpp:77-84]().
*   **Hardware Compatibility**: Includes specific initialization for the T-Embed S3 CC1101 Plus hardware [src/Services/Rf24Service.cpp:19-21]().

### Radio Configuration Space

The `Rf24Config` struct defines the operational parameters for a session:

| Parameter | Range/Values | Description |
|:---|:---|:---|
| `channel` | 0 - 125 | RF frequency (2400 + channel) MHz [src/Services/Rf24Service.h:11]() |
| `addrLen` | 3, 4, or 5 bytes | Length of the hardware address [src/Services/Rf24Service.h:19]() |
| `crcBits` | 0, 8, 16 | CRC error checking bits [src/Services/Rf24Service.h:22]() |
| `dataRate` | 250k, 1M, 2M | Communication speed [src/Services/Rf24Service.h:23]() |

### NRF24 Command Dispatch

The `Rf24Controller` manages the user interface for the radio, including specialized modes like spectrum scanning.

```mermaid
graph TD
    subgraph "Rf24Controller Commands"
        CMD_CONFIG["handleConfig()"]
        CMD_SCAN["handleScan()"]
        CMD_JAM["handleJam()"]
        CMD_WATER["handleWaterfall()"]
    end

    subgraph "Rf24Service Operations"
        SVC_INIT["configure()"]
        SVC_RX["initRx(Rf24Config)"]
        SVC_CARRIER["testCarrier()"]
        SVC_RPD["testRpd()"]
    end

    CMD_CONFIG --> SVC_INIT
    CMD_SCAN --> SVC_RPD
    CMD_WATER --> SVC_RPD
    CMD_JAM --> SVC_INIT
    
    subgraph "Physical Hardware"
        NRF_CHIP["NRF24L01+ (SPI)"]
    end

    SVC_INIT --> NRF_CHIP
    SVC_RPD --> NRF_CHIP
```
**Sources:** [src/Controllers/Rf24Controller.h:18-67](), [src/Services/Rf24Service.cpp:45-135]()

### Advanced Radio Modes

1.  **Scanner (`handleScan`)**: Iterates through all 126 channels and uses `testRPD()` (Received Power Detector) to identify active frequencies [src/Controllers/Rf24Controller.cpp:14]().
2.  **Waterfall (`handleWaterfall`)**: Provides a real-time visual representation of the 2.4 GHz spectrum activity in the terminal [src/Controllers/Rf24Controller.cpp:16]().
3.  **Jammer (`handleJam`)**: Sets the radio to a constant carrier mode on a specific frequency to disrupt local 2.4 GHz communication [src/Controllers/Rf24Controller.cpp:17]().
4.  **Sniffer/Receiver**: Configures the radio with a specific address and pipe to capture incoming packets, supporting hex/ASCII formatting [src/Controllers/Rf24Controller.cpp:108-115]().

**Sources:** [src/Controllers/Rf24Controller.cpp:7-20](), [src/Services/Rf24Service.cpp:273-286]()

---

# Page: Cellular (SIM/GSM)

# Cellular (SIM/GSM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/CellController.cpp](src/Controllers/CellController.cpp)
- [src/Controllers/CellController.h](src/Controllers/CellController.h)
- [src/Data/CellAtProfiles.h](src/Data/CellAtProfiles.h)
- [src/Services/CellService.cpp](src/Services/CellService.cpp)
- [src/Services/CellService.h](src/Services/CellService.h)
- [src/Shells/CellCallShell.cpp](src/Shells/CellCallShell.cpp)
- [src/Shells/CellCallShell.h](src/Shells/CellCallShell.h)
- [src/Shells/CellSmsShell.cpp](src/Shells/CellSmsShell.cpp)
- [src/Shells/CellSmsShell.h](src/Shells/CellSmsShell.h)

</details>



The Cellular subsystem provides a comprehensive interface for interacting with GSM/LTE modems via AT commands. It enables SIM card management, SMS operations, voice call control, and network status monitoring through a structured command-line interface and specialized sub-shells.

## Architecture Overview

The cellular implementation is divided into three primary layers: the **Controller** (command routing), the **Service** (AT command transport and profile management), and **Shells** (interactive sub-menus for specific workflows like SMS or Calls).

### Component Relationship
The following diagram illustrates the relationship between the cellular entities and the underlying hardware communication.

**Cellular System Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input"]
        B["Modem Status"]
        C["SMS Management"]
    end

    subgraph "Code Entity Space"
        D["CellController"]
        E["CellService"]
        F["CellAtProfile"]
        G["CellSmsShell"]
        H["CellCallShell"]
        I["AtTransformer"]
        J["Serial1 (ESP32 UART)"]
    end

    A --> D
    D --> G
    D --> H
    D --> E
    G --> E
    H --> E
    E --> F
    E --> I
    E --> J
    
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-dasharray: 5 5
```
**Sources:** [src/Controllers/CellController.h:18-28](), [src/Services/CellService.h:7-100](), [src/Data/CellAtProfiles.h:4-78]()

## CellService and AT Profiles

The `CellService` class handles the low-level UART communication with the modem [src/Services/CellService.cpp:18-36](). It abstracts the raw AT commands into high-level C++ methods.

### Profile-Based Command Execution
To support various modem manufacturers (SIMCom, Quectel, etc.), the system uses a `CellAtProfile` structure. This structure maps logical actions to specific AT command strings [src/Data/CellAtProfiles.h:4-78]().

*   **Command Dispatch:** `CellService::sendCommand` appends `\r` to the command and waits for a response [src/Services/CellService.cpp:52-60]().
*   **Response Parsing:** `CellService::readResponse` scans the incoming buffer for `OK`, `ERROR`, `+CME ERROR`, or `+CMS ERROR` to determine transaction completion [src/Services/CellService.cpp:62-80]().
*   **Default Profile:** The `GENERIC_CELL_PROFILE` provides standard 3GPP 27.007 commands such as `AT+CPIN?` for SIM status and `AT+CSQ` for signal strength [src/Data/CellAtProfiles.h:80-155]().

**Sources:** [src/Services/CellService.cpp:5-14](), [src/Services/CellService.cpp:52-80](), [src/Data/CellAtProfiles.h:80-155]()

## CellController Command Set

The `CellController` acts as the primary entry point for the `cell` command. It routes sub-commands to specific handlers [src/Controllers/CellController.cpp:30-46]().

| Command | Function | Implementation |
| :--- | :--- | :--- |
| `config` | Sets RX/TX pins and baudrate; detects modem. | [src/Controllers/CellController.cpp:64-96]() |
| `modem` | Displays manufacturer, model, IMEI, and revision. | [src/Controllers/CellController.cpp:101-112]() |
| `sim` | Shows SIM state, ICCID, IMSI, and storage status. | [src/Controllers/CellController.cpp:117-139]() |
| `network` | Displays signal strength (CSQ) and registration status. | [src/Controllers/CellController.cpp:144-158]() |
| `operator` | Scans for available network operators (COPS). | [src/Controllers/CellController.cpp:163-182]() |
| `sms` | Launches the interactive `CellSmsShell`. | [src/Controllers/CellController.cpp:241-244]() |
| `call` | Launches the interactive `CellCallShell`. | [src/Controllers/CellController.cpp:258-261]() |

**Sources:** [src/Controllers/CellController.cpp:30-46](), [src/Controllers/CellController.h:51-84]()

## SMS and Call Shells

Complex interactions are handled via dedicated shell classes that provide a menu-driven interface using the `UserInputManager`.

### SMS Shell (`CellSmsShell`)
The SMS shell manages message lifecycles. It automatically configures the modem to Text Mode (`AT+CMGF=1`) and sets the charset to `GSM` before operations [src/Shells/CellSmsShell.cpp:57-58]().

*   **List:** Retrieves messages based on filters (ALL, REC UNREAD, etc.) [src/Shells/CellSmsShell.cpp:47-64]().
*   **Read:** Fetches a specific message by index using `AT+CMGR` [src/Shells/CellSmsShell.cpp:66-77]().
*   **Send:** Two-stage process: `AT+CMGS="number"`, wait for the `>` prompt, then send text followed by `Ctrl+Z` (0x1A) [src/Shells/CellSmsShell.cpp:108-136]().

### Call Shell (`CellCallShell`)
The Call shell provides controls for voice circuit management.

*   **Dial:** Executes `ATD<number>;` and monitors the line [src/Shells/CellCallShell.cpp:42-67]().
*   **Hangup:** Sends `ATH` (or `AT+CHUP` depending on profile) to terminate active calls [src/Shells/CellCallShell.cpp:75-79]().
*   **List:** Uses `AT+CLCC` to show current call state (Active, Held, Dialing, Alerting) [src/Shells/CellCallShell.cpp:81-85]().

**Sources:** [src/Shells/CellSmsShell.cpp:18-45](), [src/Shells/CellCallShell.cpp:19-40](), [src/Services/CellService.cpp:89-98]()

## Data Flow: Sending an SMS

The following diagram traces the data flow from a user's request to send an SMS down to the hardware UART.

**SMS Transmission Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant S as CellSmsShell
    participant C as CellService
    participant A as AtTransformer
    participant H as Hardware (UART)

    U->>S: Select "Send SMS"
    S->>U: Request Phone Number & Text
    U->>S: "+12345678", "Hello"
    S->>C: smsBeginSend("+12345678")
    C->>H: "AT+CMGS=\"+12345678\"\r"
    H-->>C: "> "
    C-->>S: Ready
    S->>C: smsSendText("Hello")
    C->>H: "Hello" + 0x1A (Ctrl+Z)
    H-->>C: "+CMGS: 1\r\nOK"
    C-->>S: Success
    S->>U: "✅ SMS sent: OK"
```
**Sources:** [src/Shells/CellSmsShell.cpp:108-136](), [src/Services/CellService.cpp:89-98](), [src/Services/CellService.h:65-66]()

---

# Page: USB Mode (ESP32-S3 Native USB)

# USB Mode (ESP32-S3 Native USB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/UsbS3Controller.cpp](src/Controllers/UsbS3Controller.cpp)
- [src/Services/UsbS3Service.cpp](src/Services/UsbS3Service.cpp)
- [src/Services/UsbS3Service.h](src/Services/UsbS3Service.h)
- [src/Shells/UsbAdapterShell.cpp](src/Shells/UsbAdapterShell.cpp)
- [src/Shells/UsbAdapterShell.h](src/Shells/UsbAdapterShell.h)

</details>



The ESP32-S3 features a native USB OTG peripheral that the ESP32 Bit Pirate leverages to provide advanced device emulation and hardware adapter capabilities. This module is managed by the `UsbS3Controller` [src/Controllers/UsbS3Controller.cpp:6-25](), which coordinates between user commands and the underlying `UsbS3Service` [src/Services/UsbS3Service.cpp:22-23]().

The USB subsystem operates in two primary modes:
1.  **Composite Device Emulation**: The firmware acts as a multi-interface USB device (HID, Mass Storage) while maintaining the active CLI session.
2.  **One-Shot Adapter Reboot**: The device reconfigures its entire USB stack and reboots into a dedicated hardware bridge mode (e.g., Flashrom, OpenOCD) [src/Shells/UsbAdapterShell.cpp:53-64]().

### System Architecture

The following diagram illustrates how the USB controllers and services interact with the native hardware and the CLI.

**USB Subsystem Entity Map**
```mermaid
graph TD
    subgraph "Command Layer"
        "UsbS3Controller"["UsbS3Controller"]
        "UsbAdapterShell"["UsbAdapterShell"]
        "MouseShell"["MouseShell"]
    end

    subgraph "Service Layer"
        "UsbS3Service"["UsbS3Service"]
        "NvsService"["NvsService"]
    end

    subgraph "Hardware Abstraction (TinyUSB)"
        "USBHIDKeyboard"["USBHIDKeyboard"]
        "USBHIDMouse"["USBHIDMouse"]
        "USBMSC"["USBMSC"]
        "USBHost"["usb_host.h"]
    end

    "UsbS3Controller" -->|"handleCommand()"| "UsbS3Service"
    "UsbS3Controller" -->|"run()"| "UsbAdapterShell"
    "UsbS3Controller" -->|"run()"| "MouseShell"
    "UsbAdapterShell" -->|"saveOneShotBootMode()"| "NvsService"
    "UsbS3Service" --> "USBHIDKeyboard"
    "UsbS3Service" --> "USBHIDMouse"
    "UsbS3Service" --> "USBMSC"
    "UsbS3Service" --> "USBHost"
```
Sources: [src/Controllers/UsbS3Controller.cpp:30-41](), [src/Services/UsbS3Service.h:20-68](), [src/Shells/UsbAdapterShell.h:9-24]()

---

### USB HID Emulation
The firmware can emulate a variety of Human Interface Devices. The `UsbS3Service` manages global instances of `USBHIDKeyboard`, `USBHIDMouse`, `USBHIDGamepad`, and `USBHIDSystemControl` [src/Services/UsbS3Service.cpp:12-20](). 

*   **Keyboard**: Supports string injection [src/Services/UsbS3Service.cpp:43-55]() and a "Bridge Mode" where terminal input is forwarded directly to the target host [src/Controllers/UsbS3Controller.cpp:72-112]().
*   **Mouse**: Provides movement, clicking, and a "jiggle" mode to prevent host sleep [src/Controllers/UsbS3Controller.cpp:187-201]().
*   **Gamepad**: Emulates a standard controller with buttons and HAT switch support [src/Services/UsbS3Service.cpp:129-155]().

For details, see [USB HID Emulation](#6.1).

### USB Mass Storage (SD Card)
The `storage` command allows the ESP32-S3 to act as a USB flash drive, exposing the onboard SD card to the host computer [src/Controllers/UsbS3Controller.cpp:31](). The `UsbS3Service::storageBegin` method initializes the `USBMSC` (Mass Storage Class) and maps SD card sectors to USB requests via `storageReadCallback` and `storageWriteCallback` [src/Services/UsbS3Service.cpp:179-207]().

Sources: [src/Services/UsbS3Service.cpp:209-239]()

### USB Host Mode
The ESP32-S3 can switch from a device to a host to inspect other USB peripherals. The `handleHost()` method [src/Controllers/UsbS3Controller.cpp:36]() utilizes the ESP-IDF USB Host stack to detect connected devices and dump their descriptors (VID, PID, and configuration strings) [src/Services/UsbS3Service.h:50-54]().

### USB Adapter Modes
The `UsbAdapterShell` provides a menu to reboot the device into specialized "One-Shot" modes [src/Shells/UsbAdapterShell.cpp:14-51](). These modes transform the Bit Pirate into a dedicated hardware tool that interfaces with standard PC software:

*   **Flashrom (serprog)**: For SPI flash programming.
*   **OpenOCD**: For JTAG/SWD debugging via the Bus Pirate protocol.
*   **AVRdude**: For AVR chip programming.
*   **SUMP**: For logic analysis using PulseView/sigrok.

**Adapter Selection Logic**
```mermaid
sequenceDiagram
    participant U as User
    participant C as UsbS3Controller
    participant S as UsbAdapterShell
    participant N as NvsService
    participant E as ESP.restart()

    U->>C: "adapter" command
    C->>S: run()
    S->>U: Display Adapter Menu
    U->>S: Select (e.g., OpenOCD)
    S->>N: saveOneShotBootMode(OpenOcdBusPirate)
    S->>N: saveOneShotOpenOcdBusPirateConfig(pins...)
    S->>E: Trigger System Reset
    Note over E: Device reboots into Adapter Mode
```
Sources: [src/Shells/UsbAdapterShell.cpp:136-171](), [src/Controllers/UsbS3Controller.cpp:37]()

For details, see [USB Adapter Modes (Flashrom, OpenOCD, AVRdude, SUMP)](#6.2).

---
**Sources:**
- [src/Controllers/UsbS3Controller.cpp:1-41]()
- [src/Services/UsbS3Service.h:20-68]()
- [src/Services/UsbS3Service.cpp:12-55](), [src/Services/UsbS3Service.cpp:179-239]()
- [src/Shells/UsbAdapterShell.h:37-48]()
- [src/Shells/UsbAdapterShell.cpp:14-64]()

---

# Page: USB HID Emulation

# USB HID Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/BluetoothController.cpp](src/Controllers/BluetoothController.cpp)
- [src/Controllers/BluetoothController.h](src/Controllers/BluetoothController.h)
- [src/Controllers/UsbS3Controller.cpp](src/Controllers/UsbS3Controller.cpp)
- [src/Controllers/UsbS3Controller.h](src/Controllers/UsbS3Controller.h)
- [src/Services/BluetoothService.cpp](src/Services/BluetoothService.cpp)
- [src/Services/BluetoothService.h](src/Services/BluetoothService.h)
- [src/Services/UsbS3Service.cpp](src/Services/UsbS3Service.cpp)
- [src/Services/UsbS3Service.h](src/Services/UsbS3Service.h)
- [src/Shells/MouseShell.cpp](src/Shells/MouseShell.cpp)
- [src/Shells/MouseShell.h](src/Shells/MouseShell.h)

</details>



The ESP32 Bit Pirate leverages the native USB capabilities of the ESP32-S3 and the Bluetooth Low Energy (BLE) stack to emulate Human Interface Devices (HID). This allows the device to act as a keyboard, mouse, gamepad, or system controller. The system supports both direct command injection (e.g., sending strings) and bridge modes where terminal input is relayed directly to the target host.

## HID Architecture Overview

The firmware implements HID emulation through two primary controllers: `UsbS3Controller` for native USB-S3 connections and `BluetoothController` for wireless BLE HID. Both controllers share a common abstraction for interactive mouse control called `MouseShell`.

### Native USB HID (TinyUSB)
Native USB emulation utilizes the `UsbS3Service`, which manages global instances of `USBHIDKeyboard`, `USBHIDMouse`, `USBHIDGamepad`, and `USBHIDSystemControl` [src/Services/UsbS3Service.cpp:12-20](). These instances register their interfaces with the TinyUSB stack before the composite device starts [src/Services/UsbS3Service.cpp:13-14]().

### Bluetooth BLE HID
BLE HID is managed by `BluetoothService`. It initializes a `BLEHIDDevice` and sets up HID report maps for keyboard and mouse input [src/Services/BluetoothService.cpp:38-41]().

### HID Entity Mapping
The following diagram illustrates how natural language commands map to specific service implementations and HID reports.

**Diagram: HID Command to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["TerminalCommand"]
    end

    subgraph "Controllers"
        USB_C["UsbS3Controller"]
        BT_C["BluetoothController"]
    end

    subgraph "Services"
        USB_S["UsbS3Service"]
        BT_S["BluetoothService"]
    end

    subgraph "Hardware Drivers"
        TUSB["TinyUSB (USBHIDKeyboard/Mouse)"]
        BLE["NimBLE (BLEHIDDevice)"]
    end

    CMD -->|"keyboard/mouse/gamepad"| USB_C
    CMD -->|"keyboard/mouse"| BT_C

    USB_C -->|"keyboardSendString()"| USB_S
    USB_C -->|"mouseMove()"| USB_S
    
    BT_C -->|"sendKeyboardText()"| BT_S
    BT_C -->|"mouseMove()"| BT_S

    USB_S --> TUSB
    BT_S --> BLE
```
Sources: [src/Controllers/UsbS3Controller.cpp:30-41](), [src/Controllers/BluetoothController.cpp:27-40](), [src/Services/UsbS3Service.cpp:12-20](), [src/Services/BluetoothService.cpp:38-46]()

---

## Keyboard Emulation

Keyboard functionality supports three main modes: direct string injection, chunked injection (to avoid buffer overflows on the host), and bridge mode.

### String Injection
Strings are sent by looking up the HID keycode for each character.
*   **USB:** `UsbS3Service::keyboardSendString` uses the standard `USBHIDKeyboard` write method [src/Services/UsbS3Service.cpp:43-55]().
*   **Bluetooth:** `BluetoothService::sendKeyboardText` uses a local `AsciiHid` lookup table to determine keycodes and shift-key requirements [src/Services/BluetoothService.cpp:128-150]().

### Keyboard Bridge Mode
Bridge mode creates a real-time relay between the Bit Pirate terminal and the HID target. 
1.  The controller enters a `while(true)` loop [src/Controllers/UsbS3Controller.cpp:92-111]().
2.  It polls `terminalInput.readChar()` [src/Controllers/UsbS3Controller.cpp:101]().
3.  If a character is received, it is immediately sent via `usbService.keyboardSendString()` or `bluetoothService.sendKeyboardText()` [src/Controllers/UsbS3Controller.cpp:108]().
4.  **Loop Protection:** If the terminal and the HID target are on the same host, the system warns the user and provides an option to ignore `ENTER` keys to prevent recursive command execution loops [src/Controllers/UsbS3Controller.cpp:76-88]().

Sources: [src/Controllers/UsbS3Controller.cpp:72-112](), [src/Controllers/BluetoothController.cpp:189-224](), [src/Services/UsbS3Service.cpp:43-55](), [src/Services/BluetoothService.cpp:128-150]()

---

## Mouse Emulation & MouseShell

The `MouseShell` class provides a unified interactive interface for both USB and Bluetooth mouse control. It abstracts the underlying transport (USB vs BLE) using functional callbacks.

### Interaction Flow
When the `mouse` command is issued without arguments, the controller invokes `mouseShell.run()` [src/Controllers/UsbS3Controller.cpp:177-183]().

**Diagram: MouseShell Data Flow**
```mermaid
sequenceDiagram
    participant U as User (Terminal)
    participant MS as MouseShell
    participant SVC as UsbS3Service / BluetoothService
    
    U->>MS: Select "Move Up" (Choice 0)
    MS->>SVC: move(0, -step)
    SVC->>SVC: Wait 1500ms for HID Init
    SVC->>Target: HID Mouse Report (dy = -50)
    MS->>U: Print "USB Mouse: Up"
```
Sources: [src/Shells/MouseShell.cpp:12-50](), [src/Controllers/UsbS3Controller.cpp:177-183](), [src/Services/UsbS3Service.cpp:81-88]()

### Features
*   **Jiggle Mode:** Moves the mouse randomly within a `-127` to `127` range at a set interval (default 1000ms) to prevent host sleep [src/Shells/MouseShell.cpp:52-76]().
*   **Configurable Steps:** Users can adjust the pixel distance for each move command [src/Shells/MouseShell.cpp:37-39]().
*   **Clicking:** Supports both left and right clicks by sending HID button bitmasks (0x01 for left, 0x02 for right) [src/Services/BluetoothService.cpp:188-191]().

Sources: [src/Shells/MouseShell.cpp:12-76](), [src/Services/UsbS3Service.cpp:90-104](), [src/Services/BluetoothService.cpp:179-191]()

---

## Gamepad and System Control

### Gamepad Emulation (USB Only)
The `UsbS3Service` provides a `gamepadPress` function that simulates a standard digital gamepad. It supports the following mappings [src/Services/UsbS3Service.cpp:115-155]():
*   **HAT Switch:** Up, Down, Left, Right, Center [src/Services/UsbS3Service.cpp:129-136]().
*   **Buttons:** A, B, Start, Select [src/Services/UsbS3Service.cpp:137-144]().
Each press is followed by a 500ms delay and a state reset to simulate a physical button release [src/Services/UsbS3Service.cpp:149-154]().

### System Control
The `sysctrl` command (USB only) utilizes the `USBHIDSystemControl` class to send OS-level power management signals [src/Services/UsbS3Service.cpp:18]():
*   **Sleep:** Sends a sleep command to the host [src/Services/UsbS3Service.h:59]().
*   **Wake:** Sends a wake-up signal [src/Services/UsbS3Service.h:60]().
*   **Power Off:** Sends a power-down signal with a configurable hold duration [src/Services/UsbS3Service.h:61]().

Sources: [src/Services/UsbS3Service.cpp:106-155](), [src/Controllers/UsbS3Controller.cpp:34-35](), [src/Services/UsbS3Service.h:56-61]()

---

## Configuration and Descriptors

Native USB HID descriptors (VID, PID, Manufacturer, Product String) are configurable via `GlobalState`. The `UsbS3Service::configure` method applies these settings to the `USB` object before `USB.begin()` is called [src/Services/UsbS3Service.cpp:25-32]().

For Bluetooth, the device name is configurable during `startServer`, and the manufacturer is hardcoded as "M5Stack" with a specific PnP ID [src/Services/BluetoothService.cpp:43-44]().

Sources: [src/Services/UsbS3Service.cpp:25-32](), [src/Services/BluetoothService.cpp:29-46](), [src/Controllers/UsbS3Controller.cpp:162-169]()

---

# Page: USB Adapter Modes (Flashrom, OpenOCD, AVRdude, SUMP)

# USB Adapter Modes (Flashrom, OpenOCD, AVRdude, SUMP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Adapters/AvrDudeBusPirateAdapter.cpp](src/Adapters/AvrDudeBusPirateAdapter.cpp)
- [src/Adapters/AvrDudeBusPirateAdapter.h](src/Adapters/AvrDudeBusPirateAdapter.h)
- [src/Adapters/FlashromSerprogAdapter.cpp](src/Adapters/FlashromSerprogAdapter.cpp)
- [src/Adapters/FlashromSerprogAdapter.h](src/Adapters/FlashromSerprogAdapter.h)
- [src/Adapters/OpenOcdBusPirateAdapter.cpp](src/Adapters/OpenOcdBusPirateAdapter.cpp)
- [src/Adapters/OpenOcdBusPirateAdapter.h](src/Adapters/OpenOcdBusPirateAdapter.h)
- [src/Adapters/SumpLogicAnalyzerAdapter.cpp](src/Adapters/SumpLogicAnalyzerAdapter.cpp)
- [src/Adapters/SumpLogicAnalyzerAdapter.h](src/Adapters/SumpLogicAnalyzerAdapter.h)
- [src/Adapters/UsbUartBridgeAdapter.cpp](src/Adapters/UsbUartBridgeAdapter.cpp)
- [src/Adapters/UsbUartBridgeAdapter.h](src/Adapters/UsbUartBridgeAdapter.h)
- [src/Shells/UsbAdapterShell.cpp](src/Shells/UsbAdapterShell.cpp)
- [src/Shells/UsbAdapterShell.h](src/Shells/UsbAdapterShell.h)

</details>



USB Adapter modes are "one-shot" execution environments where the ESP32 Bit Pirate reboots into a dedicated firmware state to emulate specific hardware protocols over USB CDC. These modes allow the device to interface directly with industry-standard host software such as Flashrom, OpenOCD, AVRdude, and PulseView.

## Overview and Lifecycle

The adapter system is managed by the `UsbAdapterShell` [src/Shells/UsbAdapterShell.cpp:5-12](). When a user selects an adapter, the shell gathers necessary GPIO configurations, persists them to NVS, and triggers a system restart into a specific `OneShotBootMode` [src/Shells/UsbAdapterShell.cpp:53-64]().

### Data Flow: Selection to Execution

The following diagram illustrates how a user choice in the CLI transitions the system from the standard command environment into a dedicated USB adapter mode.

**USB Adapter Mode Transition**
```mermaid
graph TD
    subgraph "CLI Space"
        A["UsbAdapterShell::run()"] --> B["userInputManager.readValidatedChoiceIndex()"]
        B --> C{"Choice?"}
        C -- "1 (Flashrom)" --> D["rebootFlashromSerprog()"]
        C -- "3 (SUMP)" --> E["rebootSumpLogicAnalyzer()"]
        C -- "4 (OpenOCD)" --> F["rebootOpenOcdBusPirate()"]
    end

    subgraph "Persistence Layer"
        D & E & F --> G["nvsService.saveOneShotBootMode()"]
        G --> H["ESP.restart()"]
    end

    subgraph "Adapter Space (Post-Reboot)"
        H --> I["Startup Pipeline"]
        I --> J{"OneShotBootMode?"}
        J -- "SumpLogicAnalyzer" --> K["SumpLogicAnalyzerAdapter::run()"]
        J -- "OpenOcdBusPirate" --> L["OpenOcdBusPirateAdapter::run()"]
    end
```
Sources: [src/Shells/UsbAdapterShell.cpp:14-51](), [src/Shells/UsbAdapterShell.cpp:53-64]()

---

## Flashrom Serprog Adapter

The `FlashromSerprogAdapter` implements the `serprog` protocol, allowing the device to act as an SPI programmer for `flashrom`. It supports JEDEC-compatible SPI flash chips.

*   **Implementation**: Uses `SPIClass` (HSPI) for high-speed transactions [src/Adapters/FlashromSerprogAdapter.h:24]().
*   **Performance**: Default frequency is 8MHz, configurable up to 40MHz via the protocol [src/Adapters/FlashromSerprogAdapter.cpp:10-11]().
*   **Key Functions**:
    *   `handleCommand()`: Dispatches serprog commands like `CMD_O_SPIOP` (SPI Operation) and `CMD_S_SPI_FREQ` [src/Adapters/FlashromSerprogAdapter.cpp:160-241]().
    *   `handleSpiOperation()`: Executes the actual SPI data exchange with the target flash chip [src/Adapters/FlashromSerprogAdapter.cpp:221-222]().

Sources: [src/Adapters/FlashromSerprogAdapter.h:18-20](), [src/Adapters/FlashromSerprogAdapter.cpp:38-82]()

---

## OpenOCD Bus Pirate Adapter

The `OpenOcdBusPirateAdapter` provides a compatibility layer for OpenOCD using the Bus Pirate binary protocol. It supports both JTAG and SWD (Single Wire Debug) transports.

### Mode Switching
The adapter starts in `runBitbangMode` (BBIO1) and can switch into specific protocol sub-modes based on OpenOCD commands:
1.  **JTAG Mode**: Entered via `CMD_ENTER_JTAG_MODE` (0x06). Uses TCK, TMS, TDI, and TDO [src/Adapters/OpenOcdBusPirateAdapter.cpp:131-135]().
2.  **SWD Mode**: Entered via `CMD_ENTER_RAW_WIRE_MODE` (0x05). Uses SWCLK and SWDIO [src/Adapters/OpenOcdBusPirateAdapter.cpp:125-129]().

### Protocol Mapping
| OpenOCD Command | Code Entity | Action |
| :--- | :--- | :--- |
| `OOCD_TAP_SHIFT` | `shiftJtagTap()` | Shifts bits through the JTAG TAP [src/Adapters/OpenOcdBusPirateAdapter.cpp:208-236](). |
| `RAW_BULK_TRANSFER` | `swdWriteByte()` | Handles SWD data phases [src/Adapters/OpenOcdBusPirateAdapter.h:38](). |

Sources: [src/Adapters/OpenOcdBusPirateAdapter.h:18-20](), [src/Adapters/OpenOcdBusPirateAdapter.cpp:57-66](), [src/Adapters/OpenOcdBusPirateAdapter.cpp:103-147]()

---

## SUMP Logic Analyzer Adapter

The `SumpLogicAnalyzerAdapter` emulates an Open Bench Logic Sniffer (OLS) compatible device, allowing high-speed logic capture via PulseView or sigrok.

### Capture Mechanism
*   **Buffer Management**: Dynamically allocates the largest possible sample buffer based on available heap [src/Adapters/SumpLogicAnalyzerAdapter.cpp:240-251]().
*   **Sampling**: Uses `ESP.getCycleCount()` for precision timing [src/Adapters/SumpLogicAnalyzerAdapter.cpp:10-35]().
*   **Fast Path**: Implements `IRAM_ATTR` optimized sampling functions like `readSample8Fast()` which use direct register access to read GPIO states in a single CPU cycle [src/Adapters/SumpLogicAnalyzerAdapter.h:79-83]().

**Logic Capture Data Flow**
```mermaid
sequenceDiagram
    participant PV as PulseView (Host)
    participant AA as SumpLogicAnalyzerAdapter
    participant HW as ESP32 GPIO Regs

    PV->>AA: SUMP_SET_DIVIDER (Sample Rate)
    PV->>AA: SUMP_SET_READ_DELAY (Sample Count)
    PV->>AA: SUMP_RUN
    AA->>AA: calibrateCycleCounterHz()
    loop Every Sample
        AA->>HW: readSample8Fast()
        HW-->>AA: 8-bit Port State
        AA->>AA: Store in samples[]
    end
    AA->>PV: Serial.write(samples) (Reversed Order)
```
Sources: [src/Adapters/SumpLogicAnalyzerAdapter.h:30-32](), [src/Adapters/SumpLogicAnalyzerAdapter.cpp:42-69](), [src/Adapters/SumpLogicAnalyzerAdapter.cpp:163-202]()

---

## AVRdude Bus Pirate Adapter

The `AvrDudeBusPirateAdapter` emulates the legacy Bus Pirate binary SPI mode specifically for AVR In-System Programming (ISP).

*   **Protocol States**: Transitions between `WaitBbio`, `RawBitbang`, and `RawSpi` [src/Adapters/AvrDudeBusPirateAdapter.h:23-27]().
*   **AVR Specifics**:
    *   `handleAvrExtendedCommand()`: Handles special ISP instructions required by `avrdude` [src/Adapters/AvrDudeBusPirateAdapter.cpp:217-240]().
    *   `handleAvrExtendedPagedRead()`: Optimizes flash reading by processing pages directly in the adapter [src/Adapters/AvrDudeBusPirateAdapter.cpp:242-271]().
*   **Chip Select**: Maps the CS pin to the AVR `RESET` line [src/Shells/UsbAdapterShell.cpp:178-181]().

Sources: [src/Adapters/AvrDudeBusPirateAdapter.h:18-20](), [src/Adapters/AvrDudeBusPirateAdapter.cpp:14-39](), [src/Adapters/AvrDudeBusPirateAdapter.cpp:104-160]()

---

## USB-UART Bridge Adapter

The `UsbUartBridgeAdapter` provides a high-throughput, low-latency bridge between the Native USB CDC port and a hardware UART [src/Adapters/UsbUartBridgeAdapter.h:6]().

*   **Auto-Configuration**: Monitors `ARDUINO_USB_CDC_LINE_CODING_EVENT` to automatically update the hardware UART baud rate and parity settings when the host changes them (e.g., when running `picocom -b 115200`) [src/Adapters/UsbUartBridgeAdapter.cpp:69-86]().
*   **Buffering**: Uses 16KB internal buffers for both USB and UART to prevent data loss during high-speed transfers [src/Adapters/UsbUartBridgeAdapter.cpp:7-9]().
*   **Pumping Loop**: The `pumpBridgeOnce()` function performs bi-directional transfers and is optimized to minimize latency by double-pumping the UART-to-USB path [src/Adapters/UsbUartBridgeAdapter.cpp:136-142]().

Sources: [src/Adapters/UsbUartBridgeAdapter.h:14-16](), [src/Adapters/UsbUartBridgeAdapter.cpp:144-189]()

---

# Page: Web UI & Server Infrastructure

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

# Page: HTTP & WebSocket Servers

# HTTP & WebSocket Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Servers/DnsServer.cpp](src/Servers/DnsServer.cpp)
- [src/Servers/DnsServer.h](src/Servers/DnsServer.h)
- [src/Servers/HttpServer.cpp](src/Servers/HttpServer.cpp)
- [src/Servers/HttpServer.h](src/Servers/HttpServer.h)
- [src/Servers/WebSocketServer.cpp](src/Servers/WebSocketServer.cpp)
- [src/Servers/WebSocketServer.h](src/Servers/WebSocketServer.h)
- [src/Services/LittleFsService.cpp](src/Services/LittleFsService.cpp)
- [src/Services/LittleFsService.h](src/Services/LittleFsService.h)

</details>



The ESP32 Bit Pirate provides a comprehensive web-based infrastructure to facilitate remote interaction, file management, and captive portal functionality. This subsystem leverages the ESP-IDF `httpd` component to host a Web CLI and a REST API for the internal LittleFS filesystem.

## HTTP Server & Route Configuration

The `HttpServer` class manages the lifecycle of the web server and defines the RESTful endpoints used by the Web UI. It is initialized with a shared `httpd_handle_t` and references to `LittleFsService` and `JsonTransformer` [src/Servers/HttpServer.h:14-17]().

### Static File Serving
The server hosts the Web UI by serving embedded assets from the `webui/` directory. These assets are compiled into the firmware as byte arrays [src/Servers/HttpServer.h:10-12]().

| Route | Handler Function | Content Type | Source |
|-------|------------------|--------------|--------|
| `/` | `handleRootRequest` | `text/html` | [src/Servers/HttpServer.cpp:108-111]() |
| `/style.css` | `handleCssRequest` | `text/css` | [src/Servers/HttpServer.cpp:113-116]() |
| `/scripts.js` | `handleJsRequest` | `application/javascript` | [src/Servers/HttpServer.cpp:118-121]() |

### LittleFS REST API
The server provides a file management interface allowing the Web UI to interact with the internal LittleFS partition. This is used for managing `.ir` codes, `.sub` files, and session logs.

*   **List Directory**: `GET /littlefs/list?dir=/path` returns a JSON array of files and folders, including total/used partition space [src/Servers/HttpServer.cpp:134-181]().
*   **Download**: `GET /littlefs/download?file=filename` streams the file from LittleFS to the browser [src/Servers/HttpServer.h:32]().
*   **Upload**: `POST /littlefs/upload?file=filename` accepts binary data and writes it to the filesystem via `LittleFsService::write` [src/Servers/HttpServer.cpp:52-60]().
*   **Delete**: `DELETE /littlefs/delete?file=filename` removes the specified file [src/Servers/HttpServer.cpp:63-71]().

**Sources:** [src/Servers/HttpServer.cpp:3-85](), [src/Servers/HttpServer.h:14-37]()

---

## WebSocket Server & Real-Time Terminal

The `WebSocketServer` provides a full-duplex communication channel at the `/ws` endpoint [src/Servers/WebSocketServer.cpp:10-16](). It acts as a bridge between the browser's terminal emulator and the firmware's internal command processor.

### Data Flow and Buffering
When characters are received via WebSocket, the `wsHandler` pushes them into a `std::deque<char>` buffer [src/Servers/WebSocketServer.cpp:57-59](). The firmware's input system then consumes these characters using `readCharBlocking()` or `readCharNonBlocking()` [src/Servers/WebSocketServer.cpp:65-81]().

### Outbound Sanitization
To ensure compatibility with web-based terminal renderers, all outbound strings are passed through `sanitizeUtf8()`. This function validates byte sequences and strips invalid UTF-8 characters to prevent rendering artifacts in the browser [src/Servers/WebSocketServer.cpp:100-132]().

### Connection Management
The server supports a single active WebSocket client. If a new client connects, the previous socket is explicitly closed via `httpd_sess_trigger_close` to free resources [src/Servers/WebSocketServer.cpp:26-29, 134-141]().

**Sources:** [src/Servers/WebSocketServer.cpp:1-141](), [src/Servers/WebSocketServer.h:11-28]()

---

## Captive Portal & DNS Redirection

When the ESP32 Bit Pirate operates in Access Point (AP) mode, it employs a captive portal to automatically redirect users to the Web UI.

### DNS Redirection
The `DnsServer` class starts a DNS service on port 53. It uses a wildcard `"*"` configuration to resolve every DNS query to the ESP32's local IP address [src/Servers/DnsServer.cpp:12-16](). This service runs in a dedicated FreeRTOS task named `captive_dns` [src/Servers/DnsServer.cpp:17]().

### HTTP Redirection
To support the captive portal, the `HttpServer` must be configured to handle wildcard URIs. The `DnsServer::configureCaptiveDns` function increases `max_uri_handlers` to 9 and enables `httpd_uri_match_wildcard` [src/Servers/DnsServer.cpp:24-27]().

The `HttpServer::handleCaptivePortalRequest` checks the incoming request; if it does not match a known route, it issues a `302 Found` redirect to the `captivePortalUrl` [src/Servers/HttpServer.cpp:123-132]().

**Sources:** [src/Servers/DnsServer.cpp:4-35](), [src/Servers/HttpServer.cpp:87-106]()

---

## System Architecture Diagrams

### Server Component Interaction
This diagram illustrates how the different server entities relate to the underlying ESP-IDF `httpd` handle and the filesystem service.

```mermaid
graph TD
    subgraph "ESP-IDF Component"
        HTTPD["httpd_handle_t (Shared Server)"]
    end

    subgraph "Server Classes"
        HS["HttpServer"]
        WSS["WebSocketServer"]
        DNS["DnsServer"]
    end

    subgraph "Storage & Logic"
        LFS["LittleFsService"]
        JT["JsonTransformer"]
    end

    HS -- "Registers Routes" --> HTTPD
    WSS -- "Registers /ws" --> HTTPD
    HS -- "File Operations" --> LFS
    HS -- "Format JSON" --> JT
    DNS -- "Redirects to" --> HS
```
**Sources:** [src/Servers/HttpServer.h:16-17](), [src/Servers/WebSocketServer.h:13](), [src/Servers/DnsServer.h:9-10]()

### WebSocket Terminal Relay Pipeline
This diagram tracks the flow of data from a remote browser to the firmware's internal buffer.

```mermaid
sequenceDiagram
    participant Browser as "Web UI (Browser)"
    participant WS_Handler as "WebSocketServer::wsHandler"
    participant Buffer as "std::deque<char> buffer"
    participant CLI as "ActionDispatcher / Terminal"

    Browser->>WS_Handler: Send Text Frame (Command)
    WS_Handler->>WS_Handler: httpd_ws_recv_frame()
    loop For each char in payload
        WS_Handler->>Buffer: push_back()
    end
    CLI->>Buffer: readCharBlocking()
    Buffer-->>CLI: Return char
    CLI->>CLI: Execute Command
    CLI->>WS_Handler: sendText(Response)
    WS_Handler->>WS_Handler: sanitizeUtf8()
    WS_Handler->>Browser: httpd_ws_send_frame_async()
```
**Sources:** [src/Servers/WebSocketServer.cpp:21-62](), [src/Servers/WebSocketServer.cpp:65-72](), [src/Servers/WebSocketServer.cpp:83-98]()

---

## LittleFS Service Implementation

The `LittleFsService` provides a high-level C++ wrapper around the `LittleFS` library, including path normalization and recursive directory operations.

### Key Methods
*   **`normalizeUserPath`**: Prevents directory traversal attacks by checking for `..` and ensures consistent leading/trailing slashes [src/Services/LittleFsService.cpp:25-41]().
*   **`mkdirRecursive`**: Iteratively creates parent directories if they do not exist [src/Services/LittleFsService.cpp:189-206]().
*   **`readChunks`**: Uses a functional callback (`std::function<bool(const uint8_t*, size_t)>`) to stream file data in 4KB chunks, minimizing RAM usage during large file transfers [src/Services/LittleFsService.cpp:135-154]().
*   **`getSpace`**: Retrieves the total and used byte counts of the partition [src/Services/LittleFsService.h:46]().

**Sources:** [src/Services/LittleFsService.cpp:7-231](), [src/Services/LittleFsService.h:12-66]()

---

# Page: Web UI Frontend & Pirate Assistant

# Web UI Frontend & Pirate Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/States/GlobalState.h](src/States/GlobalState.h)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



The Web UI provides a high-performance, browser-based terminal interface for the ESP32 Bit Pirate. It features a custom terminal emulator with ANSI rendering, a LittleFS file management system, and the **Pirate Assistant**—an integrated natural language command translator powered by the Google Gemini API. The frontend is served as static headers from the ESP32's internal flash and communicates with the firmware via WebSockets.

## Architecture & Data Flow

The Web UI is a Single Page Application (SPA) contained within `webui/index.h`, `webui/style.h`, and `webui/scripts.h`. These files are embedded into the firmware as raw string literals to be served by the `HttpServer` [webui/index.h:3-5]().

### Communication Pipeline
1.  **WebSocket Relay**: The frontend connects to the `WebSocketServer` at `/ws`. Commands entered in the `input#command` field are sent as raw strings [webui/scripts.h:467-474]().
2.  **Echo Filtering**: To prevent the terminal from displaying double characters when the firmware echoes input, the frontend implements an `ECHO_FILTER_WINDOW_MS` (4000ms) logic. It tracks locally sent commands and suppresses identical incoming strings from the WebSocket for a short duration [webui/scripts.h:15-16](), [webui/scripts.h:545-565]().
3.  **ANSI Rendering**: Incoming data is processed to handle basic ANSI escape codes (like color and clearing) before being appended to the `textarea#output` [webui/scripts.h:510-540]().

### System Component Diagram
This diagram maps the browser-side JavaScript entities to the firmware-side handlers.

"Web UI & Pirate Assistant Logic Flow"
```mermaid
graph TD
    subgraph "Browser (Frontend)"
        A["input#command"] -- "WS.send()" --> B["WebSocket Connection"]
        C["Pirate Assistant (JS)"] -- "Fetch API" --> D["Gemini API"]
        D -- "JSON Response" --> C
        C -- "Set input#command" --> A
        E["File Panel (JS)"] -- "REST API" --> F["LittleFS Manager"]
    end

    subgraph "ESP32 Firmware (Backend)"
        B -- "onEvent()" --> G["WebSocketServer"]
        G -- "relay" --> H["TerminalView (Web)"]
        F -- "Route: /api/files" --> I["HttpServer"]
        I -- "LittleFS.open()" --> J["Flash Storage"]
    end

    subgraph "Natural Language Space"
        K["'How do I read I2C?'"] --> C
    end
```
Sources: [webui/scripts.h:467-474](), [webui/index.h:15-40](), [webui/scripts.h:17-45]()

## Pirate Assistant (Gemini Integration)

The Pirate Assistant is a natural language interface that translates user intent into firmware-specific command strings. It uses the `gemini-1.5-flash` model (configured as `gemini-3-flash-preview` in scripts) [webui/scripts.h:9-12]().

### Implementation Details
-   **System Prompt**: The assistant is initialized with a comprehensive system context (`GEMINI_TRANSLATOR_CONTEXT`) that defines the Bit Pirate's command syntax, available modes (I2C, UART, SPI, etc.), and safety rules [webui/scripts.h:17-145]().
-   **Output Format**: The assistant is strictly instructed to return JSON containing a `user_intent`, an array of `commands`, and `notes` regarding wiring or configuration [webui/scripts.h:34-45]().
-   **Safety Constraints**: The prompt includes specific warnings about disruptive Wi-Fi commands and hardware safety (e.g., reminding users about pull-ups or mode configuration requirements) [webui/scripts.h:113-142]().

### AI Translation Flow
"Natural Language to Command Entity Mapping"
```mermaid
graph LR
    subgraph "User Input"
        UI["'scan for i2c devices'"]
    end

    subgraph "Pirate Assistant Logic"
        JS["scripts.js: translatePrompt()"]
        CTX["scripts.h: GEMINI_TRANSLATOR_CONTEXT"]
    end

    subgraph "Firmware Execution"
        CMD["'mode I2C || scan'"]
        DISP["ActionDispatcher"]
    end

    UI --> JS
    CTX --> JS
    JS -- "POST https://generativelanguage.googleapis.com" --> GEMINI["Gemini API"]
    GEMINI -- "JSON {commands: [...]}" --> JS
    JS -- "Terminal Input" --> CMD
    CMD --> DISP
```
Sources: [webui/scripts.h:17-145](), [webui/scripts.h:350-420]()

## LittleFS File Management

The Web UI includes a graphical file explorer for the internal LittleFS partition. This allows users to manage configuration files, recorded IR/Sub-GHz signals, or script files without using the CLI.

### Key Features
-   **REST Integration**: Communicates with the firmware via `/api/files` (list), `/api/upload` (POST), and `/api/delete` (DELETE) [webui/scripts.h:710-850]().
-   **Drag & Drop**: Supports direct file uploads by dragging files onto the `div#file-panel` [webui/index.h:117-120]().
-   **Space Monitoring**: Displays remaining storage on the LittleFS partition [webui/index.h:138-140]().

| Function | Description | Source |
| :--- | :--- | :--- |
| `refreshFiles()` | Fetches file list and storage info from the ESP32. | [webui/scripts.h:721-750]() |
| `uploadFile(file)` | Streams a file via `XMLHttpRequest` to the firmware. | [webui/scripts.h:801-835]() |
| `deleteFile(name)` | Sends a DELETE request to remove a file from LittleFS. | [webui/scripts.h:770-790]() |

## Frontend Components

### Terminal Emulator
The terminal uses a `textarea` for output and a standard `input` for commands. It maintains a command history that is persisted in the browser's session, accessible via the "History" buttons at the bottom of the screen [webui/index.h:18-39]().

### Configuration & State
-   **API Key Storage**: The Gemini API key is stored in the browser's `localStorage` under the key `gemini_api_key` [webui/scripts.h:12]().
-   **Global State Access**: While the frontend is largely stateless regarding hardware, it relies on `GlobalState` on the backend to determine which terminal mode is active (Web vs Serial) [src/States/GlobalState.h:42-47]().

Sources: [src/States/GlobalState.h:42-47](), [webui/index.h:1-146](), [webui/scripts.h:1-1000]()

---

# Page: Data, Models & Transformers

# Data, Models & Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)

</details>



This section provides a high-level overview of the data layer within the ESP32 Bit Pirate firmware. The architecture separates raw user input from executable logic using a pipeline of models and transformers. This ensures that whether a command originates from the physical keyboard, a serial terminal, or a web interface, it is processed through a unified set of entities.

## Architecture Overview

The firmware utilizes a transformation pipeline to convert "Natural Language Space" (user strings) into "Code Entity Space" (objects and bytecodes). This pipeline is primarily managed by the `ActionDispatcher` and the `DependencyProvider`.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user input is transformed into actionable code entities.

**User Input Transformation Pipeline**
```mermaid
graph TD
    User["User Input String"] -- "TerminalCommandTransformer" --> TC["TerminalCommand (Model)"]
    User -- "InstructionTransformer" --> BC["ByteCode (Model)"]
    
    TC -- "dispatchCommand()" --> UC["UtilityController"]
    TC -- "handleCommand()" --> PC["Protocol Controllers (e.g., SpiController)"]
    
    BC -- "executeByteCode()" --> PS["Protocol Services (e.g., SpiService)"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        TC
        BC
        UC
        PC
        PS
    end
```
Sources: [src/Dispatchers/ActionDispatcher.cpp:47-81](), [src/Providers/DependencyProvider.h:182-191]()

## Core Data Models

The codebase relies on several key models to represent state and intent:

| Model | Description |
| :--- | :--- |
| `TerminalCommand` | Represents a parsed CLI command with a root (e.g., `mode`), subcommands, and a list of arguments. |
| `ByteCode` | A low-level instruction for protocol interaction (e.g., `Write`, `Read`, `Start`, `Stop`) with data and repeat counts. |
| `Instruction` | A wrapper for raw instruction tokens and their associated `ByteCode` translation. |
| `ModeEnum` | An enumeration defining all supported protocol modes (e.g., `UART`, `I2C`, `SPI`, `SUBGHZ`). |

For a deep dive into these structures, see **[Core Data Models (#8.1)]**.

Sources: [src/Enums/ModeEnum.h:7-34](), [src/Dispatchers/ActionDispatcher.h:5-11]()

## Transformer Utilities

Transformers are stateless utility classes responsible for converting data between different formats. They are registered in the `DependencyProvider` and injected into controllers.

**Code Entity Relationship: Transformers**
```mermaid
graph LR
    DP["DependencyProvider"] --> AT["ArgTransformer"]
    DP --> IT["InstructionTransformer"]
    DP --> PT["ProfileTransformer"]
    DP --> JT["JsonTransformer"]

    AT -- "parses" --> HEX["Hex/Dec Strings"]
    IT -- "converts" --> BC["ByteCode"]
    PT -- "serializes" --> NVS["NVS/LittleFS"]
```

Key transformers include:
*   **`ArgTransformer`**: Handles parsing of hex, decimal, and binary lists, as well as formatting hex dumps for terminal display [src/Transformers/ArgTransformer.h:13-58]().
*   **`InstructionTransformer`**: Converts bracket-notation syntax (e.g., `[ 0x55 r:4 ]`) into a vector of `ByteCode` objects.
*   **`JsonTransformer`**: Manages serialization for Web UI communication.

For implementation details, see **[Transformer Utilities (#8.2)]**.

Sources: [src/Providers/DependencyProvider.cpp:43-53](), [src/Transformers/ArgTransformer.cpp:4-36]()

## Static Data Tables

To minimize runtime memory overhead and increase lookup speed, the firmware uses several static data tables for device identification and protocol definitions.

*   **`AutoCompleteWords.h`**: Stores the dictionary for CLI tab-completion [src/Dispatchers/ActionDispatcher.cpp:2]().
*   **`FlashDatabase.h`**: Contains JEDEC ID lookups for SPI Flash chips [src/Controllers/SpiController.h:15]().
*   **`I2cKnownAddresses.h`**: A mapping of 7-bit addresses to common I2C device names.
*   **`InfraredProtocolDefinitions.h`**: Timing and encoding parameters for 80+ IR protocols.

For a complete list of tables, see **[Static Data Tables (#8.3)]**.

Sources: [src/Services/SpiService.h:10](), [src/Dispatchers/ActionDispatcher.cpp:57-59]()

## Child Pages

*   **[Core Data Models](#8.1)**: Detailed documentation of `TerminalCommand`, `ByteCode`, `PinoutConfig`, and `InfraredCommand`.
*   **[Transformer Utilities](#8.2)**: Technical breakdown of `ArgTransformer` parsing logic and `InstructionTransformer` syntax.
*   **[Static Data Tables](#8.3)**: Reference for JEDEC IDs, I2C address maps, and Nmap port lists.

---

# Page: Core Data Models

# Core Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Enums/TerminalModeEnum.h](src/Enums/TerminalModeEnum.h)
- [src/Enums/TerminalTypeEnum.h](src/Enums/TerminalTypeEnum.h)
- [src/Models/SubghzFileCommand.h](src/Models/SubghzFileCommand.h)
- [src/Transformers/InstructionTransformer.cpp](src/Transformers/InstructionTransformer.cpp)
- [src/Transformers/InstructionTransformer.h](src/Transformers/InstructionTransformer.h)
- [src/Transformers/PinoutTransformer.cpp](src/Transformers/PinoutTransformer.cpp)
- [src/Transformers/PinoutTransformer.h](src/Transformers/PinoutTransformer.h)
- [src/Transformers/SubGhzTransformer.cpp](src/Transformers/SubGhzTransformer.cpp)
- [src/Transformers/SubGhzTransformer.h](src/Transformers/SubGhzTransformer.h)

</details>



This page documents the fundamental data structures and models used within the ESP32 Bit Pirate firmware. These models facilitate the translation of user input into hardware actions, manage protocol-specific state, and provide a standardized way to pass information between the CLI engine and hardware services.

## Command & Instruction Models

The firmware utilizes a tiered command model to process user input. A raw string is first parsed into a `TerminalCommand`, and if that command contains hardware instructions (like SPI transactions), it is further decomposed into `Instruction` and `ByteCode` objects.

### TerminalCommand
The `TerminalCommand` represents a high-level CLI instruction. It is the output of the `TerminalCommandTransformer`.

*   **Implementation**: `TerminalCommand` (defined in `src/Models/TerminalCommand.h`)
*   **Structure**:
    *   `root`: The primary command (e.g., `spi`, `i2c`, `help`).
    *   `subcommand`: An optional secondary command (e.g., `flash` in `spi flash`).
    *   `args`: A vector of strings containing the parameters provided by the user.

### Instruction & ByteCode
When a user enters a command using bracket notation (e.g., `[ 0x55 r:4 ]`), the `InstructionTransformer` converts the string into a sequence of `ByteCode` objects.

| Model | Purpose | Key Fields |
| :--- | :--- | :--- |
| **Instruction** | Represents a single bracketed block. | `raw` (original string), `prefix` (e.g., `[`), `tokens` (individual parts like `0x55`). |
| **ByteCode** | An executable unit of a protocol transaction. | `command` (`ByteCodeEnum`), `data` (8-bit value), `bits` (length), `repeat` (count). |

### Data Flow: String to ByteCode
The following diagram illustrates how natural language input is transformed into code entities that the hardware controllers can execute.

**Command Transformation Pipeline**
```mermaid
graph TD
    User_Input["'spi [ 0xAA r:2 ]'"] -- "TerminalCommandTransformer" --> TCmd["TerminalCommand"]
    TCmd -- "root: 'spi'" --> SpiController["SpiController"]
    TCmd -- "args: '[ 0xAA r:2 ]'" --> InstTrans["InstructionTransformer::transform()"]
    
    InstTrans -- "Tokenizes" --> Inst["Instruction Object"]
    Inst -- "InstructionTransformer::transformByteCode()" --> BC["std::vector<ByteCode>"]
    
    subgraph "ByteCode Entities"
        BC1["ByteCode(Start)"]
        BC2["ByteCode(Write, 0xAA)"]
        BC3["ByteCode(Read, repeat=2)"]
        BC4["ByteCode(Stop)"]
    end
    
    BC --> BC1 & BC2 & BC3 & BC4
```
**Sources:** [src/Transformers/InstructionTransformer.h:12-32](), [src/Transformers/InstructionTransformer.cpp:3-95](), [src/Transformers/InstructionTransformer.cpp:97-146]()

---

## Hardware Configuration Models

### PinoutConfig
The `PinoutConfig` model is used to communicate the current GPIO mapping to the UI (Terminal or Screen). It is generated dynamically based on the active mode and the state stored in `GlobalState`.

*   **Implementation**: `PinoutConfig` (defined in `src/Models/PinoutConfig.h`)
*   **Generation**: The `PinoutTransformer` queries `GlobalState` to build a list of human-readable mapping strings (e.g., "MOSI GPIO 13").

**Pinout Mapping Logic**
```mermaid
graph LR
    GS["GlobalState (Singleton)"] -- "getUartTxPin()" --> PT["PinoutTransformer::build()"]
    GS -- "getUartBaudRate()" --> PT
    Mode["ModeEnum::UART"] --> PT
    PT -- "returns" --> PC["PinoutConfig"]
    
    subgraph "PinoutConfig Data"
        PC -- "Mode: 'UART'" --> UI["ITerminalView / IDeviceView"]
        PC -- "Mappings: ['TX GPIO 1', 'RX GPIO 2', 'BAUD 115200']" --> UI
    end
```
**Sources:** [src/Transformers/PinoutTransformer.h:9-13](), [src/Transformers/PinoutTransformer.cpp:4-172]()

---

## Protocol-Specific Models

### SubGhzFileCommand
This model represents a Sub-GHz signal, either captured from the air or parsed from a Flipper Zero compatible `.sub` file.

*   **Implementation**: `SubGhzFileCommand` [src/Models/SubghzFileCommand.h:8-25]()
*   **Key Fields**:
    *   `frequency_hz`: The carrier frequency (e.g., 433920000).
    *   `protocol`: Enum representing `RAW`, `BinRAW`, `RcSwitch`, etc. [src/Models/SubghzFileCommand.h:12]()
    *   `raw_timings`: A vector of signed integers representing pulse durations in microseconds (used for `RAW` protocol). [src/Models/SubghzFileCommand.h:19]()
    *   `bitstream_bytes`: A vector of bytes for decoded payloads (used for `BinRAW`). [src/Models/SubghzFileCommand.h:22]()

### InfraredCommand
Similar to Sub-GHz, `InfraredCommand` stores decoded IR data, including the protocol (NEC, Samsung, etc.), the address, and the command value.

---

## Enum Types

The system uses strongly typed enums to manage state and configuration across the codebase.

### Terminal & Connectivity Enums
These enums define how the user is connected to the Bit Pirate.

| Enum | Values | Purpose |
| :--- | :--- | :--- |
| `TerminalTypeEnum` | `SerialPort`, `WiFiAp`, `WiFiClient`, `Standalone`, `None` | Defines the physical/network link. |
| `TerminalMode` | `SerialPort`, `Web`, `None` | Defines the UI rendering style. |

**Sources:** [src/Enums/TerminalTypeEnum.h:4-10](), [src/Enums/TerminalModeEnum.h:4-8]()

### Protocol Enums
*   **`ModeEnum`**: Defines the active hardware mode (SPI, I2C, UART, etc.).
*   **`SubGhzProtocolEnum`**: Defines supported RF protocols (RAW, BinRAW, Princeton, etc.).
*   **`ByteCodeEnum`**: Defines valid operations within a protocol transaction:
    *   `Start` / `Stop`: Bus start/stop conditions.
    *   `Write` / `Read`: Data transfer.
    *   `BitHigh` / `BitLow`: Manual bit manipulation.

---

## Data Transformation Flow

The `SubGhzTransformer` is a critical component that bridges the gap between the filesystem (Flipper `.sub` files) and the internal `SubGhzFileCommand` model.

**Sub-GHz Transformation Process**
```mermaid
sequenceDiagram
    participant FS as LittleFS / SD
    participant ST as SubGhzTransformer
    participant SFC as SubGhzFileCommand
    participant CC as CC1101_Service

    FS->>ST: Raw File Content ("Filetype: Flipper SubGhz...")
    ST->>ST: isValidSubGhzFile()
    ST->>ST: parseKeyValueLine()
    ST->>SFC: transformFromFileFormat()
    Note over ST,SFC: Extracts Frequency, Preset, Protocol, and Timings
    SFC->>CC: transmit(raw_timings)
```
**Sources:** [src/Transformers/SubGhzTransformer.h:12-37](), [src/Transformers/SubGhzTransformer.cpp:7-37](), [src/Transformers/SubGhzTransformer.cpp:39-117]()

---

# Page: Transformer Utilities

# Transformer Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Data/UniversalRemoteCommands.h](src/Data/UniversalRemoteCommands.h)
- [src/Enums/InfraredProtocolEnum.h](src/Enums/InfraredProtocolEnum.h)
- [src/Models/InfraredCommand.h](src/Models/InfraredCommand.h)
- [src/Models/InfraredFileRemoteCommand.h](src/Models/InfraredFileRemoteCommand.h)
- [src/Services/InfraredService.cpp](src/Services/InfraredService.cpp)
- [src/Services/InfraredService.h](src/Services/InfraredService.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Shells/ProfileShell.cpp](src/Shells/ProfileShell.cpp)
- [src/Shells/ProfileShell.h](src/Shells/ProfileShell.h)
- [src/Shells/UniversalRemoteShell.cpp](src/Shells/UniversalRemoteShell.cpp)
- [src/Shells/UniversalRemoteShell.h](src/Shells/UniversalRemoteShell.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)
- [src/Transformers/AtTransformer.cpp](src/Transformers/AtTransformer.cpp)
- [src/Transformers/AtTransformer.h](src/Transformers/AtTransformer.h)
- [src/Transformers/InfraredRemoteTransformer.cpp](src/Transformers/InfraredRemoteTransformer.cpp)
- [src/Transformers/InfraredRemoteTransformer.h](src/Transformers/InfraredRemoteTransformer.h)
- [src/Transformers/JsonTransformer.cpp](src/Transformers/JsonTransformer.cpp)
- [src/Transformers/JsonTransformer.h](src/Transformers/JsonTransformer.h)
- [src/Transformers/ProfileTransformer.cpp](src/Transformers/ProfileTransformer.cpp)
- [src/Transformers/ProfileTransformer.h](src/Transformers/ProfileTransformer.h)
- [src/Vendors/MakeHex.cpp](src/Vendors/MakeHex.cpp)

</details>



Transformer utilities are specialized classes responsible for converting data between different formats, such as parsing user strings into numeric types, serializing system states into configuration files, or translating complex protocol-specific file formats (like `.ir` files) into internal data models.

## ArgTransformer

The `ArgTransformer` is the primary utility for parsing command-line arguments and formatting data for display in the terminal. It handles hexadecimal and decimal conversion, MAC address parsing, and complex string manipulation.

### Key Functions
- **Numeric Parsing**: Supports 8-bit to 64-bit integers with automatic base detection (0x prefix for hex) via `parseHexOrDec`, `parseHexOrDec16`, `parseHexOrDec32`, and `parseHexOrDec64` [src/Transformers/ArgTransformer.cpp:81-163]().
- **List Parsing**: Converts space-separated strings into vectors of bytes or words using `parseByteList`, `parseHexList`, and `parseHexList16` [src/Transformers/ArgTransformer.cpp:20-78]().
- **Hex Dump Formatting**: The `formatHexAscii` function generates standard side-by-side hex and ASCII representations of memory buffers, used extensively in SPI and I2C sniffing [src/Transformers/ArgTransformer.h:40]().
- **Pattern Matching**: `parsePattern` allows the system to search for specific sequences of text or hex bytes in data streams [src/Transformers/ArgTransformer.cpp:53-57]().

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how `ArgTransformer` bridges raw terminal input to typed C++ entities used by controllers like `SpiController`.

**Terminal Input Processing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        input["'flash write 0x1000 0xAA 0xBB'"]
    end

    subgraph "Code Entity Space (ArgTransformer)"
        split["splitArgs()"]
        p1["parseHexOrDec32('0x1000')"]
        p2["parseByteList('0xAA 0xBB')"]
    end

    subgraph "Target Service"
        addr["uint32_t address"]
        data["std::vector<uint8_t>"]
    end

    input --> split
    split --> p1
    split --> p2
    p1 --> addr
    p2 --> data
```
Sources: [src/Transformers/ArgTransformer.cpp:111-132](), [src/Transformers/ArgTransformer.cpp:20-36](), [src/Controllers/SpiController.cpp:112-114]()

## InfraredRemoteTransformer

This utility manages the serialization and deserialization of Flipper Zero compatible `.ir` files. It translates the text-based file format into `InfraredFileRemoteCommand` objects that the `InfraredService` can transmit.

### Implementation Details
- **Validation**: `isValidInfraredFile` checks for the "Filetype: IR" header [src/Transformers/InfraredRemoteTransformer.cpp:8-30]().
- **Parsing**: `transformFromFileFormat` iterates through the file, identifying keys like `name`, `type`, `protocol`, `address`, and `command` [src/Transformers/InfraredRemoteTransformer.cpp:32-109]().
- **Raw Support**: It handles `type: raw` by parsing decimal timings into `uint16_t` arrays used by the `IRremoteESP8266` backend [src/Transformers/InfraredRemoteTransformer.cpp:95-100]().
- **Endianness**: Infrared protocols often require Little-Endian hex representation in files; `toHexBytesLE` handles this conversion [src/Transformers/InfraredRemoteTransformer.cpp:210-216]().

Sources: [src/Transformers/InfraredRemoteTransformer.cpp:32-109](), [src/Services/InfraredService.cpp:131-150]()

## ProfileTransformer

`ProfileTransformer` is responsible for persisting the entire device configuration (pins, frequencies, protocol settings) to a human-readable text format stored in LittleFS.

### Functionality
- **Serialization**: `toProfileText()` queries `GlobalState` to build a `.ini` style string containing all bus assignments (SPI, I2C, UART, etc.) [src/Transformers/ProfileTransformer.cpp:3-106]().
- **Deserialization**: `fromProfileText()` parses the key-value pairs and updates `GlobalState` via setter methods [src/Transformers/ProfileTransformer.cpp:154-192]().

**Profile Mapping Example**
| Key | GlobalState Method |
| :--- | :--- |
| `spi.mosi` | `gs.setSpiMOSIPin(u8)` |
| `i2c.freq` | `gs.setI2cFrequency(u32)` |
| `uart.baud` | `gs.setUartBaudRate(u32)` |

Sources: [src/Transformers/ProfileTransformer.cpp:10-26](), [src/Transformers/ProfileTransformer.cpp:174-188]()

## InstructionTransformer & ByteCode

The `InstructionTransformer` (conceptually linked to protocol controllers) converts bracket-notation strings (e.g., `[ 0x9F r:3 ]`) into `ByteCode` objects.

### ByteCode Execution Pipeline
Controllers like `SpiController` receive a vector of `ByteCode` and pass them to the respective service for hardware execution.

**SPI ByteCode Execution**
```mermaid
graph LR
    subgraph "InstructionTransformer"
        raw["'[ 0x9F r:3 ]'"]
        bc1["ByteCode(Start)"]
        bc2["ByteCode(Write, 0x9F)"]
        bc3["ByteCode(Read, repeat:3)"]
        bc4["ByteCode(Stop)"]
    end

    subgraph "SpiService::executeByteCode"
        hw_start["digitalWrite(CS, LOW)"]
        hw_write["SPI.transfer(0x9F)"]
        hw_read["SPI.transfer(0x00) x3"]
        hw_stop["digitalWrite(CS, HIGH)"]
    end

    raw --> bc1 & bc2 & bc3 & bc4
    bc1 --> hw_start
    bc2 --> hw_write
    bc3 --> hw_read
    bc4 --> hw_stop
```
Sources: [src/Controllers/SpiController.cpp:41-47](), [src/Services/SpiService.cpp:177-231](), [src/Models/ByteCode.h:1-12]()

## JsonTransformer

The `JsonTransformer` provides lightweight JSON serialization for system status and command results, primarily used by the Web UI and WebSocket server to update the browser-based terminal and dashboard.

- **Status Reports**: Converts `GlobalState` and current pin levels into JSON objects.
- **Command Output**: Wraps terminal responses in JSON envelopes for the `HttpServer` REST API.

Sources: [src/Transformers/JsonTransformer.h:1-10](), [src/Transformers/JsonTransformer.cpp:1-20]()

---

# Page: Static Data Tables

# Static Data Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Data/AsciiHid.h](src/Data/AsciiHid.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Data/CellAtProfiles.h](src/Data/CellAtProfiles.h)
- [src/Data/FlashDatabase.h](src/Data/FlashDatabase.h)
- [src/Data/I2cKnownAdresses.h](src/Data/I2cKnownAdresses.h)
- [src/Data/InfraredProtocolDefinitions.h](src/Data/InfraredProtocolDefinitions.h)
- [src/Data/NmapUtils.h](src/Data/NmapUtils.h)
- [src/Data/PcmSoundTestComplete.h](src/Data/PcmSoundTestComplete.h)
- [src/Data/UartAtCommands.h](src/Data/UartAtCommands.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)
- [src/Shells/UartAtShell.cpp](src/Shells/UartAtShell.cpp)
- [src/Shells/UartAtShell.h](src/Shells/UartAtShell.h)

</details>



The ESP32 Bit Pirate relies on several static lookup tables to perform runtime device identification, command auto-completion, and protocol-specific automation. These tables are stored in Flash memory as `static const` or `constexpr` arrays to minimize RAM usage while providing extensive databases for hardware hacking tasks.

## Command Line & Help Tables

The CLI's user experience is powered by static arrays that define the available command vocabulary and the documentation displayed in the help system.

### Tab Completion (`AutoCompleteWords.h`)
The `autoCompleteWords` array contains a comprehensive list of all root commands, subcommands, and mode shortcuts used by the terminal's auto-completion engine [src/Data/AutoCompleteWords.h:1-82](). This table allows the terminal to suggest completions for general system commands, protocol-specific actions (e.g., `i2c recovery`, `uart bridge`), and mode transitions (e.g., `m spi`).

### Help Documentation (`HelpShell.cpp`)
The `HelpShell` class utilizes static string arrays to render command summaries for every supported mode. Each protocol mode has a dedicated function (e.g., `cmdUart`, `cmdI2c`) containing a local `static const char* const lines[]` array that maps commands to their descriptions [src/Shells/HelpShell.cpp:98-163]().

**Data Flow: CLI Help**
```mermaid
graph TD
    subgraph "HelpShell [src/Shells/HelpShell.cpp]"
        A["run(currentMode)"] --> B{"Mode Switch"}
        B -->|Uart| C["cmdUart()"]
        B -->|I2c| D["cmdI2c()"]
        C --> E["static const char* const lines[]"]
        E --> F["printLines()"]
    end
    F --> G["ITerminalView::println"]
```
Sources: [src/Data/AutoCompleteWords.h:1-82](), [src/Shells/HelpShell.cpp:11-78](), [src/Shells/HelpShell.cpp:141-163]().

---

## Device Identification Databases

These tables allow the firmware to identify specific chips and peripherals discovered during bus scans.

### I2C Device Identification (`I2cKnownAddresses.h`)
The `i2cKnownAddresses` array is a `constexpr` database of `I2cKnownAddress` structures [src/Data/I2cKnownAdresses.h:11-184](). Each entry maps a 7-bit I2C address to a component name (e.g., "BME280") and a functional type (e.g., "Pressure Sensor"). This table is used by the `I2C` mode's `identify` command to provide context to the user after a scan.

### SPI Flash JEDEC Database (`FlashDatabase.h`)
For SPI operations, the `flashDatabase` array stores `FlashChipInfo` structures [src/Data/FlashDatabase.h:14-70](). It maps the 3-byte JEDEC ID (Manufacturer, Memory Type, Capacity) to human-readable model names and total capacity in bytes.
*   **Key Function:** `findFlashInfo(m, t, c)` iterates through this table to return a pointer to the chip metadata [src/Data/FlashDatabase.h:74-81]().

**Entity Mapping: Chip Identification**
```mermaid
graph LR
    subgraph "Code Entity Space"
        I2C_T["i2cKnownAddresses [I2cKnownAdresses.h]"]
        SPI_T["flashDatabase [FlashDatabase.h]"]
        FIND_F["findFlashInfo() [FlashDatabase.h]"]
    end

    subgraph "Natural Language Space"
        SCAN["'i2c scan' / 'i2c identify'"]
        ID["'spi flash' JEDEC ID"]
    end

    SCAN --> I2C_T
    ID --> FIND_F
    FIND_F --> SPI_T
```
Sources: [src/Data/I2cKnownAdresses.h:5-9](), [src/Data/FlashDatabase.h:5-12](), [src/Data/FlashDatabase.h:74-81]().

---

## Protocol & Shell Configuration Tables

### UART AT Shell & Profiles
The UART AT Shell provides an interactive menu for communicating with cellular modems and ESP-AT modules. It is driven by two primary data structures:
1.  **`kAtModes`**: Defines the categories of AT commands (e.g., SIM & PIN, Network, GPS) [src/Data/UartAtCommands.h:84-104]().
2.  **`AtActionItem`**: A detailed structure defining the command string, whether it is destructive, and an array of `AtActionArg` for parameter validation (e.g., baud rates, phone numbers) [src/Data/UartAtCommands.h:54-63]().

Additionally, `CellAtProfiles.h` defines the `CellAtProfile` struct, which contains standard 3GPP AT command strings for operations like `getImei`, `getSignal`, and `smsSendFmt` [src/Data/CellAtProfiles.h:4-78]().

### Network Utility Tables (`NmapUtils.h`)
The `NmapService` uses predefined lists to optimize port scanning:
*   **`TOP_100_TCP_PORTS`**: A macro-defined array of common TCP ports (7, 21, 22, 80, 443, etc.) [src/Data/NmapUtils.h:4]().
*   **`TOP100_TCP_MAP`**: An array of `PortService` structs that associate these ports with service names like "ssh" or "http" for reporting [src/Data/NmapUtils.h:45-146]().

### UART Probe Commands
The `UartController` contains a static list of "probes" (`kProbes`) used by the `ping` command to elicit a response from an unknown device. This includes generic `AT`, GPS `PMTK` queries, and common CLI help commands [src/Controllers/UartController.h:128-144]().

**Data Relationship: AT Shell Implementation**
```mermaid
graph TD
    subgraph "UartAtShell [src/Shells/UartAtShell.cpp]"
        RUN["run()"] --> SEL_M["selectMode(kAtModes)"]
        SEL_M --> SEL_A["selectAction(kAtConfigActions...)"]
        SEL_A --> VALIDATE["validateAndFormat(AtActionArg)"]
        VALIDATE --> SEND["sendAt(command)"]
    end

    subgraph "Static Tables [src/Data/UartAtCommands.h]"
        MODES["kAtModes"]
        ACTIONS["kAtConfigActions / kAtInfoActions"]
        ARGS["kArgs_UartCommon / kArgs_Cmee"]
    end

    SEL_M -.-> MODES
    SEL_A -.-> ACTIONS
    VALIDATE -.-> ARGS
```
Sources: [src/Data/UartAtCommands.h:29-63](), [src/Data/UartAtCommands.h:183-191](), [src/Shells/UartAtShell.cpp:17-31](), [src/Shells/UartAtShell.cpp:169-222]().

---

## Summary Table of Static Data

| File | Primary Data Structure | Purpose |
| :--- | :--- | :--- |
| `AutoCompleteWords.h` | `autoCompleteWords[]` | Strings for terminal tab-completion [src/Data/AutoCompleteWords.h:1](). |
| `I2cKnownAddresses.h` | `i2cKnownAddresses[]` | Mapping I2C addresses to chip names [src/Data/I2cKnownAdresses.h:11](). |
| `FlashDatabase.h` | `flashDatabase[]` | SPI Flash JEDEC ID lookup table [src/Data/FlashDatabase.h:14](). |
| `NmapUtils.h` | `TOP100_TCP_MAP[]` | Port-to-service name mapping for network scans [src/Data/NmapUtils.h:45](). |
| `UartAtCommands.h` | `kAtModes[]`, `kAtConfigActions[]` | Menu definitions and arguments for AT shell [src/Data/UartAtCommands.h:84](). |
| `CellAtProfiles.h` | `GENERIC_CELL_PROFILE` | Standardized AT command strings for cellular [src/Data/CellAtProfiles.h:80](). |
| `InfraredProtocolDefinitions.h` | `irProtocols[]` | Timing and encoding for IR protocols. |

Sources: [src/Data/AutoCompleteWords.h:1-82](), [src/Data/I2cKnownAdresses.h:11-184](), [src/Data/FlashDatabase.h:14-70](), [src/Data/NmapUtils.h:45-146](), [src/Data/UartAtCommands.h:84-104](), [src/Data/CellAtProfiles.h:80-155]().

---

# Page: Build System & Partitions

# Build System & Partitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp](lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp)
- [partitions/app4M_spiffs_12M_16MB.csv](partitions/app4M_spiffs_12M_16MB.csv)
- [partitions/app4M_spiffs_4M_8MB.csv](partitions/app4M_spiffs_4M_8MB.csv)
- [platformio.ini](platformio.ini)
- [src/Controllers/SubGhzController.cpp](src/Controllers/SubGhzController.cpp)
- [src/Controllers/SubGhzController.h](src/Controllers/SubGhzController.h)
- [src/Interfaces/IDeviceView.h](src/Interfaces/IDeviceView.h)
- [src/Services/SubGhzService.cpp](src/Services/SubGhzService.cpp)
- [src/Services/SubGhzService.h](src/Services/SubGhzService.h)
- [src/Views/M5DeviceView.cpp](src/Views/M5DeviceView.cpp)
- [src/Views/M5DeviceView.h](src/Views/M5DeviceView.h)
- [src/Views/NoScreenDeviceView.cpp](src/Views/NoScreenDeviceView.cpp)
- [src/Views/NoScreenDeviceView.h](src/Views/NoScreenDeviceView.h)
- [src/Views/TdisplayDeviceView.cpp](src/Views/TdisplayDeviceView.cpp)
- [src/Views/TdisplayDeviceView.h](src/Views/TdisplayDeviceView.h)
- [src/Views/TembedDeviceView.cpp](src/Views/TembedDeviceView.cpp)
- [src/Views/TembedDeviceView.h](src/Views/TembedDeviceView.h)

</details>



The ESP32 Bit Pirate utilizes PlatformIO as its primary build system, leveraging a highly modular configuration to support a wide array of ESP32-S3 hardware targets. The build system manages environment-specific pin mappings, library dependencies, and specialized flash partition tables required for the firmware's multi-functional nature.

### Build Configuration Overview

The project is managed via `platformio.ini`, which defines global shared settings and specific environments for each supported device. The configuration handles complex requirements such as TinyUSB integration for HID/MSC emulation and specific driver overrides for wireless protocols.

Device-specific build flags are used to:
*   Identify the hardware target (e.g., `DEVICE_CARDPUTER`, `DEVICE_TEMBEDS3`).
*   Define default GPIO assignments for every supported protocol (UART, SPI, I2C, etc.).
*   Specify `PROTECTED_PINS` to prevent accidental interference with internal hardware like displays or keyboards [platformio.ini:62-62]().

#### System Build Relationship
The following diagram illustrates how the PlatformIO build system maps configuration entities to the physical hardware targets.

**Build System Entity Mapping**
```mermaid
graph TD
    subgraph "PlatformIO Configuration (platformio.ini)"
        [env] -- "Inherits" --> [env:cardputer]
        [env] -- "Inherits" --> [env:m5stack-sticks3]
        [env] -- "Inherits" --> [env:tembed-s3]
        
        B_FLAGS["build_flags"]
        LIB_DEPS["lib_deps"]
        PART["board_build.partitions"]
    end

    subgraph "Code Entity Space"
        B_FLAGS -- "Defines" --> MACROS["DEVICE_CARDPUTER, PROTECTED_PINS"]
        LIB_DEPS -- "Includes" --> LIBS["FastLED, ArduinoJson, OneWireNg"]
        PART -- "Selects" --> CSV["app4M_spiffs_4M_8MB.csv"]
    end

    subgraph "Hardware Target Space"
        MACROS -- "Configures" --> GPIO["GPIO Mappings"]
        LIBS -- "Enables" --> FEAT["Sub-GHz, WiFi Deauth, HID"]
        CSV -- "Allocates" --> FLASH["App, LittleFS, NVS"]
    end
```
**Sources:** [platformio.ini:15-60]()

---

### PlatformIO Environments & Build Flags

Each environment in `platformio.ini` encapsulates the specific constraints of a hardware target. This includes the selection of the underlying board framework and the injection of pin-definition macros that are consumed by `GlobalState` at runtime.

*   **Global Flags:** Standardizes USB behavior using `ARDUINO_USB_CDC_ON_BOOT` and enables TinyUSB features like `CONFIG_TINYUSB_HID_ENABLED` [platformio.ini:24-27]().
*   **Target Macros:** Environments like `[env:cardputer]` define specific pins for every protocol, such as `I2C_SCL_PIN` and `I2C_SDA_PIN` [platformio.ini:92-93]().
*   **Library Dependencies:** Manages target-specific libraries, such as `M5Cardputer` for the Cardputer target or `M5Unified` for the StickS3 [platformio.ini:53-53](), [platformio.ini:272-272]().

For a detailed breakdown of each target's macros and specific flags, see **[PlatformIO Environments & Build Flags](#9.1)**.

**Sources:** [platformio.ini:22-33](), [platformio.ini:50-153]()

---

### Flash Partitions & Storage

The firmware uses custom partition tables to maximize the utility of ESP32-S3 flash storage, particularly for the Web UI assets and captured protocol data.

*   **Partition Layouts:** Two primary tables are used: `app4M_spiffs_4M_8MB.csv` for 8 MB devices and `app4M_spiffs_12M_16MB.csv` for 16 MB devices [platformio.ini:16-16]().
*   **Storage Allocation:** These tables allocate 4 MB for the application factory image, while the remainder is dedicated to a LittleFS partition (labeled `spiffs` in the CSV for compatibility) and NVS (Non-Volatile Storage) for user settings.
*   **LittleFS:** Used to store the Web UI frontend, `.sub` files for Sub-GHz captures, and `.ir` files for Infrared remotes.

The following diagram bridges the partition definitions to the services that utilize them.

**Storage Entity Mapping**
```mermaid
graph LR
    subgraph "Partition Table (.csv)"
        NVS_P["nvs (20KB)"]
        APP_P["factory (4MB)"]
        FS_P["spiffs (4MB/12MB)"]
    end

    subgraph "Software Services"
        GlobalState["GlobalState (NVS)"]
        LittleFsService["LittleFsService"]
        SubGhzService["SubGhzService"]
    end

    subgraph "Data Content"
        NVS_P --> GlobalState -- "Persists" --> SETTINGS["WiFi, Pins, Aliases"]
        FS_P --> LittleFsService -- "Hosts" --> WEBUI["index.html, app.js"]
        FS_P --> SubGhzService -- "Saves" --> FILES[".sub, .ir, .cap"]
    end
```
**Sources:** [platformio.ini:16-16](), [src/Services/SubGhzService.h:12-12](), [src/Controllers/SubGhzController.h:20-20]()

For partition sizes and detailed storage service implementation, see **[Flash Partitions & Storage](#9.2)**.

**Sources:** [platformio.ini:16-16](), [partitions/app4M_spiffs_4M_8MB.csv](), [partitions/app4M_spiffs_12M_16MB.csv]()

---

# Page: PlatformIO Environments & Build Flags

# PlatformIO Environments & Build Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platformio.ini](platformio.ini)
- [src/Inputs/TdisplayInput.cpp](src/Inputs/TdisplayInput.cpp)
- [src/Inputs/TdisplayInput.h](src/Inputs/TdisplayInput.h)
- [src/Interfaces/IDeviceView.h](src/Interfaces/IDeviceView.h)
- [src/Vendors/CardWifiSetup.cpp](src/Vendors/CardWifiSetup.cpp)
- [src/Vendors/CardWifiSetup.h](src/Vendors/CardWifiSetup.h)
- [src/Vendors/StickWifiSetup.cpp](src/Vendors/StickWifiSetup.cpp)
- [src/Vendors/StickWifiSetup.h](src/Vendors/StickWifiSetup.h)
- [src/Vendors/TdisplayWifiSetup.cpp](src/Vendors/TdisplayWifiSetup.cpp)
- [src/Vendors/TdisplayWifiSetup.h](src/Vendors/TdisplayWifiSetup.h)
- [src/Views/M5DeviceView.cpp](src/Views/M5DeviceView.cpp)
- [src/Views/M5DeviceView.h](src/Views/M5DeviceView.h)
- [src/Views/NoScreenDeviceView.cpp](src/Views/NoScreenDeviceView.cpp)
- [src/Views/NoScreenDeviceView.h](src/Views/NoScreenDeviceView.h)
- [src/Views/TdisplayDeviceView.cpp](src/Views/TdisplayDeviceView.cpp)
- [src/Views/TdisplayDeviceView.h](src/Views/TdisplayDeviceView.h)
- [src/Views/TembedDeviceView.cpp](src/Views/TembedDeviceView.cpp)
- [src/Views/TembedDeviceView.h](src/Views/TembedDeviceView.h)

</details>



This page provides a technical breakdown of the `platformio.ini` configuration, detailing how compile-time macros and build flags drive the firmware's hardware abstraction layer and feature set.

## Global Configuration & Shared Flags

The `[env]` section defines the baseline configuration for all hardware targets. It specifies the partition scheme, framework, and critical low-level USB and protocol flags.

### Core Build Flags
*   **USB Stack:** Native USB is configured using `ARDUINO_USB_MODE=0` and `ARDUINO_USB_CDC_ON_BOOT=1` [platformio.ini:23-24](). TinyUSB is utilized to enable multi-port CDC (for concurrent Terminal and Adapter modes), HID, and MSC (Mass Storage Class) [platformio.ini:25-28]().
*   **WiFi Deauth:** The flag `-Wl,-zmuldefs` is included to allow overriding the `ieee80211_raw_frame_sanity_check`, which is a requirement for performing WiFi deauthentication attacks [platformio.ini:29]().
*   **Library Selection:** `INFRARED_IREMOTE_ESP8266` selects the specific IR backend, while `CONFIG_CRC16_ENABLED` enables CRC support required by the `OneWireNg` library for EEPROM operations [platformio.ini:30-31]().

### Shared Library Dependencies
The project relies on several key libraries across all environments:
*   **FastLED:** For addressable LED control [platformio.ini:34]().
*   **ArduinoJson:** For configuration and Web UI communication [platformio.ini:35]().
*   **OneWire/OneWireNg:** For iButton and DS2431 support [platformio.ini:36,43]().
*   **LibSSH-ESP32:** Powers the SSH client in Network mode [platformio.ini:39]().

**Sources:** [platformio.ini:15-45]()

---

## Hardware Target Environments

Each environment defines a `DEVICE_*` macro that the `DependencyProvider` and various `Views` use to instantiate the correct hardware drivers.

### Device Macro Mapping to Code Entities

The following diagram illustrates how PlatformIO environment macros trigger the instantiation of specific View and Input classes.

**Hardware Abstraction Mapping**
```mermaid
graph TD
    subgraph "PlatformIO Build Flags"
        MACRO_C["-DDEVICE_CARDPUTER"]
        MACRO_T["-DDEVICE_TEMBEDS3"]
        MACRO_D["-DDEVICE_TDISPLAYS3"]
        MACRO_S["-DDEVICE_STICKS3"]
    end

    subgraph "Code Entity Space (Views)"
        M5V["M5DeviceView"]
        TEV["TembedDeviceView"]
        TDV["TdisplayDeviceView"]
        NSV["NoScreenDeviceView"]
    end

    subgraph "Code Entity Space (Inputs)"
        CI["CardputerInput"]
        TI["TembedInput"]
        DI["TdisplayInput"]
    end

    MACRO_C --> M5V
    MACRO_C --> CI
    MACRO_S --> M5V
    MACRO_T --> TEV
    MACRO_T --> TI
    MACRO_D --> TDV
    MACRO_D --> DI
    
    DEFAULT["No Macro / DevKit"] --> NSV
```
**Sources:** [src/Views/M5DeviceView.cpp:1-3](), [src/Views/TembedDeviceView.cpp:1-3](), [src/Views/TdisplayDeviceView.cpp:1-3](), [src/Views/NoScreenDeviceView.h:7-38]()

### Target-Specific Definitions

| Environment | Board | Key Build Flags | Device Macro |
| :--- | :--- | :--- | :--- |
| `cardputer` | `m5stack-stamps3` | `PROTECTED_PINS`, `LED_PIN=21` | `DEVICE_CARDPUTER` |
| `cardputer-adv` | `m5stack-stamps3` | Enhanced JTAG scan pins, `DEVICE_CARDPUTERADV` | `DEVICE_CARDPUTER` |
| `m5stack-sticks3` | `esp32-s3-devkitc-1` | `BOARD_HAS_PSRAM`, `-mfix-esp32-psram-cache-issue` | `DEVICE_STICKS3` |
| `t-embed-s3` | `esp32-s3-devkitc-1` | `PIN_LCD_BL`, `PIN_POWER_ON` | `DEVICE_TEMBEDS3` |

**Sources:** [platformio.ini:50-281]()

---

## Pin Override Macros

The firmware uses compile-time pin definitions to ensure that protocol services (UART, SPI, I2C, etc.) initialize with the correct GPIOs for the specific hardware form factor. These are defined in `platformio.ini` and consumed by `GlobalState`.

### Pin Assignment Logic

```mermaid
graph LR
    subgraph "platformio.ini"
        P_UART["-DUART_RX_PIN=1"]
        P_I2C["-DI2C_SDA_PIN=2"]
        P_PROT["-DPROTECTED_PINS=..."]
    end

    subgraph "GlobalState.cpp"
        GS_INIT["GlobalState::init()"]
    end

    subgraph "Protocol Services"
        UART_S["UartService"]
        I2C_S["I2cService"]
    end

    P_UART --> GS_INIT
    P_I2C --> GS_INIT
    P_PROT --> GS_INIT
    GS_INIT -- "getUartRxPin()" --> UART_S
    GS_INIT -- "getI2cSdaPin()" --> I2C_S
```

### Protected Pins
The `PROTECTED_PINS` macro is critical for device stability. It contains a comma-separated string of GPIOs used by the internal hardware (LCD, Keyboard, Internal SPI). The `GlobalState` class checks this list before allowing any CLI command to modify a pin's state, preventing system crashes.
*   **Cardputer Example:** `8,9,11,19,20,22,23,24,25,27,28,29,30,31,32,33,34,35,36,37,38` [platformio.ini:62]().

**Sources:** [platformio.ini:62,171,284]()

---

## Library Dependencies per Target

Target environments often require specific driver libraries for their displays or input methods.

### Cardputer & StickS3
*   **M5Cardputer:** Provides keyboard and display drivers for the Cardputer [platformio.ini:53]().
*   **M5Unified:** Used for StickS3 to handle display and power management [platformio.ini:272]().
*   **IRremoteESP8266:** Specifically included for Cardputer to support its built-in IR transmitter/receiver [platformio.ini:54]().

### T-Embed & T-Display S3
*   **LovyanGFX:** Used as the primary display driver for Lilygo devices due to its high-performance SPI/Parallel DMA support [src/Views/TembedDeviceView.h:9](), [src/Views/TdisplayDeviceView.h:9]().
*   **Implementation:** Classes like `LGFX_Tembed` and `LGFX_Tdisplay` inherit from `lgfx::LGFX_Device` and configure the specific bus timings and pinouts for the ST7789 panels [src/Views/TembedDeviceView.h:36-91](), [src/Views/TdisplayDeviceView.h:18-73]().

**Sources:** [platformio.ini:52-55,271-273](), [src/Views/TembedDeviceView.h:1-91](), [src/Views/TdisplayDeviceView.h:1-73]()

---

# Page: Flash Partitions & Storage

# Flash Partitions & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp](lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp)
- [partitions/app4M_spiffs_12M_16MB.csv](partitions/app4M_spiffs_12M_16MB.csv)
- [partitions/app4M_spiffs_4M_8MB.csv](partitions/app4M_spiffs_4M_8MB.csv)
- [src/Config/BootModeConfigurator.cpp](src/Config/BootModeConfigurator.cpp)
- [src/Config/BootModeConfigurator.h](src/Config/BootModeConfigurator.h)
- [src/Controllers/SubGhzController.cpp](src/Controllers/SubGhzController.cpp)
- [src/Controllers/SubGhzController.h](src/Controllers/SubGhzController.h)
- [src/Services/LittleFsService.cpp](src/Services/LittleFsService.cpp)
- [src/Services/LittleFsService.h](src/Services/LittleFsService.h)
- [src/Services/NvsService.cpp](src/Services/NvsService.cpp)
- [src/Services/NvsService.h](src/Services/NvsService.h)
- [src/Services/SdService.cpp](src/Services/SdService.cpp)
- [src/Services/SdService.h](src/Services/SdService.h)
- [src/Services/SubGhzService.cpp](src/Services/SubGhzService.cpp)
- [src/Services/SubGhzService.h](src/Services/SubGhzService.h)

</details>



This page details the storage architecture of the ESP32 Bit Pirate, covering the physical flash layout, the LittleFS filesystem for web assets and user data, the SD card service for bulk storage, and the Non-Volatile Storage (NVS) system used for persistent configuration.

## Partition Table Layouts

The project utilizes custom partition tables to maximize the available space for the application binary and the internal filesystem. Two primary configurations are supported based on the hardware's flash capacity.

### 8MB Flash Layout (`app4M_spiffs_4M_8MB.csv`)
Used for devices like the M5Stack Cardputer or basic S3 DevKits.
*   **app0 (4MB):** Reserved for the firmware binary.
*   **spiffs (4MB):** Allocated for the LittleFS partition.

### 16MB Flash Layout (`app4M_spiffs_12M_16MB.csv`)
Used for high-capacity devices like the T-Embed S3.
*   **nvs:** `0x5000` bytes starting at `0x9000` [partitions/app4M_spiffs_12M_16MB.csv:2-2]().
*   **app0:** `0x420000` bytes (approx 4.1MB) [partitions/app4M_spiffs_12M_16MB.csv:4-4]().
*   **spiffs:** `0xBC0000` bytes (approx 11.7MB) for internal storage [partitions/app4M_spiffs_12M_16MB.csv:5-5]().
*   **coredump:** `0x10000` bytes at the end of the flash [partitions/app4M_spiffs_12M_16MB.csv:6-6]().

Sources: [partitions/app4M_spiffs_12M_16MB.csv:1-7]().

---

## LittleFS Storage Service

The `LittleFsService` class manages the internal flash filesystem. While the partition is labeled `spiffs` in the CSV for compatibility, the codebase implements **LittleFS** due to its superior power-loss resilience and performance.

### Key Capabilities
*   **Mounting:** Handled via `begin(formatIfFail, readOnly)` which initializes the `LittleFS` singleton [src/Services/LittleFsService.cpp:7-16]().
*   **Path Normalization:** The `normalizeUserPath` function ensures paths are absolute, prevents directory traversal (`..`), and collapses redundant slashes [src/Services/LittleFsService.cpp:25-41]().
*   **Recursive Operations:** Supports `mkdirRecursive` and `rmdirRecursive` for complex directory structures [src/Services/LittleFsService.cpp:189-206]().
*   **File I/O:** Provides wrappers for reading entire files into strings (`readAll`) or processing them in 4KB chunks (`readChunks`) to minimize RAM usage [src/Services/LittleFsService.cpp:114-154]().

### Data Flow: File Writing
The service ensures that parent directories exist before attempting to write a file.

```mermaid
sequenceDiagram
    participant C as Controller
    participant FS as LittleFsService
    participant L as LittleFS (Core)

    C->>FS: write("/logs/data.txt", "content")
    FS->>FS: normalizeUserPath()
    FS->>FS: ensureParentDirs("/logs")
    FS->>L: mkdir("/logs")
    FS->>L: open("/logs/data.txt", "w")
    FS->>L: write(data, CHUNK_SIZE)
    L-->>FS: success
    FS-->>C: return true
```
Sources: [src/Services/LittleFsService.cpp:167-187](), [src/Services/LittleFsService.h:12-66]().

---

## SD Card Service

The `SdService` provides an interface for external storage via the SPI bus. It is used primarily for large captures (Sub-GHz, Logic Analyzer) and storing expansion files.

### Implementation Details
*   **Initialization:** `configure()` sets up the SPI bus with pins provided by `GlobalState` and calls `SD.begin()` [src/Services/SdService.cpp:5-18]().
*   **Caching:** To improve UI responsiveness when browsing large directories, the service implements `listElementsCached()`, which stores the last 50 directory listings in a `std::map` [src/Services/SdService.cpp:215-232]().
*   **Binary Support:** Methods like `readBinaryFile` and `writeBinaryFile` handle `std::vector<uint8_t>` for non-textual data [src/Services/SdService.cpp:91-106]().

Sources: [src/Services/SdService.cpp:1-259](), [src/Services/SdService.h:1-50]().

---

## NVS Persistence & One-Shot Boot

The `NvsService` wraps the ESP32 `Preferences` library to store global settings and "One-Shot" configurations.

### Persistent Configuration
Settings such as Sub-GHz frequencies, UART pin mappings, and UI preferences are stored in the NVS namespace retrieved via `globalState.getNvsNamespace()` [src/Services/NvsService.cpp:9-9]().

### One-Shot Boot Mechanism
This is a critical architectural feature allowing the system to reboot into specialized "Adapter" modes (e.g., Flashrom, OpenOCD).

1.  **Selection:** A user selects a mode in the UI.
2.  **Persistence:** The `NvsService` saves the `OneShotBootMode` enum and specific pin configurations [src/Services/NvsService.cpp:42-49]().
3.  **Reboot:** The device restarts.
4.  **Interception:** During startup, `BootModeConfigurator::configure()` checks NVS. If a mode is found, it "consumes" the key (deletes it) and launches the adapter [src/Config/BootModeConfigurator.cpp:88-188]().

### Storage Entity Mapping

The following diagram maps the high-level storage concepts to the specific C++ entities and NVS keys used in the codebase.

```mermaid
graph TD
    subgraph "NVS Keys (Strings)"
        K1["'oneshot_boot'"]
        K2["'oneshot_fr_cs'"]
        K3["'la_count'"]
        K4["'uart_inv'"]
    end

    subgraph "Code Entities (C++)"
        NVS["NvsService"]
        BMC["BootModeConfigurator"]
        OSBM["enum OneShotBootMode"]
    end

    NVS -- "saveOneShotBootMode()" --> K1
    NVS -- "saveOneShotFlashromSerprogConfig()" --> K2
    BMC -- "consumeOneShotBootMode()" --> NVS
    K1 -- "returns" --> OSBM
    OSBM -- "determines" --> BMC
```

Sources: [src/Services/NvsService.h:9-18](), [src/Services/NvsService.cpp:47-67](), [src/Config/BootModeConfigurator.cpp:87-188]().

---

## Storage Subsystem Class Relations

This diagram illustrates how the various storage services interact with the hardware abstractions and the `GlobalState`.

```mermaid
classDiagram
    class GlobalState {
        <<Singleton>>
        +getNvsNamespace()
        +getSubGhzFrequency()
    }

    class NvsService {
        -Preferences preferences
        +saveInt(key, value)
        +saveOneShotBootMode(mode)
    }

    class LittleFsService {
        -bool _mounted
        +readAll(path, out)
        +write(path, data)
    }

    class SdService {
        -bool sdCardMounted
        -map cachedDirectoryElements
        +configure(clk, miso, mosi, cs)
        +listElementsCached(path)
    }

    NvsService --> GlobalState : "uses namespace"
    LittleFsService ..> GlobalState : "config via state"
    SdService ..> GlobalState : "gets SPI pins"
```

Sources: [src/Services/NvsService.h:20-71](), [src/Services/LittleFsService.h:12-66](), [src/Services/SdService.h:12-55]().

---

# Page: Glossary

# Glossary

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
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.cpp)
- [lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h](lib/EEPROM_SPI_WE/src/EEPROM_SPI_WE.h)
- [lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp](lib/SmartRC-CC1101-Driver-Lib/ELECHOUSE_CC1101_SRC_DRV.cpp)
- [partitions/app4M_spiffs_4M_8MB.csv](partitions/app4M_spiffs_4M_8MB.csv)
- [src/Controllers/BluetoothController.cpp](src/Controllers/BluetoothController.cpp)
- [src/Controllers/BluetoothController.h](src/Controllers/BluetoothController.h)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Controllers/I2cController.cpp](src/Controllers/I2cController.cpp)
- [src/Controllers/I2cController.h](src/Controllers/I2cController.h)
- [src/Controllers/SpiController.cpp](src/Controllers/SpiController.cpp)
- [src/Controllers/SpiController.h](src/Controllers/SpiController.h)
- [src/Controllers/SubGhzController.cpp](src/Controllers/SubGhzController.cpp)
- [src/Controllers/SubGhzController.h](src/Controllers/SubGhzController.h)
- [src/Controllers/UartController.cpp](src/Controllers/UartController.cpp)
- [src/Controllers/UartController.h](src/Controllers/UartController.h)
- [src/Controllers/UsbS3Controller.cpp](src/Controllers/UsbS3Controller.cpp)
- [src/Controllers/UsbS3Controller.h](src/Controllers/UsbS3Controller.h)
- [src/Controllers/UtilityController.cpp](src/Controllers/UtilityController.cpp)
- [src/Controllers/UtilityController.h](src/Controllers/UtilityController.h)
- [src/Data/AutoCompleteWords.h](src/Data/AutoCompleteWords.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Services/BluetoothService.cpp](src/Services/BluetoothService.cpp)
- [src/Services/BluetoothService.h](src/Services/BluetoothService.h)
- [src/Services/I2cService.cpp](src/Services/I2cService.cpp)
- [src/Services/I2cService.h](src/Services/I2cService.h)
- [src/Services/SpiService.cpp](src/Services/SpiService.cpp)
- [src/Services/SpiService.h](src/Services/SpiService.h)
- [src/Services/SubGhzService.cpp](src/Services/SubGhzService.cpp)
- [src/Services/SubGhzService.h](src/Services/SubGhzService.h)
- [src/Services/UartService.cpp](src/Services/UartService.cpp)
- [src/Services/UartService.h](src/Services/UartService.h)
- [src/Services/UsbS3Service.cpp](src/Services/UsbS3Service.cpp)
- [src/Services/UsbS3Service.h](src/Services/UsbS3Service.h)
- [src/Shells/HelpShell.cpp](src/Shells/HelpShell.cpp)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/Shells/MouseShell.cpp](src/Shells/MouseShell.cpp)
- [src/Shells/MouseShell.h](src/Shells/MouseShell.h)
- [src/States/GlobalState.h](src/States/GlobalState.h)
- [src/Transformers/ArgTransformer.cpp](src/Transformers/ArgTransformer.cpp)
- [src/Transformers/ArgTransformer.h](src/Transformers/ArgTransformer.h)
- [src/Transformers/TerminalCommandTransformer.cpp](src/Transformers/TerminalCommandTransformer.cpp)
- [src/Transformers/TerminalCommandTransformer.h](src/Transformers/TerminalCommandTransformer.h)
- [src/Vendors/i2c_sniffer.cpp](src/Vendors/i2c_sniffer.cpp)
- [src/Vendors/i2c_sniffer.h](src/Vendors/i2c_sniffer.h)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



This glossary defines technical terms, abbreviations, and architectural concepts specific to the **ESP32 Bit Pirate** codebase. It serves as a reference for onboarding engineers to understand how system components relate to specific code entities.

## Core Architectural Concepts

### Dependency Injection (DI)
The system uses a manual dependency injection pattern centered around the `DependencyProvider`. This class acts as a singleton registry that instantiates and holds all services, controllers, shells, and managers.

*   **Implementation**: `DependencyProvider` [src/Providers/DependencyProvider.h:106-107]().
*   **Wiring**: Components are instantiated in the constructor [src/Providers/DependencyProvider.cpp:3-114]() and accessed via getter methods [src/Providers/DependencyProvider.h:114-200]().

### Action Dispatcher
The `ActionDispatcher` is the central engine of the firmware's runtime loop. It bridges user input (from serial or web) to the appropriate protocol controllers.

*   **Main Loop**: The `run()` method continuously polls for user actions and dispatches them [src/Dispatchers/ActionDispatcher.cpp:32-42]().
*   **Expansion**: It handles alias expansion [src/Dispatchers/ActionDispatcher.cpp:51](), bytecode instruction detection [src/Dispatchers/ActionDispatcher.cpp:54](), and command pipelining [src/Dispatchers/ActionDispatcher.cpp:73]().

### Global State
A singleton class (`GlobalState`) that maintains the persistent and volatile configuration of the device, including pin assignments for every protocol, baud rates, and the currently active mode.

*   **Definition**: `GlobalState` [src/States/GlobalState.h:11]().
*   **Access**: Accessed via `GlobalState::getInstance()` [src/States/GlobalState.h:186-189]().

---

## Data & Command Processing Terms

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **TerminalCommand** | A structured object representing a parsed CLI command, containing a root (e.g., `write`), a subcommand (e.g., `0x50`), and raw arguments. | `TerminalCommand` [src/Transformers/TerminalCommandTransformer.h]() |
| **ByteCode** | A low-level instruction format inspired by the Bus Pirate, used for scripting raw protocol interactions (e.g., `[0xAA r:8]`). | `ByteCode` [src/Transformers/InstructionTransformer.h]() |
| **Alias** | A user-defined shortcut that expands a short string into a complex command pipeline. | `AliasManager` [src/Managers/AliasManager.h]() |
| **Pipeline** | The execution of multiple commands in sequence using the `||` delimiter. | `ActionDispatcher::dispatchPipelineCommands` [src/Dispatchers/ActionDispatcher.cpp:211]() |

### Command Flow Diagram
The following diagram illustrates how a string entered by a user is transformed into executable code.

**User Input to Execution Pipeline**
```mermaid
graph TD
    User["User Input String"] --> AD_RA["ActionDispatcher::getUserAction()"]
    AD_RA --> AM_EX["AliasManager::expand()"]
    AM_EX --> IT_IS["InstructionTransformer::isInstructionCommand()"]
    
    IT_IS -- "Yes (e.g. '[0x55]') " --> IT_TR["InstructionTransformer::transform()"]
    IT_TR --> AD_DI["ActionDispatcher::dispatchInstructions()"]
    
    IT_IS -- "No" --> TCT_IS["TerminalCommandTransformer::isRepeatCommand()"]
    TCT_IS -- "Yes" --> AD_DR["ActionDispatcher::dispatchRepeatCommands()"]
    
    TCT_IS -- "No" --> TCT_TR["TerminalCommandTransformer::transform()"]
    TCT_TR --> AD_DC["ActionDispatcher::dispatchCommand()"]
    
    AD_DC --> UC_HC["UtilityController::handleCommand()"]
    AD_DC --> PC_HC["ProtocolController::handleCommand()"]
```
**Sources:** [src/Dispatchers/ActionDispatcher.cpp:47-81](), [src/Providers/DependencyProvider.cpp:44-53]()

---

## Protocol & Service Terms

### Shells
In this codebase, a "Shell" is a sub-interactive mode within a controller. For example, `UartAtShell` provides a dedicated environment for interacting with AT commands, while `SpiFlashShell` provides specific commands for SPI flash chips.

*   **Examples**: `UartAtShell` [src/Shells/UartAtShell.h](), `I2cEepromShell` [src/Shells/I2cEepromShell.h]().

### Services
Services are the hardware abstraction layer (HAL) wrappers. They contain the logic for bit-banging or using ESP32 peripherals (RMT, MCPWM, SPI, I2C) to communicate with external hardware.

*   **Example (Sub-GHz)**: `SubGhzService` manages the CC1101 radio via SPI [src/Services/SubGhzService.cpp:6-60]().

### Controllers
Controllers handle the CLI logic for a specific mode. They receive `TerminalCommand` objects and decide which `Service` methods to call or which `Shell` to launch.

*   **Example (UART)**: `UartController::handleCommand` [src/Controllers/UartController.cpp:39-61]().

### System Component Relationship
This diagram shows how the `DependencyProvider` wires the high-level Controllers to the low-level Services.

**Architectural Layering**
```mermaid
graph RL
    subgraph "Interface Layer"
        TV["ITerminalView (Serial/Web)"]
        DV["IDeviceView (Screen/OLED)"]
    end

    subgraph "Controller Layer"
        UC["UtilityController"]
        PC["UartController"]
        IC["I2cController"]
        SC["SubGhzController"]
    end

    subgraph "Service Layer (HAL)"
        PS["PinService"]
        US["UartService"]
        IS["I2cService"]
        SS["SubGhzService"]
    end

    UC --> PS
    PC --> US
    IC --> IS
    SC --> SS
    
    PC -.-> TV
    PC -.-> DV
```
**Sources:** [src/Providers/DependencyProvider.cpp:92-114](), [src/Controllers/UartController.h:21-32](), [src/Controllers/UtilityController.h:22-35]()

---

## Hardware & Protocol Specifics

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HiZ** | High Impedance mode. The default safe state where all pins are inputs. | `ModeEnum::HIZ` [src/Enums/ModeEnum.h]() |
| **Sniffer** | A passive monitoring mode. For I2C, this uses a specialized ISR-based sniffer. | `i2c_sniffer_begin` [src/Vendors/i2c_sniffer.cpp:98]() |
| **RMT** | Remote Control peripheral of the ESP32, used for Sub-GHz and Infrared timing. | `SubGhzService::startRawSniffer` [src/Services/SubGhzService.cpp:150]() |
| **NVS** | Non-Volatile Storage. Used to persist WiFi settings and pin configurations. | `NvsService` [src/Services/NvsService.h]() |
| **LittleFS** | The on-flash file system used to store `.sub`, `.ir`, and web UI files. | `LittleFsService` [src/Services/LittleFsService.h]() |
| **GDO0** | A General Digital Output pin on the CC1101 radio used for data interrupts. | `GlobalState::getSubGhzGdoPin` [src/States/GlobalState.h:139]() |

---

## UI & Terminal Terms

### TerminalView vs. DeviceView
*   **ITerminalView**: Abstraction for the command-line interface (Serial or WebSocket). Used for `print` and `println` [src/Interfaces/ITerminalView.h]().
*   **IDeviceView**: Abstraction for the physical hardware display (e.g., M5 Cardputer screen). Used for rendering pinouts and logic traces [src/Interfaces/IDeviceView.h]().

### Echo Filter
A mechanism in the Web UI to prevent the terminal from displaying the same characters twice (once when typed and once when echoed by the ESP32).
*   **Implementation**: `ECHO_FILTER_WINDOW_MS` in `scripts_js` [webui/scripts.h:15]().

### Pirate Assistant
The AI integration using the Gemini API to translate natural language into Bit Pirate commands.
*   **Context**: Defined in the `GEMINI_TRANSLATOR_CONTEXT` [webui/scripts.h:17-52]().

**Sources:**
- [src/Providers/DependencyProvider.cpp:3-114]()
- [src/Dispatchers/ActionDispatcher.cpp:32-81]()
- [src/States/GlobalState.h:11-189]()
- [src/Controllers/UartController.cpp:39-61]()
- [src/Services/SubGhzService.cpp:6-150]()
- [webui/scripts.h:1-52]()
- [src/Shells/HelpShell.cpp:98-121]()