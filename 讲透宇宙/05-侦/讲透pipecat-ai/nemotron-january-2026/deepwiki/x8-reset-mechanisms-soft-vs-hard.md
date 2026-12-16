<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Reset Mechanisms (Soft vs Hard) · fetched 2026-11-25 -->

# Reset Mechanisms (Soft vs Hard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/stt-truncation-debugging.md](docs/stt-truncation-debugging.md)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



## Purpose and Scope

This document explains the two-phase reset mechanism used by the ASR service to finalize speech transcription. The ASR server supports both **soft resets** (fast, state-preserving) and **hard resets** (complete, with padding and state cleanup). Understanding these mechanisms is critical for optimizing voice-to-voice latency while maintaining transcription accuracy.

For broader ASR service architecture, see [6.1 ASR Service Architecture](). For the WebSocket protocol details, see [6.1.3 ASR WebSocket Protocol]().

---

## Overview

The ASR service processes audio in a streaming manner, accumulating audio buffers and emitting interim transcripts as speech progresses. When the user stops speaking, the system must finalize the transcription. The two-phase reset mechanism addresses competing requirements:

| Requirement | Solution |
|-------------|----------|
| **Fast UI response** | Soft reset returns current text immediately (~0ms latency) |
| **Complete transcription** | Hard reset adds padding to capture trailing words (~50-100ms latency) |
| **State consistency** | Hard reset clears decoder state to prevent corruption |
| **Memory bounding** | Hard reset clears all accumulated state between turns |

The bot pipeline triggers a **soft reset** when Voice Activity Detection (VAD) detects silence, then a **hard reset** when turn-taking logic confirms the user has finished speaking.

**Sources:** [src/nemotron_speech/server.py:485-575](), [pipecat_bots/nvidia_stt.py:186-211]()

---

## Soft Reset (finalize=False)

### Characteristics

A soft reset returns the current accumulated transcription without additional processing:

- **Latency:** ~0ms (no inference, just returns stored text).
- **Completeness:** Returns `current_text` as-is from streaming inference.
- **State Preservation:** All state remains intact (decoder, encoder cache, audio buffer).
- **Use Case:** Provides quick feedback for UI updates and turn-taking decisions.

### Implementation

When the client sends `{"type": "reset", "finalize": false}`, the server immediately returns the current cumulative text without any processing:

```python
# server.py lines 485-502
if not finalize:
    # SOFT RESET: Return current text without processing
    text = session.current_text
    
    await session.websocket.send_str(json.dumps({
        "type": "transcript",
        "text": text,
        "is_final": True,
        "finalize": False  # Tell client this was soft reset
    }))
    
    # Keep all state intact - decoder, encoder, audio buffer
    return
```

The `current_text` is already cumulative—it contains all transcribed text from the session start. The server does **not** process additional audio or finalize the decoder output.

### When Used

Soft resets are triggered by `VADUserStoppedSpeakingFrame` in the bot pipeline (typically after ~340ms silence configured via `stop_secs`):

```python
# nvidia_stt.py lines 205-211
if isinstance(frame, VADUserStoppedSpeakingFrame):
    self._waiting_for_final = True
    await self._send_reset(finalize=False)  # Soft reset
```

This allows the pipeline to get stable text quickly for turn-taking decisions without waiting for complete finalization.

**Sources:** [src/nemotron_speech/server.py:485-502](), [pipecat_bots/nvidia_stt.py:205-211](), [docs/stt-truncation-debugging.md:161-161]()

---

## Hard Reset (finalize=True)

### Characteristics

A hard reset performs complete finalization with padding and state cleanup:

- **Latency:** ~50-100ms (requires inference with padding).
- **Completeness:** Captures trailing words using `keep_all_outputs=True`.
- **State Management:** Resets decoder state to prevent corruption from multiple resets.
- **Memory Bounding:** Clears all accumulated state to prevent unbounded growth.

### Padding Mechanism

Hard resets add silence padding to the audio buffer before final processing. The padding duration is calculated as:

