<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page vLLM Integration · fetched 2026-11-25 -->

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)
- [src/nemotron_speech/modal/vllm_modal.py](src/nemotron_speech/modal/vllm_modal.py)
- [vllm_plugins/nano_v3_reasoning_parser.py](vllm_plugins/nano_v3_reasoning_parser.py)

</details>



This page documents the vLLM-based LLM service implementation for production multi-GPU deployments. vLLM provides higher quality inference using full BF16 precision with the Nemotron-3-Nano-30B model, supporting OpenAI-compatible API endpoints and custom reasoning parsers for "thinking" mode control.

For information about the alternative single-GPU llama.cpp implementation with buffered streaming, see [Buffered LLM with llama.cpp](). For KV cache optimization strategies specific to llama.cpp, see [KV Cache Management](). For deployment procedures, see [vLLM Service on Modal]().

## vLLM Service Overview

vLLM is a high-performance inference engine designed for multi-GPU deployments. Unlike the buffered llama.cpp implementation, the vLLM integration in this codebase uses an OpenAI-compatible interface that supports streaming but typically aggregates into sentences for TTS compatibility.

**Key Characteristics:**

| Property | Value | Notes |
|----------|-------|-------|
| Model Format | BF16 (Brain Float 16) | Full precision, no quantization [pipecat_bots/bot_vllm.py:6]() |
| VRAM Requirement | ~72GB | For Nemotron-3-Nano-30B-A3B [pipecat_bots/bot_vllm.py:5]() |
| Multi-GPU | Supported | Tensor parallelism via `--tensor-parallel-size` [src/nemotron_speech/modal/vllm_modal.py:87]() |
| API Compatibility | OpenAI | `/v1/chat/completions` endpoint [src/nemotron_speech/modal/vllm_modal.py:128]() |
| Precision | bfloat16 | Explicitly set in server command [src/nemotron_speech/modal/vllm_modal.py:73]() |
| Default Model | `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | [src/nemotron_speech/modal/vllm_modal.py:9]() |

```mermaid
graph TB
    subgraph "vLLM Service Architecture [src/nemotron_speech/modal/vllm_modal.py]"
        Model["NVIDIA-Nemotron-3-Nano-30B-A3B-BF16"]
        
        subgraph "vLLM Engine [vllm serve]"
            Engine["vLLM Inference Engine"]
            TP["Tensor Parallelism [N_GPU]"]
            PrefixCache["Prefix Caching Enabled"]
        end
        
        API["OpenAI-Compatible API Server [Port 8000]"]
        
        Model --> Engine
        Engine --> TP
        Engine --> PrefixCache
        Engine --> API
    end
    
    subgraph "Client [pipecat_bots/bot_vllm.py]"
        OpenAIService["OpenAILLMService"]
        ExtraBody["extra_body: chat_template_kwargs"]
        Request["POST /v1/chat/completions"]
        
        OpenAIService --> ExtraBody
        OpenAIService --> Request
    end
    
    Request -->|"JSON messages"| API
    API -->|"Streaming SSE chunks"| OpenAIService
    
    subgraph "Reasoning Logic [vllm_plugins/nano_v3_reasoning_parser.py]"
        Parser["NanoV3ReasoningParser"]
        ThinkingFlag["enable_thinking: False"]
    end
    
    API -.uses.-> Parser
    ExtraBody -.configures.-> ThinkingFlag
```

**Sources:** [pipecat_bots/bot_vllm.py:1-62](), [src/nemotron_speech/modal/vllm_modal.py:63-91](), [vllm_plugins/nano_v3_reasoning_parser.py:6-15]()

## OpenAI-Compatible API

vLLM exposes an OpenAI-compatible REST API, allowing it to be used as a drop-in replacement. The service implements the `/v1/chat/completions` endpoint with streaming support via Server-Sent Events (SSE).

### API Endpoint Structure

```mermaid
graph LR
    Client["Pipecat Bot [bot_vllm.py]"]
    
    subgraph "vLLM API Endpoints [src/nemotron_speech/modal/vllm_modal.py]"
        ChatCompletions["/v1/chat/completions"]
        Health["/health"]
    end
    
    Client -->|"POST JSON payload"| ChatCompletions
    ChatCompletions -->|"SSE stream [data: chunk]"| Client
    Client -->|"GET status check"| Health
