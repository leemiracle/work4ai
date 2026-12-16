# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Pipecat ESP32 Client SDK, a WebRTC-based real-time communication system designed for ESP32-S3 devices. The SDK enables ESP32-S3 development boards to establish peer-to-peer audio communication with Pipecat bots through WebRTC protocols, supporting real-time voice interaction and bot integration.

For step-by-step setup instructions, see [Getting Started](#1.1). For detailed hardware specifications, see [Hardware Requirements](#1.2). For in-depth technical documentation of individual components, see [System Architecture](#2).

## System Overview

The Pipecat ESP32 Client SDK transforms ESP32-S3 development boards into WebRTC-capable voice communication devices. The system captures audio through onboard microphones, encodes it using the Opus codec, and transmits it over WebRTC peer connections to remote Pipecat bots. Simultaneously, it receives and decodes audio responses, creating a bidirectional real-time voice interface.

The SDK is built on ESP-IDF v5.4.2 and integrates several key technologies: WebRTC for peer-to-peer communication, Opus codec for audio compression, RTVI (Real-Time Voice Interface) for bot interaction protocols, and LVGL for display management on supported boards.

**Core System Components**

```mermaid
graph TB
    subgraph "ESP32-S3 Device"
        main_h["main.h<br/>Function Declarations"]
        
        subgraph "Audio System"
            pipecat_init_audio_capture["pipecat_init_audio_capture()"]
            pipecat_init_audio_encoder["pipecat_init_audio_encoder()"]
            pipecat_init_audio_decoder["pipecat_init_audio_decoder()"]
            pipecat_send_audio["pipecat_send_audio()"]
            pipecat_audio_decode["pipecat_audio_decode()"]
        end
        
        subgraph "WebRTC System"
            pipecat_init_webrtc["pipecat_init_webrtc()"]
            pipecat_webrtc_loop["pipecat_webrtc_loop()"]
            pipecat_http_request["pipecat_http_request()"]
            PeerConnection["PeerConnection*<br/>peer_connection"]
        end
        
        subgraph "RTVI System"
            pipecat_init_rtvi["pipecat_init_rtvi()"]
            pipecat_rtvi_send_client_ready["pipecat_rtvi_send_client_ready()"]
            pipecat_rtvi_handle_message["pipecat_rtvi_handle_message()"]
            rtvi_callbacks_t["rtvi_callbacks_t<br/>struct"]
        end
        
        subgraph "Infrastructure"
            pipecat_init_wifi["pipecat_init_wifi()"]
            pipecat_init_screen["pipecat_init_screen()"]
            pipecat_screen_log["pipecat_screen_log()"]
        end
    end
    
    subgraph "External Systems"
        PIPECAT_SMALLWEBRTC_URL["PIPECAT_SMALLWEBRTC_URL<br/>Environment Variable"]
        WIFI_SSID["WIFI_SSID<br/>Environment Variable"]
        WIFI_PASSWORD["WIFI_PASSWORD<br/>Environment Variable"]
    end
    
    main_h --> pipecat_init_audio_capture
    main_h --> pipecat_init_webrtc
    main_h --> pipecat_init_rtvi
    main_h --> pipecat_init_wifi
    main_h --> pipecat_init_screen
    
    pipecat_init_webrtc --> PeerConnection
    pipecat_send_audio --> PeerConnection
    pipecat_init_rtvi --> rtvi_callbacks_t
    pipecat_init_rtvi --> PeerConnection
    
    pipecat_webrtc_loop --> pipecat_http_request
    pipecat_http_request --> PIPECAT_SMALLWEBRTC_URL
    pipecat_init_wifi --> WIFI_SSID
    pipecat_init_wifi --> WIFI_PASSWORD
```

Sources: [esp32-s3-box-3/src/main.h:1-41]()

## Application Initialization Flow

The system follows a structured initialization sequence that establishes all necessary components before entering the main processing loop.

**System Initialization Sequence**

```mermaid
sequenceDiagram
    participant app_main as "app_main()"
    participant wifi as "pipecat_init_wifi()"
    participant webrtc as "pipecat_init_webrtc()"
    participant audio_cap as "pipecat_init_audio_capture()"
    participant audio_enc as "pipecat_init_audio_encoder()"
    participant audio_dec as "pipecat_init_audio_decoder()"
    participant rtvi as "pipecat_init_rtvi()"
    participant screen as "pipecat_init_screen()"
    participant loop as "pipecat_webrtc_loop()"
    
    app_main->>wifi: "Initialize WiFi connection"
    wifi-->>app_main: "Connection established"
    
    app_main->>webrtc: "Initialize WebRTC subsystem"
    webrtc-->>app_main: "WebRTC ready"
    
    app_main->>audio_cap: "Initialize audio capture"
    audio_cap-->>app_main: "Microphone ready"
    
    app_main->>audio_enc: "Initialize Opus encoder"
    audio_enc-->>app_main: "Encoder ready"
    
    app_main->>audio_dec: "Initialize Opus decoder"
    audio_dec-->>app_main: "Decoder ready"
    
    app_main->>rtvi: "Initialize RTVI with callbacks"
    rtvi-->>app_main: "RTVI ready"
    
    app_main->>screen: "Initialize display system"
    screen-->>app_main: "Display ready"
    
    app_main->>loop: "Enter main processing loop"
    
    Note over loop: "Continuous WebRTC processing<br/>Audio streaming<br/>RTVI message handling"
```

Sources: [esp32-s3-box-3/src/main.h:9-41]()

## RTVI Callback System

The SDK implements a callback-based architecture for handling Real-Time Voice Interface events from connected Pipecat bots.

**RTVI Callback Architecture**

```mermaid
graph TB
    subgraph "RTVI Callback System"
        rtvi_callbacks_t_struct["rtvi_callbacks_t struct"]
        
        subgraph "Callback Functions"
            on_bot_started_speaking["on_bot_started_speaking()"]
            on_bot_stopped_speaking["on_bot_stopped_speaking()"]
            on_bot_tts_text["on_bot_tts_text(const char* text)"]
        end
        
        subgraph "RTVI Processing"
            pipecat_rtvi_handle_message_func["pipecat_rtvi_handle_message()"]
            pipecat_rtvi_send_client_ready_func["pipecat_rtvi_send_client_ready()"]
            pipecat_rtvi_callbacks_global["pipecat_rtvi_callbacks<br/>global variable"]
        end
        
        subgraph "Application Layer"
            pipecat_init_rtvi_func["pipecat_init_rtvi(PeerConnection*, rtvi_callbacks_t*)"]
            application_callbacks["Application-defined<br/>callback implementations"]
        end
    end
    
    rtvi_callbacks_t_struct --> on_bot_started_speaking
    rtvi_callbacks_t_struct --> on_bot_stopped_speaking
    rtvi_callbacks_t_struct --> on_bot_tts_text
    
    pipecat_init_rtvi_func --> pipecat_rtvi_callbacks_global
    pipecat_init_rtvi_func --> rtvi_callbacks_t_struct
    
    pipecat_rtvi_handle_message_func --> on_bot_started_speaking
    pipecat_rtvi_handle_message_func --> on_bot_stopped_speaking
    pipecat_rtvi_handle_message_func --> on_bot_tts_text
    
    application_callbacks --> pipecat_init_rtvi_func
    
    pipecat_rtvi_send_client_ready_func -.-> "WebRTC PeerConnection"
```

Sources: [esp32-s3-box-3/src/main.h:24-34]()

## Supported Hardware Platforms

The SDK supports multiple ESP32-S3 development boards with varying capabilities:

| Hardware Platform | WebRTC Support | Audio I/O | Display | Touch Interface |
|-------------------|----------------|-----------|---------|-----------------|
| ESP32-S3-BOX-3 | ✓ | ✓ | ✓ | ✓ |
| Freenove ESP32-S3-WROOM | ✓ | ✓ | ✗ | ✗ |
| Sonatino ESP32-S3 Audio Board | ✓ | ✓ | ✗ | ✗ |
| Linux (Simulation) | ✓ | Limited | ✗ | ✗ |

The system requires specific environment variables for configuration:

- `WIFI_SSID`: WiFi network name for connectivity
- `WIFI_PASSWORD`: WiFi network password
- `PIPECAT_SMALLWEBRTC_URL`: WebRTC signaling server endpoint (e.g., `http://192.168.1.10:7860/api/offer`)

Sources: [README.md:5-43]()

## Build System Integration

The SDK integrates with ESP-IDF's build system through CMake configuration, supporting both ESP32-S3 hardware targets and Linux simulation environments.

**Build Target Configuration**

```mermaid
graph LR
    subgraph "Build System"
        idf_py["idf.py"]
        cmake_config["CMake Configuration"]
        esp_idf_tools["ESP-IDF Tools"]
        
        subgraph "Target Selection"
            esp32s3_target["--set-target esp32s3"]
            linux_target["--set-target linux"]
        end
        
        subgraph "Build Outputs"
            esp32s3_binary["Firmware Binary<br/>Flash to Hardware"]
            linux_binary["./build/src.elf<br/>Direct Execution"]
        end
    end
    
    subgraph "Environment Setup"
        export_sh["source PATH_TO_ESP_IDF/export.sh"]
        env_vars["Environment Variables<br/>WIFI_SSID, WIFI_PASSWORD<br/>PIPECAT_SMALLWEBRTC_URL"]
    end
    
    export_sh --> esp_idf_tools
    env_vars --> cmake_config
    esp_idf_tools --> idf_py
    
    idf_py --> esp32s3_target
    idf_py --> linux_target
    
    esp32s3_target --> esp32s3_binary
    linux_target --> linux_binary
    
    esp32s3_binary --> "idf.py flash"
    linux_binary --> "Direct execution"
```

Sources: [README.md:47-101]()

## Core Constants and Configuration

The system defines several critical constants that govern its operation:

- `LOG_TAG`: Set to `"pipecat"` for consistent logging identification
- `MAX_HTTP_OUTPUT_BUFFER`: 4096 bytes for HTTP response handling
- `HTTP_TIMEOUT_MS`: 10000 milliseconds for HTTP request timeouts
- `TICK_INTERVAL`: 15 milliseconds for main loop timing

These constants are defined in [esp32-s3-box-3/src/main.h:3-6]() and control the system's timing, memory usage, and network behavior.

Sources: [esp32-s3-box-3/src/main.h:3-6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [esp32-s3-box-3/CMakeLists.txt](esp32-s3-box-3/CMakeLists.txt)

</details>



This guide provides step-by-step instructions for setting up, building, and deploying the Pipecat ESP32 Client SDK firmware to ESP32-S3 hardware. The guide covers environment setup, build configuration, and device flashing to establish WebRTC-based real-time communication with Pipecat bots.

For information about hardware compatibility and requirements, see [Hardware Requirements](#1.2). For detailed system architecture information, see [System Architecture](#2).

## Prerequisites

### Hardware Requirements

The SDK supports ESP32-S3 devices and Linux simulation. Supported development boards include:

| Device | Model | Status |
|--------|-------|---------|
| Freenove ESP32-S3-WROOM | Development Board | Tested |
| Sonatino ESP32-S3 Audio | Development Board | Tested |
| Espressif ESP32-S3-BOX-3 | Reference Design | Primary Target |

### Software Requirements

- ESP-IDF toolchain (version 5.4.2 or compatible)
- Git with submodule support
- CMake build system
- Serial port access for device flashing

## Environment Setup

### Repository Setup

Clone the repository with all submodules:

```bash
git clone --recursive https://github.com/pipecat-ai/pipecat-esp32.git
```

The recursive flag is essential as the project depends on external libraries managed through Git submodules.

### ESP-IDF Installation

Install the ESP-IDF toolchain following the [official ESP-IDF installation guide](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/linux-macos-setup.html).

After installation, load the ESP-IDF tools in your terminal:

```bash
source PATH_TO_ESP_IDF/export.sh
```

### Environment Variables

Configure the required environment variables before building:

```bash
export WIFI_SSID=your_network_name
export WIFI_PASSWORD=your_network_password
export PIPECAT_SMALLWEBRTC_URL=http://your_server:7860/api/offer
```

| Variable | Purpose | Example |
|----------|---------|---------|
| `WIFI_SSID` | WiFi network name | `MyNetwork` |
| `WIFI_PASSWORD` | WiFi password | `MyPassword123` |
| `PIPECAT_SMALLWEBRTC_URL` | WebRTC signaling endpoint | `http://192.168.1.10:7860/api/offer` |

**Build System Environment Variable Validation**
```mermaid
graph TB
    CMAKE["cmake (CMakeLists.txt)"]
    ENV_CHECK{"Environment Variables Check"}
    WIFI_VARS["WIFI_SSID + WIFI_PASSWORD"]
    WEBRTC_VAR["PIPECAT_SMALLWEBRTC_URL"]
    COMPILE_DEFS["Compile Definitions"]
    BUILD_FAIL["Build Failure"]
    BUILD_SUCCESS["Build Success"]
    
    CMAKE --> ENV_CHECK
    ENV_CHECK --> WIFI_VARS
    ENV_CHECK --> WEBRTC_VAR
    
    WIFI_VARS --> |"Missing (ESP32 only)"| BUILD_FAIL
    WEBRTC_VAR --> |"Missing"| BUILD_FAIL
    WIFI_VARS --> |"Present"| COMPILE_DEFS
    WEBRTC_VAR --> |"Present"| COMPILE_DEFS
    
    COMPILE_DEFS --> BUILD_SUCCESS
```

Sources: [esp32-s3-box-3/CMakeLists.txt:4-10](), [esp32-s3-box-3/CMakeLists.txt:12-14](), [esp32-s3-box-3/CMakeLists.txt:8-9](), [esp32-s3-box-3/CMakeLists.txt:20]()

## Build System Overview

The build system uses ESP-IDF's CMake-based build system with custom component integration:

**Build System Architecture**
```mermaid
graph TB
    subgraph "Project Structure"
        ROOT["pipecat-esp32/"]
        ESP32_DIR["esp32-s3-box-3/"]
        SRC_DIR["src/"]
        COMPONENTS_DIR["components/"]
    end
    
    subgraph "CMake Configuration"
        MAIN_CMAKE["CMakeLists.txt"]
        PROJECT_CMAKE["project.cmake"]
        COMPONENT_DIRS["EXTRA_COMPONENT_DIRS"]
    end
    
    subgraph "Components"
        SRC_COMP["src"]
        SRTP_COMP["srtp"]
        PEER_COMP["peer"]
        OPUS_COMP["esp-libopus"]
        ESP_STUBS["esp_stubs (Linux)"]
    end
    
    subgraph "Build Targets"
        ESP32S3_TARGET["esp32s3"]
        LINUX_TARGET["linux"]
    end
    
    ROOT --> ESP32_DIR
    ESP32_DIR --> SRC_DIR
    ESP32_DIR --> COMPONENTS_DIR
    ESP32_DIR --> MAIN_CMAKE
    
    MAIN_CMAKE --> COMPONENT_DIRS
    MAIN_CMAKE --> PROJECT_CMAKE
    
    COMPONENT_DIRS --> SRC_COMP
    COMPONENT_DIRS --> SRTP_COMP
    COMPONENT_DIRS --> PEER_COMP
    COMPONENT_DIRS --> OPUS_COMP
    COMPONENT_DIRS --> ESP_STUBS
    
    PROJECT_CMAKE --> ESP32S3_TARGET
    PROJECT_CMAKE --> LINUX_TARGET
```

Sources: [esp32-s3-box-3/CMakeLists.txt:22-23](), [esp32-s3-box-3/CMakeLists.txt:25-32](), [esp32-s3-box-3/CMakeLists.txt:34-35]()

## Building the Firmware

### Navigate to Build Directory

```bash
cd esp32-s3-box-3
```

### Set Build Target

Configure the target platform:

For ESP32-S3 hardware:
```bash
idf.py --preview set-target esp32s3
```

For Linux simulation:
```bash
idf.py --preview set-target linux
```

### Build the Project

Execute the build process:

```bash
idf.py build
```

The build system will:
1. Validate environment variables
2. Configure components based on target
3. Compile source files and dependencies
4. Link the final executable

### Build Outputs

| Target | Output Location | Description |
|--------|----------------|-------------|
| `esp32s3` | `build/` directory | Firmware binary for flashing |
| `linux` | `build/src.elf` | Executable for simulation |

## Flashing and Deployment

### ESP32-S3 Hardware Deployment

**Linux Systems:**
```bash
idf.py -p /dev/ttyACM0 flash
```

Replace `/dev/ttyACM0` with your device's serial port. Use `sudo dmesg` to identify the correct device.

**macOS Systems:**
```bash
idf.py flash
```

### Linux Simulation

For Linux target builds, run the executable directly:

```bash
./build/src.elf
```

Note: Linux simulation provides limited functionality (no audio hardware integration).

**Deployment Flow**
```mermaid
graph TB
    BUILD["idf.py build"]
    TARGET_CHECK{"Target Platform"}
    ESP32_FLASH["idf.py flash"]
    LINUX_RUN["./build/src.elf"]
    DEVICE_BOOT["Device Boot"]
    WIFI_CONNECT["WiFi Connection"]
    WEBRTC_INIT["WebRTC Initialization"]
    BOT_READY["Ready for Bot Connection"]
    
    BUILD --> TARGET_CHECK
    TARGET_CHECK --> |"esp32s3"| ESP32_FLASH
    TARGET_CHECK --> |"linux"| LINUX_RUN
    
    ESP32_FLASH --> DEVICE_BOOT
    LINUX_RUN --> WIFI_CONNECT
    DEVICE_BOOT --> WIFI_CONNECT
    WIFI_CONNECT --> WEBRTC_INIT
    WEBRTC_INIT --> BOT_READY
```

Sources: [README.md:69-89](), [README.md:63-67]()

## Verification and Testing

### System Startup Verification

After flashing, the device should:
1. Boot and initialize hardware
2. Connect to WiFi network using configured credentials
3. Initialize WebRTC components
4. Display ready status on screen (ESP32-S3-BOX-3)

### Pipecat Bot Connection

Test the system with a Pipecat foundational example:

```bash
python examples/foundational/07-interruptible.py --host YOUR_IP --esp32
```

Replace `YOUR_IP` with your machine's IP address that matches the `PIPECAT_SMALLWEBRTC_URL` configuration.

### Common Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| Build failure | Missing environment variables | Verify all required variables are set |
| Flash failure | Incorrect serial port | Check device connection and port |
| WiFi connection failure | Wrong credentials | Verify SSID and password |
| WebRTC connection failure | Invalid URL | Check `PIPECAT_SMALLWEBRTC_URL` |

Sources: [README.md:91-102](), [README.md:33-43]()

---

# Page: Hardware Requirements

# Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [esp32-s3-box-3/dependencies.lock](esp32-s3-box-3/dependencies.lock)
- [esp32-s3-box-3/partitions.csv](esp32-s3-box-3/partitions.csv)
- [esp32-s3-box-3/sdkconfig.defaults](esp32-s3-box-3/sdkconfig.defaults)
- [esp32-s3-box-3/src/idf_component.yml](esp32-s3-box-3/src/idf_component.yml)

</details>



This document outlines the hardware requirements and supported platforms for the Pipecat ESP32 Client SDK. It covers the specific ESP32-S3 development boards that have been tested and validated, along with their hardware specifications and capabilities required for real-time WebRTC communication.

For information about software dependencies and build system requirements, see [Build System and Dependencies](#3). For setup instructions, see [Getting Started](#1.1).

## Supported Hardware Platforms

The Pipecat ESP32 Client SDK has been developed and tested on two primary platforms:

| Platform | Support Level | Audio Capability | WebRTC Support |
|----------|---------------|------------------|----------------|
| ESP32-S3 | Full | Complete | Full |
| Linux | Limited | None | Simulation only |

### ESP32-S3 Development Boards

The following ESP32-S3 development boards are officially supported and tested:

#### Primary Target: ESP32-S3-BOX-3
- **Manufacturer**: Espressif
- **Model**: ESP32-S3-BOX-3
- **Availability**: [DigiKey](https://www.digikey.com/short/fb2vjrpn)
- **Status**: Primary development platform
- **Features**: Integrated display, audio codec, touch interface

#### Alternative Boards
- **Freenove ESP32-S3-WROOM**: Basic ESP32-S3 development board
- **Sonatino ESP32-S3 Audio Development Board**: Audio-focused development board

```mermaid
graph TB
    subgraph "Supported Platforms"
        ESP32S3["ESP32-S3 Hardware"]
        LINUX["Linux Simulation"]
    end
    
    subgraph "ESP32-S3 Board Options"
        BOX3["ESP32-S3-BOX-3<br/>Primary Target"]
        FREENOVE["Freenove ESP32-S3-WROOM<br/>Alternative"]
        SONATINO["Sonatino Audio Board<br/>Alternative"]
    end
    
    subgraph "Capabilities"
        FULL_AUDIO["Full Audio Support"]
        WEBRTC_FULL["Complete WebRTC"]
        DISPLAY["Display Interface"]
        TOUCH["Touch Input"]
        WIFI["WiFi Connectivity"]
    end
    
    ESP32S3 --> BOX3
    ESP32S3 --> FREENOVE
    ESP32S3 --> SONATINO
    
    BOX3 --> FULL_AUDIO
    BOX3 --> WEBRTC_FULL
    BOX3 --> DISPLAY
    BOX3 --> TOUCH
    BOX3 --> WIFI
    
    FREENOVE --> FULL_AUDIO
    FREENOVE --> WEBRTC_FULL
    FREENOVE --> WIFI
    
    SONATINO --> FULL_AUDIO
    SONATINO --> WEBRTC_FULL
    SONATINO --> WIFI
    
    LINUX --> WEBRTC_FULL
```

Sources: [README.md:3-14]()

## ESP32-S3 Hardware Specifications

The ESP32-S3 microcontroller provides the following hardware capabilities required for real-time WebRTC communication:

### Core Processor Requirements
- **CPU**: Dual-core Xtensa LX7 @ 240MHz
- **Memory**: SPIRAM (PSRAM) in Octal mode
- **Flash**: Partitioned storage for firmware and data
- **Target**: `esp32s3` as configured in build system

### Memory Configuration
The system requires specific memory configurations for optimal performance:

```mermaid
graph TB
    subgraph "ESP32-S3 Memory Architecture"
        CPU["Dual-core Xtensa LX7<br/>240MHz"]
        SPIRAM["SPIRAM (PSRAM)<br/>Octal Mode"]
        FLASH["Flash Memory<br/>Partitioned"]
    end
    
    subgraph "Memory Partitions"
        NVS["nvs<br/>0x9000 - 0x6000"]
        PHY["phy_init<br/>0xf000 - 0x1000"]
        FACTORY["factory<br/>0x10000 - 0x180000"]
    end
    
    subgraph "Stack Allocations"
        MAIN_TASK["Main Task<br/>16384 bytes"]
        LIBPEER["libpeer Stack<br/>Large allocation"]
    end
    
    CPU --> SPIRAM
    CPU --> FLASH
    FLASH --> NVS
    FLASH --> PHY
    FLASH --> FACTORY
    
    CPU --> MAIN_TASK
    CPU --> LIBPEER
```

Sources: [esp32-s3-box-3/partitions.csv:1-6](), [esp32-s3-box-3/sdkconfig.defaults:22-26]()

## Audio Hardware Requirements

Real-time audio processing requires specific hardware capabilities:

### Audio Codec Support
- **Codec**: Hardware audio codec with microphone and speaker support
- **Format**: PCM audio processing with Opus encoding/decoding
- **Sample Rate**: Configurable for real-time communication
- **Channels**: Mono/stereo support

### ESP32-S3-BOX-3 Audio Features
- Integrated audio codec (`esp_codec_dev` component)
- Built-in microphone for audio capture
- Built-in speaker for audio playback
- Audio processing pipeline optimized for WebRTC

```mermaid
graph LR
    subgraph "Audio Processing Pipeline"
        MIC["Microphone<br/>Audio Input"]
        CAPTURE["pipecat_audio<br/>Capture Task"]
        OPUS_ENC["Opus Encoder<br/>PCM to Opus"]
        WEBRTC_OUT["WebRTC Output<br/>Stream"]
    end
    
    subgraph "Audio Playback Pipeline"
        WEBRTC_IN["WebRTC Input<br/>Stream"]
        OPUS_DEC["Opus Decoder<br/>Opus to PCM"]
        PLAYBACK["pipecat_audio<br/>Playback Task"]
        SPEAKER["Speaker<br/>Audio Output"]
    end
    
    MIC --> CAPTURE
    CAPTURE --> OPUS_ENC
    OPUS_ENC --> WEBRTC_OUT
    
    WEBRTC_IN --> OPUS_DEC
    OPUS_DEC --> PLAYBACK
    PLAYBACK --> SPEAKER
```

Sources: [esp32-s3-box-3/dependencies.lock:66-75]()

## Display Hardware Requirements

The ESP32-S3-BOX-3 includes integrated display capabilities:

### Display Specifications
- **Controller**: ILI9341 LCD controller
- **Touch Interface**: GT911 or TT21100 touch controllers
- **Graphics Library**: LVGL v9.3.0 for UI rendering
- **Purpose**: System status display and logging interface

### Display Component Dependencies
- `esp_lcd_ili9341`: LCD controller driver
- `esp_lcd_touch_gt911`: Touch controller driver (option 1)
- `esp_lcd_touch_tt21100`: Touch controller driver (option 2)
- `esp_lvgl_port`: LVGL graphics library port

Sources: [esp32-s3-box-3/dependencies.lock:76-141]()

## Development Environment Requirements

### ESP-IDF Framework
- **Version**: ESP-IDF v5.4.2 (minimum)
- **Target**: `esp32s3` platform support
- **Components**: Core ESP-IDF components and BSP

### Board Support Package
- **Component**: `espressif/esp-box-3` v3.0.0~1
- **Dependencies**: Button, codec, display, and touch drivers
- **Platform**: ESP32-S3 specific implementation

```mermaid
graph TB
    subgraph "Development Dependencies"
        ESP_IDF["ESP-IDF v5.4.2<br/>Core Framework"]
        BSP["esp-box-3 BSP<br/>v3.0.0~1"]
        CMAKE["CMake Build System"]
    end
    
    subgraph "Hardware Abstraction"
        BUTTON["espressif/button<br/>v4.1.3"]
        CODEC["esp_codec_dev<br/>v1.3.5"]
        LCD["esp_lcd_ili9341<br/>v1.2.0"]
        TOUCH["esp_lcd_touch<br/>v1.1.2"]
        LVGL["lvgl/lvgl<br/>v9.3.0"]
    end
    
    subgraph "System Components"
        ICM["icm42670<br/>v2.0.2"]
        UTILITIES["cmake_utilities<br/>v0.5.3"]
    end
    
    ESP_IDF --> BSP
    BSP --> BUTTON
    BSP --> CODEC
    BSP --> LCD
    BSP --> TOUCH
    BSP --> LVGL
    BSP --> ICM
    
    CMAKE --> ESP_IDF
    ESP_IDF --> UTILITIES
```

Sources: [esp32-s3-box-3/dependencies.lock:152-168](), [esp32-s3-box-3/src/idf_component.yml:1-8]()

## Performance and Optimization Requirements

### CPU Configuration
- **Frequency**: 240MHz maximum (`CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240`)
- **Optimization**: Performance optimization enabled (`CONFIG_COMPILER_OPTIMIZATION_PERF`)
- **Assertions**: Disabled for performance (`CONFIG_COMPILER_OPTIMIZATION_ASSERTIONS_DISABLE`)

### Memory Optimization
- **SPIRAM Mode**: Octal mode for maximum bandwidth (`CONFIG_SPIRAM_MODE_OCT`)
- **Stack Size**: 16384 bytes for main task (`CONFIG_ESP_MAIN_TASK_STACK_SIZE`)
- **Watchdog**: Disabled for real-time performance

### Security Configuration
- **TLS**: Insecure mode for development (`CONFIG_ESP_TLS_INSECURE`)
- **DTLS-SRTP**: Enabled for WebRTC security (`CONFIG_MBEDTLS_SSL_PROTO_DTLS`)

Sources: [esp32-s3-box-3/sdkconfig.defaults:1-36]()

## Network Hardware Requirements

### WiFi Connectivity
- **Standard**: IEEE 802.11 b/g/n
- **Security**: WPA/WPA2 support
- **Configuration**: SSID and password via environment variables
- **Purpose**: WebRTC signaling and media transport

### Network Stack Requirements
- **Protocol**: HTTP/HTTPS for signaling
- **WebRTC**: UDP/TCP for media transport
- **DTLS**: Secure media transport
- **DNS**: Domain name resolution

The ESP32-S3's integrated WiFi capabilities provide sufficient bandwidth and latency characteristics for real-time WebRTC communication when connected to a suitable network infrastructure.

Sources: [README.md:33-43]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.cpp](esp32-s3-box-3/src/main.cpp)
- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)

</details>



This page provides a comprehensive overview of the Pipecat ESP32 Client SDK's system architecture, detailing how the main components interact to provide real-time WebRTC communication capabilities on ESP32-S3 hardware. The architecture encompasses WebRTC signaling, audio processing, WiFi connectivity, display management, and Real-Time Voice Interface (RTVI) integration.

For detailed information about individual subsystems, see [WebRTC Communication System](#2.1), [Audio Processing](#2.2), [WiFi and Networking](#2.3), [Display and User Interface](#2.4), and [Real-Time Voice Interface (RTVI)](#2.5). For build configuration details, see [Build System and Dependencies](#3).

## System Overview

The Pipecat ESP32 Client SDK implements a WebRTC-based communication system that enables real-time audio streaming and bot interaction on ESP32-S3 devices. The system is designed around a main application loop that coordinates multiple subsystems for media processing, network communication, and user interface management.

### System Initialization Flow

The system follows a structured initialization sequence managed by the `app_main()` function:

```mermaid
graph TD
    START["app_main()"] --> NVS["nvs_flash_init()"]
    NVS --> EVENT_LOOP["esp_event_loop_create_default()"]
    EVENT_LOOP --> SCREEN["pipecat_init_screen()"]
    SCREEN --> PEER["peer_init()"]
    PEER --> AUDIO_CAP["pipecat_init_audio_capture()"]
    AUDIO_CAP --> AUDIO_DEC["pipecat_init_audio_decoder()"]
    AUDIO_DEC --> WIFI["pipecat_init_wifi()"]
    WIFI --> WEBRTC["pipecat_init_webrtc()"]
    WEBRTC --> MAIN_LOOP["pipecat_webrtc_loop()"]
    MAIN_LOOP --> DELAY["vTaskDelay(TICK_INTERVAL)"]
    DELAY --> MAIN_LOOP
```

**Sources:** [esp32-s3-box-3/src/main.cpp:10-33]()

### Core System Components

The architecture consists of five primary subsystems that work together to provide comprehensive WebRTC functionality:

```mermaid
graph TB
    subgraph "Main Application Layer"
        MAIN_H["main.h<br/>Function Prototypes"]
        MAIN_CPP["main.cpp<br/>app_main()"]
    end
    
    subgraph "WebRTC Subsystem"
        WEBRTC_INIT["pipecat_init_webrtc()"]
        WEBRTC_LOOP["pipecat_webrtc_loop()"]
        HTTP_REQ["pipecat_http_request()"]
        PEER_CONN["PeerConnection"]
    end
    
    subgraph "Audio Processing Subsystem"
        AUDIO_CAP["pipecat_init_audio_capture()"]
        AUDIO_DEC["pipecat_init_audio_decoder()"]
        AUDIO_ENC["pipecat_init_audio_encoder()"]
        SEND_AUDIO["pipecat_send_audio()"]
        DECODE_AUDIO["pipecat_audio_decode()"]
    end
    
    subgraph "WiFi Subsystem"
        WIFI_INIT["pipecat_init_wifi()"]
    end
    
    subgraph "Screen Subsystem"
        SCREEN_INIT["pipecat_init_screen()"]
        SCREEN_LOG["pipecat_screen_system_log()"]
        SCREEN_NEW_LOG["pipecat_screen_new_log()"]
    end
    
    subgraph "RTVI Subsystem"
        RTVI_INIT["pipecat_init_rtvi()"]
        RTVI_CALLBACKS["rtvi_callbacks_t"]
        RTVI_SEND["pipecat_rtvi_send_client_ready()"]
        RTVI_HANDLE["pipecat_rtvi_handle_message()"]
    end
    
    MAIN_CPP --> WEBRTC_INIT
    MAIN_CPP --> AUDIO_CAP
    MAIN_CPP --> WIFI_INIT
    MAIN_CPP --> SCREEN_INIT
    
    WEBRTC_LOOP --> SEND_AUDIO
    WEBRTC_LOOP --> RTVI_HANDLE
    PEER_CONN --> RTVI_INIT
    
    RTVI_CALLBACKS --> SCREEN_LOG
```

**Sources:** [esp32-s3-box-3/src/main.h:8-41](), [esp32-s3-box-3/src/main.cpp:20-26]()

## Runtime Architecture

### Main Processing Loop

The system operates through a continuous main loop that processes WebRTC events and manages system state:

| Component | Function | Interval |
|-----------|----------|----------|
| Main Loop | `pipecat_webrtc_loop()` | 15ms (`TICK_INTERVAL`) |
| Task Delay | `vTaskDelay()` | 15ms |

The main loop architecture ensures consistent timing for real-time audio processing and WebRTC communication.

### Component Interaction Model

The system uses a callback-based architecture for inter-component communication, particularly evident in the RTVI subsystem:

```mermaid
graph LR
    subgraph "RTVI Callback System"
        RTVI_CALLBACKS["rtvi_callbacks_t"]
        ON_BOT_START["on_bot_started_speaking()"]
        ON_BOT_STOP["on_bot_stopped_speaking()"]
        ON_BOT_TTS["on_bot_tts_text()"]
    end
    
    subgraph "WebRTC Communication"
        PEER_CONNECTION["PeerConnection"]
        WEBRTC_LOOP["pipecat_webrtc_loop()"]
        HTTP_REQUEST["pipecat_http_request()"]
    end
    
    subgraph "Audio Pipeline"
        AUDIO_CAPTURE["Audio Capture"]
        SEND_AUDIO["pipecat_send_audio()"]
        AUDIO_DECODE["pipecat_audio_decode()"]
        AUDIO_PLAYBACK["Audio Playback"]
    end
    
    RTVI_CALLBACKS --> ON_BOT_START
    RTVI_CALLBACKS --> ON_BOT_STOP
    RTVI_CALLBACKS --> ON_BOT_TTS
    
    PEER_CONNECTION --> RTVI_CALLBACKS
    WEBRTC_LOOP --> SEND_AUDIO
    WEBRTC_LOOP --> HTTP_REQUEST
    
    AUDIO_CAPTURE --> SEND_AUDIO
    AUDIO_DECODE --> AUDIO_PLAYBACK
```

**Sources:** [esp32-s3-box-3/src/main.h:24-34]()

## System Constants and Configuration

The system defines several key constants that control timing and buffer management:

| Constant | Value | Purpose |
|----------|-------|---------|
| `TICK_INTERVAL` | 15ms | Main loop execution interval |
| `MAX_HTTP_OUTPUT_BUFFER` | 4096 bytes | HTTP response buffer size |
| `HTTP_TIMEOUT_MS` | 10000ms | HTTP request timeout |
| `LOG_TAG` | "pipecat" | System logging identifier |

### Platform-Specific Build Paths

The system supports both ESP32-S3 hardware and Linux simulation builds:

```mermaid
graph TB
    subgraph "Build Configuration"
        BUILD_TYPE{"Build Type"}
        ESP32_BUILD["ESP32-S3 Build<br/>#ifndef LINUX_BUILD"]
        LINUX_BUILD["Linux Build<br/>#else"]
    end
    
    subgraph "ESP32-S3 Initialization"
        ESP32_MAIN["app_main()"]
        NVS_INIT["nvs_flash_init()"]
        FULL_INIT["Full System Initialization"]
    end
    
    subgraph "Linux Initialization"
        LINUX_MAIN["main()"]
        MINIMAL_INIT["Minimal Initialization"]
        WEBRTC_ONLY["WebRTC Only"]
    end
    
    BUILD_TYPE --> ESP32_BUILD
    BUILD_TYPE --> LINUX_BUILD
    
    ESP32_BUILD --> ESP32_MAIN
    ESP32_MAIN --> NVS_INIT
    NVS_INIT --> FULL_INIT
    
    LINUX_BUILD --> LINUX_MAIN
    LINUX_MAIN --> MINIMAL_INIT
    MINIMAL_INIT --> WEBRTC_ONLY
```

**Sources:** [esp32-s3-box-3/src/main.cpp:7-45](), [esp32-s3-box-3/src/main.h:3-6]()

## Data Flow Architecture

The system implements a bidirectional data flow for audio and control messages:

### Audio Data Flow

```mermaid
graph LR
    subgraph "Audio Input Path"
        MIC["Microphone"] --> CAPTURE["Audio Capture"]
        CAPTURE --> ENCODER["Audio Encoder"]
        ENCODER --> WEBRTC_SEND["WebRTC Send"]
    end
    
    subgraph "Audio Output Path"
        WEBRTC_RECV["WebRTC Receive"] --> DECODER["pipecat_audio_decode()"]
        DECODER --> SPEAKER["Speaker Output"]
    end
    
    subgraph "Control Message Path"
        RTVI_SEND["pipecat_rtvi_send_client_ready()"] --> PEER_OUT["Peer Connection Out"]
        PEER_IN["Peer Connection In"] --> RTVI_HANDLE["pipecat_rtvi_handle_message()"]
        RTVI_HANDLE --> CALLBACKS["RTVI Callbacks"]
    end
    
    WEBRTC_SEND --> PEER_OUT
    PEER_IN --> WEBRTC_RECV
```

**Sources:** [esp32-s3-box-3/src/main.h:12-17](), [esp32-s3-box-3/src/main.h:32-34]()

This architecture provides a robust foundation for real-time WebRTC communication while maintaining clear separation of concerns between different system components. The modular design allows for independent development and testing of each subsystem while ensuring proper integration through well-defined interfaces.

---

# Page: WebRTC Communication System

# WebRTC Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/http.cpp](esp32-s3-box-3/src/http.cpp)
- [esp32-s3-box-3/src/webrtc.cpp](esp32-s3-box-3/src/webrtc.cpp)

</details>



## Purpose and Scope

This document describes the WebRTC communication system that enables real-time audio streaming and data exchange between the ESP32-S3 device and remote peers. The system implements a complete WebRTC stack including peer connection management, HTTP-based signaling, Opus audio codec integration, and data channel communication for RTVI messaging.

For audio processing details, see [Audio Processing](#2.2). For RTVI-specific functionality, see [Real-Time Voice Interface (RTVI)](#2.5). For network connectivity, see [WiFi and Networking](#2.3).

## System Overview

The WebRTC communication system consists of several interconnected components that work together to establish and maintain real-time peer-to-peer connections:

### WebRTC Stack Architecture

```mermaid
graph TB
    subgraph "ESP32-S3 WebRTC Stack"
        APP["pipecat_init_webrtc()"]
        LOOP["pipecat_webrtc_loop()"]
        
        subgraph "Peer Connection Management"
            PC["peer_connection"]
            CONFIG["PeerConfiguration"]
            CALLBACKS["Connection Callbacks"]
        end
        
        subgraph "Signaling Layer"
            HTTP["pipecat_http_request()"]
            OFFER["SDP Offer Creation"]
            ANSWER["SDP Answer Processing"]
        end
        
        subgraph "Media Transport"
            AUDIO_SEND["pipecat_send_audio_task()"]
            AUDIO_RECV["onaudiotrack callback"]
            OPUS_ENC["Opus Encoder"]
            OPUS_DEC["Opus Decoder"]
        end
        
        subgraph "Data Channel"
            DC_CREATE["peer_connection_create_datachannel()"]
            DC_MSG["pipecat_ondatachannel_onmessage_task()"]
            RTVI["RTVI Message Handler"]
        end
    end
    
    subgraph "External Services"
        SIGNAL_SERVER["PIPECAT_SMALLWEBRTC_URL"]
        REMOTE_PEER["Remote WebRTC Peer"]
    end
    
    APP --> PC
    PC --> CONFIG
    PC --> CALLBACKS
    LOOP --> PC
    
    OFFER --> HTTP
    HTTP --> SIGNAL_SERVER
    SIGNAL_SERVER --> ANSWER
    ANSWER --> PC
    
    PC --> AUDIO_SEND
    PC --> AUDIO_RECV
    AUDIO_SEND --> OPUS_ENC
    AUDIO_RECV --> OPUS_DEC
    
    PC --> DC_CREATE
    DC_CREATE --> DC_MSG
    DC_MSG --> RTVI
    
    PC --> REMOTE_PEER
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:1-112](), [esp32-s3-box-3/src/http.cpp:1-146]()

## Peer Connection Management

### Initialization Process

The WebRTC system initialization occurs in the `pipecat_init_webrtc()` function, which configures the peer connection with specific parameters:

```mermaid
sequenceDiagram
    participant MAIN as "Main Application"
    participant WEBRTC as "pipecat_init_webrtc()"
    participant LIBPEER as "libpeer Library"
    participant HTTP as "HTTP Signaling"
    participant SERVER as "Signaling Server"
    
    MAIN->>WEBRTC: "Initialize WebRTC"
    WEBRTC->>WEBRTC: "Configure PeerConfiguration"
    WEBRTC->>LIBPEER: "peer_connection_create()"
    LIBPEER-->>WEBRTC: "peer_connection*"
    WEBRTC->>LIBPEER: "Register callbacks"
    WEBRTC->>LIBPEER: "peer_connection_create_offer()"
    LIBPEER->>HTTP: "pipecat_on_icecandidate_task()"
    HTTP->>SERVER: "POST SDP Offer"
    SERVER-->>HTTP: "SDP Answer"
    HTTP->>LIBPEER: "peer_connection_set_remote_description()"
    LIBPEER-->>WEBRTC: "Connection established"
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:75-107]()

### Peer Configuration

The `PeerConfiguration` structure defines the WebRTC peer connection parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ice_servers` | Empty array | No STUN/TURN servers configured |
| `audio_codec` | `CODEC_OPUS` | Uses Opus audio codec |
| `video_codec` | `CODEC_NONE` | Video disabled |
| `datachannel` | `DATA_CHANNEL_STRING` | Enables string data channels |
| `onaudiotrack` | Lambda function | Handles incoming audio data |

Sources: [esp32-s3-box-3/src/webrtc.cpp:76-89]()

### Connection State Management

The system monitors connection state through the `pipecat_onconnectionstatechange_task()` callback:

```mermaid
stateDiagram-v2
    [*] --> CONNECTING: "peer_connection_create()"
    CONNECTING --> CONNECTED: "ICE connection established"
    CONNECTING --> DISCONNECTED: "Connection failed"
    CONNECTED --> AudioTask: "Start pipecat_send_audio_task()"
    CONNECTED --> RTVIInit: "Initialize RTVI system"
    CONNECTED --> DISCONNECTED: "Connection lost"
    DISCONNECTED --> [*]: "esp_restart()"
    CLOSED --> [*]: "esp_restart()"
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:44-64]()

## HTTP-Based Signaling

### Signaling Protocol

The WebRTC signaling uses HTTP POST requests to exchange SDP offers and answers with a remote signaling server. The `pipecat_http_request()` function handles this exchange:

```mermaid
graph LR
    subgraph "ESP32-S3 Device"
        OFFER["SDP Offer Generation"]
        JSON_BUILD["JSON Request Creation"]
        HTTP_CLIENT["esp_http_client"]
        JSON_PARSE["JSON Response Parsing"]
        ANSWER["SDP Answer Processing"]
    end
    
    subgraph "Signaling Server"
        SERVER["PIPECAT_SMALLWEBRTC_URL"]
    end
    
    OFFER --> JSON_BUILD
    JSON_BUILD --> HTTP_CLIENT
    HTTP_CLIENT --> SERVER
    SERVER --> HTTP_CLIENT
    HTTP_CLIENT --> JSON_PARSE
    JSON_PARSE --> ANSWER
    
    JSON_BUILD -.-> |"{'sdp': offer, 'type': 'offer'}"| HTTP_CLIENT
    JSON_PARSE -.-> |"{'sdp': answer}"| ANSWER
```

Sources: [esp32-s3-box-3/src/http.cpp:73-145]()

### HTTP Request Structure

The signaling request follows this JSON structure:

```json
{
  "sdp": "<SDP_OFFER_STRING>",
  "type": "offer"
}
```

The response contains the SDP answer:

```json
{
  "sdp": "<SDP_ANSWER_STRING>"
}
```

Sources: [esp32-s3-box-3/src/http.cpp:84-138]()

## Audio Streaming

### Audio Transmission

Audio data is transmitted through a dedicated task `pipecat_send_audio_task()` that runs continuously when the connection is established:

```mermaid
graph TB
    subgraph "Audio Transmission Task"
        TASK_START["pipecat_send_audio_task()"]
        INIT_ENCODER["pipecat_init_audio_encoder()"]
        AUDIO_LOOP["Continuous Audio Loop"]
        SEND_AUDIO["pipecat_send_audio()"]
        DELAY["vTaskDelay(TICK_INTERVAL)"]
    end
    
    subgraph "Task Management"
        STACK_ALLOC["heap_caps_malloc(SPIRAM)"]
        TASK_CREATE["xTaskCreateStaticPinnedToCore()"]
        CORE_0["Core 0 Assignment"]
    end
    
    TASK_START --> INIT_ENCODER
    INIT_ENCODER --> AUDIO_LOOP
    AUDIO_LOOP --> SEND_AUDIO
    SEND_AUDIO --> DELAY
    DELAY --> AUDIO_LOOP
    
    STACK_ALLOC --> TASK_CREATE
    TASK_CREATE --> CORE_0
    CORE_0 --> TASK_START
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:16-23](), [esp32-s3-box-3/src/webrtc.cpp:56-60]()

### Audio Reception

Incoming audio data is handled through the `onaudiotrack` callback configured in the `PeerConfiguration`:

```mermaid
graph LR
    PEER["Remote Peer"] --> LIBPEER["libpeer Library"]
    LIBPEER --> CALLBACK["onaudiotrack callback"]
    CALLBACK --> DECODE["pipecat_audio_decode()"]
    DECODE --> SPEAKER["Audio Output"]
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:81-85]()

## Data Channel Communication

### Data Channel Creation

The system creates a data channel named "rtvi-ai" for RTVI message exchange:

```mermaid
graph TB
    subgraph "Data Channel Setup"
        ONOPEN["pipecat_ondatachannel_onopen_task()"]
        CREATE["peer_connection_create_datachannel()"]
        PARAMS["DATA_CHANNEL_RELIABLE, 'rtvi-ai'"]
    end
    
    subgraph "Message Handling"
        ONMESSAGE["pipecat_ondatachannel_onmessage_task()"]
        RTVI_HANDLER["pipecat_rtvi_handle_message()"]
    end
    
    ONOPEN --> CREATE
    CREATE --> PARAMS
    ONMESSAGE --> RTVI_HANDLER
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:34-42](), [esp32-s3-box-3/src/webrtc.cpp:26-32]()

### Message Processing

Data channel messages are processed through the registered callback system:

| Callback Function | Purpose |
|-------------------|---------|
| `pipecat_ondatachannel_onmessage_task()` | Handles incoming messages |
| `pipecat_ondatachannel_onopen_task()` | Creates data channel on connection |

Sources: [esp32-s3-box-3/src/webrtc.cpp:102-104]()

## Task and Memory Management

### Task Configuration

The audio transmission task is configured with specific memory and core assignment:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Stack Size | 30,000 bytes | Large stack for audio processing |
| Memory Type | SPIRAM | External PSRAM allocation |
| Core Assignment | Core 0 | Dedicated core for audio |
| Priority | 7 | High priority task |

Sources: [esp32-s3-box-3/src/webrtc.cpp:56-60]()

### Main Processing Loop

The `pipecat_webrtc_loop()` function provides the main processing loop that must be called continuously:

```mermaid
graph LR
    MAIN_LOOP["Main Application Loop"] --> WEBRTC_LOOP["pipecat_webrtc_loop()"]
    WEBRTC_LOOP --> PEER_LOOP["peer_connection_loop()"]
    PEER_LOOP --> MAIN_LOOP
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:109-111]()

## Error Handling and Recovery

### Connection Failure Recovery

The system implements automatic restart on connection failures:

```mermaid
graph TB
    CONNECTION_STATE["Connection State Monitor"]
    DISCONNECTED["PEER_CONNECTION_DISCONNECTED"]
    CLOSED["PEER_CONNECTION_CLOSED"]
    RESTART["esp_restart()"]
    
    CONNECTION_STATE --> DISCONNECTED
    CONNECTION_STATE --> CLOSED
    DISCONNECTED --> RESTART
    CLOSED --> RESTART
```

Sources: [esp32-s3-box-3/src/webrtc.cpp:49-53]()

### HTTP Error Handling

HTTP signaling errors trigger system restart to ensure connection recovery:

```mermaid
graph LR
    HTTP_REQUEST["HTTP Request"] --> STATUS_CHECK["Status Code Check"]
    STATUS_CHECK --> SUCCESS["200 OK"]
    STATUS_CHECK --> ERROR["Non-200 Status"]
    ERROR --> RESTART["esp_restart()"]
    SUCCESS --> CONTINUE["Continue Processing"]
```

Sources: [esp32-s3-box-3/src/http.cpp:111-119]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)
- [esp32-s3-box-3/src/media.cpp](esp32-s3-box-3/src/media.cpp)

