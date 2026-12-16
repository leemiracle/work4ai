# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main/main.c](main/main.c)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Willow project, describing its architecture, core components, and system interactions. Willow is an ESP32-based smart assistant device that processes voice commands, provides audio feedback, and integrates with external automation systems.

For detailed information about setting up the development environment and building the project, see [Getting Started](#2). For in-depth coverage of specific subsystems, refer to [Core Architecture](#3), [Audio System](#4), [User Interface](#5), and [Network and Communication](#6).

## What is Willow

Willow is an embedded smart assistant device built on the ESP32 platform that provides voice-activated control and audio feedback capabilities. The device combines local wake word detection, speech recognition (both local and cloud-based), a graphical user interface, and network connectivity to interact with home automation systems and external services.

The system is designed around a modular architecture where the main application orchestrator in `app_main()` initializes and coordinates various subsystems including audio processing, display management, network communication, and peripheral control.

Sources: [main/main.c:71-218](), [README.md:1-12]()

## System Architecture

The following diagram illustrates Willow's high-level architecture using actual code entities and function names from the implementation:

```mermaid
graph TB
    subgraph "Application Entry Point"
        app_main["app_main()"]
        willow_state["enum willow_state"]
    end
    
    subgraph "Core Initialization Functions"
        init_logging["init_logging()"]
        init_system["init_system()"] 
        init_spiffs_user["init_spiffs_user()"]
        config_parse["config_parse()"]
        init_display["init_display()"]
        init_lvgl_display["init_lvgl_display()"]
        init_ui["init_ui()"]
    end
    
    subgraph "Network and Storage"
        nvs_flash_init["nvs_flash_init()"]
        init_wifi["init_wifi()"]
        init_ethernet["init_ethernet()"]
        init_was["init_was()"]
        was_url["was_url[2048]"]
    end
    
    subgraph "Audio and Input"
        init_audio["init_audio()"]
        init_buttons["init_buttons()"]
        init_input_key_service["init_input_key_service()"]
        init_lvgl_touch["init_lvgl_touch()"]
    end
    
    subgraph "Hardware Peripherals"
        hdl_pset["esp_periph_set_handle_t hdl_pset"]
        init_display_timer["init_display_timer()"]
        I2S_PORT["I2S_NUM_0"]
    end
    
    app_main --> init_logging
    app_main --> init_system
    app_main --> init_spiffs_user
    app_main --> config_parse
    app_main --> init_display
    app_main --> init_lvgl_display
    app_main --> init_ui
    
    app_main --> nvs_flash_init
    app_main --> init_wifi
    app_main --> init_ethernet
    app_main --> init_was
    
    app_main --> init_audio
    app_main --> init_buttons
    app_main --> init_input_key_service
    app_main --> init_lvgl_touch
    app_main --> init_display_timer
    
    willow_state --> app_main
    hdl_pset --> init_spiffs_user
    was_url --> init_was
    I2S_PORT --> init_audio
```

Sources: [main/main.c:71-218]()

## Application Lifecycle

The application follows a structured initialization sequence managed by the `app_main()` function. The following diagram shows the actual initialization flow with state transitions:

```mermaid
sequenceDiagram
    participant main as "app_main()"
    participant system as "System Components"
    participant storage as "Storage Systems"
    participant network as "Network Layer"
    participant audio as "Audio System"
    participant ui as "User Interface"
    
    main->>main: "state = STATE_INIT"
    main->>system: "init_logging()"
    main->>system: "init_system()"
    
    main->>storage: "init_spiffs_user()"
    main->>storage: "config_parse()"
    main->>storage: "nvs_flash_init()"
    
    main->>ui: "init_display()"
    main->>ui: "init_lvgl_display()"
    main->>ui: "init_ui()"
    
    main->>network: "esp_netif_init()"
    alt "CONFIG_WILLOW_ETHERNET"
        main->>network: "init_ethernet()"
    else "WiFi Mode"
        main->>network: "init_wifi(psk, ssid)"
    end
    
    main->>main: "state = STATE_NVS_OK"
    main->>network: "init_was()"
    
    main->>audio: "init_audio()"
    main->>ui: "init_buttons()"
    main->>ui: "init_input_key_service()"
    main->>ui: "init_lvgl_touch()"
    main->>system: "init_display_timer()"
    
    main->>main: "esp_ota_mark_app_valid_cancel_rollback()"
    main->>main: "Main Loop: vTaskDelay(5000ms)"
```

Sources: [main/main.c:71-218]()

## Core Components

Willow consists of several major subsystems, each implemented as separate modules with dedicated header files and initialization functions:

| Component | Header File | Init Function | Purpose |
|-----------|-------------|---------------|---------|
| Audio System | `audio.h` | `init_audio()` | Speech recognition, wake word detection, audio playback |
| Display System | `display.h` | `init_display()` | LCD panel control, backlight management |
| User Interface | `ui.h`, `slvgl.h` | `init_ui()`, `init_lvgl_display()` | LVGL-based GUI, touch input |
| Network Layer | `network.h` | `init_wifi()`/`init_ethernet()` | WiFi/Ethernet connectivity |
| WAS Integration | `was.h` | `init_was()` | Willow Application Server WebSocket client |
| Configuration | `config.h` | `config_parse()` | Runtime configuration management |
| System Control | `system.h` | `init_system()` | Hardware detection, system services |
| Input Handling | `input.h` | `init_buttons()`, `init_input_key_service()` | Button and touch input processing |

Sources: [main/main.c:11-26]()

## State Management

The application uses a global state variable `enum willow_state state` to track system initialization and operational status. Key states include:

- `STATE_INIT`: Initial startup state
- `STATE_NVS_OK`: NVS partition successfully read, network configuration available

The state machine ensures proper initialization ordering and error handling throughout the system lifecycle.

Sources: [main/main.c:42](), [main/main.c:73](), [main/main.c:147](), [main/main.c:161]()

## Storage and Configuration

Willow uses multiple storage mechanisms for different types of data:

```mermaid
graph LR
    subgraph "Storage Systems"
        SPIFFS["SPIFFS User Partition<br/>/spiffs/user"]
        NVS_WIFI["NVS WIFI Namespace<br/>SSID, PSK"]
        NVS_WAS["NVS WAS Namespace<br/>Server URL"]
        config_file["willow.json"]
    end
    
    subgraph "Access Functions"
        init_spiffs_user["init_spiffs_user()"]
        config_parse["config_parse()"]
        nvs_get_str["nvs_get_str()"]
        config_get_bool["config_get_bool()"]
        config_get_char["config_get_char()"]
    end
    
    subgraph "Configuration Variables"
        was_url["was_url[2048]"]
        config_valid["config_valid"]
        DEFAULT_WAS_MODE["DEFAULT_WAS_MODE"]
    end
    
    SPIFFS --> init_spiffs_user
    SPIFFS --> config_parse
    config_file --> config_parse
    NVS_WIFI --> nvs_get_str
    NVS_WAS --> nvs_get_str
    
    config_parse --> config_valid
    config_parse --> config_get_bool
    config_parse --> config_get_char
    nvs_get_str --> was_url
```

The system uses SPIFFS for user configuration files and NVS flash for network credentials and server URLs. Configuration validation occurs during startup with `config_parse()`.

Sources: [main/main.c:46-69](), [main/main.c:84](), [main/main.c:102-146](), [main/main.c:154-174]()

## Hardware and Platform Integration

Willow is built on the ESP-IDF framework and integrates with several hardware-specific components:

- **ESP-IDF**: Core framework providing FreeRTOS, networking, and peripheral drivers
- **ESP-ADF**: Audio Development Framework for advanced audio processing
- **LVGL**: Graphics library for the user interface
- **I2S Interface**: Audio input/output using `I2S_NUM_0`
- **Peripheral Management**: Centralized through `esp_periph_set_handle_t hdl_pset`

The build system supports multiple target devices through conditional compilation using Kconfig options like `CONFIG_WILLOW_ETHERNET` for Ethernet-enabled variants.

Sources: [main/main.c:1-9](), [main/main.c:31-33](), [main/main.c:37](), [main/main.c:44](), [main/main.c:79-80](), [main/main.c:99-101]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [speech_commands/generate_commands.py](speech_commands/generate_commands.py)
- [utils.sh](utils.sh)

</details>



This document provides a comprehensive guide for setting up the Willow development environment and performing basic build and deployment operations. It covers the containerized development workflow, essential build commands, and device flashing procedures required to get Willow running on ESP32-S3 hardware.

For detailed information about build system configuration and dependency management, see [Build Configuration](#8.1). For runtime configuration and device customization, see [Configuration System](#2.3).

## Development Workflow Overview

Willow uses a containerized development approach with Docker to ensure consistent build environments across different host systems. The entire development workflow is orchestrated through the `utils.sh` script, which provides unified commands for building, flashing, and managing the firmware.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Host System"
        HOST_REPO["Repository Clone<br/>willow/"]
        HOST_UTILS["utils.sh<br/>Host Commands"]
        HOST_SERIAL["Serial Port<br/>/dev/ttyACM0"]
    end
    
    subgraph "Docker Container"
        CONTAINER["willow:latest<br/>ESP-IDF v5.3.3"]
        CONTAINER_UTILS["utils.sh<br/>Container Commands"]
        BUILD_SYS["idf.py<br/>Build System"]
        DEPS["Dependencies<br/>esp-adf, esp-sr"]
    end
    
    subgraph "Target Device"
        ESP32["ESP32-S3<br/>Hardware"]
        FLASH_MEM["Flash Memory<br/>16MB"]
        PARTITIONS["Partitions<br/>bootloader, app, spiffs, nvs"]
    end
    
    HOST_REPO --> CONTAINER
    HOST_UTILS --> CONTAINER_UTILS
    CONTAINER_UTILS --> BUILD_SYS
    BUILD_SYS --> DEPS
    
    HOST_SERIAL --> ESP32
    CONTAINER --> HOST_SERIAL
    ESP32 --> FLASH_MEM
    FLASH_MEM --> PARTITIONS
```

Sources: [utils.sh:1-388](), [Dockerfile:1-36]()

## Environment Setup Process

The development environment setup follows a two-stage process: Docker container preparation and dependency installation within the container.

### Container and Dependency Setup

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant HOST as "Host System"
    participant DOCKER as "Docker Engine"
    participant CONTAINER as "willow:latest"
    participant DEPS as "Dependencies"
    
    DEV->>HOST: "./utils.sh docker-build"
    HOST->>DOCKER: "docker build -t willow:latest ."
    DOCKER->>CONTAINER: "Create container with ESP-IDF v5.3.3"
    
    DEV->>HOST: "./utils.sh docker"
    HOST->>DOCKER: "docker run willow:latest"
    DOCKER->>CONTAINER: "Start interactive session"
    
    DEV->>CONTAINER: "./utils.sh install"
    CONTAINER->>DEPS: "git clone esp-adf"
    CONTAINER->>DEPS: "git checkout v2.7"
    CONTAINER->>DEPS: "git submodule update esp-adf-libs"
    CONTAINER->>CONTAINER: "idf.py set-target esp32s3"
    
    CONTAINER->>DEV: "Setup complete"
```

Sources: [utils.sh:230-237](), [utils.sh:309-313](), [utils.sh:145-160](), [Dockerfile:31-34]()

## Build and Deployment Pipeline

The build process involves several stages: configuration, compilation, and firmware generation. The deployment process handles device preparation, flashing, and serial monitoring.

### Build Process Flow

```mermaid
graph LR
    subgraph "Configuration Stage"
        SDKCONFIG["sdkconfig<br/>Build Configuration"]
        MENUCONFIG["idf.py menuconfig<br/>Configuration UI"]
    end
    
    subgraph "Build Stage"
        BUILD_CMD["utils.sh build<br/>Main Build Command"]
        SPEECH_GEN["generate_speech_commands()<br/>MultiNet Commands"]
        IDF_BUILD["idf.py build<br/>ESP-IDF Compilation"]
    end
    
    subgraph "Output Artifacts"
        ELF_FILE["willow.elf<br/>Executable"]
        BIN_FILES["Partition Binaries<br/>bootloader.bin, app.bin"]
        FLASH_ARGS["flash_args<br/>Flashing Parameters"]
        DIST_BIN["willow-dist.bin<br/>Combined Image"]
    end
    
    SDKCONFIG --> BUILD_CMD
    MENUCONFIG --> SDKCONFIG
    BUILD_CMD --> SPEECH_GEN
    BUILD_CMD --> IDF_BUILD
    IDF_BUILD --> ELF_FILE
    IDF_BUILD --> BIN_FILES
    IDF_BUILD --> FLASH_ARGS
    BIN_FILES --> DIST_BIN
```

Sources: [utils.sh:217-228](), [utils.sh:120-129](), [utils.sh:187-194](), [speech_commands/generate_commands.py:1-112]()

## Essential Commands

The `utils.sh` script provides a comprehensive set of commands for different development tasks. Commands are categorized by whether they run on the host system or within the Docker container.

### Command Categories

| Command Category | Location | Purpose | Key Commands |
|------------------|----------|---------|--------------|
| Container Management | Host | Docker operations | `docker-build`, `docker` |
| Environment Setup | Container | Dependencies and configuration | `install`, `config`, `reinstall` |
| Build Operations | Container | Compilation and artifact generation | `build`, `clean`, `fullclean`, `dist` |
| Device Operations | Host | Flashing and monitoring | `erase-flash`, `flash`, `monitor` |
| Development Tools | Both | Debugging and utilities | `clang-format`, `addr2line`, `torture` |

Sources: [utils.sh:197-388]()

### Device Flashing Workflow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant HOST as "Host utils.sh"
    participant ESPTOOL as "esptool.py"
    participant DEVICE as "ESP32-S3"
    participant SERIAL as "Serial Monitor"
    
    DEV->>HOST: "PORT=/dev/ttyACM0 ./utils.sh erase-flash"
    HOST->>ESPTOOL: "esptool.py --chip esp32s3 erase_flash"
    ESPTOOL->>DEVICE: "Erase flash memory"
    HOST->>HOST: "add_flag('erase-flash')"
    
    DEV->>HOST: "PORT=/dev/ttyACM0 ./utils.sh flash"
    HOST->>HOST: "check_flag('erase-flash')"
    HOST->>ESPTOOL: "esptool.py write_flash @flash_args"
    ESPTOOL->>DEVICE: "Write firmware partitions"
    HOST->>SERIAL: "tio -b 2000000 /dev/ttyACM0"
    SERIAL->>DEV: "Device boot logs and console"
```

Sources: [utils.sh:283-289](), [utils.sh:239-249](), [utils.sh:84-86]()

## Configuration System Integration

The build system integrates multiple configuration sources to customize Willow for specific deployments and hardware configurations.

### Configuration Sources and Build Integration

```mermaid
graph TB
    subgraph "Configuration Inputs"
        KCONFIG["Kconfig Files<br/>ESP-IDF Configuration"]
        SDKCONFIG_FILE["sdkconfig<br/>Build-time Settings"]
        ENV_FILE[".env<br/>Local Overrides"]
        RUNTIME_JSON["willow.json<br/>Runtime Configuration"]
    end
    
    subgraph "Build-time Processing"
        UTILS_SH["utils.sh<br/>Build Orchestrator"]
        CONFIG_EXTRACT["Configuration Extraction<br/>grep CONFIG_* sdkconfig"]
        NVS_GEN["generate_nvs()<br/>NVS Partition Creation"]
        SPEECH_GEN["generate_speech_commands()<br/>MultiNet Commands"]
    end
    
    subgraph "Build Outputs"
        NVS_CSV["nvs.csv<br/>Key-Value Configuration"]
        NVS_BIN["nvs.bin<br/>NVS Partition"]
        COMMANDS_TXT["commands_en.txt<br/>Speech Commands"]
        GENERATED_H["generated_cmd_multinet.h<br/>Command Headers"]
    end
    
    SDKCONFIG_FILE --> CONFIG_EXTRACT
    ENV_FILE --> UTILS_SH
    KCONFIG --> SDKCONFIG_FILE
    
    CONFIG_EXTRACT --> NVS_GEN
    RUNTIME_JSON --> SPEECH_GEN
    
    NVS_GEN --> NVS_CSV
    NVS_CSV --> NVS_BIN
    SPEECH_GEN --> COMMANDS_TXT
    SPEECH_GEN --> GENERATED_H
```

Sources: [utils.sh:131-143](), [utils.sh:33-37](), [speech_commands/generate_commands.py:19-29](), [speech_commands/generate_commands.py:64-77]()

## Development Environment Variables

Key environment variables control the build and deployment process. These can be set in the shell environment or in a local `.env` file for persistent configuration.

### Core Environment Variables

| Variable | Default Value | Purpose | Usage Context |
|----------|---------------|---------|---------------|
| `WILLOW_PATH` | Auto-detected | Repository root directory | All operations |
| `PLATFORM` | `esp32s3` | Target ESP32 chip family | Build and flash operations |
| `FLASH_BAUD` | `2000000` | Serial flash baud rate | Device flashing |
| `CONSOLE_BAUD` | `2000000` | Serial console baud rate | Device monitoring |
| `DOCKER_IMAGE` | `willow:latest` | Docker container image name | Container operations |
| `ADF_PATH` | `$WILLOW_PATH/deps/esp-adf` | ESP Audio Development Framework path | Build dependencies |
| `PORT` | Not set | Serial device path (e.g., `/dev/ttyACM0`) | Device operations |

Sources: [utils.sh:4-16](), [utils.sh:33-37](), [utils.sh:42-60]()

## Quick Start Procedure

For developers new to Willow, follow this sequence to get a working development environment:

1. **Clone and prepare repository:**
   ```bash
   git clone https://github.com/toverainc/willow.git
   cd willow
   ```

2. **Build development container:**
   ```bash
   ./utils.sh docker-build
   ```

3. **Enter container and install dependencies:**
   ```bash
   ./utils.sh docker
   ./utils.sh install
   ```

4. **Configure for your environment:**
   ```bash
   ./utils.sh config
   # Navigate to Willow Configuration section in menuconfig
   ```

5. **Build firmware:**
   ```bash
   ./utils.sh build
   ```

6. **Flash to device (from host):**
   ```bash
   exit  # Exit container
   PORT=/dev/ttyACM0 ./utils.sh erase-flash
   PORT=/dev/ttyACM0 ./utils.sh flash
   ```

Sources: [utils.sh:309-313](), [utils.sh:199-203](), [utils.sh:217-228](), [utils.sh:283-289](), [utils.sh:239-249]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [main/idf_component.yml](main/idf_component.yml)

</details>



This document covers the setup of the development environment required to build, modify, and deploy Willow firmware. It focuses on the containerized development approach using Docker and the ESP-IDF framework dependencies.

For information about building and deploying the firmware after environment setup, see [Building and Deployment](#2.2). For details about configuring build-time options, see [Configuration System](#2.3).

## Overview

Willow uses a containerized development environment based on Docker to ensure consistent builds across different host systems. The development environment is built on the ESP-IDF framework version 5.3.3 and includes all necessary tools for audio processing, graphics development, and ESP32 firmware compilation.

## Development Environment Architecture

### Container-Based Development Stack

```mermaid
graph TB
    subgraph "Host System"
        HOST_OS["Host Operating System"]
        DOCKER_ENGINE["Docker Engine"]
        PROJECT_FILES["Willow Source Code<br/>/willow"]
    end
    
    subgraph "Docker Container"
        BASE_IMAGE["espressif/idf:v5.3.3<br/>Base Container"]
        DEV_TOOLS["Development Tools"]
        ESP_FRAMEWORKS["ESP Frameworks"]
        BUILD_ENV["Build Environment"]
    end
    
    subgraph "Development Tools"
        CLANG_FORMAT["clang-format-15<br/>Code Formatting"]
        GIT["git<br/>Version Control"]
        PYTHON_TOOLS["Python 3<br/>Build Scripts"]
        TIO["tio<br/>Serial Terminal"]
        NANO["nano<br/>Text Editor"]
    end
    
    subgraph "ESP Frameworks"
        ESP_IDF["ESP-IDF v5.3+<br/>Core Framework"]
        ESP_ADF["ESP-ADF v2.7<br/>Audio Framework"]
        PATCHES["IDF Patches<br/>FreeRTOS"]
    end
    
    HOST_OS --> DOCKER_ENGINE
    DOCKER_ENGINE --> BASE_IMAGE
    PROJECT_FILES -.-> BUILD_ENV
    
    BASE_IMAGE --> DEV_TOOLS
    BASE_IMAGE --> ESP_FRAMEWORKS
    BASE_IMAGE --> BUILD_ENV
    
    DEV_TOOLS --> CLANG_FORMAT
    DEV_TOOLS --> GIT
    DEV_TOOLS --> PYTHON_TOOLS
    DEV_TOOLS --> TIO
    DEV_TOOLS --> NANO
    
    ESP_FRAMEWORKS --> ESP_IDF
    ESP_FRAMEWORKS --> ESP_ADF
    ESP_FRAMEWORKS --> PATCHES
```

Sources: [Dockerfile:1-36]()

## Container Configuration

The Willow development environment is defined by a Docker container that provides all necessary dependencies and tools.

### Base Image and System Packages

The container is built from the official ESP-IDF v5.3.3 image and includes additional development packages:

| Package | Purpose |
|---------|---------|
| `clang-format-15` | Code formatting and style enforcement |
| `git` | Version control system |
| `libusb-1.0-0` | USB device communication |
| `python3` with extensions | Build system and utility scripts |
| `tio` | Serial port communication tool |
| `nano` | Text editor for container use |

The container supports both Docker and Podman environments with appropriate user configurations.

Sources: [Dockerfile:5-19](), [Dockerfile:21-26]()

### ESP Framework Integration

The development environment integrates ESP-ADF (Audio Development Framework) with the base ESP-IDF installation:

```mermaid
graph LR
    subgraph "ESP Framework Stack"
        ESP_IDF_BASE["ESP-IDF v5.3.3<br/>Core Framework"]
        ESP_ADF_PATCHES["ESP-ADF v2.7<br/>Audio Patches"]
        FREERTOS_PATCH["FreeRTOS Patch<br/>idf_v5.3_freertos.patch"]
    end
    
    subgraph "Framework Components"
        AUDIO_DRIVERS["Audio Drivers"]
        DSP_LIBS["DSP Libraries"] 
        SPEECH_RECOGNITION["Speech Recognition"]
        BLUETOOTH_STACK["Bluetooth Stack"]
    end
    
    ESP_IDF_BASE --> ESP_ADF_PATCHES
    ESP_ADF_PATCHES --> FREERTOS_PATCH
    
    ESP_ADF_PATCHES --> AUDIO_DRIVERS
    ESP_ADF_PATCHES --> DSP_LIBS
    ESP_ADF_PATCHES --> SPEECH_RECOGNITION
    ESP_ADF_PATCHES --> BLUETOOTH_STACK
```

Sources: [Dockerfile:31-34]()

## Component Dependencies

Willow relies on multiple ESP-IDF components and third-party libraries managed through the ESP Component Registry.

### Core Dependencies

The project's component dependencies are defined in the IDF component manifest:

| Component | Version | Purpose |
|-----------|---------|---------|
| `espressif/esp-dsp` | 1.4.12 | Digital signal processing libraries |
| `espressif/esp-sr` | 1.9.5 | Speech recognition engine |
| `espressif/esp_websocket_client` | 1.4.0 | WebSocket communication |
| `espressif/nghttp` | 1.65.0 | HTTP/2 client library |
| `lvgl/lvgl` | 8.4.0 | Graphics library |

Sources: [main/idf_component.yml:2-10]()

### Hardware-Specific Components

Additional components provide hardware abstraction for touch controllers and display interfaces:

```mermaid
graph TB
    subgraph "Hardware Abstraction Layer"
        TOUCH_CONTROLLERS["Touch Controllers"]
        DISPLAY_PORT["Display Port"]
        LVGL_INTEGRATION["LVGL Integration"]
    end
    
    subgraph "Touch Controller Support"
        GT911["esp_lcd_touch_gt911<br/>v1.1.3"]
        TT21100["esp_lcd_touch_tt21100<br/>v1.1.1"]
    end
    
    subgraph "Graphics Stack"
        LVGL_CORE["lvgl/lvgl<br/>v8.4.0"]
        LVGL_PORT["esp_lvgl_port<br/>v2.6.0"]
    end
    
    TOUCH_CONTROLLERS --> GT911
    TOUCH_CONTROLLERS --> TT21100
    
    DISPLAY_PORT --> LVGL_INTEGRATION
    LVGL_INTEGRATION --> LVGL_CORE
    LVGL_INTEGRATION --> LVGL_PORT
```

Sources: [main/idf_component.yml:4-6](), [main/idf_component.yml:10]()

## Development Workflow Setup

### Container Environment

The development container provides a complete build environment with:

- Working directory set to `/willow`
- PATH extended to include local Python packages
- Git configuration for both Docker and Podman users
- User permissions configured for container access

### Build System Requirements

The environment requires ESP-IDF version 5.3.0 or higher and includes all necessary Python dependencies for the build system. The container automatically applies required patches for ESP-ADF integration with the FreeRTOS kernel.

Sources: [Dockerfile:28-29](), [main/idf_component.yml:9]()

## Environment Verification

After setting up the development environment, verify that all components are properly configured:

1. **ESP-IDF Installation**: Confirm ESP-IDF v5.3+ is available
2. **Component Dependencies**: Verify all required components can be resolved
3. **Build Tools**: Ensure Python build scripts and formatting tools are functional
4. **Framework Patches**: Confirm ESP-ADF patches are applied correctly

The containerized approach ensures consistent dependency versions and eliminates host system variability that could affect builds.

Sources: [Dockerfile:1-36](), [main/idf_component.yml:1-11]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/CMakeLists.txt](main/CMakeLists.txt)
- [speech_commands/generate_commands.py](speech_commands/generate_commands.py)
- [utils.sh](utils.sh)

</details>



This document covers the build system, firmware compilation, and deployment processes for Willow devices. It focuses on the `utils.sh` script that orchestrates building, flashing, and managing Willow firmware across different target devices.

For development environment setup and Docker configuration, see [Development Environment Setup](#2.1). For runtime configuration management and device customization, see [Configuration System](#2.3).

## Build System Overview

Willow uses a centralized build orchestration system built around the `utils.sh` script, which manages the entire build and deployment lifecycle. The system operates in both Docker container and host environments, with automatic detection and validation.

### Build Orchestration Architecture

```mermaid
graph TB
    subgraph "Host Environment"
        HOST["Host System"]
        PORT["Serial Port<br/>/dev/ttyACM0"]
        DOCKER_CMD["docker run"]
    end
    
    subgraph "Docker Container"
        UTILS["utils.sh"]
        IDF["ESP-IDF Build System<br/>idf.py"]
        CMAKE["CMake"]
        ESPTOOL["esptool.py"]
    end
    
    subgraph "Build Inputs"
        SDKCONFIG["sdkconfig"]
        SRC["Source Code<br/>main/"]
        DEPS["Dependencies<br/>deps/esp-adf"]
        SPIFFS_DATA["SPIFFS Data<br/>spiffs/user/"]
    end
    
    subgraph "Build Artifacts"
        ELF["willow.elf"]
        BIN_FILES["Binary Files<br/>*.bin"]
        DIST_FILE["willow-dist.bin"]
        NVS_BIN["nvs.bin"]
        FLASH_ARGS["@flash_args"]
    end
    
    HOST --> DOCKER_CMD
    DOCKER_CMD --> UTILS
    UTILS --> IDF
    IDF --> CMAKE
    UTILS --> ESPTOOL
    
    SDKCONFIG --> CMAKE
    SRC --> CMAKE
    DEPS --> CMAKE
    SPIFFS_DATA --> CMAKE
    
    CMAKE --> ELF
    CMAKE --> BIN_FILES
    UTILS --> DIST_FILE
    UTILS --> NVS_BIN
    CMAKE --> FLASH_ARGS
    
    ESPTOOL --> PORT
```

Sources: [utils.sh:1-388](), [main/CMakeLists.txt:1-47]()

### Environment Detection and Configuration

The build system automatically detects whether it's running in a Docker container or on the host system and enforces appropriate command execution contexts.

```mermaid
graph LR
    START["utils.sh execution"]
    
    subgraph "Environment Detection"
        DOCKERENV_CHECK{".dockerenv exists?"}
        CONTAINER_VAR["container=docker"]
    end
    
    subgraph "Command Validation"
        CHECK_CONTAINER["check_container()"]
        CHECK_HOST["check_host()"]
        BUILD_COMMANDS["build, config, clean"]
        FLASH_COMMANDS["flash, erase-flash, monitor"]
    end
    
    subgraph "Configuration Loading"
        ENV_FILE[".env file"]
        WILLOW_VERSION["git describe --always"]
        CONFIG_VARS["PLATFORM, FLASH_BAUD, etc."]
    end
    
    START --> DOCKERENV_CHECK
    DOCKERENV_CHECK -->|Yes| CONTAINER_VAR
    
    CONTAINER_VAR --> CHECK_CONTAINER
    CHECK_CONTAINER --> BUILD_COMMANDS
    
    START --> CHECK_HOST
    CHECK_HOST --> FLASH_COMMANDS
    
    START --> ENV_FILE
    ENV_FILE --> WILLOW_VERSION
    WILLOW_VERSION --> CONFIG_VARS
```

Sources: [utils.sh:24-41](), [utils.sh:95-111]()

## Building Firmware

### Core Build Process

The build process is managed through the `build` command in `utils.sh`, which orchestrates ESP-IDF compilation, speech command generation, and artifact creation.

| Build Command | Environment | Purpose |
|---------------|-------------|---------|
| `./utils.sh build` | Container | Standard firmware build |
| `./utils.sh build dev` | Container | Development build with timestamp |
| `./utils.sh clean` | Container | Clean build artifacts |
| `./utils.sh fullclean` | Container | Full clean including dependencies |

### Build Dependencies and Validation

```mermaid
graph TD
    subgraph "Pre-build Checks"
        CHECK_CONTAINER["check_container()"]
        CHECK_DEPS["check_deps()"]
        DEPS_DIR["deps/esp-adf exists?"]
    end
    
    subgraph "Build Process"
        MULTINET_CHECK{"MULTINET env var?"}
        GENERATE_COMMANDS["generate_speech_commands()"]
        DEV_BUILD_CHECK{"dev build?"}
        ADD_TIMESTAMP["Add timestamp to version"]
        IDF_BUILD["idf.py build"]
    end
    
    subgraph "Speech Command Generation"
        PYTHON_SCRIPT["speech_commands/generate_commands.py"]
        WAS_CONFIG_FETCH["Fetch commands from WAS"]
        COMMANDS_TXT["commands_en.txt"]
        GENERATED_HEADER["generated_cmd_multinet.h"]
    end
    
    CHECK_CONTAINER --> CHECK_DEPS
    CHECK_DEPS --> DEPS_DIR
    DEPS_DIR -->|No| EXIT["Exit: Run install first"]
    DEPS_DIR -->|Yes| MULTINET_CHECK
    
    MULTINET_CHECK -->|Yes| GENERATE_COMMANDS
    MULTINET_CHECK -->|No| DEV_BUILD_CHECK
    GENERATE_COMMANDS --> DEV_BUILD_CHECK
    
    DEV_BUILD_CHECK -->|Yes| ADD_TIMESTAMP
    DEV_BUILD_CHECK -->|No| IDF_BUILD
    ADD_TIMESTAMP --> IDF_BUILD
    
    GENERATE_COMMANDS --> PYTHON_SCRIPT
    PYTHON_SCRIPT --> WAS_CONFIG_FETCH
    WAS_CONFIG_FETCH --> COMMANDS_TXT
    WAS_CONFIG_FETCH --> GENERATED_HEADER
```

Sources: [utils.sh:217-228](), [utils.sh:120-129](), [speech_commands/generate_commands.py:1-112]()

### Speech Commands Generation

The build system can automatically generate speech recognition commands by fetching configuration from the Willow Application Server (WAS).

The process involves:
1. Reading WAS URL from `sdkconfig` configuration
2. Fetching command list via HTTP API
3. Generating `commands_en.txt` for ESP-SR MultiNet
4. Creating `generated_cmd_multinet.h` header file

Sources: [speech_commands/generate_commands.py:19-34](), [speech_commands/generate_commands.py:57-77]()

## Creating Distribution Images

### Distribution Build Process

The `dist` command creates a single binary image containing all firmware components for easy deployment.

```mermaid
graph TB
    subgraph "Distribution Creation"
        CHECK_BUILD_HOST["check_build_host()"]
        DO_DIST["do_dist()"]
        GENERATE_NVS["generate_nvs()"]
        MERGE_NVS["Merge NVS into dist"]
    end
    
    subgraph "Binary Merge Process"
        ESPTOOL_MERGE["esptool.py merge_bin"]
        FLASH_ARGS_FILE["@flash_args"]
        DIST_OUTPUT["willow-dist.bin"]
    end
    
    subgraph "NVS Generation"
        EXTRACT_CONFIG["Extract WiFi/WAS config"]
        NVS_CSV["build/nvs.csv"]
        NVS_PARTITION_GEN["nvs_partition_gen.py"]
        NVS_BIN["build/nvs.bin"]
    end
    
    subgraph "Final Assembly"
        DD_COMMAND["dd conv=notrunc"]
        SEEK_OFFSET["seek=0x9000"]
        FINAL_DIST["Complete Distribution"]
    end
    
    CHECK_BUILD_HOST --> DO_DIST
    DO_DIST --> ESPTOOL_MERGE
    ESPTOOL_MERGE --> FLASH_ARGS_FILE
    FLASH_ARGS_FILE --> DIST_OUTPUT
    
    DO_DIST --> GENERATE_NVS
    GENERATE_NVS --> EXTRACT_CONFIG
    EXTRACT_CONFIG --> NVS_CSV
    NVS_CSV --> NVS_PARTITION_GEN
    NVS_PARTITION_GEN --> NVS_BIN
    
    DIST_OUTPUT --> DD_COMMAND
    NVS_BIN --> DD_COMMAND
    DD_COMMAND --> SEEK_OFFSET
    SEEK_OFFSET --> FINAL_DIST
```

Sources: [utils.sh:187-194](), [utils.sh:263-268](), [utils.sh:131-143]()

### NVS Configuration Embedding

The distribution process automatically embeds WiFi credentials and WAS server configuration into the NVS (Non-Volatile Storage) partition.

Configuration extraction process:
- `CONFIG_WIFI_SSID` and `CONFIG_WIFI_PASSWORD` from `sdkconfig`
- `CONFIG_WILLOW_WAS_URL` from `sdkconfig`
- Generation of CSV format for NVS partition generator
- Binary NVS partition creation and embedding at offset `0x9000`

Sources: [utils.sh:132-142]()

## Flashing and Deployment

### Flash Command Variants

| Command | Purpose | Requirements |
|---------|---------|--------------|
| `./utils.sh erase-flash` | Erase entire flash | Host + PORT |
| `./utils.sh flash` | Flash complete firmware | Host + PORT + erase-flash flag |
| `./utils.sh flash-app` | Flash application only | Host + PORT + erase-flash flag |
| `./utils.sh flash-dist` | Flash distribution image | Host + PORT + erase-flash flag |

### Flash Process Workflow

```mermaid
graph TD
    subgraph "Pre-flash Validation"
        CHECK_HOST["check_host()"]
        CHECK_PORT["check_port()"]
        CHECK_TIO["check_tio()"]
        CHECK_FLAG["check_flag('erase-flash')"]
        CHECK_BUILD_HOST["check_build_host()"]
    end
    
    subgraph "Port Validation"
        PORT_EXISTS{"/dev/ttyACM0 exists?"}
        PORT_WRITABLE{"Port writable?"}
        PERMISSION_ERROR["Exit: Need sudo or dialout group"]
    end
    
    subgraph "Flash Operations"
        ESPTOOL_FLASH["esptool.py write_flash"]
        FLASH_PARAMS["--chip esp32s3<br/>--baud 2000000"]
        FLASH_TARGETS["@flash_args or @flash_app_args"]
        DO_TERM["Launch tio terminal"]
    end
    
    CHECK_HOST --> CHECK_PORT
    CHECK_PORT --> PORT_EXISTS
    PORT_EXISTS -->|No| PERMISSION_ERROR
    PORT_EXISTS -->|Yes| PORT_WRITABLE
    PORT_WRITABLE -->|No| PERMISSION_ERROR
    PORT_WRITABLE -->|Yes| CHECK_TIO
    
    CHECK_TIO --> CHECK_FLAG
    CHECK_FLAG --> CHECK_BUILD_HOST
    CHECK_BUILD_HOST --> ESPTOOL_FLASH
    
    ESPTOOL_FLASH --> FLASH_PARAMS
    FLASH_PARAMS --> FLASH_TARGETS
    FLASH_TARGETS --> DO_TERM
```

Sources: [utils.sh:239-261](), [utils.sh:42-60](), [utils.sh:84-86]()

### Serial Monitoring

The flash commands automatically launch `tio` for serial monitoring after successful flashing. The system validates `tio` availability and configures it with the appropriate baud rate.

Terminal configuration:
- Baud rate: `CONSOLE_BAUD` (default 2000000)
- Terminal tool: `tio`
- Automatic launch after flash completion

Sources: [utils.sh:62-69](), [utils.sh:84-86]()

## Build Artifacts and Outputs

### Primary Build Artifacts

| Artifact | Location | Purpose |
|----------|----------|---------|
| `willow.elf` | `build/` | Main executable with debug symbols |
| `*.bin` | `build/` | Individual partition binaries |
| `@flash_args` | `build/` | Flash command arguments |
| `willow-dist.bin` | `build/` | Combined distribution image |
| `nvs.bin` | `build/` | NVS partition with configuration |

### Build State Management

The build system uses flag files to track build state and enforce proper sequencing of operations.

```mermaid
graph LR
    subgraph "Flag System"
        FLAGS_DIR["flags/ directory"]
        ERASE_FLAG["erase-flash flag"]
        ADD_FLAG["add_flag()"]
        CHECK_FLAG["check_flag()"]
        REMOVE_FLAG["remove_flag()"]
    end
    
    subgraph "State Tracking"
        ERASE_FLASH_CMD["./utils.sh erase-flash"]
        FLASH_REQUIRED["Flash operations require erase-flash flag"]
        DATE_STAMP["Flag contains creation timestamp"]
    end
    
    ERASE_FLASH_CMD --> ADD_FLAG
    ADD_FLAG --> ERASE_FLAG
    ADD_FLAG --> DATE_STAMP
    
    FLASH_REQUIRED --> CHECK_FLAG
    CHECK_FLAG --> ERASE_FLAG
```

Sources: [utils.sh:167-185](), [utils.sh:283-288]()

### Component Dependencies

The CMake build system manages component dependencies and compilation flags through `main/CMakeLists.txt`.

Key build features:
- Conditional Ethernet component inclusion based on `CONFIG_WILLOW_ETHERNET`
- SPIFFS user partition creation and embedding
- WiFi passphrase validation during build
- Compiler warning enforcement with `-Werror`

Sources: [main/CMakeLists.txt:1-15](), [main/CMakeLists.txt:28](), [main/CMakeLists.txt:33-46]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/Kconfig.projbuild](main/Kconfig.projbuild)
- [main/config.c](main/config.c)
- [main/config.h](main/config.h)
- [main/i2c.c](main/i2c.c)
- [main/i2c.h](main/i2c.h)
- [sdkconfig.defaults](sdkconfig.defaults)

</details>



This document describes Willow's multi-layered configuration system, which manages both build-time and runtime settings. The configuration system provides developers with compile-time customization via Kconfig and runtime flexibility through JSON-based configuration files. For information about specific configuration values and their usage in system components, see [Configuration Management](#3.3).

## Configuration Architecture Overview

Willow employs a hierarchical configuration system with three distinct layers: build-time configuration through ESP-IDF's Kconfig system, default configuration values, and runtime JSON-based configuration stored in SPIFFS.

```mermaid
graph TB
    subgraph "Build-Time Configuration"
        KC["`Kconfig.projbuild`"]
        SDK["`sdkconfig.defaults`"]
        MENU["`menuconfig`"]
    end
    
    subgraph "Runtime Configuration"
        JSON["`willow.json`"]
        SPIFFS["`/spiffs/user/config/`"]
        WAS_CONFIG["`WAS Config Retrieval`"]
    end
    
    subgraph "Configuration Management"
        CONFIG_C["`config.c`"]
        PARSE["`config_parse()`"]
        GET_BOOL["`config_get_bool()`"]
        GET_CHAR["`config_get_char()`"]
        GET_INT["`config_get_int()`"]
        WRITE["`config_write()`"]
    end
    
    subgraph "System Components"
        MAIN["`app_main`"]
        WIFI["`WiFi System`"]
        AUDIO["`Audio System`"]
        DISPLAY["`Display System`"]
    end
    
    KC --> CONFIG_C
    SDK --> CONFIG_C
    MENU --> SDK
    
    JSON --> PARSE
    SPIFFS --> JSON
    WAS_CONFIG --> WRITE
    
    PARSE --> GET_BOOL
    PARSE --> GET_CHAR
    PARSE --> GET_INT
    
    GET_BOOL --> MAIN
    GET_CHAR --> MAIN
    GET_INT --> MAIN
    
    MAIN --> WIFI
    MAIN --> AUDIO
    MAIN --> DISPLAY
    
    WRITE --> SPIFFS
```

Sources: [main/Kconfig.projbuild:1-67](), [main/config.c:1-162](), [sdkconfig.defaults:1-136]()

## Build-Time Configuration

The build-time configuration system utilizes ESP-IDF's Kconfig framework to define compile-time settings and feature flags. Configuration options are defined in `Kconfig.projbuild` and can be customized using `menuconfig` or by modifying `sdkconfig.defaults`.

### Core Configuration Options

| Configuration Key | Type | Default Value | Purpose |
|------------------|------|---------------|---------|
| `WIFI_SSID` | string | "myssid" | WiFi network name |
| `WIFI_PASSWORD` | string | "mypassword" | WiFi network password |
| `WILLOW_WAS_URL` | string | "wss://was.local" | Willow Application Server URL |
| `WILLOW_ETHERNET` | bool | false | Enable Ethernet support via W5500 |

### Debug Configuration Options

The system provides several debug configuration flags:

| Debug Option | Purpose |
|-------------|---------|
| `WILLOW_DEBUG_LOG` | Enable debug-level logging |
| `WILLOW_DEBUG_MEM` | Enable memory usage reporting |
| `WILLOW_DEBUG_RUNTIME_STATS` | Enable FreeRTOS runtime statistics |
| `WILLOW_DEBUG_TASKS` | Enable task list reporting |
| `WILLOW_DEBUG_TIMERS` | Enable timer debugging information |

Sources: [main/Kconfig.projbuild:3-67]()

### ESP-IDF Framework Configuration

The `sdkconfig.defaults` file contains optimized ESP-IDF framework settings for Willow's target hardware and performance requirements:

- **Performance Optimization**: `CONFIG_COMPILER_OPTIMIZATION_PERF=y`
- **Memory Configuration**: SPIRAM settings for external memory usage
- **Network Configuration**: WiFi, TCP, and TLS settings
- **Hardware Configuration**: ESP32-S3 specific settings and peripherals
- **LVGL Configuration**: Graphics library settings and optimizations

Sources: [sdkconfig.defaults:1-136]()

## Runtime Configuration System

The runtime configuration system manages JSON-based configuration stored in SPIFFS, providing dynamic configuration updates without requiring firmware rebuilds.

### Configuration Storage

Runtime configuration is stored at `/spiffs/user/config/willow.json` and managed through the configuration API defined in [main/config.c:1-162]().

```mermaid
graph LR
    subgraph "Configuration Lifecycle"
        BOOT["`System Boot`"]
        READ["`config_read()`"]
        PARSE["`config_parse()`"]
        VALID["`config_valid`"]
        USE["`config_get_*()`"]
    end
    
    subgraph "Configuration Updates"
        WAS_UPDATE["`WAS Config Push`"]
        WRITE["`config_write()`"]
        RESTART["`restart_delayed()`"]
    end
    
    subgraph "Storage Layer"
        SPIFFS_FS["`SPIFFS Filesystem`"]
        CONFIG_FILE["`willow.json`"]
        STAT_CHECK["`stat() check`"]
    end
    
    BOOT --> READ
    READ --> STAT_CHECK
    STAT_CHECK --> CONFIG_FILE
    CONFIG_FILE --> SPIFFS_FS
    READ --> PARSE
    PARSE --> VALID
    VALID --> USE
    
    WAS_UPDATE --> WRITE
    WRITE --> CONFIG_FILE
    WRITE --> RESTART
```

Sources: [main/config.c:30-62](), [main/config.c:103-130](), [main/config.c:132-161]()

### Configuration API

The configuration system provides type-safe accessor functions for retrieving configuration values:

#### Configuration Accessor Functions

- **`config_get_bool(char *key, const bool default_value)`**: Retrieves boolean configuration values
- **`config_get_char(const char *key, const char *default_value)`**: Retrieves string configuration values with memory allocation
- **`config_get_int(char *key, const int default_value)`**: Retrieves integer configuration values

Each accessor function includes fallback to default values when configuration keys are missing or invalid.

Sources: [main/config.c:64-101](), [main/config.h:5-7]()

### Configuration Parsing and Validation

The `config_parse()` function handles JSON parsing using the cJSON library:

1. **File Reading**: Reads configuration from `CONFIG_PATH` using `config_read()`
2. **JSON Parsing**: Parses JSON content using `cJSON_Parse()`
3. **Error Handling**: Provides detailed error reporting for invalid JSON
4. **Validation**: Sets global `config_valid` flag based on parsing success

The parsed configuration is stored in the global `cJSON *wc` object for subsequent access.

Sources: [main/config.c:103-130](), [main/config.h:3-4]()

## Configuration Update Mechanism

The configuration system supports dynamic updates through the WAS (Willow Application Server) integration:

```mermaid
sequenceDiagram
    participant WAS as "WAS Server"
    participant DEVICE as "Willow Device"
    participant CONFIG as "config.c"
    participant SPIFFS as "SPIFFS Storage"
    participant SYSTEM as "System Manager"
    
    WAS->>DEVICE: "Configuration Update"
    DEVICE->>CONFIG: "config_write(data)"
    CONFIG->>CONFIG: "deinit_was()"
    CONFIG->>CONFIG: "deinit_audio()"
    CONFIG->>CONFIG: "deinit_hass()"
    CONFIG->>SPIFFS: "Write willow.json"
    CONFIG->>SYSTEM: "restart_delayed()"
    SYSTEM->>DEVICE: "System Restart"
    DEVICE->>CONFIG: "config_parse()"
    CONFIG->>SPIFFS: "Read willow.json"
```

### Configuration Update Process

1. **Service Deinitialization**: Cleanly shuts down WAS, audio, and Home Assistant integrations
2. **File Writing**: Writes new configuration data to `/spiffs/user/config/willow.json`
3. **UI Feedback**: Updates display to show "Configuration Updated" message
4. **System Restart**: Triggers delayed restart to apply new configuration

Sources: [main/config.c:132-161]()

## Configuration Integration Points

The configuration system integrates with multiple Willow subsystems:

| System Component | Configuration Usage |
|-----------------|-------------------|
| **WiFi System** | Uses `WIFI_SSID` and `WIFI_PASSWORD` from build config |
| **WAS Integration** | Uses `WILLOW_WAS_URL` and runtime WAS settings |
| **Display System** | Uses `display_timeout` from runtime config |
| **Audio System** | Configured through runtime JSON settings |
| **Network Stack** | Uses Ethernet and WiFi build-time flags |

The configuration system maintains backward compatibility by providing sensible defaults for all configuration values, ensuring the system remains functional even with missing or incomplete configuration files.

Sources: [main/config.c:158-160](), [main/Kconfig.projbuild:3-33]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/main.c](main/main.c)
- [main/system.c](main/system.c)
- [main/system.h](main/system.h)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Willow's core application architecture, focusing on the system initialization sequence, component orchestration, and state management. It covers the foundational structures that coordinate all subsystems and manage the device lifecycle from boot to operation.

For detailed information about specific subsystems, see [Audio System](#4), [User Interface](#5), and [Network and Communication](#6). For build-time configuration details, see [Configuration System](#2.3).

## System Overview

Willow's core architecture is built around a centralized orchestration model where the main application thread (`app_main`) initializes and coordinates all subsystems in a specific sequence. The system uses a state machine to track initialization progress and ensures proper error handling throughout the startup process.

### Core Architecture Components

```mermaid
graph TB
    subgraph "Core Application Layer"
        APP_MAIN["app_main()"]
        STATE_MGR["enum willow_state"]
        PERIPH_SET["esp_periph_set_handle_t hdl_pset"]
    end
    
    subgraph "System Management Layer"
        SYSTEM_INIT["init_system()"]
        HW_DETECT["set_hw_type()"]
        EVENT_LOOP["init_ev_loop()"]
        I2C_INIT["init_i2c()"]
    end
    
    subgraph "Storage and Configuration Layer"
        SPIFFS_INIT["init_spiffs_user()"]
        CONFIG_PARSE["config_parse()"]
        NVS_FLASH["nvs_flash_init()"]
    end
    
    subgraph "User Interface Layer"
        DISPLAY_INIT["init_display()"]
        LVGL_DISPLAY["init_lvgl_display()"]
        UI_INIT["init_ui()"]
        LVGL_TOUCH["init_lvgl_touch()"]
    end
    
    subgraph "Network Layer"
        NETIF_INIT["esp_netif_init()"]
        WIFI_INIT["init_wifi()"]
        ETHERNET_INIT["init_ethernet()"]
        WAS_INIT["init_was()"]
    end
    
    subgraph "Audio and Input Layer"
        AUDIO_INIT["init_audio()"]
        BUTTON_INIT["init_buttons()"]
        INPUT_SERVICE["init_input_key_service()"]
    end
    
    APP_MAIN --> STATE_MGR
    APP_MAIN --> PERIPH_SET
    APP_MAIN --> SYSTEM_INIT
    APP_MAIN --> SPIFFS_INIT
    APP_MAIN --> CONFIG_PARSE
    APP_MAIN --> DISPLAY_INIT
    APP_MAIN --> NETIF_INIT
    APP_MAIN --> NVS_FLASH
    APP_MAIN --> WIFI_INIT
    APP_MAIN --> WAS_INIT
    APP_MAIN --> AUDIO_INIT
    
    SYSTEM_INIT --> HW_DETECT
    SYSTEM_INIT --> EVENT_LOOP
    SYSTEM_INIT --> I2C_INIT
    
    DISPLAY_INIT --> LVGL_DISPLAY
    LVGL_DISPLAY --> UI_INIT
    UI_INIT --> LVGL_TOUCH
    
    AUDIO_INIT --> BUTTON_INIT
    BUTTON_INIT --> INPUT_SERVICE
```

Sources: [main/main.c:71-218](), [main/system.c:56-61]()

## Initialization Sequence

The system follows a carefully orchestrated initialization sequence managed by `app_main()`. Each phase must complete successfully before proceeding to the next, with error handling and state tracking throughout.

### Main Initialization Flow

```mermaid
sequenceDiagram
    participant MAIN as "app_main()"
    participant SYS as "System Layer"
    participant STORAGE as "Storage Layer"
    participant UI as "UI Layer"
    participant NET as "Network Layer"
    participant AUDIO as "Audio Layer"
    
    MAIN->>MAIN: "state = STATE_INIT"
    MAIN->>MAIN: "init_logging()"
    MAIN->>SYS: "init_system()"
    SYS->>SYS: "set_hw_type()"
    SYS->>SYS: "init_i2c()"
    SYS->>SYS: "init_ev_loop()"
    
    MAIN->>STORAGE: "init_spiffs_user()"
    STORAGE->>STORAGE: "Mount /spiffs/user partition"
    MAIN->>STORAGE: "config_parse()"
    
    MAIN->>UI: "init_display()"
    MAIN->>UI: "init_lvgl_display()"
    MAIN->>UI: "init_ui()"
    
    MAIN->>NET: "esp_netif_init()"
    MAIN->>STORAGE: "nvs_flash_init()"
    
    alt CONFIG_WILLOW_ETHERNET
        MAIN->>NET: "init_ethernet()"
    else WiFi Configuration
        MAIN->>NET: "init_wifi(psk, ssid)"
    end
    
    MAIN->>MAIN: "state = STATE_NVS_OK"
    MAIN->>NET: "init_was()"
    
    MAIN->>AUDIO: "init_audio()"
    MAIN->>AUDIO: "init_buttons()"
    MAIN->>AUDIO: "init_input_key_service()"
    
    MAIN->>MAIN: "Enter main loop"
```

Sources: [main/main.c:71-218]()

## State Management

Willow uses a state machine defined in `enum willow_state` to track system initialization progress and manage transitions between operational phases.

### System States

| State | Value | Description |
|-------|-------|-------------|
| `STATE_INIT` | 0 | Initial state during early boot |
| `STATE_NVS_OK` | 1 | NVS partition successfully initialized |
| `STATE_CONFIG_OK` | 2 | Configuration parsed and validated |
| `STATE_READY` | 3 | System fully initialized and operational |

### State Transition Logic

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT : "app_main() starts"
    STATE_INIT --> STATE_NVS_OK : "NVS and network init complete"
    STATE_NVS_OK --> STATE_CONFIG_OK : "Configuration validated"
    STATE_CONFIG_OK --> STATE_READY : "All subsystems initialized"
    STATE_READY --> [*] : "System restart"
    
    STATE_INIT --> ERROR : "System init failure"
    STATE_NVS_OK --> ERROR : "WAS init failure"
    ERROR --> [*] : "restart_delayed()"
```

Sources: [main/system.h:11-16](), [main/main.c:42](), [main/main.c:147]()

## Hardware Abstraction

The system includes a hardware abstraction layer that detects and configures device-specific features based on the target hardware platform.

### Hardware Type Detection

```mermaid
graph LR
    subgraph "Hardware Detection"
        SET_HW_TYPE["set_hw_type()"]
        BUILD_CONFIG["Build Configuration"]
    end
    
    subgraph "Supported Hardware"
        ESP32_S3_BOX["WILLOW_HW_ESP32_S3_BOX"]
        ESP32_S3_BOX_LITE["WILLOW_HW_ESP32_S3_BOX_LITE"]
        ESP32_S3_BOX_3["WILLOW_HW_ESP32_S3_BOX_3"]
        UNSUPPORTED["WILLOW_HW_UNSUPPORTED"]
    end
    
    BUILD_CONFIG --> SET_HW_TYPE
    SET_HW_TYPE --> ESP32_S3_BOX
    SET_HW_TYPE --> ESP32_S3_BOX_LITE
    SET_HW_TYPE --> ESP32_S3_BOX_3
    SET_HW_TYPE --> UNSUPPORTED
```

The hardware type is determined at compile time through preprocessor directives and stored in the global `hw_type` variable:

| Hardware Type | Constant | Build Config |
|---------------|----------|--------------|
| ESP32-S3-BOX | `WILLOW_HW_ESP32_S3_BOX` | `CONFIG_ESP32_S3_BOX_BOARD` |
| ESP32-S3-BOX-Lite | `WILLOW_HW_ESP32_S3_BOX_LITE` | `CONFIG_ESP32_S3_BOX_LITE_BOARD` |
| ESP32-S3-BOX-3 | `WILLOW_HW_ESP32_S3_BOX_3` | `CONFIG_ESP32_S3_BOX_3_BOARD` |

Sources: [main/system.c:33-45](), [main/system.h:3-9]()

## Peripheral Management

The core architecture includes centralized peripheral management through the ESP Peripheral Set framework, providing unified control over system peripherals.

### Peripheral Set Initialization

```mermaid
graph TB
    subgraph "Peripheral Management"
        PERIPH_CONFIG["esp_periph_config_t pcfg"]
        PERIPH_SET["esp_periph_set_handle_t hdl_pset"]
        SPIFFS_PERIPH["periph_spiffs_handle_t"]
    end
    
    subgraph "SPIFFS Configuration"
        SPIFFS_CFG["periph_spiffs_cfg_t"]
        PARTITION["partition_label = 'user'"]
        MOUNT_POINT["root = '/spiffs/user'"]
        MAX_FILES["max_files = 5"]
    end
    
    PERIPH_CONFIG --> PERIPH_SET
    PERIPH_SET --> SPIFFS_PERIPH
    SPIFFS_CFG --> SPIFFS_PERIPH
    PARTITION --> SPIFFS_CFG
    MOUNT_POINT --> SPIFFS_CFG
    MAX_FILES --> SPIFFS_CFG
```

Sources: [main/main.c:79-80](), [main/main.c:46-69]()

## Error Handling and Recovery

The system implements comprehensive error handling with graceful degradation and recovery mechanisms.

### Error Recovery Flow

```mermaid
graph TD
    INIT_ERROR["Initialization Error"]
    NVS_ERROR["NVS Read Error"]
    CONFIG_ERROR["Configuration Error"]
    WAS_ERROR["WAS Connection Error"]
    
    UI_ERROR["ui_pr_err()"]
    TASK_DELAY["vTaskDelay(portMAX_DELAY)"]
    RESTART_DELAYED["restart_delayed()"]
    
    INIT_ERROR --> UI_ERROR
    NVS_ERROR --> UI_ERROR
    CONFIG_ERROR --> TASK_DELAY
    WAS_ERROR --> UI_ERROR
    
    UI_ERROR --> TASK_DELAY
    UI_ERROR --> RESTART_DELAYED
```

Key error handling mechanisms include:

- **Fatal Error Display**: `ui_pr_err()` displays error messages to the user
- **Indefinite Wait**: `vTaskDelay(portMAX_DELAY)` prevents system progression on critical errors
- **Delayed Restart**: `restart_delayed()` performs randomized restart delays to prevent boot loops

Sources: [main/main.c:151](), [main/main.c:162](), [main/system.c:63-83]()

## Runtime Loop and Monitoring

After successful initialization, the system enters a main runtime loop that provides optional debug monitoring capabilities.

### Debug Monitoring Features

The main loop includes conditional compilation flags for various debugging features:

| Debug Feature | Config Flag | Function |
|---------------|-------------|----------|
| Memory Debugging | `CONFIG_WILLOW_DEBUG_MEM` | Heap usage monitoring |
| Task Debugging | `CONFIG_WILLOW_DEBUG_TASKS` | FreeRTOS task list |
| Timer Debugging | `CONFIG_WILLOW_DEBUG_TIMERS` | ESP timer dump |
| Runtime Stats | `CONFIG_WILLOW_DEBUG_RUNTIME_STATS` | Task runtime statistics |

Sources: [main/main.c:197-217]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/main.c](main/main.c)
- [main/shared.h](main/shared.h)

</details>



This document covers the complete application startup sequence and lifecycle management of the Willow smart assistant device. It details the initialization phases, component orchestration, error handling, and runtime behavior managed by the main application controller.

For information about individual system components initialized during startup, see [System Management](#3.2) and [Configuration Management](#3.3).

## Startup Sequence Overview

The Willow application follows a strict initialization sequence orchestrated by the `app_main` function. The startup process is divided into several critical phases, each building upon the previous one to establish a fully functional smart assistant system.

```mermaid
flowchart TD
    START["System Boot"] --> INIT_LOG["init_logging()"]
    INIT_LOG --> SET_STATE["state = STATE_INIT"]
    SET_STATE --> INIT_SYS["init_system()"]
    INIT_SYS --> INIT_SPIFFS["init_spiffs_user()"]
    INIT_SPIFFS --> CONFIG_PARSE["config_parse()"]
    CONFIG_PARSE --> INIT_DISPLAY["init_display()"]
    INIT_DISPLAY --> INIT_LVGL_DISP["init_lvgl_display()"]
    INIT_LVGL_DISP --> INIT_UI["init_ui()"]
    INIT_UI --> INIT_NETIF["esp_netif_init()"]
    INIT_NETIF --> INIT_NVS["nvs_flash_init()"]
    INIT_NVS --> NETWORK_CHOICE{"Network Type"}
    NETWORK_CHOICE -->|WiFi| INIT_WIFI["init_wifi(psk, ssid)"]
    NETWORK_CHOICE -->|Ethernet| INIT_ETHERNET["init_ethernet()"]
    INIT_WIFI --> INIT_WAS["init_was()"]
    INIT_ETHERNET --> INIT_WAS
    INIT_WAS --> SET_NVS_OK["state = STATE_NVS_OK"]
    SET_NVS_OK --> CHECK_CONFIG{"config_valid?"}
    CHECK_CONFIG -->|No| WAIT_INDEFINITE["vTaskDelay(portMAX_DELAY)"]
    CHECK_CONFIG -->|Yes| ENDPOINT_CHECK{"was_mode?"}
    ENDPOINT_CHECK -->|No| INIT_HASS["init_hass()"]
    ENDPOINT_CHECK -->|Yes| INIT_BUTTONS["init_buttons()"]
    INIT_HASS --> INIT_BUTTONS
    INIT_BUTTONS --> INIT_INPUT["init_input_key_service()"]
    INIT_INPUT --> INIT_AUDIO["init_audio()"]
    INIT_AUDIO --> INIT_TOUCH["init_lvgl_touch()"]
    INIT_TOUCH --> INIT_TIMER["init_display_timer()"]
    INIT_TIMER --> OTA_VALID["esp_ota_mark_app_valid_cancel_rollback()"]
    OTA_VALID --> MAIN_LOOP["Main Application Loop"]
```

Sources: [main/main.c:71-218]()

## System State Management

The application uses a global state variable to track initialization progress and handle error conditions appropriately. The state transitions ensure that the system can gracefully handle failures and provide meaningful feedback to users.

| State | Description | Next Actions |
|-------|-------------|--------------|
| `STATE_INIT` | Initial system startup | Basic system initialization |
| `STATE_NVS_OK` | NVS partition accessible | Component initialization continues |

The state management prevents the system from proceeding with operations that depend on earlier initialization steps being successful.

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT : "System Boot"
    STATE_INIT --> STATE_NVS_OK : "NVS Access Success"
    STATE_INIT --> ERROR_NVS : "NVS Access Failed"
    STATE_NVS_OK --> RUNNING : "All Components Ready"
    STATE_NVS_OK --> ERROR_CONFIG : "Invalid Configuration"
    ERROR_NVS --> HALT : "vTaskDelay(portMAX_DELAY)"
    ERROR_CONFIG --> HALT : "vTaskDelay(portMAX_DELAY)"
    RUNNING --> [*] : "Normal Operation"
    HALT --> [*] : "System Halted"
```

Sources: [main/main.c:42](), [main/main.c:73](), [main/main.c:147](), [main/main.c:161-165]()

## Critical System Components

### Peripheral Set Initialization

The application creates a peripheral set handle (`hdl_pset`) that manages all ESP-ADF peripheral components throughout the system lifecycle. This handle coordinates SPIFFS, audio, and other peripheral operations.

```mermaid
graph TB
    PERIPH_CONFIG["DEFAULT_ESP_PERIPH_SET_CONFIG()"] --> PERIPH_SET["esp_periph_set_init(&pcfg)"]
    PERIPH_SET --> HDL_PSET["hdl_pset global handle"]
    HDL_PSET --> SPIFFS_USER["periph_spiffs_init(&pcfg_spiffs_user)"]
    HDL_PSET --> AUDIO_PERIPH["Audio System Peripherals"]
    SPIFFS_USER --> SPIFFS_START["esp_periph_start(hdl_pset, phdl_spiffs_user)"]
    SPIFFS_START --> SPIFFS_WAIT["Wait for SPIFFS mount"]
```

Sources: [main/main.c:44](), [main/main.c:79-80](), [main/main.c:46-69]()

### SPIFFS User Partition

The system mounts a dedicated user SPIFFS partition for configuration storage. The initialization waits synchronously for the mount to complete before proceeding, ensuring configuration files are accessible.

```mermaid
sequenceDiagram
    participant Main as "app_main"
    participant SPIFFS as "SPIFFS Peripheral"
    participant FS as "File System"
    
    Main->>SPIFFS: "periph_spiffs_init()"
    Main->>SPIFFS: "esp_periph_start()"
    
    loop "Wait for Mount"
        Main->>SPIFFS: "periph_spiffs_is_mounted()"
        SPIFFS-->>Main: "false"
        Main->>Main: "vTaskDelay(500ms)"
    end
    
    SPIFFS->>FS: "Mount /spiffs/user"
    FS-->>SPIFFS: "Mount Success"
    SPIFFS-->>Main: "true"
    Main->>Main: "Continue Initialization"
```

Sources: [main/main.c:46-69]()

### Network Initialization

Network setup varies based on build configuration, supporting both WiFi and Ethernet connectivity. Credentials are retrieved from NVS storage and validated before attempting connection.

```mermaid
graph LR
    NVS_INIT["nvs_flash_init()"] --> NETWORK_CHECK{"CONFIG_WILLOW_ETHERNET?"}
    NETWORK_CHECK -->|Yes| ETHERNET["init_ethernet()"]
    NETWORK_CHECK -->|No| WIFI_NVS["NVS WIFI namespace"]
    WIFI_NVS --> GET_SSID["nvs_get_str(SSID)"]
    WIFI_NVS --> GET_PSK["nvs_get_str(PSK)"]
    GET_SSID --> INIT_WIFI["init_wifi(psk, ssid)"]
    GET_PSK --> INIT_WIFI
    ETHERNET --> WAS_SETUP["WAS Configuration"]
    INIT_WIFI --> WAS_SETUP
```

Sources: [main/main.c:89-125](), [main/main.c:99-101]()

## Error Handling and Recovery

The application implements comprehensive error handling that prevents the system from operating in an unsafe or non-functional state. Critical failures result in indefinite delays that effectively halt the system.

### NVS Access Failures

If NVS partitions cannot be accessed, the system displays an error message and halts operation:

```mermaid
flowchart TD
    NVS_ERROR["NVS Access Error"] --> CHECK_STATE{"state < STATE_NVS_OK?"}
    CHECK_STATE -->|Yes| UI_ERROR["ui_pr_err('Fatal error!', 'Failed to read NVS partition.')"]
    UI_ERROR --> HALT["vTaskDelay(portMAX_DELAY)"]
    CHECK_STATE -->|No| CONTINUE["Continue Initialization"]
```

Sources: [main/main.c:161-165]()

### Configuration Validation

Invalid configurations also trigger system halt to prevent unpredictable behavior:

```mermaid
flowchart TD
    CONFIG_CHECK{"config_valid?"} -->|false| WAIT_INDEFINITE["vTaskDelay(portMAX_DELAY)"]
    CONFIG_CHECK -->|true| CONTINUE["Continue with endpoint initialization"]
```

Sources: [main/main.c:154-157]()

## OTA Update Integration

The application integrates with ESP-IDF's OTA (Over-The-Air) update system by marking the current firmware partition as valid once initialization completes successfully. This prevents rollback to a previous firmware version if the current one can successfully start up.

Sources: [main/main.c:189-192]()

## Runtime Operation Loop

After successful initialization, the application enters an infinite loop that optionally provides debug information about system resource usage. The main application logic is event-driven and handled by individual component tasks rather than in this loop.

```mermaid
graph TB
    INIT_COMPLETE["Initialization Complete"] --> DEBUG_CHECK{"Debug Options Enabled?"}
    DEBUG_CHECK -->|Memory Debug| HEAP_INFO["heap_caps_print_heap_info()"]
    DEBUG_CHECK -->|Task Debug| TASK_LIST["vTaskList()"]
    DEBUG_CHECK -->|Timer Debug| TIMER_DUMP["esp_timer_dump()"]
    HEAP_INFO --> DELAY["vTaskDelay(5000ms)"]
    TASK_LIST --> DELAY
    TIMER_DUMP --> DELAY
    DEBUG_CHECK -->|No Debug| DELAY
    DELAY --> DEBUG_CHECK
```

Sources: [main/main.c:201-217]()

## Component Dependencies

The initialization sequence carefully manages dependencies between system components. Later components depend on earlier ones being successfully initialized:

| Component | Dependencies | Purpose |
|-----------|-------------|---------|
| `init_logging` | None | Enable debug output |
| `init_system` | Logging | Hardware detection and setup |
| `init_spiffs_user` | System, Peripheral set | Configuration file access |
| `config_parse` | SPIFFS | Load runtime configuration |
| `init_display` | System, Config | Display hardware setup |
| `init_lvgl_display` | Display | Graphics system setup |
| `init_ui` | LVGL display | User interface creation |
| `init_audio` | Network, Config | Audio processing pipeline |
| `init_was` | Network, NVS | Server communication |

Sources: [main/main.c:71-188]()

---

# Page: System Management

# System Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/i2c.c](main/i2c.c)
- [main/i2c.h](main/i2c.h)
- [main/system.c](main/system.c)
- [main/system.h](main/system.h)
- [sdkconfig.defaults](sdkconfig.defaults)

</details>



This document covers Willow's core system management functionality, including hardware detection, system state tracking, initialization services, and restart handling. System management provides the foundational infrastructure that other components depend on, establishing hardware identity and managing system lifecycle events.

For information about the complete application initialization sequence, see [Application Lifecycle](#3.1). For runtime configuration parsing and storage, see [Configuration Management](#3.3).

## Hardware Detection and Identification

Willow supports multiple ESP32-S3 based hardware variants, each requiring different initialization parameters and capabilities. The system automatically detects hardware type during initialization and provides string representations for logging and display purposes.

### Hardware Type Enumeration

The system defines supported hardware types in the `willow_hw_t` enumeration:

| Hardware Type | Identifier | Build Configuration |
|---------------|------------|-------------------|
| ESP32-S3-BOX | `WILLOW_HW_ESP32_S3_BOX` | `CONFIG_ESP32_S3_BOX_BOARD` |
| ESP32-S3-BOX-Lite | `WILLOW_HW_ESP32_S3_BOX_LITE` | `CONFIG_ESP32_S3_BOX_LITE_BOARD` |
| ESP32-S3-BOX-3 | `WILLOW_HW_ESP32_S3_BOX_3` | `CONFIG_ESP32_S3_BOX_3_BOARD` |
| Unsupported | `WILLOW_HW_UNSUPPORTED` | Default fallback |

### Hardware Detection Flow

```mermaid
flowchart TD
    A["init_system()"] --> B["set_hw_type()"]
    B --> C{"CONFIG_ESP32_S3_BOX_BOARD"}
    B --> D{"CONFIG_ESP32_S3_BOX_LITE_BOARD"}
    B --> E{"CONFIG_ESP32_S3_BOX_3_BOARD"}
    
    C -->|true| F["hw_type = WILLOW_HW_ESP32_S3_BOX"]
    D -->|true| G["hw_type = WILLOW_HW_ESP32_S3_BOX_LITE"]
    E -->|true| H["hw_type = WILLOW_HW_ESP32_S3_BOX_3"]
    
    C -->|false| I["Check next config"]
    D -->|false| I
    E -->|false| J["hw_type = WILLOW_HW_UNSUPPORTED"]
    
    F --> K["ESP_LOGD hardware type"]
    G --> K
    H --> K
    J --> K
```

The `str_hw_type()` function provides human-readable hardware type names for logging and display purposes, mapping hardware type IDs to descriptive strings.

**Sources:** [main/system.c:16-45](), [main/system.h:3-9]()

## System State Management

Willow tracks system initialization progress through a state machine that ensures components are initialized in the correct order and dependencies are satisfied.

### System State Enumeration

The system defines initialization states in the `willow_state` enumeration:

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT: "System startup"
    STATE_INIT --> STATE_NVS_OK: "NVS initialized"
    STATE_NVS_OK --> STATE_CONFIG_OK: "Configuration loaded"
    STATE_CONFIG_OK --> STATE_READY: "All components ready"
    STATE_READY --> [*]: "System operational"
```

| State | Purpose | Prerequisites |
|-------|---------|---------------|
| `STATE_INIT` | Initial state after boot | Hardware detection complete |
| `STATE_NVS_OK` | Non-volatile storage ready | NVS partition accessible |
| `STATE_CONFIG_OK` | Configuration validated | Config files parsed successfully |
| `STATE_READY` | System fully operational | All components initialized |

**Sources:** [main/system.h:11-16]()

## System Initialization

The `init_system()` function orchestrates core system initialization, establishing fundamental services required by other components.

### Initialization Sequence

```mermaid
flowchart TD
    A["init_system()"] --> B["set_hw_type()"]
    B --> C["init_i2c()"]
    C --> D["init_ev_loop()"]
    D --> E["ESP_ERROR_CHECK"]
    E --> F["System Ready"]
    
    B --> B1["Detect hardware variant"]
    B1 --> B2["Set global hw_type"]
    B2 --> B3["Log hardware type"]
    
    C --> C1["Configure I2C master mode"]
    C1 --> C2["Set pullup resistors"]
    C2 --> C3["Create I2C bus handle"]
    
    D --> D1["esp_event_loop_create_default()"]
    D1 --> D2{"Success?"}
    D2 -->|No| D3["ESP_LOGE error log"]
    D2 -->|Yes| E
```

The initialization function performs three critical operations:
1. **Hardware Detection**: Identifies the specific ESP32-S3 variant being used
2. **I2C Bus Setup**: Initializes the I2C master bus for peripheral communication
3. **Event Loop Creation**: Establishes the default ESP-IDF event loop for system events

**Sources:** [main/system.c:56-61]()

## Restart Management

The system provides controlled restart functionality with randomized delays to prevent synchronized restarts in multi-device deployments.

### Delayed Restart Implementation

```mermaid
sequenceDiagram
    participant App as "Application"
    participant System as "restart_delayed()"
    participant Random as "esp_random()"
    participant LVGL as "LVGL Display"
    participant ESP as "esp_restart()"
    
    App->>System: "restart_delayed()"
    System->>Random: "esp_random() % 9"
    Random-->>System: "delay value"
    
    Note over System: "Clamp delay to 3-6 seconds"
    
    System->>System: "ESP_LOGI restart message"
    System->>LVGL: "lvgl_port_lock()"
    LVGL-->>System: "Lock acquired"
    System->>LVGL: "lv_label_set_text_fmt()"
    System->>LVGL: "lv_obj_clear_flag(hidden)"
    System->>LVGL: "lvgl_port_unlock()"
    
    System->>System: "vTaskDelay(delay)"
    Note over System: "Wait 3-6 seconds"
    System->>ESP: "esp_restart()"
```

The restart mechanism includes several safety features:
- **Random Delay**: Prevents simultaneous restarts across multiple devices
- **Display Notification**: Shows countdown to user via LVGL interface
- **Thread Safety**: Uses LVGL port locking for safe UI updates
- **Global Flag**: Sets `restarting` volatile boolean for other components

**Sources:** [main/system.c:63-83](), [main/system.h:22]()

## I2C Bus Management

The system initializes and manages the I2C bus used for peripheral communication, including touch controllers, sensors, and other integrated circuits.

### I2C Configuration

```mermaid
flowchart LR
    A["init_i2c()"] --> B["i2c_config_t setup"]
    B --> C["get_i2c_pins()"]
    C --> D["i2c_bus_create()"]
    D --> E["hdl_i2c_bus global handle"]
    
    B --> B1["I2C_MODE_MASTER"]
    B --> B2["GPIO_PULLUP_ENABLE"]
    B --> B3["100kHz clock speed"]
    
    C --> C1["Board-specific pin mapping"]
    C1 --> C2["I2C_NUM_0 port"]
```

The I2C initialization configures:
- **Master Mode**: ESP32-S3 acts as I2C bus master
- **Pull-up Resistors**: Enables internal pull-ups on SDA/SCL lines
- **Clock Speed**: 100kHz standard I2C speed
- **Pin Assignment**: Board-specific pin mapping via `get_i2c_pins()`

The global `hdl_i2c_bus` handle provides access to other components requiring I2C communication.

**Sources:** [main/i2c.c:10-24](), [main/i2c.h:1-5]()

## Build-time System Configuration

System behavior is heavily influenced by build-time configuration parameters defined in `sdkconfig.defaults`. Key system-level configurations include:

### Performance and Memory Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240` | 240MHz | Maximum CPU frequency |
| `CONFIG_COMPILER_OPTIMIZATION_PERF` | Enabled | Performance optimization |
| `CONFIG_ESP32S3_DATA_CACHE_64KB` | 64KB | Larger data cache |
| `CONFIG_SPIRAM` | Enabled | External PSRAM support |
| `CONFIG_SPIRAM_MODE_OCT` | Enabled | Octal SPI RAM mode |

### System Monitoring and Reliability

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `CONFIG_ESP_TASK_WDT_PANIC` | Enabled | Task watchdog panic on timeout |
| `CONFIG_ESP_TASK_WDT_TIMEOUT_S` | 10 seconds | Watchdog timeout period |
| `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` | Enabled | OTA rollback support |
| `CONFIG_FREERTOS_HZ` | 1000 | 1ms tick resolution |

### Hardware-specific Settings

The build system automatically selects hardware-specific configurations:
- `CONFIG_ESP32_S3_BOX_3_BOARD`: Enables ESP32-S3-BOX-3 support
- `CONFIG_ESPTOOLPY_FLASHSIZE_16MB`: 16MB flash memory
- `CONFIG_PARTITION_TABLE_CUSTOM`: Custom partition layout

**Sources:** [sdkconfig.defaults:1-136]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/config.c](main/config.c)
- [main/config.h](main/config.h)
- [main/shared.h](main/shared.h)

</details>



This document covers Willow's runtime configuration system, which manages device settings through JSON-based configuration files stored in SPIFFS. The system provides dynamic configuration updates, validation, and persistence across device restarts.

For build-time configuration options and device customization, see [Configuration System](#2.3). For storage system details, see [System Management](#3.2).

## Purpose and Architecture

Willow's configuration management system handles runtime device settings through a centralized JSON configuration file stored at `/spiffs/user/config/willow.json`. The system provides type-safe access to configuration values with fallback to default settings, supports dynamic configuration updates from external sources like WAS (Willow Application Server), and ensures configuration persistence across system restarts.

### Configuration Flow Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        WAS_SERVER["WAS Server<br/>Remote Config"]
        LOCAL_FILE["willow.json<br/>/spiffs/user/config/"]
        DEFAULTS["Default Values<br/>shared.h"]
    end
    
    subgraph "Configuration Management"
        CONFIG_READ["config_read()<br/>File I/O"]
        CONFIG_PARSE["config_parse()<br/>JSON Parsing"]
        WC_GLOBAL["wc<br/>Global cJSON Object"]
        CONFIG_VALID["config_valid<br/>Validation Flag"]
    end
    
    subgraph "Access Interface"
        GET_BOOL["config_get_bool()"]
        GET_CHAR["config_get_char()"]
        GET_INT["config_get_int()"]
    end
    
    subgraph "Application Components"
        AUDIO_SYS["Audio System"]
        NETWORK_SYS["Network System"]
        DISPLAY_SYS["Display System"]
        WAS_CLIENT["WAS Client"]
    end
    
    subgraph "Update Process"
        CONFIG_WRITE["config_write()<br/>Atomic Update"]
        SYSTEM_RESTART["restart_delayed()<br/>System Restart"]
    end
    
    WAS_SERVER --> CONFIG_WRITE
    LOCAL_FILE --> CONFIG_READ
    CONFIG_READ --> CONFIG_PARSE
    CONFIG_PARSE --> WC_GLOBAL
    CONFIG_PARSE --> CONFIG_VALID
    
    WC_GLOBAL --> GET_BOOL
    WC_GLOBAL --> GET_CHAR
    WC_GLOBAL --> GET_INT
    
    DEFAULTS --> GET_BOOL
    DEFAULTS --> GET_CHAR
    DEFAULTS --> GET_INT
    
    GET_BOOL --> AUDIO_SYS
    GET_CHAR --> NETWORK_SYS
    GET_INT --> DISPLAY_SYS
    GET_BOOL --> WAS_CLIENT
    
    CONFIG_WRITE --> LOCAL_FILE
    CONFIG_WRITE --> SYSTEM_RESTART
```

Sources: [main/config.c:1-162](), [main/config.h:1-10](), [main/shared.h:1-5]()

## Configuration Storage and File Management

The configuration system uses SPIFFS (SPI Flash File System) to store the JSON configuration file at `/spiffs/user/config/willow.json`. The `config_read()` function handles file operations with proper error handling and logging.

### File Reading Process

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant CONFIG as "config_read()"
    participant FS as "SPIFFS"
    participant FILE as "willow.json"
    
    APP->>CONFIG: "Request configuration"
    CONFIG->>FS: "stat(CONFIG_PATH)"
    
    alt File exists
        FS->>CONFIG: "File stats"
        CONFIG->>FILE: "fopen(CONFIG_PATH, 'r')"
        FILE->>CONFIG: "File handle"
        CONFIG->>FILE: "fread(buffer, size)"
        FILE->>CONFIG: "JSON content"
        CONFIG->>FILE: "fclose()"
        CONFIG->>APP: "Return JSON string"
    else File not found
        FS->>CONFIG: "ENOENT error"
        CONFIG->>APP: "Return NULL"
        Note over APP: "Config will be requested from WAS"
    end
```

The system checks for file existence using `stat()` before attempting to read, providing informative logging when the configuration file is missing. If the file doesn't exist, the system logs that configuration will be requested from the WAS server.

Sources: [main/config.c:30-62]()

## JSON Parsing and Validation

Configuration parsing uses the cJSON library to convert the JSON string into a structured object stored in the global `wc` variable. The `config_parse()` function handles JSON parsing errors and sets the `config_valid` flag to indicate successful parsing.

### Configuration Data Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `wc` | `cJSON*` | Global parsed configuration object |
| `config_valid` | `bool` | Indicates successful configuration parsing |
| `CONFIG_PATH` | `#define` | File path constant `/spiffs/user/config/willow.json` |

The parsing process includes comprehensive error handling with detailed logging of parsing failures, making debugging configuration issues straightforward.

Sources: [main/config.c:103-130](), [main/config.h:3-4]()

## Configuration Access Interface

The system provides type-safe accessor functions that retrieve configuration values with automatic fallback to default values. Each accessor function validates the JSON data type before returning values.

### Type-Safe Configuration Access

```mermaid
graph LR
    subgraph "Accessor Functions"
        GET_BOOL["config_get_bool()<br/>Boolean Values"]
        GET_CHAR["config_get_char()<br/>String Values"]
        GET_INT["config_get_int()<br/>Integer Values"]
    end
    
    subgraph "JSON Validation"
        IS_BOOL["cJSON_IsBool()"]
        IS_STRING["cJSON_IsString()"]
        IS_NUMBER["cJSON_IsNumber()"]
    end
    
    subgraph "Default Values"
        DEFAULT_BOOL["default_value param"]
        DEFAULT_CHAR["default_value param"]
        DEFAULT_INT["default_value param"]
        SHARED_DEFAULTS["shared.h constants"]
    end
    
    subgraph "Global Config"
        WC_OBJECT["wc cJSON object"]
        GET_ITEM["cJSON_GetObjectItemCaseSensitive()"]
    end
    
    GET_BOOL --> GET_ITEM
    GET_CHAR --> GET_ITEM
    GET_INT --> GET_ITEM
    
    GET_ITEM --> WC_OBJECT
    
    GET_BOOL --> IS_BOOL
    GET_CHAR --> IS_STRING
    GET_INT --> IS_NUMBER
    
    IS_BOOL --> DEFAULT_BOOL
    IS_STRING --> DEFAULT_CHAR
    IS_NUMBER --> DEFAULT_INT
    
    SHARED_DEFAULTS --> DEFAULT_BOOL
    SHARED_DEFAULTS --> DEFAULT_CHAR
    SHARED_DEFAULTS --> DEFAULT_INT
```

### Configuration Value Types

| Function | Return Type | JSON Validation | Default Handling |
|----------|-------------|-----------------|------------------|
| `config_get_bool()` | `bool` | `cJSON_IsBool()` | Returns parameter default |
| `config_get_char()` | `char*` | `cJSON_IsString()` | `strndup()` of default |
| `config_get_int()` | `int` | `cJSON_IsNumber()` | Returns parameter default |

Each function performs case-sensitive key lookup using `cJSON_GetObjectItemCaseSensitive()` and includes debug logging of retrieved values.

Sources: [main/config.c:64-101]()

## Configuration Update and System Restart

The `config_write()` function handles atomic configuration updates by writing new JSON data to the configuration file and triggering a system restart. This ensures all components reload with the new configuration values.

### Update Process Flow

```mermaid
sequenceDiagram
    participant EXT as "External Source<br/>(WAS Server)"
    participant CONFIG as "config_write()"
    participant SUBSYSTEMS as "Subsystems"
    participant UI as "LVGL Display"
    participant SYSTEM as "System Control"
    
    EXT->>CONFIG: "New JSON config data"
    CONFIG->>SUBSYSTEMS: "deinit_was()"
    CONFIG->>SUBSYSTEMS: "deinit_audio()"
    CONFIG->>SUBSYSTEMS: "deinit_hass()"
    
    CONFIG->>CONFIG: "fopen(CONFIG_PATH, 'w')"
    CONFIG->>CONFIG: "fputs(data, file)"
    CONFIG->>CONFIG: "fclose()"
    
    CONFIG->>UI: "Update display labels"
    Note over UI: "Configuration Updated"
    CONFIG->>UI: "Hide other labels"
    CONFIG->>UI: "Reset display timer"
    CONFIG->>UI: "Enable backlight"
    
    CONFIG->>SYSTEM: "restart_delayed()"
    Note over SYSTEM: "System restart initiated"
```

The update process includes:
1. **Subsystem Deinitialization**: Cleanly shuts down WAS, audio, and Home Assistant connections
2. **Atomic File Write**: Writes new configuration data to the file system
3. **UI Feedback**: Updates the display to show "Configuration Updated" message
4. **System Restart**: Triggers a delayed restart to apply new configuration

Sources: [main/config.c:132-161]()

## Default Configuration Values

The system maintains default configuration values in `shared.h` to ensure proper fallback behavior when configuration keys are missing or invalid.

### Default Value Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `DEFAULT_COMMAND_ENDPOINT` | `"Home Assistant"` | Default automation endpoint |
| `DEFAULT_MIC_GAIN` | `14` | Default microphone gain level |
| `DEFAULT_SPEECH_REC_MODE` | `"WIS"` | Default speech recognition mode |
| `DEFAULT_WAS_MODE` | `false` | Default WAS connection mode |

These constants are used throughout the system when calling configuration accessor functions, ensuring consistent behavior even when configuration files are missing or corrupted.

Sources: [main/shared.h:1-5]()

## Error Handling and Logging

The configuration system implements comprehensive error handling with detailed logging at multiple levels:

- **File System Errors**: Handles missing files, permission issues, and I/O failures
- **JSON Parsing Errors**: Provides specific error locations using `cJSON_GetErrorPtr()`
- **Type Validation**: Logs warnings for type mismatches with automatic fallback
- **Debug Logging**: All configuration retrievals are logged at debug level

The system uses the ESP-IDF logging framework with the tag `"WILLOW/CONFIG"` for easy filtering and debugging of configuration-related issues.

Sources: [main/config.c:25](), [main/config.c:35-41](), [main/config.c:114-118]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/audio.c](main/audio.c)
- [main/audio.h](main/audio.h)
- [speech_commands/generate_commands.py](speech_commands/generate_commands.py)
- [utils.sh](utils.sh)

</details>



## Purpose and Scope

The Audio System is the core component responsible for audio capture, processing, speech recognition, and audio playback in Willow. This document covers the audio processing pipeline, wake word detection, speech recognition modes, audio input/output management, and integration with external speech services.

For network communication with speech recognition services, see [WAS Integration](#6.2) and [External Endpoints](#6.3). For user interface audio feedback, see [User Interface](#5). For hardware-specific audio configurations, see [Hardware and Peripherals](#7).

## Audio System Architecture

The Willow audio system is built around ESP-ADF (Audio Development Framework) and provides a comprehensive audio processing pipeline that handles both local and cloud-based speech recognition.

### Audio System Component Overview

```mermaid
graph TB
    subgraph "Audio Input Layer"
        MIC["Microphone Input"]
        I2S_IN["I2S Input Stream<br/>hdl_ae_is"]
        ADC_HAL["Audio ADC HAL<br/>hdl_aha"]
    end
    
    subgraph "Audio Processing Pipeline"
        AFE["Acoustic Front End<br/>afe_config_t"]
        VAD["Voice Activity Detection"]
        AEC["Acoustic Echo Cancellation"]
        BSS["Beam Source Separation"]
        WW_DET["Wake Word Detection<br/>wakenet_mode"]
    end
    
    subgraph "Speech Recognition"
        MULTINET["Local Multinet<br/>recorder_sr_cfg_t"]
        WIS_CLIENT["WIS Cloud Recognition<br/>hdl_ae_hs"]
        AUDIO_REC["Audio Recorder<br/>hdl_ar"]
    end
    
    subgraph "Audio Pipeline Management"
        PIPELINE_IN["Input Pipeline<br/>hdl_ap"]
        PIPELINE_API["API Pipeline<br/>hdl_ap_to_api"]
        RAW_STREAM["Raw Stream<br/>hdl_ae_rs_from_i2s"]
        HTTP_STREAM["HTTP Stream<br/>hdl_ae_hs"]
    end
    
    subgraph "Audio Output Layer"
        ESP_AUDIO["ESP Audio<br/>hdl_ea"]
        TTS_PLAYER["TTS Audio Player"]
        CHIME_PLAYER["Audio Chimes"]
        I2S_OUT["I2S Output Stream"]
        CODEC_HAL["Audio Codec HAL<br/>hdl_ahc"]
        SPEAKER["Speaker Output"]
    end
    
    subgraph "Control & Configuration"
        AUDIO_MGR["Audio Manager<br/>cb_ar_event"]
        CONFIG["Audio Configuration<br/>audio.h"]
        RESPONSE_MGR["Audio Response<br/>willow_audio_response"]
    end
    
    MIC --> I2S_IN
    I2S_IN --> ADC_HAL
    ADC_HAL --> AFE
    AFE --> VAD
    AFE --> AEC
    AFE --> BSS
    AFE --> WW_DET
    
    WW_DET --> AUDIO_REC
    AUDIO_REC --> MULTINET
    AUDIO_REC --> WIS_CLIENT
    
    AUDIO_REC --> PIPELINE_IN
    PIPELINE_IN --> RAW_STREAM
    RAW_STREAM --> PIPELINE_API
    PIPELINE_API --> HTTP_STREAM
    
    ESP_AUDIO --> TTS_PLAYER
    ESP_AUDIO --> CHIME_PLAYER
    TTS_PLAYER --> I2S_OUT
    CHIME_PLAYER --> I2S_OUT
    I2S_OUT --> CODEC_HAL
    CODEC_HAL --> SPEAKER
    
    AUDIO_MGR --> CONFIG
    CONFIG --> RESPONSE_MGR
    AUDIO_MGR --> ESP_AUDIO
    AUDIO_MGR --> AUDIO_REC
```

Sources: [main/audio.c:1-1122](), [main/audio.h:1-29]()

## Audio Processing Pipeline

The audio processing pipeline transforms raw microphone input through multiple stages before reaching speech recognition or playback systems.

### Audio Data Flow Pipeline

```mermaid
sequenceDiagram
    participant MIC as "Microphone"
    participant I2S as "i2s_stream_init"
    participant RAW as "raw_stream_init"
    participant AFE as "feed_afe"
    participant SR as "recorder_sr_create"
    participant WIS as "HTTP Stream"
    participant RESP as "cb_ar_event"
    
    Note over MIC,RESP: Audio Capture & Processing Flow
    
    MIC->>I2S: Raw audio data
    I2S->>RAW: PCM audio stream
    RAW->>AFE: 16-bit PCM @ 16kHz
    
    Note over AFE: AEC, BSS, VAD processing
    
    AFE->>SR: Processed audio
    SR->>SR: Wake word detection
    
    alt Wake Word Detected
        SR->>RESP: AUDIO_REC_WAKEUP_START
        RESP->>RAW: Start recording
        RAW->>WIS: Stream to cloud
        WIS->>RESP: Recognition result
    end
    
    alt Voice Activity End
        SR->>RESP: AUDIO_REC_VAD_END
        RESP->>WIS: Stop streaming
    end
    
    alt Local Command (Multinet)
        SR->>RESP: AUDIO_REC_COMMAND_DECT
        RESP->>RESP: Process locally
    end
```

Sources: [main/audio.c:512-519](), [main/audio.c:710-931](), [main/audio.c:366-510]()

### Audio Input Configuration

The audio input system is configured through multiple components:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `i2s_stream_cfg_t` | 44.1kHz capture, 16-bit depth | Raw audio capture from microphone |
| `afe_config_t` | 16kHz processing, 2-mic + 1-ref | Acoustic front-end processing |
| `recorder_sr_cfg_t` | Wake word models, language settings | Speech recognition configuration |
| `audio_rec_cfg_t` | VAD timeouts, callback handlers | Audio recording control |

The system supports multiple wake words including "Hi ESP", "Alexa", and "Hi Lexin" through configurable wake word models.

Sources: [main/audio.c:721-768](), [main/audio.c:802-826](), [main/audio.c:831-850]()

## Speech Recognition System

Willow supports two speech recognition modes: local Multinet processing and cloud-based WIS (Willow Inference Server) recognition.

### Speech Recognition Mode Selection

```mermaid
graph TD
    START["Speech Recognition Start"]
    CONFIG["speech_rec_mode config"]
    
    MULTINET_CHECK{"Mode == 'Multinet'?"}
    WIS_CHECK{"Mode == 'WIS'?"}
    
    MULTINET_INIT["Initialize Multinet<br/>cfg_srr.multinet_init = true"]
    WIS_INIT["Initialize WIS Client<br/>init_ap_to_api()"]
    
    LOCAL_PROC["Local Command Processing<br/>lookup_cmd_multinet()"]
    CLOUD_PROC["Cloud Recognition<br/>HTTP streaming to WIS"]
    
    ENDPOINT_SEND["Send to configured endpoint<br/>was_send_endpoint()"]
    
    START --> CONFIG
    CONFIG --> MULTINET_CHECK
    CONFIG --> WIS_CHECK
    
    MULTINET_CHECK -->|Yes| MULTINET_INIT
    WIS_CHECK -->|Yes| WIS_INIT
    
    MULTINET_INIT --> LOCAL_PROC
    WIS_INIT --> CLOUD_PROC
    
    LOCAL_PROC --> ENDPOINT_SEND
    CLOUD_PROC --> ENDPOINT_SEND
```

Sources: [main/audio.c:389-398](), [main/audio.c:437-442](), [main/audio.c:851-873]()

### Wake Word Detection Events

The audio recorder generates several key events handled by `cb_ar_event`:

| Event Type | Handler Action | Description |
|------------|----------------|-------------|
| `AUDIO_REC_WAKEUP_START` | Start recording session | Wake word detected, begin listening |
| `AUDIO_REC_VAD_START` | Begin speech recognition | Voice activity detected |
| `AUDIO_REC_VAD_END` | Stop recording | End of speech detected |
| `AUDIO_REC_WAKEUP_END` | Clean up session | Wake word session complete |
| `AUDIO_REC_COMMAND_DECT` | Process local command | Multinet command recognized |

Sources: [main/audio.c:374-507]()

### Cloud Recognition Pipeline

For WIS-based recognition, audio is streamed in real-time to the configured server:

```mermaid
graph LR
    RECORD["Audio Recording<br/>audio_recorder_data_read"]
    ENCODE["Audio Encoding<br/>AMR-WB/WAV/PCM"]
    STREAM["HTTP Chunked Stream<br/>hdl_ev_hs_to_api"]
    WIS["WIS Server<br/>wis_url"]
    PARSE["Response Parsing<br/>cJSON_Parse"]
    
    RECORD --> ENCODE
    ENCODE --> STREAM
    STREAM --> WIS
    WIS --> PARSE
    PARSE --> ENDPOINT["Endpoint Processing"]
```

The HTTP streaming uses chunked encoding with configurable audio codecs and includes authentication headers.

Sources: [main/audio.c:521-670](), [main/audio.c:672-708](), [main/audio.c:933-1000]()

## Audio Output and Response System

The audio output system handles playback of TTS responses, audio chimes, and error notifications through the ESP Audio framework.

### Audio Response Configuration

The `willow_audio_response` structure provides configurable response handlers:

```c
struct willow_audio_response {
    void (*fn_err)(void *data);
    void (*fn_ok)(void *data);
};
```

Response types are configured via `audio_response_type`:
- **None**: No audio feedback (`noop` functions)
- **Chimes**: Play success/error audio files from SPIFFS
- **TTS**: Use WIS TTS service for spoken responses

Sources: [main/audio.c:172-186](), [main/audio.h:6-9]()

### ESP Audio Framework Integration

The ESP Audio system (`hdl_ea`) manages audio playback with support for multiple codecs:

| Codec Support | Configuration | Usage |
|---------------|---------------|-------|
| AAC, MP3, WAV, FLAC | `DEFAULT_ESP_*_DECODER_CONFIG()` | General audio playback |
| HTTP streaming | `http_stream_cfg_t` | TTS from remote servers |
| SPIFFS files | `spiffs_stream_cfg_t` | Local audio chimes |
| I2S output | `i2s_stream_cfg_t` | Hardware audio output |

Sources: [main/audio.c:237-364]()

## Hardware Audio Management

### Audio Hardware Abstraction Layer

The system uses ESP-ADF's audio HAL for hardware abstraction:

- **ADC Handle** (`hdl_aha`): Manages microphone input and gain control
- **Codec Handle** (`hdl_ahc`): Controls speaker output and volume
- **Power Amplifier**: GPIO-controlled PA enable/disable

Volume control is implemented through `volume_set()` with configurable default levels.

Sources: [main/audio.c:1002-1008](), [main/audio.c:1010-1026](), [main/audio.c:1028-1055]()

### Audio System Lifecycle

The audio system follows a structured initialization and cleanup process:

```mermaid
graph TD
    INIT_START["init_audio()"]
    MUTE_CHECK["check_mute()"]
    CODEC_INIT["audio_board_codec_init()"]
    ESP_AUDIO["init_esp_audio()"]
    ADC_INIT["init_adc()"]
    RESPONSE_INIT["init_audio_response()"]
    PIPELINE_INIT["init_ap_to_api()"]
    RECORDER_START["start_rec()"]
    THREAD_START["audio_thread_create()"]
    
    CLEANUP["deinit_audio()"]
    RECORDER_CLEANUP["audio_recorder_destroy()"]
    PIPELINE_CLEANUP["audio_pipeline_terminate()"]
    ESP_CLEANUP["esp_audio_destroy()"]
    
    INIT_START --> MUTE_CHECK
    MUTE_CHECK --> CODEC_INIT
    CODEC_INIT --> ESP_AUDIO
    ESP_AUDIO --> ADC_INIT
    ADC_INIT --> RESPONSE_INIT
    RESPONSE_INIT --> PIPELINE_INIT
    PIPELINE_INIT --> RECORDER_START
    RECORDER_START --> THREAD_START
    
    CLEANUP --> RECORDER_CLEANUP
    RECORDER_CLEANUP --> PIPELINE_CLEANUP
    PIPELINE_CLEANUP --> ESP_CLEANUP
```

Sources: [main/audio.c:1028-1096](), [main/audio.c:1098-1121]()

## Configuration Integration

The audio system integrates with Willow's configuration system for runtime behavior control:

| Configuration Key | Default | Purpose |
|-------------------|---------|---------|
| `speech_rec_mode` | "WIS" | Local vs cloud recognition |
| `wake_word` | "hiesp" | Wake word selection |
| `wake_mode` | "2CH_90" | Wake detection sensitivity |
| `audio_codec` | "PCM" | Streaming audio format |
| `speaker_volume` | 60 | Output volume level |
| `mic_gain` | Configurable | Input sensitivity |
| `vad_timeout` | 300ms | Voice activity timeout |

Sources: [main/audio.c:49-61](), [main/config.h]() referenced throughout

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/audio.c](main/audio.c)
- [main/audio.h](main/audio.h)

</details>



This document covers Willow's audio processing pipeline, including audio capture, digital signal processing, voice activity detection, and audio output. The pipeline handles microphone input through I2S streams, processes audio through the Acoustic Front End (AFE) for echo cancellation and noise suppression, performs wake word detection, and manages audio playback for responses and chimes.

For speech recognition processing and WIS server communication, see [Speech Recognition](#4.2). For audio output and TTS integration details, see [Audio Output and TTS](#4.3).

## Architecture Overview

The audio processing pipeline consists of three main subsystems: input capture, digital signal processing, and output playback. The system uses ESP-ADF (Audio Development Framework) components to create audio pipelines that process audio streams through various elements.

**Audio Processing Pipeline Architecture**
```mermaid
graph TB
    subgraph "Audio Input"
        MIC["Microphone"]
        I2S_IN["i2s_stream_reader<br/>(hdl_ae_is)"]
        RAW_IN["raw_stream_reader<br/>(hdl_ae_rs_from_i2s)"]
    end
    
    subgraph "AFE Processing"
        AFE["Acoustic Front End<br/>(recorder_sr)"]
        AEC["AEC - Echo Cancellation"]
        BSS["BSS - Beam Steering"]
        VAD["VAD - Voice Activity Detection"]
        WAKE["Wake Word Detection"]
    end
    
    subgraph "Audio Output"
        ESP_AUDIO["esp_audio<br/>(hdl_ea)"]
        HTTP_STREAM["http_stream"]
        SPIFFS_STREAM["spiffs_stream"]
        I2S_OUT["i2s_stream_writer"]
        SPEAKER["Speaker + PA"]
    end
    
    subgraph "API Streaming"
        RAW_API["raw_stream_writer_to_api<br/>(hdl_ae_rs_to_api)"]
        HTTP_API["http_stream_writer<br/>(hdl_ae_hs)"]
    end
    
    MIC --> I2S_IN
    I2S_IN --> RAW_IN
    RAW_IN --> AFE
    AFE --> AEC
    AFE --> BSS
    AFE --> VAD
    AFE --> WAKE
    
    AFE --> RAW_API
    RAW_API --> HTTP_API
    
    HTTP_STREAM --> ESP_AUDIO
    SPIFFS_STREAM --> ESP_AUDIO
    ESP_AUDIO --> I2S_OUT
    I2S_OUT --> SPEAKER
```

Sources: [main/audio.c:1-1122]()

## Audio Input Pipeline

The audio input pipeline captures microphone data through I2S and processes it through multiple stages. The pipeline is initialized in the `start_rec()` function and uses two main audio pipelines: `hdl_ap` for local processing and `hdl_ap_to_api` for streaming to external services.

### I2S Stream Configuration

The I2S input stream is configured for 44.1kHz capture but resampled to 16kHz for processing:

| Parameter | Value | Purpose |
|---|---|---|
| Sample Rate | 44100 Hz (input) / 16000 Hz (processing) | High-quality capture, standard SR rate |
| Bit Width | 16-bit data, 32-bit slot | Efficient processing with padding |
| Channels | 2 (stereo) | Supports beamforming algorithms |
| Buffer Size | 8KB | Balanced latency and stability |
| DMA Descriptors | 3 | Triple buffering for smooth streaming |

The I2S configuration is set up in the `i2s_stream_cfg_t` structure with specific GPIO mappings and clock settings optimized for the target hardware.

**I2S Audio Capture Flow**
```mermaid
graph LR
    MIC1["Microphone 1"]
    MIC2["Microphone 2"] 
    I2S_CONFIG["i2s_stream_cfg_t<br/>44.1kHz, 16-bit, Stereo"]
    I2S_STREAM["i2s_stream_init()<br/>(hdl_ae_is)"]
    RAW_STREAM["raw_stream_init()<br/>(hdl_ae_rs_from_i2s)"]
    AFE_FEED["feed_afe()<br/>Callback Function"]
    
    MIC1 --> I2S_CONFIG
    MIC2 --> I2S_CONFIG
    I2S_CONFIG --> I2S_STREAM
    I2S_STREAM --> RAW_STREAM
    RAW_STREAM --> AFE_FEED
```

Sources: [main/audio.c:721-783](), [main/audio.c:512-519]()

## Acoustic Front End (AFE) Processing

The AFE system provides advanced audio processing including Acoustic Echo Cancellation (AEC), Beam Steering and Suppression (BSS), Voice Activity Detection (VAD), and wake word detection. The AFE is configured through the `afe_config_t` structure and integrated with the speech recognition system.

### AFE Configuration Parameters

| Component | Configuration | Default Value |
|---|---|---|
| AEC (Echo Cancellation) | `aec_init` | `true` |
| BSS (Beam Steering) | `se_init` | `true` | 
| VAD (Voice Activity) | `vad_mode` | `3` |
| Wake Word Detection | `wakenet_mode` | `DET_MODE_2CH_90` |
| Memory Allocation | `memory_alloc_mode` | `AFE_MEMORY_ALLOC_MORE_PSRAM` |
| Performance Mode | `afe_mode` | `SR_MODE_HIGH_PERF` |

The AFE processes 3-channel audio (2 microphones + 1 reference) at 16kHz with configurable sensitivity modes for wake word detection ranging from 90% to 95% confidence levels.

### Voice Activity Detection

VAD operates continuously to detect speech segments and trigger recording sessions. The system supports multiple VAD timeout configurations and integrates with the session management timer:

```mermaid
graph TB
    AUDIO_IN["Audio Input Stream"]
    VAD_PROC["VAD Processing<br/>(vad_mode: 0-3)"]
    VAD_START["AUDIO_REC_VAD_START"]
    VAD_END["AUDIO_REC_VAD_END"]
    SESS_TIMER["Session Timer<br/>(hdl_sess_timer)"]
    REC_START["Recording Start<br/>(MSG_START/MSG_START_LOCAL)"]
    
    AUDIO_IN --> VAD_PROC
    VAD_PROC --> VAD_START
    VAD_PROC --> VAD_END
    VAD_START --> REC_START
    VAD_START --> SESS_TIMER
    VAD_END --> SESS_TIMER
```

Sources: [main/audio.c:802-826](), [main/audio.c:375-380](), [main/audio.c:898-930]()

## Audio Output Pipeline

The audio output system uses ESP Audio framework to handle multiple audio sources and formats. The `hdl_ea` handle manages playback through a unified interface supporting HTTP streams, SPIFFS files, and various audio codecs.

### Supported Audio Formats

The system initializes multiple decoders for comprehensive format support:

| Format | Decoder | Use Case |
|---|---|---|
| WAV | `DEFAULT_ESP_WAV_DECODER_CONFIG()` | Local chimes, TTS responses |
| MP3 | `DEFAULT_ESP_MP3_DECODER_CONFIG()` | Music/audio content |
| FLAC | `DEFAULT_ESP_FLAC_DECODER_CONFIG()` | High-quality audio |
| AAC/M4A | `DEFAULT_ESP_AAC_DECODER_CONFIG()` | Streaming audio |
| AMR-WB/NB | `DEFAULT_ESP_AMRWB_DECODER_CONFIG()` | Voice content |
| PCM | `DEFAULT_ESP_PCM_DECODER_CONFIG()` | Raw audio data |

### Audio Response System

The audio response system provides configurable feedback through the `willow_audio_response` structure:

```mermaid
graph LR
    RESPONSE_TYPE["audio_response_type<br/>Configuration"]
    CHIMES["Chimes Mode<br/>play_audio_err()<br/>play_audio_ok()"]
    TTS["TTS Mode<br/>play_audio_wis_tts()"]
    NONE["None Mode<br/>noop()"]
    
    SPIFFS_AUDIO["SPIFFS Audio Files<br/>error.wav, success.wav"]
    WIS_TTS["WIS TTS Server<br/>HTTP Stream"]
    
    RESPONSE_TYPE --> CHIMES
    RESPONSE_TYPE --> TTS  
    RESPONSE_TYPE --> NONE
    
    CHIMES --> SPIFFS_AUDIO
    TTS --> WIS_TTS
```

Sources: [main/audio.c:172-186](), [main/audio.c:280-308](), [main/audio.c:237-364]()

## Pipeline Data Flow

The complete audio processing pipeline coordinates multiple concurrent streams and processing stages through FreeRTOS queues and event callbacks.

**Complete Audio Data Flow**
```mermaid
graph TB
    subgraph "Input Processing"
        MIC_INPUT["Microphone Input"]
        I2S_CAPTURE["I2S Stream Capture<br/>(CODEC_ADC_I2S_PORT)"]
        RAW_BUFFER["Raw Stream Buffer<br/>(hdl_ae_rs_from_i2s)"]
    end
    
    subgraph "AFE & Detection"
        AFE_PROCESS["AFE Processing<br/>(recorder_sr_cfg_t)"]
        WAKE_DETECT["Wake Detection<br/>cb_ar_event()"]
        VAD_PROCESS["VAD Processing<br/>AUDIO_REC_VAD_START/END"]
    end
    
    subgraph "Recording & Streaming"
        QUEUE_REC["q_rec Queue<br/>(MSG_START/STOP)"]
        AT_READ["at_read() Task<br/>Audio Thread"]
        API_STREAM["API Stream Buffer<br/>(hdl_ae_rs_to_api)"]
        HTTP_POST["HTTP POST to WIS<br/>(hdl_ev_hs_to_api)"]
    end
    
    subgraph "Playback System"
        ESP_AUDIO_SYS["ESP Audio System<br/>(hdl_ea)"]
        VOLUME_CTRL["Volume Control<br/>audio_hal_set_volume()"]
        PA_ENABLE["PA Enable GPIO<br/>get_pa_enable_gpio()"]
        SPEAKER_OUT["Speaker Output"]
    end
    
    MIC_INPUT --> I2S_CAPTURE
    I2S_CAPTURE --> RAW_BUFFER
    RAW_BUFFER --> AFE_PROCESS
    AFE_PROCESS --> WAKE_DETECT
    AFE_PROCESS --> VAD_PROCESS
    
    WAKE_DETECT --> QUEUE_REC
    VAD_PROCESS --> QUEUE_REC
    QUEUE_REC --> AT_READ
    AT_READ --> API_STREAM
    API_STREAM --> HTTP_POST
    
    ESP_AUDIO_SYS --> VOLUME_CTRL
    VOLUME_CTRL --> PA_ENABLE
    PA_ENABLE --> SPEAKER_OUT
```

The `at_read()` task serves as the main audio processing thread, handling message queue events and coordinating between recording and API streaming states. The task uses a state machine approach with `MSG_START`, `MSG_START_LOCAL`, and `MSG_STOP` messages to control recording behavior.

Sources: [main/audio.c:933-1000](), [main/audio.c:366-510](), [main/audio.c:521-670]()

## Configuration and Initialization

The audio system initialization follows a specific sequence managed by the `init_audio()` function. The system checks hardware state, initializes codecs, configures pipelines, and starts processing threads.

### Initialization Sequence

| Step | Function | Purpose |
|---|---|---|
| 1 | `check_mute()` | Verify mute switch state |
| 2 | `audio_board_codec_init()` | Initialize DAC codec |
| 3 | `init_esp_audio()` | Setup ESP Audio framework |
| 4 | `init_adc()` | Configure ADC for microphone |
| 5 | `init_ap_to_api()` | Setup WIS streaming pipeline |
| 6 | `start_rec()` | Initialize recording pipeline |
| 7 | `audio_thread_create()` | Start audio processing thread |

### Hardware Configuration

The system supports multiple hardware configurations through conditional compilation and runtime detection:

```mermaid
graph TB
    BOARD_DETECT["Board Detection<br/>audio_board_*_init()"]
    ADC_CONFIG["ADC Configuration<br/>AUDIO_HAL_16K_SAMPLES<br/>AUDIO_HAL_BIT_LENGTH_32BITS"]
    CODEC_CONFIG["Codec Configuration<br/>AUDIO_HAL_MODE_SLAVE<br/>I2S_NORMAL format"]
    GPIO_CONFIG["GPIO Configuration<br/>PA Enable Pin<br/>Mute Switch Pin"]
    
    BOARD_DETECT --> ADC_CONFIG
    BOARD_DETECT --> CODEC_CONFIG
    ADC_CONFIG --> GPIO_CONFIG
    CODEC_CONFIG --> GPIO_CONFIG
```

The initialization process includes error handling and recovery mechanisms, with the ability to reinitialize the audio system if components fail during operation.

Sources: [main/audio.c:1028-1096](), [main/audio.c:1010-1026](), [main/audio.c:115-125]()

---

# Page: Speech Recognition

# Speech Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/audio.c](main/audio.c)
- [main/audio.h](main/audio.h)
- [speech_commands/generate_commands.py](speech_commands/generate_commands.py)
- [utils.sh](utils.sh)

</details>



This document covers Willow's speech recognition system, including wake word detection, local and cloud-based speech recognition modes, and the audio processing pipeline that enables voice command processing.

For information about the broader audio system including audio output and TTS, see [Audio Output and TTS](#4.3). For details about the underlying audio processing pipeline, see [Audio Processing Pipeline](#4.1).

## Architecture Overview

Willow's speech recognition system supports two primary modes: cloud-based recognition via the Willow Inference Server (WIS) and local recognition using ESP-SR's MultiNet. The system begins with wake word detection, which triggers the appropriate speech recognition mode based on configuration.

```mermaid
graph TB
    subgraph "Audio Input"
        MIC["Microphone Input"]
        I2S["I2S Stream Reader"]
    end
    
    subgraph "Audio Processing"
        AFE["Acoustic Front-End<br/>(AEC/BSS/VAD/WakeNet)"]
        WW["Wake Word Detection"]
    end
    
    subgraph "Speech Recognition Modes"
        WIS["WIS Mode<br/>(Cloud Recognition)"]
        MULTINET["Multinet Mode<br/>(Local Recognition)"]
    end
    
    subgraph "Output Processing"
        ENDPOINTS["Command Endpoints<br/>(WAS/HASS/REST/OpenHAB)"]
        UI["UI Feedback"]
        AUDIO_RESP["Audio Response"]
    end
    
    MIC --> I2S
    I2S --> AFE
    AFE --> WW
    WW --> WIS
    WW --> MULTINET
    WIS --> ENDPOINTS
    MULTINET --> ENDPOINTS
    ENDPOINTS --> UI
    ENDPOINTS --> AUDIO_RESP
```

Sources: [main/audio.c:366-510](), [main/audio.c:1028-1096]()

## Wake Word Detection

Wake word detection uses ESP-SR's WakeNet engine integrated through the Acoustic Front-End (AFE) processing. The system supports multiple wake words and detection sensitivity modes.

### Supported Wake Words

| Wake Word | Configuration Value | UI Display Text |
|-----------|-------------------|-----------------|
| Hi ESP | `hiesp` | "Say 'Hi ESP' to start!" |
| Alexa | `alexa` | "Say 'Alexa' to start!" |
| Hi Lexin | `hilexin` | "Say 'Hi Lexin' to start!" |

### Detection Modes

Wake word detection sensitivity is configurable through the `wake_mode` parameter:

| Mode | Description | ESP-SR Constant |
|------|-------------|-----------------|
| `2CH_90` | 2-channel, 90% sensitivity | `DET_MODE_2CH_90` |
| `2CH_95` | 2-channel, 95% sensitivity | `DET_MODE_2CH_95` |
| `1CH_90` | 1-channel, 90% sensitivity | `DET_MODE_90` |
| `1CH_95` | 1-channel, 95% sensitivity | `DET_MODE_95` |
| `3CH_90` | 3-channel, 90% sensitivity | `DET_MODE_3CH_90` |
| `3CH_95` | 3-channel, 95% sensitivity | `DET_MODE_3CH_95` |

Wake word detection triggers the `AUDIO_REC_WAKEUP_START` event in `cb_ar_event`, which initiates the configured speech recognition mode and updates the UI to indicate listening state.

Sources: [main/audio.c:785-800](), [main/audio.c:831-846](), [main/audio.c:420-463](), [main/audio.c:1061-1080]()

## Speech Recognition Modes

Willow supports two distinct speech recognition approaches, each optimized for different use cases and network conditions.

### WIS Mode (Cloud Recognition)

WIS mode streams audio to the Willow Inference Server for cloud-based speech recognition. This mode provides high accuracy and supports natural language processing.

```mermaid
sequenceDiagram
    participant AFE as "Acoustic Front-End"
    participant AT as "at_read Thread"
    participant RS as "hdl_ae_rs_to_api"
    participant HS as "hdl_ae_hs HTTP Stream"
    participant WIS as "WIS Server"
    participant UI as "User Interface"
    
    AFE->>AT: AUDIO_REC_VAD_START
    AT->>AT: Set stream_to_api = true
    AT->>RS: audio_recorder_data_read()
    RS->>HS: raw_stream_write()
    HS->>WIS: HTTP POST (chunked)
    Note over HS,WIS: Audio codec headers:<br/>x-audio-sample-rate: 16000<br/>x-audio-bits: 16<br/>x-audio-channel: 1
    WIS->>HS: JSON Response
    HS->>UI: Update display with transcription
    HS->>AT: HTTP_STREAM_FINISH_REQUEST
    AT->>AT: Set stream_to_api = false
```

#### Audio Codec Support

WIS mode supports multiple audio codecs for streaming:

- **PCM**: Raw 16-bit audio data
- **AMR-WB**: Adaptive Multi-Rate Wideband encoding
- **WAV**: Uncompressed WAV format

The codec is configured via the `audio_codec` parameter and affects HTTP headers sent to the WIS server.

#### HTTP Streaming Implementation

The HTTP streaming is implemented in `hdl_ev_hs_to_api` with the following event handling:

- `HTTP_STREAM_PRE_REQUEST`: Sets authentication, method (POST), and audio codec headers
- `HTTP_STREAM_ON_REQUEST`: Writes chunked audio data
- `HTTP_STREAM_POST_REQUEST`: Sends chunked transfer terminator
- `HTTP_STREAM_FINISH_REQUEST`: Processes JSON response and updates UI

Sources: [main/audio.c:521-670](), [main/audio.c:933-996](), [main/audio.c:537-554]()

### Multinet Mode (Local Recognition)

Multinet mode uses ESP-SR's MultiNet engine for local command recognition without requiring network connectivity. Commands are pre-defined and generated from the WAS server configuration.

```mermaid
graph TD
    subgraph "Command Generation"
        WAS_CONFIG["WAS Server Config"]
        GEN_SCRIPT["generate_commands.py"]
        CMD_FILE["commands_en.txt"]
        HDR_FILE["generated_cmd_multinet.h"]
    end
    
    subgraph "Runtime Recognition"  
        AFE_LOCAL["AFE with MultiNet"]
        CMD_DETECT["Command Detection"]
        LOOKUP["lookup_cmd_multinet()"]
        ENDPOINT["Command Endpoint"]
    end
    
    WAS_CONFIG --> GEN_SCRIPT
    GEN_SCRIPT --> CMD_FILE
    GEN_SCRIPT --> HDR_FILE
    
    CMD_FILE --> AFE_LOCAL
    HDR_FILE --> LOOKUP
    AFE_LOCAL --> CMD_DETECT
    CMD_DETECT --> LOOKUP
    LOOKUP --> ENDPOINT
```

#### Command Generation Process

Local commands are generated by `generate_commands.py` which:

1. Reads WAS URL from `sdkconfig`
2. Fetches available commands from WAS API endpoint `?type=multinet`
3. Generates `commands_en.txt` with numbered command list
4. Creates `generated_cmd_multinet.h` with C arrays and lookup functions

The generated header provides:
- `cmd_multinet[]`: Array of command strings
- `lookup_cmd_multinet(int id)`: Function to retrieve command by ID
- `get_cmd_multinet_size()`: Function to calculate total commands size

#### MultiNet Integration

MultiNet is enabled in the recorder configuration when `speech_rec_mode` is set to "Multinet":

- Task watchdog timeout extended to 30 seconds (`MULTINET_TWDT`)
- Ring buffer size reduced to 6KB for local processing
- `multinet_init` flag set to true in `recorder_sr_cfg_t`

Command recognition results arrive as numbered events in `cb_ar_event`, where the event type corresponds to the command ID.

Sources: [speech_commands/generate_commands.py:1-112](), [main/audio.c:851-873](), [main/audio.c:466-501]()

## Audio Processing Pipeline

The speech recognition system relies on a sophisticated audio processing pipeline that handles acoustic front-end processing, voice activity detection, and audio streaming.

### AFE Configuration

The Acoustic Front-End is configured with the following processing modules:

```mermaid
graph LR
    subgraph "AFE Processing Chain"
        AEC["Acoustic Echo<br/>Cancellation"]
        BSS["Beam Steering &<br/>Separation"]
        VAD["Voice Activity<br/>Detection"]
        WAKE["Wake Word<br/>Detection"]
    end
    
    subgraph "Configuration"
        AEC_CFG["aec_init = true"]
        BSS_CFG["se_init = true"] 
        VAD_CFG["vad_init = true"]
        WAKE_CFG["wakenet_init = true"]
    end
    
    AEC_CFG --> AEC
    BSS_CFG --> BSS
    VAD_CFG --> VAD
    WAKE_CFG --> WAKE
```

Key AFE parameters include:
- **Sample Rate**: Fixed at 16 kHz
- **Channels**: 3 total (2 mic + 1 reference)
- **VAD Mode**: Configurable sensitivity (default mode 3)
- **Memory Allocation**: Prioritizes PSRAM usage
- **Processing Core**: Pinned to core 1 with priority 5

### Audio Pipeline Components

The recording pipeline consists of multiple linked audio elements:

1. **I2S Stream Reader** (`hdl_ae_is`): Captures audio from microphones
2. **Raw Stream Reader** (`hdl_ae_rs_from_i2s`): Provides audio data to AFE via `feed_afe`
3. **Audio Recorder** (`hdl_ar`): Manages AFE processing and event callbacks
4. **Raw Stream Writer** (`hdl_ae_rs_to_api`): Buffers processed audio for streaming (WIS mode)
5. **HTTP Stream Writer** (`hdl_ae_hs`): Streams audio to WIS server (WIS mode)

### Event-Driven Processing

Audio processing is event-driven through `cb_ar_event` which handles:

- `AUDIO_REC_WAKEUP_START`: Wake word detected, start listening
- `AUDIO_REC_WAKEUP_END`: Wake word session ended
- `AUDIO_REC_VAD_START`: Voice activity detected, start recording
- `AUDIO_REC_VAD_END`: Voice activity ended, stop recording
- `AUDIO_REC_COMMAND_DECT`: MultiNet command timeout
- Command IDs (1-400): Specific MultiNet command recognized

Sources: [main/audio.c:802-831](), [main/audio.c:710-931](), [main/audio.c:366-510](), [main/audio.c:512-519]()

## Configuration and Integration

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `speech_rec_mode` | "WIS" | Recognition mode ("WIS" or "Multinet") |
| `wis_url` | tovera.io endpoint | WIS server URL for cloud recognition |
| `audio_codec` | "PCM" | Audio encoding for WIS streaming |
| `wake_word` | "hiesp" | Wake word trigger phrase |
| `wake_mode` | "2CH_90" | Wake detection sensitivity mode |
| `vad_mode` | 3 | Voice activity detection sensitivity |
| `vad_timeout` | 300ms | VAD end-of-speech timeout |
| `stream_timeout` | 5s | WIS streaming session timeout |
| `record_buffer` | 12KB | Audio recording buffer size |

### Endpoint Integration

Recognized commands are forwarded to configured endpoints through a unified interface:

```mermaid
graph TD
    subgraph "Recognition Output"
        WIS_JSON["WIS JSON Response"]
        MULTINET_CMD["MultiNet Command ID"]
    end
    
    subgraph "Endpoint Routing"
        WAS_MODE{"WAS Mode?"}
        CMD_ENDPOINT{"Command Endpoint"}
    end
    
    subgraph "Target Endpoints"
        WAS["was_send_endpoint()"]
        HASS["hass_send()"]
        OPENHAB["openhab_send()"]
        REST["rest_send()"]
    end
    
    WIS_JSON --> WAS_MODE
    MULTINET_CMD --> WAS_MODE
    
    WAS_MODE -->|Yes| WAS
    WAS_MODE -->|No| CMD_ENDPOINT
    
    CMD_ENDPOINT -->|"Home Assistant"| HASS
    CMD_ENDPOINT -->|"openHAB"| OPENHAB  
    CMD_ENDPOINT -->|"REST"| REST
```

The system supports both WAS mode (direct WebSocket communication) and traditional endpoint modes for integration with home automation systems.

Sources: [main/audio.c:625-636](), [main/audio.c:470-485](), [main/config.c]() (referenced), [main/was.c]() (referenced)

---

# Page: Audio Output and TTS

# Audio Output and TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/audio.c](main/audio.c)
- [main/audio.h](main/audio.h)

</details>



This document covers Willow's audio output capabilities, including text-to-speech (TTS) integration, audio chimes, volume control, and the underlying ESP Audio framework. The system handles both local audio file playback and remote TTS synthesis for user feedback and system responses.

For information about audio input processing and speech recognition, see [Audio Processing Pipeline](#4.1) and [Speech Recognition](#4.2).

## Audio Response System

Willow implements a flexible audio response system that can provide feedback through different modalities based on configuration. The system is centered around the `willow_audio_response` structure that contains function pointers for success and error responses.

```mermaid
graph TB
    subgraph "Audio Response Configuration"
        CONFIG["audio_response_type config"]
        INIT["init_audio_response()"]
        WAR["struct willow_audio_response war"]
    end
    
    subgraph "Response Types"
        CHIMES["Chimes Mode"]
        TTS["TTS Mode"] 
        NONE["None Mode"]
    end
    
    subgraph "Response Functions"
        PLAY_ERR["play_audio_err()"]
        PLAY_OK["play_audio_ok()"]
        PLAY_TTS["play_audio_wis_tts()"]
        NOOP["noop()"]
    end
    
    CONFIG --> INIT
    INIT --> WAR
    WAR --> CHIMES
    WAR --> TTS
    WAR --> NONE
    
    CHIMES --> PLAY_ERR
    CHIMES --> PLAY_OK
    TTS --> PLAY_TTS
    NONE --> NOOP
```

The audio response system is initialized in `init_audio_response()` which reads the `audio_response_type` configuration and sets appropriate function pointers in the global `war` structure.

| Response Type | Success Function | Error Function | Description |
|---------------|------------------|----------------|-------------|
| Chimes | `play_audio_ok` | `play_audio_err` | Plays local audio files |
| TTS | `play_audio_wis_tts` | `play_audio_wis_tts` | Synthesizes speech via WIS server |
| None | `noop` | `noop` | No audio feedback |

Sources: [main/audio.c:172-186](), [main/audio.h:6-9]()

## TTS Integration

Willow integrates with the Willow Inference Server (WIS) for text-to-speech synthesis. The TTS system supports both legacy URL formats with query parameters and newer v2 API endpoints.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TTS as "play_audio_wis_tts()"
    participant Config as "Configuration"
    participant HTTP as "HTTP Client"
    participant WIS as "WIS TTS Server"
    participant Audio as "ESP Audio"

    App->>TTS: Request TTS with text
    TTS->>Config: Get TTS URL configuration
    Config-->>TTS: wis_tts_url or wis_tts_url_v2
    TTS->>TTS: Build complete URL
    TTS->>HTTP: Enable PA amplifier
    TTS->>Audio: play_audio(url)
    Audio->>WIS: HTTP GET request
    WIS-->>Audio: WAV audio stream
    Audio->>Audio: Decode and play audio
```

The TTS system handles two URL formats:
- **Legacy format**: `wis_tts_url` + `?format=WAV&speaker=CLB&text=` + encoded text
- **V2 format**: `wis_tts_url_v2` + encoded text directly appended

Sources: [main/audio.c:139-166]()

## Audio Chimes System

For non-TTS feedback, Willow uses pre-recorded audio files stored in the SPIFFS filesystem. The chimes provide quick audio cues for success and error conditions.

```mermaid
graph LR
    subgraph "SPIFFS Audio Files"
        SUCCESS["success.wav"]
        ERROR["error.wav"]
    end
    
    subgraph "Chime Functions"
        PLAY_OK["play_audio_ok()"]
        PLAY_ERR["play_audio_err()"]
    end
    
    subgraph "Audio Output"
        PA["PA Enable GPIO"]
        PLAY["play_audio()"]
        ESP_AUDIO["ESP Audio System"]
    end
    
    PLAY_OK --> PA
    PLAY_ERR --> PA
    PA --> SUCCESS
    PA --> ERROR
    SUCCESS --> PLAY
    ERROR --> PLAY
    PLAY --> ESP_AUDIO
```

The chime system:
1. Activates the power amplifier via `get_pa_enable_gpio()`
2. Plays audio files using SPIFFS URIs (`spiffs://spiffs/user/audio/`)
3. Utilizes the ESP Audio framework for decoding and playback

Sources: [main/audio.c:127-137]()

## ESP Audio Framework Integration

Willow uses the ESP-ADF (Audio Development Framework) ESP Audio component as the core audio playback engine. This provides a high-level interface for audio decoding, streaming, and output.

```mermaid
graph TB
    subgraph "ESP Audio Configuration"
        CFG["esp_audio_cfg_t"]
        HDL_EA["hdl_ea (esp_audio_handle_t)"]
        QUEUE["q_ea (event queue)"]
    end
    
    subgraph "Input Streams"
        HTTP_STREAM["HTTP Stream"]
        SPIFFS_STREAM["SPIFFS Stream"]
    end
    
    subgraph "Decoders"
        AAC["AAC Decoder"]
        MP3["MP3 Decoder"]
        WAV["WAV Decoder"]
        FLAC["FLAC Decoder"]
        PCM["PCM Decoder"]
        OTHER["Other Decoders"]
    end
    
    subgraph "Output"
        I2S_OUT["I2S Output Stream"]
        CODEC["Audio Codec HAL"]
    end
    
    CFG --> HDL_EA
    HDL_EA --> HTTP_STREAM
    HDL_EA --> SPIFFS_STREAM
    HDL_EA --> AAC
    HDL_EA --> MP3
    HDL_EA --> WAV
    HDL_EA --> FLAC
    HDL_EA --> PCM
    HDL_EA --> OTHER
    HDL_EA --> I2S_OUT
    I2S_OUT --> CODEC
```

### ESP Audio Configuration

The ESP Audio system is configured with:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `prefer_type` | `ESP_AUDIO_PREFER_SPEED` | Optimize for playback speed |
| `resample_rate` | 16000 | Target sample rate |
| `in_stream_buf_size` | 10KB | Input buffer size |
| `out_stream_buf_size` | 4KB | Output buffer size |
| `task_prio` | 6 | Audio task priority |
| `vol_get/vol_set` | Audio HAL functions | Volume control integration |

Sources: [main/audio.c:237-364]()

### Supported Audio Formats

The system supports multiple audio codecs through the ESP decoder component:

- **AAC** - Advanced Audio Coding
- **AMR-NB/WB** - Adaptive Multi-Rate (Narrowband/Wideband)
- **FLAC** - Free Lossless Audio Codec
- **M4A** - MPEG-4 Audio
- **MP3** - MPEG Audio Layer III
- **OGG** - Ogg Vorbis
- **Opus** - Modern audio codec
- **PCM** - Raw audio data
- **TS** - Transport Stream
- **WAV** - Waveform Audio File Format

Sources: [main/audio.c:280-305]()

## Volume Control

Volume control is implemented through the Audio HAL (Hardware Abstraction Layer) and integrated with the ESP Audio system for consistent volume management.

```mermaid
graph LR
    subgraph "Volume Control Flow"
        APP["Application"]
        VOLUME_SET["volume_set()"]
        CONFIG["speaker_volume config"]
        HAL["audio_hal_set_volume()"]
        CODEC["hdl_ahc (Audio Codec)"]
    end
    
    APP --> VOLUME_SET
    VOLUME_SET --> CONFIG
    CONFIG --> HAL
    HAL --> CODEC
```

The `volume_set()` function:
- Accepts volume levels or uses configured default (`DEFAULT_SPEAKER_VOLUME` = 60)
- Calls the Audio HAL to set hardware volume
- Integrates with ESP Audio's volume management system

Sources: [main/audio.c:1002-1008](), [main/audio.c:362]()

## Audio Output Pipeline

The complete audio output pipeline integrates multiple components to deliver audio from various sources to the speaker hardware.

```mermaid
graph TB
    subgraph "Audio Source"
        TTS_URL["TTS URL"]
        SPIFFS_FILE["SPIFFS Audio File"]
        HTTP_STREAM_SRC["HTTP Audio Stream"]
    end
    
    subgraph "ESP Audio System"
        INPUT_STREAMS["Input Streams"]
        DECODERS["Audio Decoders"]
        MIXER["Audio Mixer"]
        VOLUME_CTRL["Volume Control"]
    end
    
    subgraph "Hardware Output"
        I2S_OUTPUT["I2S Output"]
        AUDIO_CODEC["Audio Codec (hdl_ahc)"]
        PA_ENABLE["PA Enable GPIO"]
        SPEAKER["Speaker Hardware"]
    end
    
    subgraph "Control Systems"
        CALLBACKS["Audio Callbacks"]
        EVENTS["Event Processing"]
        ERROR_HANDLING["Error Handling"]
    end
    
    TTS_URL --> INPUT_STREAMS
    SPIFFS_FILE --> INPUT_STREAMS
    HTTP_STREAM_SRC --> INPUT_STREAMS
    
    INPUT_STREAMS --> DECODERS
    DECODERS --> MIXER
    MIXER --> VOLUME_CTRL
    VOLUME_CTRL --> I2S_OUTPUT
    
    I2S_OUTPUT --> AUDIO_CODEC
    AUDIO_CODEC --> PA_ENABLE
    PA_ENABLE --> SPEAKER
    
    CALLBACKS --> EVENTS
    EVENTS --> ERROR_HANDLING
    ERROR_HANDLING --> INPUT_STREAMS
```

### Power Amplifier Control

The system controls a power amplifier through GPIO to manage speaker power consumption:
- **Enable**: Set before audio playback via `gpio_set_level(get_pa_enable_gpio(), 1)`
- **Disable**: Set after playback completion via `gpio_set_level(get_pa_enable_gpio(), 0)`
- **Integration**: Controlled through ESP Audio callbacks (`cb_ea`)

Sources: [main/audio.c:88-94](), [main/audio.c:129](), [main/audio.c:135](), [main/audio.c:162]()

## Configuration Parameters

The audio output system uses several configuration parameters to customize behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `audio_response_type` | "None" | Response mode: Chimes, TTS, or None |
| `speaker_volume` | 60 | Audio output volume (0-100) |
| `wis_tts_url` | `https://infer.tovera.io/api/tts` | Legacy TTS endpoint |
| `wis_tts_url_v2` | - | Modern TTS endpoint format |
| `display_timeout` | - | Display control during audio playback |
| `wake_confirmation` | false | Play confirmation chime on wake |

Sources: [main/audio.c:49-60]()

## Error Handling

The audio output system implements comprehensive error handling for network failures, codec issues, and hardware problems:

### HTTP Stream Errors
- **Connection failures**: Automatic retry and user notification
- **Authentication errors**: HTTP 401 handling with user feedback
- **Timeout handling**: Configurable timeouts for different operations
- **Server errors**: HTTP status code interpretation and user messaging

### ESP Audio Errors
- **Codec initialization failures**: Automatic reinitialization
- **Stream errors**: Pipeline reset and recovery
- **Hardware failures**: Graceful degradation and error reporting

Sources: [main/audio.c:188-213](), [main/audio.c:521-670]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/display.c](main/display.c)
- [main/display.h](main/display.h)
- [main/net/ethernet.c](main/net/ethernet.c)
- [main/network.c](main/network.c)
- [main/network.h](main/network.h)
- [main/slvgl.c](main/slvgl.c)
- [main/slvgl.h](main/slvgl.h)
- [main/ui.c](main/ui.c)

</details>



This document covers Willow's user interface system, which provides visual feedback and touch interaction capabilities on supported hardware platforms. The UI system is built on top of the LVGL (Light and Versatile Graphics Library) framework and integrates with the display hardware, touch controllers, and system status reporting.

For display hardware configuration and backlight management, see [Display System](#5.1). For LVGL framework setup and touch controller integration, see [LVGL Integration](#5.2). For button and touch input processing, see [Input Handling](#5.3).

## System Architecture

The user interface system consists of three main layers: hardware abstraction for displays and touch controllers, LVGL graphics framework integration, and application-level UI components that provide status feedback and user interaction.

```mermaid
graph TB
    subgraph "Application Layer"
        UI_INIT["init_ui()"]
        UI_ERROR["ui_pr_err()"]
        NET_STATUS["Network Status Updates"]
    end
    
    subgraph "LVGL Integration Layer"
        LVGL_DISPLAY["init_lvgl_display()"]
        LVGL_TOUCH["init_lvgl_touch()"]
        LVGL_PORT["lvgl_port"]
        EVENT_HANDLERS["cb_scr(), cb_btn_cancel()"]
    end
    
    subgraph "Hardware Abstraction Layer"
        DISPLAY_INIT["init_display()"]
        BACKLIGHT["display_set_backlight()"]
        LCD_PANEL["hdl_lcd"]
        TOUCH_DETECT["Touch Controller Detection"]
    end
    
    subgraph "Hardware Components"
        LCD_HARDWARE["LCD Panel"]
        TOUCH_HARDWARE["Touch Controller (GT911/TT21100)"]
        BACKLIGHT_PWM["LEDC Backlight PWM"]
    end
    
    UI_INIT --> LVGL_DISPLAY
    UI_INIT --> LVGL_TOUCH
    NET_STATUS --> LVGL_PORT
    
    LVGL_DISPLAY --> DISPLAY_INIT
    LVGL_TOUCH --> TOUCH_DETECT
    EVENT_HANDLERS --> LVGL_PORT
    
    DISPLAY_INIT --> LCD_PANEL
    DISPLAY_INIT --> BACKLIGHT
    TOUCH_DETECT --> TOUCH_HARDWARE
    
    LCD_PANEL --> LCD_HARDWARE
    BACKLIGHT --> BACKLIGHT_PWM
```

Sources: [main/ui.c:11-107](), [main/slvgl.c:79-235](), [main/display.c:19-91]()

## UI Component Structure

The UI system creates a standardized layout with multiple text labels and a cancel button for user interaction during voice recognition sessions.

```mermaid
graph TB
    subgraph "LVGL Objects (lv_obj_t)"
        SCREEN["lv_scr_act()"]
        HEADER["lbl_hdr"]
        LINE1["lbl_ln1"]
        LINE2["lbl_ln2"]
        LINE3["lbl_ln3"]
        LINE4["lbl_ln4"]
        LINE5["lbl_ln5"]
        CANCEL_BTN["btn_cancel"]
        CANCEL_LBL["lbl_btn_cancel"]
    end
    
    subgraph "Event Callbacks"
        SCREEN_CB["cb_scr()"]
        CANCEL_CB["cb_btn_cancel()"]
    end
    
    subgraph "Style Configuration"
        WILLOW_STYLE["lv_st_willow"]
        COLORS["lv_clr_willow, lv_clr_willow_alt"]
        FONT["lv_font_willow"]
    end
    
    SCREEN --> HEADER
    SCREEN --> LINE1
    SCREEN --> LINE2
    SCREEN --> LINE3
    SCREEN --> LINE4
    SCREEN --> LINE5
    SCREEN --> CANCEL_BTN
    CANCEL_BTN --> CANCEL_LBL
    
    SCREEN --> SCREEN_CB
    CANCEL_BTN --> CANCEL_CB
    
    WILLOW_STYLE --> COLORS
    WILLOW_STYLE --> FONT
    WILLOW_STYLE --> HEADER
    WILLOW_STYLE --> LINE1
    WILLOW_STYLE --> LINE2
    WILLOW_STYLE --> LINE3
    WILLOW_STYLE --> LINE4
    WILLOW_STYLE --> LINE5
```

Sources: [main/ui.c:18-91](), [main/slvgl.h:1-2]()

## Display Hardware Management

The display system handles LCD panel initialization, backlight control, and hardware-specific configurations across different Willow device variants.

| Hardware Type | Backlight Logic | Default Brightness |
|---------------|----------------|-------------------|
| `WILLOW_HW_ESP32_S3_BOX_LITE` | Inverted (0=on) | 700 |
| `WILLOW_HW_ESP32_S3_BOX` | Normal (1023=on) | 700 |
| `WILLOW_HW_ESP32_S3_BOX_3` | Normal (1023=on) | 700 |

The display initialization process configures LEDC PWM for backlight control and integrates with the ESP-ADF audio board LCD peripheral system.

Sources: [main/display.c:19-91](), [main/display.h:7-11]()

## Touch Controller Integration

The system automatically detects and configures supported touch controllers through I2C bus probing.

```mermaid
flowchart TD
    START["init_lvgl_touch()"]
    HW_CHECK{"Hardware Type Check"}
    PROBE_GT911_PRIMARY["Probe GT911 0x5D"]
    PROBE_GT911_BACKUP["Probe GT911 0x14"]
    PROBE_TT21100["Probe TT21100 0x24"]
    
    INIT_GT911["Initialize GT911"]
    INIT_TT21100["Initialize TT21100"]
    
    CONFIG_LVGL["Configure LVGL Touch"]
    SET_CURSOR["Set Hand Cursor"]
    
    ERROR["Return ESP_ERR_NOT_FOUND"]
    
    START --> HW_CHECK
    HW_CHECK -->|"ESP32_S3_BOX variants"| PROBE_GT911_PRIMARY
    HW_CHECK -->|"Other hardware"| ERROR
    
    PROBE_GT911_PRIMARY -->|"Found"| INIT_GT911
    PROBE_GT911_PRIMARY -->|"Not found"| PROBE_GT911_BACKUP
    PROBE_GT911_BACKUP -->|"Found"| INIT_GT911
    PROBE_GT911_BACKUP -->|"Not found"| PROBE_TT21100
    PROBE_TT21100 -->|"Found"| INIT_TT21100
    PROBE_TT21100 -->|"Not found"| ERROR
    
    INIT_GT911 --> CONFIG_LVGL
    INIT_TT21100 --> CONFIG_LVGL
    
    CONFIG_LVGL --> SET_CURSOR
```

Sources: [main/slvgl.c:147-235]()

## Event Handling and Interaction

The UI system provides two main event handlers for user interaction and display power management.

### Screen Touch Events

The `cb_scr()` function handles screen touch events to manage display timeout and backlight control:

```c
// Screen event handling in cb_scr()
case LV_EVENT_PRESSED:
    reset_timer(hdl_display_timer, display_timeout, true);
    display_set_backlight(true, false);
    
case LV_EVENT_RELEASED:
    reset_timer(hdl_display_timer, display_timeout, false);
```

### Cancel Button Events

The `cb_btn_cancel()` function sends stop messages to the audio recording queue when the cancel button is pressed:

```c
// Cancel button handling
q_msg msg = MSG_STOP;
xQueueSend(q_rec, &msg, 0);
```

Sources: [main/slvgl.c:54-77]()

## Status Display Integration

The UI integrates with various system components to provide real-time status feedback during operation.

### Network Connection Status

During WiFi initialization, the network system updates UI labels to show connection progress:

```c
// WiFi connection status display
lv_label_set_text_static(lbl_ln4, "Connecting to Wi-Fi...");
```

### Speech Recognition Mode Display

The UI shows different startup messages based on the configured speech recognition mode:

| Configuration | Display Message |
|---------------|----------------|
| `speech_rec_mode = "Multinet"` | "Starting up (local)..." |
| `speech_rec_mode = "WIS"` | "Starting up (server)..." |

### Error Display System

The `ui_pr_err()` function provides a standardized way to display error messages on lines 3 and 4 of the interface, with automatic fallback to console logging if the display is not available.

Sources: [main/network.c:191-196](), [main/ui.c:92-101](), [main/ui.c:109-144]()

## Configuration Options

The UI system supports several configuration parameters that control behavior and appearance:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `lvgl_lock_timeout` | 500ms | LVGL port lock timeout |
| `display_timeout` | Variable | Screen backlight timeout |
| `lcd_brightness` | 700 | Backlight brightness level |

The system also supports custom fonts and styling when `CONFIG_LV_USE_FS_POSIX` is enabled, loading the Tonnelier font from `/spiffs/user/font/tonnelier.bin`.

Sources: [main/slvgl.c:20-21](), [main/display.c:10](), [main/ui.c:52-67]()

---

# Page: Display System

# Display System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/display.c](main/display.c)
- [main/display.h](main/display.h)
- [main/timer.c](main/timer.c)
- [main/timer.h](main/timer.h)

</details>



## Purpose and Scope

The Display System manages LCD panel initialization, backlight control, and display timeout functionality for Willow smart assistant devices. This system provides hardware abstraction for different ESP32-S3 board variants, implements PWM-based backlight control with configurable brightness levels, and integrates with the timer system for automatic display timeout management.

For LVGL graphics integration and UI rendering, see [LVGL Integration](#5.2). For touch input handling, see [Input Handling](#5.3).

## System Architecture

The Display System consists of three main components: hardware initialization, backlight management, and timeout control.

```mermaid
graph TB
    subgraph "Display System Architecture"
        INIT[init_display]
        BL_CTRL[display_set_backlight]
        STROBE[display_backlight_strobe_task]
        TIMER_CB[cb_display_timer]
    end
    
    subgraph "Hardware Layer"
        LCD_PANEL[hdl_lcd]
        LEDC_TIMER[LEDC Timer 1]
        LEDC_CHANNEL[LEDC Channel 1]
        LCD_GPIO[LCD_CTRL_GPIO]
    end
    
    subgraph "Configuration"
        HW_TYPE[hw_type]
        CONFIG[config_get_int]
        BRIGHTNESS[lcd_brightness]
    end
    
    subgraph "Timer System"
        DISPLAY_TIMER[hdl_display_timer]
        TIMER_RESET[reset_timer]
    end
    
    INIT --> LCD_PANEL
    INIT --> LEDC_TIMER
    INIT --> LEDC_CHANNEL
    INIT --> HW_TYPE
    INIT --> CONFIG
    
    BL_CTRL --> LEDC_CHANNEL
    BL_CTRL --> LCD_GPIO
    
    STROBE --> BL_CTRL
    
    TIMER_CB --> BL_CTRL
    DISPLAY_TIMER --> TIMER_CB
    TIMER_RESET --> DISPLAY_TIMER
    
    CONFIG --> BRIGHTNESS
    HW_TYPE --> BRIGHTNESS
```

Sources: [main/display.c:19-91](), [main/timer.c:15-19](), [main/timer.h:1-7]()

## Hardware Initialization

The `init_display` function performs complete display system setup including LCD panel initialization and backlight PWM configuration.

### Hardware-Specific Configuration

Different ESP32-S3 board variants require different PWM duty cycle configurations due to hardware design differences:

| Hardware Type | `bl_duty_max` | `bl_duty_off` | `bl_duty_on` Logic |
|---------------|---------------|---------------|-------------------|
| ESP32-S3-BOX-LITE | 0 | 1023 | `1023 - brightness` |
| ESP32-S3-BOX | 1023 | 0 | `brightness` |
| ESP32-S3-BOX-3 | 1023 | 0 | `brightness` |

The ESP32-S3-BOX-LITE uses inverted PWM logic where higher duty cycles correspond to dimmer display, while other variants use standard logic.

```mermaid
graph LR
    subgraph "Hardware Detection Flow"
        HW_CHECK{hw_type}
        BOX_LITE[WILLOW_HW_ESP32_S3_BOX_LITE]
        BOX_STD[WILLOW_HW_ESP32_S3_BOX/BOX_3]
        
        LITE_CONFIG["bl_duty_max = 0<br/>bl_duty_off = 1023<br/>bl_duty_on = 1023 - brightness"]
        STD_CONFIG["bl_duty_max = 1023<br/>bl_duty_off = 0<br/>bl_duty_on = brightness"]
    end
    
    HW_CHECK --> BOX_LITE
    HW_CHECK --> BOX_STD
    BOX_LITE --> LITE_CONFIG
    BOX_STD --> STD_CONFIG
```

Sources: [main/display.c:23-41]()

### LEDC PWM Configuration

The backlight control uses ESP32's LEDC peripheral with the following specifications:

- **Timer**: LEDC Timer 1, Low Speed Mode
- **Channel**: LEDC Channel 1
- **Resolution**: 10-bit (0-1023 range)
- **Frequency**: 5 kHz
- **GPIO**: Defined by `LCD_CTRL_GPIO` from board configuration

```mermaid
graph TB
    subgraph "LEDC Configuration Structure"
        TIMER_CFG[ledc_timer_config_t]
        CHANNEL_CFG[ledc_channel_config_t]
        
        TIMER_PARAMS["freq_hz: 5000<br/>duty_resolution: 10_BIT<br/>speed_mode: LOW_SPEED<br/>timer_num: 1"]
        
        CHANNEL_PARAMS["channel: CHANNEL_1<br/>duty: bl_duty_on<br/>gpio_num: LCD_CTRL_GPIO<br/>speed_mode: LOW_SPEED<br/>timer_sel: 1"]
    end
    
    TIMER_CFG --> TIMER_PARAMS
    CHANNEL_CFG --> CHANNEL_PARAMS
    
    TIMER_CFG --> LEDC_CONFIG[ledc_timer_config]
    CHANNEL_CFG --> LEDC_CONFIG
    LEDC_CONFIG --> FADE_INSTALL[ledc_fade_func_install]
```

Sources: [main/display.c:45-88]()

## Backlight Control

### Basic Backlight Functions

The `display_set_backlight` function provides three backlight states:

- **Off**: Sets duty cycle to `bl_duty_off`
- **Normal On**: Sets duty cycle to `bl_duty_on` (configured brightness)
- **Maximum On**: Sets duty cycle to `bl_duty_max` (full brightness)

```mermaid
flowchart TD
    SET_BL[display_set_backlight]
    ON_CHECK{on parameter}
    MAX_CHECK{max parameter}
    
    DUTY_OFF[duty = bl_duty_off]
    DUTY_MAX[duty = bl_duty_max]
    DUTY_ON[duty = bl_duty_on]
    
    UPDATE[ledc_set_duty_and_update]
    
    SET_BL --> ON_CHECK
    ON_CHECK -->|false| DUTY_OFF
    ON_CHECK -->|true| MAX_CHECK
    MAX_CHECK -->|true| DUTY_MAX
    MAX_CHECK -->|false| DUTY_ON
    
    DUTY_OFF --> UPDATE
    DUTY_MAX --> UPDATE
    DUTY_ON --> UPDATE
```

Sources: [main/display.c:93-103]()

### Strobe Effect Implementation

The `display_backlight_strobe_task` creates a blinking effect for visual notifications. It runs as a FreeRTOS task with configurable period timing.

The strobe task alternates between maximum brightness and off states with equal on/off periods. The minimum strobe period is enforced at 20ms to prevent excessive switching.

```mermaid
sequenceDiagram
    participant TASK as "strobe_task"
    participant DISPLAY as "display_set_backlight"
    participant DELAY as "vTaskDelay"
    
    Note over TASK: Parse willow_strobe_parms_t
    Note over TASK: Validate period_ms >= 20
    
    loop "Strobe Loop"
        TASK->>DISPLAY: (true, true) - Max brightness
        TASK->>DELAY: period_ms delay
        TASK->>DISPLAY: (false, false) - Off
        TASK->>DELAY: period_ms delay
    end
    
    Note over TASK: vTaskDelete(NULL)
```

Sources: [main/display.c:105-126](), [main/display.h:3-5]()

## Display Timeout Management

### Timer Integration

The Display System integrates with the Timer System to implement automatic display timeout functionality. When the display timer expires, the backlight is automatically turned off to conserve power.

```mermaid
graph TB
    subgraph "Display Timer Flow"
        INIT_TIMER[init_display_timer]
        TIMER_HANDLE[hdl_display_timer]
        CALLBACK[cb_display_timer]
        RESET_FUNC[reset_timer]
    end
    
    subgraph "Timer Configuration"
        TIMER_ARGS[esp_timer_create_args_t]
        TIMEOUT[DEFAULT_DISPLAY_TIMEOUT]
        
        TIMER_PARAMS["callback: cb_display_timer<br/>name: 'display_timer'"]
    end
    
    subgraph "User Interaction"
        USER_EVENT[User Activity]
        RESET_CALL[reset_timer call]
        BACKLIGHT_ON[display_set_backlight on]
    end
    
    INIT_TIMER --> TIMER_ARGS
    TIMER_ARGS --> TIMER_PARAMS
    TIMER_ARGS --> TIMER_HANDLE
    
    TIMER_HANDLE --> CALLBACK
    CALLBACK --> BACKLIGHT_OFF[display_set_backlight off]
    
    USER_EVENT --> RESET_CALL
    RESET_CALL --> RESET_FUNC
    RESET_FUNC --> TIMER_HANDLE
    USER_EVENT --> BACKLIGHT_ON
```

Sources: [main/timer.c:15-19](), [main/timer.c:31-39](), [main/timer.h:1-7]()

### Timer Callback Implementation

The `cb_display_timer` callback function executes when the display timeout expires, automatically turning off the LCD backlight to save power during inactive periods.

The default timeout is defined as 10 seconds (`DEFAULT_DISPLAY_TIMEOUT`), but this can be configured at runtime through the configuration system.

Sources: [main/timer.c:15-19](), [main/timer.h:1]()

## System Integration Points

### Configuration System Integration

The Display System retrieves brightness settings from the configuration system using `config_get_int("lcd_brightness", DEFAULT_LCD_BRIGHTNESS)`. The default brightness value is set to 700 (out of 1023 maximum).

### Board Detection Integration

Hardware-specific behavior is determined by the global `hw_type` variable, which is set during system initialization based on detected board characteristics.

### Audio System Integration

Display timeout management is coordinated with audio recording sessions. The session timer in the Timer System prevents display timeout during active voice recording to maintain user interface visibility.

```mermaid
graph LR
    subgraph "System Dependencies"
        CONFIG_SYS[Configuration System]
        BOARD_SYS[Board Detection]
        AUDIO_SYS[Audio System]
        TIMER_SYS[Timer System]
    end
    
    subgraph "Display System"
        DISPLAY_INIT[init_display]
        BACKLIGHT[display_set_backlight]
        TIMEOUT[Display Timeout]
    end
    
    CONFIG_SYS -->|lcd_brightness| DISPLAY_INIT
    BOARD_SYS -->|hw_type| DISPLAY_INIT
    TIMER_SYS -->|hdl_display_timer| TIMEOUT
    AUDIO_SYS -->|session state| TIMEOUT
    
    TIMEOUT --> BACKLIGHT
```

Sources: [main/display.c:27](), [main/display.c:39](), [main/timer.c:23-28]()

---

# Page: LVGL Integration

# LVGL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/net/ethernet.c](main/net/ethernet.c)
- [main/network.c](main/network.c)
- [main/network.h](main/network.h)
- [main/slvgl.c](main/slvgl.c)
- [main/slvgl.h](main/slvgl.h)
- [main/ui.c](main/ui.c)

</details>



This document covers Willow's integration with the LVGL (Light and Versatile Graphics Library) for creating and managing the graphical user interface. It details the initialization of the LVGL display port, touch controller detection, UI object management, and event handling systems.

For information about display hardware configuration and backlight control, see [Display System](#5.1). For details about input processing and user interaction management, see [Input Handling](#5.3).

## LVGL Port Initialization

Willow uses ESP-IDF's LVGL port (`esp_lvgl_port`) to integrate LVGL with the ESP32-S3 hardware. The initialization process configures the graphics library for optimal performance on the target hardware.

```mermaid
flowchart TD
    START["init_lvgl_display()"] --> CONFIG["Create lvgl_port_cfg_t"]
    CONFIG --> INIT["lvgl_port_init()"]
    INIT --> PERIPH["Get LCD peripheral handle"]
    PERIPH --> LCD_DATA["Extract periph_lcd_t data"]
    LCD_DATA --> DISP_CFG["Configure lvgl_port_display_cfg_t"]
    DISP_CFG --> ADD_DISP["lvgl_port_add_disp()"]
    ADD_DISP --> COMPLETE["Return lv_disp_t handle"]
    
    DISP_CFG --> BUFFER["Set buffer_size = LCD_H_RES * LCD_V_RES"]
    DISP_CFG --> FLAGS["Configure DMA/SPIRAM flags"]
    DISP_CFG --> ROTATION["Set mirror/swap settings"]
```

The `init_lvgl_display()` function in [main/slvgl.c:79-130]() initializes the LVGL display system with hardware-specific configurations. The function retrieves the LCD peripheral handle from the ESP-ADF peripheral set and configures the LVGL port with display parameters.

Key configuration parameters include:
- Buffer size set to `LCD_H_RES * LCD_V_RES` for full-screen buffering
- Double buffering enabled for smooth rendering
- SPIRAM allocation for display buffers (DMA disabled due to SPIRAM incompatibility)
- Display rotation settings (`LCD_MIRROR_X`, `LCD_MIRROR_Y`, `LCD_SWAP_XY`)

Sources: [main/slvgl.c:79-130](), [main/slvgl.h:7]()

## Touch Controller Detection

Willow supports multiple touch controllers and automatically detects the connected hardware using I2C bus probing. The system supports GT911 and TT21100 touch controllers commonly found on ESP32-S3-BOX devices.

```mermaid
flowchart TD
    START["init_lvgl_touch()"] --> HW_CHECK["Check hw_type"]
    HW_CHECK -->|BOX/BOX_3| PROBE_GT911_PRIMARY["Probe GT911 0x5D"]
    HW_CHECK -->|Other| SKIP["Skip touch init"]
    
    PROBE_GT911_PRIMARY -->|Found| CONFIG_GT911_PRIMARY["Configure GT911 0x5D"]
    PROBE_GT911_PRIMARY -->|Not Found| PROBE_GT911_BACKUP["Probe GT911 0x14"]
    
    PROBE_GT911_BACKUP -->|Found| CONFIG_GT911_BACKUP["Configure GT911 0x14"]
    PROBE_GT911_BACKUP -->|Not Found| PROBE_TT21100["Probe TT21100 0x24"]
    
    PROBE_TT21100 -->|Found| CONFIG_TT21100["Configure TT21100"]
    PROBE_TT21100 -->|Not Found| ERROR["Return ESP_ERR_NOT_FOUND"]
    
    CONFIG_GT911_PRIMARY --> CREATE_TOUCH["Create touch device"]
    CONFIG_GT911_BACKUP --> CREATE_TOUCH
    CONFIG_TT21100 --> CREATE_TOUCH
    
    CREATE_TOUCH --> ADD_PORT["lvgl_port_add_touch()"]
    ADD_PORT --> CURSOR["Set cursor image"]
    CURSOR --> ENABLE["Enable touch input"]
```

The touch detection process in [main/slvgl.c:147-235]() probes I2C addresses to identify the connected touch controller:

1. **GT911 Primary Address** (`ESP_LCD_TOUCH_IO_I2C_GT911_ADDRESS` - 0x5D)
2. **GT911 Backup Address** (`ESP_LCD_TOUCH_IO_I2C_GT911_ADDRESS_BACKUP` - 0x14)  
3. **TT21100 Address** (`ESP_LCD_TOUCH_IO_I2C_TT21100_ADDRESS` - 0x24)

Each controller requires specific configuration adjustments, particularly for coordinate mirroring and axis swapping to match the display orientation.

Sources: [main/slvgl.c:147-235](), [main/i2c.h]()

## UI Object Management

The UI system creates a hierarchical structure of LVGL objects for displaying system status, user feedback, and interactive elements. The main UI objects are managed globally and referenced throughout the application.

```mermaid
graph TD
    SCR_ACT["lv_scr_act() - Active Screen"] --> LBL_HDR["lbl_hdr - Header Label"]
    SCR_ACT --> BTN_CANCEL["btn_cancel - Cancel Button"]
    SCR_ACT --> LBL_LN1["lbl_ln1 - Status Line 1"]
    SCR_ACT --> LBL_LN2["lbl_ln2 - Status Line 2"]
    SCR_ACT --> LBL_LN3["lbl_ln3 - Status Line 3"]
    SCR_ACT --> LBL_LN4["lbl_ln4 - Status Line 4"]
    SCR_ACT --> LBL_LN5["lbl_ln5 - Status Line 5"]
    
    BTN_CANCEL --> LBL_BTN_CANCEL["lbl_btn_cancel - Button Text"]
    
    subgraph "Object Properties"
        ALIGNMENT["Object Alignment"]
        STYLING["Color & Font Styling"]
        VISIBILITY["Hidden/Visible Flags"]
        TEXT_MODE["Text Scroll Mode"]
    end
    
    SCR_ACT --> ALIGNMENT
    SCR_ACT --> STYLING
    SCR_ACT --> VISIBILITY
    LBL_LN2 --> TEXT_MODE
```

The `init_ui()` function in [main/ui.c:11-107]() creates the main UI structure with the following objects:

- **Header Label** (`lbl_hdr`): Displays "Welcome to Willow!" message
- **Status Lines** (`lbl_ln1` through `lbl_ln5`): Show system status and progress information
- **Cancel Button** (`btn_cancel`): Provides user interaction during operations
- **Button Label** (`lbl_btn_cancel`): Text content for the cancel button

The UI supports custom styling when `CONFIG_LV_USE_FS_POSIX` is enabled, loading custom fonts from SPIFFS and applying Willow-specific color schemes.

Sources: [main/ui.c:11-107](), [main/slvgl.h:1-2]()

## Event Handling

LVGL event handling in Willow manages user interactions and system state changes through callback functions registered with UI objects and system events.

```mermaid
sequenceDiagram
    participant User
    participant Screen as "lv_scr_act()"
    participant Button as "btn_cancel"
    participant Callback as "Event Callbacks"
    participant System as "System Components"
    
    User->>Screen: Touch/Press Event
    Screen->>Callback: cb_scr(LV_EVENT_PRESSED)
    Callback->>System: reset_timer(hdl_display_timer)
    Callback->>System: display_set_backlight(true)
    
    User->>Screen: Release Event
    Screen->>Callback: cb_scr(LV_EVENT_RELEASED)
    Callback->>System: reset_timer(hdl_display_timer, timeout, false)
    
    User->>Button: Button Press
    Button->>Callback: cb_btn_cancel()
    Callback->>System: xQueueSend(q_rec, MSG_STOP)
```

The event system implements two main callback functions:

### Screen Event Callback (`cb_scr`)
Located in [main/slvgl.c:61-77](), this callback handles touch events on the main screen:
- **`LV_EVENT_PRESSED`**: Resets display timer and enables backlight
- **`LV_EVENT_RELEASED`**: Resets display timer with configured timeout

### Button Event Callback (`cb_btn_cancel`)
Located in [main/slvgl.c:54-59](), this callback handles cancel button presses by sending a `MSG_STOP` message to the recording queue (`q_rec`).

Sources: [main/slvgl.c:54-77](), [main/ui.c:31]()

## Hardware Integration

LVGL integration with Willow's hardware involves coordination between the graphics system, display controller, and touch hardware through ESP-IDF peripheral abstractions.

```mermaid
graph TD
    subgraph "Hardware Layer"
        LCD_PANEL["LCD Panel Hardware"]
        TOUCH_HW["Touch Controller Hardware"]
        I2C_BUS["I2C Bus"]
        SPI_BUS["SPI Bus"]
    end
    
    subgraph "ESP-IDF Layer"
        PERIPH_LCD["periph_lcd_t"]
        LCD_IO["esp_lcd_panel_io_handle_t"]
        LCD_HANDLE["esp_lcd_panel_handle_t"]
        TOUCH_HANDLE["esp_lcd_touch_handle_t"]
    end
    
    subgraph "LVGL Port Layer"
        LVGL_PORT["esp_lvgl_port"]
        DISP_CFG["lvgl_port_display_cfg_t"]
        TOUCH_CFG["lvgl_port_touch_cfg_t"]
    end
    
    subgraph "LVGL Layer"
        LV_DISP["lv_disp_t *ld"]
        LV_INDEV["lv_indev_t"]
        UI_OBJECTS["UI Objects"]
    end
    
    LCD_PANEL --> PERIPH_LCD
    TOUCH_HW --> I2C_BUS
    LCD_PANEL --> SPI_BUS
    
    PERIPH_LCD --> LCD_IO
    PERIPH_LCD --> LCD_HANDLE
    I2C_BUS --> TOUCH_HANDLE
    
    LCD_IO --> DISP_CFG
    LCD_HANDLE --> DISP_CFG
    TOUCH_HANDLE --> TOUCH_CFG
    
    DISP_CFG --> LVGL_PORT
    TOUCH_CFG --> LVGL_PORT
    
    LVGL_PORT --> LV_DISP
    LVGL_PORT --> LV_INDEV
    
    LV_DISP --> UI_OBJECTS
    LV_INDEV --> UI_OBJECTS
```

The hardware integration layer manages several key components:

### Display Integration
- **Peripheral LCD** (`periph_lcd_t`): ESP-ADF peripheral wrapper providing LCD I/O and panel handles
- **LCD Configuration**: Resolution, color format, rotation, and buffering parameters
- **SPIRAM Buffering**: Large display buffers allocated in external SPIRAM for memory efficiency

### Touch Integration  
- **I2C Communication**: Touch controllers communicate over I2C bus at 400kHz
- **Multi-controller Support**: Automatic detection and configuration of GT911 or TT21100 controllers
- **Coordinate Mapping**: Hardware-specific transformations for proper touch-to-display alignment

### Thread Safety
The LVGL integration includes thread-safe access through the `lvgl_port_lock()` and `lvgl_port_unlock()` functions, with configurable timeout values set via `lvgl_lock_timeout`.

Sources: [main/slvgl.c:24-41](), [main/slvgl.c:92-102](), [main/network.c:191-196]()

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/input.c](main/input.c)
- [main/input.h](main/input.h)
- [main/slvgl.c](main/slvgl.c)
- [main/slvgl.h](main/slvgl.h)

</details>



This document covers Willow's input handling system, which processes user interactions through physical buttons and touch screens. The system manages GPIO-based button inputs and touch controller integration with the LVGL graphics library.

For display management and backlight control, see [Display System](#5.1). For LVGL graphics integration, see [LVGL Integration](#5.2).

## Overview

Willow's input handling system consists of three main components:

1. **Physical Button Input** - GPIO-based buttons for hardware control
2. **Touch Screen Input** - Capacitive touch controllers for touchscreen devices  
3. **LVGL Event Processing** - UI event handling and display management

The system uses ESP-ADF peripheral services for button management and integrates with LVGL for unified event processing.

## System Architecture

**Input System Architecture**
```mermaid
graph TD
    subgraph "Physical Input"
        GPIO0["GPIO_NUM_0<br/>(BOOT/CONFIG)"]
        GPIO1["GPIO_NUM_1<br/>(MUTE)"]
        TOUCH["Touch Controllers<br/>(GT911/TT21100)"]
    end
    
    subgraph "Input Processing Layer"
        PERIPH_BTN["periph_button"]
        INPUT_KEY_SVC["input_key_service"]
        TOUCH_DRIVER["esp_lcd_touch"]
    end
    
    subgraph "Event Handling"
        CB_IKS["cb_iks callback"]
        LVGL_TOUCH["lvgl_port_touch"]
        CB_SCR["cb_scr callback"]
        CB_BTN_CANCEL["cb_btn_cancel"]
    end
    
    subgraph "System Integration"
        AUDIO_SYS["Audio System"]
        DISPLAY_TIMER["Display Timer"]
        QUEUE_REC["q_rec Queue"]
    end
    
    GPIO0 --> PERIPH_BTN
    GPIO1 --> PERIPH_BTN
    TOUCH --> TOUCH_DRIVER
    
    PERIPH_BTN --> INPUT_KEY_SVC
    INPUT_KEY_SVC --> CB_IKS
    TOUCH_DRIVER --> LVGL_TOUCH
    LVGL_TOUCH --> CB_SCR
    LVGL_TOUCH --> CB_BTN_CANCEL
    
    CB_IKS --> AUDIO_SYS
    CB_SCR --> DISPLAY_TIMER
    CB_BTN_CANCEL --> QUEUE_REC
```

Sources: [main/input.c:1-69](), [main/slvgl.c:1-236]()

## Button Input Processing

The button input system uses ESP-ADF peripheral services to manage GPIO-based buttons. Two buttons are configured:

| Button | GPIO | User ID | Function |
|--------|------|---------|----------|
| BOOT/CONFIG | `GPIO_NUM_0` | `INPUT_KEY_USER_ID_REC` | Recording trigger |
| MUTE | `GPIO_NUM_1` | `INPUT_KEY_USER_ID_MUTE` | Audio mute/unmute |

**Button Input Flow**
```mermaid
sequenceDiagram
    participant User
    participant GPIO as "GPIO Hardware"
    participant PERIPH as "periph_button"
    participant IKS as "input_key_service"
    participant CB as "cb_iks"
    participant AUDIO as "Audio System"
    
    User->>GPIO: "Button Press"
    GPIO->>PERIPH: "GPIO Interrupt"
    PERIPH->>IKS: "Button Event"
    IKS->>CB: "Key Service Event"
    
    alt "MUTE Button Press/Release"
        CB->>AUDIO: "init_adc()"
        Note over CB,AUDIO: "Unmute audio input"
    end
    
    alt "Other Button Events"
        CB->>CB: "Process Event"
        Note over CB: "Future functionality"
    end
```

Sources: [main/input.c:14-28](), [main/input.c:30-40](), [main/input.c:42-68]()

### Button Initialization

The button system initialization involves two steps:

1. **Peripheral Button Setup** - Configures GPIO pins as button inputs
2. **Input Key Service Setup** - Creates service for button event processing

The `init_buttons()` function configures GPIO pins 0 and 1 as button inputs with a bitmask configuration:

```c
periph_button_cfg_t cfg_btn = {
    .gpio_mask = ((1ULL << GPIO_NUM_0) | (1ULL << GPIO_NUM_1)),
};
```

The `init_input_key_service()` function maps each GPIO to a user-defined button ID and sets up the event callback system.

Sources: [main/input.c:30-40](), [main/input.c:42-68]()

## Touch Input Processing

Touch input is only available on ESP32-S3 Box devices and supports two touch controller types:

- **GT911** - Primary touch controller (addresses `0x5D` or `0x14`)
- **TT21100** - Alternative touch controller (address `0x24`)

**Touch Controller Detection and Initialization**
```mermaid
graph TD
    subgraph "Hardware Detection"
        I2C_PROBE["i2c_bus_probe_addr"]
        GT911_ADDR1["GT911 Address 0x5D"]
        GT911_ADDR2["GT911 Address 0x14"] 
        TT21100_ADDR["TT21100 Address 0x24"]
    end
    
    subgraph "Controller Initialization"
        GT911_INIT["esp_lcd_touch_new_i2c_gt911"]
        TT21100_INIT["esp_lcd_touch_new_i2c_tt21100"]
    end
    
    subgraph "LVGL Integration"
        LVGL_PORT["lvgl_port_add_touch"]
        TOUCH_CFG["lvgl_port_touch_cfg_t"]
        CURSOR["lv_indev_set_cursor"]
    end
    
    I2C_PROBE --> GT911_ADDR1
    I2C_PROBE --> GT911_ADDR2
    I2C_PROBE --> TT21100_ADDR
    
    GT911_ADDR1 --> GT911_INIT
    GT911_ADDR2 --> GT911_INIT
    TT21100_ADDR --> TT21100_INIT
    
    GT911_INIT --> TOUCH_CFG
    TT21100_INIT --> TOUCH_CFG
    TOUCH_CFG --> LVGL_PORT
    LVGL_PORT --> CURSOR
```

Sources: [main/slvgl.c:147-235]()

### Touch Controller Configuration

Each touch controller requires specific configuration:

**GT911 Configuration:**
- I2C addresses: `0x5D` (primary) or `0x14` (backup)
- Resolution: `LCD_H_RES` x `LCD_V_RES`
- No axis mirroring by default

**TT21100 Configuration:**
- I2C address: `0x24`
- Resolution: `LCD_H_RES` x `LCD_V_RES`  
- X-axis mirroring enabled

Both controllers use a 400kHz I2C clock speed and integrate with LVGL through the `lvgl_port_add_touch()` function.

Sources: [main/slvgl.c:132-145](), [main/slvgl.c:180-196]()

## LVGL Event Handling

LVGL event handling manages screen interactions and integrates with Willow's display timeout system. The primary event handlers are:

### Screen Event Handler (`cb_scr`)

Processes touch events on the main screen to manage display timeout and backlight:

```mermaid
stateDiagram-v2
    [*] --> TouchDetected
    TouchDetected --> Pressed: LV_EVENT_PRESSED
    TouchDetected --> Released: LV_EVENT_RELEASED
    
    Pressed --> DisplayOn: "display_set_backlight(true)"
    Pressed --> TimerStart: "reset_timer(display_timeout, true)"
    
    Released --> TimerReset: "reset_timer(display_timeout, false)"
    
    DisplayOn --> [*]
    TimerStart --> [*] 
    TimerReset --> [*]
```

Sources: [main/slvgl.c:61-77]()

### Button Event Handler (`cb_btn_cancel`)

Handles UI button presses, specifically the cancel button:

```c
void cb_btn_cancel(lv_event_t *ev)
{
    ESP_LOGD(TAG, "btn_cancel pressed");
    q_msg msg = MSG_STOP;
    xQueueSend(q_rec, &msg, 0);
}
```

This callback sends a `MSG_STOP` message to the recording queue `q_rec` to terminate audio recording operations.

Sources: [main/slvgl.c:54-59]()

## Display Timeout Integration

The input handling system integrates with Willow's display timeout mechanism:

- **Touch Events** reset the display timeout timer
- **Press Events** turn on the backlight and start the timeout timer  
- **Release Events** reset the timeout timer without starting it

The timeout value is configurable via `config_get_int("display_timeout", DEFAULT_DISPLAY_TIMEOUT)`.

**Display Timeout Event Flow**
```mermaid
graph LR
    TOUCH_EVENT["Touch Event"] --> CB_SCR["cb_scr"]
    CB_SCR --> TIMER_RESET["reset_timer"]
    CB_SCR --> BACKLIGHT["display_set_backlight"]
    TIMER_RESET --> DISPLAY_TIMER["hdl_display_timer"]
    BACKLIGHT --> DISPLAY_SYS["Display System"]
```

Sources: [main/slvgl.c:65-71]()

## Hardware Support Matrix

| Hardware | Button Support | Touch Support | Touch Controller |
|----------|---------------|---------------|------------------|
| ESP32-S3 Box | ✓ | ✓ | GT911/TT21100 |
| ESP32-S3 Box-3 | ✓ | ✓ | GT911/TT21100 |
| Other Devices | ✓ | ✗ | N/A |

Touch screen support is automatically detected and configured only for supported hardware types. Other devices only support GPIO button input.

Sources: [main/slvgl.c:152-160]()

---

# Page: Network and Communication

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

# Page: Network Connectivity

# Network Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/http.c](main/http.c)
- [main/http.h](main/http.h)
- [main/net/ethernet.c](main/net/ethernet.c)
- [main/network.c](main/network.c)
- [main/network.h](main/network.h)
- [main/ui.c](main/ui.c)

</details>



This document covers Willow's network connectivity infrastructure, including WiFi and Ethernet initialization, IP configuration, network time synchronization (SNTP), and network status management. For WebSocket communication with Willow Application Server, see [WAS Integration](#6.2). For integration with external automation systems, see [External Endpoints](#6.3). For HTTP client utilities, see [HTTP Client Services](#6.4).

## Network Architecture Overview

Willow supports both WiFi and Ethernet connectivity through a unified network abstraction layer. The system automatically configures network interfaces, manages connectivity states, and provides time synchronization services.

### Network Initialization Flow

```mermaid
flowchart TD
    Start["System Startup"] --> Check["CONFIG_WILLOW_ETHERNET?"]
    Check -->|Yes| InitEth["init_ethernet()"]
    Check -->|No| InitWiFi["init_wifi()"]
    
    InitWiFi --> CreateNetif["esp_netif_create_default_wifi_sta()"]
    CreateNetif --> RegisterHandlers["Register Event Handlers"]
    RegisterHandlers --> WiFiConfig["Configure WiFi Settings"]
    WiFiConfig --> StartWiFi["esp_wifi_start()"]
    StartWiFi --> ConnectWiFi["esp_wifi_connect()"]
    ConnectWiFi --> WaitConnection["Wait for WIFI_BIT_CONNECTED"]
    
    InitEth --> CreateSPI["Initialize SPI Bus"]
    CreateSPI --> ConfigW5500["Configure W5500 MAC/PHY"]
    ConfigW5500 --> StartEth["esp_eth_start()"]
    StartEth --> WaitEthUp["Wait for Interface Up"]
    
    WaitConnection --> SetHostname["set_hostname()"]
    WaitEthUp --> SetHostname
    SetHostname --> InitSNTP["init_sntp()"]
    InitSNTP --> StartSNTP["start_sntp()"]
    StartSNTP --> Ready["Network Ready"]
```

Sources: [main/network.c:164-253](), [main/net/ethernet.c:80-192]()

### Network Components Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        AppMain["app_main"]
        UI["UI System"]
    end
    
    subgraph "Network Management"
        NetManager["Network Manager"]
        HostnameManager["set_hostname()"]
        SNTPClient["SNTP Client"]
    end
    
    subgraph "Connectivity Layers"
        WiFiStack["WiFi Stack"]
        EthStack["Ethernet Stack"]
        HTTPClient["HTTP Client"]
    end
    
    subgraph "Event System"
        WiFiEvents["hdlr_ev_wifi()"]
        IPEvents["hdlr_ev_ip()"]
        EthEvents["eth_event_handler()"]
    end
    
    subgraph "Hardware Abstraction"
        ESP32WiFi["ESP32 WiFi"]
        W5500["W5500 SPI Ethernet"]
        SPIBus["SPI Bus"]
    end
    
    subgraph "Configuration"
        ConfigSystem["Configuration System"]
        NVSCredentials["NVS WiFi Credentials"]
    end
    
    AppMain --> NetManager
    NetManager --> WiFiStack
    NetManager --> EthStack
    NetManager --> SNTPClient
    
    WiFiStack --> WiFiEvents
    EthStack --> EthEvents
    WiFiEvents --> IPEvents
    EthEvents --> IPEvents
    
    WiFiStack --> ESP32WiFi
    EthStack --> W5500
    W5500 --> SPIBus
    
    ConfigSystem --> NVSCredentials
    NVSCredentials --> WiFiStack
    
    NetManager --> HostnameManager
    IPEvents --> UI
```

Sources: [main/network.c:1-262](), [main/net/ethernet.c:1-193](), [main/http.c:1-86]()

## WiFi Connectivity

WiFi connectivity is managed through the `init_wifi()` function, which configures the ESP32's built-in WiFi interface in station mode.

### WiFi Configuration

The WiFi configuration includes several advanced features:

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| BSS Transition Management | `btm_enabled = 1` | Support for seamless roaming |
| Multi-band Operation | `mbo_enabled = 1` | Enhanced band selection |
| Radio Resource Management | `rm_enabled = 1` | Improved network efficiency |
| Authentication Mode | `WIFI_AUTH_WPA2_PSK` | Minimum security requirement |
| Scan Method | `WIFI_ALL_CHANNEL_SCAN` | Comprehensive AP discovery |
| Connection Strategy | `WIFI_CONNECT_AP_BY_SIGNAL` | Connect to strongest signal |

### WiFi Event Handling

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: esp_wifi_connect()
    Connecting --> Connected: WIFI_EVENT_STA_CONNECTED
    Connected --> IPAssigned: IP_EVENT_STA_GOT_IP
    IPAssigned --> [*]: Network Ready
    
    Connected --> Disconnected: WIFI_EVENT_STA_DISCONNECTED
    Disconnected --> Connecting: Auto-reconnect
    
    note right of IPAssigned: xEventGroupSetBits(hdl_evg, WIFI_BIT_CONNECTED)
```

The system implements automatic reconnection logic in `hdlr_ev_wifi()` when disconnection events occur, unless the system is restarting.

Sources: [main/network.c:133-161](), [main/network.c:164-253]()

## Ethernet Connectivity

Ethernet support is provided through the W5500 SPI-to-Ethernet controller. This feature is enabled by the `CONFIG_WILLOW_ETHERNET` build configuration.

### W5500 Hardware Configuration

The W5500 controller uses the following GPIO assignments:

| Signal | GPIO | Purpose |
|--------|------|---------|
| CS (Chip Select) | 10 | SPI device selection |
| INT (Interrupt) | 14 | Link status notifications |
| RST (Reset) | 9 | Hardware reset control |
| MISO | 13 | SPI data input |
| MOSI | 11 | SPI data output |
| SCLK | 12 | SPI clock |

### Ethernet Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "init_ethernet()"
    participant SPI as "SPI Bus"
    participant W5500 as "W5500 MAC/PHY"
    participant NetIF as "esp_netif"
    participant Events as "Event System"
    
    Main->>SPI: spi_bus_initialize()
    Main->>SPI: spi_bus_add_device()
    Main->>W5500: esp_eth_mac_new_w5500()
    Main->>W5500: esp_eth_phy_new_w5500()
    Main->>W5500: esp_eth_driver_install()
    Main->>W5500: esp_eth_ioctl(SET_MAC_ADDR)
    Main->>NetIF: esp_netif_attach()
    Main->>Events: esp_event_handler_register()
    Main->>W5500: esp_eth_start()
    W5500->>Events: ETHERNET_EVENT_START
    W5500->>Events: ETHERNET_EVENT_CONNECTED
    W5500->>Events: IP_EVENT_ETH_GOT_IP
    Events->>Main: Network Interface Up
```

Sources: [main/net/ethernet.c:80-192](), [main/net/ethernet.c:23-29]()

## Network Time Synchronization

Willow implements SNTP (Simple Network Time Protocol) for accurate timekeeping, essential for secure communications and logging.

### SNTP Configuration

The SNTP client supports multiple server configuration modes:

```mermaid
flowchart LR
    ConfigCheck["ntp_config setting"] --> DHCP["DHCP Mode"]
    ConfigCheck --> Host["Host Mode"]
    
    DHCP --> DHCPServer["esp_sntp_servermode_dhcp(1)"]
    Host --> CustomHost["esp_sntp_setservername(0, ntp_host)"]
    
    DHCPServer --> SNTPStart["esp_netif_sntp_start()"]
    CustomHost --> SNTPStart
    
    SNTPStart --> SyncCallback["cb_sntp()"]
    SyncCallback --> TimeSync["System Time Updated"]
```

### Time Synchronization Callback

The `cb_sntp()` function logs successful time synchronization events, displaying both the synchronized timestamp and the server information (hostname or IP address).

Sources: [main/network.c:79-117](), [main/network.c:35-50]()

## Hostname Management

Device hostname generation follows a predictable pattern based on the device's MAC address to ensure unique network identification.

### Hostname Generation Process

```mermaid
flowchart TD
    Start["set_hostname()"] --> ReadMAC["esp_read_mac()"]
    ReadMAC --> WaitNetif["Wait for Network Interface"]
    WaitNetif --> FormatName["Format: willow-XXXXXXXXXXXX"]
    FormatName --> SetHostname["esp_netif_set_hostname()"]
    
    FormatName --> Example["Example: willow-aabbccddeeff"]
```

The hostname format uses all six bytes of the MAC address in hexadecimal format, creating identifiers like `willow-001122334455`.

Sources: [main/network.c:52-77]()

## Network Status Integration

Network connectivity status is integrated with the UI system to provide user feedback during connection establishment.

### UI Status Updates

The network system updates specific UI labels to reflect connection progress:

| State | UI Element | Message |
|-------|------------|---------|
| WiFi Connecting | `lbl_ln4` | "Connecting to Wi-Fi..." |
| Ethernet Connecting | `lbl_ln4` | "Connecting to Ethernet ..." |
| Connection Failed | `lbl_ln3`/`lbl_ln4` | Error messages via `ui_pr_err()` |

These updates occur within LVGL port locks to ensure thread-safe UI operations.

Sources: [main/network.c:191-196](), [main/net/ethernet.c:86-91](), [main/ui.c:109-144]()

---

# Page: WAS Integration

# WAS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/was.c](main/was.c)
- [main/was.h](main/was.h)

</details>



## Purpose and Scope

The WAS (Willow Application Server) Integration system provides real-time bidirectional communication between Willow devices and the Willow Application Server using WebSocket protocols. This system handles voice command processing, device notifications, configuration updates, and coordination between multiple devices in a Willow ecosystem.

For information about network connectivity setup, see [Network Connectivity](#6.1). For details about external endpoint integrations with other services, see [External Endpoints](#6.3).

## Architecture Overview

The WAS integration is built around a WebSocket client that maintains persistent connections with the Willow Application Server. The system processes incoming commands, sends device status updates, and coordinates multi-device wake word detection.

### Core Components

```mermaid
graph TB
    subgraph "WAS Integration Layer"
        WSClient["esp_websocket_client_handle_t hdl_wc"]
        EventHandler["cb_ws_event()"]
        ConnMgr["Connection Manager"]
    end
    
    subgraph "Message Processing"
        JSONParser["cJSON Message Parser"]
        CmdDispatcher["Command Dispatcher"]
        ResponseHandler["Response Handler"]
    end
    
    subgraph "Communication Types"
        HelloGoodbye["Hello/Goodbye Messages"]
        WakeCoord["Wake Coordination"]
        NotifySystem["Notification System"]
        ConfigMgmt["Configuration Management"]
        EndpointProxy["Endpoint Proxy"]
    end
    
    subgraph "Integration Points"
        AudioSys["Audio System"]
        UISystem["UI System (LVGL)"]
        ConfigSys["Configuration System"]
        NetworkSys["Network Layer"]
    end
    
    WSClient --> EventHandler
    EventHandler --> JSONParser
    JSONParser --> CmdDispatcher
    CmdDispatcher --> HelloGoodbye
    CmdDispatcher --> WakeCoord
    CmdDispatcher --> NotifySystem
    CmdDispatcher --> ConfigMgmt
    CmdDispatcher --> EndpointProxy
    
    ConnMgr --> WSClient
    ResponseHandler --> AudioSys
    ResponseHandler --> UISystem
    NotifySystem --> UISystem
    ConfigMgmt --> ConfigSys
    WSClient --> NetworkSys
```

**Sources:** [main/was.c:1-764](), [main/was.h:1-9]()

## WebSocket Communication Protocol

The WAS integration uses a JSON-based message protocol over WebSocket connections. Messages are structured with specific command types and data payloads.

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant Device as "Willow Device"
    participant WS as "WebSocket Client"
    participant WAS as "WAS Server"
    
    Device->>WS: init_was()
    WS->>WAS: Connect WebSocket
    WAS->>WS: WEBSOCKET_EVENT_CONNECTED
    WS->>WAS: send_hello_goodbye("hello")
    WS->>WAS: request_config() (if needed)
    
    Note over WS,WAS: Normal Operation
    WAS->>WS: Commands/Notifications
    WS->>WAS: Responses/Status Updates
    
    Device->>WS: deinit_was()
    WS->>WAS: send_hello_goodbye("goodbye")
    WS->>WAS: Close Connection
    WAS->>WS: WEBSOCKET_EVENT_CLOSED
    WS->>WS: Automatic Reconnection
```

**Sources:** [main/was.c:382-421](), [main/was.c:371-380](), [main/was.c:514-570]()

### Message Types and Handlers

The system processes multiple message types through the `cb_ws_event` callback function:

| Message Type | Purpose | Handler Location |
|--------------|---------|------------------|
| `hello`/`goodbye` | Device registration and deregistration | [main/was.c:514-570]() |
| `wake_result` | Multi-device wake word coordination | [main/was.c:74-88]() |
| `result` | Voice command processing results | [main/was.c:90-117]() |
| `config` | Runtime configuration updates | [main/was.c:119-126]() |
| `nvs` | Network credentials and WAS URL updates | [main/was.c:128-200]() |
| `notify` | Remote notifications and alerts | [main/was.c:205-287]() |
| `identify` | Device location/identification | [main/was.c:290-304]() |
| `ota_start` | Over-the-air firmware updates | [main/was.c:306-316]() |
| `restart` | Remote device restart | [main/was.c:318-332]() |
| `endpoint` | Proxy commands to external services | [main/was.c:444-484]() |

**Sources:** [main/was.c:48-351]()

## Wake Word Coordination

The WAS system implements a multi-device wake word coordination system that prevents multiple devices from responding to the same wake phrase.

### Multiwake Protocol

```mermaid
sequenceDiagram
    participant Device1 as "Device 1"
    participant Device2 as "Device 2"
    participant WAS as "WAS Server"
    
    Note over Device1,Device2: Wake word detected simultaneously
    Device1->>WAS: send_wake_start(wake_volume)
    Device2->>WAS: send_wake_start(wake_volume)
    
    WAS->>Device1: wake_result: {"won": true}
    WAS->>Device2: wake_result: {"won": false}
    
    Device2->>Device2: audio_recorder_trigger_stop()
    Device1->>Device1: Continue processing
    Device1->>WAS: send_wake_end()
```

The multiwake system is controlled by the `multiwake` configuration option and uses wake volume levels to determine which device should handle the voice command.

**Sources:** [main/was.c:572-607](), [main/was.c:609-641](), [main/was.c:74-88]()

## Notification System

The WAS integration includes a comprehensive notification system that supports audio playback, display updates, and backlight control.

### Notification Data Structure

```c
struct notify_data {
    uint64_t id;
    char *audio_url;
    bool backlight;
    bool backlight_max;
    bool cancel;
    char *text;
    int repeat;
    int strobe_period_ms;
    int volume;
};
```

### Notification Processing Flow

```mermaid
flowchart TD
    NotifyCmd["Notify Command Received"]
    ParseData["Parse notification data"]
    CreateTask["xTaskCreatePinnedToCore(notify_task)"]
    
    subgraph "notify_task Execution"
        UpdateUI["Update LVGL Display"]
        SetBacklight["Configure Backlight/Strobe"]
        PlayAudio["Play Audio (repeated)"]
        SendDone["Send notify_done message"]
    end
    
    NotifyCmd --> ParseData
    ParseData --> CreateTask
    CreateTask --> UpdateUI
    UpdateUI --> SetBacklight
    SetBacklight --> PlayAudio
    PlayAudio --> SendDone
    
    CancelCmd["Cancel Command"] --> StopAudio["esp_audio_stop()"]
    StopAudio --> SetCancelFlag["notify_active->cancel = true"]
```

**Sources:** [main/was.c:33-43](), [main/was.c:650-764](), [main/was.c:205-287]()

## Connection Management

The WAS client implements automatic reconnection and connection state management.

### Connection State Functions

```mermaid
graph LR
    InitWAS["init_was()"] --> CreateClient["esp_websocket_client_init()"]
    CreateClient --> RegisterEvents["esp_websocket_register_events()"]
    RegisterEvents --> StartClient["esp_websocket_client_start()"]
    
    CheckConn["was_is_connected()"] --> IsConnected{"Connected?"}
    IsConnected -->|Yes| ReturnTrue["return true"]
    IsConnected -->|No Wait| WaitLoop["Wait loop with timeout"]
    IsConnected -->|No Skip| ReturnFalse["return false"]
    
    WaitLoop --> CheckAgain["Check connection"]
    CheckAgain -->|Connected| ReturnTrue
    CheckAgain -->|Timeout| ShowError["ui_pr_err()"]
    
    DeinitWAS["deinit_was()"] --> SendGoodbye["send_hello_goodbye('goodbye')"]
    SendGoodbye --> CreateDeinitTask["xTaskCreate(was_deinit_task)"]
    CreateDeinitTask --> CloseClient["esp_websocket_client_close()"]
```

**Sources:** [main/was.c:382-421](), [main/was.c:423-442](), [main/was.c:371-380](), [main/was.c:353-369]()

## Configuration Integration

The WAS system integrates with Willow's configuration management to receive runtime updates and network credential changes.

### Configuration Update Process

When the WAS server sends configuration updates, the system:

1. **Runtime Config**: Updates stored in SPIFFS filesystem via `config_write()`
2. **Network Credentials**: Updates WiFi SSID/PSK and WAS URL in NVS storage
3. **System Restart**: Triggers device restart to apply network changes

**Sources:** [main/was.c:119-126](), [main/was.c:128-200]()

## Endpoint Proxy System

The WAS integration provides a proxy mechanism for sending commands to external endpoints through the WAS server.

### Endpoint Message Format

```json
{
  "cmd": "endpoint",
  "data": {
    // Original endpoint command data
  }
}
```

The `was_send_endpoint()` function wraps endpoint commands and forwards them through the WebSocket connection, enabling centralized routing through the WAS server.

**Sources:** [main/was.c:444-484]()

## Error Handling and Reliability

The system implements several reliability mechanisms:

- **Automatic Reconnection**: Configured with `WAS_RECONNECT_TIMEOUT_MS` (10 seconds)
- **Connection Validation**: `was_is_connected()` with optional waiting
- **Task-based Cleanup**: Proper WebSocket client shutdown in separate task
- **JSON Validation**: Comprehensive parsing with error handling
- **Memory Management**: Proper cleanup of dynamically allocated strings and JSON objects

**Sources:** [main/was.c:25](), [main/was.c:423-442](), [main/was.c:353-369]()

---

# Page: External Endpoints

# External Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/endpoint/hass.c](main/endpoint/hass.c)
- [main/endpoint/openhab.c](main/endpoint/openhab.c)
- [main/endpoint/rest.c](main/endpoint/rest.c)

</details>



This document covers Willow's external endpoint integration system, which enables communication with home automation platforms and external services. The system provides standardized interfaces for sending voice commands and receiving responses from Home Assistant, REST APIs, and OpenHAB systems.

For network connectivity and HTTP client details, see [Network Connectivity](#6.1) and [HTTP Client Services](#6.4). For WebSocket communication with the Willow Application Server, see [WAS Integration](#6.2).

## Overview

The external endpoints system consists of three main integrations that allow Willow to communicate with external automation systems:

```mermaid
graph TB
    subgraph "Willow Device"
        AUDIO["Audio System"]
        ENDPOINT_MGR["Endpoint Manager"]
        HTTP_CLIENT["HTTP Client"]
        WS_CLIENT["WebSocket Client"]
        UI["LVGL UI"]
    end
    
    subgraph "External Services"
        HASS["Home Assistant<br/>homeassistant.local:8123"]
        REST_API["Generic REST API<br/>Configurable URL"]
        OPENHAB["OpenHAB<br/>Configurable URL"]
    end
    
    AUDIO --> ENDPOINT_MGR
    ENDPOINT_MGR --> HTTP_CLIENT
    ENDPOINT_MGR --> WS_CLIENT
    
    HTTP_CLIENT --> HASS
    HTTP_CLIENT --> REST_API
    HTTP_CLIENT --> OPENHAB
    WS_CLIENT --> HASS
    
    HASS --> UI
    REST_API --> UI
    OPENHAB --> UI
```

**Sources:** [main/endpoint/hass.c:1-489](), [main/endpoint/rest.c:1-97](), [main/endpoint/openhab.c:1-94]()

## Home Assistant Integration

The Home Assistant integration provides the most sophisticated external endpoint support, with dual communication methods and advanced response processing.

### Architecture Overview

```mermaid
graph TB
    subgraph "HASS Integration Components"
        HASS_INIT["init_hass()"]
        HASS_SEND["hass_send()"]
        PIPELINE_CHECK["hass_check_assist_pipeline()"]
        WS_CLIENT["WebSocket Client"]
        HTTP_POST["HTTP POST Client"]
    end
    
    subgraph "Home Assistant Server"
        COMPONENTS_API["/api/components"]
        CONVERSATION_API["/api/conversation/process"]
        WEBSOCKET_API["/api/websocket"]
        ASSIST_PIPELINE["Assist Pipeline Component"]
    end
    
    HASS_INIT --> PIPELINE_CHECK
    PIPELINE_CHECK --> COMPONENTS_API
    COMPONENTS_API --> ASSIST_PIPELINE
    
    HASS_SEND --> WS_CLIENT
    HASS_SEND --> HTTP_POST
    
    WS_CLIENT --> WEBSOCKET_API
    HTTP_POST --> CONVERSATION_API
    
    WEBSOCKET_API --> ASSIST_PIPELINE
    CONVERSATION_API --> ASSIST_PIPELINE
```

**Sources:** [main/endpoint/hass.c:461-467](), [main/endpoint/hass.c:452-459](), [main/endpoint/hass.c:275-312]()

### Communication Protocols

The system automatically selects between WebSocket and HTTP based on server capabilities:

| Protocol | Condition | Endpoint | Authentication |
|----------|-----------|----------|----------------|
| WebSocket | `assist_pipeline` component detected | `/api/websocket` | Bearer token in JSON auth message |
| HTTP POST | `assist_pipeline` component not found | `/api/conversation/process` | Bearer token in Authorization header |

**Configuration Parameters:**
- `hass_host` (default: "homeassistant.local")
- `hass_port` (default: 8123)  
- `hass_tls` (default: false)
- `hass_token` (default: "your_ha_token")

**Sources:** [main/endpoint/hass.c:20-23](), [main/endpoint/hass.c:212-235]()

### WebSocket Implementation

The WebSocket client handles real-time communication with Home Assistant's Assist Pipeline:

```mermaid
sequenceDiagram
    participant WC as "WebSocket Client"
    participant HASS as "Home Assistant"
    participant AP as "Assist Pipeline"
    
    WC->>HASS: Connect to /api/websocket
    HASS->>WC: {"type":"auth_required"}
    WC->>HASS: {"type":"auth","access_token":"token"}
    HASS->>WC: {"type":"auth_ok"}
    
    WC->>HASS: {"type":"assist_pipeline/run","input":{"text":"command"}}
    HASS->>AP: Process command
    AP->>HASS: {"event":{"type":"intent-end","data":{...}}}
    HASS->>WC: Intent response with speech
    AP->>HASS: {"event":{"type":"run-end"}}
    HASS->>WC: Run completion
```

**Key Functions:**
- `init_hass_ws_client()` - Initializes WebSocket connection
- `cb_ws_event()` - Handles WebSocket events and response parsing
- `hass_send_ws()` - Sends commands via WebSocket

**Sources:** [main/endpoint/hass.c:237-259](), [main/endpoint/hass.c:45-210](), [main/endpoint/hass.c:380-450]()

### HTTP POST Implementation

For servers without Assist Pipeline support, the system falls back to HTTP POST:

```mermaid
sequenceDiagram
    participant HC as "HTTP Client"
    participant HASS as "Home Assistant API"
    
    HC->>HASS: POST /api/conversation/process
    Note over HC,HASS: Headers:<br/>Authorization: Bearer token<br/>Content-Type: application/json
    HC->>HASS: {"text": "turn on lights"}
    HASS->>HC: {"response": {"response_type": "action_done"}}
    HC->>HC: Parse response_type
    HC->>HC: Update UI with status
```

**Sources:** [main/endpoint/hass.c:314-378]()

## REST Endpoint Integration

The REST integration provides a generic interface for communicating with arbitrary HTTP APIs.

### Configuration and Authentication

The REST client supports multiple authentication methods:

```mermaid
graph LR
    subgraph "Authentication Types"
        NONE["None"]
        HEADER["Header Auth"]
        BASIC["Basic Auth"]
    end
    
    subgraph "Configuration"
        REST_URL["rest_url"]
        AUTH_TYPE["rest_auth_type"]
        AUTH_HEADER["rest_auth_header"]
        AUTH_USER["rest_auth_user"]
        AUTH_PASS["rest_auth_pass"]
    end
    
    AUTH_TYPE --> NONE
    AUTH_TYPE --> HEADER
    AUTH_TYPE --> BASIC
    
    HEADER --> AUTH_HEADER
    BASIC --> AUTH_USER
    BASIC --> AUTH_PASS
```

**Configuration Parameters:**
- `rest_url` (default: "http://your_rest_url")
- `rest_auth_type` (default: "None")
- `rest_auth_header` (default: "")
- `rest_auth_user` (default: "")
- `rest_auth_pass` (default: "")

**Sources:** [main/endpoint/rest.c:16-21](), [main/endpoint/rest.c:33-51]()

### Request Processing

The `rest_send()` function handles the complete request lifecycle:

1. Initialize HTTP client via `init_http_client()`
2. Configure authentication based on `rest_auth_type`
3. Send POST request with `application/json` content type
4. Process response and update UI
5. Call appropriate callback (`war.fn_ok()` or `war.fn_err()`)

**Sources:** [main/endpoint/rest.c:24-96]()

## OpenHAB Integration

The OpenHAB integration targets the OpenHAB voice interpreter REST API for natural language processing.

### API Communication

```mermaid
graph TB
    subgraph "OpenHAB Client"
        OPENHAB_SEND["openhab_send()"]
        JSON_PARSER["cJSON Parser"]
        HTTP_CLIENT["HTTP Client"]
    end
    
    subgraph "OpenHAB Server"
        VOICE_API["/rest/voice/interpreters"]
        NLP_ENGINE["NLP Engine"]
    end
    
    OPENHAB_SEND --> JSON_PARSER
    JSON_PARSER --> HTTP_CLIENT
    HTTP_CLIENT --> VOICE_API
    VOICE_API --> NLP_ENGINE
    
    NLP_ENGINE --> HTTP_CLIENT
    HTTP_CLIENT --> OPENHAB_SEND
```

**Configuration Parameters:**
- `openhab_url` (default: "your_openhab_token")
- `openhab_token` (default: "http://your_openhab_url")

**Request Format:**
- Method: HTTP POST
- Endpoint: `{openhab_url}/rest/voice/interpreters`
- Content-Type: `text/plain`
- Authentication: Basic auth with token as username
- Body: Plain text command extracted from JSON input

**Sources:** [main/endpoint/openhab.c:16-17](), [main/endpoint/openhab.c:19](), [main/endpoint/openhab.c:23-93]()

## Common Response Handling

All external endpoints follow a consistent response handling pattern:

### Audio Response Integration

Each endpoint integrates with the audio system through the `war` (Willow Audio Response) structure:

```mermaid
graph TB
    subgraph "Response Processing"
        ENDPOINT["External Endpoint"]
        RESPONSE_PARSER["Response Parser"]
        WAR_CALLBACKS["WAR Callbacks"]
        AUDIO_SYSTEM["Audio System"]
        UI_SYSTEM["LVGL UI"]
    end
    
    ENDPOINT --> RESPONSE_PARSER
    RESPONSE_PARSER --> WAR_CALLBACKS
    WAR_CALLBACKS --> AUDIO_SYSTEM
    WAR_CALLBACKS --> UI_SYSTEM
    
    WAR_CALLBACKS --> OK_CALLBACK["war.fn_ok()"]
    WAR_CALLBACKS --> ERR_CALLBACK["war.fn_err()"]
```

**Sources:** [main/endpoint/hass.c:167-169](), [main/endpoint/rest.c:67-74](), [main/endpoint/openhab.c:68-71]()

### UI Status Updates

All endpoints update the LVGL interface with response information:

- `lbl_ln4` - Status label (e.g., "Response:", "Command status:")
- `lbl_ln5` - Response content or status message
- Display timeout reset via `hdl_display_timer`

**Sources:** [main/endpoint/hass.c:172-186](), [main/endpoint/rest.c:77-91](), [main/endpoint/openhab.c:77-88]()

## Error Handling and Resilience

### Connection Recovery

The Home Assistant WebSocket client implements automatic reconnection:

```mermaid
stateDiagram-v2
    [*] --> Connecting
    Connecting --> Connected : WebSocket established
    Connected --> Disconnected : Network error
    Disconnected --> Connecting : Auto-reconnect
    Connected --> Closed : Server closes connection  
    Closed --> Connecting : init_hass_ws_client()
```

**Sources:** [main/endpoint/hass.c:199-209]()

### HTTP Error Handling

All HTTP-based endpoints implement consistent error handling:

- Check `esp_err_t` return codes from HTTP operations
- Validate HTTP status codes (200-299 for success)
- Provide fallback error messages for UI display
- Log detailed error information for debugging

**Sources:** [main/endpoint/hass.c:289-291](), [main/endpoint/rest.c:56-62](), [main/endpoint/openhab.c:57-63]()

---

# Page: HTTP Client Services

# HTTP Client Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/endpoint/openhab.c](main/endpoint/openhab.c)
- [main/endpoint/rest.c](main/endpoint/rest.c)
- [main/http.c](main/http.c)
- [main/http.h](main/http.h)

</details>



## Purpose and Scope

The HTTP Client Services system provides standardized HTTP communication capabilities for Willow's integration with external web services and APIs. This system enables communication with REST endpoints, OpenHAB automation systems, and other HTTP-based services through a unified client interface with configurable authentication support.

For WebSocket-based communication with the Willow Application Server, see [WAS Integration](#6.2). For general network connectivity setup, see [Network Connectivity](#6.1).

## HTTP Client Core Services

The HTTP client core is implemented in [main/http.c]() and provides the fundamental HTTP communication primitives used throughout the system.

### Client Initialization

The `init_http_client()` function creates a configured HTTP client handle:

```c
esp_http_client_handle_t init_http_client(void)
```

This function initializes an ESP-IDF HTTP client with Willow-specific configuration, including the user agent string `WILLOW_USER_AGENT`.

### Request Methods

The system provides two primary request methods:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `http_get()` | HTTP GET requests | `hdl_hc`, `url`, `body`, `http_status` |
| `http_post()` | HTTP POST requests | `hdl_hc`, `url`, `ctype`, `data`, `body`, `http_status` |

Both methods utilize the internal `http_do()` function which handles the complete request lifecycle including connection opening, data transmission, header fetching, and response reading.

### HTTP Client Architecture

```mermaid
graph TB
    subgraph "HTTP Client Core"
        init_http_client["init_http_client()"]
        http_do["http_do()"]
        http_get["http_get()"]
        http_post["http_post()"]
        http_set_basic_auth["http_set_basic_auth()"]
    end
    
    subgraph "ESP-IDF Layer"
        esp_http_client_init["esp_http_client_init()"]
        esp_http_client_open["esp_http_client_open()"]
        esp_http_client_write["esp_http_client_write()"]
        esp_http_client_read_response["esp_http_client_read_response()"]
    end
    
    subgraph "Endpoint Implementations"
        rest_send["rest_send()"]
        openhab_send["openhab_send()"]
    end
    
    init_http_client --> esp_http_client_init
    http_get --> http_do
    http_post --> http_do
    http_do --> esp_http_client_open
    http_do --> esp_http_client_write
    http_do --> esp_http_client_read_response
    
    rest_send --> init_http_client
    rest_send --> http_post
    rest_send --> http_set_basic_auth
    
    openhab_send --> init_http_client
    openhab_send --> http_post
    openhab_send --> http_set_basic_auth
```

Sources: [main/http.c:1-86](), [main/http.h:1-5]()

## Authentication Support

The HTTP client system supports multiple authentication mechanisms to accommodate different external service requirements.

### Basic Authentication

The `http_set_basic_auth()` function configures HTTP Basic Authentication:

```c
esp_err_t http_set_basic_auth(const esp_http_client_handle_t hdl_hc, const char *username, const char *password)
```

This function sets the authentication type, username, and password on the HTTP client handle. It's used by both REST and OpenHAB endpoint implementations.

### Authentication Types

| Type | Implementation | Usage |
|------|----------------|-------|
| None | No authentication headers | Default configuration |
| Basic | Username/password via Basic Auth | OpenHAB token authentication |
| Header | Custom Authorization header | REST API keys and tokens |

### Authentication Flow

```mermaid
sequenceDiagram
    participant endpoint as "Endpoint Function"
    participant config as "Configuration System"
    participant http as "HTTP Client"
    participant server as "External Server"
    
    endpoint->>config: "Get auth_type configuration"
    config-->>endpoint: "Authentication type"
    
    alt "Header Authentication"
        endpoint->>config: "Get auth_header"
        config-->>endpoint: "Authorization header value"
        endpoint->>http: "esp_http_client_set_header(Authorization)"
    else "Basic Authentication"
        endpoint->>config: "Get username/password"
        config-->>endpoint: "Credentials"
        endpoint->>http: "http_set_basic_auth()"
    end
    
    endpoint->>http: "http_post()"
    http->>server: "HTTP Request with Auth"
    server-->>http: "HTTP Response"
    http-->>endpoint: "Response body and status"
```

Sources: [main/http.c:69-85](), [main/endpoint/rest.c:33-51](), [main/endpoint/openhab.c:46-51]()

## Endpoint Implementations

The HTTP Client Services are utilized by specific endpoint implementations for different external systems.

### REST Endpoint Implementation

The REST endpoint implementation in [main/endpoint/rest.c]() provides generic REST API communication capabilities.

#### Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `rest_url` | `"http://your_rest_url"` | Target REST API URL |
| `rest_auth_type` | `"None"` | Authentication method |
| `rest_auth_header` | `""` | Custom authorization header |
| `rest_auth_user` | `""` | Basic auth username |
| `rest_auth_pass` | `""` | Basic auth password |

#### REST Request Flow

The `rest_send()` function handles the complete REST communication cycle:

1. Initialize HTTP client via `init_http_client()`
2. Configure authentication based on `rest_auth_type`
3. Execute HTTP POST with JSON content type
4. Process response and update UI
5. Invoke success/error callbacks via `war.fn_ok()` or `war.fn_err()`

### OpenHAB Integration

The OpenHAB endpoint implementation in [main/endpoint/openhab.c]() provides specialized communication with OpenHAB automation systems.

#### OpenHAB Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `openhab_url` | `"your_openhab_token"` | OpenHAB server base URL |
| `openhab_token` | `"http://your_openhab_url"` | Authentication token |

#### OpenHAB Request Processing

The `openhab_send()` function implements OpenHAB-specific logic:

1. Parse incoming JSON to extract text command
2. Construct URL with `/rest/voice/interpreters` endpoint
3. Configure basic authentication using token
4. Send text command as plain text content type
5. Process response and update UI

### Endpoint Communication Flow

```mermaid
graph LR
    subgraph "Input Processing"
        json_input["JSON Input"]
        text_extract["Text Extraction"]
    end
    
    subgraph "HTTP Client Services"
        init_client["init_http_client()"]
        auth_config["Authentication Setup"]
        http_request["HTTP POST Request"]
    end
    
    subgraph "External Services"
        rest_api["REST API Endpoints"]
        openhab_api["OpenHAB /rest/voice/interpreters"]
    end
    
    subgraph "Response Processing"
        status_check["HTTP Status Check"]
        ui_update["UI Status Update"]
        callback["War Callbacks"]
    end
    
    json_input --> text_extract
    text_extract --> init_client
    init_client --> auth_config
    auth_config --> http_request
    
    http_request --> rest_api
    http_request --> openhab_api
    
    rest_api --> status_check
    openhab_api --> status_check
    status_check --> ui_update
    status_check --> callback
```

Sources: [main/endpoint/rest.c:24-96](), [main/endpoint/openhab.c:23-93]()

## Configuration Integration

The HTTP Client Services integrate with Willow's configuration system to provide flexible endpoint and authentication configuration.

### Configuration Retrieval

Both endpoint implementations use the `config_get_char()` function to retrieve configuration values with fallback defaults:

```c
auth_type = config_get_char("rest_auth_type", DEFAULT_AUTH_TYPE);
url = config_get_char("rest_url", DEFAULT_URL);
```

### Dynamic Configuration

Configuration values are retrieved at runtime for each request, allowing for dynamic reconfiguration without system restart. This enables:

- Runtime URL changes for different environments
- Authentication credential updates
- Endpoint switching between different external services

Sources: [main/endpoint/rest.c:33-53](), [main/endpoint/openhab.c:30-46]()

## Error Handling and Status Reporting

The HTTP Client Services implement comprehensive error handling and status reporting mechanisms.

### Error Detection

| Error Type | Detection Method | Response |
|------------|------------------|----------|
| HTTP Connection | `esp_http_client_open()` return code | Log error and abort |
| HTTP Write | `esp_http_client_write()` return value | Log error and return failure |
| HTTP Headers | `esp_http_client_fetch_headers()` return value | Log error and return failure |
| HTTP Status | Status code range check (200-299) | Set failure flag |

### Status Code Processing

Both REST and OpenHAB implementations check HTTP status codes:

```c
if (http_status >= 200 && http_status <= 299) {
    ok = true;
}
```

Successful responses (2xx status codes) trigger success callbacks, while other status codes trigger error callbacks.

### Logging and Diagnostics

The system provides comprehensive logging at different levels:

- `ESP_LOGI()` for successful operations and responses
- `ESP_LOGE()` for error conditions and failures
- `ESP_LOGV()` for verbose request details

Sources: [main/http.c:28-55](), [main/endpoint/rest.c:56-75](), [main/endpoint/openhab.c:57-71]()

## UI Integration

The HTTP Client Services integrate with Willow's LVGL-based user interface to provide visual feedback on HTTP operations.

### UI Status Updates

Both endpoint implementations update UI labels to display operation status:

```c
if (lvgl_port_lock(lvgl_lock_timeout)) {
    lv_label_set_text_static(lbl_ln4, "Command status:");
    lv_label_set_text(lbl_ln5, ok ? "Success" : "Error");
    lvgl_port_unlock();
}
```

### Display Management

After HTTP operations complete, the system resets the display timeout timer to ensure the status remains visible:

```c
reset_timer(hdl_display_timer, config_get_int("display_timeout", DEFAULT_DISPLAY_TIMEOUT), false);
```

### UI Element Management

The system manages UI element visibility and event callbacks:

- Shows response labels (`lbl_ln4`, `lbl_ln5`)
- Removes cancel button event callbacks
- Sets text alignment for status display
- Updates labels with response content or status messages

Sources: [main/endpoint/rest.c:77-93](), [main/endpoint/openhab.c:77-90]()

---

# Page: Hardware and Peripherals

# Hardware and Peripherals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/i2c.c](main/i2c.c)
- [main/i2c.h](main/i2c.h)
- [main/system.c](main/system.c)
- [main/system.h](main/system.h)
- [sdkconfig.defaults](sdkconfig.defaults)

</details>



This document covers Willow's hardware abstraction layer, peripheral management, and platform-specific functionality. It focuses on the low-level system components that interface directly with the ESP32-S3 hardware platform and manage peripheral devices.

For network-related hardware configuration, see [Network Connectivity](#6.1). For display hardware management, see [Display System](#5.1). For audio hardware configuration, see [Audio Processing Pipeline](#4.1).

## Hardware Platform Support

Willow supports multiple ESP32-S3 BOX hardware variants with automatic detection at runtime. The system identifies the target hardware platform and configures itself accordingly.

### Supported Hardware Types

The system defines hardware types in `enum willow_hw_t` with support for:

| Hardware Type | Configuration Flag | Description |
|---------------|-------------------|-------------|
| `WILLOW_HW_ESP32_S3_BOX` | `CONFIG_ESP32_S3_BOX_BOARD` | Standard ESP32-S3-BOX |
| `WILLOW_HW_ESP32_S3_BOX_LITE` | `CONFIG_ESP32_S3_BOX_LITE_BOARD` | ESP32-S3-BOX-Lite variant |
| `WILLOW_HW_ESP32_S3_BOX_3` | `CONFIG_ESP32_S3_BOX_3_BOARD` | ESP32-S3-BOX-3 variant |
| `WILLOW_HW_UNSUPPORTED` | None | Fallback for unsupported hardware |

### Hardware Detection Flow

```mermaid
flowchart TD
    START["System Initialization"] --> DETECT["set_hw_type()"]
    DETECT --> CHECK_BOX["Check CONFIG_ESP32_S3_BOX_BOARD"]
    DETECT --> CHECK_LITE["Check CONFIG_ESP32_S3_BOX_LITE_BOARD"] 
    DETECT --> CHECK_BOX3["Check CONFIG_ESP32_S3_BOX_3_BOARD"]
    
    CHECK_BOX -->|defined| SET_BOX["hw_type = WILLOW_HW_ESP32_S3_BOX"]
    CHECK_LITE -->|defined| SET_LITE["hw_type = WILLOW_HW_ESP32_S3_BOX_LITE"]
    CHECK_BOX3 -->|defined| SET_BOX3["hw_type = WILLOW_HW_ESP32_S3_BOX_3"]
    
    CHECK_BOX -->|not defined| UNSUPPORTED["hw_type = WILLOW_HW_UNSUPPORTED"]
    CHECK_LITE -->|not defined| UNSUPPORTED
    CHECK_BOX3 -->|not defined| UNSUPPORTED
    
    SET_BOX --> LOG["ESP_LOGD hardware type"]
    SET_LITE --> LOG
    SET_BOX3 --> LOG
    UNSUPPORTED --> LOG
    
    LOG --> INIT_I2C["init_i2c()"]
    INIT_I2C --> INIT_EVENT["init_ev_loop()"]
```

Sources: [main/system.c:33-45](), [main/system.h:3-9]()

## Peripheral Management

### I2C Bus Initialization

The system provides centralized I2C bus management for peripheral communication. The I2C subsystem is initialized during system startup with master mode configuration.

#### I2C Configuration

```mermaid
flowchart LR
    INIT["init_i2c()"] --> CONFIG["i2c_config_t"]
    CONFIG --> MODE["mode = I2C_MODE_MASTER"]
    CONFIG --> SDA_PULL["sda_pullup_en = GPIO_PULLUP_ENABLE"]
    CONFIG --> SCL_PULL["scl_pullup_en = GPIO_PULLUP_ENABLE"]
    CONFIG --> SPEED["master.clk_speed = 100000"]
    
    CONFIG --> GET_PINS["get_i2c_pins(I2C_NUM_0)"]
    GET_PINS --> CREATE_BUS["i2c_bus_create()"]
    CREATE_BUS --> HANDLE["hdl_i2c_bus"]
```

The I2C bus operates at 100 kHz with pull-up resistors enabled for both SDA and SCL lines. Platform-specific pin assignments are retrieved through the `get_i2c_pins()` function from the board abstraction layer.

Sources: [main/i2c.c:10-24](), [main/i2c.h:1-6]()

### GPIO and Pin Configuration

Hardware-specific GPIO configurations are managed through the ESP-IDF board support package. The system uses compile-time flags to determine the appropriate pin mappings for each supported hardware variant.

## System Configuration

### Build-Time Hardware Configuration

The system uses extensive build-time configuration through `sdkconfig.defaults` to optimize hardware performance and enable required features.

#### ESP32-S3 Platform Configuration

| Configuration Category | Key Settings | Purpose |
|------------------------|--------------|---------|
| CPU Performance | `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240` | 240MHz CPU frequency |
| Memory Optimization | `CONFIG_ESP32S3_DATA_CACHE_64KB` | 64KB data cache |
| SPIRAM Configuration | `CONFIG_SPIRAM_MODE_OCT`, `CONFIG_SPIRAM_SPEED_80M` | Octal SPIRAM at 80MHz |
| Compiler Optimization | `CONFIG_COMPILER_OPTIMIZATION_PERF` | Performance-optimized compilation |

#### Peripheral-Specific Configuration

```mermaid
graph TB
    subgraph "Audio Configuration"
        I2S_SUPPRESS["CONFIG_I2S_SUPPRESS_DEPRECATE_WARN"]
        SR_CONFIG["CONFIG_SR_MN_EN_MULTINET6_QUANT"]
        WW_CONFIG["CONFIG_SR_WN_WN9_ALEXA_MULTI"]
    end
    
    subgraph "Display Configuration"
        LCD_CONFIG["CONFIG_LCD_RGB_ISR_IRAM_SAFE=n"]
        LV_DISP["CONFIG_LV_DISP_DEF_REFR_PERIOD=10"]
        LV_FONT["CONFIG_LV_FONT_DEFAULT_MONTSERRAT_24"]
    end
    
    subgraph "Storage Configuration"
        SPIFFS_MAX["CONFIG_SPIFFS_MAX_PARTITIONS=6"]
        PARTITION_CUSTOM["CONFIG_PARTITION_TABLE_CUSTOM"]
        PARTITION_FILE["partitions_willow.csv"]
    end
    
    subgraph "Network Configuration"
        WIFI_STATIC["CONFIG_ESP_WIFI_STATIC_RX_BUFFER_NUM=10"]
        TCP_BUFFER["CONFIG_LWIP_TCP_SND_BUF_DEFAULT=23040"]
        HOSTNAME["CONFIG_LWIP_LOCAL_HOSTNAME=willow"]
    end
```

Sources: [sdkconfig.defaults:1-136]()

### Runtime System States

The system maintains state information through `enum willow_state` to track initialization progress and system readiness.

#### System State Transitions

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT: System Boot
    STATE_INIT --> STATE_NVS_OK: NVS Initialization Complete
    STATE_NVS_OK --> STATE_CONFIG_OK: Configuration Loaded
    STATE_CONFIG_OK --> STATE_READY: System Ready
    STATE_READY --> [*]: System Restart
    
    note right of STATE_INIT: Hardware detection and peripheral init
    note right of STATE_NVS_OK: Non-volatile storage accessible
    note right of STATE_CONFIG_OK: Runtime configuration validated
    note right of STATE_READY: All subsystems operational
```

Sources: [main/system.h:11-16]()

## Hardware Abstraction Layer

### System Initialization Sequence

The hardware abstraction layer provides a unified initialization sequence that works across all supported hardware variants.

```mermaid
sequenceDiagram
    participant MAIN as "app_main"
    participant SYSTEM as "init_system()"
    participant HW_DETECT as "set_hw_type()"
    participant I2C as "init_i2c()"
    participant EVENT as "init_ev_loop()"
    
    MAIN->>SYSTEM: Call init_system()
    SYSTEM->>HW_DETECT: Detect hardware variant
    HW_DETECT->>HW_DETECT: Check CONFIG flags
    HW_DETECT-->>SYSTEM: Set hw_type global
    
    SYSTEM->>I2C: Initialize I2C bus
    I2C->>I2C: Configure i2c_config_t
    I2C->>I2C: get_i2c_pins(I2C_NUM_0)
    I2C->>I2C: i2c_bus_create()
    I2C-->>SYSTEM: hdl_i2c_bus handle
    
    SYSTEM->>EVENT: Create default event loop
    EVENT-->>SYSTEM: ESP_OK
    SYSTEM-->>MAIN: System ready
```

Sources: [main/system.c:56-61]()

### Peripheral Handle Management

The system maintains global handles for hardware peripherals to provide consistent access across the application.

| Handle | Type | Purpose |
|--------|------|---------|
| `hdl_i2c_bus` | `i2c_bus_handle_t` | I2C bus communication |
| `hdl_pset` | `esp_periph_set_handle_t` | Peripheral set management |
| `hw_type` | `enum willow_hw_t` | Hardware variant identifier |
| `state` | `enum willow_state` | System state tracking |

## System Control and Reset Management

### Delayed Restart Mechanism

The system implements a delayed restart mechanism with randomized timing to prevent simultaneous restarts across multiple devices.

```mermaid
flowchart TD
    TRIGGER["restart_delayed()"] --> RANDOM["esp_random() % 9"]
    RANDOM --> CLAMP["Clamp delay 3-6 seconds"]
    CLAMP --> LOG["ESP_LOGI restart message"]
    LOG --> LVGL_LOCK["lvgl_port_lock()"]
    
    LVGL_LOCK -->|success| UPDATE_UI["Update lbl_ln4 display"]
    LVGL_LOCK -->|timeout| SKIP_UI["Skip UI update"]
    
    UPDATE_UI --> UNLOCK["lvgl_port_unlock()"]
    UNLOCK --> DELAY["vTaskDelay()"]
    SKIP_UI --> DELAY
    
    DELAY --> RESTART["esp_restart()"]
```

The restart mechanism provides user feedback through the LVGL display system when possible, showing a countdown timer before the actual restart occurs.

Sources: [main/system.c:63-83]()

### System State Variables

The system maintains global state variables for coordinating shutdown and restart operations:

- `restarting` - Volatile boolean flag indicating restart in progress
- `state` - Current system state for initialization tracking
- `hw_type` - Detected hardware platform for configuration selection

Sources: [main/system.c:23](), [main/system.h:18-22]()

---

# Page: Peripheral Management

# Peripheral Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/i2c.c](main/i2c.c)
- [main/i2c.h](main/i2c.h)
- [main/slvgl.c](main/slvgl.c)
- [main/slvgl.h](main/slvgl.h)
- [sdkconfig.defaults](sdkconfig.defaults)

</details>



## Purpose and Scope

The peripheral management system in Willow handles hardware abstraction, initialization, and control of external devices connected to the ESP32-S3 microcontroller. This includes I2C bus management, display controller integration, touch screen detection, and GPIO configuration. The system provides a unified interface for interacting with various hardware peripherals while abstracting device-specific implementation details.

For information about display-specific functionality and LVGL integration, see [Display System](#5.1). For timer-based peripheral control, see [Timer and Task Management](#7.2).

## I2C Bus Management

The I2C bus serves as the primary communication interface for peripheral devices in Willow, including touch controllers and other sensors. The system initializes a single I2C master bus that is shared across multiple peripheral devices.

### I2C Bus Initialization

The I2C bus is initialized during system startup through the `init_i2c()` function, which configures the master mode operation with standard timing parameters:

```mermaid
graph TB
    subgraph "I2C Initialization Flow"
        init_i2c["init_i2c()"]
        get_i2c_pins["get_i2c_pins()"]
        i2c_bus_create["i2c_bus_create()"]
        hdl_i2c_bus["hdl_i2c_bus<br/>Global Handle"]
    end
    
    subgraph "I2C Configuration"
        i2c_cfg["i2c_config_t<br/>Mode: I2C_MODE_MASTER<br/>Clock: 100kHz<br/>Pullups: Enabled"]
        pins["Hardware Pins<br/>SDA/SCL"]
    end
    
    init_i2c --> get_i2c_pins
    get_i2c_pins --> i2c_cfg
    i2c_cfg --> pins
    i2c_cfg --> i2c_bus_create
    i2c_bus_create --> hdl_i2c_bus
```

The I2C bus handle `hdl_i2c_bus` is stored globally and used throughout the system for device communication and probing operations.

**Sources:** [main/i2c.c:10-24](), [main/i2c.h:1-6]()

### Device Detection and Probing

The system uses I2C address probing to detect connected peripheral devices, particularly for touch controller identification. The `i2c_bus_probe_addr()` function attempts communication with specific I2C addresses to determine device presence:

```mermaid
sequenceDiagram
    participant System as "System Init"
    participant I2C as "I2C Bus"
    participant Touch as "Touch Detection"
    participant Device as "Peripheral Device"
    
    System->>I2C: init_i2c()
    I2C->>I2C: Create bus handle
    
    System->>Touch: init_lvgl_touch()
    Touch->>I2C: i2c_bus_probe_addr(GT911_ADDRESS)
    I2C->>Device: Probe attempt
    Device-->>I2C: ACK/NACK
    I2C-->>Touch: Detection result
    
    alt GT911 not found
        Touch->>I2C: i2c_bus_probe_addr(GT911_BACKUP)
        I2C->>Device: Probe attempt
        Device-->>I2C: ACK/NACK
        I2C-->>Touch: Detection result
    end
    
    alt GT911 variants not found
        Touch->>I2C: i2c_bus_probe_addr(TT21100_ADDRESS)
        I2C->>Device: Probe attempt
        Device-->>I2C: ACK/NACK
        I2C-->>Touch: Detection result
    end
```

**Sources:** [main/slvgl.c:180-196]()

## Display and Touch Peripheral Integration

The display and touch peripheral system integrates with the ESP-ADF peripheral management framework and LVGL graphics library. This integration handles LCD panel control and touch input processing.

### LCD Panel Management

The LCD peripheral is managed through the ESP-ADF peripheral set system, which provides abstraction for display hardware. The system retrieves the LCD peripheral handle and extracts low-level panel information for LVGL integration:

| Component | Function | Description |
|-----------|----------|-------------|
| `esp_periph_set_get_by_id()` | Peripheral retrieval | Gets LCD peripheral from peripheral set |
| `esp_periph_get_data()` | Data extraction | Extracts `periph_lcd_t` structure |
| `lcdp->lcd_io_handle` | IO handle | Low-level LCD communication interface |
| `hdl_lcd` | Panel handle | LCD panel control handle |

**Sources:** [main/slvgl.c:92-100]()

### Touch Controller Detection and Setup

The touch controller system supports multiple touch IC types through runtime detection. The system probes I2C addresses to identify the specific touch controller and configures it accordingly:

```mermaid
graph TB
    subgraph "Touch Controller Detection"
        hw_check["Hardware Type Check<br/>WILLOW_HW_ESP32_S3_BOX<br/>WILLOW_HW_ESP32_S3_BOX_3"]
        probe_gt911_primary["Probe GT911<br/>Address: 0x5D"]
        probe_gt911_backup["Probe GT911<br/>Address: 0x14"]
        probe_tt21100["Probe TT21100<br/>Address: 0x24"]
    end
    
    subgraph "Touch Controller Types"
        touch_gt911["TOUCH_GT911<br/>esp_lcd_touch_new_i2c_gt911()"]
        touch_tt21100["TOUCH_TT21100<br/>esp_lcd_touch_new_i2c_tt21100()"]
        touch_none["No Touch Support<br/>Skip initialization"]
    end
    
    subgraph "LVGL Integration"
        lvgl_port_add_touch["lvgl_port_add_touch()"]
        lv_indev_enable["lv_indev_enable()"]
        cursor_setup["Cursor Configuration<br/>lv_img_hand_left"]
    end
    
    hw_check --> probe_gt911_primary
    probe_gt911_primary -->|Found| touch_gt911
    probe_gt911_primary -->|Not Found| probe_gt911_backup
    probe_gt911_backup -->|Found| touch_gt911
    probe_gt911_backup -->|Not Found| probe_tt21100
    probe_tt21100 -->|Found| touch_tt21100
    probe_tt21100 -->|Not Found| touch_none
    
    touch_gt911 --> lvgl_port_add_touch
    touch_tt21100 --> lvgl_port_add_touch
    lvgl_port_add_touch --> lv_indev_enable
    lv_indev_enable --> cursor_setup
```

**Sources:** [main/slvgl.c:147-235]()

## Build-time Peripheral Configuration

The peripheral management system relies heavily on build-time configuration through the ESP-IDF Kconfig system. These configurations define hardware capabilities, peripheral settings, and optimization parameters.

### Key Peripheral Configurations

The `sdkconfig.defaults` file contains critical peripheral configuration settings:

| Configuration Category | Key Settings | Purpose |
|----------------------|-------------|---------|
| **I2C Configuration** | `CONFIG_I2S_SUPPRESS_DEPRECATE_WARN=y` | Suppress I2S deprecation warnings |
| **SPI Configuration** | `CONFIG_SPI_MASTER_IN_IRAM=y`<br/>`CONFIG_SPI_SLAVE_IN_IRAM=y` | Place SPI drivers in IRAM for performance |
| **LCD Configuration** | `CONFIG_LCD_RGB_ISR_IRAM_SAFE=n` | LCD ISR memory placement |
| **GPIO Configuration** | `CONFIG_RMT_SUPPRESS_DEPRECATE_WARN=y` | RMT peripheral warning suppression |
| **Timer Configuration** | `CONFIG_GPTIMER_SUPPRESS_DEPRECATE_WARN=y` | General purpose timer settings |

**Sources:** [sdkconfig.defaults:37-38](), [sdkconfig.defaults:127-128](), [sdkconfig.defaults:114](), [sdkconfig.defaults:36]()

### Hardware-Specific Settings

Build configurations are tailored for specific hardware variants, with the ESP32-S3-BOX being the primary target:

```mermaid
graph LR
    subgraph "Hardware Configuration"
        hw_target["CONFIG_ESP32_S3_BOX_3_BOARD=y"]
        cpu_freq["CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y"]
        flash_size["CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y"]
    end
    
    subgraph "Memory Configuration"
        spiram["CONFIG_SPIRAM=y<br/>CONFIG_SPIRAM_MODE_OCT=y"]
        cache_config["CONFIG_ESP32S3_DATA_CACHE_64KB=y<br/>CONFIG_ESP32S3_INSTRUCTION_CACHE_32KB=y"]
        malloc_config["CONFIG_SPIRAM_MALLOC_RESERVE_INTERNAL=32768"]
    end
    
    subgraph "Peripheral Optimization"
        gdma["CONFIG_GDMA_CTRL_FUNC_IN_IRAM=y"]
        freertos["CONFIG_FREERTOS_HZ=1000"]
        task_stack["CONFIG_ESP_MAIN_TASK_STACK_SIZE=16384"]
    end
    
    hw_target --> spiram
    cpu_freq --> cache_config
    flash_size --> malloc_config
    spiram --> gdma
    cache_config --> freertos
    malloc_config --> task_stack
```

**Sources:** [sdkconfig.defaults:12](), [sdkconfig.defaults:15](), [sdkconfig.defaults:13](), [sdkconfig.defaults:116-125](), [sdkconfig.defaults:35](), [sdkconfig.defaults:17]()

## Hardware Abstraction Layer

The peripheral management system provides hardware abstraction through a combination of ESP-IDF drivers, ESP-ADF peripherals, and custom initialization routines. This abstraction allows the application to work across different hardware variants while maintaining consistent interfaces.

### System Integration Points

The peripheral management system integrates with other Willow subsystems through well-defined interfaces:

| Integration Point | Interface | Description |
|------------------|-----------|-------------|
| **Display System** | `init_lvgl_display()`<br/>`init_lvgl_touch()` | LVGL display and touch initialization |
| **Configuration** | `config_get_int()` | Runtime configuration retrieval |
| **Timer System** | `reset_timer()` | Display timeout management |
| **Hardware Detection** | `hw_type`<br/>`str_hw_type()` | Hardware variant identification |
| **Audio System** | Peripheral set integration | Shared peripheral management |

The system maintains global handles and state that are accessible throughout the application, enabling coordinated peripheral access and management.

**Sources:** [main/slvgl.c:79-130](), [main/slvgl.c:147-235](), [main/i2c.c:10-24]()

---

# Page: Timer and Task Management

# Timer and Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/tasks.c](main/tasks.c)
- [main/tasks.h](main/tasks.h)
- [main/timer.c](main/timer.c)
- [main/timer.h](main/timer.h)

</details>



This document covers the timer management system and FreeRTOS task coordination within Willow. The timer system provides timeout functionality for display management and audio session control, while task management includes runtime debugging capabilities for system monitoring.

For information about peripheral hardware management, see [Peripheral Management](#7.1). For details about audio system integration, see [Audio System](#4).

## ESP Timer System Architecture

Willow utilizes ESP-IDF's high-resolution timer system (`esp_timer`) to manage time-based operations. The system maintains two primary timers that coordinate display power management and audio session boundaries.

### Timer Component Architecture

```mermaid
graph TB
    subgraph "ESP Timer Framework"
        ESP_TIMER["esp_timer API"]
        TIMER_CONFIG["esp_timer_create_args_t"]
        CALLBACKS["Timer Callbacks"]
    end
    
    subgraph "Willow Timer System"
        DISPLAY_TIMER["hdl_display_timer"]
        SESSION_TIMER["hdl_sess_timer"]
        RESET_FUNC["reset_timer()"]
    end
    
    subgraph "System Integration"
        DISPLAY_SYS["Display System"]
        AUDIO_SYS["Audio Recording"]
        RECORDER_QUEUE["q_rec Queue"]
    end
    
    ESP_TIMER --> DISPLAY_TIMER
    ESP_TIMER --> SESSION_TIMER
    TIMER_CONFIG --> DISPLAY_TIMER
    TIMER_CONFIG --> SESSION_TIMER
    
    DISPLAY_TIMER -->|"cb_display_timer()"| DISPLAY_SYS
    SESSION_TIMER -->|"cb_session_timer()"| AUDIO_SYS
    SESSION_TIMER --> RECORDER_QUEUE
    
    RESET_FUNC --> DISPLAY_TIMER
    RESET_FUNC --> SESSION_TIMER
```

**Timer Handles and Management**

| Timer Handle | Purpose | Callback Function | Target System |
|--------------|---------|-------------------|---------------|
| `hdl_display_timer` | LCD backlight timeout | `cb_display_timer()` | Display system |
| `hdl_sess_timer` | Audio session timeout | `cb_session_timer()` | Audio recording |

Sources: [main/timer.c:13](), [main/timer.h:3]()

## Display Timeout Management

The display timer controls LCD backlight behavior to conserve power and manage user interaction timeouts. When the timer expires, it automatically turns off the display backlight.

### Display Timer Implementation

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant TIMER as "Display Timer"
    participant DISPLAY as "Display System"
    participant LCD as "LCD Hardware"
    
    APP->>TIMER: "init_display_timer()"
    TIMER->>TIMER: "esp_timer_create()"
    
    APP->>TIMER: "reset_timer(hdl_display_timer, timeout, false)"
    TIMER->>TIMER: "esp_timer_stop() if active"
    TIMER->>TIMER: "esp_timer_start_once()"
    
    Note over TIMER: "Timer expires after timeout"
    TIMER->>DISPLAY: "cb_display_timer()"
    DISPLAY->>DISPLAY: "display_set_backlight(false, false)"
    DISPLAY->>LCD: "Backlight OFF"
```

**Timer Configuration**
- Default timeout: `DEFAULT_DISPLAY_TIMEOUT` (10 seconds)
- Timer type: One-shot (`esp_timer_start_once`)
- Callback: `cb_display_timer()` at [main/timer.c:15-19]()

**Display Timer Functions**

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `init_display_timer()` | Initialize display timer | None | `esp_err_t` |
| `cb_display_timer()` | Timer callback handler | `void *data` | None |
| `reset_timer()` | Reset timer with new timeout | `hdl`, `timeout`, `pause` | `esp_err_t` |

Sources: [main/timer.c:31-39](), [main/timer.c:15-19](), [main/timer.h:1]()

## Session Timeout Management

The session timer prevents indefinite audio recording sessions by enforcing maximum recording duration limits. This protects against stuck recording states and manages system resources.

### Session Timer Flow

```mermaid
graph TD
    subgraph "Session Timer Lifecycle"
        INIT["init_session_timer()"]
        CREATE["esp_timer_create()"]
        START["reset_timer() called"]
        ACTIVE["Timer Active"]
        EXPIRE["Timer Expires"]
        CALLBACK["cb_session_timer()"]
    end
    
    subgraph "Audio System Integration"
        RECORDING_CHECK["Check recording flag"]
        FORCE_STOP["audio_recorder_trigger_stop()"]
        QUEUE_MSG["Send MSG_STOP to q_rec"]
        AUDIO_CLEANUP["Audio system cleanup"]
    end
    
    INIT --> CREATE
    CREATE --> START
    START --> ACTIVE
    ACTIVE --> EXPIRE
    EXPIRE --> CALLBACK
    
    CALLBACK --> RECORDING_CHECK
    RECORDING_CHECK -->|"recording == true"| FORCE_STOP
    FORCE_STOP --> QUEUE_MSG
    QUEUE_MSG --> AUDIO_CLEANUP
    
    RECORDING_CHECK -->|"recording == false"| AUDIO_CLEANUP
```

**Session Timer Behavior**
- Monitors global `recording` flag status
- Forces recording termination via `audio_recorder_trigger_stop()`
- Sends `MSG_STOP` message to recording queue `q_rec`
- Prevents session timeouts from blocking system operation

Sources: [main/timer.c:21-29](), [main/timer.c:41-49]()

## Timer Control Functions

The timer system provides a unified interface for managing both display and session timers through the `reset_timer()` function.

### Timer Reset Logic

```mermaid
flowchart TD
    START["reset_timer(hdl, timeout, pause)"]
    CHECK_ACTIVE["esp_timer_is_active(hdl)"]
    STOP_TIMER["esp_timer_stop(hdl)"]
    CHECK_PAUSE["pause == true?"]
    RETURN_OK["return ESP_OK"]
    START_TIMER["esp_timer_start_once(hdl, timeout * 1000 * 1000)"]
    
    START --> CHECK_ACTIVE
    CHECK_ACTIVE -->|"true"| STOP_TIMER
    CHECK_ACTIVE -->|"false"| CHECK_PAUSE
    STOP_TIMER --> CHECK_PAUSE
    CHECK_PAUSE -->|"true"| RETURN_OK
    CHECK_PAUSE -->|"false"| START_TIMER
```

**Timer Reset Parameters**
- `hdl`: Timer handle (`hdl_display_timer` or `hdl_sess_timer`)
- `timeout`: Timeout duration in seconds
- `pause`: Boolean flag to pause timer without restarting

**Timeout Conversion**: Seconds are converted to microseconds (`timeout * 1000 * 1000`) for ESP timer API compatibility.

Sources: [main/timer.c:51-60]()

## FreeRTOS Task Runtime Debugging

Willow includes optional runtime statistics monitoring for FreeRTOS task performance analysis. This debugging capability is enabled through build configuration.

### Task Debug Architecture

```mermaid
graph LR
    subgraph "Debug Configuration"
        CONFIG["CONFIG_WILLOW_DEBUG_RUNTIME_STATS"]
        CONDITIONAL["#ifdef Compilation"]
    end
    
    subgraph "Debug Task"
        TASK_FUNC["task_debug_runtime_stats()"]
        STATS_BUFFER["char buf[2048]"]
        FREERTOS_API["vTaskGetRunTimeStats()"]
        OUTPUT["printf() output"]
    end
    
    subgraph "Task Management"
        TASK_LOOP["Infinite Loop"]
        DELAY["vTaskDelay(5000ms)"]
        DELETE["vTaskDelete(NULL)"]
    end
    
    CONFIG --> CONDITIONAL
    CONDITIONAL --> TASK_FUNC
    TASK_FUNC --> STATS_BUFFER
    STATS_BUFFER --> FREERTOS_API
    FREERTOS_API --> OUTPUT
    
    TASK_FUNC --> TASK_LOOP
    TASK_LOOP --> DELAY
    DELAY --> TASK_LOOP
    TASK_LOOP --> DELETE
```

**Debug Task Implementation**
- Buffer size: 2048 bytes for statistics output
- Update interval: 5000ms (5 seconds)
- FreeRTOS API: `vTaskGetRunTimeStats()` for task statistics
- Output method: Standard `printf()` to console

**Conditional Compilation**
The debug task is only compiled when `CONFIG_WILLOW_DEBUG_RUNTIME_STATS` is enabled in the build configuration, preventing overhead in production builds.

Sources: [main/tasks.c:5-15](), [main/tasks.h:3-5]()

## Integration with System Components

The timer and task management system integrates with multiple Willow subsystems to coordinate timeouts, resource management, and system monitoring.

### System Integration Points

| Component | Integration Type | Function/Variable | Purpose |
|-----------|------------------|-------------------|---------|
| Display System | Function call | `display_set_backlight()` | Backlight control |
| Audio System | Function call | `audio_recorder_trigger_stop()` | Recording termination |
| Audio Queues | Message passing | `q_rec`, `MSG_STOP` | Recording control |
| FreeRTOS | Task management | `vTaskGetRunTimeStats()` | System monitoring |
| ESP-IDF | Timer framework | `esp_timer` API | Hardware timer access |

**Cross-System Dependencies**
- Display timer depends on display management functions
- Session timer requires audio system variables (`recording`, `hdl_ar`)
- Debug tasks utilize FreeRTOS runtime statistics
- All timers use ESP-IDF timer framework for hardware abstraction

Sources: [main/timer.c:7-10](), [main/timer.c:23-27](), [main/tasks.c:1-3]()

---

# Page: OTA Updates

# OTA Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/ota.c](main/ota.c)

</details>



The OTA (Over-The-Air) Updates system enables remote firmware updates for Willow devices without requiring physical access or cable connections. This system downloads new firmware images over HTTP and uses ESP-IDF's OTA partition management to safely install updates while preserving the ability to rollback on failure.

For network connectivity management that enables OTA functionality, see [Network Connectivity](#6.1). For system management and restart coordination, see [System Management](#3.2).

## Architecture Overview

The OTA system consists of a single-threaded download and installation process that coordinates with multiple system components to ensure safe firmware updates.

### OTA System Components

```mermaid
graph TB
    subgraph "OTA Core"
        ota_start["ota_start()"]
        ota_task["ota_task()"]
    end
    
    subgraph "ESP-IDF OTA APIs"
        esp_ota_begin["esp_ota_begin()"]
        esp_ota_write["esp_ota_write()"]
        esp_ota_end["esp_ota_end()"]
        esp_ota_set_boot_partition["esp_ota_set_boot_partition()"]
    end
    
    subgraph "HTTP Client"
        init_http_client["init_http_client()"]
        esp_http_client_set_url["esp_http_client_set_url()"]
        esp_http_client_read["esp_http_client_read()"]
    end
    
    subgraph "System Integration"
        display_system["Display System<br/>lbl_ln3"]
        audio_system["deinit_audio()"]
        was_system["deinit_was()"]
        hass_system["deinit_hass()"]
        restart_delayed["restart_delayed()"]
    end
    
    subgraph "Partition Management"
        pt_boot["Boot Partition"]
        pt_cur["Current Partition"]
        pt_new["Update Partition"]
    end
    
    ota_start --> ota_task
    ota_task --> esp_ota_begin
    ota_task --> esp_ota_write
    ota_task --> esp_ota_end
    ota_task --> esp_ota_set_boot_partition
    
    ota_task --> init_http_client
    ota_task --> esp_http_client_set_url
    ota_task --> esp_http_client_read
    
    ota_start --> display_system
    ota_start --> audio_system
    ota_start --> was_system
    ota_start --> hass_system
    ota_task --> restart_delayed
    
    esp_ota_begin --> pt_new
    esp_ota_set_boot_partition --> pt_new
```

Sources: [main/ota.c:1-193]()

## OTA Process Flow

The OTA update process follows a sequential workflow that ensures system stability during firmware updates.

### Complete OTA Workflow

```mermaid
sequenceDiagram
    participant Caller as "External Trigger"
    participant ota_start as "ota_start()"
    participant UI as "Display System"
    participant Systems as "Audio/WAS/HASS"
    participant ota_task as "ota_task()"
    participant HTTP as "HTTP Client"
    participant OTA as "ESP OTA APIs"
    participant System as "System Restart"
    
    Caller->>ota_start: "ota_start(url)"
    ota_start->>UI: "Update display: 'Starting Upgrade'"
    ota_start->>Systems: "deinit_audio(), deinit_was(), deinit_hass()"
    ota_start->>ota_task: "xTaskCreate(ota_task)"
    
    ota_task->>HTTP: "init_http_client(), set_url()"
    ota_task->>HTTP: "esp_http_client_open()"
    HTTP->>ota_task: "HTTP status, content length"
    
    loop "Download and Write"
        ota_task->>HTTP: "esp_http_client_read()"
        HTTP->>ota_task: "Firmware data chunk"
        ota_task->>OTA: "esp_ota_write(chunk)"
        Note over ota_task: "Feed TWDT, vTaskDelay(10ms)"
    end
    
    ota_task->>OTA: "esp_ota_end()"
    ota_task->>OTA: "esp_ota_set_boot_partition()"
    ota_task->>UI: "Update display: 'Upgrade Done'"
    ota_task->>System: "restart_delayed()"
    
    Note over ota_task,System: "On error: 'Upgrade Failed', restart_delayed()"
```

Sources: [main/ota.c:28-170](), [main/ota.c:172-192]()

## Partition Management

The OTA system uses ESP-IDF's dual-partition scheme to enable safe firmware updates with rollback capability.

### OTA Partition Layout

| Partition Type | Purpose | Management |
|---|---|---|
| **Boot Partition** | Currently configured boot partition | `esp_ota_get_boot_partition()` |
| **Running Partition** | Currently executing firmware | `esp_ota_get_running_partition()` |
| **Update Partition** | Target for new firmware | `esp_ota_get_next_update_partition()` |

The system validates partition consistency at startup, logging warnings if the boot partition differs from the running partition [main/ota.c:45-50]().

### Partition State Management

```mermaid
stateDiagram-v2
    [*] --> CheckPartitions: "ota_task() starts"
    CheckPartitions --> ValidateImage: "Get boot/running/update partitions"
    ValidateImage --> BeginOTA: "Parse app_desc from first chunk"
    BeginOTA --> WriteData: "esp_ota_begin(pt_new)"
    WriteData --> WriteData: "esp_ota_write() chunks"
    WriteData --> FinalizeOTA: "All data written"
    FinalizeOTA --> SetBootPartition: "esp_ota_end()"
    SetBootPartition --> Restart: "esp_ota_set_boot_partition()"
    Restart --> [*]: "restart_delayed()"
    
    CheckPartitions --> Error: "Partition validation fails"
    ValidateImage --> Error: "Invalid firmware image"
    BeginOTA --> Error: "esp_ota_begin() fails"
    WriteData --> Error: "esp_ota_write() fails"
    FinalizeOTA --> Error: "esp_ota_end() fails"
    SetBootPartition --> Error: "esp_ota_set_boot_partition() fails"
    Error --> [*]: "esp_ota_abort(), restart_delayed()"
```

Sources: [main/ota.c:32-43](), [main/ota.c:117-151]()

## HTTP Download Process

The OTA system uses the shared HTTP client infrastructure to download firmware images with proper error handling and progress tracking.

### Download Configuration

| Parameter | Value | Purpose |
|---|---|---|
| **Buffer Size** | `BUFSIZE` (4096 bytes) | Chunk size for HTTP reads |
| **Task Stack** | 8192 bytes | Stack size for `ota_task` |
| **Task Priority** | 5 | Higher priority for OTA operations |
| **TWDT Timeout** | 30000ms | Extended watchdog for partition erase |

The download process validates the firmware image header in the first chunk to extract version information before beginning the OTA process [main/ota.c:100-127]().

### Error Handling Strategy

```mermaid
flowchart TD
    Start["HTTP Download Start"] --> SetURL["esp_http_client_set_url()"]
    SetURL --> OpenConn["esp_http_client_open()"]
    OpenConn --> CheckStatus{"HTTP Status == 200?"}
    CheckStatus -->|No| HTTPError["Log HTTP Error"]
    CheckStatus -->|Yes| ReadLoop["Read Data Loop"]
    
    ReadLoop --> ReadChunk["esp_http_client_read()"]
    ReadChunk --> CheckRead{"read > 0?"}
    CheckRead -->|No| CheckComplete{"Complete data received?"}
    CheckRead -->|Yes| ValidateHeader{"First chunk?"}
    
    ValidateHeader -->|Yes| ExtractVersion["Extract app_desc_new"]
    ValidateHeader -->|No| WriteOTA["esp_ota_write()"]
    ExtractVersion --> BeginOTA["esp_ota_begin()"]
    BeginOTA --> WriteOTA
    WriteOTA --> FeedWDT["vTaskDelay(10ms)"]
    FeedWDT --> ReadLoop
    
    CheckComplete -->|Yes| Success["OTA Success"]
    CheckComplete -->|No| ConnError["Connection Error"]
    
    HTTPError --> ErrorHandler["Error Handler"]
    ConnError --> ErrorHandler
    WriteOTA -->|Fail| ErrorHandler
    BeginOTA -->|Fail| ErrorHandler
    
    Success --> SetBoot["esp_ota_set_boot_partition()"]
    SetBoot --> RestartSystem["restart_delayed()"]
    
    ErrorHandler --> AbortOTA["esp_ota_abort()"]
    AbortOTA --> CleanupHTTP["esp_http_client_cleanup()"]
    CleanupHTTP --> RestartSystem
```

Sources: [main/ota.c:52-96](), [main/ota.c:159-169]()

## System Integration

The OTA process coordinates with multiple Willow subsystems to ensure a clean update environment and proper user feedback.

### Pre-Update System Shutdown

Before starting the OTA download, the system gracefully shuts down active components:

| Component | Shutdown Function | Purpose |
|---|---|---|
| **Audio System** | `deinit_audio()` | Stop audio processing and release resources |
| **WAS Client** | `deinit_was()` | Close WebSocket connections |
| **Home Assistant** | `deinit_hass()` | Terminate HASS integration |

This shutdown sequence prevents resource conflicts and ensures system stability during the update process [main/ota.c:186-188]().

### User Interface Integration

The OTA system provides visual feedback through the LVGL display system:

- **Pre-update**: "Starting Upgrade" message displayed
- **Success**: "Upgrade Done" message before restart  
- **Failure**: "Upgrade Failed" message before restart

Display labels are managed through the shared LVGL infrastructure with proper locking [main/ota.c:154-156](), [main/ota.c:164-166]().

### Task Watchdog Management

The OTA process reconfigures the ESP Task Watchdog Timer (TWDT) to accommodate the long partition erase operation:

```c
esp_task_wdt_config_t ota_config = {
    .timeout_ms = 30000,      // 30-second timeout
    .idle_core_mask = 0,
    .trigger_panic = true,
};
esp_task_wdt_reconfigure(&ota_config);
```

This prevents watchdog resets during the initial partition erase, while `vTaskDelay(10ms)` calls during data writing continue to feed the watchdog [main/ota.c:109-114](), [main/ota.c:136]().

Sources: [main/ota.c:172-192](), [main/ota.c:108-136]()

## Error Recovery and Robustness

The OTA system implements comprehensive error handling to maintain system reliability even when updates fail.

### Automatic Recovery Mechanisms

1. **Partition Rollback**: Failed updates automatically abort with `esp_ota_abort()`, leaving the current firmware intact
2. **Forced Restart**: Both successful and failed updates trigger `restart_delayed()` to restore normal system operation
3. **Resource Cleanup**: HTTP client resources are properly released regardless of update outcome
4. **Connection Resilience**: Network errors (ECONNRESET, ENOTCONN) are detected and handled gracefully

### Version Validation

The system extracts and logs both current and new firmware versions during the update process:

- Current version read from running partition via `esp_ota_get_partition_description()`
- New version extracted from the first data chunk's `esp_app_desc_t` structure
- Version information logged for troubleshooting and verification

This validation occurs before any partition modifications, allowing early abort of invalid updates [main/ota.c:73-78](), [main/ota.c:101-105]().

Sources: [main/ota.c:159-169](), [main/ota.c:73-105]()

---

# Page: Development and Build System

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-container.yml](.github/workflows/build-container.yml)
- [.github/workflows/build-willow.yml](.github/workflows/build-willow.yml)
- [.github/workflows/code-formatting.yml](.github/workflows/code-formatting.yml)
- [.github/workflows/meta.yml](.github/workflows/meta.yml)
- [main/CMakeLists.txt](main/CMakeLists.txt)

</details>



This document provides an overview of Willow's development environment, build system, and continuous integration pipeline. It covers the CMake-based build configuration, Docker development containers, and GitHub Actions workflows that automate building, testing, and releasing Willow firmware.

For detailed build configuration and CMake setup, see [Build Configuration](#8.1). For information about framework dependencies and third-party libraries, see [Dependency Management](#8.2). For CI/CD workflow details and automation, see [CI/CD Pipeline](#8.3).

## Build System Architecture

Willow uses a CMake-based build system integrated with the ESP-IDF framework. The build system manages component dependencies, handles device-specific configurations, and creates distributable firmware images.

### Build System Overview

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_CONTAINER["Docker Container<br/>ESP-IDF v5.3.3"]
        UTILS_SH["utils.sh<br/>Build automation"]
        IDF_EXPORT["IDF_PATH/export.sh<br/>Environment setup"]
    end
    
    subgraph "Build Configuration"
        CMAKE_MAIN["main/CMakeLists.txt<br/>Component registration"]
        SDKCONFIG["sdkconfig.defaults<br/>Build configuration"]
        PARTITIONS["partitions_willow.csv<br/>Flash layout"]
        DEVICE_CONFIG["Device-specific<br/>CONFIG_*_BOARD"]
    end
    
    subgraph "Build Process"
        IDF_PY["idf.py build<br/>ESP-IDF build tool"]
        CMAKE_BUILD["CMake build system"]
        COMPONENT_DEPS["Component dependencies<br/>audio_*, esp_*, spiffs"]
    end
    
    subgraph "Build Artifacts"
        WILLOW_BIN["willow.bin<br/>OTA firmware"]
        DIST_BIN["willow-dist.bin<br/>Full flash image"]
        SRMODELS["srmodels.bin<br/>Speech recognition"]
        SPIFFS_IMG["SPIFFS image<br/>Configuration files"]
    end
    
    DEV_CONTAINER --> UTILS_SH
    UTILS_SH --> IDF_EXPORT
    IDF_EXPORT --> IDF_PY
    
    CMAKE_MAIN --> CMAKE_BUILD
    SDKCONFIG --> CMAKE_BUILD
    PARTITIONS --> CMAKE_BUILD
    DEVICE_CONFIG --> CMAKE_BUILD
    
    IDF_PY --> CMAKE_BUILD
    CMAKE_BUILD --> COMPONENT_DEPS
    
    CMAKE_BUILD --> WILLOW_BIN
    CMAKE_BUILD --> DIST_BIN
    CMAKE_BUILD --> SRMODELS
    CMAKE_BUILD --> SPIFFS_IMG
```

Sources: [main/CMakeLists.txt:1-47](), [.github/workflows/build-willow.yml:65-75]()

### Component Registration

The main CMake configuration registers the Willow application as an ESP-IDF component with specific source directories and dependencies:

```mermaid
graph LR
    subgraph "Source Directories"
        SRC_MAIN["main/.<br/>Core application"]
        SRC_ENDPOINT["main/endpoint<br/>External integrations"]
        SRC_NET["main/net<br/>Ethernet support"]
    end
    
    subgraph "Component Dependencies"
        ESP_DEPS["ESP-IDF Components<br/>app_update, esp_http_client<br/>esp_websocket_client"]
        AUDIO_DEPS["ESP-ADF Components<br/>audio_board, audio_hal<br/>audio_pipeline, audio_recorder"]
        SYSTEM_DEPS["System Components<br/>spiffs, input_key_service<br/>esp_peripherals"]
    end
    
    subgraph "Build Output"
        COMPONENT_LIB["main.a<br/>Component library"]
        SPIFFS_PART["SPIFFS partition<br/>user configuration"]
    end
    
    SRC_MAIN --> COMPONENT_LIB
    SRC_ENDPOINT --> COMPONENT_LIB
    SRC_NET --> COMPONENT_LIB
    
    ESP_DEPS --> COMPONENT_LIB
    AUDIO_DEPS --> COMPONENT_LIB
    SYSTEM_DEPS --> COMPONENT_LIB
    
    COMPONENT_LIB --> SPIFFS_PART
```

Sources: [main/CMakeLists.txt:5-26](), [main/CMakeLists.txt:28]()

## Development Workflow

The development workflow is streamlined through Docker containers and automation scripts that provide a consistent development environment across different platforms.

### Development Environment Setup

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Container"
    participant Utils as "utils.sh"
    participant IDF as "ESP-IDF"
    participant Build as "Build System"
    
    Dev->>Docker: "Start development container"
    Docker->>Docker: "Load ESP-IDF v5.3.3 environment"
    
    Dev->>Utils: "./utils.sh setup"
    Utils->>IDF: "Source IDF_PATH/export.sh"
    IDF->>Utils: "Set environment variables"
    
    Dev->>Utils: "./utils.sh build"
    Utils->>IDF: "idf.py build"
    IDF->>Build: "Execute CMake build"
    Build->>Dev: "Generate firmware binaries"
    
    Dev->>Utils: "./utils.sh dist"
    Utils->>Build: "Create distribution image"
    Build->>Dev: "willow-dist.bin ready"
```

Sources: [.github/workflows/build-willow.yml:66-75](), [Dockerfile]()

### Configuration Validation

The build system includes sanity checks for critical configuration parameters to prevent common deployment issues:

```mermaid
graph TD
    subgraph "Configuration Validation"
        ENV_CHECK["WILLOW_SDKCONFIG_SANITY_CHECKS<br/>Environment variable"]
        WIFI_CHECK["WiFi Configuration<br/>ASCII character validation"]
        PASSPHRASE_LEN["Password Length<br/>8-63 characters"]
        ETHERNET_CHECK["Ethernet Mode<br/>Skip WiFi validation"]
    end
    
    subgraph "Validation Logic"
        ASCII_REGEX["Regex: ^[ -~]+<br/>ASCII printable check"]
        LENGTH_CHECK["Length validation<br/>8 ≤ length ≤ 63"]
        FATAL_ERROR["CMAKE FATAL_ERROR<br/>Build termination"]
    end
    
    ENV_CHECK --> WIFI_CHECK
    WIFI_CHECK --> ASCII_REGEX
    WIFI_CHECK --> LENGTH_CHECK
    ETHERNET_CHECK --> WIFI_CHECK
    
    ASCII_REGEX --> FATAL_ERROR
    LENGTH_CHECK --> FATAL_ERROR
```

Sources: [main/CMakeLists.txt:33-46]()

## CI/CD Pipeline Overview

The continuous integration and deployment pipeline is orchestrated through GitHub Actions workflows that handle container builds, firmware compilation, and release management.

### Workflow Orchestration

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH_MAIN["Push to main<br/>release branches"]
        PULL_REQUEST["Pull request"]
        TAG_RELEASE["Tag creation"]
    end
    
    subgraph "Meta Workflow"
        META_YML[".github/workflows/meta.yml<br/>Orchestrator workflow"]
        FILE_CHANGES["changed-files detection<br/>container vs image changes"]
        METADATA["Docker metadata<br/>tags and labels"]
    end
    
    subgraph "Parallel Workflows"
        BUILD_CONTAINER[".github/workflows/build-container.yml<br/>Docker image build"]
        BUILD_WILLOW[".github/workflows/build-willow.yml<br/>Firmware build"]
        CODE_FORMAT[".github/workflows/code-formatting.yml<br/>Style checks"]
    end
    
    subgraph "Build Matrix"
        ESP32_S3_BOX["ESP32-S3-BOX<br/>build"]
        ESP32_S3_BOX_3["ESP32-S3-BOX-3<br/>build"]
        ESP32_S3_BOX_LITE["ESP32-S3-BOX-LITE<br/>build"]
    end
    
    PUSH_MAIN --> META_YML
    PULL_REQUEST --> META_YML
    TAG_RELEASE --> META_YML
    
    META_YML --> FILE_CHANGES
    META_YML --> METADATA
    
    FILE_CHANGES --> BUILD_CONTAINER
    FILE_CHANGES --> BUILD_WILLOW
    PULL_REQUEST --> CODE_FORMAT
    
    BUILD_WILLOW --> ESP32_S3_BOX
    BUILD_WILLOW --> ESP32_S3_BOX_3
    BUILD_WILLOW --> ESP32_S3_BOX_LITE
```

Sources: [.github/workflows/meta.yml:1-107](), [.github/workflows/build-willow.yml:16-23]()

### Artifact Generation

The build pipeline generates multiple types of artifacts for different deployment scenarios:

| Artifact Type | Filename Pattern | Purpose | Build Stage |
|---------------|------------------|---------|-------------|
| OTA Firmware | `willow-ota-{DEVICE}.bin` | Over-the-air updates | `cp willow.bin` |
| Distribution Image | `willow-dist.bin` | Full flash programming | `utils.sh dist` |
| Partition Table | `willow-partitions-{DEVICE}` | Flash layout | Build artifacts |
| Speech Models | `srmodels.bin` | Speech recognition data | Component build |
| Checksums | `*.sha256sum.txt` | Integrity verification | Post-build |

Sources: [.github/workflows/build-willow.yml:36-38](), [.github/workflows/build-willow.yml:76-83]()

### Release Management

For tagged releases, the CI system automatically creates GitHub releases with all build artifacts:

```mermaid
graph LR
    subgraph "Release Triggers"
        TAG_PUSH["Git tag push"]
        REF_TYPE["github.ref_type == 'tag'"]
    end
    
    subgraph "Artifact Collection"
        DOWNLOAD_ARTIFACTS["Download all build artifacts"]
        CHECKSUM_MERGE["Merge SHA256 checksums"]
        ARTIFACT_PATTERN["Pattern: willow-dist-*, willow-ota-*"]
    end
    
    subgraph "Release Creation"
        RELEASE_ACTION["ncipollo/release-action"]
        PRERELEASE_CHECK["Prerelease detection<br/>alpha, beta, rc, delete"]
        GITHUB_RELEASE["GitHub Release<br/>with binaries"]
    end
    
    TAG_PUSH --> REF_TYPE
    REF_TYPE --> DOWNLOAD_ARTIFACTS
    DOWNLOAD_ARTIFACTS --> CHECKSUM_MERGE
    CHECKSUM_MERGE --> ARTIFACT_PATTERN
    ARTIFACT_PATTERN --> RELEASE_ACTION
    RELEASE_ACTION --> PRERELEASE_CHECK
    PRERELEASE_CHECK --> GITHUB_RELEASE
```

Sources: [.github/workflows/build-willow.yml:105-133]()

## Build System Integration

The build system integrates multiple ESP-IDF components and manages complex dependencies through CMake configuration and component registration.

### Compiler Configuration

The build system enforces strict compiler settings to maintain code quality:

- **Error Handling**: All warnings treated as errors via `CMAKE_C_FLAGS -Werror`
- **Component Registration**: Uses `idf_component_register()` for proper ESP-IDF integration
- **Conditional Compilation**: Ethernet support enabled via `CONFIG_WILLOW_ETHERNET`

### SPIFFS Integration

The build system automatically creates a SPIFFS partition image for user configuration storage:

```
spiffs_create_partition_image(user ../spiffs/user FLASH_IN_PROJECT)
```

This creates a SPIFFS filesystem image from the `spiffs/user` directory and includes it in the firmware build.

Sources: [main/CMakeLists.txt:28](), [main/CMakeLists.txt:30-31](), [main/CMakeLists.txt:1-3]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main/CMakeLists.txt](main/CMakeLists.txt)

</details>



This document describes Willow's CMake-based build configuration system, including component registration, dependency management, conditional compilation features, and build-time validation. The build system is designed to work with the ESP-IDF framework and handles device-specific configurations and feature toggles.

For information about dependency management and third-party libraries, see [Dependency Management](#8.2). For details about automated building and CI/CD workflows, see [CI/CD Pipeline](#8.3).

## Build System Architecture

Willow uses a CMake-based build system that integrates with ESP-IDF and ESP-ADF frameworks. The configuration is organized into a two-level CMake structure with the root project configuration and main component configuration.

```mermaid
graph TB
    subgraph "Root Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>(Project Root)"]
        PROJECT_DEF["project(willow)"]
        VERSION_DEF["WILLOW_VERSION Definition"]
        MULTINET_DEF["MultiNet Support Toggle"]
    end
    
    subgraph "Component Configuration"
        MAIN_CMAKE["main/CMakeLists.txt<br/>(Main Component)"]
        COMPONENT_REG["idf_component_register()"]
        SRC_DIRS["Source Directories"]
        DEPENDENCIES["Component Dependencies"]
    end
    
    subgraph "External Frameworks"
        ESP_IDF["ESP-IDF CMake<br/>($ENV{IDF_PATH})"]
        ESP_ADF["ESP-ADF CMake<br/>($ENV{ADF_PATH})"]
        EXCLUDED_COMPS["Excluded Components<br/>(47 components)"]
    end
    
    subgraph "Build Outputs"
        SPIFFS_PART["SPIFFS Partition Image<br/>(/spiffs/user)"]
        COMPILER_FLAGS["Compiler Flags<br/>(-Werror)"]
        CONFIG_CHECKS["Configuration Validation"]
    end
    
    ROOT_CMAKE --> PROJECT_DEF
    ROOT_CMAKE --> VERSION_DEF
    ROOT_CMAKE --> MULTINET_DEF
    ROOT_CMAKE --> ESP_IDF
    ROOT_CMAKE --> ESP_ADF
    ROOT_CMAKE --> EXCLUDED_COMPS
    
    MAIN_CMAKE --> COMPONENT_REG
    COMPONENT_REG --> SRC_DIRS
    COMPONENT_REG --> DEPENDENCIES
    MAIN_CMAKE --> SPIFFS_PART
    MAIN_CMAKE --> COMPILER_FLAGS
    MAIN_CMAKE --> CONFIG_CHECKS
    
    ESP_IDF --> MAIN_CMAKE
    ESP_ADF --> MAIN_CMAKE
```

Sources: [CMakeLists.txt:1-53](), [main/CMakeLists.txt:1-47]()

## Component Registration and Dependencies

The main application component is registered through the `idf_component_register()` function, which defines source directories, include paths, and required ESP-IDF components.

```mermaid
graph LR
    subgraph "Source Structure"
        MAIN_DIR["main/"]
        ENDPOINT_DIR["endpoint/"]
        NET_DIR["net/<br/>(conditional)"]
    end
    
    subgraph "Component Registration"
        IDF_COMP_REG["idf_component_register()"]
        SRC_DIRS_PARAM["SRC_DIRS"]
        INCLUDE_DIRS_PARAM["INCLUDE_DIRS"]
        PRIV_REQUIRES_PARAM["PRIV_REQUIRES"]
    end
    
    subgraph "ESP-IDF Dependencies"
        APP_UPDATE["app_update"]
        AUDIO_BOARD["audio_board"]
        AUDIO_HAL["audio_hal"]
        AUDIO_PIPELINE["audio_pipeline"]
        AUDIO_RECORDER["audio_recorder"]
        AUDIO_SAL["audio_sal"]
        AUDIO_STREAM["audio_stream"]
        ESP_HTTP_CLIENT["esp_http_client"]
        ESP_PERIPHERALS["esp_peripherals"]
        ESP_WEBSOCKET_CLIENT["esp_websocket_client"]
        INPUT_KEY_SERVICE["input_key_service"]
        SPIFFS["spiffs"]
    end
    
    MAIN_DIR --> SRC_DIRS_PARAM
    ENDPOINT_DIR --> SRC_DIRS_PARAM
    NET_DIR --> SRC_DIRS_PARAM
    
    SRC_DIRS_PARAM --> IDF_COMP_REG
    INCLUDE_DIRS_PARAM --> IDF_COMP_REG
    PRIV_REQUIRES_PARAM --> IDF_COMP_REG
    
    PRIV_REQUIRES_PARAM --> APP_UPDATE
    PRIV_REQUIRES_PARAM --> AUDIO_BOARD
    PRIV_REQUIRES_PARAM --> AUDIO_HAL
    PRIV_REQUIRES_PARAM --> AUDIO_PIPELINE
    PRIV_REQUIRES_PARAM --> AUDIO_RECORDER
    PRIV_REQUIRES_PARAM --> AUDIO_SAL
    PRIV_REQUIRES_PARAM --> AUDIO_STREAM
    PRIV_REQUIRES_PARAM --> ESP_HTTP_CLIENT
    PRIV_REQUIRES_PARAM --> ESP_PERIPHERALS
    PRIV_REQUIRES_PARAM --> ESP_WEBSOCKET_CLIENT
    PRIV_REQUIRES_PARAM --> INPUT_KEY_SERVICE
    PRIV_REQUIRES_PARAM --> SPIFFS
```

Sources: [main/CMakeLists.txt:5-26]()

## Conditional Compilation Features

The build system supports several conditional compilation features controlled by environment variables and configuration options:

| Feature | Control Method | Purpose |
|---------|----------------|---------|
| **Ethernet Support** | `CONFIG_WILLOW_ETHERNET` | Enables W5500 Ethernet functionality |
| **MultiNet Speech Recognition** | `$ENV{MULTINET}` | Enables local speech recognition |
| **Version Information** | `$ENV{WILLOW_VERSION}` | Sets user agent string for HTTP requests |
| **Configuration Validation** | `$ENV{WILLOW_SDKCONFIG_SANITY_CHECKS}` | Enables build-time config validation |

### Ethernet Configuration

When `CONFIG_WILLOW_ETHERNET` is enabled, the `net` directory is added to the component sources:

```mermaid
flowchart TD
    CONFIG_CHECK{"CONFIG_WILLOW_ETHERNET<br/>defined?"}
    SET_ETHERNET_SRC["WILLOW_ETHERNET_SRC_DIRS = 'net'"]
    INCLUDE_NET["Include net/ in<br/>SRC_DIRS and INCLUDE_DIRS"]
    NO_ETHERNET["WILLOW_ETHERNET_SRC_DIRS = empty"]
    
    CONFIG_CHECK -->|Yes| SET_ETHERNET_SRC
    CONFIG_CHECK -->|No| NO_ETHERNET
    SET_ETHERNET_SRC --> INCLUDE_NET
```

Sources: [main/CMakeLists.txt:1-3](), [main/CMakeLists.txt:9](), [main/CMakeLists.txt:12]()

### MultiNet Integration

MultiNet support is enabled through an environment variable with a warning message:

```mermaid
flowchart TD
    ENV_CHECK{"$ENV{MULTINET}<br/>set?"}
    WARN_MSG["Display warning message<br/>'Please note we will not provide support'"]
    ADD_DEF["add_definitions(-DWILLOW_SUPPORT_MULTINET)"]
    NO_MULTINET["Standard build without MultiNet"]
    
    ENV_CHECK -->|Yes| WARN_MSG
    ENV_CHECK -->|No| NO_MULTINET
    WARN_MSG --> ADD_DEF
```

Sources: [CMakeLists.txt:5-8]()

## Component Exclusions

The build system explicitly excludes 47 ESP-IDF and ESP-ADF components that are not needed by Willow to reduce binary size and build time:

| Category | Excluded Components |
|----------|-------------------|
| **Development Tools** | `app_trace`, `cmock`, `idf_test`, `unity`, `perfmon` |
| **Bluetooth/Wireless** | `bluetooth_service`, `esp_hid`, `ieee802154`, `openthread` |
| **HTTP Services** | `esp_http_server`, `esp_https_ota`, `esp_https_server` |
| **Audio Services** | `battery_service`, `coredump_upload_service`, `ota_service`, `playlist` |
| **Networking** | `esp_local_ctrl`, `mqtt`, `protocomm`, `wifi_provisioning` |
| **Hardware** | `esp_eth`, `touch_element`, `ulp`, `usb` |

Sources: [CMakeLists.txt:16-47]()

## Configuration Validation

The build system includes sanity checks for Wi-Fi configuration when `WILLOW_SDKCONFIG_SANITY_CHECKS` environment variable is set:

```mermaid
flowchart TD
    SANITY_CHECK{"$ENV{WILLOW_SDKCONFIG_SANITY_CHECKS}<br/>enabled?"}
    ETHERNET_CHECK{"CONFIG_WILLOW_ETHERNET<br/>enabled?"}
    ASCII_CHECK["Check Wi-Fi password<br/>contains only ASCII characters"]
    LENGTH_CHECK["Check password length<br/>8-63 characters"]
    FATAL_ASCII["FATAL_ERROR:<br/>ASCII characters only"]
    FATAL_LENGTH["FATAL_ERROR:<br/>8-63 characters required"]
    PASS_VALIDATION["Validation passed"]
    SKIP_CHECKS["Skip Wi-Fi validation"]
    
    SANITY_CHECK -->|No| SKIP_CHECKS
    SANITY_CHECK -->|Yes| ETHERNET_CHECK
    ETHERNET_CHECK -->|Yes| SKIP_CHECKS
    ETHERNET_CHECK -->|No| ASCII_CHECK
    ASCII_CHECK -->|Fail| FATAL_ASCII
    ASCII_CHECK -->|Pass| LENGTH_CHECK
    LENGTH_CHECK -->|Fail| FATAL_LENGTH
    LENGTH_CHECK -->|Pass| PASS_VALIDATION
```

Sources: [main/CMakeLists.txt:33-46]()

## Partition and File System Configuration

The build system creates a SPIFFS partition image from the `spiffs/user` directory, which is flashed to the device during the build process:

```mermaid
graph LR
    subgraph "Source Files"
        SPIFFS_DIR["../spiffs/user/<br/>(Configuration files)"]
    end
    
    subgraph "Build Process"
        SPIFFS_CREATE["spiffs_create_partition_image()"]
        PARTITION_NAME["user"]
        FLASH_OPTION["FLASH_IN_PROJECT"]
    end
    
    subgraph "Output"
        PARTITION_IMAGE["SPIFFS Partition Image<br/>(Embedded in firmware)"]
    end
    
    SPIFFS_DIR --> SPIFFS_CREATE
    PARTITION_NAME --> SPIFFS_CREATE
    FLASH_OPTION --> SPIFFS_CREATE
    SPIFFS_CREATE --> PARTITION_IMAGE
```

Sources: [main/CMakeLists.txt:28]()

## Compiler Configuration

The build system sets strict compiler flags to ensure code quality:

| Flag | Purpose |
|------|---------|
| `-Werror` | Treat all warnings as errors |

This ensures that the codebase maintains high code quality standards by preventing compilation with any compiler warnings.

Sources: [main/CMakeLists.txt:30]()

## Version Management

Willow's version information is managed through environment variables and used for HTTP User-Agent strings:

```mermaid
flowchart TD
    VERSION_CHECK{"$ENV{WILLOW_VERSION}<br/>defined?"}
    SET_VERSION["add_definitions(<br/>-DWILLOW_USER_AGENT='Willow/$ENV{WILLOW_VERSION}')"]
    SET_DEFAULT["add_definitions(<br/>-DWILLOW_USER_AGENT='Willow/0.1')"]
    
    VERSION_CHECK -->|Yes| SET_VERSION
    VERSION_CHECK -->|No| SET_DEFAULT
```

Sources: [CMakeLists.txt:10-14]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main/idf_component.yml](main/idf_component.yml)

</details>



This document covers the management of external dependencies in the Willow project, including framework integrations, component specifications, and build system configuration. It focuses on how ESP-IDF components, third-party libraries, and framework dependencies are declared, integrated, and managed within the build system.

For information about build configuration and compilation settings, see [Build Configuration](#8.1). For details about the CI/CD pipeline and automated dependency updates, see [CI/CD Pipeline](#8.3).

## Framework Dependencies

Willow relies on three primary frameworks that provide the foundation for embedded development, audio processing, and graphics rendering.

### ESP-IDF Framework Integration

The ESP-IDF (ESP32 IoT Development Framework) serves as the base platform, with Willow requiring version 5.3.0 or higher as specified in [main/idf_component.yml:9](). The framework integration occurs through the CMake build system via [CMakeLists.txt:50]().

### ESP-ADF Integration

The ESP Audio Development Framework (ESP-ADF) provides audio processing capabilities and is integrated through an environment variable path reference in [CMakeLists.txt:49](). This framework supplies the audio pipeline infrastructure used throughout Willow's audio system.

### LVGL Graphics Framework

LVGL version 8.4.0 is used for the graphical user interface, managed as a direct dependency in [main/idf_component.yml:10]() with ESP-specific port integration through `espressif/esp_lvgl_port` component.

**Dependency Framework Architecture**
```mermaid
graph TB
    subgraph "Core Frameworks"
        ESP_IDF[ESP-IDF Framework<br/>">= 5.3.0"]
        ESP_ADF[ESP-ADF Framework<br/>"$ENV{ADF_PATH}"]
        LVGL[LVGL Graphics<br/>"8.4.0"]
    end
    
    subgraph "ESP-IDF Components"
        ESP_DSP["esp-dsp<br/>1.4.12"]
        ESP_SR["esp-sr<br/>1.9.5"]
        WEBSOCKET["esp_websocket_client<br/>1.4.0"]
        NGHTTP["nghttp<br/>1.65.0"]
    end
    
    subgraph "Touch Controllers"
        GT911["esp_lcd_touch_gt911<br/>1.1.3"]
        TT21100["esp_lcd_touch_tt21100<br/>1.1.1"]
    end
    
    subgraph "LVGL Integration"
        LVGL_PORT["esp_lvgl_port<br/>2.6.0"]
    end
    
    ESP_IDF --> ESP_DSP
    ESP_IDF --> ESP_SR
    ESP_IDF --> WEBSOCKET
    ESP_IDF --> NGHTTP
    ESP_IDF --> GT911
    ESP_IDF --> TT21100
    ESP_IDF --> LVGL_PORT
    
    LVGL --> LVGL_PORT
    ESP_ADF --> ESP_IDF
```

Sources: [main/idf_component.yml:1-11](), [CMakeLists.txt:49-50]()

## Component Dependencies

Component dependencies are managed through the ESP-IDF component system using the `idf_component.yml` manifest file, which specifies exact versions for reproducible builds.

### Audio Processing Components

| Component | Version | Purpose |
|-----------|---------|---------|
| `espressif/esp-dsp` | 1.4.12 | Digital signal processing algorithms |
| `espressif/esp-sr` | 1.9.5 | Speech recognition and wake word detection |

### Display and Touch Components

| Component | Version | Purpose |
|-----------|---------|---------|
| `espressif/esp_lcd_touch_gt911` | 1.1.3 | GT911 capacitive touch controller driver |
| `espressif/esp_lcd_touch_tt21100` | 1.1.1 | TT21100 touch controller driver |
| `espressif/esp_lvgl_port` | 2.6.0 | ESP-IDF port of LVGL graphics library |

### Network Communication Components

| Component | Version | Purpose |
|-----------|---------|---------|
| `espressif/esp_websocket_client` | 1.4.0 | WebSocket client implementation |
| `espressif/nghttp` | 1.65.0 | HTTP/2 client library |

**Component Dependency Resolution**
```mermaid
graph LR
    subgraph "idf_component.yml"
        MANIFEST["Component Manifest<br/>main/idf_component.yml"]
    end
    
    subgraph "ESP Component Registry"
        REGISTRY["ESP Component Registry<br/>components.espressif.com"]
    end
    
    subgraph "Local Dependencies"
        ESP_DSP_LOCAL["esp-dsp<br/>1.4.12"]
        ESP_SR_LOCAL["esp-sr<br/>1.9.5"]
        WEBSOCKET_LOCAL["esp_websocket_client<br/>1.4.0"]
        LVGL_PORT_LOCAL["esp_lvgl_port<br/>2.6.0"]
    end
    
    MANIFEST --> REGISTRY
    REGISTRY --> ESP_DSP_LOCAL
    REGISTRY --> ESP_SR_LOCAL  
    REGISTRY --> WEBSOCKET_LOCAL
    REGISTRY --> LVGL_PORT_LOCAL
```

Sources: [main/idf_component.yml:1-11]()

## Build System Integration

The CMake build system handles framework integration and component exclusion through environment variable references and explicit component filtering.

### Conditional Compilation Support

Conditional dependency support is implemented for optional features:

- **MultiNet Support**: Enabled via `MULTINET` environment variable, adds `WILLOW_SUPPORT_MULTINET` preprocessor definition [CMakeLists.txt:5-8]()
- **Version Information**: User agent string generation from `WILLOW_VERSION` environment variable [CMakeLists.txt:10-14]()

### Component Exclusion

To optimize build size and compilation time, numerous unused ESP-IDF components are explicitly excluded:

```
EXCLUDE_COMPONENTS = [
    "adf_utils", "app_trace", "battery_service", "bluetooth_service",
    "cmock", "coredump_upload_service", "esp_codec_dev", "esp_eth",
    "esp_event_cast", "esp_gdbstub", "esp_hid", "esp_http_server",
    "esp_https_ota", "esp_https_server", "esp_local_ctrl", "espcoredump",
    "idf_test", "ieee802154", "mqtt", "openthread", "ota_service",
    "perfmon", "playlist", "protobuf-c", "protocomm", "touch_element",
    "ulp", "unity", "usb", "wifi_provisioning"
]
```

**Build System Component Management**
```mermaid
graph TB
    subgraph "Environment Variables"
        ADF_PATH["$ENV{ADF_PATH}<br/>ESP-ADF Framework Path"]
        IDF_PATH["$ENV{IDF_PATH}<br/>ESP-IDF Framework Path"]
        MULTINET_ENV["$ENV{MULTINET}<br/>Optional MultiNet Support"]
        WILLOW_VERSION["$ENV{WILLOW_VERSION}<br/>Version String"]
    end
    
    subgraph "CMake Configuration"
        CMAKE_MAIN["CMakeLists.txt<br/>Root Configuration"]
        EXCLUDE_LIST["EXCLUDE_COMPONENTS<br/>Component Filter"]
        DEFINITIONS["Preprocessor Definitions<br/>-DWILLOW_*"]
    end
    
    subgraph "Framework Inclusion"
        ADF_CMAKE["ESP-ADF CMakeLists.txt<br/>$ENV{ADF_PATH}/CMakeLists.txt"]
        IDF_CMAKE["ESP-IDF Project CMake<br/>$ENV{IDF_PATH}/tools/cmake/project.cmake"]
    end
    
    ADF_PATH --> CMAKE_MAIN
    IDF_PATH --> CMAKE_MAIN
    MULTINET_ENV --> CMAKE_MAIN
    WILLOW_VERSION --> CMAKE_MAIN
    
    CMAKE_MAIN --> EXCLUDE_LIST
    CMAKE_MAIN --> DEFINITIONS
    CMAKE_MAIN --> ADF_CMAKE
    CMAKE_MAIN --> IDF_CMAKE
```

Sources: [CMakeLists.txt:5-52]()

## Dependency Versioning Strategy

Willow employs a strict versioning strategy with pinned dependency versions to ensure reproducible builds across different environments and development stages.

### Version Pinning

All component dependencies specify exact version numbers rather than version ranges:
- Framework dependencies use minimum version requirements (`idf: '>=5.3.0'`)
- ESP components use exact version pins (`espressif/esp-dsp: 1.4.12`)
- Third-party libraries use exact version pins (`lvgl/lvgl: 8.4.0`)

### Compatibility Matrix

| Framework | Minimum Version | Component Registry | Status |
|-----------|----------------|-------------------|---------|
| ESP-IDF | 5.3.0 | components.espressif.com | Required |
| ESP-ADF | 2.7 (via env) | Git submodule/path | Required |
| LVGL | 8.4.0 | components.espressif.com | Required |

Sources: [main/idf_component.yml:9-10](), [CMakeLists.txt:49]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-container.yml](.github/workflows/build-container.yml)
- [.github/workflows/build-willow.yml](.github/workflows/build-willow.yml)
- [.github/workflows/code-formatting.yml](.github/workflows/code-formatting.yml)
- [.github/workflows/meta.yml](.github/workflows/meta.yml)
- [.gitignore](.gitignore)

</details>



This document covers the automated Continuous Integration and Continuous Deployment (CI/CD) system for the Willow project. The CI/CD pipeline orchestrates building, testing, and releasing firmware images for multiple ESP32 device variants using GitHub Actions workflows.

For information about the build system configuration and CMake setup, see [Build Configuration](#8.1). For dependency management details, see [Dependency Management](#8.2).

## Pipeline Overview

The Willow CI/CD system implements a sophisticated multi-stage pipeline that automatically builds firmware images for supported ESP32-S3 devices. The pipeline uses intelligent change detection to optimize build times by only rebuilding components when necessary.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to main/release/*"]
        TAG["Tag Creation"]
    end
    
    subgraph "Orchestration Layer"
        META["meta workflow<br/>.github/workflows/meta.yml"]
        CHANGE_DETECT["File Change Detection<br/>tj-actions/changed-files"]
    end
    
    subgraph "Build Workflows"
        CONTAINER["build-container<br/>.github/workflows/build-container.yml"]
        WILLOW["build-willow<br/>.github/workflows/build-willow.yml"]
        FORMAT["code-formatting<br/>.github/workflows/code-formatting.yml"]
    end
    
    subgraph "Outputs"
        GHCR["Container Registry<br/>ghcr.io"]
        ARTIFACTS["Build Artifacts<br/>willow-dist.bin"]
        RELEASE["GitHub Release<br/>Binaries + SHA256"]
    end
    
    PR --> META
    PUSH --> META
    TAG --> META
    
    META --> CHANGE_DETECT
    CHANGE_DETECT --> CONTAINER
    CHANGE_DETECT --> WILLOW
    PR --> FORMAT
    
    CONTAINER --> GHCR
    CONTAINER --> WILLOW
    WILLOW --> ARTIFACTS
    WILLOW --> RELEASE
```

Sources: [.github/workflows/meta.yml:1-107](), [.github/workflows/build-container.yml:1-50](), [.github/workflows/build-willow.yml:1-133]()

## Workflow Orchestration

The `meta` workflow serves as the primary orchestrator, implementing intelligent build triggering based on file changes. It determines whether to rebuild Docker containers, Willow firmware, or both.

### Change Detection Logic

The pipeline uses file pattern matching to categorize changes:

| Change Category | Triggered Files | Action |
|----------------|----------------|---------|
| `container` | `Dockerfile`, `utils.sh`, `container.gitconfig`, `.github/workflows/build-container.yml` | Rebuild container and firmware |
| `image` | `CMakeLists.txt`, `main/**`, `partitions_willow.csv`, `sdkconfig.defaults`, `spiffs/**` | Build firmware only |

```mermaid
flowchart TD
    START["Workflow Triggered"]
    FETCH["Fetch Repository<br/>fetch-depth: 0"]
    DETECT["Change Detection<br/>tj-actions/changed-files@v45"]
    
    subgraph "Decision Matrix"
        CONTAINER_CHANGED{"Container files<br/>changed?"}
        IMAGE_CHANGED{"Image files<br/>changed?"}
        IS_TAG{"Is tag event?"}
    end
    
    subgraph "Build Decisions"
        BUILD_CONTAINER["Trigger build-container"]
        BUILD_WILLOW["Trigger build-willow"]
        CHECK_IMAGE["Check existing container<br/>ghcr.io image exists?"]
    end
    
    START --> FETCH
    FETCH --> DETECT
    DETECT --> CONTAINER_CHANGED
    DETECT --> IMAGE_CHANGED
    DETECT --> IS_TAG
    
    CONTAINER_CHANGED -->|Yes| BUILD_CONTAINER
    IS_TAG -->|Yes| BUILD_CONTAINER
    
    IMAGE_CHANGED -->|Yes| CHECK_IMAGE
    CONTAINER_CHANGED -->|No| CHECK_IMAGE
    CHECK_IMAGE -->|Image exists| BUILD_WILLOW
    CHECK_IMAGE -->|No image| BUILD_CONTAINER
    
    BUILD_CONTAINER --> BUILD_WILLOW
```

Sources: [.github/workflows/meta.yml:17-107](), [.github/workflows/meta.yml:40-56](), [.github/workflows/meta.yml:79-90]()

### Container Image Management

The workflow generates Docker metadata and manages container images in GitHub Container Registry (GHCR):

```mermaid
graph LR
    subgraph "Metadata Generation"
        REPO["github.repository"]
        GHCR_LOWER["ghcr_url (lowercase)"]
        META_ACTION["docker/metadata-action@v5"]
    end
    
    subgraph "Image Tags"
        TAG_REF["type=ref,event=tag"]
        PR_REF["type=ref,event=pr"]
        BRANCH_REF["type=ref,event=branch"]
    end
    
    subgraph "Image Existence Check"
        CHECK["cloudposse/github-action-docker-image-exists"]
        REGISTRY["Registry: ghcr.io"]
    end
    
    REPO --> GHCR_LOWER
    GHCR_LOWER --> META_ACTION
    META_ACTION --> TAG_REF
    META_ACTION --> PR_REF
    META_ACTION --> BRANCH_REF
    
    TAG_REF --> CHECK
    PR_REF --> CHECK
    BRANCH_REF --> CHECK
    CHECK --> REGISTRY
```

Sources: [.github/workflows/meta.yml:30-33](), [.github/workflows/meta.yml:58-77](), [.github/workflows/meta.yml:79-86]()

## Container Build Process

The `build-container` workflow creates the development environment container used for building Willow firmware. This container includes ESP-IDF, ESP-ADF, and all necessary build dependencies.

### Container Build Steps

```mermaid
sequenceDiagram
    participant Trigger as "Workflow Trigger"
    participant Checkout as "actions/checkout@v4"
    participant Login as "docker/login-action@v3"
    participant Build as "docker/build-push-action@v6"
    participant GHCR as "ghcr.io Registry"
    participant Next as "build-willow workflow"
    
    Trigger->>Checkout: Clone repository
    Checkout->>Login: Authenticate to GHCR
    Login->>Build: Build Docker image
    Build->>Build: Use Dockerfile context
    Build->>GHCR: Push image with labels/tags
    GHCR->>Next: Trigger Willow build with container
```

The container build process uses the following configuration:
- **Context**: Current repository root
- **Dockerfile**: `./Dockerfile`
- **Registry**: `ghcr.io`
- **Authentication**: GitHub token-based

Sources: [.github/workflows/build-container.yml:20-44](), [.github/workflows/build-container.yml:45-49]()

## Willow Firmware Build Process

The `build-willow` workflow builds firmware binaries for multiple ESP32-S3 device variants using a matrix strategy.

### Device Matrix Strategy

The workflow builds firmware for these device variants:

| Device Variant | Configuration Flag |
|---------------|-------------------|
| `ESP32-S3-BOX` | `CONFIG_ESP32_S3_BOX_BOARD=y` |
| `ESP32-S3-BOX-3` | `CONFIG_ESP32_S3_BOX_3_BOARD=y` |
| `ESP32-S3-BOX-LITE` | `CONFIG_ESP32_S3_BOX_LITE_BOARD=y` |

```mermaid
graph TB
    subgraph "Build Matrix"
        MATRIX["GitHub Actions Matrix Strategy"]
        BOX["ESP32-S3-BOX"]
        BOX3["ESP32-S3-BOX-3"]
        LITE["ESP32-S3-BOX-LITE"]
    end
    
    subgraph "Container Environment"
        CONTAINER["Docker Container<br/>ghcr.io image"]
        WORKSPACE["Mounted /willow workspace"]
        ESP_ENV["ESP-IDF environment<br/>IDF_PATH/export.sh"]
    end
    
    subgraph "Build Process"
        SETUP["./utils.sh setup"]
        CONFIG["Append CONFIG_*_BOARD=y"]
        BUILD["./utils.sh build"]
        DIST["./utils.sh dist"]
    end
    
    subgraph "Artifacts"
        DIST_BIN["willow-dist-{device}.bin"]
        OTA_BIN["willow-ota-{device}.bin"]
        SHA256["SHA256 checksums"]
        PARTITIONS["Partition files"]
    end
    
    MATRIX --> BOX
    MATRIX --> BOX3
    MATRIX --> LITE
    
    BOX --> CONTAINER
    BOX3 --> CONTAINER
    LITE --> CONTAINER
    
    CONTAINER --> WORKSPACE
    WORKSPACE --> ESP_ENV
    ESP_ENV --> SETUP
    SETUP --> CONFIG
    CONFIG --> BUILD
    BUILD --> DIST
    
    DIST --> DIST_BIN
    DIST --> OTA_BIN
    DIST --> SHA256
    DIST --> PARTITIONS
```

Sources: [.github/workflows/build-willow.yml:16-38](), [.github/workflows/build-willow.yml:68-75]()

### Build Environment Setup

The build process requires careful environment setup within the container:

1. **Git Safety**: Configure `/willow` as safe directory
2. **ESP-IDF Environment**: Source `$IDF_PATH/export.sh` 
3. **Device Configuration**: Append device-specific config flags
4. **Build Tools**: Execute `utils.sh` commands in bash shell

```mermaid
sequenceDiagram
    participant Container as "Docker Container"
    participant Git as "Git Configuration"
    participant ESP_IDF as "ESP-IDF Environment"
    participant Utils as "utils.sh"
    participant Build as "Build System"
    
    Container->>Git: git config --global --add safe.directory /willow
    Git->>ESP_IDF: Source $IDF_PATH/export.sh
    ESP_IDF->>Utils: ./utils.sh setup
    Utils->>Container: Append CONFIG_*_BOARD=y to sdkconfig
    Container->>Utils: ./utils.sh build
    Utils->>Build: Execute CMake build process
    Build->>Utils: ./utils.sh dist
    Utils->>Container: Generate distribution files
```

Sources: [.github/workflows/build-willow.yml:61-75](), [.github/workflows/build-willow.yml:68-69]()

### Artifact Management

The build process generates multiple artifact types with comprehensive SHA256 verification:

| Artifact Type | Filename Pattern | Purpose |
|--------------|------------------|---------|
| Distribution Binary | `willow-dist-{device}.bin` | Complete firmware flash image |
| OTA Binary | `willow-ota-{device}.bin` | Over-the-air update package |
| Partition Files | `willow-partitions-{device}` | Partition table and binaries |
| Checksums | `*.sha256sum.txt` | File integrity verification |

Sources: [.github/workflows/build-willow.yml:76-103](), [.github/workflows/build-willow.yml:79-82]()

## Release Management

For tagged releases, the pipeline automatically creates GitHub releases with all build artifacts and consolidated checksums.

### Release Artifact Collection

```mermaid
graph TB
    subgraph "Artifact Download"
        DOWNLOAD["actions/download-artifact@v4"]
        PATTERN["Pattern: '!*.dockerbuild'"]
        EXCLUDE["Exclude Docker build artifacts"]
    end
    
    subgraph "Checksum Consolidation"
        FIND["Find *.sha256sum.txt files"]
        CAT["Concatenate all checksums"]
        SORT["Sort and deduplicate"]
        SHA256SUMS["sha256sums.txt"]
    end
    
    subgraph "Release Creation"
        RELEASE["ncipollo/release-action@v1"]
        ARTIFACTS["Binary artifacts"]
        PRERELEASE["Prerelease detection"]
    end
    
    DOWNLOAD --> PATTERN
    PATTERN --> EXCLUDE
    EXCLUDE --> FIND
    FIND --> CAT
    CAT --> SORT
    SORT --> SHA256SUMS
    
    SHA256SUMS --> RELEASE
    ARTIFACTS --> RELEASE
    PRERELEASE --> RELEASE
```

The release process includes automatic prerelease detection for tags containing: `delete`, `alpha`, `beta`, `pre`, or `rc`.

Sources: [.github/workflows/build-willow.yml:105-133](), [.github/workflows/build-willow.yml:124-132]()

## Code Quality Checks

The `code-formatting` workflow ensures code quality through automated formatting checks on pull requests.

### Formatting Tools

| Tool | Target | Configuration |
|------|--------|---------------|
| `clang-format` | C/C++ code in `main/` | Version 15, jidicula/clang-format-action |
| `editorconfig-checker` | All files | wow-rp-addons/actions-editorconfig-check |

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        PR["Pull Request Trigger"]
        CLANG["clang-format@v4.14.0"]
        EDITOR["editorconfig-check@v1.0.2"]
    end
    
    subgraph "Check Scope"
        MAIN_DIR["main/ directory"]
        CHANGED_FILES["Git changed files"]
    end
    
    PR --> CLANG
    PR --> EDITOR
    CLANG --> MAIN_DIR
    EDITOR --> CHANGED_FILES
```

Sources: [.github/workflows/code-formatting.yml:1-25](), [.github/workflows/code-formatting.yml:6-15](), [.github/workflows/code-formatting.yml:16-24]()

## Build Optimization

The CI/CD pipeline implements several optimization strategies:

1. **Conditional Builds**: Only rebuild when relevant files change
2. **Container Reuse**: Reuse existing container images when possible
3. **Parallel Matrix Builds**: Build multiple device variants simultaneously
4. **Artifact Caching**: Upload and reuse build artifacts efficiently

The intelligent triggering system reduces unnecessary builds while ensuring all changes are properly validated and deployed.

Sources: [.github/workflows/meta.yml:40-107](), [.github/workflows/build-willow.yml:17-23]()