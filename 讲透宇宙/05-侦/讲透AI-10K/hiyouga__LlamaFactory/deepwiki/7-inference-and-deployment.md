<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 7 Inference and Deployment · fetched 2026-11-19 -->

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/css.py](src/llamafactory/webui/css.py)
- [tests/e2e/test_sglang.py](tests/e2e/test_sglang.py)

</details>



This document describes LlamaFactory's inference and deployment capabilities. It covers the inference engine architecture, available backends (HuggingFace, vLLM, SGLang, KTransformers), the unified `ChatModel` interface, and deployment options including CLI chat, API servers, and web interfaces.

For information about training models, see [Training System](#6). For model export and adapter merging, see [Model Export and Merging](#7.3). For detailed backend comparisons and configuration, see [Inference Engines](#7.1).

## Architecture Overview

LlamaFactory provides a flexible inference system that supports multiple backends through a unified interface. The system decouples the inference API from the underlying engine implementation, allowing users to switch between backends without code changes.

### Inference System Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["run_chat<br/>CLI Interface"]
        API["API Server<br/>OpenAI-compatible"]
        WebChat["WebChatModel<br/>webui/chatter.py"]
    end
    
    subgraph "Abstraction Layer"
        ChatModel["ChatModel<br/>chat/chat_model.py"]
        Methods["Methods:<br/>chat/achat<br/>stream_chat/astream_chat<br/>get_scores/aget_scores"]
    end
    
    subgraph "Engine Implementations"
        BaseEngine["BaseEngine<br/>base_engine.py<br/>Abstract Base Class"]
        HFEngine["HuggingfaceEngine<br/>hf_engine.py"]
        VLLMEngine["VllmEngine<br/>vllm_engine.py"]
        SGLangEngine["SGLangEngine<br/>sglang_engine.py"]
    end
    
    subgraph "Configuration"
        ModelArgs["ModelArguments<br/>infer_backend<br/>infer_dtype"]
        GenArgs["GeneratingArguments<br/>temperature, top_p<br/>max_new_tokens"]
    end
    
    subgraph "Underlying Frameworks"
        HF["Transformers<br/>PreTrainedModel.generate"]
        VLLM["vLLM<br/>AsyncLLMEngine"]
        SG["SGLang<br/>HTTP Server"]
    end
    
    CLI --> ChatModel
    API --> ChatModel
    WebChat --> ChatModel
    
    ChatModel --> Methods
    Methods --> BaseEngine
    
    BaseEngine --> HFEngine
    BaseEngine --> VLLMEngine
    BaseEngine --> SGLangEngine
    
    ModelArgs --> ChatModel
    GenArgs --> ChatModel
    
    HFEngine --> HF
    VLLMEngine --> VLLM
    SGLangEngine --> SG
```

**Sources:** [src/llamafactory/chat/chat_model.py:39-75](), [src/llamafactory/chat/base_engine.py:39-50](), [src/llamafactory/chat/hf_engine.py:44-52](), [src/llamafactory/chat/vllm_engine.py:46-54](), [src/llamafactory/chat/sglang_engine.py:46-65](), [src/llamafactory/webui/chatter.py:80-96]()

### Engine Selection Process

The inference backend is selected during `ChatModel` initialization based on the `infer_backend` parameter in `ModelArguments`:

```mermaid
flowchart TD
    Start["ChatModel Initialization"] --> GetArgs["get_infer_args"]
    GetArgs --> CheckBackend{"infer_backend?"}
    
    CheckBackend -->|hf| LoadHF["Import HuggingfaceEngine<br/>hf_engine.py"]
    CheckBackend -->|vllm| LoadVLLM["Import VllmEngine<br/>vllm_engine.py"]
    CheckBackend -->|sglang| LoadSGLang["Import SGLangEngine<br/>sglang_engine.py"]
    CheckBackend -->|other| Error["Raise NotImplementedError"]
    
    LoadHF --> CreateEngine["Create Engine Instance"]
    LoadVLLM --> CheckVLLM{"vLLM Available?"}
    LoadSGLang --> CheckSGLang{"SGLang Available?"}
    
    CheckVLLM -->|Yes| CreateEngine
    CheckVLLM -->|No| ImportError1["Raise ImportError:<br/>pip install vllm"]
    
    CheckSGLang -->|Yes| CreateEngine
    CheckSGLang -->|No| ImportError2["Raise ImportError:<br/>pip install sglang"]
    
    CreateEngine --> InitLoop["Initialize asyncio Event Loop<br/>_start_background_loop"]
    InitLoop --> Ready["ChatModel Ready"]
```

**Sources:** [src/llamafactory/chat/chat_model.py:47-80]()

## Base Engine Interface

All inference engines implement the `BaseEngine` abstract class, which defines three core async methods:

| Method | Purpose | Return Type | Use Case |
|--------|---------|-------------|----------|
| `chat()` | Generate complete response | `list[Response]` | Batch inference, single completion |
| `stream_chat()` | Generate token-by-token | `AsyncGenerator[str, None]` | Interactive chat, streaming responses |
| `get_scores()` | Score text sequences | `list[float]` | Reward modeling, ranking |

### Response Dataclass

Each engine returns `Response` objects containing:

```python
@dataclass
class Response:
    response_text: str           # Generated text
    response_length: int         # Number of generated tokens
    prompt_length: int          # Number of prompt tokens
    finish_reason: Literal["stop", "length"]  # Why generation ended
```

**Sources:** [src/llamafactory/chat/base_engine.py:31-37](), [src/llamafactory/chat/base_engine.py:64-98]()

## Inference Engine Implementations

### HuggingFace Engine

The `HuggingfaceEngine` uses the standard Transformers library for inference. It loads the model with `load_model()` and uses `PreTrainedModel.generate()` for text generation.

#### Key Features

- **Resource Loading**: Loads model and tokenizer using `load_model` and `load_tokenizer` [src/llamafactory/chat/hf_engine.py:54-61]().
- **Concurrency Control**: Uses `asyncio.Semaphore` to limit concurrent requests, defaulting to `MAX_CONCURRENT` environment variable [src/llamafactory/chat/hf_engine.py:70-70]().
- **Multimodal Support**: Processes images, videos, and audio placeholders through the `template.mm_plugin` [src/llamafactory/chat/hf_engine.py:87-116]().

**Sources:** [src/llamafactory/chat/hf_engine.py:44-71](), [src/llamafactory/chat/hf_engine.py:73-117]()

### vLLM Engine

The `VllmEngine` uses vLLM's `AsyncLLMEngine` for high-throughput inference with advanced optimizations like PagedAttention.

#### Key Features

- **High Throughput**: Uses `AsyncLLMEngine` for asynchronous request handling [src/llamafactory/chat/vllm_engine.py:105-105]().
- **LoRA Support**: Supports dynamic LoRA adapter loading via `LoRARequest` [src/llamafactory/chat/vllm_engine.py:106-109]().
- **Hardware Aware**: Automatically sets `tensor_parallel_size` based on `get_device_count()` [src/llamafactory/chat/vllm_engine.py:78-78]().

#### Architecture

```mermaid
flowchart TD
    subgraph "VllmEngine Initialization"
        Init["__init__"] --> LoadConfig["load_config<br/>Check quantization"]
        LoadConfig --> LoadTokenizer["load_tokenizer<br/>Get tokenizer + processor"]
        LoadTokenizer --> GetTemplate["get_template_and_fix_tokenizer<br/>Setup chat template"]
        GetTemplate --> BuildArgs["Build AsyncEngineArgs"]
        
        BuildArgs --> SetModel["model: model_name_or_path"]
        BuildArgs --> SetDtype["dtype: infer_dtype"]
        BuildArgs --> SetMaxLen["max_model_len: vllm_maxlen"]
        BuildArgs --> SetTP["tensor_parallel_size:<br/>get_device_count"]
        
        SetModel --> CreateEngine["AsyncLLMEngine.from_engine_args"]
        CreateEngine --> CheckAdapter{"Has Adapter?"}
        CheckAdapter -->|Yes| LoadAdapter["LoRARequest<br/>adapter_name_or_path"]
    end
```

**Sources:** [src/llamafactory/chat/vllm_engine.py:46-110](), [scripts/vllm_infer.py:108-125]()

### SGLang Engine

The `SGLangEngine` launches an SGLang HTTP server as a subprocess and communicates via REST API.

#### Key Features

- **Server-Based**: Launches subprocess with `launch_server_cmd()` and waits for it to be ready [src/llamafactory/chat/sglang_engine.py:87-116]().
- **Automatic Cleanup**: Uses `atexit` to terminate the server process when the engine is destroyed [src/llamafactory/chat/sglang_engine.py:112-112](), [src/llamafactory/chat/sglang_engine.py:130-139]().
- **TP Support**: Configurable tensor parallel size through `sglang_tp_size` [src/llamafactory/chat/sglang_engine.py:93-93]().

**Sources:** [src/llamafactory/chat/sglang_engine.py:46-129](), [src/llamafactory/chat/sglang_engine.py:130-139]()

## ChatModel Unified Interface

The `ChatModel` class provides a unified interface that abstracts engine differences. It supports both synchronous and asynchronous methods.

### Sync/Async Method Pairs

| Synchronous | Asynchronous | Description |
|-------------|--------------|-------------|
| `chat()` | `achat()` | Generate complete response(s) [src/llamafactory/chat/chat_model.py:81-108]() |
| `stream_chat()` | `astream_chat()` | Stream tokens as generated [src/llamafactory/chat/chat_model.py:110-144]() |
| `get_scores()` | `aget_scores()` | Score text sequences [src/llamafactory/chat/chat_model.py:145-161]() |

### Implementation Pattern

The synchronous methods use `asyncio.run_coroutine_threadsafe()` to bridge to the async engine implementations running on a background thread [src/llamafactory/chat/chat_model.py:77-79](), [src/llamafactory/chat/chat_model.py:92-95]().

**Sources:** [src/llamafactory/chat/chat_model.py:39-161]()

## Generation Configuration

Generation behavior is controlled by `GeneratingArguments`, which specifies decoding parameters like `temperature`, `top_p`, and `max_new_tokens`.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `do_sample` | `True` | Whether to use sampling or greedy decoding [src/llamafactory/hparams/generating_args.py:25-28]() |
| `temperature` | `0.95` | Modulates next token probabilities [src/llamafactory/hparams/generating_args.py:29-32]() |
| `top_p` | `0.7` | Nucleus sampling threshold [src/llamafactory/hparams/generating_args.py:33-40]() |
| `max_new_tokens` | `1024` | Maximum tokens to generate [src/llamafactory/hparams/generating_args.py:53-56]() |

**Sources:** [src/llamafactory/hparams/generating_args.py:22-69]()

## API and Web Interface

### OpenAI-Compatible API
The system provides an OpenAI-style API server defined in `src/llamafactory/api/chat.py`. It uses Pydantic models from `src/llamafactory/api/protocol.py` to ensure compatibility with standard clients.

- **Request Handling**: `_process_request` handles message mapping and multimodal content (images, videos, audio) [src/llamafactory/api/chat.py:73-168]().
- **Protocols**: Defines `ChatCompletionRequest` and `ChatCompletionResponse` to mirror OpenAI's interface [src/llamafactory/api/protocol.py:97-136]().

### Web UI Chatter
The `WebChatModel` class extends `ChatModel` to provide integration with the Gradio-based Web UI.

- **Model Management**: Handles dynamic loading and unloading of models via `load_model` and `unload_model` [src/llamafactory/webui/chatter.py:101-173]().
- **Interactive Chat**: Uses `stream` to provide real-time feedback in the Gradio `Chatbot` component [src/llamafactory/webui/chatter.py:193-210]().
- **Post-processing**: `_format_response` handles specialized formatting, such as rendering "thinking" blocks for reasoning models [src/llamafactory/webui/chatter.py:46-69]().

**Sources:** [src/llamafactory/api/chat.py:73-174](), [src/llamafactory/api/protocol.py:85-157](), [src/llamafactory/webui/chatter.py:80-173](), [src/llamafactory/webui/components/chatbot.py:49-92]()

## Batch Inference Script

For large-scale offline inference, LlamaFactory provides `scripts/vllm_infer.py` which uses the vLLM `LLM` engine (offline mode) for maximum performance.

### Batch Inference Pipeline

```mermaid
flowchart TD
    Start["vllm_infer.py"] --> GetArgs["get_infer_args"]
    GetArgs --> CreateLLM["Create LLM Instance<br/>vllm.LLM"]
    CreateLLM --> LoadDataset["get_dataset<br/>Load evaluation data"]
    LoadDataset --> BatchLoop{"For each batch"}
    BatchLoop --> PrepareInputs["Prepare Batch Inputs<br/>Regularize MM data"]
    PrepareInputs --> Generate["llm.generate<br/>sampling_params"]
    Generate --> Save["Write to .jsonl"]
    Save --> BatchLoop
```

**Sources:** [scripts/vllm_infer.py:47-152](), [scripts/vllm_infer.py:153-200]()

## Child Pages

For more specific details on inference components, refer to the following child pages:

- **[Inference Engines](#7.1)** — Detailed trade-offs between HF, vLLM, SGLang, and KTransformers.
- **[Chat Interface and API](#7.2)** — Documentation for the OpenAI-style API server and Gradio web interface.
- **[Model Export and Merging](#7.3)** — Instructions for merging LoRA adapters and exporting models for deployment.

---