</details>



This document covers the audio processing system in the Pipecat ESP32 Client SDK, including audio capture, encoding, decoding, and playback functionality. The system uses the Opus codec for real-time audio compression and integrates with the ESP32-S3-Box-3's hardware audio capabilities.

For information about the WebRTC communication layer that uses this audio system, see [WebRTC Communication System](#2.1). For display and user interface components, see [Display and User Interface](#2.4).

## Overview

The audio processing system handles real-time audio streaming for WebRTC communication. It consists of three main components:

- **Audio Capture**: Microphone input processing through ESP32-S3-Box-3 BSP
- **Audio Encoding**: PCM to Opus compression for transmission
- **Audio Decoding**: Opus decompression and speaker output

The system is designed for low-latency voice communication with echo cancellation to prevent feedback loops.

## Audio Processing Pipeline

```mermaid
graph LR
    subgraph "Audio Input"
        MIC["Microphone Hardware"]
        CODEC_IN["mic_codec_dev"]
        CAPTURE["pipecat_init_audio_capture()"]
    end
    
    subgraph "Encoding Pipeline"
        READ_BUF["read_buffer"]
        ENCODER["opus_encoder"]
        ENC_OUT["encoder_output_buffer"]
        SEND["pipecat_send_audio()"]
    end
    
    subgraph "Decoding Pipeline"
        RCV_DATA["Received Audio Data"]
        DECODER["opus_decoder"]
        DEC_BUF["decoder_buffer"]
        DECODE["pipecat_audio_decode()"]
    end
    
    subgraph "Audio Output"
        CODEC_OUT["spk_codec_dev"]
        SPEAKER["Speaker Hardware"]
        PLAYBACK["Audio Playback"]
    end
    
    subgraph "Echo Cancellation"
        PLAYING["is_playing"]
        MUTE["Audio Muting"]
    end
    
    MIC --> CODEC_IN
    CODEC_IN --> CAPTURE
    CAPTURE --> READ_BUF
    READ_BUF --> ENCODER
    ENCODER --> ENC_OUT
    ENC_OUT --> SEND
    
    RCV_DATA --> DECODER
    DECODER --> DEC_BUF
    DEC_BUF --> DECODE
    DECODE --> CODEC_OUT
    CODEC_OUT --> SPEAKER
    SPEAKER --> PLAYBACK
    
    PLAYBACK --> PLAYING
    PLAYING --> MUTE
    MUTE --> READ_BUF
```

Sources: [esp32-s3-box-3/src/media.cpp:1-122](), [esp32-s3-box-3/src/main.h:12-16]()

## Audio Capture System

The audio capture system initializes the ESP32-S3-Box-3's microphone hardware and configures audio parameters for real-time processing.

### Hardware Initialization

The `pipecat_init_audio_capture()` function configures both microphone and speaker codecs:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Sample Rate | 16000 Hz | Optimized for voice communication |
| Bits per Sample | 16 | Standard PCM format |
| Channels | 1 (Mono) | Reduces bandwidth requirements |
| Microphone Gain | 42.0 | Input amplification |
| Speaker Volume | 255 | Maximum output level |

The system uses `esp_codec_dev_handle_t` handles for both `mic_codec_dev` and `spk_codec_dev` to abstract hardware access.

### Audio Capture Flow

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant BSP as "ESP-BSP"
    participant HW as "Audio Hardware"
    
    APP->>BSP: "bsp_audio_codec_microphone_init()"
    BSP-->>APP: "mic_codec_dev handle"
    
    APP->>BSP: "esp_codec_dev_set_in_gain(42.0)"
    APP->>BSP: "esp_codec_dev_open()"
    BSP->>HW: "Configure hardware"
    
    loop "Audio Streaming"
        APP->>BSP: "esp_codec_dev_read()"
        BSP->>HW: "Read PCM data"
        HW-->>BSP: "PCM samples"
        BSP-->>APP: "read_buffer"
        
        alt "Echo cancellation active"
            APP->>APP: "memset(read_buffer, 0)"
        end
        
        APP->>APP: "opus_encode()"
        APP->>APP: "peer_connection_send_audio()"
    end
```

Sources: [esp32-s3-box-3/src/media.cpp:32-46](), [esp32-s3-box-3/src/media.cpp:105-121]()

## Audio Encoding

The Opus encoder converts captured PCM audio into compressed packets for WebRTC transmission.

### Encoder Configuration

The `pipecat_init_audio_encoder()` function configures the Opus encoder with voice-optimized settings:

| Setting | Value | Configuration Call |
|---------|-------|-------------------|
| Application Type | `OPUS_APPLICATION_VOIP` | `opus_encoder_create()` |
| Bitrate | 30000 bps | `OPUS_SET_BITRATE()` |
| Complexity | 0 | `OPUS_SET_COMPLEXITY()` |
| Signal Type | `OPUS_SIGNAL_VOICE` | `OPUS_SET_SIGNAL()` |

### Buffer Management

The encoding system uses dedicated buffers for audio processing:

- `read_buffer`: PCM input buffer (640 bytes)
- `encoder_output_buffer`: Opus output buffer (1276 bytes)
- `PCM_BUFFER_SIZE`: 640 bytes for 16-bit mono samples
- `OPUS_BUFFER_SIZE`: 1276 bytes (Opus recommended size)

Sources: [esp32-s3-box-3/src/media.cpp:81-103](), [esp32-s3-box-3/src/media.cpp:12-16]()

## Audio Decoding and Playback

The decoding system processes incoming Opus packets and outputs them to the speaker.

### Decoder Initialization

```mermaid
graph TD
    INIT["pipecat_init_audio_decoder()"]
    CREATE["opus_decoder_create()"]
    ALLOC["malloc(decoder_buffer)"]
    ERROR["Check decoder_error"]
    
    INIT --> CREATE
    CREATE --> ERROR
    ERROR --> ALLOC
    
    subgraph "Configuration"
        RATE["Sample Rate: 16000 Hz"]
        CHAN["Channels: 1"]
        BUF["Buffer Size: 640 bytes"]
    end
    
    CREATE --> RATE
    CREATE --> CHAN
    ALLOC --> BUF
```

### Decoding Process

The `pipecat_audio_decode()` function handles the complete decode-to-playback pipeline:

1. **Opus Decoding**: `opus_decode()` converts compressed data to PCM
2. **Playback Detection**: `set_is_playing()` analyzes output for echo cancellation
3. **Hardware Output**: `esp_codec_dev_write()` sends audio to speaker

### Echo Cancellation

The system implements echo cancellation using the `is_playing` atomic flag:

```mermaid
flowchart TD
    DECODE["pipecat_audio_decode()"]
    ANALYZE["set_is_playing()"]
    CHECK["Check PCM samples"]
    SET_FLAG["is_playing = true"]
    CAPTURE["pipecat_send_audio()"]
    MUTE["memset(read_buffer, 0)"]
    
    DECODE --> ANALYZE
    ANALYZE --> CHECK
    CHECK --> SET_FLAG
    SET_FLAG --> CAPTURE
    CAPTURE --> MUTE
    
    subgraph "Sample Analysis"
        SAMPLE["PCM sample != -1, 0, 1"]
        ACTIVE["Audio activity detected"]
    end
    
    CHECK --> SAMPLE
    SAMPLE --> ACTIVE
    ACTIVE --> SET_FLAG
```

Sources: [esp32-s3-box-3/src/media.cpp:51-75](), [esp32-s3-box-3/src/media.cpp:18-27](), [esp32-s3-box-3/src/media.cpp:112-114]()

## Integration with WebRTC

The audio system integrates with the WebRTC peer connection through the `pipecat_send_audio()` function, which calls `peer_connection_send_audio()` to transmit encoded audio packets.

### Data Flow Integration

| Function | Purpose | WebRTC Integration |
|----------|---------|-------------------|
| `pipecat_send_audio()` | Capture and encode audio | Calls `peer_connection_send_audio()` |
| `pipecat_audio_decode()` | Decode and play audio | Called by WebRTC receive handler |
| `pipecat_init_audio_*()` | Initialize audio components | Called during WebRTC setup |

The audio system operates in the main WebRTC processing loop, providing continuous audio streaming for real-time communication.

Sources: [esp32-s3-box-3/src/media.cpp:105-121](), [esp32-s3-box-3/src/media.cpp:62-75](), [esp32-s3-box-3/src/main.h:12-16]()

---

# Page: WiFi and Networking

# WiFi and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)
- [esp32-s3-box-3/src/wifi.cpp](esp32-s3-box-3/src/wifi.cpp)

</details>



This document covers the WiFi connectivity system and networking components of the Pipecat ESP32 Client SDK. The networking layer provides essential connectivity for WebRTC communication, HTTP signaling, and real-time media streaming. For information about the WebRTC communication protocols built on top of this networking foundation, see [WebRTC Communication System](#2.1).

## System Overview

The WiFi and networking system provides the fundamental connectivity layer that enables all network-based communication in the Pipecat ESP32 Client SDK. The system initializes the ESP32-S3's WiFi capabilities, manages connection state, handles network events, and provides a stable IP connection required for WebRTC peer connections.

### WiFi System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        MAIN["app_main()"]
        WEBRTC["pipecat_webrtc_loop()"]
        HTTP["pipecat_http_request()"]
    end
    
    subgraph "Pipecat WiFi System"
        INIT["pipecat_init_wifi()"]
        EVENT_HANDLER["pipecat_event_handler()"]
        CONN_STATE["g_wifi_connected"]
    end
    
    subgraph "ESP-IDF WiFi Stack"
        ESP_WIFI["esp_wifi_*"]
        ESP_NETIF["esp_netif_*"]
        ESP_EVENT["esp_event_*"]
    end
    
    subgraph "Hardware Layer"
        WIFI_HW["ESP32-S3 WiFi Hardware"]
        NETWORK["WiFi Network"]
    end
    
    subgraph "Configuration"
        WIFI_SSID["WIFI_SSID"]
        WIFI_PASSWORD["WIFI_PASSWORD"]
        WIFI_CONFIG["wifi_config_t"]
    end
    
    MAIN --> INIT
    INIT --> ESP_WIFI
    INIT --> ESP_NETIF
    INIT --> ESP_EVENT
    
    ESP_EVENT --> EVENT_HANDLER
    EVENT_HANDLER --> CONN_STATE
    
    WIFI_SSID --> WIFI_CONFIG
    WIFI_PASSWORD --> WIFI_CONFIG
    WIFI_CONFIG --> ESP_WIFI
    
    ESP_WIFI --> WIFI_HW
    WIFI_HW --> NETWORK
    
    WEBRTC --> CONN_STATE
    HTTP --> CONN_STATE
    
    style INIT fill:#f9f9f9
    style EVENT_HANDLER fill:#f9f9f9
    style CONN_STATE fill:#f9f9f9
```

Sources: [esp32-s3-box-3/src/main.h:9](), [esp32-s3-box-3/src/wifi.cpp:30-61]()

## WiFi Initialization Process

The WiFi system initialization is handled by the `pipecat_init_wifi()` function, which sets up the complete WiFi stack and establishes network connectivity before the main application loop begins.

### Initialization Flow

```mermaid
sequenceDiagram
    participant APP as "Application Main"
    participant WIFI as "pipecat_init_wifi()"
    participant ESP_EVENT as "ESP Event System"
    participant ESP_WIFI as "ESP WiFi Stack"
    participant ESP_NETIF as "ESP Network Interface"
    participant HW as "WiFi Hardware"
    
    APP->>WIFI: "Initialize WiFi System"
    
    WIFI->>ESP_EVENT: "esp_event_handler_register(WIFI_EVENT)"
    WIFI->>ESP_EVENT: "esp_event_handler_register(IP_EVENT)"
    
    WIFI->>ESP_NETIF: "esp_netif_init()"
    WIFI->>ESP_NETIF: "esp_netif_create_default_wifi_sta()"
    
    WIFI->>ESP_WIFI: "esp_wifi_init(cfg)"
    WIFI->>ESP_WIFI: "esp_wifi_set_mode(WIFI_MODE_STA)"
    WIFI->>ESP_WIFI: "esp_wifi_start()"
    
    WIFI->>ESP_WIFI: "esp_wifi_set_config(wifi_config)"
    WIFI->>ESP_WIFI: "esp_wifi_connect()"
    
    ESP_WIFI->>HW: "Initiate Connection"
    
    loop "Until Connected"
        WIFI->>WIFI: "vTaskDelay(200ms)"
        Note over WIFI: "Block until g_wifi_connected == true"
    end
    
    WIFI-->>APP: "WiFi Ready"
```

Sources: [esp32-s3-box-3/src/wifi.cpp:30-61]()

### Key Initialization Steps

The initialization process follows these critical steps:

| Step | Function Call | Purpose |
|------|---------------|---------|
| 1 | `esp_event_handler_register()` | Register WiFi and IP event handlers |
| 2 | `esp_netif_init()` | Initialize network interface layer |
| 3 | `esp_netif_create_default_wifi_sta()` | Create default station network interface |
| 4 | `esp_wifi_init()` | Initialize WiFi stack with default configuration |
| 5 | `esp_wifi_set_mode(WIFI_MODE_STA)` | Set WiFi mode to station |
| 6 | `esp_wifi_start()` | Start WiFi stack |
| 7 | `esp_wifi_set_config()` | Configure SSID and password |
| 8 | `esp_wifi_connect()` | Initiate connection |

Sources: [esp32-s3-box-3/src/wifi.cpp:31-55]()

## Connection Management

The system implements a robust connection management system that handles both successful connections and connection failures with automatic retry logic.

### Connection State Management

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Connecting: "esp_wifi_connect()"
    
    Connecting --> Connected: "IP_EVENT_STA_GOT_IP"
    Connecting --> Disconnected: "WIFI_EVENT_STA_DISCONNECTED"
    
    Connected --> Disconnected: "Connection Lost"
    
    Disconnected --> Connecting: "Retry (s_retry_num < 5)"
    Disconnected --> Failed: "Max Retries Exceeded"
    
    Connected --> [*]: "System Shutdown"
    Failed --> [*]: "Connection Failed"
    
    note right of Connected
        g_wifi_connected = true
        IP address obtained
    end note
    
    note right of Disconnected
        s_retry_num incremented
        Automatic reconnection
    end note
```

Sources: [esp32-s3-box-3/src/wifi.cpp:13-28]()

## Event Handling System

The WiFi system uses ESP-IDF's event system to handle connection state changes and network events. The `pipecat_event_handler()` function processes these events and manages connection state.

### Event Handler Implementation

The event handler processes two critical event types:

- **WIFI_EVENT_STA_DISCONNECTED**: Triggered when WiFi connection is lost
- **IP_EVENT_STA_GOT_IP**: Triggered when IP address is successfully obtained

```mermaid
graph TB
    subgraph "Event Sources"
        WIFI_EVENT["WIFI_EVENT_STA_DISCONNECTED"]
        IP_EVENT["IP_EVENT_STA_GOT_IP"]
    end
    
    subgraph "Event Handler"
        HANDLER["pipecat_event_handler()"]
        RETRY_LOGIC["s_retry_num < 5"]
        RECONNECT["esp_wifi_connect()"]
        SET_FLAG["g_wifi_connected = true"]
    end
    
    subgraph "State Variables"
        RETRY_COUNT["s_retry_num"]
        CONNECTED_FLAG["g_wifi_connected"]
    end
    
    WIFI_EVENT --> HANDLER
    IP_EVENT --> HANDLER
    
    HANDLER --> RETRY_LOGIC
    RETRY_LOGIC --> RECONNECT
    RETRY_LOGIC --> RETRY_COUNT
    
    HANDLER --> SET_FLAG
    SET_FLAG --> CONNECTED_FLAG
    
    RECONNECT --> WIFI_EVENT
    
    style HANDLER fill:#f9f9f9
    style RETRY_LOGIC fill:#f9f9f9
    style SET_FLAG fill:#f9f9f9
```

Sources: [esp32-s3-box-3/src/wifi.cpp:13-28]()

## Error Handling and Retry Logic

The system implements automatic retry logic for connection failures, attempting to reconnect up to 5 times before considering the connection failed.

### Retry Mechanism

| Variable | Purpose | Scope |
|----------|---------|-------|
| `s_retry_num` | Tracks current retry attempt | Static within event handler |
| `g_wifi_connected` | Global connection state flag | Global, accessed by main loop |

The retry logic operates as follows:

1. On `WIFI_EVENT_STA_DISCONNECTED`, check if `s_retry_num < 5`
2. If retries available, call `esp_wifi_connect()` and increment counter
3. If max retries exceeded, log failure and stop retrying
4. On successful connection (`IP_EVENT_STA_GOT_IP`), set `g_wifi_connected = true`

Sources: [esp32-s3-box-3/src/wifi.cpp:16-22]()

## Network Interface Configuration

The system creates a default station network interface using ESP-IDF's network interface layer, which handles IP address assignment and network protocol stack integration.

### Network Interface Setup

The network interface configuration includes:

- **Station Mode**: `WIFI_MODE_STA` for client connections
- **Default Configuration**: `WIFI_INIT_CONFIG_DEFAULT()` provides standard settings
- **Network Interface**: `esp_netif_create_default_wifi_sta()` creates station interface
- **IP Configuration**: Automatic IP assignment via DHCP

### WiFi Configuration Structure

The system configures WiFi credentials using the `wifi_config_t` structure:

```c
wifi_config_t wifi_config;
memset(&wifi_config, 0, sizeof(wifi_config));
strncpy((char *)wifi_config.sta.ssid, (char *)WIFI_SSID, sizeof(wifi_config.sta.ssid));
strncpy((char *)wifi_config.sta.password, (char *)WIFI_PASSWORD, sizeof(wifi_config.sta.password));
```

The credentials are provided via compile-time definitions `WIFI_SSID` and `WIFI_PASSWORD`.

Sources: [esp32-s3-box-3/src/wifi.cpp:36-55]()

## Integration with System Architecture

The WiFi system integrates with the broader application architecture by providing a blocking initialization that ensures network connectivity before other network-dependent systems start.

### System Integration Points

- **Initialization**: Called early in `app_main()` before WebRTC initialization
- **Connection State**: `g_wifi_connected` flag used by other systems to verify connectivity
- **Blocking Behavior**: `pipecat_init_wifi()` blocks until IP address is obtained
- **Event-Driven**: Uses ESP-IDF event system for asynchronous state management

The system ensures that network connectivity is established and stable before allowing WebRTC communication and HTTP signaling to begin operation.

Sources: [esp32-s3-box-3/src/main.h:9](), [esp32-s3-box-3/src/wifi.cpp:57-61]()

---

# Page: Display and User Interface

# Display and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)
- [esp32-s3-box-3/src/screen.cpp](esp32-s3-box-3/src/screen.cpp)

</details>



This document covers the display and user interface system for the Pipecat ESP32 Client SDK. The system provides a visual logging interface using LVGL (Light and Versatile Graphics Library) on the ESP32-S3-Box-3's LCD display. The interface serves as the primary user feedback mechanism, displaying system status, WebRTC connection state, and real-time communication events.

For information about the broader system architecture, see [System Architecture](#2). For details about the RTVI bot interaction messages that appear in the UI, see [Real-Time Voice Interface (RTVI)](#2.5).

## System Architecture

The display system consists of several key components that work together to provide a scrollable logging interface. The system is built on top of the ESP-BSP (Board Support Package) and LVGL graphics library.

### Display System Components

```mermaid
graph TB
    subgraph "ESP32-S3-Box-3 Hardware"
        LCD["ILI9341 LCD Display<br/>320x240 pixels"]
        TOUCH["Touch Controller<br/>GT1151"]
        BACKLIGHT["Display Backlight<br/>PWM Control"]
    end
    
    subgraph "ESP-BSP Layer"
        BSP_DISPLAY["bsp_display_start()<br/>Hardware Initialization"]
        BSP_BACKLIGHT["bsp_display_backlight_on()<br/>Backlight Control"]
        BSP_LOCK["bsp_display_lock()<br/>Thread Safety"]
    end
    
    subgraph "LVGL Graphics Layer"
        LV_SCREEN["lv_scr_act()<br/>Active Screen"]
        LV_CONTAINER["lv_obj_create()<br/>Scrollable Container"]
        LV_LABELS["lv_label_create()<br/>Text Labels"]
        LV_STYLES["lv_style_t<br/>Color Styles"]
    end
    
    subgraph "Pipecat Display API"
        INIT_SCREEN["pipecat_init_screen()<br/>System Initialization"]
        SYSTEM_LOG["pipecat_screen_system_log()<br/>System Messages"]
        NEW_LOG["pipecat_screen_new_log()<br/>New Log Entry"]
        SCREEN_LOG["pipecat_screen_log()<br/>Append Text"]
    end
    
    subgraph "Screen Task"
        SCREEN_TASK["screen_task()<br/>LVGL Timer Handler"]
        TIMER_HANDLER["lv_timer_handler()<br/>50ms Tick"]
    end
    
    LCD --> BSP_DISPLAY
    TOUCH --> BSP_DISPLAY
    BACKLIGHT --> BSP_BACKLIGHT
    
    BSP_DISPLAY --> LV_SCREEN
    BSP_BACKLIGHT --> INIT_SCREEN
    BSP_LOCK --> INIT_SCREEN
    
    LV_SCREEN --> LV_CONTAINER
    LV_CONTAINER --> LV_LABELS
    LV_STYLES --> LV_LABELS
    
    INIT_SCREEN --> SCREEN_TASK
    SYSTEM_LOG --> LV_LABELS
    NEW_LOG --> LV_LABELS
    SCREEN_LOG --> LV_LABELS
    
    SCREEN_TASK --> TIMER_HANDLER
    TIMER_HANDLER --> LV_LABELS
```

Sources: [esp32-s3-box-3/src/screen.cpp:1-137](), [esp32-s3-box-3/src/main.h:36-41]()

## LVGL Integration

The display system uses LVGL v9.3.0 for graphics rendering and UI management. The integration provides a foundation for creating responsive user interfaces on the ESP32-S3-Box-3 hardware.

### LVGL Object Hierarchy

```mermaid
graph TB
    subgraph "LVGL Object Tree"
        ACTIVE_SCREEN["lv_scr_act()<br/>Active Screen Object"]
        LOG_CONTAINER["log_container<br/>lv_obj_t* (Scrollable)"]
        LOG_LABELS["log_labels[MAX_LOG_LINES]<br/>lv_obj_t* Array"]
        CURRENT_LABEL["log_label<br/>lv_obj_t* (Current)"]
    end
    
    subgraph "Layout Configuration"
        FLEX_LAYOUT["LV_LAYOUT_FLEX<br/>Container Layout"]
        FLEX_FLOW["LV_FLEX_FLOW_COLUMN<br/>Vertical Stacking"]
        SCROLL_DIR["LV_DIR_VER<br/>Vertical Scrolling"]
        LONG_MODE["LV_LABEL_LONG_WRAP<br/>Text Wrapping"]
    end
    
    subgraph "Style System"
        STYLE_BLUE["STYLE_BLUE<br/>0x3333FF (Bot Messages)"]
        STYLE_GREEN["STYLE_GREEN<br/>0x33FF33 (Success States)"]
        STYLE_DEFAULT["STYLE_DEFAULT<br/>0x333333 (System Messages)"]
    end
    
    ACTIVE_SCREEN --> LOG_CONTAINER
    LOG_CONTAINER --> LOG_LABELS
    LOG_LABELS --> CURRENT_LABEL
    
    LOG_CONTAINER --> FLEX_LAYOUT
    FLEX_LAYOUT --> FLEX_FLOW
    LOG_CONTAINER --> SCROLL_DIR
    LOG_LABELS --> LONG_MODE
    
    LOG_LABELS --> STYLE_BLUE
    LOG_LABELS --> STYLE_GREEN
    LOG_LABELS --> STYLE_DEFAULT
```

Sources: [esp32-s3-box-3/src/screen.cpp:10-18](), [esp32-s3-box-3/src/screen.cpp:31-54](), [esp32-s3-box-3/src/screen.cpp:20-29]()

## Logging Interface

The primary user interface consists of a scrollable logging system that displays real-time information about the WebRTC connection, bot interactions, and system events. The logging system supports multiple message types with different visual styling.

### Log Management System

| Function | Purpose | Style Applied |
|----------|---------|---------------|
| `pipecat_screen_system_log()` | System status messages | Default (gray) |
| `pipecat_screen_new_log()` | New conversation entries | Blue |
| `pipecat_screen_log()` | Append text to current log | Current style |

### Log Line Management

The system maintains a circular buffer of log lines with automatic cleanup:

```mermaid
graph LR
    subgraph "Log Buffer Management"
        MAX_LINES["MAX_LOG_LINES = 10<br/>Maximum Display Lines"]
        LOG_COUNT["log_line_count<br/>Current Line Count"]
        LOG_ARRAY["log_labels[MAX_LOG_LINES]<br/>Label Array"]
    end
    
    subgraph "Line Creation Process"
        CHECK_LIMIT["Check log_line_count >= MAX_LOG_LINES"]
        DELETE_OLDEST["lv_obj_del(log_labels[0])<br/>Remove First Label"]
        SHIFT_ARRAY["Shift Array Elements<br/>Move [1..9] to [0..8]"]
        CREATE_NEW["create_label()<br/>Add New Label"]
        INCREMENT["log_line_count++"]
    end
    
    subgraph "Text Append Process"
        GET_CURRENT["lv_label_get_text(log_label)<br/>Get Current Text"]
        MALLOC_BUFFER["malloc(current_len + new_len + 1)<br/>Allocate Memory"]
        COMBINE_TEXT["strcpy() + strcat()<br/>Combine Strings"]
        SET_TEXT["lv_label_set_text(log_label)<br/>Update Display"]
        AUTO_SCROLL["lv_obj_scroll_to_view_recursive()<br/>Scroll to View"]
        FREE_BUFFER["free(combined)<br/>Clean Up Memory"]
    end
    
    MAX_LINES --> CHECK_LIMIT
    CHECK_LIMIT --> DELETE_OLDEST
    DELETE_OLDEST --> SHIFT_ARRAY
    SHIFT_ARRAY --> CREATE_NEW
    CREATE_NEW --> INCREMENT
    
    GET_CURRENT --> MALLOC_BUFFER
    MALLOC_BUFFER --> COMBINE_TEXT
    COMBINE_TEXT --> SET_TEXT
    SET_TEXT --> AUTO_SCROLL
    AUTO_SCROLL --> FREE_BUFFER
```

Sources: [esp32-s3-box-3/src/screen.cpp:7-14](), [esp32-s3-box-3/src/screen.cpp:56-70](), [esp32-s3-box-3/src/screen.cpp:114-136]()

## Display Management

The display system uses a dedicated FreeRTOS task for handling LVGL timer events and screen updates. This ensures smooth UI responsiveness while the main application handles WebRTC communication.

### Task Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Task Name | `"Screen Task"` | Identifier for debugging |
| Stack Size | `8192` bytes | Memory allocation for task |
| Priority | `1` | Low priority (UI updates) |
| Core Affinity | `1` | Pin to Core 1 |
| Tick Interval | `50` ms | Update frequency |

### Screen Initialization Sequence

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant BSP as "ESP-BSP"
    participant LVGL as "LVGL Library"
    participant TASK as "Screen Task"
    
    APP->>BSP: "bsp_display_start()"
    BSP-->>APP: "Display hardware initialized"
    
    APP->>BSP: "bsp_display_backlight_on()"
    BSP-->>APP: "Backlight enabled"
    
    APP->>BSP: "bsp_display_lock(0)"
    BSP-->>APP: "Display mutex acquired"
    
    APP->>LVGL: "lv_scr_act()"
    LVGL-->>APP: "Active screen object"
    
    APP->>APP: "init_styles()"
    Note over APP: "Initialize color styles"
    
    APP->>LVGL: "create_scrollable_log(screen)"
    LVGL-->>APP: "Log container created"
    
    APP->>TASK: "xTaskCreatePinnedToCore()"
    TASK-->>APP: "Screen task started"
    
    loop "Every 50ms"
        TASK->>LVGL: "lv_timer_handler()"
        LVGL-->>TASK: "Screen updated"
        TASK->>TASK: "vTaskDelay(50ms)"
    end
```

Sources: [esp32-s3-box-3/src/screen.cpp:79-95](), [esp32-s3-box-3/src/screen.cpp:72-77]()

## Styling System

The display system implements a color-coded styling system to differentiate between different types of log messages. This provides visual cues about the nature of the information being displayed.

### Style Definitions

```mermaid
graph TB
    subgraph "Style Initialization"
        INIT_STYLES["init_styles()<br/>Initialize All Styles"]
        STYLE_INIT["lv_style_init()<br/>Create Style Objects"]
        SET_COLORS["lv_style_set_text_color()<br/>Apply Color Values"]
    end
    
    subgraph "Color Palette"
        BLUE_STYLE["STYLE_BLUE<br/>0x3333FF<br/>Bot Messages"]
        GREEN_STYLE["STYLE_GREEN<br/>0x33FF33<br/>Success States"]
        DEFAULT_STYLE["STYLE_DEFAULT<br/>0x333333<br/>System Messages"]
    end
    
    subgraph "Style Application"
        CREATE_LABEL["create_label()<br/>Create New Label"]
        ADD_STYLE["lv_obj_add_style()<br/>Apply Style to Label"]
        SET_WIDTH["lv_obj_set_width(LV_PCT(100))<br/>Full Width"]
        SET_WRAP["lv_label_set_long_mode(LV_LABEL_LONG_WRAP)<br/>Text Wrapping"]
    end
    
    INIT_STYLES --> STYLE_INIT
    STYLE_INIT --> SET_COLORS
    SET_COLORS --> BLUE_STYLE
    SET_COLORS --> GREEN_STYLE
    SET_COLORS --> DEFAULT_STYLE
    
    BLUE_STYLE --> CREATE_LABEL
    GREEN_STYLE --> CREATE_LABEL
    DEFAULT_STYLE --> CREATE_LABEL
    
    CREATE_LABEL --> ADD_STYLE
    ADD_STYLE --> SET_WIDTH
    SET_WIDTH --> SET_WRAP
```

Sources: [esp32-s3-box-3/src/screen.cpp:16-29](), [esp32-s3-box-3/src/screen.cpp:47-54]()

## Public API Interface

The display system exposes four main functions through the public API defined in `main.h`. These functions provide the necessary interface for other system components to interact with the display.

### Function Signatures

| Function | Parameters | Return | Purpose |
|----------|------------|--------|---------|
| `pipecat_init_screen()` | `void` | `void` | Initialize display system |
| `pipecat_screen_system_log()` | `const char *text` | `void` | Log system messages |
| `pipecat_screen_new_log()` | `void` | `void` | Start new log entry |
| `pipecat_screen_log()` | `const char *text` | `void` | Append to current log |

### API Usage Patterns

```mermaid
graph TB
    subgraph "System Components"
        MAIN_APP["Main Application<br/>app_main()"]
        WEBRTC_SYS["WebRTC System<br/>pipecat_webrtc_*"]
        RTVI_SYS["RTVI System<br/>pipecat_rtvi_*"]
        WIFI_SYS["WiFi System<br/>pipecat_wifi_*"]
    end
    
    subgraph "Display API Calls"
        INIT_CALL["pipecat_init_screen()<br/>System Startup"]
        SYSTEM_CALL["pipecat_screen_system_log()<br/>Status Messages"]
        NEW_CALL["pipecat_screen_new_log()<br/>Conversation Start"]
        LOG_CALL["pipecat_screen_log()<br/>Message Text"]
    end
    
    subgraph "Message Types"
        STARTUP_MSG["Startup Messages<br/>WiFi Connected, WebRTC Ready"]
        STATUS_MSG["Status Updates<br/>Connection State Changes"]
        BOT_MSG["Bot Messages<br/>TTS Text, Speaking State"]
        ERROR_MSG["Error Messages<br/>Connection Failures"]
    end
    
    MAIN_APP --> INIT_CALL
    WEBRTC_SYS --> SYSTEM_CALL
    RTVI_SYS --> NEW_CALL
    RTVI_SYS --> LOG_CALL
    WIFI_SYS --> SYSTEM_CALL
    
    INIT_CALL --> STARTUP_MSG
    SYSTEM_CALL --> STATUS_MSG
    NEW_CALL --> BOT_MSG
    LOG_CALL --> BOT_MSG
    SYSTEM_CALL --> ERROR_MSG
```

Sources: [esp32-s3-box-3/src/main.h:36-41](), [esp32-s3-box-3/src/screen.cpp:97-136]()

---

# Page: Real-Time Voice Interface (RTVI)

# Real-Time Voice Interface (RTVI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/rtvi.cpp](esp32-s3-box-3/src/rtvi.cpp)
- [esp32-s3-box-3/src/rtvi_callbacks.cpp](esp32-s3-box-3/src/rtvi_callbacks.cpp)

</details>



## Purpose and Scope

The Real-Time Voice Interface (RTVI) system provides a JSON-based messaging protocol for bidirectional communication between the ESP32-S3 device and Pipecat bot servers. This system enables the device to receive bot events (such as speech status and text-to-speech content) and send client status updates through WebRTC data channels.

The RTVI system handles message serialization, queue-based processing, and callback dispatch for bot interaction events. For information about the underlying WebRTC communication layer, see [WebRTC Communication System](#2.1). For details about the display system that may show RTVI message content, see [Display and User Interface](#2.4).

## System Overview

The RTVI system consists of three main components: message handling, callback dispatch, and WebRTC integration. Messages are processed asynchronously using FreeRTOS queues and tasks to ensure real-time responsiveness.

### RTVI Message Flow

```mermaid
graph TB
    subgraph "ESP32_Device"["ESP32-S3 Device"]
        subgraph "RTVI_System"["RTVI System"]
            rtvi_queue["rtvi_queue<br/>FreeRTOS Queue"]
            rtvi_task["rtvi_task<br/>Message Processor"]
            rtvi_handle_message["rtvi_handle_message<br/>Message Parser"]
            rtvi_callbacks["rtvi_callbacks<br/>Event Handlers"]
        end
        
        subgraph "WebRTC_Layer"["WebRTC Layer"]
            peer_connection["peer_connection<br/>PeerConnection*"]
            datachannel["DataChannel<br/>WebRTC Transport"]
        end
        
        subgraph "Application_Layer"["Application Layer"]
            pipecat_init_rtvi["pipecat_init_rtvi<br/>Initialization"]
            pipecat_rtvi_send_client_ready["pipecat_rtvi_send_client_ready<br/>Status Sender"]
            pipecat_rtvi_handle_message["pipecat_rtvi_handle_message<br/>Message Receiver"]
        end
    end
    
    subgraph "External_Systems"["External Systems"]
        bot_server["Pipecat Bot Server"]
        webrtc_peer["WebRTC Peer"]
    end
    
    bot_server --> webrtc_peer
    webrtc_peer --> datachannel
    datachannel --> pipecat_rtvi_handle_message
    pipecat_rtvi_handle_message --> rtvi_queue
    rtvi_queue --> rtvi_task
    rtvi_task --> rtvi_handle_message
    rtvi_handle_message --> rtvi_callbacks
    
    pipecat_rtvi_send_client_ready --> peer_connection
    peer_connection --> datachannel
    datachannel --> webrtc_peer
    webrtc_peer --> bot_server
    
    pipecat_init_rtvi --> rtvi_queue
    pipecat_init_rtvi --> rtvi_task
```

Sources: [esp32-s3-box-3/src/rtvi.cpp:14-118]()

## Message Structure and Types

RTVI messages follow a standardized JSON structure with three required fields: `label`, `type`, and `id`. The system uses a compile-time hash function for efficient message type matching.

### Message Structure

| Field | Type | Description |
|-------|------|-------------|
| `label` | string | Always set to "rtvi-ai" for protocol identification |
| `type` | string | Message type identifier (e.g., "bot-started-speaking") |
| `id` | string | Unique message identifier (auto-incremented) |
| `data` | object | Optional payload data for specific message types |

### Supported Message Types

The system currently handles three incoming message types from the bot server:

- **`bot-started-speaking`**: Indicates the bot has begun speaking
- **`bot-stopped-speaking`**: Indicates the bot has finished speaking  
- **`bot-tts-text`**: Contains text-to-speech content with text data payload

The device can send one outgoing message type:

- **`client-ready`**: Signals that the client is ready to receive messages

### Message Type Switching

```mermaid
graph LR
    subgraph "Message_Processing"["Message Processing"]
        json_parse["cJSON_Parse<br/>JSON Parser"]
        hash_function["hash(type)<br/>Compile-time Hash"]
        
        subgraph "Switch_Cases"["Switch Cases"]
            case1["hash('bot-started-speaking')"]
            case2["hash('bot-stopped-speaking')"]
            case3["hash('bot-tts-text')"]
            default_case["default"]
        end
        
        subgraph "Callbacks"["Callback Functions"]
            on_bot_started_speaking["on_bot_started_speaking()"]
            on_bot_stopped_speaking["on_bot_stopped_speaking()"]
            on_bot_tts_text["on_bot_tts_text(text)"]
        end
    end
    
    json_parse --> hash_function
    hash_function --> case1
    hash_function --> case2
    hash_function --> case3
    hash_function --> default_case
    
    case1 --> on_bot_started_speaking
    case2 --> on_bot_stopped_speaking
    case3 --> on_bot_tts_text
```

Sources: [esp32-s3-box-3/src/rtvi.cpp:22-98]()

## Message Processing Flow

The RTVI system uses a queue-based architecture for asynchronous message processing, ensuring that message handling does not block the main WebRTC communication thread.

### Processing Components

#### Message Creation and Destruction

The system provides utility functions for managing message lifecycle:

- `create_rtvi_message()` - Constructs JSON messages with proper structure
- `destroy_rtvi_message()` - Cleans up memory for processed messages  
- `rtvi_message_to_string()` - Serializes messages for transmission

#### Queue-Based Processing

Messages are processed through a FreeRTOS queue with the following characteristics:

- **Queue Size**: 10 messages maximum
- **Task Priority**: 2 (medium priority)
- **Task Stack Size**: 4096 bytes
- **CPU Core**: Pinned to core 1 for consistent performance

### Task Processing Loop

```mermaid
graph TB
    subgraph "rtvi_task_Loop"["rtvi_task Processing Loop"]
        start["Task Start"]
        wait_queue["xQueueReceive<br/>rtvi_queue<br/>portMAX_DELAY"]
        handle_msg["rtvi_handle_message<br/>Process Message"]
        cleanup["cJSON_Delete<br/>Clean Memory"]
        loop_back["Continue Loop"]
    end
    
    start --> wait_queue
    wait_queue --> handle_msg
    handle_msg --> cleanup
    cleanup --> loop_back
    loop_back --> wait_queue
```

Sources: [esp32-s3-box-3/src/rtvi.cpp:100-118]()

## Callback System

The RTVI system implements a callback-based event handling mechanism that allows the application to respond to bot events. The callbacks are currently implemented as placeholder functions that could be extended to update the display or trigger other actions.

### Callback Structure

The `rtvi_callbacks_t` structure defines three callback function pointers:

```c
typedef struct {
    void (*on_bot_started_speaking)(void);
    void (*on_bot_stopped_speaking)(void);
    void (*on_bot_tts_text)(const char *text);
} rtvi_callbacks_t;
```

### Default Callback Implementation

The current implementation provides minimal callback functions that are commented out but could be activated for display updates:

- `on_bot_started_speaking()` - Could trigger new log entry
- `on_bot_stopped_speaking()` - Could add newline to display
- `on_bot_tts_text()` - Could display TTS text content

### Callback Registration Flow

```mermaid
graph LR
    subgraph "Callback_Registration"["Callback Registration"]
        pipecat_rtvi_callbacks["pipecat_rtvi_callbacks<br/>Static Callbacks"]
        pipecat_init_rtvi["pipecat_init_rtvi<br/>Registration"]
        rtvi_callbacks_ptr["rtvi_callbacks<br/>Global Pointer"]
    end
    
    subgraph "Callback_Dispatch"["Callback Dispatch"]
        rtvi_handle_message["rtvi_handle_message<br/>Message Handler"]
        callback_invoke["Callback Invocation<br/>Based on Message Type"]
    end
    
    pipecat_rtvi_callbacks --> pipecat_init_rtvi
    pipecat_init_rtvi --> rtvi_callbacks_ptr
    rtvi_callbacks_ptr --> rtvi_handle_message
    rtvi_handle_message --> callback_invoke
```

Sources: [esp32-s3-box-3/src/rtvi_callbacks.cpp:1-23](), [esp32-s3-box-3/src/rtvi.cpp:111-118]()

## API Functions

The RTVI system exposes three primary API functions for integration with the main application:

### Initialization

- **`pipecat_init_rtvi(PeerConnection *connection, rtvi_callbacks_t *callbacks)`**
  - Initializes the RTVI system with WebRTC connection and callback handlers
  - Creates the message queue and processing task
  - Registers callback functions for event handling

### Message Sending

- **`pipecat_rtvi_send_client_ready()`**
  - Sends a "client-ready" message to the bot server
  - Indicates that the client is ready to receive bot messages
  - Uses the established WebRTC data channel for transmission

### Message Receiving

- **`pipecat_rtvi_handle_message(const char *msg)`**
  - Processes incoming JSON messages from the bot server
  - Parses JSON and queues messages for asynchronous processing
  - Called by the WebRTC layer when data channel messages arrive

### API Integration Pattern

```mermaid
graph TB
    subgraph "Application_Init"["Application Initialization"]
        main_app["Main Application"]
        webrtc_setup["WebRTC Setup"]
        rtvi_init["pipecat_init_rtvi<br/>connection, callbacks"]
        client_ready["pipecat_rtvi_send_client_ready<br/>Signal Ready State"]
    end
    
    subgraph "Runtime_Operation"["Runtime Operation"]
        webrtc_receive["WebRTC Data Received"]
        rtvi_handle["pipecat_rtvi_handle_message<br/>msg"]
        queue_process["Queue Processing"]
        callback_exec["Callback Execution"]
    end
    
    main_app --> webrtc_setup
    webrtc_setup --> rtvi_init
    rtvi_init --> client_ready
    
    webrtc_receive --> rtvi_handle
    rtvi_handle --> queue_process
    queue_process --> callback_exec
```

Sources: [esp32-s3-box-3/src/rtvi.cpp:111-142]()

## Integration with WebRTC

The RTVI system integrates tightly with the WebRTC communication layer, using data channels for message transport. The integration relies on the `peer_connection` global variable and data channel APIs.

### WebRTC Integration Points

- **Data Channel Transmission**: Uses `peer_connection_datachannel_send()` for outgoing messages
- **Data Channel Reception**: Receives messages through the WebRTC callback system
- **Connection Management**: Maintains reference to active `PeerConnection` instance

### Message Transport Flow

The RTVI system operates over the established WebRTC connection, providing application-level messaging on top of the real-time media streams. Messages are transmitted as JSON strings over the WebRTC data channel, providing reliable ordered delivery for control messages while audio streams flow over separate RTP channels.

Sources: [esp32-s3-box-3/src/rtvi.cpp:15-16](), [esp32-s3-box-3/src/rtvi.cpp:125]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/CMakeLists.txt](esp32-s3-box-3/CMakeLists.txt)
- [esp32-s3-box-3/src/CMakeLists.txt](esp32-s3-box-3/src/CMakeLists.txt)

</details>



This document covers the build system architecture, dependency management, and configuration requirements for the Pipecat ESP32 Client SDK. The build system is based on CMake with ESP-IDF framework integration, supporting both ESP32-S3 hardware targets and Linux simulation builds.

For information about external library integration details, see [External Dependencies](#3.1). For ESP-IDF configuration and partition management, see [Firmware Configuration](#3.2).

## Build System Architecture

The project uses a hierarchical CMake build system integrated with the ESP-IDF framework. The build system supports conditional compilation for different target platforms and manages external dependencies through Git submodules.

### Build System Structure

```mermaid
graph TB
    subgraph "Project Root"
        ROOT_CMAKE["CMakeLists.txt<br/>Project Configuration"]
        ENV_VARS["Environment Variables<br/>WIFI_SSID, WIFI_PASSWORD<br/>PIPECAT_SMALLWEBRTC_URL"]
    end
    
    subgraph "ESP-IDF Framework"
        ESP_IDF["ESP-IDF Build System<br/>project.cmake"]
        ESP_TOOLS["ESP-IDF Tools<br/>idf.py"]
    end
    
    subgraph "Source Components"
        SRC_CMAKE["src/CMakeLists.txt<br/>Component Registration"]
        COMMON_SRC["Common Sources<br/>webrtc.cpp, main.cpp, http.cpp"]
        ESP32_SRC["ESP32-Specific Sources<br/>wifi.cpp, media.cpp, rtvi.cpp<br/>rtvi_callbacks.cpp, screen.cpp"]
    end
    
    subgraph "External Components"
        PEER["components/peer<br/>WebRTC Library"]
        OPUS["components/esp-libopus<br/>Audio Codec"]
        SRTP["components/srtp<br/>Secure Transport"]
        LINUX_STUBS["Linux Compatibility<br/>esp_stubs, esp_timer, freertos"]
    end
    
    subgraph "Target Builds"
        ESP32_TARGET["ESP32-S3 Target<br/>Full Feature Build"]
        LINUX_TARGET["Linux Target<br/>Simulation Build"]
    end
    
    ROOT_CMAKE --> ESP_IDF
    ENV_VARS --> ROOT_CMAKE
    ESP_IDF --> SRC_CMAKE
    SRC_CMAKE --> COMMON_SRC
    SRC_CMAKE --> ESP32_SRC
    SRC_CMAKE --> PEER
    SRC_CMAKE --> OPUS
    SRC_CMAKE --> SRTP
    
    ROOT_CMAKE --> ESP32_TARGET
    ROOT_CMAKE --> LINUX_TARGET
    LINUX_TARGET --> LINUX_STUBS
    
    ESP_TOOLS --> ESP32_TARGET
    ESP_TOOLS --> LINUX_TARGET
```

Sources: [esp32-s3-box-3/CMakeLists.txt:1-36](), [esp32-s3-box-3/src/CMakeLists.txt:1-23]()

## Environment Configuration

The build system requires specific environment variables to be set before compilation. These variables configure network connectivity and WebRTC signaling endpoints.

### Required Environment Variables

| Variable | Target | Purpose | Example |
|----------|--------|---------|---------|
| `WIFI_SSID` | ESP32-S3 only | WiFi network name | `"MyNetwork"` |
| `WIFI_PASSWORD` | ESP32-S3 only | WiFi network password | `"password123"` |
| `PIPECAT_SMALLWEBRTC_URL` | All targets | WebRTC signaling server URL | `"https://api.example.com/webrtc"` |
| `LOG_DATACHANNEL_MESSAGES` | All targets (optional) | Enable data channel logging | `"1"` |

The build system validates these variables at configuration time:

```mermaid
graph LR
    subgraph "Environment Validation"
        CHECK_TARGET["Check IDF_TARGET"]
        CHECK_WIFI["Validate WiFi Variables<br/>WIFI_SSID, WIFI_PASSWORD"]
        CHECK_WEBRTC["Validate WebRTC URL<br/>PIPECAT_SMALLWEBRTC_URL"]
        CHECK_LOGGING["Optional Logging Flag<br/>LOG_DATACHANNEL_MESSAGES"]
    end
    
    subgraph "Build Definitions"
        WIFI_DEFS["WiFi Compile Definitions<br/>WIFI_SSID, WIFI_PASSWORD"]
        WEBRTC_DEFS["WebRTC Compile Definitions<br/>PIPECAT_SMALLWEBRTC_URL"]
        LINUX_DEFS["Linux Build Definition<br/>LINUX_BUILD=1"]
        LOG_DEFS["Logging Definition<br/>LOG_DATACHANNEL_MESSAGES"]
    end
    
    CHECK_TARGET --> CHECK_WIFI
    CHECK_TARGET --> CHECK_WEBRTC
    CHECK_WIFI --> WIFI_DEFS
    CHECK_WEBRTC --> WEBRTC_DEFS
    CHECK_TARGET --> LINUX_DEFS
    CHECK_LOGGING --> LOG_DEFS
```

Sources: [esp32-s3-box-3/CMakeLists.txt:3-21]()

## Target Platform Configuration

The build system supports two distinct target platforms with different capabilities and component requirements.

### ESP32-S3 Target Configuration

For ESP32-S3 hardware targets, the build system includes full functionality with hardware-specific components:

- **Hardware Components**: `driver`, `esp_wifi`, `nvs_flash`, `esp_psram`
- **Audio Processing**: `esp-libopus` for Opus codec support
- **Graphics**: `lvgl` for display management
- **Network**: `esp_http_client` for HTTP communication
- **WebRTC**: `peer` library for WebRTC functionality

### Linux Simulation Target

For Linux simulation builds, the build system provides limited functionality with compatibility stubs:

- **Compatibility Layer**: ESP-IDF Linux stubs for hardware abstraction
- **Timer Support**: Linux-compatible `esp_timer` implementation
- **Threading**: Linux-compatible `freertos` implementation
- **Network**: Standard HTTP client functionality

```mermaid
graph TB
    subgraph "Target Selection"
        IDF_TARGET["IDF_TARGET Environment"]
        ESP32_CHECK["IDF_TARGET != linux"]
        LINUX_CHECK["IDF_TARGET == linux"]
    end
    
    subgraph "ESP32-S3 Build"
        ESP32_SRCS["ESP32 Sources<br/>wifi.cpp, media.cpp<br/>rtvi.cpp, rtvi_callbacks.cpp<br/>screen.cpp"]
        ESP32_DEPS["ESP32 Dependencies<br/>driver, esp_wifi, nvs_flash<br/>esp_psram, lvgl"]
    end
    
    subgraph "Linux Build"
        LINUX_SRCS["Common Sources Only<br/>webrtc.cpp, main.cpp<br/>http.cpp"]
        LINUX_DEPS["Linux Dependencies<br/>esp_stubs, esp_timer<br/>freertos"]
    end
    
    subgraph "Common Components"
        COMMON_DEPS["Common Dependencies<br/>peer, esp-libopus<br/>esp_http_client, json"]
    end
    
    IDF_TARGET --> ESP32_CHECK
    IDF_TARGET --> LINUX_CHECK
    ESP32_CHECK --> ESP32_SRCS
    ESP32_CHECK --> ESP32_DEPS
    LINUX_CHECK --> LINUX_SRCS
    LINUX_CHECK --> LINUX_DEPS
    
    ESP32_SRCS --> COMMON_DEPS
    LINUX_SRCS --> COMMON_DEPS
```

Sources: [esp32-s3-box-3/src/CMakeLists.txt:3-11](), [esp32-s3-box-3/CMakeLists.txt:25-32]()

## Component Dependencies

The build system manages external dependencies through ESP-IDF component registration and Git submodules. Each component provides specific functionality for the WebRTC communication system.

### External Component Structure

| Component | Path | Purpose | Target Support |
|-----------|------|---------|----------------|
| `peer` | `components/peer` | WebRTC peer connection library | All targets |
| `esp-libopus` | `components/esp-libopus` | Opus audio codec implementation | All targets |
| `srtp` | `components/srtp` | Secure Real-time Transport Protocol | All targets |
| `esp-protocols` | `components/esp-protocols` | Protocol implementations | Linux only |

### Component Registration Process

```mermaid
graph TB
    subgraph "Component Registration"
        REGISTER_CALL["idf_component_register()"]
        SRCS_PARAM["SRCS Parameter<br/>Source Files"]
        REQUIRES_PARAM["REQUIRES Parameter<br/>Dependencies"]
    end
    
    subgraph "ESP32-S3 Registration"
        ESP32_SRCS["ESP32 Sources<br/>Common + Hardware-Specific"]
        ESP32_REQUIRES["ESP32 Dependencies<br/>driver, esp_wifi, nvs_flash<br/>peer, esp_psram, esp-libopus<br/>esp_http_client, json, lvgl"]
    end
    
    subgraph "Linux Registration"
        LINUX_SRCS["Linux Sources<br/>Common Sources Only"]
        LINUX_REQUIRES["Linux Dependencies<br/>peer, esp-libopus<br/>esp_http_client, json"]
    end
    
    REGISTER_CALL --> SRCS_PARAM
    REGISTER_CALL --> REQUIRES_PARAM
    SRCS_PARAM --> ESP32_SRCS
    SRCS_PARAM --> LINUX_SRCS
    REQUIRES_PARAM --> ESP32_REQUIRES
    REQUIRES_PARAM --> LINUX_REQUIRES
```

Sources: [esp32-s3-box-3/src/CMakeLists.txt:4-11]()

## Compiler Configuration

The build system applies specific compiler flags to external libraries to suppress warnings and ensure compatibility with the ESP-IDF toolchain.

### Library-Specific Compiler Flags

The build system configures compiler options for three external libraries:

1. **peer library**: Suppresses restriction and string truncation warnings
2. **srtp library**: Suppresses incompatible pointer type warnings  
3. **esp-libopus library**: Suppresses uninitialized variable and string overread warnings

```mermaid
graph TB
    subgraph "Compiler Flag Configuration"
        GET_PROPERTY["idf_component_get_property()"]
        SET_OPTIONS["target_compile_options()"]
    end
    
    subgraph "peer Library Flags"
        PEER_LIB["peer Component Library"]
        PEER_RESTRICT["-Wno-error=restrict"]
        PEER_TRUNCATION["-Wno-error=stringop-truncation"]
    end
    
    subgraph "srtp Library Flags"
        SRTP_LIB["srtp Component Library"]
        SRTP_POINTER["-Wno-error=incompatible-pointer-types"]
    end
    
    subgraph "esp-libopus Library Flags"
        OPUS_LIB["esp-libopus Component Library"]
        OPUS_UNINITIALIZED["-Wno-error=maybe-uninitialized"]
        OPUS_OVERREAD["-Wno-error=stringop-overread"]
    end
    
    GET_PROPERTY --> PEER_LIB
    GET_PROPERTY --> SRTP_LIB
    GET_PROPERTY --> OPUS_LIB
    
    SET_OPTIONS --> PEER_RESTRICT
    SET_OPTIONS --> PEER_TRUNCATION
    SET_OPTIONS --> SRTP_POINTER
    SET_OPTIONS --> OPUS_UNINITIALIZED
    SET_OPTIONS --> OPUS_OVERREAD
```

Sources: [esp32-s3-box-3/src/CMakeLists.txt:13-23]()

## Build Process Integration

The build system integrates with ESP-IDF's standard build process through the `project.cmake` inclusion and component directory specification.

### Component Directory Structure

The build system specifies component directories for dependency resolution:

- **Source Component**: `src` directory containing main application code
- **External Components**: `components/srtp`, `components/peer`, `components/esp-libopus`
- **Linux Compatibility**: ESP-IDF Linux stubs and compatibility layers

The `EXTRA_COMPONENT_DIRS` variable configures the component search paths:

```cmake
set(EXTRA_COMPONENT_DIRS "src" "components/srtp" "components/peer" "components/esp-libopus")
```

For Linux targets, additional compatibility directories are added to provide ESP-IDF API emulation on Linux systems.

Sources: [esp32-s3-box-3/CMakeLists.txt:22-32](), [esp32-s3-box-3/CMakeLists.txt:34-35]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [esp32-s3-box-3/components/peer/CMakeLists.txt](esp32-s3-box-3/components/peer/CMakeLists.txt)

</details>



This document describes the external libraries and components integrated into the Pipecat ESP32 Client SDK through Git submodules. These dependencies provide critical functionality for WebRTC communication, audio processing, and secure transport protocols.

For information about the overall build system configuration, see [Firmware Configuration](#3.2). For details about the core system components that utilize these dependencies, see [System Architecture](#2).

## Dependency Management Strategy

The project uses Git submodules to manage external dependencies, providing version control and reproducible builds. All external dependencies are located under the `esp32-s3-box-3/` directory structure and are integrated as ESP-IDF components.

```mermaid
graph TB
    subgraph "Project Repository"
        MAIN_REPO["pipecat-esp32<br/>Main Repository"]
        GITMODULES[".gitmodules<br/>Submodule Configuration"]
    end
    
    subgraph "External Dependencies"
        LIBPEER["libpeer<br/>WebRTC Library"]
        OPUS["esp-libopus<br/>Opus Audio Codec"]
        SRTP["srtp<br/>Secure Transport"]
        ESP_PROTOCOLS["esp-protocols<br/>ESP Protocol Stack"]
    end
    
    subgraph "Integration Points"
        PEER_COMPONENT["peer component<br/>CMakeLists.txt"]
        BUILD_SYSTEM["ESP-IDF Build System"]
    end
    
    MAIN_REPO --> GITMODULES
    GITMODULES --> LIBPEER
    GITMODULES --> OPUS
    GITMODULES --> SRTP
    GITMODULES --> ESP_PROTOCOLS
    
    LIBPEER --> PEER_COMPONENT
    PEER_COMPONENT --> BUILD_SYSTEM
    
    OPUS --> BUILD_SYSTEM
    SRTP --> BUILD_SYSTEM
    ESP_PROTOCOLS --> BUILD_SYSTEM
```

**Sources:** [.gitmodules:1-13](), [esp32-s3-box-3/components/peer/CMakeLists.txt:1-17]()

## Core External Dependencies

### libpeer - WebRTC Implementation

**Repository:** `https://github.com/aconchillo/libpeer.git`  
**Local Path:** `esp32-s3-box-3/deps/libpeer`  
**Integration:** Custom ESP-IDF component at `esp32-s3-box-3/components/peer/`

The `libpeer` library provides the core WebRTC functionality, including peer connection management, media transport, and signaling protocols. It is integrated through a custom ESP-IDF component that compiles all source files from the `src/` directory.

**Key Dependencies:**
- `mbedtls` - Cryptographic functions
- `srtp` - Secure Real-time Transport Protocol
- `json` - JSON parsing for signaling
- `esp_netif` - ESP32 network interface layer

### esp-libopus - Audio Codec

**Repository:** `https://github.com/XasWorks/esp-libopus.git`  
**Local Path:** `esp32-s3-box-3/components/esp-libopus`  
**Integration:** Direct ESP-IDF component

Provides Opus audio codec functionality optimized for ESP32 platforms. This library handles audio encoding and decoding for real-time voice communication over WebRTC.

### srtp - Secure Transport

**Repository:** `https://git@github.com/sepfy/esp_ports`  
**Local Path:** `esp32-s3-box-3/components/srtp`  
**Integration:** ESP-IDF component

Implements Secure Real-time Transport Protocol (SRTP) for encrypting audio and video streams in WebRTC communications. This is an ESP32-specific port of the libsrtp library.

### esp-protocols - ESP Protocol Stack

**Repository:** `https://github.com/espressif/esp-protocols.git`  
**Local Path:** `esp32-s3-box-3/components/esp-protocols`  
**Integration:** Official ESP-IDF component

Provides additional protocol implementations and utilities for ESP32 platforms, including enhanced HTTP client functionality and other networking protocols.

**Sources:** [.gitmodules:1-13]()

## Build System Integration

The external dependencies are integrated into the ESP-IDF build system through component-specific `CMakeLists.txt` files. The integration process involves source file compilation, include path configuration, and dependency resolution.

```mermaid
graph LR
    subgraph "Build Process"
        CMAKE_CONFIG["CMake Configuration"]
        COMPONENT_SCAN["Component Discovery"]
        DEPENDENCY_RESOLUTION["Dependency Resolution"]
        COMPILATION["Source Compilation"]
    end
    
    subgraph "libpeer Integration"
        PEER_CMAKE["peer/CMakeLists.txt"]
        PEER_SOURCES["libpeer/src/*.c"]
        PEER_INCLUDES["libpeer/src headers"]
        PEER_DEPS["mbedtls, srtp, json, esp_netif"]
    end
    
    subgraph "Component Registry"
        IDF_COMPONENT_REGISTER["idf_component_register()"]
        SRCS_PARAM["SRCS parameter"]
        INCLUDE_DIRS_PARAM["INCLUDE_DIRS parameter"]
        REQUIRES_PARAM["REQUIRES parameter"]
    end
    
    CMAKE_CONFIG --> COMPONENT_SCAN
    COMPONENT_SCAN --> PEER_CMAKE
    PEER_CMAKE --> IDF_COMPONENT_REGISTER
    
    IDF_COMPONENT_REGISTER --> SRCS_PARAM
    IDF_COMPONENT_REGISTER --> INCLUDE_DIRS_PARAM
    IDF_COMPONENT_REGISTER --> REQUIRES_PARAM
    
    SRCS_PARAM --> PEER_SOURCES
    INCLUDE_DIRS_PARAM --> PEER_INCLUDES
    REQUIRES_PARAM --> PEER_DEPS
    
    DEPENDENCY_RESOLUTION --> COMPILATION
```

**Sources:** [esp32-s3-box-3/components/peer/CMakeLists.txt:1-17]()

## Platform-Specific Configuration

The external dependencies require platform-specific configuration to function correctly on ESP32 hardware. The configuration is handled through preprocessor definitions and conditional compilation.

### ESP32-Specific Definitions

The following definitions are applied when building for ESP32 targets:

| Definition | Purpose |
|------------|---------|
| `ESP32` | Enable ESP32-specific code paths |
| `CONFIG_USE_LWIP=1` | Use LwIP networking stack |
| `CONFIG_AUDIO_BUFFER_SIZE=8096` | Set audio buffer size |
| `CONFIG_DATA_BUFFER_SIZE=102400` | Set data buffer size |
| `__BYTE_ORDER=__LITTLE_ENDIAN` | Set byte ordering |

### Security and Protocol Configuration

| Definition | Purpose |
|------------|---------|
| `CONFIG_DTLS_USE_ECDSA=1` | Force ECDSA for DTLS (required for aiortc compatibility) |
| `CONFIG_USE_USRSCTP=0` | Disable USRSCTP |
| `DISABLE_PEER_SIGNALING=0` | Enable peer signaling |
| `CONFIG_KEEPALIVE_TIMEOUT=0` | Disable keepalive timeouts |

**Sources:** [esp32-s3-box-3/components/peer/CMakeLists.txt:10-16]()

## Component Dependencies

The following diagram shows how external dependencies map to ESP-IDF components and their interdependencies:

```mermaid
graph TB
    subgraph "External_Libraries"
        LIBPEER_REPO["libpeer repository<br/>github.com/aconchillo/libpeer"]
        OPUS_REPO["esp-libopus repository<br/>github.com/XasWorks/esp-libopus"]
        SRTP_REPO["srtp repository<br/>github.com/sepfy/esp_ports"]
        PROTOCOLS_REPO["esp-protocols repository<br/>github.com/espressif/esp-protocols"]
    end
    
    subgraph "ESP_IDF_Components"
        PEER_COMPONENT["peer component"]
        OPUS_COMPONENT["esp-libopus component"]
        SRTP_COMPONENT["srtp component"]
        PROTOCOLS_COMPONENT["esp-protocols component"]
        
        MBEDTLS["mbedtls component"]
        JSON["json component"]
        ESP_NETIF["esp_netif component"]
    end
    
    subgraph "Build_Artifacts"
        PEER_LIB["libpeer.a"]
        OPUS_LIB["libopus.a"]
        SRTP_LIB["libsrtp.a"]
    end
    
    LIBPEER_REPO --> PEER_COMPONENT
    OPUS_REPO --> OPUS_COMPONENT
    SRTP_REPO --> SRTP_COMPONENT
    PROTOCOLS_REPO --> PROTOCOLS_COMPONENT
    
    PEER_COMPONENT --> MBEDTLS
    PEER_COMPONENT --> SRTP_COMPONENT
    PEER_COMPONENT --> JSON
    PEER_COMPONENT --> ESP_NETIF
    
    PEER_COMPONENT --> PEER_LIB
    OPUS_COMPONENT --> OPUS_LIB
    SRTP_COMPONENT --> SRTP_LIB
```

**Sources:** [.gitmodules:1-13](), [esp32-s3-box-3/components/peer/CMakeLists.txt:4-8]()

---

# Page: Firmware Configuration

# Firmware Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/CMakeLists.txt](esp32-s3-box-3/CMakeLists.txt)
- [esp32-s3-box-3/dependencies.lock](esp32-s3-box-3/dependencies.lock)
- [esp32-s3-box-3/partitions.csv](esp32-s3-box-3/partitions.csv)
- [esp32-s3-box-3/sdkconfig.defaults](esp32-s3-box-3/sdkconfig.defaults)
- [esp32-s3-box-3/src/idf_component.yml](esp32-s3-box-3/src/idf_component.yml)

</details>



This document covers the ESP-IDF configuration system used by the Pipecat ESP32 Client SDK, including build settings, memory configuration, partition tables, and dependency management. The firmware configuration defines how the ESP32-S3 device operates and what capabilities are enabled.

For information about the external libraries and Git submodules, see [External Dependencies](#3.1). For details about the overall build system, see [Build System and Dependencies](#3).

## Configuration System Overview

The firmware configuration system is built on ESP-IDF's configuration framework, which uses several key files to define build settings, memory layout, and system behavior. The configuration affects compilation, linking, and runtime behavior of the ESP32-S3 device.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        SDKCONFIG["sdkconfig.defaults"]
        PARTITIONS["partitions.csv"]
        CMAKE["CMakeLists.txt"]
        COMPONENT_YML["src/idf_component.yml"]
        DEPS_LOCK["dependencies.lock"]
    end
    
    subgraph "ESP-IDF Build System"
        MENUCONFIG["menuconfig"]
        CMAKE_TOOLS["cmake/project.cmake"]
        COMPONENT_MANAGER["Component Manager"]
    end
    
    subgraph "Generated Files"
        SDKCONFIG_H["sdkconfig.h"]
        PARTITION_TABLE["partition_table.bin"]
        BUILD_CONFIG["build configuration"]
    end
    
    subgraph "Runtime Configuration"
        NVS["NVS Storage"]
        FLASH_LAYOUT["Flash Memory Layout"]
        SYSTEM_CONFIG["System Configuration"]
    end
    
    SDKCONFIG --> MENUCONFIG
    PARTITIONS --> CMAKE_TOOLS
    CMAKE --> CMAKE_TOOLS
    COMPONENT_YML --> COMPONENT_MANAGER
    DEPS_LOCK --> COMPONENT_MANAGER
    
    MENUCONFIG --> SDKCONFIG_H
    CMAKE_TOOLS --> PARTITION_TABLE
    CMAKE_TOOLS --> BUILD_CONFIG
    
    SDKCONFIG_H --> SYSTEM_CONFIG
    PARTITION_TABLE --> FLASH_LAYOUT
    BUILD_CONFIG --> NVS
```

**Sources:** [esp32-s3-box-3/sdkconfig.defaults](), [esp32-s3-box-3/partitions.csv](), [esp32-s3-box-3/CMakeLists.txt](), [esp32-s3-box-3/src/idf_component.yml](), [esp32-s3-box-3/dependencies.lock]()

## ESP-IDF Configuration

The `sdkconfig.defaults` file contains the default configuration values for ESP-IDF build settings. These configurations are applied automatically when building the project.

### Core System Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `CONFIG_IDF_TARGET` | `"esp32s3"` | Target ESP32-S3 chip |
| `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240` | `y` | Maximum CPU frequency |
| `CONFIG_ESP_MAIN_TASK_STACK_SIZE` | `16384` | Increased stack for WebRTC |
| `CONFIG_SPIRAM` | `y` | Enable external PSRAM |
| `CONFIG_SPIRAM_MODE_OCT` | `y` | Octal mode PSRAM |

### Security and TLS Configuration

The configuration includes specific TLS settings for WebRTC functionality:

```mermaid
graph LR
    subgraph "TLS Configuration"
        INSECURE["CONFIG_ESP_TLS_INSECURE=y"]
        SKIP_VERIFY["CONFIG_ESP_TLS_SKIP_SERVER_CERT_VERIFY=y"]
        DTLS_SRTP["CONFIG_MBEDTLS_SSL_PROTO_DTLS=y"]
    end
    
    subgraph "WebRTC Requirements"
        DTLS_HANDSHAKE["DTLS Handshake"]
        SRTP_TRANSPORT["SRTP Transport"]
        PEER_CONNECTION["Peer Connection"]
    end
    
    INSECURE --> DTLS_HANDSHAKE
    SKIP_VERIFY --> DTLS_HANDSHAKE
    DTLS_SRTP --> SRTP_TRANSPORT
    SRTP_TRANSPORT --> PEER_CONNECTION
```

**Sources:** [esp32-s3-box-3/sdkconfig.defaults:7-14]()

### Performance Optimization

```mermaid
graph TB
    subgraph "Performance Settings"
        CPU_FREQ["CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y"]
        COMPILER_OPT["CONFIG_COMPILER_OPTIMIZATION_PERF=y"]
        DISABLE_ASSERTS["CONFIG_COMPILER_OPTIMIZATION_ASSERTIONS_DISABLE=y"]
        DISABLE_WDT["Watchdog Disabled"]
    end
    
    subgraph "WebRTC Performance Impact"
        AUDIO_PROCESSING["Audio Processing"]
        CODEC_OPERATIONS["Opus Codec Operations"]
        NETWORK_STACK["Network Stack"]
        PEER_COMMUNICATION["Peer Communication"]
    end
    
    CPU_FREQ --> AUDIO_PROCESSING
    COMPILER_OPT --> CODEC_OPERATIONS
    DISABLE_ASSERTS --> NETWORK_STACK
    DISABLE_WDT --> PEER_COMMUNICATION
```

**Sources:** [esp32-s3-box-3/sdkconfig.defaults:21-33]()

## Memory and Storage Configuration

### Flash Partition Table

The `partitions.csv` file defines the flash memory layout:

| Name | Type | SubType | Offset | Size | Purpose |
|------|------|---------|--------|------|---------|
| `nvs` | data | nvs | 0x9000 | 0x6000 | Non-volatile storage |
| `phy_init` | data | phy | 0xf000 | 0x1000 | PHY initialization data |
| `factory` | app | factory | 0x10000 | 0x180000 | Main application (1.5MB) |

### Memory Configuration

```mermaid
graph TB
    subgraph "ESP32-S3 Memory Layout"
        INTERNAL_RAM["Internal RAM<br/>512KB"]
        EXTERNAL_PSRAM["External PSRAM<br/>CONFIG_SPIRAM=y<br/>CONFIG_SPIRAM_MODE_OCT=y"]
        FLASH_MEMORY["Flash Memory<br/>Partitioned"]
    end
    
    subgraph "Application Memory Usage"
        MAIN_TASK["Main Task Stack<br/>CONFIG_ESP_MAIN_TASK_STACK_SIZE=16384"]
        WEBRTC_BUFFERS["WebRTC Buffers"]
        AUDIO_BUFFERS["Audio Buffers"]
        OPUS_CODEC["Opus Codec Memory"]
    end
    
    subgraph "Flash Partitions"
        NVS_PARTITION["NVS Partition<br/>0x6000 bytes"]
        PHY_PARTITION["PHY Init<br/>0x1000 bytes"]
        APP_PARTITION["Factory App<br/>0x180000 bytes"]
    end
    
    INTERNAL_RAM --> MAIN_TASK
    EXTERNAL_PSRAM --> WEBRTC_BUFFERS
    EXTERNAL_PSRAM --> AUDIO_BUFFERS
    EXTERNAL_PSRAM --> OPUS_CODEC
    
    FLASH_MEMORY --> NVS_PARTITION
    FLASH_MEMORY --> PHY_PARTITION
    FLASH_MEMORY --> APP_PARTITION
```

**Sources:** [esp32-s3-box-3/partitions.csv](), [esp32-s3-box-3/sdkconfig.defaults:16-26]()

## Build System Configuration

### Environment Variables

The `CMakeLists.txt` file requires specific environment variables for configuration:

```mermaid
graph LR
    subgraph "Required Environment Variables"
        WIFI_SSID["WIFI_SSID"]
        WIFI_PASSWORD["WIFI_PASSWORD"]
        PIPECAT_URL["PIPECAT_SMALLWEBRTC_URL"]
    end
    
    subgraph "Optional Environment Variables"
        LOG_DATACHANNEL["LOG_DATACHANNEL_MESSAGES"]
    end
    
    subgraph "Build System Actions"
        FATAL_ERROR["FATAL_ERROR if missing"]
        COMPILE_DEFINITIONS["add_compile_definitions"]
        CONDITIONAL_LOGGING["Conditional logging"]
    end
    
    WIFI_SSID --> FATAL_ERROR
    WIFI_PASSWORD --> FATAL_ERROR
    PIPECAT_URL --> FATAL_ERROR
    
    WIFI_SSID --> COMPILE_DEFINITIONS
    WIFI_PASSWORD --> COMPILE_DEFINITIONS
    PIPECAT_URL --> COMPILE_DEFINITIONS
    
    LOG_DATACHANNEL --> CONDITIONAL_LOGGING
```

**Sources:** [esp32-s3-box-3/CMakeLists.txt:3-20]()

### Target-Specific Configuration

The build system supports multiple targets with different configurations:

```mermaid
graph TB
    subgraph "Build Targets"
        ESP32_TARGET["ESP32-S3 Target<br/>IDF_TARGET != linux"]
        LINUX_TARGET["Linux Target<br/>IDF_TARGET STREQUAL linux"]
    end
    
    subgraph "ESP32-S3 Configuration"
        WIFI_CONFIG["WiFi Configuration Required"]
        HARDWARE_BSP["Hardware BSP Components"]
        FULL_FEATURES["Full WebRTC Features"]
    end
    
    subgraph "Linux Configuration"
        LINUX_BUILD["LINUX_BUILD=1"]
        LINUX_STUBS["Linux Stubs"]
        LIMITED_FEATURES["Limited Features"]
    end
    
    ESP32_TARGET --> WIFI_CONFIG
    ESP32_TARGET --> HARDWARE_BSP
    ESP32_TARGET --> FULL_FEATURES
    
    LINUX_TARGET --> LINUX_BUILD
    LINUX_TARGET --> LINUX_STUBS
    LINUX_TARGET --> LIMITED_FEATURES
```

**Sources:** [esp32-s3-box-3/CMakeLists.txt:3-32]()

## Dependencies and Component Management

### Component Dependencies

The ESP-IDF Component Manager handles external dependencies defined in `dependencies.lock`:

```mermaid
graph TB
    subgraph "Primary Dependencies"
        ESP_BOX_3["espressif/esp-box-3@3.0.0"]
        IDF_CORE["idf@5.4.2"]
        LVGL["lvgl/lvgl@9.3.0"]
    end
    
    subgraph "BSP Dependencies"
        BUTTON["espressif/button@4.1.3"]
        CODEC_DEV["espressif/esp_codec_dev@1.3.5"]
        LCD_ILI9341["espressif/esp_lcd_ili9341@1.2.0"]
        TOUCH_GT911["espressif/esp_lcd_touch_gt911@1.1.3"]
        LVGL_PORT["espressif/esp_lvgl_port@2.6.0"]
    end
    
    subgraph "Hardware Support"
        ICM42670["espressif/icm42670@2.0.2"]
        TOUCH_TT21100["espressif/esp_lcd_touch_tt21100@1.1.1"]
        CMAKE_UTILS["espressif/cmake_utilities@0.5.3"]
    end
    
    ESP_BOX_3 --> BUTTON
    ESP_BOX_3 --> CODEC_DEV
    ESP_BOX_3 --> LCD_ILI9341
    ESP_BOX_3 --> TOUCH_GT911
    ESP_BOX_3 --> LVGL_PORT
    ESP_BOX_3 --> ICM42670
    
    LVGL_PORT --> LVGL
    TOUCH_GT911 --> TOUCH_TT21100
    ESP_BOX_3 --> CMAKE_UTILS
```

**Sources:** [esp32-s3-box-3/dependencies.lock]()

### Component Configuration

The `src/idf_component.yml` file defines component-specific requirements:

| Component | Version | Target Requirement |
|-----------|---------|-------------------|
| `idf` | `>=4.1.0` | All targets |
| `espressif/esp-box-3` | `^3.0.0~1` | esp32s3 only |

**Sources:** [esp32-s3-box-3/src/idf_component.yml]()

## Configuration Validation

The build system includes validation to ensure all required configuration is present:

```mermaid
graph LR
    subgraph "Build-Time Validation"
        CHECK_WIFI["Check WIFI_SSID/WIFI_PASSWORD"]
        CHECK_URL["Check PIPECAT_SMALLWEBRTC_URL"]
        CHECK_TARGET["Check IDF_TARGET"]
    end
    
    subgraph "Validation Results"
        FATAL_ERROR["FATAL_ERROR"]
        COMPILE_DEFS["Compile Definitions"]
        TARGET_CONFIG["Target Configuration"]
    end
    
    subgraph "Runtime Validation"
        NVS_INIT["NVS Initialization"]
        WIFI_CONNECT["WiFi Connection"]
        WEBRTC_INIT["WebRTC Initialization"]
    end
    
    CHECK_WIFI --> FATAL_ERROR
    CHECK_URL --> FATAL_ERROR
    CHECK_TARGET --> TARGET_CONFIG
    
    COMPILE_DEFS --> NVS_INIT
    TARGET_CONFIG --> WIFI_CONNECT
    TARGET_CONFIG --> WEBRTC_INIT
```

**Sources:** [esp32-s3-box-3/CMakeLists.txt:3-32]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)
- [esp32-s3-box-3/src/webrtc.cpp](esp32-s3-box-3/src/webrtc.cpp)

</details>



This page provides comprehensive documentation for all public functions and interfaces in the Pipecat ESP32 Client SDK. The API is organized into functional categories covering WebRTC communication, audio processing, display management, and RTVI messaging.

For system architecture concepts, see [System Architecture](#2). For build configuration details, see [Build System and Dependencies](#3). For development guidelines, see [Development Guide](#5).

## API Overview

The Pipecat ESP32 Client SDK provides a C-style API with clear separation of concerns across different functional domains. The main entry points are initialization functions and a primary processing loop.

```mermaid
graph TB
    subgraph "Core API Functions"
        pipecat_init_wifi["pipecat_init_wifi()"]
        pipecat_init_webrtc["pipecat_init_webrtc()"]
        pipecat_webrtc_loop["pipecat_webrtc_loop()"]
    end
    
    subgraph "Audio Processing API"
        pipecat_init_audio_capture["pipecat_init_audio_capture()"]
        pipecat_init_audio_decoder["pipecat_init_audio_decoder()"]
        pipecat_init_audio_encoder["pipecat_init_audio_encoder()"]
        pipecat_send_audio["pipecat_send_audio()"]
        pipecat_audio_decode["pipecat_audio_decode()"]
    end
    
    subgraph "WebRTC Signaling API"
        pipecat_http_request["pipecat_http_request()"]
        pipecat_onconnectionstatechange_task["pipecat_onconnectionstatechange_task()"]
        pipecat_on_icecandidate_task["pipecat_on_icecandidate_task()"]
        pipecat_ondatachannel_onmessage_task["pipecat_ondatachannel_onmessage_task()"]
    end
    
    subgraph "RTVI Interface API"
        pipecat_init_rtvi["pipecat_init_rtvi()"]
        pipecat_rtvi_send_client_ready["pipecat_rtvi_send_client_ready()"]
        pipecat_rtvi_handle_message["pipecat_rtvi_handle_message()"]
        rtvi_callbacks_t["rtvi_callbacks_t"]
    end
    
    subgraph "Display Management API"
        pipecat_init_screen["pipecat_init_screen()"]
        pipecat_screen_system_log["pipecat_screen_system_log()"]
        pipecat_screen_new_log["pipecat_screen_new_log()"]
        pipecat_screen_log["pipecat_screen_log()"]
    end
    
    pipecat_init_wifi --> pipecat_init_webrtc
    pipecat_init_webrtc --> pipecat_webrtc_loop
    pipecat_webrtc_loop --> pipecat_http_request
    pipecat_init_webrtc --> pipecat_onconnectionstatechange_task
    pipecat_onconnectionstatechange_task --> pipecat_init_rtvi
    pipecat_init_rtvi --> rtvi_callbacks_t
```

**Sources:** [esp32-s3-box-3/src/main.h:1-41](), [esp32-s3-box-3/src/webrtc.cpp:1-112]()

## Core System Constants

The following constants define key system parameters:

| Constant | Value | Description |
|----------|-------|-------------|
| `LOG_TAG` | `"pipecat"` | Log tag for all system messages |
| `MAX_HTTP_OUTPUT_BUFFER` | `4096` | Maximum buffer size for HTTP responses |
| `HTTP_TIMEOUT_MS` | `10000` | HTTP request timeout in milliseconds |
| `TICK_INTERVAL` | `15` | Main loop tick interval in milliseconds |

**Sources:** [esp32-s3-box-3/src/main.h:3-6]()

## Core Functions

### pipecat_init_wifi()
```c
void pipecat_init_wifi();
```
Initializes the WiFi subsystem and establishes network connectivity. Must be called before any WebRTC operations.

### pipecat_init_webrtc()
```c
void pipecat_init_webrtc();
```
Initializes the WebRTC peer connection with the following configuration:
- Audio codec: Opus
- Video codec: None
- Data channel: String-based messaging
- Sets up callback handlers for ICE connection state changes, ICE candidates, and data channel events

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:75-107]()

### pipecat_webrtc_loop()
```c
void pipecat_webrtc_loop();
```
Main processing loop that handles WebRTC peer connection events and maintains the connection state. Should be called continuously in the main application loop.

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:109-111]()

## WebRTC API

### HTTP Signaling

#### pipecat_http_request()
```c
void pipecat_http_request(char *offer, char *answer);
```
Sends an SDP offer to the signaling server and receives the SDP answer. The `offer` parameter contains the local SDP offer, and the `answer` buffer receives the remote SDP answer.

**Sources:** [esp32-s3-box-3/src/main.h:21]()

### Connection State Management

The WebRTC system uses several callback functions to handle connection lifecycle events:

```mermaid
stateDiagram-v2
    [*] --> PEER_CONNECTION_NEW
    PEER_CONNECTION_NEW --> PEER_CONNECTION_CONNECTING
    PEER_CONNECTION_CONNECTING --> PEER_CONNECTION_CONNECTED
    PEER_CONNECTION_CONNECTED --> PEER_CONNECTION_DISCONNECTED
    PEER_CONNECTION_DISCONNECTED --> [*]
    PEER_CONNECTION_CONNECTED --> PEER_CONNECTION_CLOSED
    PEER_CONNECTION_CLOSED --> [*]
    
    PEER_CONNECTION_CONNECTED : pipecat_onconnectionstatechange_task()
    PEER_CONNECTION_CONNECTED : Starts audio task
    PEER_CONNECTION_CONNECTED : Initializes RTVI
    PEER_CONNECTION_DISCONNECTED : esp_restart()
    PEER_CONNECTION_CLOSED : esp_restart()
```

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:44-64]()

### Data Channel Callbacks

#### pipecat_ondatachannel_onmessage_task()
```c
static void pipecat_ondatachannel_onmessage_task(char *msg, size_t len, void *userdata, uint16_t sid);
```
Handles incoming data channel messages and forwards them to the RTVI message handler.

#### pipecat_ondatachannel_onopen_task()
```c
static void pipecat_ondatachannel_onopen_task(void *userdata);
```
Creates a reliable data channel named "rtvi-ai" when the data channel connection opens.

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:26-42]()

## Audio API

### Initialization Functions

#### pipecat_init_audio_capture()
```c
void pipecat_init_audio_capture();
```
Initializes audio capture from the microphone using I2S interface.

#### pipecat_init_audio_decoder()
```c
void pipecat_init_audio_decoder();
```
Initializes the Opus audio decoder for incoming audio streams.

#### pipecat_init_audio_encoder()
```c
void pipecat_init_audio_encoder();
```
Initializes the Opus audio encoder for outgoing audio streams.

**Sources:** [esp32-s3-box-3/src/main.h:12-14]()

### Audio Processing Functions

#### pipecat_send_audio()
```c
void pipecat_send_audio(PeerConnection *peer_connection);
```
Captures audio from the microphone, encodes it using Opus, and sends it through the WebRTC peer connection. This function runs in a dedicated task created when the connection is established.

#### pipecat_audio_decode()
```c
void pipecat_audio_decode(uint8_t *data, size_t size);
```
Decodes incoming Opus audio data and plays it through the speaker. This function is called automatically when audio data is received from the remote peer.

**Sources:** [esp32-s3-box-3/src/main.h:15-16](), [esp32-s3-box-3/src/webrtc.cpp:16-23]()

## RTVI API

### Data Structures

#### rtvi_callbacks_t
```c
typedef struct {
  void (*on_bot_started_speaking)();
  void (*on_bot_stopped_speaking)();
  void (*on_bot_tts_text)(const char *text);
} rtvi_callbacks_t;
```
Callback structure for handling RTVI events from the bot, including speech state changes and text-to-speech content.

**Sources:** [esp32-s3-box-3/src/main.h:24-28]()

### Functions

#### pipecat_init_rtvi()
```c
void pipecat_init_rtvi(PeerConnection *peer_connection, rtvi_callbacks_t *callbacks);
```
Initializes the RTVI system with the specified peer connection and callback handlers.

#### pipecat_rtvi_send_client_ready()
```c
void pipecat_rtvi_send_client_ready();
```
Sends a client-ready message to the bot to indicate that the client is ready to receive messages.

#### pipecat_rtvi_handle_message()
```c
void pipecat_rtvi_handle_message(const char* msg);
```
Processes incoming RTVI messages from the bot and triggers appropriate callbacks.

**Sources:** [esp32-s3-box-3/src/main.h:32-34]()

## Display API

### Screen Management Functions

#### pipecat_init_screen()
```c
void pipecat_init_screen();
```
Initializes the display system and sets up the logging interface.

#### pipecat_screen_system_log()
```c
void pipecat_screen_system_log(const char *text);
```
Displays system-level log messages on the screen.

#### pipecat_screen_new_log()
```c
void pipecat_screen_new_log();
```
Creates a new log entry or clears the current log display.

#### pipecat_screen_log()
```c
void pipecat_screen_log(const char *text);
```
Displays application-level log messages on the screen.

**Sources:** [esp32-s3-box-3/src/main.h:37-40]()

## Function Call Flow

The following diagram shows the typical initialization and runtime flow of API functions:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant WiFi as "WiFi Module"
    participant WebRTC as "WebRTC Module"
    participant Audio as "Audio Module"
    participant RTVI as "RTVI Module"
    participant Display as "Display Module"
    
    App->>WiFi: pipecat_init_wifi()
    App->>Display: pipecat_init_screen()
    App->>Audio: pipecat_init_audio_capture()
    App->>Audio: pipecat_init_audio_decoder()
    App->>WebRTC: pipecat_init_webrtc()
    WebRTC->>WebRTC: peer_connection_create_offer()
    WebRTC->>WebRTC: pipecat_on_icecandidate_task()
    WebRTC->>WebRTC: pipecat_http_request()
    WebRTC->>WebRTC: pipecat_onconnectionstatechange_task()
    WebRTC->>Audio: pipecat_init_audio_encoder()
    WebRTC->>RTVI: pipecat_init_rtvi()
    
    loop "Main Loop"
        App->>WebRTC: pipecat_webrtc_loop()
        WebRTC->>WebRTC: peer_connection_loop()
    end
    
    loop "Audio Processing"
        Audio->>WebRTC: pipecat_send_audio()
        WebRTC->>Audio: pipecat_audio_decode()
    end
    
    loop "RTVI Messages"
        RTVI->>RTVI: pipecat_rtvi_handle_message()
        RTVI->>Display: pipecat_screen_log()
    end
```

**Sources:** [esp32-s3-box-3/src/main.h:1-41](), [esp32-s3-box-3/src/webrtc.cpp:75-111]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.cpp](esp32-s3-box-3/src/main.cpp)
- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)

</details>



This page documents the main initialization and loop functions that form the core API of the Pipecat ESP32 Client SDK. These functions provide the primary entry points and orchestrate the system startup sequence and main processing loop.

For detailed documentation of subsystem-specific functions, see [WebRTC API](#4.2), [Audio API](#4.3), and [Display API](#4.4).

## Main Entry Points

The SDK provides two main entry points depending on the target platform:

### ESP32 Entry Point

The `app_main()` function serves as the main entry point for ESP32 builds and handles the complete system initialization sequence.

```c
extern "C" void app_main(void)
```

This function is defined in [esp32-s3-box-3/src/main.cpp:10-33]() and performs the following operations:

1. **NVS Flash Initialization** - Sets up non-volatile storage with error recovery
2. **Event Loop Creation** - Creates the default ESP event loop
3. **System Component Initialization** - Initializes all subsystems in sequence
4. **Main Processing Loop** - Enters the continuous processing loop

### Linux Entry Point

For Linux simulation builds, the `main()` function provides a simplified initialization sequence:

```c
int main(void)
```

This function is defined in [esp32-s3-box-3/src/main.cpp:35-44]() and provides limited functionality for development and testing purposes.

**Sources:** [esp32-s3-box-3/src/main.cpp:10-45]()

## Initialization Sequence

### ESP32 Initialization Flow

The following diagram shows the complete initialization sequence for ESP32 builds:

```mermaid
flowchart TD
    START["app_main()"] --> NVS["nvs_flash_init()"]
    NVS --> NVS_CHECK{"NVS Init Success?"}
    NVS_CHECK -->|No| NVS_ERASE["nvs_flash_erase()"]
    NVS_ERASE --> NVS_RETRY["nvs_flash_init()"]
    NVS_RETRY --> EVENT_LOOP
    NVS_CHECK -->|Yes| EVENT_LOOP["esp_event_loop_create_default()"]
    
    EVENT_LOOP --> SCREEN["pipecat_init_screen()"]
    SCREEN --> PEER["peer_init()"]
    PEER --> AUDIO_CAP["pipecat_init_audio_capture()"]
    AUDIO_CAP --> AUDIO_DEC["pipecat_init_audio_decoder()"]
    AUDIO_DEC --> WIFI["pipecat_init_wifi()"]
    WIFI --> WEBRTC["pipecat_init_webrtc()"]
    WEBRTC --> LOG["pipecat_screen_system_log()"]
    LOG --> LOOP["Main Processing Loop"]
```

### Linux Initialization Flow

```mermaid
flowchart TD
    START["main()"] --> EVENT_LOOP["esp_event_loop_create_default()"]
    EVENT_LOOP --> PEER["peer_init()"]
    PEER --> WEBRTC["pipecat_webrtc()"]
    WEBRTC --> LOOP["Main Processing Loop"]
```

**Sources:** [esp32-s3-box-3/src/main.cpp:10-44]()

## Core Initialization Functions

The following table lists all core initialization functions called during system startup:

| Function | Purpose | Header Declaration |
|----------|---------|-------------------|
| `pipecat_init_screen()` | Initialize display and logging system | [esp32-s3-box-3/src/main.h:37]() |
| `peer_init()` | Initialize WebRTC peer connection library | External (libpeer) |
| `pipecat_init_audio_capture()` | Initialize audio capture system | [esp32-s3-box-3/src/main.h:12]() |
| `pipecat_init_audio_decoder()` | Initialize audio decoder system | [esp32-s3-box-3/src/main.h:13]() |
| `pipecat_init_wifi()` | Initialize WiFi connectivity | [esp32-s3-box-3/src/main.h:9]() |
| `pipecat_init_webrtc()` | Initialize WebRTC signaling system | [esp32-s3-box-3/src/main.h:19]() |

**Sources:** [esp32-s3-box-3/src/main.h:9-19](), [esp32-s3-box-3/src/main.h:37]()

## Main Processing Loop

### Loop Structure

Both ESP32 and Linux builds use the same main processing loop structure:

```mermaid
flowchart TD
    START["Enter Main Loop"] --> WEBRTC["pipecat_webrtc_loop()"]
    WEBRTC --> DELAY["vTaskDelay(TICK_INTERVAL)"]
    DELAY --> WEBRTC
    
    subgraph "Loop Constants"
        TICK["TICK_INTERVAL = 15ms"]
    end
```

### Loop Implementation

The main processing loop is implemented as an infinite loop that:

1. **Calls WebRTC Processing** - Executes `pipecat_webrtc_loop()` to handle WebRTC operations
2. **Applies Delay** - Waits for `TICK_INTERVAL` (15ms) before the next iteration

The loop implementation is identical for both platforms and is defined in [esp32-s3-box-3/src/main.cpp:29-32]() for ESP32 and [esp32-s3-box-3/src/main.cpp:40-43]() for Linux.

**Sources:** [esp32-s3-box-3/src/main.cpp:29-43](), [esp32-s3-box-3/src/main.h:6]()

## Core Function Relationships

The following diagram shows how the core functions relate to each other and the subsystems they initialize:

```mermaid
graph TB
    subgraph "Entry Points"
        APP_MAIN["app_main()"]
        MAIN["main()"]
    end
    
    subgraph "Initialization Functions"
        INIT_SCREEN["pipecat_init_screen()"]
        INIT_AUDIO_CAP["pipecat_init_audio_capture()"]
        INIT_AUDIO_DEC["pipecat_init_audio_decoder()"]
        INIT_WIFI["pipecat_init_wifi()"]
        INIT_WEBRTC["pipecat_init_webrtc()"]
        PEER_INIT["peer_init()"]
    end
    
    subgraph "Processing Functions"
        WEBRTC_LOOP["pipecat_webrtc_loop()"]
        SCREEN_LOG["pipecat_screen_system_log()"]
    end
    
    subgraph "System Components"
        SCREEN_SYS["Screen System"]
        AUDIO_SYS["Audio System"]
        WIFI_SYS["WiFi System"]
        WEBRTC_SYS["WebRTC System"]
        PEER_SYS["Peer Connection"]
    end
    
    APP_MAIN --> INIT_SCREEN
    APP_MAIN --> PEER_INIT
    APP_MAIN --> INIT_AUDIO_CAP
    APP_MAIN --> INIT_AUDIO_DEC
    APP_MAIN --> INIT_WIFI
    APP_MAIN --> INIT_WEBRTC
    APP_MAIN --> SCREEN_LOG
    APP_MAIN --> WEBRTC_LOOP
    
    MAIN --> PEER_INIT
    MAIN --> WEBRTC_LOOP
    
    INIT_SCREEN --> SCREEN_SYS
    INIT_AUDIO_CAP --> AUDIO_SYS
    INIT_AUDIO_DEC --> AUDIO_SYS
    INIT_WIFI --> WIFI_SYS
    INIT_WEBRTC --> WEBRTC_SYS
    PEER_INIT --> PEER_SYS
    
    WEBRTC_LOOP --> WEBRTC_SYS
    SCREEN_LOG --> SCREEN_SYS
```

**Sources:** [esp32-s3-box-3/src/main.cpp:10-44](), [esp32-s3-box-3/src/main.h:9-41]()

## Platform-Specific Differences

The core functions implement platform-specific behavior through conditional compilation:

### ESP32 Build Features

- **NVS Flash Management** - Handles non-volatile storage initialization and error recovery
- **Complete Subsystem Initialization** - Initializes all audio, display, and connectivity systems
- **Hardware-Specific Setup** - Configures ESP32-S3-Box-3 hardware components

### Linux Build Features

- **Simplified Initialization** - Minimal setup for development and testing
- **Limited Audio Support** - Reduced audio functionality for simulation
- **No Hardware Dependencies** - Runs without ESP32-specific hardware

The platform selection is controlled by the `LINUX_BUILD` preprocessor directive defined in [esp32-s3-box-3/src/main.cpp:7]().

**Sources:** [esp32-s3-box-3/src/main.cpp:7-45]()

## Constants and Configuration

The core functions use the following constants defined in the main header:

| Constant | Value | Purpose |
|----------|--------|---------|
| `LOG_TAG` | "pipecat" | Logging tag for system messages |
| `TICK_INTERVAL` | 15 | Main loop delay interval in milliseconds |
| `MAX_HTTP_OUTPUT_BUFFER` | 4096 | Maximum HTTP response buffer size |
| `HTTP_TIMEOUT_MS` | 10000 | HTTP request timeout in milliseconds |

**Sources:** [esp32-s3-box-3/src/main.h:3-6]()

---

# Page: WebRTC API

# WebRTC API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/http.cpp](esp32-s3-box-3/src/http.cpp)
- [esp32-s3-box-3/src/webrtc.cpp](esp32-s3-box-3/src/webrtc.cpp)

</details>



This document provides comprehensive documentation for the WebRTC API implementation in the Pipecat ESP32 Client SDK. The WebRTC API enables real-time peer-to-peer communication, including audio streaming and data channel messaging for bot interaction.

For audio processing functions, see [Audio API](#4.3). For display and logging functions, see [Display API](#4.4). For higher-level system architecture, see [WebRTC Communication System](#2.1).

## Overview

The WebRTC API provides the core real-time communication capabilities for the ESP32-S3 device, implementing:

- **Peer Connection Management**: Creation and lifecycle management of WebRTC peer connections
- **Audio Streaming**: Real-time audio transmission using Opus codec
- **Data Channel Communication**: Bidirectional messaging for RTVI bot interaction
- **Signaling Protocol**: HTTP-based offer/answer exchange for connection establishment
- **Event Handling**: Callback system for connection state changes and media events

## Core Functions

### Initialization and Control

#### `pipecat_init_webrtc()`

Initializes the WebRTC system, creates the peer connection, and configures event handlers.

```mermaid
graph TB
    subgraph "WebRTC Initialization Flow"
        INIT["pipecat_init_webrtc()"]
        CONFIG["PeerConfiguration Setup"]
        CREATE["peer_connection_create()"]
        CALLBACKS["Register Event Callbacks"]
        OFFER["peer_connection_create_offer()"]
    end
    
    subgraph "Configuration Parameters"
        ICE_SERVERS["ice_servers: {}"]
        AUDIO_CODEC["audio_codec: CODEC_OPUS"]
        VIDEO_CODEC["video_codec: CODEC_NONE"]
        DATACHANNEL["datachannel: DATA_CHANNEL_STRING"]
        AUDIO_TRACK["onaudiotrack callback"]
    end
    
    subgraph "Event Handlers"
        ICE_STATE["oniceconnectionstatechange"]
        ICE_CANDIDATE["onicecandidate"]
        DATACHANNEL_HANDLER["ondatachannel"]
    end
    
    INIT --> CONFIG
    CONFIG --> CREATE
    CREATE --> CALLBACKS
    CALLBACKS --> OFFER
    
    CONFIG --> ICE_SERVERS
    CONFIG --> AUDIO_CODEC
    CONFIG --> VIDEO_CODEC
    CONFIG --> DATACHANNEL
    CONFIG --> AUDIO_TRACK
    
    CALLBACKS --> ICE_STATE
    CALLBACKS --> ICE_CANDIDATE
    CALLBACKS --> DATACHANNEL_HANDLER
```

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:75-107]()

#### `pipecat_webrtc_loop()`

Main processing loop that handles WebRTC events and maintains the peer connection.

```mermaid
graph LR
    subgraph "Main Loop Processing"
        LOOP["pipecat_webrtc_loop()"]
        PEER_LOOP["peer_connection_loop()"]
        EVENTS["Process WebRTC Events"]
        MEDIA["Handle Media Streams"]
        MESSAGES["Process Data Channel Messages"]
    end
    
    LOOP --> PEER_LOOP
    PEER_LOOP --> EVENTS
    PEER_LOOP --> MEDIA
    PEER_LOOP --> MESSAGES
```

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:109-111]()

## Event Handling System

### Connection State Management

#### `pipecat_onconnectionstatechange_task()`

Handles peer connection state changes and manages system lifecycle.

```mermaid
stateDiagram-v2
    [*] --> CONNECTING
    CONNECTING --> CONNECTED
    CONNECTING --> FAILED
    CONNECTED --> DISCONNECTED
    CONNECTED --> CLOSED
    FAILED --> [*]
    DISCONNECTED --> [*]
    CLOSED --> [*]
    
    CONNECTED: Start Audio Task<br/>Initialize RTVI
    DISCONNECTED: esp_restart()
    CLOSED: esp_restart()
```

**Key States:**
- `PEER_CONNECTION_CONNECTED`: Starts audio streaming task and RTVI initialization
- `PEER_CONNECTION_DISCONNECTED`: Triggers system restart
- `PEER_CONNECTION_CLOSED`: Triggers system restart

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:44-64]()

### ICE Candidate Handling

#### `pipecat_on_icecandidate_task()`

Processes ICE candidates and performs HTTP signaling for connection establishment.

```mermaid
sequenceDiagram
    participant PC as "PeerConnection"
    participant ICE as "ICE Handler"
    participant HTTP as "HTTP Client"
    participant SERVER as "Signaling Server"
    
    PC->>ICE: "ICE Candidate Generated"
    ICE->>HTTP: "pipecat_http_request()"
    HTTP->>SERVER: "POST SDP Offer"
    SERVER-->>HTTP: "SDP Answer"
    HTTP-->>ICE: "Remote Description"
    ICE->>PC: "peer_connection_set_remote_description()"
```

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:66-73]()

