<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-esp32 · page 2 System Architecture · fetched 2026-11-25 -->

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

