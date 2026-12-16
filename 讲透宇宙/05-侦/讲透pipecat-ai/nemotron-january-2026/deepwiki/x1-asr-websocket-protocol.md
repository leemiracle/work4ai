<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page ASR WebSocket Protocol · fetched 2026-11-25 -->

# ASR WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/websocket_debugging_plan.md](docs/websocket_debugging_plan.md)
- [pipecat_bots/nvidia_stt.py](pipecat_bots/nvidia_stt.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This document specifies the WebSocket communication protocol between the ASR client (typically a Pipecat bot using `NVidiaWebSocketSTTService`) and the Nemotron Speech ASR server. It covers message formats, audio streaming requirements, and the two-phase reset mechanism designed for low-latency conversational AI.

For details on the ASR service's internal streaming architecture and chunk processing, see [Streaming Inference and Chunking](6.1.1). For the client-side implementation in the bot pipeline, see [Pipeline Components](7.5).

---

## Connection Lifecycle

The ASR WebSocket protocol follows a lifecycle consisting of a handshake, a continuous streaming phase, and a graceful shutdown involving state finalization.

### System Interaction Diagram

This diagram maps the high-level data flow to the specific classes and methods in the codebase.

```mermaid
sequenceDiagram
    participant Client as "NVidiaWebSocketSTTService"
    participant WS as "WebSocket Connection"
    participant Server as "ASRServer.websocket_handler"
    participant Session as "ASRSession"
    
    Note over Client,Server: Connection Phase
    Client->>WS: websockets.connect(url) [pipecat_bots/nvidia_stt.py:304]
    WS->>Server: HTTP Upgrade to WS [src/nemotron_speech/server.py:272]
    Server->>Session: Create ASRSession(id, websocket) [src/nemotron_speech/server.py:286]
    Server->>Server: _init_session(session) [src/nemotron_speech/server.py:289]
    Server->>Client: {"type": "ready"} [src/nemotron_speech/server.py:291]
    Note over Client: _ready = True [pipecat_bots/nvidia_stt.py:343]
    
    Note over Client,Server: Streaming Phase
    loop Audio Streaming
        Client->>Server: Binary(16-bit PCM @ 16kHz) [pipecat_bots/nvidia_stt.py:158]
        Server->>Session: Accumulate in accumulated_audio [src/nemotron_speech/server.py:343]
        Server->>Server: _process_chunk(session) [src/nemotron_speech/server.py:350]
        Server-->>Client: {"type": "transcript", "is_final": false} [src/nemotron_speech/server.py:362]
    end
    
    Note over Client,Server: Finalization Phase
    Client->>Server: {"type": "reset", "finalize": false} [pipecat_bots/nvidia_stt.py:211]
    Server-->>Client: {"type": "transcript", "is_final": true, "finalize": false} [src/nemotron_speech/server.py:502]
    Client->>Server: {"type": "reset", "finalize": true} [pipecat_bots/nvidia_stt.py:199]
    Server->>Server: _process_final_chunk(session) [src/nemotron_speech/server.py:535]
    Server-->>Client: {"type": "transcript", "is_final": true, "finalize": true} [src/nemotron_speech/server.py:573]
    
    Note over Client,Server: Disconnect Phase
    Client->>WS: close() [pipecat_bots/nvidia_stt.py:326]
    Server->>Server: Cleanup session [src/nemotron_speech/server.py:330]
```

Sources: [src/nemotron_speech/server.py:272-333](), [pipecat_bots/nvidia_stt.py:91-117](), [pipecat_bots/nvidia_stt.py:300-327]()

---

## Message Types

### Client to Server

The client sends two types of messages to the server.

| Message Type | Format | Purpose | Code Reference |
|--------------|--------|---------|----------------|
| **Audio Stream** | Binary | Raw 16-bit PCM audio samples | [pipecat_bots/nvidia_stt.py:145-162]() |
| **Reset Command** | JSON | Triggers transcription finalization (Soft or Hard) | [pipecat_bots/nvidia_stt.py:213-240]() |

#### Audio Stream Message

Binary message containing raw audio data:
- **Format**: 16-bit signed PCM (little-endian) [src/nemotron_speech/server.py:335-343]()
- **Sample Rate**: 16000 Hz [src/nemotron_speech/server.py:88]()
- **Channels**: 1 (mono) [pipecat_bots/nvidia_stt.py:44]()

The server accumulates this audio in `ASRSession.accumulated_audio` [src/nemotron_speech/server.py:46]() and processes it incrementally whenever the buffer contains enough samples to form a new mel frame chunk.

#### Reset Command Message

JSON message triggering transcription finalization:

```json
{
  "type": "reset",
  "finalize": true
}
```

**Fields:**
- `type`: Must be `"reset"` or `"end"` [src/nemotron_speech/server.py:302-309]().
- `finalize`: Boolean controlling the reset depth.
  - `true`: Hard reset. Adds padding and performs a complete transcription with decoder finalization [src/nemotron_speech/server.py:504-574]().
  - `false`: Soft reset. Returns current transcript without adding padding or clearing caches [src/nemotron_speech/server.py:485-502]().

Sources: [src/nemotron_speech/server.py:302-309](), [pipecat_bots/nvidia_stt.py:213-240]()

---

### Server to Client

The server sends JSON messages to indicate status and return transcription results.

| Message Type | When Sent | Purpose | Code Reference |
|--------------|-----------|---------|----------------|
| **ready** | After connection | Signals server is ready for audio | [src/nemotron_speech/server.py:291-292]() |
| **transcript** | During streaming | Partial or final transcription text | [src/nemotron_speech/server.py:358-362]() |
| **error** | On failure | Error notification and description | [src/nemotron_speech/server.py:323-327]() |

#### Transcript Message

```json
{
  "type": "transcript",
  "text": "recognized text",
  "is_final": false,
  "finalize": false
}
```

**Fields:**
- `text`: The recognized text.
- `is_final`: Indicates if the segment is finalized.
- `finalize`: Indicates if the finalization was a "hard" reset (true) or "soft" reset (false).

**Server-Side Deduplication:**
To prevent downstream duplication when the client receives multiple "final" transcripts (one from soft reset, one from hard reset), the server tracks `ASRSession.last_emitted_text` [src/nemotron_speech/server.py:65](). During a hard reset, the server calculates the delta [src/nemotron_speech/server.py:549-552]() and only sends the new portion of the text.

Sources: [src/nemotron_speech/server.py:529-556](), [pipecat_bots/nvidia_stt.py:392-476]()

---

## Audio Format and Normalization

The `ASRServer` expects raw binary data which it then converts into a format suitable for the `nemo_asr` model.

```mermaid
graph LR
    Input["Client Audio<br/>(PCM 16-bit)"]
    WS["WebSocket Binary Message"]
    Server["ASRServer.websocket_handler"]
    Normalize["Normalization<br/>(float32 / 32768.0)"]
    Model["Nemotron Speech Model"]
    
    Input --> WS
    WS --> Server
    Server -->|"np.frombuffer(dtype=int16)"| Normalize
    Normalize -->|"torch.from_numpy"| Model
    
    subgraph "src/nemotron_speech/server.py"
    Server
    Normalize
    end
```

The server normalizes `int16` samples to `float32` in the range `[-1.0, 1.0]` before inference [src/nemotron_speech/server.py:343]().

Sources: [src/nemotron_speech/server.py:335-343](), [src/nemotron_speech/server.py:88](), [pipecat_bots/nvidia_stt.py:43-49]()

---

## Reset Mechanisms: Soft vs Hard

The protocol implements a two-phase reset mechanism optimized for low-latency voice interactions.

### Soft Reset (`finalize=false`)
Triggered when VAD detects silence (e.g., `VADUserStoppedSpeakingFrame`) [pipecat_bots/nvidia_stt.py:205-211]().
- **Behavior**: Returns the `current_text` immediately without adding padding [src/nemotron_speech/server.py:496]().
- **Latency**: Near zero.
- **State**: Preserves encoder and decoder caches for potential continuation.

### Hard Reset (`finalize=true`)
Triggered when the conversation turn is confirmed complete (e.g., `UserStoppedSpeakingFrame`) [pipecat_bots/nvidia_stt.py:185-199]().
- **Behavior**: Adds `final_padding_frames` (silence) to the audio buffer [src/nemotron_speech/server.py:515-520](). This allows the model's lookahead (right context) to process the very last words spoken.
- **Latency**: ~50-100ms (time to process padding).
- **State**: Fully resets the `ASRSession` caches and buffers [src/nemotron_speech/server.py:568-571]().

Sources: [src/nemotron_speech/server.py:485-574](), [pipecat_bots/nvidia_stt.py:185-211]()

---

## Frame Ordering and Synchronization

The `NVidiaWebSocketSTTService` manages a critical synchronization problem: ensuring the `TranscriptionFrame` reaches the LLM aggregator before the `UserStoppedSpeakingFrame`.

### Frame Ordering Logic

If the `UserStoppedSpeakingFrame` arrives first, the aggregator might time out (500ms) waiting for text that hasn't arrived yet. The client solves this by holding the frame:

1. **On `UserStoppedSpeakingFrame`**: The client holds the frame in `_pending_user_stopped_frame` [pipecat_bots/nvidia_stt.py:188]() and sends a Hard Reset to the server [pipecat_bots/nvidia_stt.py:199]().
2. **On Transcript Receipt**: When the server responds with the final transcript, the client first pushes the `TranscriptionFrame` [pipecat_bots/nvidia_stt.py:461]() and then releases the held frame via `_release_pending_frame()` [pipecat_bots/nvidia_stt.py:472]().
3. **Fallback**: A 500ms timeout `_pending_frame_timeout_task` ensures the frame is released even if the network fails [pipecat_bots/nvidia_stt.py:254-270]().

Sources: [pipecat_bots/nvidia_stt.py:164-203](), [pipecat_bots/nvidia_stt.py:254-270](), [pipecat_bots/nvidia_stt.py:392-476]()

---

## Protocol State Management

The `ASRSession` class maintains the per-connection state required for incremental streaming.

| Attribute | Role | Code Reference |
|-----------|------|----------------|
| `accumulated_audio` | Buffer for all audio received in the current turn | [src/nemotron_speech/server.py:46]() |
| `emitted_frames` | Tracks how many mel frames have been sent to the encoder | [src/nemotron_speech/server.py:49]() |
| `cache_last_channel` | KV Cache / state for the model's encoder layers | [src/nemotron_speech/server.py:52]() |
| `previous_hypotheses` | Decoder state for greedy search | [src/nemotron_speech/server.py:57]() |
| `last_emitted_text` | Stores text from previous "final" messages for deduplication | [src/nemotron_speech/server.py:65]() |
| `overlap_buffer` | Preserves left-context audio for mid-utterance continuity | [src/nemotron_speech/server.py:70]() |

Sources: [src/nemotron_speech/server.py:38-71]()

---

