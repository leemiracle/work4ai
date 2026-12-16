<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Streaming Inference and Chunking · fetched 2026-11-25 -->

# Streaming Inference and Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nemotron_speech/adaptive_stream.py](src/nemotron_speech/adaptive_stream.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



## Purpose and Scope

This page details the streaming inference architecture of the ASR service, focusing on how raw audio is accumulated, converted to mel spectrograms, chunked for processing, and fed through the encoder/decoder pipeline. Topics covered include audio buffering, mel frame extraction, pre-encode caching, and the incremental inference loop. For information about the two-phase reset mechanism and state management, see [Reset Mechanisms (Soft vs Hard)](6.1.2). For the WebSocket protocol and message formats, see [ASR WebSocket Protocol](6.1.3).

## Audio Accumulation and Processing Loop

The ASR service maintains a per-connection `ASRSession` object that accumulates all incoming audio into a single buffer. Audio arrives as binary WebSocket messages containing 16-bit PCM samples at 16kHz, which are converted to float32 normalized values and appended to the `accumulated_audio` buffer.

The processing strategy is incremental: the server maintains a counter `emitted_frames` tracking how many mel spectrogram frames have already been processed. When enough new audio arrives to produce `shift_frames` worth of new mel frames (typically 16 frames = 160ms), the system triggers chunk processing.

### Audio Data Flow and Chunking Logic

The following diagram illustrates the path from raw PCM input to the streaming inference step within `ASRServer`.

```mermaid
sequenceDiagram
    participant WS as "WebSocket Client"
    participant Handler as "ASRServer._handle_audio()"
    participant Buffer as "ASRSession.accumulated_audio"
    participant Process as "ASRServer._process_chunk()"
    participant Preprocessor as "model.preprocessor"
    participant Encoder as "model.conformer_stream_step"
    
    WS->>Handler: "Binary audio chunk (16-bit PCM)"
    Handler->>Handler: "Convert to float32 / 32768.0"
    Handler->>Buffer: "np.concatenate([accumulated_audio, audio_np])"
    
    Handler->>Handler: "Check: len(accumulated_audio) >= min_audio_for_chunk?"
    Note over Handler: "min_audio_for_chunk = (emitted_frames + shift_frames + 1) * hop_samples"
    
    alt "Enough audio for new chunk"
        Handler->>Process: "async run_in_executor()"
        Process->>Preprocessor: "preprocess ALL accumulated audio"
        Preprocessor-->>Process: "mel spectrogram, shape [B, C, T]"
        
        Process->>Process: "Extract chunk: [emitted_frames:emitted_frames+shift_frames]"
        Note over Process: "Include pre_encode_cache_size frames before if not first chunk"
        
        Process->>Encoder: "conformer_stream_step(chunk_mel, cache_state)"
        Encoder-->>Process: "transcription, updated caches"
        
        Process->>Handler: "Return text"
        Handler->>WS: "{'type': 'transcript', 'is_final': false}"
    else "Not enough audio yet"
        Handler->>Handler: "Wait for more audio"
    end
```

**Sources:** [src/nemotron_speech/server.py:335-366](), [src/nemotron_speech/server.py:381-450]()

The key insight is that the server always preprocesses the **entire** accumulated audio buffer, not just the new audio. This ensures deterministic mel spectrogram generation because the preprocessing window straddles chunk boundaries. The server then extracts only the newly available frames from the mel spectrogram.

## Session State Management

The `ASRSession` dataclass maintains all state required for incremental streaming:

| Field | Type | Purpose |
|-------|------|---------|
| `accumulated_audio` | `np.ndarray` | Complete audio buffer from session start, grows with each chunk |
| `emitted_frames` | `int` | Count of mel frames already sent to encoder |
| `cache_last_channel` | `torch.Tensor` | Encoder channel-wise attention cache |
| `cache_last_time` | `torch.Tensor` | Encoder temporal attention cache |
| `cache_last_channel_len` | `torch.Tensor` | Cache length metadata |
| `previous_hypotheses` | `Any` | Decoder beam search state |
| `pred_out_stream` | `Any` | Decoder streaming output state |
| `current_text` | `str` | Model's cumulative transcription output |

**Sources:** [src/nemotron_speech/server.py:38-71]()

The encoder caches store attention key-value pairs from previous chunks, enabling the model to maintain acoustic context across chunk boundaries. The decoder state tracks the beam search hypotheses and streaming prediction history, allowing the model to generate coherent text across multiple inference steps.

## Mel Spectrogram Generation and Frame Extraction

### Preprocessing Configuration

The ASR model uses a mel-filterbank preprocessor with the following characteristics derived from model configuration in `load_model()`:

- **Window stride:** 0.01 seconds (10ms hop between frames)
- **Sample rate:** 16kHz
- **Hop samples:** `hop_samples = int(window_stride * sample_rate)` = 160 samples/frame
- **Dither disabled:** `model.preprocessor.featurizer.dither = 0.0` for deterministic output

