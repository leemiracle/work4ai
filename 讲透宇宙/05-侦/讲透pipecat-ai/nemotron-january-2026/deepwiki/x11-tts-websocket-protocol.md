<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page TTS WebSocket Protocol · fetched 2026-11-25 -->

# TTS WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tts-interruption-fix-plan.md](docs/tts-interruption-fix-plan.md)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/tts_server.py](src/nemotron_speech/tts_server.py)

</details>



**Purpose**: This page documents the WebSocket protocol used for communication between the bot client and Magpie TTS server. It covers message formats, control flow, audio streaming, and state management. For information about the adaptive streaming modes (streaming vs batch), see [Adaptive Streaming Modes](#6.2.1). For details on audio post-processing techniques, see [Overlap-Add Audio Processing](#6.2.2).

## Protocol Overview

The TTS WebSocket protocol provides full-duplex communication for text-to-speech synthesis with adaptive mode switching. The client (`MagpieWebSocketTTSService`) connects to the server endpoint `/ws/tts/stream` and exchanges JSON control messages and binary audio data over a single persistent connection.

**Key Characteristics**:
- **Persistent Connection**: WebSocket remains open for the pipeline lifetime, not per-response [pipecat_bots/magpie_websocket_tts.py:147-168]()
- **Bidirectional**: Client sends text/control, server sends audio/status asynchronously [pipecat_bots/magpie_websocket_tts.py:3-5]()
- **Adaptive Mode**: First segment uses streaming mode (fast TTFB), subsequent segments use batch mode (quality) [pipecat_bots/magpie_websocket_tts.py:157-159]()
- **Segment-Based**: Text is split into sentences, each generating a separate segment [pipecat_bots/magpie_websocket_tts.py:106-112]()
- **Interruption Support**: `cancel` message immediately stops generation, unlike `close` which completes pending audio [docs/tts-interruption-fix-plan.md:113-146]()

Sources: [pipecat_bots/magpie_websocket_tts.py:1-16](), [pipecat_bots/magpie_websocket_tts.py:147-168](), [docs/tts-interruption-fix-plan.md:113-146]()

## Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: "start()"
    Connecting --> Connected: "WebSocket OPEN"
    Connecting --> Disconnected: "Connection Failed"
    
    Connected --> StreamActive: "send init + text"
    StreamActive --> SegmentGenerating: "TTS generating"
    SegmentGenerating --> StreamActive: "segment_complete"
    StreamActive --> StreamComplete: "close message"
    StreamComplete --> Connected: "done message"
    
    StreamActive --> Interrupted: "InterruptionFrame"
    SegmentGenerating --> Interrupted: "InterruptionFrame"
    Interrupted --> StreamActive: "New stream created"
    
    Connected --> Disconnecting: "stop()/cancel()"
    StreamActive --> Disconnecting: "stop()/cancel()"
    Disconnecting --> Disconnected: "WebSocket CLOSED"
    Disconnected --> [*]
```

**State Descriptions**:

| State | Description | Client Behavior |
|-------|-------------|-----------------|
| `Disconnected` | No WebSocket connection | Idle, can reconnect |
| `Connected` | WebSocket open, no active stream | Ready to accept init/text |
| `StreamActive` | Stream created, may be queuing text | Sending text messages |
| `SegmentGenerating` | TTS processing current segment | Receiving audio chunks |
| `StreamComplete` | All segments done, waiting for done message | Idle |
| `Interrupted` | Previous stream cancelled | Send cancel, prepare new stream |

Sources: [pipecat_bots/magpie_websocket_tts.py:267-346](), [docs/tts-interruption-fix-plan.md:83-96]()

## Message Types and Formats

### Client to Server Messages

All client messages are JSON-encoded strings sent via `websocket.send(json.dumps(msg))`.

**`init` Message**

Initializes a new TTS stream with voice and language settings.

```json
{
  "type": "init",
  "voice": "aria",
  "language": "en",
  "default_mode": "batch"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be "init" |
| `voice` | string | Yes | Speaker voice: "aria", "john", "sofia", "jason", "leo" [src/nemotron_speech/tts_server.py:44-50]() |
| `language` | string | Yes | Language code: "en", "es", "de", "fr", "vi", "it", "zh" [src/nemotron_speech/tts_server.py:53]() |
| `default_mode` | string | No | Default mode for text messages: "stream" or "batch" |

Sources: [pipecat_bots/magpie_websocket_tts.py:162](), [src/nemotron_speech/tts_server.py:44-53]()

**`text` Message**

Submits text for synthesis. Mode selection determines quality vs latency trade-off.

```json
{
  "type": "text",
  "text": "Hello world!",
  "mode": "stream",
  "preset": "conservative"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be "text" |
| `text` | string | Yes | Text to synthesize (will be normalized) |
| `mode` | string | No | "stream" (fast TTFB) or "batch" (quality). Defaults to `default_mode` |
| `preset` | string | No | Streaming preset: "aggressive" (~185ms), "balanced" (~280ms), "conservative" (~370ms). Only used when mode="stream" [pipecat_bots/magpie_websocket_tts.py:173-174]() |

**Adaptive Mode Behavior**: The client (`MagpieWebSocketTTSService`) automatically uses streaming mode for the first segment of a response and batch mode for subsequent segments when `use_adaptive_mode=True` (default). [pipecat_bots/magpie_websocket_tts.py:175-176]()

Sources: [pipecat_bots/magpie_websocket_tts.py:163](), [pipecat_bots/magpie_websocket_tts.py:173-176]()

**`close` Message**

Signals end of text input. Server completes any pending segments and sends `done`.

```json
{
  "type": "close"
}
```

Sources: [pipecat_bots/magpie_websocket_tts.py:164](), [docs/tts-interruption-fix-plan.md:102-107]()

**`cancel` Message**

Immediately cancels current generation. Used for interruption handling.

```json
{
  "type": "cancel"
}
```

**Difference from `close`**: `cancel` stops generation immediately and discards pending segments, while `close` allows pending segments to complete. Cancel is used when the user interrupts the bot mid-response. [docs/tts-interruption-fix-plan.md:113-146]()

Sources: [docs/tts-interruption-fix-plan.md:113-146](), [docs/tts-interruption-fix-plan.md:153-174]()

### Server to Client Messages

The server sends two types of messages: **binary audio chunks** and **JSON control messages**.

**Binary Audio Chunks**

Raw audio data sent as binary WebSocket messages. Format:

| Property | Value |
|----------|-------|
| Encoding | 16-bit signed PCM (int16) |
| Sample Rate | 22,000 Hz [pipecat_bots/magpie_websocket_tts.py:59]() |
| Channels | 1 (mono) |
| Byte Order | Little-endian (system native) |

Client receives via `isinstance(message, bytes)` and wraps in `TTSAudioRawFrame(message, 22000, 1)`. [pipecat_bots/magpie_websocket_tts.py:400-418]()

Sources: [pipecat_bots/magpie_websocket_tts.py:59](), [pipecat_bots/magpie_websocket_tts.py:400-418]()

**`stream_created` Message**

Confirms stream initialization. Contains unique stream ID for tracking.

```json
{
  "type": "stream_created",
  "stream_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

**Generation Tracking**: The client increments `_gen` on interruption and confirms with `_confirmed_gen` when receiving `stream_created`. Audio from stale generations is discarded. [docs/tts-interruption-fix-plan.md:185-197]()

Sources: [pipecat_bots/magpie_websocket_tts.py:426-428](), [docs/tts-interruption-fix-plan.md:185-197]()

**`segment_complete` Message**

Indicates a segment has finished generating. Triggers `ChunkedLLMContinueGenerationFrame` to signal LLM to continue.

```json
{
  "type": "segment_complete",
  "segment": 1,
  "audio_ms": 1234.5
}
```

**Sentence Pause Injection**: After receiving `segment_complete`, the client checks `_segment_sentence_boundary_queue` to determine if silence should be injected (configurable via `sentence_pause_ms` parameter). [pipecat_bots/magpie_websocket_tts.py:430-456]()

Sources: [pipecat_bots/magpie_websocket_tts.py:166](), [pipecat_bots/magpie_websocket_tts.py:430-456]()

**`done` Message**

Indicates all segments complete. Stream finished.

```json
{
  "type": "done",
  "total_audio_ms": 5678.9,
  "segments_generated": 3
}
```

Sources: [pipecat_bots/magpie_websocket_tts.py:167](), [pipecat_bots/magpie_websocket_tts.py:458-468]()

## Protocol Flow Diagrams

### Typical Session Flow

```mermaid
sequenceDiagram
    participant Client as "MagpieWebSocketTTSService"
    participant Server as "tts_server.py"
    
    Note over Client,Server: Connection Establishment
    Client->>Server: WebSocket Connect
    Server-->>Client: Connection Accepted
    
    Note over Client,Server: Stream Initialization
    Client->>Server: {"type": "init", "voice": "aria", "language": "en"}
    Server-->>Client: {"type": "stream_created", "stream_id": "..."}
    
    Note over Client,Server: First Segment (Streaming Mode)
    Client->>Server: {"type": "text", "text": "Hello!", "mode": "stream", "preset": "conservative"}
    Server-->>Client: Binary audio chunk 1
    Server-->>Client: Binary audio chunk 2
    Server-->>Client: Binary audio chunk N
    Server-->>Client: {"type": "segment_complete", "segment": 1, "audio_ms": 370}
    
    Note over Client: Inject 250ms silence pause<br/>(sentence boundary)
    Note over Client: Send ChunkedLLMContinueGenerationFrame upstream
    
    Note over Client,Server: Second Segment (Batch Mode)
    Client->>Server: {"type": "text", "text": "How are you?", "mode": "batch"}
    Server-->>Client: Binary audio chunks
    Server-->>Client: {"type": "segment_complete", "segment": 2, "audio_ms": 890}
    
    Note over Client,Server: Response Complete
    Client->>Server: {"type": "close"}
    Server-->>Client: {"type": "done", "total_audio_ms": 1260, "segments_generated": 2}
```

Sources: [pipecat_bots/magpie_websocket_tts.py:493-570](), [src/nemotron_speech/tts_server.py:67-156]()

### Interruption Flow

```mermaid
sequenceDiagram
    participant Client as "MagpieWebSocketTTSService"
    participant Server as "tts_server.py"
    participant Pipeline as "Pipecat Pipeline"
    
    Note over Client,Server: Active Stream
    Client->>Server: {"type": "text", "text": "Long response..."}
    Server-->>Client: Audio chunk 1
    Server-->>Client: Audio chunk 2
    
    Note over Pipeline: User interrupts (new speech detected)
    Pipeline->>Client: InterruptionFrame
    
    Note over Client: Increment _gen (invalidate old audio)
    Client->>Client: _gen = 2
    
    Client->>Server: {"type": "cancel"}
    
    Note over Server: Stop generation immediately
    Note over Server: Discard pending segments
    
    Note over Client,Server: New Stream (After Interruption)
    Client->>Server: {"type": "init", "voice": "aria", "language": "en"}
    Server-->>Client: {"type": "stream_created", "stream_id": "new-id"}
    
    Note over Client: Confirm new generation
    Client->>Client: _confirmed_gen = 2
    
    Client->>Server: {"type": "text", "text": "New response"}
    Server-->>Client: Audio chunks (accepted, _confirmed_gen == _gen)
```

**Generation Tracking Mechanism**: The `_gen` and `_confirmed_gen` counters ensure that audio from interrupted streams is discarded. When an interruption occurs, `_gen` is incremented immediately. Audio chunks are only accepted when `_confirmed_gen == _gen`, which is set when the new `stream_created` message arrives. [docs/tts-interruption-fix-plan.md:185-205]()

Sources: [pipecat_bots/magpie_websocket_tts.py:290-323](), [docs/tts-interruption-fix-plan.md:185-205]()

## Code Entity Mapping

### Client Implementation

**Class**: `MagpieWebSocketTTSService`  
**Location**: [pipecat_bots/magpie_websocket_tts.py:147-244]()  
**Base Class**: `WebsocketTTSService` (from pipecat framework) [pipecat_bots/magpie_websocket_tts.py:41]()

**Key Methods**:

| Method | Lines | Purpose |
|--------|-------|---------|
| `__init__()` | 180-244 | Initialize WebSocket URL, voice, language, state variables |
| `_connect_websocket()` | 348-375 | Establish connection and send `init` message |
| `_disconnect_websocket()` | 377-389 | Close connection gracefully |
| `_receive_messages()` | 397-479 | Message receive loop (binary audio + JSON control) |
| `_handle_interruption()` | 290-323 | Handle `InterruptionFrame`, increment `_gen`, send `cancel` |
| `run_tts()` | 493-570 | Convert text to TTS, split sentences, send via WebSocket |
| `flush_audio()` | 481-491 | Send `close` message to finalize stream |

Sources: [pipecat_bots/magpie_websocket_tts.py:147-570]()

### Server Implementation

**File**: `src/nemotron_speech/tts_server.py` [src/nemotron_speech/tts_server.py:1-11]()  
**Deployment**: Unified container or Modal serverless.

**Key Server Components**:

| Component | Lines | Purpose |
|-----------|-------|---------|
| `load_model()` | 66-94 | Load Magpie TTS model with CUDA support |
| `lifespan()` | 97-156 | Handle startup warmup and stream manager lifecycle |
| `synthesize_speech()` | 203-242 | OpenAI-compatible HTTP endpoint for batch synthesis |
| `StreamingMagpieTTS` | N/A | Class used for streaming path synthesis [src/nemotron_speech/tts_server.py:132]() |
| `StreamManager` | N/A | Manager for adaptive streaming state [src/nemotron_speech/tts_server.py:149]() |

Sources: [src/nemotron_speech/tts_server.py:1-242]()

## Text Normalization and Sentence Splitting

### Text Sanitization

Both client and server normalize text before synthesis to handle non-speakable characters:

**Operations** (in order):
1. Remove emoji and pictographs (Unicode ranges U+1F600-U+1FAFF, etc.) [pipecat_bots/magpie_websocket_tts.py:63-78]()
2. Normalize curly quotes: `‘` → `'`, `“` → `"` [pipecat_bots/magpie_websocket_tts.py:93-96]()
3. Normalize dashes: `—` → `-`, `–` → `-` [pipecat_bots/magpie_websocket_tts.py:97-98]()

**Client Function**: `sanitize_text_for_tts()` [pipecat_bots/magpie_websocket_tts.py:81-99]()

Sources: [pipecat_bots/magpie_websocket_tts.py:63-99]()

### Sentence Boundary Detection

The client splits multi-sentence text into individual sentences to avoid GPU OOM on long inputs. Each sentence becomes a separate segment sent to the server.

**Pattern**: `([.!?]["\'\)]*\s)` - matches sentence endings followed by optional quotes/parens and whitespace [pipecat_bots/magpie_websocket_tts.py:103]()

**Function**: `split_into_sentences()` [pipecat_bots/magpie_websocket_tts.py:106-144]()

**Sentence Pause Insertion**: After each segment ending with `.!?`, the client injects configurable silence (default 250ms) via `_generate_silence_frames()`. [pipecat_bots/magpie_websocket_tts.py:440-449]()

Sources: [pipecat_bots/magpie_websocket_tts.py:103-144](), [pipecat_bots/magpie_websocket_tts.py:440-449]()

## Error Handling and Edge Cases

### Connection Failures

| Scenario | Client Behavior |
|----------|-----------------|
| Connection dropped mid-stream | Auto-reconnect via `WebsocketTTSService` base class [pipecat_bots/magpie_websocket_tts.py:9]() |
| Server timeout | Reconnect on next `run_tts()` call |

### Stale Audio Discard

After interruption, audio chunks from the previous generation must be discarded. The generation tracking mechanism ensures this:

```python
# Client checks before accepting audio
if self._confirmed_gen != self._gen:
    logger.debug(f"Discarding stale audio (confirmed={self._confirmed_gen}, current={self._gen})")
    continue
```

Sources: [docs/tts-interruption-fix-plan.md:185-205](), [pipecat_bots/magpie_websocket_tts.py:402-410]()

## Configuration Parameters

### Client Configuration

**`InputParams` Class**: [pipecat_bots/magpie_websocket_tts.py:170-178]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `language` | str | "en" | Language code for synthesis |
| `streaming_preset` | str | "conservative" | Preset for streaming mode: "aggressive", "balanced", "conservative" |
| `use_adaptive_mode` | bool | True | Enable adaptive mode switching |
| `sentence_pause_ms` | int | 250 | Pause duration between sentences (milliseconds) |

Sources: [pipecat_bots/magpie_websocket_tts.py:170-178]()

## Protocol Constants

| Constant | Value | Location |
|----------|-------|----------|
| `MAGPIE_SAMPLE_RATE` | 22000 | [pipecat_bots/magpie_websocket_tts.py:59]() |
| `SPEAKERS` | {"john": 0, "sofia": 1, "aria": 2, "jason": 3, "leo": 4} | [src/nemotron_speech/tts_server.py:44-50]() |
| `LANGUAGES` | ["en", "es", "de", "fr", "vi", "it", "zh"] | [src/nemotron_speech/tts_server.py:53]() |

Sources: [pipecat_bots/magpie_websocket_tts.py:59](), [src/nemotron_speech/tts_server.py:44-53]()

---

