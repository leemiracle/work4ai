<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 1 Overview · fetched 2026-11-25 -->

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

