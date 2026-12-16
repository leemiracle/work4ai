<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 7 Bot Implementations · fetched 2026-11-25 -->

# Bot Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_interleaved_streaming.py](pipecat_bots/bot_interleaved_streaming.py)
- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)
- [pipecat_bots/modal/bot_modal.py](pipecat_bots/modal/bot_modal.py)

</details>



## Purpose and Scope

This document describes the bot implementations that orchestrate the Nemotron Voice Agent system using the Pipecat framework. Bots connect the ASR, LLM, and TTS services into a complete conversational pipeline with voice activity detection, turn management, and latency optimization.

For details about the underlying services (ASR, TTS, LLM), see [Services Deep Dive](#6). For high-level system architecture and deployment options, see [Architecture Overview](#3).

---

## Bot Variants Overview

The repository provides three primary bot implementations optimized for different deployment scenarios:

| Bot File | Pipeline Strategy | LLM Backend | TTS Mode | Turn Detection | Primary Use Case |
|----------|------------------|-------------|----------|----------------|------------------|
| `bot_interleaved_streaming.py` | Buffered LLM with early TTS start | `LlamaCppBufferedLLMService` (single-slot, 100% KV cache) | Adaptive (streaming first, batch subsequent) | `LocalSmartTurnAnalyzerV3` | Latency-optimized single-GPU deployment |
| `bot_vllm.py` | Sentence aggregation after full generation | `OpenAILLMService` → vLLM | Adaptive (streaming first, batch subsequent) | `LocalSmartTurnAnalyzerV3` | Production multi-GPU deployment |
| `bot_modal.py` | Modal service discovery | `OpenAILLMService` → vLLM | Adaptive (streaming first, batch subsequent) | `LocalSmartTurnAnalyzerV3` | Local development with Modal-deployed services |

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:1-7]() [pipecat_bots/bot_vllm.py:1-6]() [pipecat_bots/modal/bot_modal.py:1-3]()

---

## Pipecat Pipeline Architecture

All bots follow a linear frame-processing pipeline orchestrated by Pipecat's `Pipeline` class. Frames flow through sequential processors, each transforming or analyzing the data stream.

### Frame Flow Diagram

```mermaid
graph LR
    subgraph "Input Stage"
        TransportIn["transport.input()"]
        RTVI["RTVIProcessor"]
    end
    
    subgraph "Speech-to-Text Stage"
        VAD["SileroVADAnalyzer<br/>(VADParams)"]
        SmartTurn["LocalSmartTurnAnalyzerV3<br/>(SmartTurnParams)"]
        STT["NVidiaWebSocketSTTService"]
    end
    
    subgraph "LLM Processing Stage"
        CtxUser["context_aggregator.user()"]
        CtxTiming["ContextTimingWrapper"]
        LLM["LlamaCppBufferedLLMService<br/>or OpenAILLMService"]
    end
    
    subgraph "Text-to-Speech Stage"
        SentenceExt["SentenceAggregator"]
        TTS["MagpieWebSocketTTSService"]
    end
    
    subgraph "Output Stage"
        V2V["V2VMetricsProcessor"]
        TransportOut["transport.output()"]
        CtxAsst["context_aggregator.assistant()"]
    end
    
    subgraph "Optional Recording"
        AudioBuf["AudioBufferProcessor"]
    end
    
    TransportIn --> RTVI
    RTVI --> VAD
    VAD --> SmartTurn
    SmartTurn --> STT
    STT --> CtxUser
    CtxUser --> CtxTiming
    CtxTiming --> LLM
    LLM --> SentenceExt
    SentenceExt --> TTS
    TTS --> V2V
    V2V --> TransportOut
    TransportOut --> CtxAsst
    
    TransportIn -.parallel.-> AudioBuf
    V2V -.parallel.-> AudioBuf
```

**Pipeline Construction Pattern** (from `bot_interleaved_streaming.py`):

