<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/banner.png](assets/banner.png)
- [docs/tool-setup/README.md](docs/tool-setup/README.md)
- [main/mimi_secrets.h.example](main/mimi_secrets.h.example)

</details>



This page guides you through the initial setup and first interaction with MimiClaw. You will install prerequisites, configure the system, build and flash firmware to an ESP32-S3 board, and verify successful operation.

For detailed configuration options, see [Build-time Configuration](#2.1). For ESP-IDF environment setup and build troubleshooting, see [Building and Flashing](#2.2). For WiFi onboarding, see [First Run and WiFi Setup](#2.3). For interactive CLI usage, see [Runtime Configuration via CLI](#2.4).

---

## Overview

MimiClaw runs on an ESP32-S3 microcontroller with no operating system—just bare-metal C code compiled with ESP-IDF. The setup process involves:

1.  **Hardware preparation** — Obtain an ESP32-S3 board with 16MB flash and 8MB PSRAM [README.md:40-41]().
2.  **Toolchain installation** — Install ESP-IDF v5.5+ and build tools [README.md:48-49]().
3.  **Build-time configuration** — Create `mimi_secrets.h` with credentials [main/mimi_secrets.h.example:1-38]().
4.  **Firmware build** — Compile the project with `idf.py build` [README.md:142]().
5.  **Firmware flash** — Upload to the device via USB using `idf.py flash` [README.md:150]().
6.  **First run verification** — Connect to serial console and verify operation [README.md:150]().
7.  **Runtime configuration** — Use Serial CLI to override build-time settings [README.md:118]().

MimiClaw uses a **two-tier configuration system**: build-time secrets in `mimi_secrets.h` provide defaults, while runtime values stored in NVS flash (via Serial CLI) take priority [README.md:118]().

**Getting Started Workflow**

```mermaid
graph TD
    START["Developer Machine"]
    
    HW["ESP32-S3 Board<br/>16MB Flash<br/>8MB PSRAM"]
    IDF["ESP-IDF v5.5+<br/>Python 3.10+<br/>CMake + Ninja"]
    REPO["mimiclaw Repository<br/>git clone"]
    
    SECRETS["main/mimi_secrets.h<br/>MIMI_SECRET_WIFI_SSID<br/>MIMI_SECRET_TG_TOKEN<br/>MIMI_SECRET_API_KEY"]
    BUILD["idf.py build<br/>CMakeLists.txt<br/>Component compilation"]
    FLASH["idf.py flash<br/>Upload to USB port<br/>NOT COM port"]
    
    BOOT["Device Powers On<br/>app_main() in main/mimi.c"]
    NVS_INIT["nvs_flash_init()<br/>init_nvs()<br/>Load runtime overrides"]
    SPIFFS_INIT["spiffs_init()<br/>Mount /spiffs<br/>SOUL.md, USER.md, MEMORY.md"]
    MODULE_INIT["Sequential Module Init<br/>14 modules in order<br/>message_bus → agent_loop"]
    WIFI_INIT["wifi_manager_init()<br/>wifi_manager_start()<br/>Captive portal if no credentials"]
    AGENT["agent_loop_start()<br/>Core 1, Priority 6<br/>Ready for messages"]
    CLI["serial_cli_init()<br/>Core 0, Priority 3<br/>REPL ready"]
    
    START --> HW
    START --> IDF
    START --> REPO
    
    REPO --> SECRETS
    SECRETS --> BUILD
    IDF --> BUILD
    BUILD --> FLASH
    HW --> FLASH
    
    FLASH --> BOOT
    BOOT --> NVS_INIT
    NVS_INIT --> SPIFFS_INIT
    SPIFFS_INIT --> MODULE_INIT
    MODULE_INIT --> WIFI_INIT
    MODULE_INIT --> AGENT
    MODULE_INIT --> CLI
```

**Sources:** [README.md:36-161](), [README.md:118](), [main/mimi_secrets.h.example:1-38]()

---

## Hardware Requirements

MimiClaw requires an ESP32-S3 development board meeting these specifications:

| Component | Requirement | Verification |
|-----------|-------------|--------------|
| **MCU** | ESP32-S3 (dual-core Xtensa) | Check board specifications |
| **Flash** | 16 MB minimum | Required for SPIFFS filesystem |
| **PSRAM** | 8 MB minimum | Required for LLM response buffers |
| **USB Ports** | USB (JTAG) + UART (COM) | Most dev boards have both |
| **Power** | USB Type-C, ~0.5W | Standard USB power sufficient |

**Recommended boards:**
- Xiaozhi AI Board (~$10) [README.md:40]()
- ESP32-S3-DevKitC-1 (16MB/8MB variant)
- Any ESP32-S3 board with 16MB flash and 8MB PSRAM [README.md:40]()

**Important:** Boards often have two USB ports. Use the one labeled **USB** (native JTAG) for flashing and native serial monitoring, not **COM** (UART bridge) [README.md:153-161]().

```mermaid
graph LR
    subgraph "ESP32-S3 Board Physical Ports"
        USB_PORT["USB Port<br/>Native Serial/JTAG<br/>/dev/ttyACM0 Linux<br/>/dev/cu.usbmodem* macOS"]
        COM_PORT["COM Port<br/>UART Bridge CP2102<br/>/dev/ttyUSB0 Linux<br/>/dev/cu.usbserial* macOS"]
    end
    
    subgraph "Developer Machine Operations"
        FLASH_CMD["idf.py flash<br/>Firmware Upload"]
        MONITOR_CMD["idf.py monitor<br/>Serial Console"]
        CLI_REPL["Serial CLI<br/>Interactive Commands"]
    end
    
    FLASH_CMD --> USB_PORT
    MONITOR_CMD -.-> USB_PORT
    MONITOR_CMD --> COM_PORT
    CLI_REPL --> COM_PORT
```

**Sources:** [README.md:38-41](), [README.md:153-161](), [README.md:196-234]()

---

## Step 1: Build-time Configuration

MimiClaw uses `main/mimi_secrets.h` to store sensitive credentials like WiFi passwords and API keys. This file is excluded from git for security [.gitignore:18]().

1.  Copy the example: `cp main/mimi_secrets.h.example main/mimi_secrets.h` [README.md:121]().
2.  Fill in your `MIMI_SECRET_WIFI_SSID`, `MIMI_SECRET_TG_TOKEN`, and `MIMI_SECRET_API_KEY` [main/mimi_secrets.h.example:14-25]().

For a full list of available secrets and build-time options, see [Build-time Configuration](#2.1).

**Sources:** [README.md:121-136](), [main/mimi_secrets.h.example:1-38](), [.gitignore:18]()

---

## Step 2: Building and Flashing

MimiClaw is built using the standard ESP-IDF toolchain.

1.  Set the target: `idf.py set-target esp32s3` [README.md:54]().
2.  Perform a clean build: `idf.py fullclean && idf.py build` [README.md:142]().
3.  Flash the device: `idf.py -p PORT flash monitor` [README.md:150]().

For detailed environment setup (Ubuntu/macOS) and flashing instructions, see [Building and Flashing](#2.2).

**Sources:** [README.md:48-55](), [README.md:142-151]()

---

## Step 3: First Run and WiFi Setup

Upon first boot, MimiClaw attempts to connect to the WiFi network specified in your secrets. If connection fails or no credentials are provided, it can enter a captive portal mode for onboarding.

-   **Captive Portal:** Connect to the `MimiClaw-XXXX` AP to configure WiFi via a web browser [docs/tool-setup/README.md:7]().
-   **Verification:** Look for "WiFi connected" and service initialization logs in the serial monitor [README.md:150]().

For the complete first-boot experience and captive portal details, see [First Run and WiFi Setup](#2.3).

**Sources:** [docs/tool-setup/README.md:7](), [README.md:150]()

---

## Step 4: Runtime Configuration via CLI

MimiClaw provides a powerful Serial CLI accessible via the USB/UART port. This allows you to modify settings without recompiling the firmware.

-   **Commands:** Use `wifi_set`, `set_tg_token`, `set_api_key`, and `set_model_provider` to update configuration [README.md:169-173]().
-   **Persistence:** All CLI changes are saved to NVS flash and persist across reboots [README.md:118]().

For a full command reference and NVS management details, see [Runtime Configuration via CLI](#2.4).

**Sources:** [README.md:162-180](), [README.md:118]()

---

## Summary

**System Configuration Hierarchy**

```mermaid
graph TB
    subgraph "Configuration Priority (Highest to Lowest)"
        NVS["Priority 1: Runtime NVS Storage<br/>Set via Serial CLI<br/>Stored in flash partitions"]
        SECRETS["Priority 2: Build-Time Secrets<br/>main/mimi_secrets.h<br/>MIMI_SECRET_* defines"]
        DEFAULTS["Priority 3: Compile-Time Defaults<br/>Project Configuration<br/>MIMI_* defines"]
    end
    
    NVS -->|"Overrides"| SECRETS
    SECRETS -->|"Overrides"| DEFAULTS
```

**Sources:** [README.md:118](), [docs/tool-setup/README.md:19-22]()

---

