<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Adaptive Streaming Modes · fetched 2026-11-25 -->

# Adaptive Streaming Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/magpie-tts-streaming-plan.md](docs/magpie-tts-streaming-plan.md)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/adaptive_stream.py](src/nemotron_speech/adaptive_stream.py)

</details>



## Purpose and Scope

This page explains the adaptive streaming mode mechanism in the Magpie TTS service, which dynamically switches between fast-TTFB streaming mode for the first audio segment and high-quality batch mode for subsequent segments. This optimization balances low voice-to-voice latency with audio quality throughout a multi-sentence response.

For the broader TTS service architecture and WebSocket protocol, see [6.2 TTS Service Architecture](). For the overlap-add audio processing that handles vocoder boundary artifacts, see [6.2.2 Overlap-Add Audio Processing]().

## Overview

The Magpie TTS service implements a two-phase synthesis strategy to optimize both perceived responsiveness and overall audio quality:

| Phase | Mode | Purpose | Typical TTFB | Quality |
|-------|------|---------|--------------|---------|
| **First Segment** | Streaming | Minimize Time-To-First-Byte for fast user feedback | ~370ms (conservative) | Lower (aggressive vocoder settings) |
| **Subsequent Segments** | Batch | Maximize audio quality after initial response starts | N/A (uses pre-buffered text) | Higher (optimal vocoder settings) |

The mode switch occurs automatically after the server sends a `segment_complete` message for the first segment. This transition is transparent to the user but measurable in the audio quality characteristics.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:157-168]()

## Mode Characteristics

### Streaming Mode

Streaming mode prioritizes **Time-To-First-Byte (TTFB)** by using aggressive vocoder settings that trade audio quality for lower latency. The mode is configured via a `preset` parameter sent with the text message:

| Preset | TTFB Target | Use Case |
|--------|-------------|----------|
| `aggressive` | ~185ms | Maximum responsiveness, acceptable quality reduction |
| `balanced` | ~280ms | Good compromise between speed and quality |
| `conservative` | ~370ms | Slight quality reduction, noticeably faster than batch |

The streaming preset is specified in `InputParams.streaming_preset` (default: `"conservative"`).

**Technical Details:**
- Server accumulates text until it has enough context (~4 words) before generating audio [pipecat_bots/magpie_websocket_tts.py:6-6]().
- Uses smaller vocoder overlap windows to reduce processing time [docs/magpie-tts-streaming-plan.md:100-104]().
- May produce slight artifacts at segment boundaries, handled by overlap-add [docs/magpie-tts-streaming-plan.md:157-176]().

### Batch Mode

Batch mode prioritizes **audio quality** by using optimal vocoder settings without aggressive latency constraints. This mode is used for all segments after the first, once the user has already heard the bot start speaking.

**Technical Details:**
- Server can use larger vocoder overlap windows for smoother audio.
- No strict TTFB requirements allow for better quality optimization.
- Still maintains reasonable latency (typically 50-100ms additional processing time).

**Sources:** [pipecat_bots/magpie_websocket_tts.py:170-178](), [pipecat_bots/magpie_websocket_tts.py:549-557](), [docs/magpie-tts-streaming-plan.md:207-211]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "MagpieWebSocketTTSService [pipecat_bots/magpie_websocket_tts.py]"
        Init["Initialize Service<br/>_is_first_segment = True"]
        CheckMode{"use_adaptive_mode?"}
        StreamMode["Send type:text<br/>mode:stream<br/>preset:streaming_preset"]
        BatchMode["Send type:text<br/>mode:batch"]
        SegmentComplete["Receive segment_complete"]
        SwitchMode["Set _is_first_segment = False"]
        NextSegment["Next Sentence"]
        Done["Stream Complete"]
    end
    
    Init --> CheckMode
    CheckMode -->|True| StreamMode
    CheckMode -->|False| BatchMode
    StreamMode --> SegmentComplete
    SegmentComplete --> SwitchMode
    SwitchMode --> NextSegment
    NextSegment --> CheckMode
    BatchMode --> SegmentComplete
    CheckMode -->|No more text| Done
```

**Diagram: Adaptive Mode State Machine**

The mode selection logic is encapsulated in the `run_tts()` method, which examines the `_is_first_segment` flag and `_params.use_adaptive_mode` configuration to determine which mode to use for each sentence.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:493-566]()

## Mode Selection Logic

The core mode selection code in `run_tts()` [pipecat_bots/magpie_websocket_tts.py:493-566]():

```python
# Build text message with mode selection
msg = {"type": "text", "text": sentence}