```

**Request Format:**
The bot sends JSON requests with the OpenAI chat completion schema, extended with vLLM-specific parameters in `extra_body` to control the internal reasoning engine [pipecat_bots/bot_vllm.py:123-128]().

**Response Format (Streaming):**
vLLM returns Server-Sent Events (SSE). The `_send_request` helper in the Modal deployment script demonstrates parsing these chunks by stripping the `data: ` prefix and handling the `[DONE]` signal [src/nemotron_speech/modal/vllm_modal.py:130-143]().

**Sources:** [pipecat_bots/bot_vllm.py:118-131](), [src/nemotron_speech/modal/vllm_modal.py:114-144]()

## Configuration and Thinking Mode

### Thinking Mode Control
The Nemotron-3-Nano model supports a "thinking" or reasoning mode. For real-time voice applications, this is typically disabled to minimize Time-to-First-Byte (TTFB).

- **Implementation:** Controlled via `chat_template_kwargs={"enable_thinking": False}` [pipecat_bots/bot_vllm.py:127]().
- **Reasoning Parser:** A custom `NanoV3ReasoningParser` handles the output when thinking is disabled. If the model incorrectly emits content as "reasoning" while thinking is off, the parser swaps the fields so the content appears in the standard `content` field for the bot to process [vllm_plugins/nano_v3_reasoning_parser.py:26-38]().

### Plugin Integration
The `NanoV3ReasoningParser` inherits from `DeepSeekR1ReasoningParser` and is registered under the name `"nano_v3"` [vllm_plugins/nano_v3_reasoning_parser.py:6-7](). It intercepts streaming deltas to ensure that even if `enable_thinking` is False, the text is correctly mapped to `DeltaMessage.content` [vllm_plugins/nano_v3_reasoning_parser.py:60-65]().

**Sources:** [pipecat_bots/bot_vllm.py:125-128](), [vllm_plugins/nano_v3_reasoning_parser.py:1-66]()

## Multi-GPU and Modal Configuration

vLLM is configured for multi-GPU scaling using Tensor Parallelism.

| Parameter | Value/Setting | Purpose |
|----------|---------------|---------|
| `N_GPU` | `1` (default in Modal) | Number of GPUs to shard the model across [src/nemotron_speech/modal/vllm_modal.py:36]() |
| `--tensor-parallel-size` | `str(N_GPU)` | vLLM command flag for splitting large matrix multiplications [src/nemotron_speech/modal/vllm_modal.py:87]() |
| `--enable-prefix-caching` | `True` | Optimizes performance for multi-turn conversations [src/nemotron_speech/modal/vllm_modal.py:78]() |
| `--enforce-eager` | `False` (default) | Allows CUDA graph capture for faster inference, though slower boot [src/nemotron_speech/modal/vllm_modal.py:84]() |

### Memory Management
The service uses `bfloat16` data type and sets `torch.set_float32_matmul_precision('high')` to optimize Blackwell/Hopper GPU performance [src/nemotron_speech/modal/vllm_modal.py:61-73]().

**Sources:** [src/nemotron_speech/modal/vllm_modal.py:36-91]()

## Integration with Pipecat Bot

The `bot_vllm.py` implementation uses the `OpenAILLMService` to communicate with the vLLM backend.

### Pipeline Architecture
The vLLM bot pipeline differs from the llama.cpp version by using a `SentenceAggregator` to ensure the TTS receives complete sentences, as vLLM does not use the same internal sentence-boundary chunking as the buffered service [pipecat_bots/bot_vllm.py:104-105]().

```mermaid
graph LR
    In["transport.input()"]
    STT["NVidiaWebSocketSTTService"]
    AggUser["context_aggregator.user()"]
    LLM["OpenAILLMService [vLLM]"]
    SentAgg["SentenceAggregator"]
    TTS["MagpieWebSocketTTSService [Adaptive]"]
    Out["transport.output()"]
    
    In --> STT --> AggUser --> LLM --> SentAgg --> TTS --> Out
```

**Key Components:**
1. **OpenAILLMService:** Configured with the vLLM URL and model name [pipecat_bots/bot_vllm.py:118-121]().
2. **SentenceAggregator:** Flushes on `LLMFullResponseEndFrame` to handle the streaming output from vLLM [pipecat_bots/bot_vllm.py:35-37]().
3. **Adaptive TTS:** Uses `MagpieWebSocketTTSService` in adaptive mode, which is compatible with the aggregated sentences from vLLM [pipecat_bots/bot_vllm.py:105-114]().

**Sources:** [pipecat_bots/bot_vllm.py:104-132](), [pipecat_bots/bot_vllm.py:163-176]()

---

