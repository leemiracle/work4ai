<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-esp32 · page 1 Overview · fetched 2026-11-25 -->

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