## Data Channel API

### Message Handling

#### `pipecat_ondatachannel_onmessage_task()`

Processes incoming data channel messages and forwards them to the RTVI system.

**Parameters:**
- `char *msg`: Message content
- `size_t len`: Message length  
- `void *userdata`: User data pointer
- `uint16_t sid`: Stream ID

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:26-32]()

#### `pipecat_ondatachannel_onopen_task()`

Creates the RTVI data channel when the data channel connection opens.

**Channel Configuration:**
- **Name**: `"rtvi-ai"`
- **Type**: `DATA_CHANNEL_RELIABLE`
- **Ordered**: `true`
- **Max Retransmits**: `0`

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:34-42]()

## Audio Integration

### Audio Streaming Task

#### `pipecat_send_audio_task()`

Dedicated FreeRTOS task for continuous audio capture and transmission.

```mermaid
graph TB
    subgraph "Audio Streaming Task"
        TASK_START["pipecat_send_audio_task()"]
        INIT_ENCODER["pipecat_init_audio_encoder()"]
        AUDIO_LOOP["Audio Processing Loop"]
        SEND_AUDIO["pipecat_send_audio()"]
        DELAY["vTaskDelay(TICK_INTERVAL)"]
    end
    
    subgraph "Task Configuration"
        STACK_SIZE["Stack: 30000 bytes"]
        PRIORITY["Priority: 7"]
        CORE_AFFINITY["Core: 0"]
        MEMORY_TYPE["Memory: SPIRAM"]
    end
    
    TASK_START --> INIT_ENCODER
    INIT_ENCODER --> AUDIO_LOOP
    AUDIO_LOOP --> SEND_AUDIO
    SEND_AUDIO --> DELAY
    DELAY --> AUDIO_LOOP
```

