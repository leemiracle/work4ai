<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 3 Architecture Overview · fetched 2026-11-25 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/streaming-pipeline-architecture.md](docs/streaming-pipeline-architecture.md)

</details>



This page provides a high-level overview of the Nemotron Voice Agent system architecture, including the three-tier design (models, services, bots), core components, and deployment modes. It establishes the conceptual framework for understanding how the system operates.

For detailed information about specific subsystems, see:
- System Architecture details: [System Architecture](#3.1)
- Model specifications and capabilities: [Core Models](#3.2)
- Deployment configurations: [Deployment Modes](#3.3)
- Service implementation details: [Services Deep Dive](#6)
- Bot implementations: [Bot Implementations](#7)

## Three-Tier Architecture

The system follows a three-tier architecture that separates concerns between model hosting, service APIs, and application orchestration:

```mermaid
graph TB
    subgraph "Tier 3: Bot Layer (Pipecat Framework)"
        bot_interleaved["bot_interleaved_streaming.py"]
        bot_vllm["bot_vllm.py"]
        bot_simple["bot_simple_vad.py"]
    end
    
    subgraph "Tier 2: Service Layer"
        asr_service["ASR Service<br/>Port 8080<br/>server.py"]
        llm_service["LLM Service<br/>Port 8000<br/>llama.cpp or vLLM"]
        tts_service["TTS Service<br/>Port 8001<br/>tts_server.py"]
    end
    
    subgraph "Tier 1: Model Layer"
        asr_model["Nemotron Speech ASR<br/>nemotron-speech-streaming-en-0.6b<br/>~2.4GB"]
        llm_model["Nemotron 3 Nano LLM<br/>30B Parameters<br/>Q4/Q8/BF16"]
        tts_model["Magpie TTS<br/>magpie_tts_multilingual_357m<br/>~1.4GB"]
    end
    
    bot_interleaved --> asr_service
    bot_interleaved --> llm_service
    bot_interleaved --> tts_service
    
    bot_vllm --> asr_service
    bot_vllm --> llm_service
    bot_vllm --> tts_service
    
    bot_simple --> asr_service
    bot_simple --> llm_service
    bot_simple --> tts_service
    
    asr_service --> asr_model
    llm_service --> llm_model
    tts_service --> tts_model
```

**Tier 1: Model Layer** - Three NVIDIA open-source models provide the core AI capabilities. The ASR model converts speech to text, the LLM generates conversational responses, and the TTS model synthesizes speech output. Models are loaded from HuggingFace and can be quantized (Q4, Q8) or full precision (BF16).

**Tier 2: Service Layer** - Each model is wrapped in a service that provides network APIs. Services handle protocol details, streaming, batching, and resource management. They expose WebSocket or HTTP endpoints that isolate bot code from model implementation details.

**Tier 3: Bot Layer** - The Pipecat framework orchestrates interactions between services through a pipeline of processors. Bots handle conversation flow, context management, turn-taking, and metrics collection. Three bot variants optimize for different hardware configurations and latency requirements.

**Sources:** [README.md:5-8](), [README.md:185-193](), [docs/streaming-pipeline-architecture.md:18-21]()

## Core Components and Code Entities

The following diagram maps high-level components to their primary code entities:

```mermaid
graph LR
    subgraph "ASR Components"
        asr_server["src/nemotron_speech/server.py<br/>NemotronASRServer"]
        asr_client["pipecat_bots/nvidia_stt.py<br/>NVidiaWebSocketSTTService"]
        asr_modal["src/nemotron_speech/modal/<br/>asr_server_modal.py<br/>NemotronASRModel"]
    end
    
    subgraph "LLM Components"
        llm_buffered["pipecat_bots/<br/>llama_cpp_buffered_llm.py<br/>LlamaCppBufferedLLMService"]
        llm_vllm["src/nemotron_speech/modal/<br/>vllm_modal.py<br/>serve()"]
        sentence_buffer["pipecat_bots/<br/>sentence_buffer.py<br/>SentenceBuffer"]
    end
    
    subgraph "TTS Components"
        tts_server["src/nemotron_speech/tts_server.py<br/>MagpieTTSServer"]
        tts_client["pipecat_bots/<br/>magpie_websocket_tts.py<br/>MagpieWebSocketTTSService"]
        tts_modal["src/nemotron_speech/modal/<br/>tts_server_modal.py"]
    end
    
    subgraph "Pipeline Components"
        vad["SileroVADAnalyzer"]
        smart_turn["LocalSmartTurnAnalyzerV3"]
        context["LLMContextAggregatorPair"]
        v2v["pipecat_bots/v2v_metrics.py<br/>V2VMetricsProcessor"]
    end
    
    subgraph "Container Management"
        nemotron_sh["scripts/nemotron.sh"]
        start_unified["scripts/start_unified.sh"]
        dockerfile["Dockerfile.unified"]
    end
    
    asr_client --> asr_server
    asr_client --> asr_modal
    
    llm_buffered --> sentence_buffer
    
    tts_client --> tts_server
```

**Sources:** [docs/streaming-pipeline-architecture.md:7-21](), [README.md:68-76](), [README.md:206-222]()

## Service Communication Protocols

Each service tier uses a different communication protocol optimized for its specific requirements:

| Service | Protocol | Port | Client Class | Server Class |
|---------|----------|------|-------------|--------------|
| ASR | WebSocket | 8080 | `NVidiaWebSocketSTTService` | `NemotronASRServer` |
| LLM | HTTP (llamacpp) / HTTP (vLLM) | 8000 | `LlamaCppBufferedLLMService` / OpenAI client | llama.cpp server / vLLM |
| TTS | WebSocket | 8001 | `MagpieWebSocketTTSService` | `MagpieTTSServer` |

**ASR Protocol**: Bidirectional WebSocket streaming. Audio flows as 16-bit PCM at 16kHz from bot to service. Transcripts return as JSON with `{"type": "transcript", "text": "...", "is_final": bool}`. Control messages include soft reset (`finalize=False`) and hard reset (`finalize=True`) for state management. [docs/streaming-pipeline-architecture.md:58-62]()

**LLM Protocol**: HTTP with streaming responses. In llamacpp mode, uses custom `/completion` endpoint with buffered output (24 tokens first segment, 32 tokens subsequent). In vLLM mode, uses OpenAI-compatible `/v1/chat/completions` endpoint. Both support Server-Sent Events for token-by-token streaming. [docs/streaming-pipeline-architecture.md:33-35]()

**TTS Protocol**: WebSocket with adaptive mode control. Supports initialization messages, text submission with `mode: "stream"/"batch"`, and binary audio chunk delivery at 16-bit PCM 22kHz. Status messages include `segment_complete` with timing information. [docs/streaming-pipeline-architecture.md:37-39]()

**Sources:** [README.md:206-222](), [docs/streaming-pipeline-architecture.md:58-135]()

## Deployment Architecture

The system supports three deployment modes, each with different trade-offs:

```mermaid
graph TB
    subgraph "Local Deployment"
        unified["Unified Docker Container<br/>nemotron-unified:cuda13"]
        nemotron_script["scripts/nemotron.sh<br/>Container Manager"]
        start_script["scripts/start_unified.sh<br/>Service Launcher"]
        
        nemotron_script --> unified
        unified --> start_script
        start_script --> local_asr["ASR: 8080"]
        start_script --> local_llm["LLM: 8000<br/>Q8/Q4/vLLM modes"]
        start_script --> local_tts["TTS: 8001"]
    end
    
    subgraph "Modal Cloud Deployment"
        modal_asr["modal.Cls<br/>asr_server_modal.py<br/>~30s cold start"]
        modal_vllm["modal.Function<br/>vllm_modal.py<br/>~3min cold start"]
        modal_tts["modal.Cls<br/>tts_server_modal.py<br/>~60s cold start"]
    end
    
    subgraph "Pipecat Cloud Deployment"
        pcc_image["Dockerfile.bot<br/>Bot Container"]
        pcc_secrets["Secret Set<br/>NVIDIA_ASR_URL<br/>NVIDIA_LLM_URL<br/>NVIDIA_TTS_URL"]
        pcc_agent["pipecat cloud deploy<br/>Managed Agent"]
        
        pcc_image --> pcc_agent
        pcc_secrets --> pcc_agent
    end
    
    bot_local["bot_interleaved_streaming.py<br/>Local Execution"]
    bot_modal["pipecat_bots/modal/bot_modal.py"]
    
    bot_local --> local_asr
    bot_local --> local_llm
    bot_local --> local_tts
    
    bot_modal --> modal_asr
    bot_modal --> modal_vllm
    bot_modal --> modal_tts
    
    pcc_agent --> modal_asr
    pcc_agent --> modal_vllm
    pcc_agent --> modal_tts
```

**Local Deployment**: All services run in a single Docker container (`nemotron-unified:cuda13`) managed by [scripts/nemotron.sh](). Built for CUDA 13.1/Blackwell with PyTorch, NeMo, vLLM, and llama.cpp compiled from source. Build time is 2-3 hours. Supports three LLM modes: `llamacpp-q8` (32GB VRAM), `llamacpp-q4` (16GB VRAM for RTX 5090), and `vllm` (72GB VRAM for multi-GPU). [README.md:16-45]()

**Modal Cloud Deployment**: Services deployed as independent Modal functions/classes. Each service has its own GPU allocation and cold-start characteristics. ASR uses L40S with ~30s cold start, TTS uses A100 with ~60s cold start, vLLM uses A100 with ~3min cold start. [README.md:47-83]()

**Pipecat Cloud Deployment**: Entire bot packaged as a managed agent using [Dockerfile.bot](). Service URLs stored in secret sets. Supports scaling configuration with `min_agents` parameter. Deployed via `pipecat cloud deploy` command. [README.md:86-183]()

**Sources:** [README.md:16-183](), [README.md:280-292]()

## Pipeline Data Flow

The Pipecat pipeline processes audio frames through sequential processors:

```mermaid
graph LR
    audio_in["Audio Input<br/>User Speech"]
    transport["Transport<br/>Daily/Twilio/WebRTC"]
    
    rtvi["RTVIProcessor"]
    vad["SileroVADAnalyzer<br/>stop_secs: 0.2"]
    smart_turn["LocalSmartTurnAnalyzerV3"]
    stt["NVidiaWebSocketSTTService"]
    
    context_user["LLMContextAggregator<br/>.user()"]
    timing["ContextTimingWrapper"]
    llm["LlamaCppBufferedLLMService<br/>or OpenAI (vLLM)"]
    
    sentence["SentenceBuffer<br/>or SentenceAggregator"]
    tts["MagpieWebSocketTTSService"]
    v2v["V2VMetricsProcessor"]
    context_asst["LLMContextAggregator<br/>.assistant()"]
    
    audio_out["Audio Output<br/>Bot Speech"]
    
    audio_in --> transport
    transport --> rtvi
    rtvi --> vad
    vad --> smart_turn
    smart_turn --> stt
    stt --> context_user
    context_user --> timing
    timing --> llm
    llm --> sentence
    sentence --> tts
    tts --> v2v
    v2v --> context_asst
    context_asst --> audio_out
```

The pipeline implements a linear frame-processing architecture where each processor transforms or augments data frames:

1. **Transport Layer** - Handles WebRTC, Daily.co, or Twilio connections [README.md:195-203]()
2. **RTVIProcessor** - Manages client protocol communication
3. **SileroVADAnalyzer** - Detects voice activity with 0.2s silence threshold [docs/streaming-pipeline-architecture.md:111]()
4. **LocalSmartTurnAnalyzerV3** - Determines when user has finished speaking
5. **NVidiaWebSocketSTTService** - Streams audio to ASR service, returns transcripts [docs/streaming-pipeline-architecture.md:10]()
6. **LLMContextAggregator.user()** - Adds user message to conversation history
7. **ContextTimingWrapper** - Logs when messages reach LLM for latency tracking
8. **LlamaCppBufferedLLMService** - Generates response with KV cache reuse [docs/streaming-pipeline-architecture.md:11]()
9. **SentenceBuffer/SentenceAggregator** - Extracts complete sentences at boundaries [docs/streaming-pipeline-architecture.md:12]()
10. **MagpieWebSocketTTSService** - Synthesizes speech with adaptive streaming [docs/streaming-pipeline-architecture.md:13]()
11. **V2VMetricsProcessor** - Measures voice-to-voice latency [docs/streaming-pipeline-architecture.md:15]()
12. **LLMContextAggregator.assistant()** - Updates history with bot response

**Sources:** [docs/streaming-pipeline-architecture.md:7-21](), [README.md:224-234]()

## Model Quantization and Variants

The system supports multiple LLM quantization levels for different hardware configurations:

| Model Variant | File Extension | VRAM Required | Use Case | Mode Flag |
|---------------|---------------|---------------|----------|-----------|
| Q4 Quantization | `Q4_0.gguf` | ~16GB | RTX 5090 single-GPU | `--mode llamacpp-q4` |
| Q8 Quantization | `Q8_0.gguf` | ~32GB | DGX Spark, default | `--mode llamacpp-q8` |
| BF16 Full Precision | HF model path | ~72GB | Multi-GPU cloud | `--mode vllm` |

**Q4/Q8 Models**: Loaded from HuggingFace repository `unsloth/Nemotron-3-Nano-30B-A3B-GGUF`. Used with llama.cpp server in single-slot mode for 100% KV cache reuse. [README.md:294-311]()

**BF16 Model**: Loaded from HuggingFace repository `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16`. Used with vLLM server for OpenAI-compatible API. [README.md:220]()

**Sources:** [README.md:294-311](), [README.md:26-37]()

## Bot Variants and Use Cases

Three bot implementations optimize for different scenarios:

| Bot File | LLM Mode | Sentence Extraction | VAD | Use Case |
|----------|----------|-------------------|-----|----------|
| `bot_interleaved_streaming.py` | `LlamaCppBufferedLLMService` | `SentenceBuffer` | SmartTurn | Lowest latency single-GPU |
| `bot_simple_vad.py` | `LlamaCppBufferedLLMService` | `SentenceBuffer` | Fixed threshold | Simple VAD alternative |
| `bot_vllm.py` | OpenAI client (vLLM) | `SentenceAggregator` | SmartTurn | Production multi-GPU |

**bot_interleaved_streaming.py**: Optimized for voice-to-voice latency. Uses buffered LLM with 100% KV cache reuse. First sentence triggers TTS immediately with fast TTFB (~370ms). Achieves ~500-700ms V2V latency. [docs/streaming-pipeline-architecture.md:27-54]()

**bot_vllm.py**: Production variant for multi-GPU deployments. Generates complete response with vLLM, then splits into sentences with `SentenceAggregator`. [README.md:193]()

**Sources:** [README.md:185-222](), [docs/streaming-pipeline-architecture.md:25-54]()

## Container and Build Architecture

The local deployment uses a comprehensive build process:

```mermaid
graph TB
    subgraph "Dockerfile.unified"
        base["Base: CUDA 13.1<br/>Blackwell sm_121"]
        pytorch["PyTorch + NVRTC<br/>Compiled from source"]
        torchaudio["torchaudio"]
        nemo["NeMo Toolkit<br/>ASR/TTS"]
        vllm_build["vLLM<br/>Multi-GPU support"]
        llamacpp_build["llama.cpp<br/>Quantized models"]
        
        base --> pytorch
        pytorch --> torchaudio
        pytorch --> nemo
        pytorch --> vllm_build
        pytorch --> llamacpp_build
    end
    
    subgraph "Runtime: scripts/start_unified.sh"
        asr_start["ASR Service<br/>python server.py"]
        llm_start["LLM Service<br/>llama.cpp or vllm"]
        tts_start["TTS Service<br/>python tts_server.py"]
    end
    
    subgraph "Management: scripts/nemotron.sh"
        start_cmd["start [--mode MODE]"]
        stop_cmd["stop"]
        status_cmd["status"]
        logs_cmd["logs [SERVICE]"]
        shell_cmd["shell"]
    end
    
    nemo --> asr_start
    llamacpp_build --> llm_start
    vllm_build --> llm_start
    nemo --> tts_start
    
    start_cmd --> asr_start
    start_cmd --> llm_start
    start_cmd --> tts_start
```

**Build Phase**: [Dockerfile.unified]() compiles all dependencies from source for CUDA 13.1 and Blackwell architecture (sm_121). Takes 2-3 hours. [README.md:24]()

**Runtime Phase**: [scripts/start_unified.sh]() launches services based on flags. Mounts HuggingFace cache for model storage. [README.md:280-292]()

**Management Interface**: [scripts/nemotron.sh]() provides unified control plane with commands for start, stop, restart, status, logs, and shell. [README.md:236-269]()

**Sources:** [README.md:16-45](), [README.md:236-269](), [README.md:280-292]()

---

