<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 4 Agent Examples · fetched 2026-11-19 -->

# Agent Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ai_agents/agents/examples/demo/tenapp/property.json](ai_agents/agents/examples/demo/tenapp/property.json)
- [ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/config.py](ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/config.py)
- [ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/property.json](ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/property.json)
- [docs/README-CN.md](docs/README-CN.md)
- [docs/README-ES.md](docs/README-ES.md)
- [docs/README-FR.md](docs/README-FR.md)
- [docs/README-IT.md](docs/README-IT.md)
- [docs/README-JP.md](docs/README-JP.md)
- [docs/README-KR.md](docs/README-KR.md)

</details>



## Purpose and Scope

This document showcases the pre-built agent examples that demonstrate TEN Framework capabilities. Agent examples are complete, runnable applications composed of multiple extensions wired together through graph configurations. Each example illustrates different use cases, architectural patterns, and extension compositions for building real-time multimodal conversational AI agents.

For information about developing custom extensions, see [Extension Development](#6). For details on the graph configuration system, see [Graph System](#3.2). For deployment options, see [Agent Deployment](#4.4).

## Agent Example Catalog

The TEN Framework provides several categories of agent examples, each demonstrating different capabilities and architectural patterns:

```mermaid
graph TB
    subgraph "Voice Assistant Examples"
        VA1["voice-assistant<br/>(Traditional Cascade)"]
        VA2["voice-assistant-realtime<br/>(Gemini V2V)"]
        VA3["voice-assistant-with-memory"]
        VA4["voice-assistant-with-ten-vad"]
        VA5["voice-assistant-with-turn-detection"]
    end
    
    subgraph "Specialized Examples"
        SP1["doodler<br/>(Creative Sketching)"]
        SP2["speaker-diarization<br/>(Who Likes What)"]
        SP3["voice-assistant-live2d<br/>(Lip Sync Avatars)"]
        SP4["voice-assistant-sip-twilio<br/>(Phone Calls)"]
        SP5["transcription<br/>(Audio-to-Text)"]
    end
    
    subgraph "Hardware Integration"
        HW1["ESP32-S3 Korvo V3<br/>(Embedded Device)"]
    end
    
    subgraph "Network Transport"
        NT1["websocket-example<br/>(WebSocket Transport)"]
    end
    
    VA1 --> CORE["Core Components:<br/>STT, LLM, TTS, RTC"]
    VA2 --> CORE
    SP1 --> CORE
    SP2 --> CORE
    SP3 --> CORE
    SP4 --> CORE
    SP5 --> CORE
    HW1 --> CORE
    NT1 --> CORE
    
    style CORE fill:#f9f9f9
```

**Sources**: [README.md:76-170]()

## Voice Assistant Architecture Patterns

Voice assistant examples demonstrate two primary architectural patterns: traditional cascade and realtime voice-to-voice.

### Traditional Cascade Pattern

The traditional cascade pattern chains separate STT, LLM, and TTS extensions in sequence. This is the most flexible pattern, allowing mix-and-match of different service providers.

```mermaid
graph LR
    subgraph "Input Processing"
        RTC["agora_rtc"]
        ADAPTER["streamid_adapter"]
        STT["azure_asr_python<br/>soniox_asr_python<br/>deepgram_asr_python"]
    end
    
    subgraph "Control Layer"
        CONTROL["main_cascade_python"]
        COLLECTOR["message_collector2"]
    end
    
    subgraph "Intelligence"
        LLM["openai_llm2_python<br/>Model Options:<br/>• OpenAI GPT<br/>• Grok<br/>• Llama<br/>• Qwen<br/>• DeepSeek"]
        TOOLS["weatherapi_tool_python<br/>custom tools"]
    end
    
    subgraph "Output Processing"
        TTS["azure_tts_python<br/>elevenlabs_tts_python<br/>minimax_tts_websocket_python"]
    end
    
    RTC -->|"pcm_frame"| ADAPTER
    ADAPTER -->|"pcm_frame"| STT
    STT -->|"asr_result (data)"| CONTROL
    CONTROL -->|"text (cmd)"| LLM
    TOOLS -->|"tool_register (cmd)"| CONTROL
    LLM -->|"text_chunk (data)"| TTS
    TTS -->|"pcm_frame"| RTC
    CONTROL -->|"orchestration"| COLLECTOR
    COLLECTOR -->|"data"| RTC
```

**Configuration Example**: The `grok4` predefined graph in [ai_agents/agents/examples/demo/tenapp/property.json:3-184]() demonstrates this pattern with Grok LLM.

**Key Components**:
- **agora_rtc**: Handles bidirectional audio streaming via Agora RTC protocol
- **streamid_adapter**: Routes audio frames to correct stream IDs
- **main_cascade_python**: Orchestrates the cascade flow, manages turn-taking
- **message_collector2**: Aggregates transcription results for UI display

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:3-184](), [README.md:80-85]()