if self._params.use_adaptive_mode:
    # First segment: streaming for fast TTFB
    # Subsequent segments: batch for quality
    if self._is_first_segment:
        msg["mode"] = "stream"
        msg["preset"] = self._params.streaming_preset
    else:
        msg["mode"] = "batch"
```

The `_is_first_segment` flag is managed in `_receive_messages()` when processing the `segment_complete` control message [pipecat_bots/magpie_websocket_tts.py:430-438]():

```python
elif msg_type == "segment_complete":
    # Segment done, switch to batch mode for subsequent segments
    segment = msg.get("segment", 0)
    audio_ms = msg.get("audio_ms", 0)
    logger.debug(f"WS segment {segment} complete: {audio_ms:.0f}ms audio")
    
    # After first segment completes, subsequent segments use batch mode
    self._is_first_segment = False
    self._first_audio_received = False  # Reset for next segment TTFB
```

**Sources:** [pipecat_bots/magpie_websocket_tts.py:546-558](), [pipecat_bots/magpie_websocket_tts.py:430-438]()

## WebSocket Message Protocol

```mermaid
sequenceDiagram
    participant Bot as MagpieWebSocketTTSService
    participant Server as TTS Server
    
    Note over Bot,Server: First Segment
    Bot->>Server: {"type": "text", "text": "Hello!", "mode": "stream", "preset": "conservative"}
    Server->>Bot: Binary: audio chunk 1
    Server->>Bot: Binary: audio chunk 2
    Server->>Bot: {"type": "segment_complete", "segment": 0, "audio_ms": 450}
    
    Note over Bot: _is_first_segment = False
    
    Note over Bot,Server: Subsequent Segments
    Bot->>Server: {"type": "text", "text": "How are you?", "mode": "batch"}
    Server->>Bot: Binary: audio chunk 1
    Server->>Bot: Binary: audio chunk 2
    Server->>Bot: {"type": "segment_complete", "segment": 1, "audio_ms": 520}
    
    Bot->>Server: {"type": "close"}
    Server->>Bot: {"type": "done", "total_audio_ms": 970, "segments_generated": 2}
```

**Diagram: Adaptive Mode Message Flow**

Each text message includes the `mode` field to instruct the server which synthesis strategy to use. The server confirms completion with `segment_complete` messages, which the client uses to trigger the mode switch.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:546-564](), [pipecat_bots/magpie_websocket_tts.py:430-438]()

## Configuration Parameters

The `InputParams` class [pipecat_bots/magpie_websocket_tts.py:170-178]() provides configuration options for adaptive streaming:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_adaptive_mode` | `bool` | `True` | Enable adaptive streaming (if `False`, all segments use batch mode) |
| `streaming_preset` | `str` | `"conservative"` | Preset for first segment: `"aggressive"`, `"balanced"`, or `"conservative"` |
| `sentence_pause_ms` | `int` | `250` | Milliseconds of silence between sentences for natural rhythm |

**Example Configuration:**

```python
from pipecat_bots.magpie_websocket_tts import MagpieWebSocketTTSService

tts = MagpieWebSocketTTSService(
    server_url="http://localhost:8001",
    voice="aria",
    params=MagpieWebSocketTTSService.InputParams(
        use_adaptive_mode=True,
        streaming_preset="balanced",  # ~280ms TTFB
        sentence_pause_ms=200         # Shorter pauses for faster speech
    )
)
```

**Sources:** [pipecat_bots/magpie_websocket_tts.py:170-178]()

## State Management

The service maintains several state variables to track adaptive mode behavior:

```mermaid
graph LR
    subgraph "MagpieWebSocketTTSService State [pipecat_bots/magpie_websocket_tts.py]"
        FirstSeg["_is_first_segment: bool<br/>Tracks current position in response"]
        StreamActive["_stream_active: bool<br/>Overall stream status"]
        FirstAudio["_first_audio_received: bool<br/>TTFB metrics tracking"]
        BoundaryQueue["_segment_sentence_boundary_queue: deque[bool]<br/>Pause injection coordination"]
    end
    
    subgraph "State Transitions"
        StartFrame["StartFrame:<br/>_is_first_segment = True"]
        SegComplete["segment_complete message:<br/>_is_first_segment = False<br/>_first_audio_received = False"]
        Done["done message:<br/>_is_first_segment = True"]
        Interrupt["InterruptionFrame:<br/>_is_first_segment = True<br/>_gen += 1"]
    end
    
    FirstSeg --> StartFrame
    FirstSeg --> SegComplete
    FirstSeg --> Done
    FirstSeg --> Interrupt
```