```
padding_frames = (right_context + 1) * shift_frames
```

With `right_context=1` (default) and `shift_frames=16`, this equals `(1+1) * 16 = 32 frames = 320ms` of silence.

```python
# server.py lines 509-513
padding_samples = self.final_padding_frames * self.hop_samples
silence_padding = np.zeros(padding_samples, dtype=np.float32)
session.accumulated_audio = np.concatenate([session.accumulated_audio, silence_padding])
```

This padding provides:
1. **Right context** for the encoder to process the final audio frames [docs/stt-truncation-debugging.md:23-23]().
2. **Decoder finalization** time to gain confidence and emit buffered hypotheses [docs/stt-truncation-debugging.md:24-24]().

### Processing with keep_all_outputs

After padding, the server processes the final chunk with `keep_all_outputs=True`, which forces the RNN-T decoder to emit all remaining hypotheses, including trailing words [src/nemotron_speech/server.py:630-630]().

### State Cleanup

After emitting the final transcript, hard reset clears all session state via `_init_session(session)` [src/nemotron_speech/server.py:574-574](). This prevents:
- **Memory growth** from accumulating audio across multiple turns.
- **Decoder corruption** from repeated hard resets on the same decoder state.
- **Hypothesis accumulation** that could cause confusion in multi-turn conversations.

### When Used

Hard resets are triggered by `UserStoppedSpeakingFrame` after turn-taking logic confirms the user has finished:

```python
# nvidia_stt.py lines 186-196
if isinstance(frame, UserStoppedSpeakingFrame):
    if self._waiting_for_final:
        # Hold this frame until final transcript arrives from hard reset
        self._pending_user_stopped_frame = frame
        # Send HARD reset to capture trailing words
        await self._send_reset(finalize=True)
        return  # Don't pass through yet
```

**Sources:** [src/nemotron_speech/server.py:504-575](), [pipecat_bots/nvidia_stt.py:186-196](), [docs/stt-truncation-debugging.md:13-26]()

---

## Reset Flow in Bot Pipeline

### Timing Sequence

The following diagram shows how the two resets are coordinated during a typical turn:

```mermaid
sequenceDiagram
    participant User
    participant VAD as "SileroVADAnalyzer"
    participant STT as "NVidiaWebSocketSTTService"
    participant ASR as "ASRServer"
    participant Turn as "LocalSmartTurnAnalyzerV3"
    
    Note over User: Speaking...
    User->>ASR: Audio stream (via WebSocket)
    ASR-->>STT: Interim transcripts
    
    Note over User: Stops speaking
    User->>VAD: Silence (340ms)
    VAD->>STT: VADUserStoppedSpeakingFrame
    
    Note over STT: Set _waiting_for_final = True
    STT->>ASR: {"type": "reset", "finalize": false}
    
    Note over ASR: Return current_text<br/>~0ms latency
    ASR-->>STT: {"is_final": true, "finalize": false, "text": "..."}
    
    Note over STT: Push InterimTranscriptionFrame
    
    STT->>Turn: Process for turn decision
    Turn->>STT: UserStoppedSpeakingFrame
    
    Note over STT: Hold UserStoppedSpeakingFrame
    STT->>ASR: {"type": "reset", "finalize": true}
    
    Note over ASR: Add 320ms padding<br/>keep_all_outputs=True
    ASR-->>STT: {"is_final": true, "finalize": true, "text": "delta"}
    
    Note over STT: Push TranscriptionFrame<br/>Release UserStoppedSpeakingFrame
    STT->>Turn: UserStoppedSpeakingFrame
```

### Frame Ordering

The `NVidiaWebSocketSTTService` holds `UserStoppedSpeakingFrame` until the hard reset response arrives [pipecat_bots/nvidia_stt.py:186-196](). This ensures proper frame ordering at downstream aggregators, ensuring the final transcript is received before the turn-end signal.

**Sources:** [pipecat_bots/nvidia_stt.py:186-299](), [docs/stt-truncation-debugging.md:98-112]()

---

## Server-Side Deduplication