### Realtime Voice-to-Voice Pattern

The realtime V2V pattern uses a single MLLM extension that handles audio input and output directly, eliminating separate STT/TTS stages for lower latency.

```mermaid
graph LR
    subgraph "Audio I/O"
        RTC["agora_rtc"]
        ADAPTER["streamid_adapter"]
    end
    
    subgraph "Control"
        CONTROL["main_realtime_python"]
        COLLECTOR["message_collector2"]
    end
    
    subgraph "Realtime MLLM"
        V2V["gemini_mllm_python<br/>openai_realtime_python<br/><br/>Capabilities:<br/>• Native audio I/O<br/>• Server-side VAD<br/>• Transcription<br/>• Tool calling"]
        TOOLS["weatherapi_tool_python"]
    end
    
    RTC -->|"pcm_frame (16kHz)"| ADAPTER
    ADAPTER -->|"pcm_frame"| V2V
    V2V -->|"pcm_frame (24kHz)"| RTC
    V2V <-->|"function calls"| CONTROL
    TOOLS -->|"tool_register"| CONTROL
    V2V -->|"transcripts (data)"| COLLECTOR
    COLLECTOR -->|"data"| RTC
```

**Configuration Example**: The `va_gemini_v2v` predefined graph in [ai_agents/agents/examples/demo/tenapp/property.json:734-910]() demonstrates this pattern.

**Key Differences**:
- No separate STT or TTS extensions
- `gemini_mllm_python` handles audio directly via `send_audio()` and outputs PCM frames
- Lower latency due to single-stage processing
- Server-side VAD and transcription built into MLLM
- `main_realtime_python` control extension specialized for realtime protocols

**Sample Rate Handling**: Note the asymmetric sample rates - input at 16kHz (microphone standard) and output at 24kHz (Gemini native rate). The extension configuration shows this in [ai_agents/agents/ten_packages/extension/gemini_mllm_python/property.json:15-16]().

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:734-910](), [ai_agents/agents/ten_packages/extension/gemini_mllm_python/extension.py:195-199]()

## Predefined Graph Configurations

Agent examples are defined through `predefined_graphs` in the `property.json` file. Each graph specifies the complete topology of nodes (extensions) and their connections.

### Graph Structure

```mermaid
graph TB
    PROPERTY["property.json"]
    
    subgraph "ten.predefined_graphs[]"
        GRAPH["graph object"]
        
        subgraph "graph.nodes[]"
            NODE1["node 1"]
            NODE2["node 2"]
            NODE3["node N"]
        end
        
        subgraph "graph.connections[]"
            CONN1["connection 1"]
            CONN2["connection 2"]
        end
    end
    
    PROPERTY --> GRAPH
    GRAPH --> NODE1
    GRAPH --> NODE2
    GRAPH --> NODE3
    GRAPH --> CONN1
    GRAPH --> CONN2
    
    NODE1 -.->|"type: extension<br/>name: agora_rtc<br/>addon: agora_rtc<br/>property: {...}"| EXT1["Extension Instance"]
    
    CONN1 -.->|"extension: agora_rtc<br/>audio_frame: [{name, source/dest}]<br/>data: [{name, source/dest}]<br/>cmd: [{names, source/dest}]"| FLOW["Message Flow"]
```

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:1-910]()