The preprocessing always operates on the full `accumulated_audio` buffer to ensure consistent feature extraction across chunk boundaries. The mel spectrogram tensor has shape `[batch=1, channels=80, time_frames]`.

**Sources:** [src/nemotron_speech/server.py:147-159]()

### Edge Frame Handling

A critical detail: the mel spectrogram generation produces one extra "edge frame" at the end that represents incomplete windowing. The streaming inference logic accounts for this by excluding the final frame when counting available frames in `_process_chunk()`:

```python
# Extract from _process_chunk()
available_frames = mel.shape[-1] - 1  # Exclude edge frame
new_frame_count = available_frames - session.emitted_frames

if new_frame_count < self.shift_frames:
    return session.current_text  # Not enough new frames
```

This ensures the server only processes complete, stable mel frames. The `min_audio_for_chunk` calculation includes the `+1` to account for this:

```python
min_audio_for_chunk = (session.emitted_frames + self.shift_frames + 1) * self.hop_samples
```

**Sources:** [src/nemotron_speech/server.py:388-393](), [src/nemotron_speech/server.py:347]()

## Chunk Extraction Strategy

The system uses different extraction strategies for the first chunk versus subsequent chunks to manage the pre-encode cache:

```mermaid
graph TB
    subgraph "First Chunk Processing"
        FirstCheck["emitted_frames == 0?"]
        FirstExtract["Extract [0 : shift_frames]<br/>chunk_start=0, chunk_end=16<br/>drop_extra=0"]
    end
    
    subgraph "Subsequent Chunk Processing"
        SubCheck["emitted_frames > 0?"]
        SubExtract["Extract [emitted_frames - pre_encode_cache_size : emitted_frames + shift_frames]<br/>chunk_start=emitted-9, chunk_end=emitted+16<br/>drop_extra=drop_extra (from model config)"]
    end
    
    FirstCheck -->|"Yes"| FirstExtract
    SubCheck -->|"Yes"| SubExtract
    
    FirstExtract --> Inference["conformer_stream_step()"]
    SubExtract --> Inference
    
    Inference --> UpdateFrames["emitted_frames += shift_frames"]
    
    style FirstExtract fill:#f9f9f9
    style SubExtract fill:#f9f9f9
```

**Sources:** [src/nemotron_speech/server.py:396-408]()

### Pre-Encode Cache Mechanism

The `pre_encode_cache_size` (typically 9 frames = 90ms) provides left-context for the encoder's convolutional layers. Subsequent chunks include these overlapping frames, but the encoder is configured with `drop_extra_pre_encoded` to skip redundant computation on these frames. This balances context preservation with computational efficiency.

The streaming configuration is derived from the model at initialization:

```python
# From load_model()
scfg = self.model.encoder.streaming_cfg
self.shift_frames = scfg.shift_size[1]  # Typically 16 frames
pre_cache = scfg.pre_encode_cache_size
self.pre_encode_cache_size = pre_cache[1]  # Typically 9 frames
self.drop_extra = scfg.drop_extra_pre_encoded
```

**Sources:** [src/nemotron_speech/server.py:151-168]()

## Streaming Inference Step

The core of the incremental processing is the `conformer_stream_step()` method, which takes a mel chunk and cache state, produces a transcription update, and returns updated cache state.

### Code-to-System Mapping: conformer_stream_step

The following diagram maps the high-level inference step to the specific code entities in `ASRServer._process_chunk()`.

```mermaid
flowchart LR
    subgraph Inputs
        ChunkMel["chunk_mel<br/>[1, 80, chunk_frames]"]
        CacheChannel["ASRSession.cache_last_channel"]
        CacheTime["ASRSession.cache_last_time"]
        CacheLen["ASRSession.cache_last_channel_len"]
        PrevHyp["ASRSession.previous_hypotheses"]
        PrevPred["ASRSession.pred_out_stream"]
    end
    
    subgraph "ASRModel.conformer_stream_step()"
        Encoder["Encoder:<br/>Conformer blocks with<br/>cached attention"]
        Decoder["Decoder:<br/>RNNT streaming decoder<br/>with hypothesis tracking"]
    end
    
    subgraph Outputs
        PredOut["ASRSession.pred_out_stream (updated)"]
        TransText["transcribed_texts (new hypothesis)"]
        NewCacheChannel["ASRSession.cache_last_channel (updated)"]
        NewCacheTime["ASRSession.cache_last_time (updated)"]
        NewCacheLen["ASRSession.cache_last_channel_len (updated)"]
        NewHyp["ASRSession.previous_hypotheses (updated)"]
    end
    
    ChunkMel --> Encoder
    CacheChannel --> Encoder
    CacheTime --> Encoder
    CacheLen --> Encoder
    
    Encoder --> Decoder
    PrevHyp --> Decoder
    PrevPred --> Decoder
    
    Decoder --> PredOut
    Decoder --> TransText
    Encoder --> NewCacheChannel
    Encoder --> NewCacheTime
    Encoder --> NewCacheLen
    Decoder --> NewHyp
```