**Task Properties:**
- **Stack Size**: 30,000 bytes allocated in SPIRAM
- **Priority**: 7 (high priority)
- **Core Affinity**: Core 0
- **Trigger**: Created when peer connection reaches `CONNECTED` state

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:16-23](), [esp32-s3-box-3/src/webrtc.cpp:56-60]()

### Audio Track Callback

The `onaudiotrack` callback in `PeerConfiguration` handles incoming audio data:

```cpp
.onaudiotrack = [](uint8_t *data, size_t size, void *userdata) -> void {
#ifndef LINUX_BUILD
    pipecat_audio_decode(data, size);
#endif
}
```

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:81-85]()

## HTTP Signaling Protocol

### Request Function

#### `pipecat_http_request()`

Handles WebRTC signaling by sending SDP offers and receiving answers via HTTP.

```mermaid
graph TB
    subgraph "HTTP Signaling Flow"
        OFFER_IN["SDP Offer Input"]
        JSON_CREATE["Create JSON Object"]
        HTTP_POST["HTTP POST Request"]
        RESPONSE["Parse JSON Response"]
        ANSWER_OUT["SDP Answer Output"]
    end
    
    subgraph "JSON Structure"
        OFFER_JSON["{<br/>  'sdp': offer,<br/>  'type': 'offer'<br/>}"]
        ANSWER_JSON["{<br/>  'sdp': answer,<br/>  'type': 'answer'<br/>}"]
    end
    
    subgraph "HTTP Configuration"
        URL["PIPECAT_SMALLWEBRTC_URL"]
        METHOD["POST"]
        CONTENT_TYPE["application/json"]
        TIMEOUT["HTTP_TIMEOUT_MS"]
    end
    
    OFFER_IN --> JSON_CREATE
    JSON_CREATE --> HTTP_POST
    HTTP_POST --> RESPONSE
    RESPONSE --> ANSWER_OUT
    
    JSON_CREATE --> OFFER_JSON
    RESPONSE --> ANSWER_JSON
    
    HTTP_POST --> URL
    HTTP_POST --> METHOD
    HTTP_POST --> CONTENT_TYPE
    HTTP_POST --> TIMEOUT
```