### Node Definition

Each node in the graph represents an extension instance:

| Property | Description | Example |
|----------|-------------|---------|
| `type` | Always `"extension"` for extension nodes | `"extension"` |
| `name` | Unique identifier within the graph | `"stt"`, `"llm"`, `"tts"` |
| `addon` | Extension package name | `"azure_asr_python"` |
| `extension_group` | Logical grouping for management | `"stt"`, `"chatgpt"`, `"default"` |
| `property` | Extension-specific configuration | `{"api_key": "...", "model": "..."}` |

**Example from Grok4 Graph**:
```json
{
  "type": "extension",
  "name": "llm",
  "addon": "openai_llm2_python",
  "extension_group": "chatgpt",
  "property": {
    "api_key": "${env:GROK_API_KEY}",
    "base_url": "https://api.x.ai/v1/",
    "max_tokens": 512,
    "model": "grok-4-0709",
    "prompt": "..."
  }
}
```

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:44-56]()

### Connection Definition

Connections define message flow between extensions. Each connection specifies:
- **extension**: Target extension that receives messages
- **cmd**: Command message routes (e.g., `on_user_joined`, `tool_register`)
- **data**: Data message routes (e.g., `asr_result`, `text_chunk`)
- **audio_frame**: Audio frame routes with direction (source/dest)
- **video_frame**: Video frame routes (for video-enabled agents)

**Example Audio Frame Flow**:
```json
{
  "extension": "agora_rtc",
  "audio_frame": [
    {
      "name": "pcm_frame",
      "dest": [{"extension": "streamid_adapter"}]
    },
    {
      "name": "pcm_frame",
      "source": [{"extension": "tts"}]
    }
  ]
}
```

This configuration specifies that `agora_rtc` sends PCM frames to `streamid_adapter` and receives PCM frames from `tts`.

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:107-183]()

## Available Agent Examples

### voice-assistant (Traditional Cascade)

**Location**: [ai_agents/agents/examples/voice-assistant]()

**Description**: Low-latency voice assistant supporting both RTC and WebSocket connections. Uses traditional cascade architecture with separate STT, LLM, and TTS providers.

**Extension Composition**:
- **RTC**: `agora_rtc` for real-time communication
- **STT Options**: `azure_asr_python`, `deepgram_asr_python`, `soniox_asr_python`, `bytedance_llm_based_asr`
- **LLM Options**: `openai_llm2_python` (supports OpenAI, Grok, Groq, DeepSeek, Qwen, etc.)
- **TTS Options**: `azure_tts_python`, `elevenlabs_tts_python`, `minimax_tts_websocket_python`, `cosy_tts_python`
- **Control**: `main_cascade_python`
- **Utilities**: `message_collector2`, `weatherapi_tool_python`, `streamid_adapter`

**Key Features**:
- Mix-and-match any STT/LLM/TTS provider
- Function calling / tool use via `weatherapi_tool_python`
- Transcription collection via `message_collector2`
- Environment variable configuration for API keys

**Sources**: [README.md:80-85](), [ai_agents/agents/examples/demo/tenapp/property.json:3-184]()

### voice-assistant-realtime (Gemini V2V)

**Location**: [ai_agents/agents/examples/voice-assistant-realtime]()

**Description**: Speech-to-speech voice assistant using Google Gemini's native audio capabilities for lowest latency. Single-stage processing eliminates STT/TTS conversion overhead.

**Extension Composition**:
- **RTC**: `agora_rtc`
- **MLLM**: `gemini_mllm_python` (handles audio I/O, VAD, transcription)
- **Control**: `main_realtime_python`
- **Utilities**: `message_collector2`, `weatherapi_tool_python`, `streamid_adapter`