**Sources:** [src/nemotron_speech/server.py:411-429]()

The method signature from the actual invocation in `_process_chunk()`:

```python
(
    session.pred_out_stream,           # Updated decoder state
    transcribed_texts,                  # List of hypotheses
    session.cache_last_channel,        # Updated encoder cache
    session.cache_last_time,
    session.cache_last_channel_len,
    session.previous_hypotheses,       # Updated beam state
) = self.model.conformer_stream_step(
    processed_signal=chunk_mel,
    processed_signal_length=chunk_len,
    cache_last_channel=session.cache_last_channel,
    cache_last_time=session.cache_last_time,
    cache_last_channel_len=session.cache_last_channel_len,
    keep_all_outputs=False,            # True only for final chunk
    previous_hypotheses=session.previous_hypotheses,
    previous_pred_out=session.pred_out_stream,
    drop_extra_pre_encoded=drop_extra,
    return_transcription=True,
)
```

The `keep_all_outputs` parameter controls whether the decoder emits all accumulated text (used during finalization) or continues incremental output. For regular streaming chunks, this is `False`.

**Sources:** [src/nemotron_speech/server.py:411-429]()

## Frame Timing and Latency Parameters

The streaming latency is determined by several interrelated parameters:

| Parameter | Typical Value | Calculation | Duration |
|-----------|---------------|-------------|----------|
| `hop_samples` | 160 samples | `window_stride * sample_rate` | 10ms per frame |
| `shift_frames` | 16 frames | `scfg.shift_size[1]` | 160ms per chunk |
| `pre_encode_cache_size` | 9 frames | `scfg.pre_encode_cache_size[1]` | 90ms left context |
| `right_context` | 1 frame (default) | Command-line arg | 80-1120ms lookahead |

**Sources:** [src/nemotron_speech/server.py:156-161]()

### Right Context Options

The `right_context` parameter controls the encoder's attention lookahead window and directly affects latency:

```python
RIGHT_CONTEXT_OPTIONS = {
    0: "~80ms ultra-low latency",
    1: "~160ms low latency (recommended)",
    6: "~560ms balanced",
    13: "~1.12s highest accuracy",
}
```

At initialization, this is configured via `self.model.encoder.set_default_att_context_size([70, self.right_context])`.

**Sources:** [src/nemotron_speech/server.py:29-35](), [src/nemotron_speech/server.py:131-132]()

The default value of `1` (160ms) provides the recommended balance between latency and accuracy for conversational AI applications.

## Processing Timeline Example

Here's a concrete example showing frame processing over time with typical parameters:

```mermaid
gantt
    title "Frame Processing Timeline (shift_frames=16, pre_encode_cache=9)"
    dateFormat X
    axisFormat %L
    
    section "Accumulated Audio (in frames)"
    "Frames 0-17 (audio arrives)" :0, 17
    "Process chunk [0:16]" :done, 0, 16
    "Edge frame 17 excluded" :crit, 16, 17
    
    section "After First Chunk"
    "emitted_frames = 16" :milestone, 16, 16
    "Frames 0-33 (more audio)" :17, 33
    "Process chunk [7:32] (includes 9-frame cache)" :done, 7, 32
    "Edge frame 33 excluded" :crit, 32, 33
    
    section "After Second Chunk"
    "emitted_frames = 32" :milestone, 32, 32
    "Frames 0-49 (more audio)" :33, 49
    "Process chunk [23:48] (includes 9-frame cache)" :done, 23, 48
    "Edge frame 49 excluded" :crit, 48, 49
```

Each processing step:
1. Waits for `(emitted_frames + shift_frames + 1) * hop_samples` audio samples.
2. Preprocesses the entire accumulated buffer via `model.preprocessor`.
3. Extracts the relevant mel frame range (with pre-encode cache overlap).
4. Runs `conformer_stream_step()` with cached state.
5. Increments `emitted_frames` by `shift_frames`.
6. Returns the updated transcription.

**Sources:** [src/nemotron_speech/server.py:347-366](), [src/nemotron_speech/server.py:396-432]()

## Final Chunk Processing

When a hard reset occurs (e.g., end of utterance), the `_process_final_chunk()` method handles remaining audio differently:

1. **Padding:** Silence padding of `(right_context + 1) * shift_frames` is added to ensure the model has sufficient lookahead to finalize trailing words.
2. **Full Extraction:** The chunk includes ALL remaining mel frames, not just `shift_frames`.
3. **keep_all_outputs=True:** Forces the decoder to emit all accumulated hypotheses.

```python
# Extract final chunk with all remaining frames
if session.emitted_frames == 0:
    chunk_start = 0
else:
    chunk_start = session.emitted_frames - self.pre_encode_cache_size

chunk_mel = mel[:, :, chunk_start:]  # To end, not chunk_start:chunk_end
```

The `keep_all_outputs=True` flag ensures complete transcription output, capturing words that would otherwise remain in the decoder's internal buffer.

**Sources:** [src/nemotron_speech/server.py:576-635]()

---