```python
pipeline = Pipeline(
    [
        transport.input(),
        rtvi,
        stt,
        context_aggregator.user(),
        context_timing,
        llm,
        tts,
        v2v_metrics,
        transport.output(),
        context_aggregator.assistant(),
    ]
)
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:226-244]() [pipecat_bots/bot_vllm.py:163-176]()

---

## bot_interleaved_streaming.py

The latency-optimized bot uses buffered LLM output with sentence-boundary streaming to start TTS synthesis as soon as the first sentence is available, while the LLM continues generating.

### Key Characteristics

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **LLM Service** | `LlamaCppBufferedLLMService` | Single-slot mode, 100% KV cache reuse |
| **TTS Service** | `MagpieWebSocketTTSService` | Adaptive mode: streaming for first segment, batch for subsequent |
| **Sentence Extraction** | Built into `LlamaCppBufferedLLMService` | First segment: 24 tokens, subsequent: 32 tokens |
| **Turn Detection** | `LocalSmartTurnAnalyzerV3` | `VAD_STOP_SECS`: 0.2s |
| **Recording** | Optional `AudioBufferProcessor` | Stereo: user (left channel), bot (right channel) |

### Service Configuration

Environment variables ([pipecat_bots/bot_interleaved_streaming.py:73-79]()):

```
NVIDIA_ASR_URL=ws://localhost:8080
NVIDIA_LLAMA_CPP_URL=http://localhost:8000
NVIDIA_TTS_URL=http://localhost:8001
ENABLE_RECORDING=false
```

### LLM Buffering Parameters

The buffered LLM service extracts sentences at token boundaries ([pipecat_bots/bot_interleaved_streaming.py:208-216]()):

- **First segment**: 24 tokens max, hard limit 24 tokens (enables fast TTS start).
- **Subsequent segments**: 32 tokens max, hard limit 96 tokens.
- **KV cache**: Single-slot operation ensures 100% cache reuse across conversation turns.

### Adaptive TTS Strategy

TTS mode switches per segment ([pipecat_bots/bot_interleaved_streaming.py:149-161]()):

1. **First segment** (streaming mode): Uses `streaming_preset="conservative"` for fast TTFB.
2. **Subsequent segments** (batch mode): Prioritizes quality over latency.

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:1-284]()

---

## bot_vllm.py

Production-oriented bot using vLLM for multi-GPU inference with full BF16 precision. It utilizes an OpenAI-compatible API and a custom `SentenceAggregator` to manage the transition from LLM text chunks to TTS synthesis.

### Key Characteristics

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **LLM Service** | `OpenAILLMService` | Connects to vLLM server at `/v1` |
| **TTS Service** | `MagpieWebSocketTTSService` | Adaptive mode enabled |
| **Sentence Extraction** | `SentenceAggregator` | Flushes on `LLMFullResponseEndFrame` |
| **Turn Detection** | `LocalSmartTurnAnalyzerV3` | `VAD_STOP_SECS`: 0.2s |

### LLM Integration

The bot uses standard `OpenAILLMService` but disables reasoning/thinking modes for faster response times ([pipecat_bots/bot_vllm.py:118-132]()):

```python
llm = OpenAILLMService(
    api_key=NVIDIA_LLM_API_KEY,
    base_url=NVIDIA_LLM_URL,
    model=NVIDIA_LLM_MODEL,
    params=OpenAILLMService.InputParams(
        extra={
            "extra_body": {
                "chat_template_kwargs": {"enable_thinking": False}
            }
        }
    )
)
```

**Sources:** [pipecat_bots/bot_vllm.py:1-176]()

---

## bot_modal.py

Designed for users running AI services on the Modal platform. It uses dynamic endpoint discovery to locate ASR, LLM, and TTS instances deployed as Modal functions or classes.

### Service Discovery Pattern

The bot queries Modal for the web URLs of deployed services ([pipecat_bots/modal/bot_modal.py:54-64]()):

```python
asr_instance = modal.Cls.from_name("nemotron-asr-server", "NemotronASRModel")()
NVIDIA_ASR_URL = os.getenv("NVIDIA_ASR_URL", asr_instance.api.get_web_url().replace("https://", "wss://"))