**Configuration Parameters** ([ai_agents/agents/ten_packages/extension/gemini_mllm_python/property.json]()):
- `model`: `"gemini-2.5-flash-native-audio-preview-09-2025"`
- `voice`: Voice selection (Puck, Charon, Kore, Fenrir, Aoede, Orus, Zephyr)
- `server_vad`: Server-side voice activity detection
- `transcribe_user`, `transcribe_agent`: Transcription controls
- `affective_dialog`: Emotional expression in responses
- `proactive_audio`: Agent can initiate conversation
- `turn_coverage`: `"all_input"` or `"only_activity"`
- `greeting`: Initial greeting message

**Architecture Notes**:
- Input audio at 16kHz, output at 24kHz (Gemini native rates)
- WebSocket-based streaming to Gemini Live API
- Function calling integrated into realtime session
- Server-side VAD eliminates need for separate VAD extension

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:734-910](), [ai_agents/agents/ten_packages/extension/gemini_mllm_python/extension.py:60-116]()

### doodler

**Location**: [ai_agents/agents/examples/doodler]()

**Description**: Creative sketching application that converts spoken or typed prompts into simple hand-drawn sketches with crayon palette and real-time drawing animation.

**Use Case**: Demonstrates integration of conversational AI with creative output. Shows how LLM responses can trigger visual rendering in addition to voice output.

**Sources**: [README.md:94-99]()

### speaker-diarization

**Location**: [ai_agents/agents/examples/speaker-diarization]()

**Description**: Real-time speaker detection and labeling system. The "Who Likes What" game demonstrates an interactive use case where the system tracks which speaker said what.

**Key Extensions**:
- ASR with diarization capabilities (e.g., Speechmatics)
- Speaker identification and tracking
- Real-time labeling of speaker segments

**Use Case**: Multi-party conversations, meeting transcription, interview analysis.

**Sources**: [README.md:107-111]()

### voice-assistant-live2d (Lip Sync Avatars)

**Location**: [ai_agents/agents/examples/voice-assistant-live2d]()

**Description**: Voice assistant with animated avatar featuring lip synchronization. Main demo character is Kei (anime style with Live2D). Also supports realistic avatars from Trulience, HeyGen, and Tavus.

**Key Features**:
- Real-time lip sync driven by TTS phoneme timing
- Multiple avatar vendor integration
- Live2D animation engine for anime-style characters
- Motion capture for realistic avatar providers

**Use Case**: Customer service kiosks, virtual influencers, entertainment applications.

**Sources**: [README.md:120-125]()

### voice-assistant-sip-twilio

**Location**: [ai_agents/agents/examples/voice-assistant-sip-twilio]()

**Description**: SIP extension enabling phone calls powered by TEN. Integrates with telephony networks for voice agent access via traditional phone systems.

**Key Components**:
- SIP protocol extension
- Twilio integration for phone number routing
- Audio codec conversion (phone codecs ↔ PCM)

**Use Case**: Call center automation, IVR systems, phone-based customer support.

**Sources**: [README.md:134-138]()

### transcription

**Location**: [ai_agents/agents/examples/transcription]()

**Description**: Multi-language audio-to-text transcription tool. Focused example demonstrating ASR capabilities without LLM or TTS components.

**Extension Composition**:
- **RTC**: `agora_rtc` or WebSocket input
- **ASR**: Any STT extension (Azure, Deepgram, Soniox, Bytedance)
- **Display**: `message_collector2` for transcript aggregation

**Use Case**: Meeting transcription, lecture notes, podcast transcription, accessibility.

**Sources**: [README.md:147-151]()

### ESP32-S3 Korvo V3 Integration

**Location**: [ai_agents/esp32-client]()

**Description**: Hardware integration example running TEN agent on Espressif ESP32-S3 Korvo V3 development board. Demonstrates embedding LLM-powered communication in IoT devices.

**Architecture**:
- ESP32 client handles local audio capture and playback
- Network connectivity to TEN backend running agent
- Low-power optimization for embedded deployment

