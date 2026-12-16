<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 4 Audio System · fetched 2026-11-25 -->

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

