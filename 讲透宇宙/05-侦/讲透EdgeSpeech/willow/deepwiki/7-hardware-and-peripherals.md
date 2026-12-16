<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 7 Hardware and Peripherals · fetched 2026-11-25 -->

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