**Function Signature:**
```cpp
void pipecat_http_request(char *offer, char *answer)
```

**Parameters:**
- `char *offer`: Input SDP offer string
- `char *answer`: Output buffer for SDP answer (size: `MAX_HTTP_OUTPUT_BUFFER`)

**Sources:** [esp32-s3-box-3/src/http.cpp:73-145]()

### HTTP Event Handler

#### `http_event_handler()`

ESP-IDF HTTP client event handler managing the HTTP request lifecycle.

**Supported Events:**
- `HTTP_EVENT_ON_DATA`: Accumulates response data
- `HTTP_EVENT_ON_FINISH`: Resets output buffer
- `HTTP_EVENT_DISCONNECTED`: Handles connection cleanup
- `HTTP_EVENT_ERROR`: Logs error conditions

**Sources:** [esp32-s3-box-3/src/http.cpp:12-71]()

## Configuration Structures

### PeerConfiguration

The main configuration structure for WebRTC peer connections:

| Field | Value | Description |
|-------|-------|-------------|
| `ice_servers` | `{}` | Empty ICE server list (uses defaults) |
| `audio_codec` | `CODEC_OPUS` | Opus audio codec |
| `video_codec` | `CODEC_NONE` | No video codec |
| `datachannel` | `DATA_CHANNEL_STRING` | String-based data channel |
| `onaudiotrack` | Lambda function | Audio data handler |
| `onvideotrack` | `NULL` | No video handler |
| `on_request_keyframe` | `NULL` | No keyframe handler |
| `user_data` | `NULL` | No user data |

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:76-89]()

