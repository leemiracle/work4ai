<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 3 Core Architecture · fetched 2026-11-25 -->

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