**Diagram: Adaptive Mode State Variables**

Key state transitions:
- **Initialization/Start:** `_is_first_segment = True` to begin new response with streaming mode [pipecat_bots/magpie_websocket_tts.py:330-336]().
- **Segment Complete:** `_is_first_segment = False` to switch subsequent segments to batch mode [pipecat_bots/magpie_websocket_tts.py:437-438]().
- **Stream Done:** `_is_first_segment = True` to reset for next response [pipecat_bots/magpie_websocket_tts.py:458-468]().
- **Interruption:** `_is_first_segment = True` and `_gen += 1` to invalidate stale audio and reset mode [pipecat_bots/magpie_websocket_tts.py:290-322]().

**Sources:** [pipecat_bots/magpie_websocket_tts.py:218-224](), [pipecat_bots/magpie_websocket_tts.py:318-322](), [pipecat_bots/magpie_websocket_tts.py:430-438](), [pipecat_bots/magpie_websocket_tts.py:458-468]()

## Interruption Handling

When an interruption occurs (user speaks over the bot), the adaptive mode state is reset to ensure the next response starts with streaming mode [pipecat_bots/magpie_websocket_tts.py:290-322]():

```python
async def _handle_interruption(self, frame: InterruptionFrame, direction: FrameDirection):
    """Handle interruption by resetting state and cancelling server generation."""
    # Stop any metrics
    await self.stop_all_metrics()
    
    # Increment generation to invalidate any in-flight audio
    self._gen += 1
    
    # Send cancel message to immediately stop server generation
    if self._websocket:
        try:
            await self._websocket.send(json.dumps({"type": "cancel"}))
        except Exception as e:
            logger.debug(f"Failed to send cancel: {e}")
    
    # Reset local state for next response
    self._stream_active = False
    self._stream_start_time = None
    self._first_audio_received = False
    self._is_first_segment = True  # Next response starts with streaming
    self._segment_sentence_boundary_queue.clear()
```

The `_is_first_segment` flag is explicitly reset to `True` during interruption handling [pipecat_bots/magpie_websocket_tts.py:321-321]() to ensure the next utterance benefits from fast TTFB streaming mode, regardless of where in the previous response the interruption occurred.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:290-322]()

## Performance Characteristics

The adaptive streaming approach provides measurable latency benefits:

| Metric | All-Batch Mode | Adaptive Mode (conservative) | Improvement |
|--------|----------------|------------------------------|-------------|
| **First Segment TTFB** | ~800ms | ~370ms | ~40-50% faster |
| **Subsequent Segments** | ~800ms | ~800ms | Same (batch) |
| **Overall Quality** | High throughout | High (slight reduction in first segment only) | Minimal impact |

The TTFB improvement for the first segment directly reduces voice-to-voice latency, which is the most perceptible metric for conversational AI responsiveness. See [10.1 Voice-to-Voice Latency]() for comprehensive latency analysis.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:157-159](), [pipecat_bots/magpie_websocket_tts.py:172-174](), [docs/magpie-tts-streaming-plan.md:207-211]()

## Disabling Adaptive Mode

To disable adaptive streaming and use batch mode for all segments:

```python
tts = MagpieWebSocketTTSService(
    server_url="http://localhost:8001",
    voice="aria",
    params=MagpieWebSocketTTSService.InputParams(
        use_adaptive_mode=False  # All segments use batch mode
    )
)
```

When `use_adaptive_mode=False`, the `run_tts()` method skips mode selection logic [pipecat_bots/magpie_websocket_tts.py:549-557]() and no `mode` field is included in text messages, causing the server to default to batch mode for all segments.

This configuration is useful for:
- Debugging quality issues by ensuring consistent synthesis settings.
- Scenarios where latency is not critical (e.g., offline processing).
- Comparing quality differences between streaming and batch modes.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:549-557]()

---