## Error Handling

The WebRTC API implements comprehensive error handling:

### System Restart Triggers

The following conditions trigger `esp_restart()`:
- Peer connection creation failure
- Connection state: `PEER_CONNECTION_DISCONNECTED`
- Connection state: `PEER_CONNECTION_CLOSED`
- HTTP request failure or non-200 status
- JSON parsing errors in HTTP responses

### Data Channel Errors

- Data channel creation failure is logged but does not trigger restart
- Missing SDP field in HTTP response triggers restart

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:92-96](), [esp32-s3-box-3/src/http.cpp:113-135]()

## Integration Points

### RTVI Integration

The WebRTC API integrates with the RTVI system through:
- Data channel message forwarding via `pipecat_rtvi_handle_message()`
- RTVI initialization when connection established
- Callback registration via `pipecat_rtvi_callbacks`

### Audio System Integration

Integration with the audio system occurs through:
- Audio encoder initialization: `pipecat_init_audio_encoder()`
- Audio transmission: `pipecat_send_audio()`
- Audio decoding: `pipecat_audio_decode()`

**Sources:** [esp32-s3-box-3/src/webrtc.cpp:17](), [esp32-s3-box-3/src/webrtc.cpp:20](), [esp32-s3-box-3/src/webrtc.cpp:31](), [esp32-s3-box-3/src/webrtc.cpp:61](), [esp32-s3-box-3/src/webrtc.cpp:83]()

