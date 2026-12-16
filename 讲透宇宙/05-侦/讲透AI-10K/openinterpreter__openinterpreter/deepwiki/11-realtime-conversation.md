<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 11 Realtime Conversation · fetched 2026-11-19 -->

# Realtime Conversation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/src/protocol/v2/realtime.rs](codex-rs/app-server-protocol/src/protocol/v2/realtime.rs)
- [codex-rs/app-server/src/request_processors/turn_processor.rs](codex-rs/app-server/src/request_processors/turn_processor.rs)
- [codex-rs/app-server/tests/suite/v2/experimental_api.rs](codex-rs/app-server/tests/suite/v2/experimental_api.rs)
- [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs](codex-rs/app-server/tests/suite/v2/realtime_conversation.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_common.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v1.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/methods_v2.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/mod.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs)
- [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs](codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs)
- [codex-rs/codex-api/tests/realtime_websocket_e2e.rs](codex-rs/codex-api/tests/realtime_websocket_e2e.rs)
- [codex-rs/core/src/realtime_conversation.rs](codex-rs/core/src/realtime_conversation.rs)
- [codex-rs/core/tests/suite/realtime_conversation.rs](codex-rs/core/tests/suite/realtime_conversation.rs)

</details>



The Realtime Conversation subsystem provides an experimental, low-latency interface for multimodal interaction. It supports streaming audio (input/output) and text, integrating directly with the TUI for voice-driven experiences. The architecture facilitates a "sideband" connection to model providers (like OpenAI's Realtime API) while maintaining synchronization with the core agent's conversation state.

For detailed information on the transport mechanisms and API protocols, see [Realtime Transport and Protocol](#11.1). For specifics on how the TUI integrates these features, refer to [Realtime TUI Integration](#11.2).

## System Architecture

The realtime feature is orchestrated by the `RealtimeConversationManager`, which manages the lifecycle of low-latency sessions. It bridges the local hardware (audio devices) and the TUI with remote WebSocket or WebRTC transports.

### Implementation Overview
- **`RealtimeConversationManager`**: The primary coordinator within the core library that handles session state and task fanout [codex-rs/core/src/realtime_conversation.rs:99-101]().
- **Protocol Versions**: Supports both `V1` and `V2` protocols. `V2` introduces advanced features like "Handoff" to background agents [codex-rs/core/src/realtime_conversation.rs:103-107]().
- **Transports**: Implements WebSocket-based communication via `RealtimeWebsocketClient` [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:15-21]().

### Realtime Component Interaction
The following diagram illustrates how the `RealtimeConversationManager` coordinates between the UI, the hardware, and the remote API.

**Diagram: Realtime Data Flow**
```mermaid
graph TD
    subgraph "TUI Space"
        "ChatWidget" -- "start_realtime" --> "RealtimeConversationUiState"
        "VoiceCapture" -- "PCM Audio" --> "AppEventSender"
    end

    subgraph "Core Space"
        "RealtimeConversationManager" -- "Spawn" --> "RealtimeInputTask"
        "RealtimeInputTask" -- "JSON/Binary" --> "RealtimeWebsocketWriter"
        "RealtimeWebsocketEvents" -- "RealtimeEvent" --> "RealtimeInputTask"
    end

    subgraph "External API"
        "RealtimeWebsocketWriter" -- "WS Send" --> "ModelProvider"
        "ModelProvider" -- "WS Recv" --> "RealtimeWebsocketEvents"
    end

    "AppEventSender" -- "RealtimeAudioFrame" --> "RealtimeInputTask"
    "RealtimeInputTask" -- "UI Events" --> "ChatWidget"
```
Sources: [codex-rs/core/src/realtime_conversation.rs:187-197](), [codex-rs/app-server/tests/suite/v2/realtime_conversation.rs:25-29](), [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:15-21]()

---

## Realtime Context Management

To provide the model with immediate awareness of the user's environment without full history re-injection, the system generates a specialized "Startup Context."

### Startup Context Composition
The context is built using a token-budgeted approach (default ~5,300 tokens) [codex-rs/core/src/realtime_conversation.rs:73-73](). It includes:
1.  **Current Thread**: Recent turns from the active session [codex-rs/core/src/realtime_context.rs:65-65]().
2.  **Recent Work**: A summary of threads across different workspaces, grouped by Git project [codex-rs/core/src/realtime_context.rs:67-67]().
3.  **Workspace Map**: A bounded scan of the current directory and machine layout [codex-rs/core/src/realtime_context.rs:68-68]().

### Context Injection Flow
**Diagram: Context Assembly Logic**
```mermaid
graph LR
    subgraph "Context Sources"
        "History"["Session History"]
        "ThreadStore"["SQLite ThreadStore"]
        "FS"["Local FileSystem"]
    end

    "History" --> "build_current_thread_section"
    "ThreadStore" --> "load_recent_threads"
    "FS" --> "build_workspace_section_with_user_root"

    "build_current_thread_section" --> "build_realtime_startup_context"
    "load_recent_threads" --> "build_realtime_startup_context"
    "build_workspace_section_with_user_root" --> "build_realtime_startup_context"

    "build_realtime_startup_context" --> "format_startup_context_blob"
    "format_startup_context_blob" -- "<startup_context> tag" --> "RealtimeSessionConfig"
```
Sources: [codex-rs/core/src/realtime_context.rs:58-125](), [codex-rs/core/src/realtime_context.rs:29-31]()

---

## Audio Integration and TUI Voice UI

The TUI provides a visual and auditory interface for realtime sessions, utilizing `cpal` for hardware access.

### Voice Capture and Playback
- **`VoiceCapture`**: Manages the `cpal::Stream` for recording. It handles sample format conversion (F32/U16 to I16) and resampling to 24kHz (required by most realtime models) [codex-rs/tui/src/voice.rs:19-23](), [codex-rs/tui/src/voice.rs:146-187]().
- **Metering**: The `RecordingMeterState` calculates peak levels and provides Braille-based level symbols (`⠤`, `⠶`, `⣿`) for the TUI status bar [codex-rs/tui/src/voice.rs:69-125]().
- **`RealtimeAudioPlayer`**: (Target-specific) handles the playback of `RealtimeAudioFrame` events received from the model [codex-rs/tui/src/chatwidget/realtime.rs:44-44]().

### TUI State Transitions
The UI tracks the session through `RealtimeConversationPhase`: `Inactive`, `Starting`, `Active`, and `Stopping` [codex-rs/tui/src/chatwidget/realtime.rs:23-29]().

For more details on the TUI integration, see [Realtime TUI Integration](#11.2).

Sources: [codex-rs/tui/src/voice.rs:26-51](), [codex-rs/tui/src/chatwidget/realtime.rs:32-45]()

---

## Realtime API Protocol (V2)

The `V2` protocol introduces structured "Handoffs," allowing the realtime model to delegate complex tasks to a background "Agent."

### Key Protocol Components
- **`background_agent` Tool**: A virtual tool the realtime model calls to trigger a standard Open Interpreter background task [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:18-18]().
- **`remain_silent` Tool**: Used by the model to acknowledge system messages without generating audio output [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:19-19]().
- **Handoff Logic**: When `HandoffRequested` is received, the `RealtimeInputTask` manages the transition between the voice session and the background agent [codex-rs/core/src/realtime_conversation.rs:109-119]().

### Event Handling Table
| Event Type | Logic Site | Description |
| :--- | :--- | :--- |
| `response.output_audio.delta` | `parse_output_audio_delta_event` | Raw PCM data streamed to the player [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:29-31]() |
| `input_audio_buffer.speech_started` | `RealtimeInputAudioSpeechStarted` | Triggers UI interruption logic [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:49-56]() |
| `conversation.item.done` | `parse_handoff_requested_event` | Detects tool calls like `background_agent` [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:142-166]() |

For a comprehensive overview of the realtime API protocol, see [Realtime Transport and Protocol](#11.1).

Sources: [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol_v2.rs:24-79](), [codex-rs/core/src/realtime_conversation.rs:187-197]()

---

## WebSocket Transport Implementation

The WebSocket transport layer uses `tokio-tungstenite` and implements a command-based pump to handle concurrent sending and receiving.

### `WsStream` and `WsCommand`
The `WsStream` struct encapsulates the WebSocket connection and uses a `pump_task` to process outbound `WsCommand` messages and inbound frames [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:50-53]().

**Inbound Frame Processing:**
1.  **Text Frames**: Parsed using the `RealtimeEventParser` (V1 or V2) [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:118-121]().
2.  **Binary Frames**: Logged as errors (the protocol typically uses Base64 in text frames for audio) [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:125-130]().
3.  **Ping/Pong**: Handled automatically to keep the connection alive [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:109-116]().

For more details on the WebSocket and WebRTC transports, see [Realtime Transport and Protocol](#11.1).

Sources: [codex-rs/codex-api/src/endpoint/realtime_websocket/methods.rs:66-103](), [codex-rs/codex-api/src/endpoint/realtime_websocket/protocol.rs:221-229]()

---