**Use Case**: Smart home devices, voice-controlled appliances, edge AI devices.

**Sources**: [README.md:160-164]()

## Extension Configuration Patterns

### Environment Variable Injection

All agent examples support environment variable injection for sensitive credentials:

```json
{
  "api_key": "${env:OPENAI_API_KEY}",
  "subscription": "${env:AZURE_TTS_API_KEY}",
  "key": "${env:MINIMAX_TTS_API_KEY|}"
}
```

The `${env:VAR_NAME}` syntax reads from environment variables. The optional `|` suffix (e.g., `${env:VAR_NAME|}`) provides a default empty string if the variable is not set, preventing startup errors during development.

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:15-16]()

### Provider Switching

The `openai_llm2_python` extension supports multiple LLM providers by changing `base_url` and `model`:

| Provider | base_url | model |
|----------|----------|-------|
| OpenAI GPT | `https://api.openai.com/v1` | `gpt-4o`, `gpt-4o-mini` |
| Grok | `https://api.x.ai/v1/` | `grok-4-0709` |
| Groq Cloud | `https://api.groq.com/openai/v1/` | `meta-llama/llama-4-scout-17b-16e-instruct` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat-v3.1` |
| Qwen | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen3-235b-a22b` |

**Example Configuration**:
```json
{
  "addon": "openai_llm2_python",
  "property": {
    "api_key": "${env:GROK_API_KEY}",
    "base_url": "https://api.x.ai/v1/",
    "model": "grok-4-0709",
    "max_tokens": 512
  }
}
```

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:49-52](), [ai_agents/agents/examples/demo/tenapp/property.json:231-237](), [ai_agents/agents/examples/demo/tenapp/property.json:414-418](), [ai_agents/agents/examples/demo/tenapp/property.json:596-600]()

### TTS Provider Configuration

Different TTS providers have varying configuration schemas:

**Azure TTS** ([ai_agents/agents/examples/demo/tenapp/property.json:62-73]()):
```json
{
  "addon": "azure_tts_python",
  "property": {
    "params": {
      "subscription": "${env:AZURE_TTS_API_KEY}",
      "region": "${env:AZURE_TTS_REGION}",
      "speech_recognition_language": "en-US",
      "output_format": "Raw16Khz16BitMonoPcm",
      "propertys": [
        ["Speech_LogFilename", "azure_tts_log.txt"],
        ["SpeechServiceConnection_SynthVoice", "en-US-AriaNeural"]
      ]
    }
  }
}
```

**Minimax TTS WebSocket** ([ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/property.json]()):
```json
{
  "params": {
    "key": "${env:MINIMAX_TTS_API_KEY|}",
    "group_id": "${env:MINIMAX_TTS_GROUP_ID|}",
    "model": "speech-02-turbo",
    "audio_setting": {
      "sample_rate": 16000
    },
    "voice_setting": {
      "voice_id": "female-shaonv"
    },
    "url": "wss://api.minimax.io/ws/v1/t2a_v2"
  }
}
```

**Configuration Validation**: Extension configurations are validated at startup via Pydantic models. See [ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/config.py:8-85]() for an example validation schema.

**Sources**: [ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/config.py:1-107](), [ai_agents/agents/ten_packages/extension/minimax_tts_websocket_python/property.json:1-14]()

## Message Flow Patterns

### Cascade Message Flow

```mermaid
sequenceDiagram
    participant User
    participant agora_rtc
    participant streamid_adapter
    participant STT as azure_asr_python
    participant Control as main_cascade_python
    participant LLM as openai_llm2_python
    participant TTS as azure_tts_python
    participant Collector as message_collector2
    
    User->>agora_rtc: Audio stream (RTC)
    agora_rtc->>streamid_adapter: pcm_frame
    streamid_adapter->>STT: pcm_frame
    STT->>Control: asr_result (data)
    Control->>LLM: text (cmd)
    LLM->>Control: text_chunk (data)
    Control->>TTS: text (cmd)
    TTS->>agora_rtc: pcm_frame
    agora_rtc->>User: Audio response
    STT->>Collector: asr_result
    LLM->>Collector: text_chunk
    Collector->>agora_rtc: data (transcripts)
    agora_rtc->>User: UI updates
```