---

# Page: Audio API

# Audio API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)
- [esp32-s3-box-3/src/media.cpp](esp32-s3-box-3/src/media.cpp)

</details>



This document covers the audio processing API for the Pipecat ESP32 Client SDK, including audio capture, Opus encoding/decoding, playback, and integration with WebRTC media streaming. For WebRTC-specific audio streaming functions, see [WebRTC API](#4.2). For hardware-level audio configuration, see [Hardware Requirements](#1.2).

## Audio Processing Pipeline

The audio system implements a complete real-time audio processing pipeline optimized for WebRTC communication on ESP32-S3 hardware.

```mermaid
graph TD
    MIC["Microphone Hardware"] --> CAPTURE["esp_codec_dev_read()"]
    CAPTURE --> PCM_IN["PCM Buffer (16-bit, 16kHz)"]
    PCM_IN --> ECHO_CHECK["Echo Cancellation Check"]
    ECHO_CHECK --> OPUS_ENC["opus_encode()"]
    OPUS_ENC --> OPUS_OUT["Opus Encoded Data"]
    OPUS_OUT --> WEBRTC["peer_connection_send_audio()"]
    
    WEBRTC_IN["WebRTC Audio Data"] --> OPUS_DEC["opus_decode()"]
    OPUS_DEC --> PCM_OUT["PCM Buffer (16-bit, 16kHz)"]
    PCM_OUT --> PLAY_CHECK["Audio Playing Detection"]
    PLAY_CHECK --> SPEAKER["esp_codec_dev_write()"]
    SPEAKER --> SPEAKER_HW["Speaker Hardware"]
    
    PLAY_CHECK --> ECHO_FEEDBACK["is_playing flag"]
    ECHO_FEEDBACK --> ECHO_CHECK
```

Sources: [esp32-s3-box-3/src/media.cpp:1-122](), [esp32-s3-box-3/src/main.h:12-16]()

## Core Audio Functions

The audio API provides five main functions for audio processing operations:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `pipecat_init_audio_capture()` | Initialize audio hardware | None |
| `pipecat_init_audio_encoder()` | Initialize Opus encoder | None |
| `pipecat_init_audio_decoder()` | Initialize Opus decoder | None |
| `pipecat_send_audio()` | Capture and send audio | `PeerConnection *peer_connection` |
| `pipecat_audio_decode()` | Decode and play audio | `uint8_t *data, size_t size` |

Sources: [esp32-s3-box-3/src/main.h:12-16]()

## Audio Capture and Hardware Initialization

### Audio Capture Initialization

The `pipecat_init_audio_capture()` function initializes both microphone and speaker codec devices using the ESP32-S3-Box-3 board support package.

```mermaid
graph TD
    INIT["pipecat_init_audio_capture()"] --> MIC_INIT["bsp_audio_codec_microphone_init()"]
    INIT --> SPK_INIT["bsp_audio_codec_speaker_init()"]
    MIC_INIT --> MIC_GAIN["esp_codec_dev_set_in_gain(42.0)"]
    SPK_INIT --> SPK_VOL["esp_codec_dev_set_out_vol(255)"]
    MIC_GAIN --> CONFIG["Sample Rate: 16kHz<br/>Bits: 16<br/>Channels: 1"]
    SPK_VOL --> CONFIG
    CONFIG --> OPEN_MIC["esp_codec_dev_open(mic_codec_dev)"]
    CONFIG --> OPEN_SPK["esp_codec_dev_open(spk_codec_dev)"]
```

The audio configuration uses these parameters:
- Sample rate: 16,000 Hz
- Bit depth: 16 bits per sample
- Channels: 1 (mono)
- Microphone gain: 42.0 dB
- Speaker volume: 255 (maximum)

Sources: [esp32-s3-box-3/src/media.cpp:32-46]()

## Opus Encoding System

### Encoder Initialization

The `pipecat_init_audio_encoder()` function configures the Opus encoder for voice communication:

```mermaid
graph TD
    INIT["pipecat_init_audio_encoder()"] --> CREATE["opus_encoder_create()"]
    CREATE --> ENCODER_INIT["opus_encoder_init()"]
    ENCODER_INIT --> BITRATE["OPUS_SET_BITRATE(30000)"]
    ENCODER_INIT --> COMPLEXITY["OPUS_SET_COMPLEXITY(0)"]
    ENCODER_INIT --> SIGNAL["OPUS_SET_SIGNAL(OPUS_SIGNAL_VOICE)"]
    BITRATE --> BUFFERS["Allocate Buffers"]
    COMPLEXITY --> BUFFERS
    SIGNAL --> BUFFERS
    BUFFERS --> READ_BUF["read_buffer (640 bytes)"]
    BUFFERS --> ENC_BUF["encoder_output_buffer (1276 bytes)"]
```

Encoder configuration:
- Application: `OPUS_APPLICATION_VOIP`
- Bitrate: 30,000 bits/second
- Complexity: 0 (lowest CPU usage)
- Signal type: `OPUS_SIGNAL_VOICE`
- Frame size: 320 samples (20ms at 16kHz)

Sources: [esp32-s3-box-3/src/media.cpp:81-103]()

### Audio Transmission

The `pipecat_send_audio()` function captures audio from the microphone and transmits it via WebRTC:

```mermaid
graph TD
    SEND["pipecat_send_audio()"] --> READ["esp_codec_dev_read(read_buffer)"]
    READ --> ECHO_CHECK["Check is_playing flag"]
    ECHO_CHECK --> SILENCE["memset(read_buffer, 0)"]
    ECHO_CHECK --> ENCODE["opus_encode()"]
    SILENCE --> ENCODE
    ENCODE --> WEBRTC["peer_connection_send_audio()"]
    
    ECHO_CHECK --> DECISION{{"is_playing?"}}
    DECISION -->|"Yes"| SILENCE
    DECISION -->|"No"| ENCODE
```

Sources: [esp32-s3-box-3/src/media.cpp:105-121]()

## Opus Decoding System

### Decoder Initialization

The `pipecat_init_audio_decoder()` function sets up the Opus decoder for incoming audio:

```mermaid
graph TD
    INIT["pipecat_init_audio_decoder()"] --> CREATE["opus_decoder_create()"]
    CREATE --> CHECK["Check decoder_error"]
    CHECK --> BUFFER["malloc(decoder_buffer)"]
    BUFFER --> READY["Decoder Ready"]
    
    CHECK --> ERROR{"decoder_error != OPUS_OK"}
    ERROR -->|"Yes"| FAIL["Print Error Message"]
    ERROR -->|"No"| BUFFER
```

Decoder configuration:
- Sample rate: 16,000 Hz
- Channels: 1 (mono)
- Buffer size: 640 bytes (320 samples)

Sources: [esp32-s3-box-3/src/media.cpp:51-60]()

### Audio Playback

The `pipecat_audio_decode()` function processes incoming audio data and plays it through the speaker:

```mermaid
graph TD
    DECODE["pipecat_audio_decode()"] --> OPUS_DEC["opus_decode()"]
    OPUS_DEC --> CHECK_SIZE{"decoded_size > 0"}
    CHECK_SIZE -->|"Yes"| PLAYING["set_is_playing()"]
    CHECK_SIZE -->|"No"| END["Return"]
    PLAYING --> WRITE["esp_codec_dev_write()"]
    WRITE --> SPEAKER["Audio to Speaker"]
    
    PLAYING --> DETECT["Detect Non-Zero Samples"]
    DETECT --> FLAG["Update is_playing flag"]
```

Sources: [esp32-s3-box-3/src/media.cpp:62-75]()

## Echo Cancellation System

The system implements a simple echo cancellation mechanism to prevent audio feedback:

### Echo Detection

The `set_is_playing()` function analyzes audio samples to detect when the speaker is active:

```mermaid
graph TD
    AUDIO_IN["int16_t *in_buf"] --> LOOP["Loop through samples"]
    LOOP --> CHECK{"Sample != -1, 0, or 1"}
    CHECK -->|"Yes"| SET_TRUE["any_set = true"]
    CHECK -->|"No"| CONTINUE["Next sample"]
    SET_TRUE --> CONTINUE
    CONTINUE --> DONE{"More samples?"}
    DONE -->|"Yes"| LOOP
    DONE -->|"No"| UPDATE["is_playing = any_set"]
```

### Echo Suppression

When audio is being played, the microphone input is silenced:

```mermaid
graph TD
    CAPTURE["Audio Capture"] --> ECHO_CHECK{"is_playing == true"}
    ECHO_CHECK -->|"Yes"| SILENCE["memset(read_buffer, 0)"]
    ECHO_CHECK -->|"No"| ENCODE["Normal Encoding"]
    SILENCE --> ENCODE
    ENCODE --> TRANSMIT["Transmit Audio"]
```

Sources: [esp32-s3-box-3/src/media.cpp:18-27](), [esp32-s3-box-3/src/media.cpp:112-114]()

## Buffer Management

The audio system uses several buffers for different stages of processing:

| Buffer | Size | Purpose | Allocation |
|--------|------|---------|------------|
| `read_buffer` | 640 bytes | Raw PCM capture | `heap_caps_malloc()` |
| `encoder_output_buffer` | 1276 bytes | Encoded Opus data | `malloc()` |
| `decoder_buffer` | 640 bytes | Decoded PCM data | `malloc()` |

Buffer sizes are optimized for:
- PCM data: 320 samples × 2 bytes = 640 bytes
- Opus data: Maximum recommended size = 1276 bytes

Sources: [esp32-s3-box-3/src/media.cpp:12-13](), [esp32-s3-box-3/src/media.cpp:59](), [esp32-s3-box-3/src/media.cpp:100-102]()

## Integration with WebRTC

The audio system integrates with the WebRTC peer connection through two key functions:

### Outgoing Audio
- `pipecat_send_audio()` calls `peer_connection_send_audio()` to transmit encoded audio
- Called periodically from the main WebRTC loop

### Incoming Audio
- `pipecat_audio_decode()` receives audio data from WebRTC callbacks
- Automatically decodes and plays received audio

The audio API operates independently of the WebRTC signaling but relies on the established peer connection for media transport.

Sources: [esp32-s3-box-3/src/media.cpp:119-120](), [esp32-s3-box-3/src/media.cpp:62-75]()

---

# Page: Display API

# Display API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32-s3-box-3/src/main.h](esp32-s3-box-3/src/main.h)
- [esp32-s3-box-3/src/screen.cpp](esp32-s3-box-3/src/screen.cpp)

</details>



The Display API provides screen management and logging functionality for the ESP32-S3-Box-3 device. This API handles the initialization of the LCD display, creates a scrollable logging interface using LVGL, and manages real-time text output for system messages and bot interactions.

This documentation covers the screen management functions and logging system. For information about the underlying hardware configuration, see [Hardware Requirements](#1.2). For details about the LVGL integration and BSP components, see [External Dependencies](#3.1).

## Core Display Functions

The Display API exposes four main functions for screen management and logging operations:

| Function | Purpose |
|----------|---------|
| `pipecat_init_screen()` | Initialize display hardware and create UI elements |
| `pipecat_screen_system_log(const char *text)` | Log system messages with default styling |
| `pipecat_screen_new_log()` | Create new log entry with blue styling |
| `pipecat_screen_log(const char *text)` | Append text to current log entry |

### Display Initialization

The `pipecat_init_screen()` function initializes the display hardware using the ESP-Box BSP and sets up the LVGL-based user interface. The function performs the following operations:

1. Start the display hardware via `bsp_display_start()`
2. Enable backlight with `bsp_display_backlight_on()`
3. Lock the display for configuration
4. Initialize text styles for different log types
5. Create a scrollable log container
6. Launch the screen task for LVGL timer handling

**Function Location**: [esp32-s3-box-3/src/screen.cpp:79-95]()

### Log Management System

The logging system maintains a circular buffer of log entries, with each entry represented as an LVGL label. The system supports up to `MAX_LOG_LINES` (10) concurrent log entries, automatically removing the oldest entries when the limit is exceeded.

**System Configuration**: [esp32-s3-box-3/src/screen.cpp:7-14]()

## Display Architecture

```mermaid
graph TB
    subgraph "Display Hardware Layer"
        BSP["bsp_display_start()"]
        BACKLIGHT["bsp_display_backlight_on()"]
        DISPLAY_LOCK["bsp_display_lock()"]
    end
    
    subgraph "LVGL Layer"
        SCREEN["lv_scr_act()"]
        CONTAINER["log_container"]
        LABELS["log_labels[MAX_LOG_LINES]"]
        STYLES["Text Styles"]
    end
    
    subgraph "Application Layer"
        INIT["pipecat_init_screen()"]
        SYSTEM_LOG["pipecat_screen_system_log()"]
        NEW_LOG["pipecat_screen_new_log()"]
        APPEND_LOG["pipecat_screen_log()"]
    end
    
    subgraph "Task Management"
        SCREEN_TASK["screen_task()"]
        TIMER_HANDLER["lv_timer_handler()"]
    end
    
    BSP --> SCREEN
    BACKLIGHT --> SCREEN
    DISPLAY_LOCK --> SCREEN
    
    SCREEN --> CONTAINER
    CONTAINER --> LABELS
    CONTAINER --> STYLES
    
    INIT --> BSP
    INIT --> BACKLIGHT
    INIT --> DISPLAY_LOCK
    INIT --> SCREEN_TASK
    
    SYSTEM_LOG --> LABELS
    NEW_LOG --> LABELS
    APPEND_LOG --> LABELS
    
    SCREEN_TASK --> TIMER_HANDLER
    TIMER_HANDLER --> LABELS
```

Sources: [esp32-s3-box-3/src/screen.cpp:79-95](), [esp32-s3-box-3/src/main.h:36-41]()

## Log Entry Management

The logging system implements a circular buffer pattern where old log entries are automatically removed when the maximum number of lines is reached. Each log entry is represented as an LVGL label with specific styling.

```mermaid
graph TB
    subgraph "Log Entry Creation Flow"
        CHECK_LIMIT["Check log_line_count >= MAX_LOG_LINES"]
        DELETE_OLDEST["lv_obj_del(log_labels[0])"]
        SHIFT_ARRAY["Shift log_labels array"]
        CREATE_LABEL["create_label()"]
        STORE_REFERENCE["log_labels[log_line_count++]"]
    end
    
    subgraph "Text Styling"
        STYLE_DEFAULT["STYLE_DEFAULT (0x333333)"]
        STYLE_BLUE["STYLE_BLUE (0x3333FF)"]
        STYLE_GREEN["STYLE_GREEN (0x33FF33)"]
    end
    
    subgraph "Log Functions"
        SYSTEM_LOG_FUNC["pipecat_screen_system_log()"]
        NEW_LOG_FUNC["pipecat_screen_new_log()"]
        APPEND_LOG_FUNC["pipecat_screen_log()"]
    end
    
    CHECK_LIMIT --> DELETE_OLDEST
    DELETE_OLDEST --> SHIFT_ARRAY
    SHIFT_ARRAY --> CREATE_LABEL
    CREATE_LABEL --> STORE_REFERENCE
    
    SYSTEM_LOG_FUNC --> STYLE_DEFAULT
    NEW_LOG_FUNC --> STYLE_BLUE
    
    STYLE_DEFAULT --> CREATE_LABEL
    STYLE_BLUE --> CREATE_LABEL
    
    APPEND_LOG_FUNC --> STORE_REFERENCE
```

Sources: [esp32-s3-box-3/src/screen.cpp:56-70](), [esp32-s3-box-3/src/screen.cpp:20-29]()

## LVGL Integration

The display system leverages LVGL v9.3.0 for GUI management, creating a scrollable container with flex layout for log entries. The system uses the following LVGL components:

### Container Configuration

The `create_scrollable_log()` function creates the main container with these properties:
- Full size coverage (`LV_PCT(100)`)
- Vertical scrolling enabled (`LV_DIR_VER`)
- Flex layout with column flow (`LV_FLEX_FLOW_COLUMN`)
- 4-pixel padding between rows

**Implementation**: [esp32-s3-box-3/src/screen.cpp:31-45]()

### Label Management

Individual log entries are created as LVGL labels with these characteristics:
- Full width (`LV_PCT(100)`)
- Text wrapping enabled (`LV_LABEL_LONG_WRAP`)
- Automatic scrolling to view new entries
- Style-based color coding

**Implementation**: [esp32-s3-box-3/src/screen.cpp:47-54]()

## Screen Task Operation

The display system runs a dedicated FreeRTOS task (`screen_task`) that handles LVGL timer operations at 50ms intervals. This task ensures smooth UI updates and proper event processing.

**Task Configuration**:
- Stack size: 8192 bytes
- Priority: 1
- Core affinity: Core 1
- Tick interval: 50ms

**Task Location**: [esp32-s3-box-3/src/screen.cpp:72-77](), [esp32-s3-box-3/src/screen.cpp:92]()

## Memory Management

The logging system implements dynamic memory allocation for text concatenation in `pipecat_screen_log()`. The function:

1. Calculates required buffer size
2. Allocates memory using `malloc()`
3. Concatenates existing and new text
4. Updates the LVGL label
5. Frees the temporary buffer

**Implementation**: [esp32-s3-box-3/src/screen.cpp:114-136]()

## Error Handling

The Display API includes safety checks for:
- NULL container references before log operations
- Memory allocation failures during text concatenation
- Proper cleanup of LVGL objects when removing old log entries

Sources: [esp32-s3-box-3/src/screen.cpp:98-100](), [esp32-s3-box-3/src/screen.cpp:115-117](), [esp32-s3-box-3/src/screen.cpp:124-127]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [LICENSE](LICENSE)

</details>



This document provides comprehensive guidance for developers working on the Pipecat ESP32 Client SDK codebase. It covers development environment setup, coding standards, workflow processes, and contribution guidelines.

For information about the build system and dependencies, see [Build System and Dependencies](#3). For API documentation and usage examples, see [API Reference](#4).

## Development Environment Setup

The development environment requires ESP-IDF v5.4.2 and specific toolchain configurations for ESP32-S3 development. The project supports both hardware-based development on ESP32-S3-Box-3 devices and Linux-based simulation for testing.

### Development Workflow

```mermaid
flowchart TD
    DEV_START["Developer starts work"] --> CLONE_REPO["git clone repository"]
    CLONE_REPO --> SETUP_ENV["Setup ESP-IDF environment"]
    SETUP_ENV --> INIT_SUBMODULES["git submodule update --init --recursive"]
    INIT_SUBMODULES --> CONFIG_ENV["Configure environment variables"]
    CONFIG_ENV --> SELECT_TARGET["idf.py set-target"]
    SELECT_TARGET --> BUILD["idf.py build"]
    BUILD --> FLASH["idf.py flash"]
    FLASH --> MONITOR["idf.py monitor"]
    MONITOR --> CODE_CHANGES["Make code changes"]
    CODE_CHANGES --> FORMAT_CODE["clang-format code"]
    FORMAT_CODE --> BUILD
    CODE_CHANGES --> DEBUG["Debug with GDB"]
    DEBUG --> CODE_CHANGES
    MONITOR --> DEPLOY["Deploy to production"]
```

Sources: [.clang-format:1-10]()

### Target Platform Selection

The development environment supports multiple target platforms with different capabilities:

| Target | Platform | Audio Support | Display Support | WebRTC Support |
|--------|----------|---------------|-----------------|----------------|
| `esp32s3` | ESP32-S3-Box-3 | Full | Full | Full |
| `linux` | Linux Simulation | Limited | None | Full |

### Environment Configuration

Development requires specific environment variables for runtime configuration:

```mermaid
graph TB
    subgraph "Environment Variables"
        WIFI_SSID["WIFI_SSID<br/>WiFi network name"]
        WIFI_PASSWORD["WIFI_PASSWORD<br/>WiFi network password"]
        PIPECAT_URL["PIPECAT_SMALLWEBRTC_URL<br/>WebRTC signaling server"]
    end
    
    subgraph "Configuration Files"
        SDKCONFIG["sdkconfig<br/>ESP-IDF configuration"]
        PARTITIONS["partitions.csv<br/>Flash partition table"]
        CLANG_FORMAT[".clang-format<br/>Code formatting rules"]
    end
    
    subgraph "Build Process"
        CMAKE_CONFIG["CMake configuration"]
        IDF_BUILD["idf.py build"]
        FLASH_FIRMWARE["idf.py flash"]
    end
    
    WIFI_SSID --> CMAKE_CONFIG
    WIFI_PASSWORD --> CMAKE_CONFIG
    PIPECAT_URL --> CMAKE_CONFIG
    
    SDKCONFIG --> IDF_BUILD
    PARTITIONS --> IDF_BUILD
    CMAKE_CONFIG --> IDF_BUILD
    
    IDF_BUILD --> FLASH_FIRMWARE
    CLANG_FORMAT --> CODE_FORMATTING["Code formatting pipeline"]
```

Sources: [.clang-format:1-10]()

## Code Style and Standards

The project enforces consistent code formatting using `clang-format` with Google-based style configuration. All code must be formatted before submission.

### Code Formatting Configuration

The project uses automated code formatting with the following specifications:

```mermaid
graph LR
    subgraph "Code Formatting Pipeline"
        SOURCE_CODE["Source code<br/>.c, .h files"]
        CLANG_FORMAT_TOOL["clang-format tool"]
        FORMATTED_CODE["Formatted code"]
    end
    
    subgraph "Formatting Rules"
        BASE_STYLE["BasedOnStyle: Google"]
        INDENT_WIDTH["IndentWidth: 2"]
        COLUMN_LIMIT["ColumnLimit: 80"]
        POINTER_ALIGN["PointerAlignment: Right"]
        BRACES_STYLE["BreakBeforeBraces: Attach"]
        FUNCTION_STYLE["AllowShortFunctionsOnASingleLine: Empty"]
        IF_STYLE["AllowShortIfStatementsOnASingleLine: false"]
        LOOP_STYLE["AllowShortLoopsOnASingleLine: false"]
    end
    
    SOURCE_CODE --> CLANG_FORMAT_TOOL
    CLANG_FORMAT_TOOL --> FORMATTED_CODE
    
    BASE_STYLE --> CLANG_FORMAT_TOOL
    INDENT_WIDTH --> CLANG_FORMAT_TOOL
    COLUMN_LIMIT --> CLANG_FORMAT_TOOL
    POINTER_ALIGN --> CLANG_FORMAT_TOOL
    BRACES_STYLE --> CLANG_FORMAT_TOOL
    FUNCTION_STYLE --> CLANG_FORMAT_TOOL
    IF_STYLE --> CLANG_FORMAT_TOOL
    LOOP_STYLE --> CLANG_FORMAT_TOOL
```

Sources: [.clang-format:1-10]()

### Formatting Rules Summary

| Rule | Configuration | Description |
|------|---------------|-------------|
| Base Style | `Google` | Uses Google C++ style guide as foundation |
| Indentation | `2 spaces` | All indentation uses 2 spaces |
| Line Length | `80 characters` | Maximum line length limit |
| Pointer Alignment | `Right` | Pointers aligned to the right (`int *ptr`) |
| Brace Style | `Attach` | Opening braces on same line |
| Short Functions | `Empty only` | Only empty functions on single line |
| Short Statements | `false` | No short if statements or loops |

### Code Organization Standards

Development follows these organizational principles:

- **File Naming**: Use lowercase with underscores (`pipecat_webrtc.c`)
- **Function Naming**: Use lowercase with underscores (`pipecat_webrtc_init`)
- **Variable Naming**: Use lowercase with underscores (`webrtc_config`)
- **Constant Naming**: Use uppercase with underscores (`WEBRTC_MAX_PEERS`)
- **Header Guards**: Use `#pragma once` for header file protection

## Development Workflow

### Component Development Process

```mermaid
graph TB
    subgraph "Development Cycle"
        FEATURE_START["Start feature development"]
        MODIFY_CODE["Modify source code"]
        FORMAT_CODE["Run clang-format"]
        BUILD_TEST["Build and test"]
        DEBUG_CYCLE["Debug issues"]
        COMMIT_CHANGES["Commit changes"]
    end
    
    subgraph "Code Quality Gates"
        STYLE_CHECK["Code style validation"]
        BUILD_SUCCESS["Build success"]
        RUNTIME_TEST["Runtime testing"]
        MEMORY_CHECK["Memory usage validation"]
    end
    
    subgraph "Integration Points"
        WEBRTC_INTEGRATION["WebRTC integration test"]
        AUDIO_INTEGRATION["Audio pipeline test"]
        WIFI_INTEGRATION["WiFi connectivity test"]
        DISPLAY_INTEGRATION["Display functionality test"]
    end
    
    FEATURE_START --> MODIFY_CODE
    MODIFY_CODE --> FORMAT_CODE
    FORMAT_CODE --> STYLE_CHECK
    STYLE_CHECK --> BUILD_TEST
    BUILD_TEST --> BUILD_SUCCESS
    BUILD_SUCCESS --> RUNTIME_TEST
    RUNTIME_TEST --> MEMORY_CHECK
    MEMORY_CHECK --> WEBRTC_INTEGRATION
    WEBRTC_INTEGRATION --> AUDIO_INTEGRATION
    AUDIO_INTEGRATION --> WIFI_INTEGRATION
    WIFI_INTEGRATION --> DISPLAY_INTEGRATION
    DISPLAY_INTEGRATION --> COMMIT_CHANGES
    
    BUILD_TEST --> DEBUG_CYCLE
    DEBUG_CYCLE --> MODIFY_CODE
    RUNTIME_TEST --> DEBUG_CYCLE
```

Sources: [.clang-format:1-10]()

### Testing and Debugging

The development process includes comprehensive testing at multiple levels:

- **Unit Testing**: Component-level function testing
- **Integration Testing**: Cross-component interaction testing
- **Hardware Testing**: ESP32-S3-Box-3 device validation
- **Simulation Testing**: Linux-based simulation validation

### Memory Management

ESP32-S3 development requires careful memory management:

- **PSRAM Usage**: Utilize PSRAM for large buffers and audio processing
- **Stack Monitoring**: Monitor task stack usage to prevent overflow
- **Heap Tracking**: Track dynamic memory allocation and deallocation
- **Memory Leaks**: Use ESP-IDF memory debugging tools

## Contribution Guidelines

### Code Review Process

All code changes must undergo review before integration:

1. **Formatting Validation**: Code must pass `clang-format` checks
2. **Build Validation**: Code must build successfully for all targets
3. **Functional Testing**: Changes must pass functional tests
4. **Performance Testing**: Changes must not degrade performance
5. **Documentation**: Changes must include appropriate documentation

### Debugging Tools and Techniques

```mermaid
graph TB
    subgraph "Debugging Tools"
        GDB_DEBUG["GDB debugging<br/>idf.py gdb"]
        MONITOR_LOGS["Serial monitor<br/>idf.py monitor"]
        CORE_DUMP["Core dump analysis<br/>idf.py coredump-info"]
        MEMORY_DEBUG["Memory debugging<br/>CONFIG_HEAP_TRACING"]
    end
    
    subgraph "Debugging Targets"
        ESP32_DEBUG["ESP32-S3 hardware debugging"]
        LINUX_DEBUG["Linux simulation debugging"]
        REMOTE_DEBUG["Remote debugging via JTAG"]
    end
    
    subgraph "Debug Information"
        STACK_TRACE["Stack trace analysis"]
        MEMORY_USAGE["Memory usage tracking"]
        TASK_MONITORING["Task state monitoring"]
        NETWORK_ANALYSIS["Network traffic analysis"]
    end
    
    GDB_DEBUG --> ESP32_DEBUG
    GDB_DEBUG --> LINUX_DEBUG
    MONITOR_LOGS --> ESP32_DEBUG
    CORE_DUMP --> ESP32_DEBUG
    MEMORY_DEBUG --> ESP32_DEBUG
    REMOTE_DEBUG --> ESP32_DEBUG
    
    ESP32_DEBUG --> STACK_TRACE
    ESP32_DEBUG --> MEMORY_USAGE
    ESP32_DEBUG --> TASK_MONITORING
    ESP32_DEBUG --> NETWORK_ANALYSIS
```

Sources: [.clang-format:1-10]()

## License and Legal Information

The Pipecat ESP32 Client SDK is distributed under the MIT License, providing broad permissions for use, modification, and distribution.

### License Terms

The project is licensed under the MIT License with the following key provisions:

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Permitted for commercial applications |
| **Modification** | Source code may be modified |
| **Distribution** | May be distributed in original or modified form |
| **Private Use** | Permitted for private/internal use |
| **Patent Use** | No explicit patent grant |

### Copyright Notice

The software includes copyright notices from multiple contributors:

- **Daily (2025)**: Primary copyright holder
- **OpenAI (2024)**: Contributing copyright holder

### License Compliance

When using or distributing the software:

1. **Include License**: The MIT license text must be included
2. **Copyright Notice**: Original copyright notices must be preserved
3. **Attribution**: Proper attribution to copyright holders required
4. **No Warranty**: Software is provided "as is" without warranty

### Legal Considerations

```mermaid
graph LR
    subgraph "License Requirements"
        INCLUDE_LICENSE["Include MIT license text"]
        PRESERVE_COPYRIGHT["Preserve copyright notices"]
        PROVIDE_ATTRIBUTION["Provide proper attribution"]
    end
    
    subgraph "Usage Permissions"
        COMMERCIAL_USE["Commercial use permitted"]
        MODIFY_CODE["Modification permitted"]
        DISTRIBUTE["Distribution permitted"]
        PRIVATE_USE["Private use permitted"]
    end
    
    subgraph "Legal Protections"
        NO_WARRANTY["No warranty provided"]
        LIABILITY_LIMIT["Limited liability"]
        AS_IS_BASIS["Provided as-is"]
    end
    
    INCLUDE_LICENSE --> COMMERCIAL_USE
    PRESERVE_COPYRIGHT --> MODIFY_CODE
    PROVIDE_ATTRIBUTION --> DISTRIBUTE
    
    COMMERCIAL_USE --> NO_WARRANTY
    MODIFY_CODE --> LIABILITY_LIMIT
    DISTRIBUTE --> AS_IS_BASIS
    PRIVATE_USE --> AS_IS_BASIS
```

Sources: [LICENSE:1-11]()

The complete license text is available in the project repository and must be included with any distribution of the software or derivative works.

---

# Page: Code Style and Formatting

# Code Style and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [esp32-s3-box-3/src/CMakeLists.txt](esp32-s3-box-3/src/CMakeLists.txt)

</details>



This document covers the automated code formatting standards and configuration used in the Pipecat ESP32 Client SDK. It explains the clang-format setup, style rules, and integration with the development workflow.

For information about the overall development workflow and contribution guidelines, this page focuses specifically on code formatting and style enforcement. The build system configuration is covered in detail in [Build System and Dependencies](#3).

## Automated Formatting Configuration

The project uses `clang-format` for automated code formatting with a configuration based on the Google C++ Style Guide. The formatting rules are defined in the `.clang-format` file at the project root.

### Core Formatting Rules

The formatting configuration establishes the following key parameters:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `BasedOnStyle` | Google | Uses Google C++ style as foundation |
| `IndentWidth` | 2 | Two-space indentation |
| `ColumnLimit` | 80 | Maximum line length |
| `BreakBeforeBraces` | Attach | Opening braces on same line |
| `PointerAlignment` | Right | Pointer asterisks align right |

**Clang-Format Configuration Overview**
```mermaid
graph TD
    ClangFormat[".clang-format"] --> GoogleBase["BasedOnStyle: Google"]
    ClangFormat --> IndentRule["IndentWidth: 2"]
    ClangFormat --> LineLimit["ColumnLimit: 80"]
    ClangFormat --> BraceStyle["BreakBeforeBraces: Attach"]
    ClangFormat --> PointerStyle["PointerAlignment: Right"]
    ClangFormat --> ShortFunctions["AllowShortFunctionsOnASingleLine: Empty"]
    ClangFormat --> ShortIf["AllowShortIfStatementsOnASingleLine: false"]
    ClangFormat --> ShortLoops["AllowShortLoopsOnASingleLine: false"]
    ClangFormat --> PointerDerive["DerivePointerAlignment: false"]
    
    GoogleBase --> BaseRules["Google C++ Style Foundation"]
    IndentRule --> CodeStructure["Consistent Code Structure"]
    LineLimit --> Readability["Enhanced Code Readability"]
    BraceStyle --> CompactLayout["Compact Brace Layout"]
    PointerStyle --> PointerConsistency["Consistent Pointer Declarations"]
```

Sources: [.clang-format:1-10]()

### Function and Control Structure Formatting

The configuration enforces specific rules for function and control structure formatting:

- `AllowShortFunctionsOnASingleLine: Empty` - Only empty functions on single line
- `AllowShortIfStatementsOnASingleLine: false` - Multi-line if statements required
- `AllowShortLoopsOnASingleLine: false` - Multi-line loop structures required

These rules ensure consistent vertical spacing and readability across the codebase, particularly important for embedded systems code where clarity is crucial.

Sources: [.clang-format:4-6]()

## Build System Integration

The build system includes specific compiler warning configurations for external dependencies to maintain code quality while accommodating third-party libraries.

### Compiler Warning Suppressions

The CMake configuration applies targeted warning suppressions for specific external libraries:

**Build System Warning Management**
```mermaid
graph TB
    CMakeLists["CMakeLists.txt"] --> PeerLib["peer library"]
    CMakeLists --> SrtpLib["srtp library"]
    CMakeLists --> OpusLib["esp-libopus library"]
    
    PeerLib --> RestrictWarn["-Wno-error=restrict"]
    PeerLib --> StringTruncWarn["-Wno-error=stringop-truncation"]
    
    SrtpLib --> PointerWarn["-Wno-error=incompatible-pointer-types"]
    
    OpusLib --> UninitWarn["-Wno-error=maybe-uninitialized"]
    OpusLib --> OverreadWarn["-Wno-error=stringop-overread"]
    
    RestrictWarn --> PeerCompilation["Clean peer compilation"]
    StringTruncWarn --> PeerCompilation
    PointerWarn --> SrtpCompilation["Clean srtp compilation"]
    UninitWarn --> OpusCompilation["Clean opus compilation"]
    OverreadWarn --> OpusCompilation
```

The warning suppressions are applied using `target_compile_options()` for each specific library component:

- `peer` library: Suppresses `restrict` and `stringop-truncation` warnings
- `srtp` library: Suppresses `incompatible-pointer-types` warnings  
- `esp-libopus` library: Suppresses `maybe-uninitialized` and `stringop-overread` warnings

Sources: [esp32-s3-box-3/src/CMakeLists.txt:13-23]()

## Development Workflow Integration

The code formatting system integrates with the development workflow through several mechanisms:

### Source File Organization

The build system organizes source files into common and platform-specific categories:

- `COMMON_SRC`: Core files used across all platforms (`webrtc.cpp`, `main.cpp`, `http.cpp`)
- Platform-specific files: Additional files for ESP32 hardware (`wifi.cpp`, `media.cpp`, `rtvi.cpp`, `rtvi_callbacks.cpp`, `screen.cpp`)

**Source File Categorization**
```mermaid
graph LR
    SourceFiles["Source Files"] --> CommonSrc["COMMON_SRC"]
    SourceFiles --> PlatformSrc["Platform-Specific"]
    
    CommonSrc --> webrtc_cpp["webrtc.cpp"]
    CommonSrc --> main_cpp["main.cpp"]
    CommonSrc --> http_cpp["http.cpp"]
    
    PlatformSrc --> wifi_cpp["wifi.cpp"]
    PlatformSrc --> media_cpp["media.cpp"]
    PlatformSrc --> rtvi_cpp["rtvi.cpp"]
    PlatformSrc --> rtvi_callbacks_cpp["rtvi_callbacks.cpp"]
    PlatformSrc --> screen_cpp["screen.cpp"]
    
    webrtc_cpp --> LinuxBuild["Linux Build"]
    main_cpp --> LinuxBuild
    http_cpp --> LinuxBuild
    
    wifi_cpp --> ESP32Build["ESP32 Build"]
    media_cpp --> ESP32Build
    rtvi_cpp --> ESP32Build
    rtvi_callbacks_cpp --> ESP32Build
    screen_cpp --> ESP32Build
    
    LinuxBuild --> LinuxTarget["Linux Target"]
    ESP32Build --> ESP32Target["ESP32 Target"]
```

Sources: [esp32-s3-box-3/src/CMakeLists.txt:1-11]()

### Formatting Enforcement

The `.clang-format` configuration ensures consistent formatting across all source files by:

1. **Indentation Consistency**: Two-space indentation for all code blocks
2. **Line Length Control**: 80-character line limit for readability
3. **Brace Style Uniformity**: Attached braces for compact, consistent layout
4. **Pointer Declaration Standards**: Right-aligned pointer asterisks
5. **Function Layout Rules**: Structured approach to function declarations

The configuration file applies these rules automatically when `clang-format` is run on the codebase, ensuring consistency across all contributors and development environments.

Sources: [.clang-format:1-10]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms, legal considerations, and compliance requirements for the Pipecat ESP32 Client SDK. It covers the main project license, third-party dependencies, and legal obligations for developers using or distributing the SDK.

For build system and dependency management details, see [Build System and Dependencies](#3). For development workflow and contribution guidelines, see [Development Guide](#5).

## Project License

The Pipecat ESP32 Client SDK is licensed under the MIT License, which provides broad permissions for use, modification, and distribution.

### License Terms

The project is released under the MIT License with the following copyright holders:

```
Copyright (c) 2025 Daily
Copyright (c) 2024 OpenAI
```

The MIT License grants the following permissions:
- **Use**: Commercial and non-commercial use
- **Modify**: Modification and derivative works
- **Distribute**: Distribution of original and modified versions
- **Sublicense**: Sublicensing under different terms
- **Sell**: Sale of copies or substantial portions

### License Obligations

Users must include the copyright notice and license text in all copies or substantial portions of the software. The software is provided "as is" without warranty of any kind.

**Sources:** [LICENSE:1-11]()

## Third-Party Dependencies

The SDK incorporates multiple third-party libraries and frameworks, each with their own licensing requirements that must be respected.

### License Dependency Tree

```mermaid
graph TB
    SDK["Pipecat ESP32 SDK<br/>MIT License"]
    
    subgraph "ESP-IDF Framework"
        ESP_IDF["ESP-IDF v5.4.2<br/>Apache 2.0"]
        MBEDTLS["mbedtls<br/>Apache 2.0"]
        WIFI_COMP["esp_wifi<br/>Apache 2.0"]
        HTTP_CLIENT["esp_http_client<br/>Apache 2.0"]
        NETIF["esp_netif<br/>Apache 2.0"]
    end
    
    subgraph "WebRTC and Media"
        LIBPEER["libpeer<br/>WebRTC Library"]
        OPUS["esp-libopus<br/>BSD-3-Clause"]
        SRTP["srtp<br/>BSD-3-Clause"]
    end
    
    subgraph "Board Support"
        BSP["ESP32-S3-Box-3 BSP<br/>Apache 2.0"]
        LVGL["LVGL v9.3.0<br/>MIT License"]
    end
    
    SDK --> ESP_IDF
    SDK --> LIBPEER
    SDK --> OPUS
    SDK --> SRTP
    SDK --> BSP
    
    ESP_IDF --> MBEDTLS
    ESP_IDF --> WIFI_COMP
    ESP_IDF --> HTTP_CLIENT
    ESP_IDF --> NETIF
    
    BSP --> LVGL
    
    style SDK fill:#f9f9f9
    style ESP_IDF fill:#f0f0f0
    style LIBPEER fill:#f0f0f0
    style BSP fill:#f0f0f0
```

### Key Dependencies and Licenses

| Component | License | Copyright Holder | Requirements |
|-----------|---------|------------------|--------------|
| ESP-IDF Framework | Apache 2.0 | Espressif Systems | Include license notice |
| libpeer | Custom/BSD | Various | Check submodule license |
| esp-libopus | BSD-3-Clause | Xiph.Org Foundation | Include license notice |
| srtp | BSD-3-Clause | Cisco Systems | Include license notice |
| LVGL | MIT | LVGL LLC | Include license notice |
| mbedtls | Apache 2.0 | Arm Limited | Include license notice |

**Sources:** [README.md:24-25]()

## Legal Compliance Workflow

```mermaid
graph TB
    START["Development Start"]
    
    subgraph "License Review"
        REVIEW_MAIN["Review Main License<br/>MIT License"]
        REVIEW_DEPS["Review Dependencies<br/>Git Submodules"]
        CHECK_COMPAT["Check License Compatibility"]
    end
    
    subgraph "Distribution Requirements"
        INCLUDE_NOTICES["Include Copyright Notices"]
        BUNDLE_LICENSES["Bundle License Files"]
        ATTRIBUTION["Prepare Attribution"]
    end
    
    subgraph "Compliance Verification"
        VERIFY_NOTICES["Verify All Notices Included"]
        TEST_COMPLIANCE["Test Distribution Package"]
        LEGAL_REVIEW["Legal Review if Commercial"]
    end
    
    DISTRIBUTE["Distribute Software"]
    
    START --> REVIEW_MAIN
    REVIEW_MAIN --> REVIEW_DEPS
    REVIEW_DEPS --> CHECK_COMPAT
    CHECK_COMPAT --> INCLUDE_NOTICES
    INCLUDE_NOTICES --> BUNDLE_LICENSES
    BUNDLE_LICENSES --> ATTRIBUTION
    ATTRIBUTION --> VERIFY_NOTICES
    VERIFY_NOTICES --> TEST_COMPLIANCE
    TEST_COMPLIANCE --> LEGAL_REVIEW
    LEGAL_REVIEW --> DISTRIBUTE
    
    style START fill:#f9f9f9
    style DISTRIBUTE fill:#f9f9f9
```

**Sources:** [LICENSE:1-11]()

## Usage Considerations

### Commercial Use

The MIT License permits commercial use of the SDK without royalty payments. However, users should:

1. **Include License Text**: All distributions must include the original license text
2. **Preserve Copyright**: Maintain copyright notices for the SDK and dependencies
3. **Review Dependencies**: Ensure all third-party licenses are compatible with intended use
4. **Consider Patents**: Some dependencies may have patent implications

### Embedded Device Distribution

When distributing firmware containing the SDK:

1. **License Bundling**: Include all relevant license files in documentation
2. **Source Code Availability**: Some dependencies may require source code availability
3. **Attribution Display**: Consider displaying attributions in device interface
4. **Compliance Documentation**: Maintain records of license compliance

### Development and Modification

Developers modifying the SDK should:

1. **Preserve Headers**: Maintain existing copyright headers in modified files
2. **Document Changes**: Track modifications for license compliance
3. **Contribution Guidelines**: Follow project contribution requirements
4. **License Compatibility**: Ensure new dependencies are license-compatible

**Sources:** [LICENSE:6-10]()

## Compliance Checklist

### Pre-Distribution Verification

- [ ] MIT license text included in distribution
- [ ] Copyright notices preserved for all components
- [ ] Third-party license files bundled
- [ ] Attribution documentation prepared
- [ ] Source code availability requirements met (if applicable)
- [ ] Patent considerations reviewed
- [ ] Legal review completed (for commercial distributions)

### File Locations

The main license file is located at:
- [LICENSE:1-11]() - Main MIT license text

Dependencies maintain their own license files within their respective submodule directories.

**Sources:** [LICENSE:1-11]()

## Legal Disclaimers

### Warranty and Liability

The SDK is provided "as is" without warranty of any kind. Users assume all risks associated with its use. The copyright holders disclaim all liability for damages arising from the software's use.

### Export Control

Users should verify compliance with applicable export control laws when distributing the SDK internationally, particularly given the cryptographic components (mbedtls, srtp) included in the dependencies.

### Trademark Considerations

"Pipecat" and related trademarks belong to their respective owners. Users should respect trademark rights in their own distributions and marketing materials.

**Sources:** [LICENSE:10-11]()