### Delta Emission

The server tracks `last_emitted_text` to avoid sending duplicate text on hard resets:

```python
# server.py lines 529-543
# Server-side deduplication: only send the delta (new portion)
if final_text.startswith(session.last_emitted_text):
    delta_text = final_text[len(session.last_emitted_text):].lstrip()
else:
    # ASR corrected earlier text - send full text
    delta_text = final_text
    
# Update tracking state before sending
session.last_emitted_text = final_text

# Send only the delta to client
await session.websocket.send_str(json.dumps({
    "type": "transcript",
    "text": delta_text,
    "is_final": True,
    "finalize": True
}))
```

### Example

```
Session start:
- User speaks: "hello there"
- Streaming inference: current_text = "hello there"

Soft reset (VAD):
- Returns: "hello there"
- last_emitted_text = "" (soft reset doesn't update this)

Hard reset (turn end):
- User said: "hello there and"
- Padding captures: "and"
- final_text = "hello there and"
- Delta: "and"
- Emits: "and"
- Updates: last_emitted_text = "hello there and"
```

**Sources:** [src/nemotron_speech/server.py:529-556]()

---

## State Comparison

| State Component | Soft Reset | Hard Reset |
|----------------|------------|------------|
| `accumulated_audio` | Preserved | Cleared |
| `emitted_frames` | Preserved | Reset to 0 |
| `cache_last_channel` | Preserved | Re-initialized |
| `cache_last_time` | Preserved | Re-initialized |
| `cache_last_channel_len` | Preserved | Re-initialized |
| `previous_hypotheses` | Preserved | Reset to None |
| `pred_out_stream` | Preserved | Reset to None |
| `current_text` | Preserved | Reset to "" |
| `last_emitted_text` | Unchanged | Reset to "" |
| `overlap_buffer` | Unchanged | Reset to None |

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> SessionInit: _init_session()
    
    SessionInit --> Streaming: Audio arrives
    state Streaming {
        [*] --> AccumulatingAudio
        AccumulatingAudio --> ProcessingChunk: shift_frames available
        ProcessingChunk --> AccumulatingAudio: Update current_text
    }
    
    Streaming --> SoftReset: VAD silence (finalize=False)
    SoftReset --> Streaming: State preserved
    
    Streaming --> HardReset: Turn end (finalize=True)
    state HardReset {
        [*] --> AddPadding
        AddPadding --> ProcessFinal
        ProcessFinal --> EmitDelta
        EmitDelta --> ClearState
    }
    
    HardReset --> SessionInit: _init_session()
```

**Sources:** [src/nemotron_speech/server.py:239-271](), [src/nemotron_speech/server.py:452-575]()

---

## Protocol Messages

### Client to Server

#### Soft Reset Request
```json
{
  "type": "reset",
  "finalize": false
}
```

#### Hard Reset Request
```json
{
  "type": "reset",
  "finalize": true
}
```

### Server to Client

#### Soft Reset Response
```json
{
  "type": "transcript",
  "text": "hello there",
  "is_final": true,
  "finalize": false
}
```

#### Hard Reset Response
```json
{
  "type": "transcript",
  "text": "and",
  "is_final": true,
  "finalize": true
}
```

**Sources:** [pipecat_bots/nvidia_stt.py:213-240](), [src/nemotron_speech/server.py:301-309]()

---

## Measured Performance

From bot metrics in typical conversations:

| Reset Type | Latency | Use Case |
|-----------|---------|----------|
| Soft Reset | 0-5ms | Quick UI feedback, turn-taking input |
| Hard Reset | 50-100ms | Complete transcription with trailing words |

The soft reset provides near-instant feedback for responsive UI updates, while the hard reset ensures accuracy at the cost of additional latency by processing the `final_padding_frames` [src/nemotron_speech/server.py:174-174]().

**Sources:** [src/nemotron_speech/server.py:452-527](), [pipecat_bots/nvidia_stt.py:450-462](), [docs/stt-truncation-debugging.md:109-112]()

---