**Key Message Types**:
- **audio_frame** (`pcm_frame`): Raw PCM audio data
- **data** (`asr_result`, `text_chunk`): Structured data messages
- **cmd** (`on_user_joined`, `tool_register`): Control commands

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:107-183]()

### Realtime V2V Message Flow

```mermaid
sequenceDiagram
    participant User
    participant agora_rtc
    participant streamid_adapter
    participant V2V as gemini_mllm_python
    participant Control as main_realtime_python
    participant Tools as weatherapi_tool_python
    participant Collector as message_collector2
    
    Tools->>Control: tool_register (cmd)
    User->>agora_rtc: Audio stream (16kHz)
    agora_rtc->>streamid_adapter: pcm_frame
    streamid_adapter->>V2V: pcm_frame
    
    Note over V2V: Native audio processing<br/>VAD, transcription, generation
    
    V2V->>Collector: input_transcript (data)
    V2V->>Control: function_call (cmd)
    Control->>V2V: function_result (cmd)
    V2V->>Collector: output_transcript (data)
    V2V->>agora_rtc: pcm_frame (24kHz)
    agora_rtc->>User: Audio response
    Collector->>agora_rtc: data (transcripts)
```

**Differences from Cascade**:
- Single extension handles full conversation cycle
- No separate STT/TTS message routing
- Function calls routed through control extension
- Asymmetric sample rates (16kHz in, 24kHz out)

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:850-910]()

## Running Agent Examples

### Local Development

All examples are designed to run in the Docker development environment:

**Step 1**: Start development container
```bash
cd ai_agents
docker compose up -d
docker exec -it ten_agent_dev bash
```

**Step 2**: Navigate to example and configure
```bash
cd agents/examples/voice-assistant
# Configure .env with API keys (already mounted from host)
```

**Step 3**: Build and run
```bash
task install  # Install dependencies
task run      # Start agent
```

**Access Points**:
- **Agent UI**: http://localhost:3000 - User-facing chat interface
- **TMAN Designer**: http://localhost:49483 - Visual graph editor
- **Server Port**: 8080 - Backend API endpoint

**Sources**: [README.md:195-263]()

### Customizing Agents via TMAN Designer

The TMAN Designer provides a visual interface for modifying agent graphs without editing JSON:

1. Open http://localhost:49483
2. Right-click extensions to open properties
3. Enter API keys for STT, LLM, TTS extensions
4. Add/remove extensions by dragging from palette
5. Create connections by drawing lines between extension ports
6. Submit changes to persist to `property.json`
7. Reload agent at http://localhost:3000 to see changes

**Configuration Persistence**: Changes made in the Designer are automatically saved to [ai_agents/agents/examples/<example>/tenapp/property.json](), which is mounted from the host filesystem.

**Sources**: [README.md:270-275](), [ai_agents/server/internal/config.go:15-23]()

### Graph Selection

When multiple predefined graphs exist in `property.json`, the agent selects which to run based on:

1. **auto_start flag**: Graphs with `"auto_start": true` start automatically
2. **Graph name parameter**: Can specify graph via environment variable or API call
3. **First graph default**: If no selection criteria, uses first graph in array

**Example Multiple Graphs**:
```json
{
  "ten": {
    "predefined_graphs": [
      {
        "name": "grok4",
        "auto_start": true,
        "graph": { /* ... */ }
      },
      {
        "name": "va_gemini_v2v",
        "auto_start": false,
        "graph": { /* ... */ }
      }
    ]
  }
}
```

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:2-910]()

## Extension Group Management

Extension groups provide logical organization and lifecycle management:

| Extension Group | Purpose | Typical Extensions |
|----------------|---------|-------------------|
| `default` | Infrastructure and utilities | `agora_rtc`, `streamid_adapter`, `weatherapi_tool_python` |
| `stt` | Speech-to-text providers | `azure_asr_python`, `deepgram_asr_python` |
| `chatgpt` | Language models | `openai_llm2_python`, `gemini_mllm_python` |
| `tts` | Text-to-speech providers | `azure_tts_python`, `elevenlabs_tts_python` |
| `control` | Orchestration logic | `main_cascade_python`, `main_realtime_python` |
| `transcriber` | Transcript collection | `message_collector2` |

**Usage in Configuration**:
```json
{
  "type": "extension",
  "name": "llm",
  "addon": "openai_llm2_python",
  "extension_group": "chatgpt",
  "property": { /* ... */ }
}
```

Extension groups enable bulk operations like starting/stopping all extensions in a group or replacing providers without changing connection topology.

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:11-105]()

## Common Configuration Parameters

### Agora RTC Configuration

The `agora_rtc` extension appears in all voice-enabled examples:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `app_id` | Agora App ID | `"${env:AGORA_APP_ID}"` |
| `app_certificate` | Agora App Certificate | `"${env:AGORA_APP_CERTIFICATE|}"` |
| `channel` | RTC channel name | `"ten_agent_test"` |
| `stream_id` | Bot's stream identifier | `1234` |
| `remote_stream_id` | User's stream identifier | `123` |
| `subscribe_audio` | Receive audio from channel | `true` |
| `publish_audio` | Send audio to channel | `true` |
| `publish_data` | Send data messages | `true` |
| `enable_agora_asr` | Use Agora's built-in ASR | `false` |

**Connection Parameter Mapping**: The HTTP server maps request parameters to extension properties via [ai_agents/server/internal/config.go:35-56]():
- `ChannelName` → `agora_rtc.channel`, `agora_rtm.channel`
- `RemoteStreamId` → `agora_rtc.remote_stream_id`
- `BotStreamId` → `agora_rtc.stream_id`, `agora_rtm.user_id`
- `Token` → `agora_rtc.token`, `agora_rtm.token`

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:14-29](), [ai_agents/server/internal/config.go:9-56]()

### LLM Configuration (OpenAI-compatible)

Standard parameters for `openai_llm2_python`:

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `api_key` | Provider API key | Required | - |
| `base_url` | API endpoint URL | `"https://api.openai.com/v1"` | Any OpenAI-compatible API |
| `model` | Model identifier | `"gpt-4o"` | Provider-specific |
| `max_tokens` | Maximum response length | `512` | 1-128000 |
| `temperature` | Sampling randomness | `0.9` | 0.0-2.0 |
| `frequency_penalty` | Repetition penalty | `0.9` | -2.0 to 2.0 |
| `prompt` | System prompt | `""` | Any text |
| `proxy_url` | HTTP proxy for API calls | Optional | URL string |

**Sources**: [ai_agents/agents/examples/demo/tenapp/property.json:48-54]()

### Gemini V2V Advanced Configuration

Realtime-specific parameters for `gemini_mllm_python`:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `server_vad` | Server-side voice activity detection | `true`/`false` |
| `turn_coverage` | What audio to capture | `"all_input"`, `"only_activity"` |
| `transcribe_user` | Enable user speech transcription | `true`/`false` |
| `transcribe_agent` | Enable agent speech transcription | `true`/`false` |
| `affective_dialog` | Emotional expression in responses | `true`/`false` |
| `proactive_audio` | Agent can initiate conversation | `true`/`false` |
| `greeting` | Initial message to send | Text string |
| `input_sample_rate` | Input audio sample rate | `16000` Hz |
| `output_sample_rate` | Output audio sample rate | `24000` Hz |
| `audio_chunk_bytes` | Realtime input buffer size | `1024` bytes |

**Sources**: [ai_agents/agents/ten_packages/extension/gemini_mllm_python/property.json:1-23](), [ai_agents/agents/ten_packages/extension/gemini_mllm_python/extension.py:60-116]()

---

