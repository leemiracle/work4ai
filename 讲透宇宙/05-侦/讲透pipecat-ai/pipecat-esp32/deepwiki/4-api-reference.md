<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-esp32 · page 4 API Reference · fetched 2026-11-25 -->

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