llm_instance = modal.Function.from_name("nemotron-nano-vllm", "serve")
NVIDIA_LLM_URL = os.getenv("NVIDIA_LLM_URL", llm_instance.get_web_url() + "/v1")

tts_instance = modal.Cls.from_name("magpie-tts-server", "MagpieTTSServer")()
NVIDIA_TTS_URL = os.getenv("NVIDIA_TTS_URL", tts_instance.api.get_web_url())
```

**Sources:** [pipecat_bots/modal/bot_modal.py:1-182]()

---

## Pipeline Components Deep Dive

### Transport Layer

The `transport` object handles WebRTC, Daily.co, or Twilio connections. Transport parameters configure VAD and turn analyzers ([pipecat_bots/bot_interleaved_streaming.py:112-131]()):

```python
transport_params = {
    "daily": lambda: DailyParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
        turn_analyzer=LocalSmartTurnAnalyzerV3(params=SmartTurnParams()),
    ),
    "webrtc": lambda: TransportParams(...),
}
```

### VAD and Turn Detection

- **SileroVADAnalyzer**: Voice Activity Detection with configurable silence threshold (`VAD_STOP_SECS = 0.2`).
- **LocalSmartTurnAnalyzerV3**: Sophisticated turn-taking logic that analyzes conversation flow to determine when a user has finished their turn.

### STT Service Integration

`NVidiaWebSocketSTTService` wraps the ASR WebSocket connection ([pipecat_bots/bot_interleaved_streaming.py:144-147]()):

```python
stt = NVidiaWebSocketSTTService(
    url=NVIDIA_ASR_URL,
    sample_rate=16000,
)
```

### Metrics and Monitoring

- **V2VMetricsProcessor**: Measures voice-to-voice response latency from user silence to bot audio output.
- **AudioBufferProcessor**: Optional stereo recording of the conversation (User: left, Bot: right).

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:112-183]()

---

## Service Integration Diagram

This diagram maps bot components to actual service class names and their relationships:

```mermaid
graph TB
    subgraph "Bot Pipeline Orchestration"
        BotMain["run_bot()<br/>[bot_interleaved_streaming.py:134]"]
        PipelineObj["Pipeline(processors)<br/>[bot_interleaved_streaming.py:244]"]
    end
    
    subgraph "Custom Services"
        STTService["NVidiaWebSocketSTTService<br/>[nvidia_stt.py]"]
        LLMService["LlamaCppBufferedLLMService<br/>[llama_cpp_buffered_llm.py]"]
        VLLMService["OpenAILLMService<br/>(vLLM backend)"]
        TTSService["MagpieWebSocketTTSService<br/>[magpie_websocket_tts.py]"]
        V2VProc["V2VMetricsProcessor<br/>[v2v_metrics.py]"]
    end
    
    subgraph "Pipecat Core"
        VAD["SileroVADAnalyzer"]
        SmartTurn["LocalSmartTurnAnalyzerV3"]
        CtxAgg["LLMContextAggregatorPair"]
        SentAgg["SentenceAggregator"]
    end
    
    subgraph "External Backends"
        ASRServer["ASR WebSocket Server<br/>:8080"]
        LLMServer["llama.cpp or vLLM<br/>:8000"]
        TTSServer["Magpie TTS Server<br/>:8001"]
    end
    
    BotMain --> PipelineObj
    PipelineObj --> VAD
    VAD --> SmartTurn
    SmartTurn --> STTService
    STTService --> CtxAgg
    CtxAgg --> LLMService
    CtxAgg --> VLLMService
    LLMService --> SentAgg
    VLLMService --> SentAgg
    SentAgg --> TTSService
    TTSService --> V2VProc
    
    STTService -->|"WS"| ASRServer
    LLMService -->|"HTTP"| LLMServer
    VLLMService -->|"HTTP"| LLMServer
    TTSService -->|"WS"| TTSServer
```

**Sources:** [pipecat_bots/bot_interleaved_streaming.py:134-244]() [pipecat_bots/bot_vllm.py:118-176]()

---

