<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 9 Build System & Partitions · fetched 2026-11-16 -->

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

