<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 6 Services Deep Dive · fetched 2026-11-25 -->

# Services Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This page provides detailed technical documentation of the three core services that power the Nemotron voice agent: **ASR (Automatic Speech Recognition)**, **TTS (Text-to-Speech)**, and **LLM (Large Language Model)**. Each service runs as an independent server with its own communication protocol, state management, and optimization strategies.

For information about deploying these services locally or to the cloud, see [Local Deployment](#4) and [Cloud Deployment](#5). For information about how bots connect to and orchestrate these services, see [Bot Implementations](#7).

---

## 6.1 ASR Service Architecture

The ASR service implements a WebSocket-based streaming server that transcribes audio in real-time using the Nemotron Speech model. The server is implemented in the `ASRServer` class, which manages multiple concurrent client connections, each with independent state.

### Core Components

```mermaid
graph TB
    subgraph "ASRServer Class"
        Server["ASRServer<br/>src/nemotron_speech/server.py:73-686"]
        Model["NeMo ASR Model<br/>nvidia/nemotron-speech-streaming-en-0.6b"]
        Lock["inference_lock<br/>asyncio.Lock"]
        Sessions["sessions: dict[str, ASRSession]"]
        
        Server --> Model
        Server --> Lock
        Server --> Sessions
    end
    
    subgraph "Per-Connection State"
        Session["ASRSession<br/>src/nemotron_speech/server.py:38-71"]
        AudioBuffer["accumulated_audio<br/>np.ndarray"]
        EncoderCache["cache_last_channel<br/>cache_last_time<br/>cache_last_channel_len"]
        DecoderState["previous_hypotheses<br/>pred_out_stream"]
        Metadata["emitted_frames: int<br/>current_text: str<br/>last_emitted_text: str<br/>overlap_buffer"]
        
        Session --> AudioBuffer
        Session --> EncoderCache
        Session --> DecoderState
        Session --> Metadata
    end
    
    subgraph "Request Handlers"
        WS["websocket_handler<br/>line 272"]
        HandleAudio["_handle_audio<br/>line 335"]
        ProcessChunk["_process_chunk<br/>line 367"]
        Reset["_reset_session<br/>line 452"]
        ProcessFinal["_process_final_chunk<br/>line 576"]
        
        WS --> HandleAudio
        HandleAudio --> ProcessChunk
        WS --> Reset
        Reset --> ProcessFinal
    end
    
    Sessions --> Session
    WS --> Session
```

**Sources:** [src/nemotron_speech/server.py:1-717]()

### Model Configuration

The ASR server loads the Nemotron Speech model with streaming-specific configuration:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model` | `nvidia/nemotron-speech-streaming-en-0.6b` | HuggingFace model name or local `.nemo` file path |
| `right_context` | `1` | Right context frames: `0`=80ms, `1`=160ms, `6`=560ms, `13`=1.12s |
| `att_context_size` | `[70, right_context]` | Attention context for encoder: 70 left frames, variable right frames |
| `sample_rate` | `16000` | Audio sampling rate (16kHz PCM) |

The model is configured with greedy decoding for Blackwell GPU compatibility [src/nemotron_speech/server.py:135-146]():

```python
self.model.change_decoding_strategy(
    decoding_cfg=OmegaConf.create({
        'strategy': 'greedy',
        'greedy': {
            'max_symbols': 10,
            'loop_labels': False,
            'use_cuda_graph_decoder': False,
        }
    })
)
```

**Sources:** [src/nemotron_speech/server.py:76-103](), [src/nemotron_speech/server.py:107-149]()

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant WS as "websocket_handler"
    participant Session as "ASRSession"
    participant Init as "_init_session"
    
    Client->>WS: Connect WebSocket
    WS->>Session: Create new ASRSession(id, websocket)
    WS->>Init: Initialize session
    Init->>Session: Set cache = get_initial_cache_state()
    Init->>Session: accumulated_audio = []
    Init->>Session: emitted_frames = 0
    Init->>Session: Reset decoder state
    WS->>Client: {"type": "ready"}
    
    Note over Client,Session: Session is ready for audio streaming
    
    loop Until disconnect
        Client->>WS: Binary audio chunks OR<br/>JSON control messages
        WS->>Session: Update state
    end
    
    Client->>WS: Disconnect
    WS->>Session: Delete session from registry
```

Each WebSocket connection gets a unique `ASRSession` object [src/nemotron_speech/server.py:38-71]() that maintains:

- **Audio accumulation**: All received audio since last hard reset [src/nemotron_speech/server.py:46]()
- **Encoder cache**: Streaming state for incremental mel processing [src/nemotron_speech/server.py:51-54]()
- **Decoder state**: Hypothesis and prediction stream for text generation [src/nemotron_speech/server.py:57-58]()
- **Frame tracking**: Count of mel frames already processed [src/nemotron_speech/server.py:49]()
- **Text tracking**: Current cumulative transcript and last emitted text [src/nemotron_speech/server.py:61-65]()

**Sources:** [src/nemotron_speech/server.py:272-333](), [src/nemotron_speech/server.py:239-271]()

---

## 6.1.1 Streaming Inference and Chunking

The ASR service processes audio incrementally using a sophisticated streaming pipeline that extracts new mel spectrogram frames from accumulated audio and feeds them to the model.

### Audio Processing Pipeline

```mermaid
graph LR
    subgraph "Audio Accumulation"
        Raw["Raw Audio Bytes<br/>16-bit PCM @ 16kHz"]
        Normalize["Normalize to float32<br/>÷ 32768.0"]
        Accumulate["Append to<br/>accumulated_audio"]
        
        Raw --> Normalize
        Normalize --> Accumulate
    end
    
    subgraph "Frame Extraction"
        Preprocess["Preprocessor<br/>mel, mel_len = model.preprocessor()"]
        FrameCheck["available_frames =<br/>mel.shape[-1] - 1"]
        NewFrames["new_frame_count =<br/>available - emitted_frames"]
        ExtractChunk["Extract chunk with<br/>pre_encode_cache"]
        
        Accumulate --> Preprocess
        Preprocess --> FrameCheck
        FrameCheck --> NewFrames
        NewFrames --> ExtractChunk
    end
    
    subgraph "Streaming Inference"
        StreamStep["conformer_stream_step<br/>keep_all_outputs=False"]
        UpdateCache["Update encoder cache<br/>Update decoder state"]
        UpdateFrames["emitted_frames += shift_frames"]
        ExtractText["Extract text from hypotheses"]
        
        ExtractChunk --> StreamStep
        StreamStep --> UpdateCache
        UpdateCache --> UpdateFrames
        StreamStep --> ExtractText
    end
```

**Sources:** [src/nemotron_speech/server.py:335-366](), [src/nemotron_speech/server.py:367-450]()

### Mel Spectrogram Chunking Strategy

The streaming approach processes audio in overlapping chunks to maintain continuous context:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `shift_frames` | 16 | New frames to process per chunk (~160ms at 10ms hop) [src/nemotron_speech/server.py:161]() |
| `pre_encode_cache_size` | 9 | Left-context frames for encoder (~90ms) [src/nemotron_speech/server.py:165]() |
| `hop_samples` | 160 | Audio samples per mel frame (10ms stride) [src/nemotron_speech/server.py:158]() |
| `drop_extra` | Config-driven | Pre-encoded frames to skip in encoder [src/nemotron_speech/server.py:168]() |

The chunking algorithm [src/nemotron_speech/server.py:389-408]():

1. **First chunk** (when `emitted_frames == 0`):
   - Extract frames `[0:shift_frames]` (no cache)
   - Set `drop_extra = 0`

2. **Subsequent chunks**:
   - Extract frames `[emitted_frames - pre_encode_cache_size : emitted_frames + shift_frames]`
   - Include `pre_encode_cache_size` left-context frames
   - Set `drop_extra = drop_extra_pre_encoded` to skip already-encoded cache frames

**Sources:** [src/nemotron_speech/server.py:152-189](), [src/nemotron_speech/server.py:389-433]()

---

## 6.1.2 Reset Mechanisms (Soft vs Hard)

The ASR service implements two distinct reset modes that provide different latency-quality tradeoffs.

### Reset Mode Comparison

| Aspect | Soft Reset (`finalize=False`) | Hard Reset (`finalize=True`) |
|--------|-------------------------------|------------------------------|
| **Latency** | ~0ms | ~50-100ms |
| **Audio Processing** | None | Adds padding + processes final chunk |
| **Decoder State** | Preserved | Reset completely |
| **Use Case** | Interim UI feedback | Turn-taking completion |

Soft reset implementation [src/nemotron_speech/server.py:485-502]() returns `current_text` immediately. Hard reset implementation [src/nemotron_speech/server.py:504-574]() adds silence padding and runs `conformer_stream_step` with `keep_all_outputs=True` [src/nemotron_speech/server.py:630]() to capture trailing words.

For details, see [ASR Service Architecture](#6.1).

**Sources:** [src/nemotron_speech/server.py:452-574]()

---

## 6.2 TTS Service Architecture

The TTS (Text-to-Speech) service synthesizes speech using the Magpie TTS model. It implements `MagpieWebSocketTTSService` which follows a token-by-token streaming pattern [pipecat_bots/magpie_websocket_tts.py:1-16]().

### Adaptive Mode Switching

The service optimizes latency by switching modes between segments [pipecat_bots/magpie_websocket_tts.py:157-160]():
- **First segment**: Uses `streaming` mode for fast TTFB (~370ms).
- **Subsequent segments**: Uses `batch` mode for higher audio quality.

### Audio Post-Processing

The service handles 22kHz audio [pipecat_bots/magpie_websocket_tts.py:59]() and performs text sanitization to remove emojis and normalize special characters [pipecat_bots/magpie_websocket_tts.py:81-99]().

For details, see [TTS Service Architecture](#6.2).

**Sources:** [pipecat_bots/magpie_websocket_tts.py:147-200]()

---

## 6.3 LLM Service Architecture

The system supports two LLM implementations: a buffered `llama.cpp` service for single-GPU setups and a `vLLM` service for multi-GPU production environments.

### Buffered LLM with llama.cpp

The `LlamaCppBufferedLLMService` connects directly to `llama.cpp`'s HTTP API [pipecat_bots/llama_cpp_buffered_llm.py:3-6](). It uses a `SentenceBuffer` [pipecat_bots/llama_cpp_buffered_llm.py:61]() to extract text at sentence boundaries while achieving ~100% KV cache reuse via single-slot operation [pipecat_bots/llama_cpp_buffered_llm.py:144]().

### KV Cache Management

The service tracks cache hit ratios through `LLMSlotMetricsFrame` [pipecat_bots/llama_cpp_buffered_llm.py:78-131](). By operating in a single slot, it avoids race conditions and ensures the context history remains cached for subsequent turns.

### vLLM Integration

For multi-GPU deployments, the system utilizes `vLLM` for high-throughput inference with BF16 precision. This implementation typically uses the standard OpenAI-compatible adapter in Pipecat.

For details, see [LLM Service Architecture](#6.3).

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-170](), [pipecat_bots/llama_cpp_buffered_llm.py:1-31]()

---

