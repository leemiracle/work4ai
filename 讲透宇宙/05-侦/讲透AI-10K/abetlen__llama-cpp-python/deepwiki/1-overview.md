<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)
- [llama_cpp/__init__.py](llama_cpp/__init__.py)

</details>



## Purpose and Scope

`llama-cpp-python` provides Python bindings for the [llama.cpp](https://github.com/ggerganov/llama.cpp) library, enabling efficient large language model inference in Python applications. This package wraps the C++ implementation of `llama.cpp` and exposes it through multiple interfaces: a low-level `ctypes` API for direct C library access, a high-level Python API through the `Llama` class, and an OpenAI-compatible web server for HTTP-based interaction.

This page describes the overall system architecture, core components, and how they interrelate.

Sources: [README.md:5-28](), [llama_cpp/__init__.py:1-4](), [llama_cpp/llama.py:55-56]()

## System Architecture

`llama-cpp-python` implements a layered architecture that separates concerns and provides multiple interaction patterns. Recent updates have further modularized the system, including enhanced support for multimodal models and server-side multi-token prediction (MTP).

### Architectural Layers

```mermaid
graph TB
    subgraph "Layer1UserApplications[User Applications]"
        App1["Python Scripts"]
        App2["CLI Tools"]
        App3["HTTP Clients"]
    end
    
    subgraph "Layer2HighLevelAPI[High-Level API]"
        Llama["Llama class<br/>llama_cpp/llama.py"]
        Methods["__call__()<br/>create_completion()<br/>create_chat_completion()<br/>create_embedding()"]
    end
    
    subgraph "Layer3SupportSystems[Support Systems]"
        ChatFormat["LlamaChatFormat<br/>llama_chat_format.py"]
        Grammar["LlamaGrammar<br/>llama_grammar.py"]
        Cache["LlamaCache/LlamaRAMCache<br/>LlamaDiskCache<br/>llama_cache.py"]
        Tokenizer["LlamaTokenizer<br/>llama_tokenizer.py"]
        MTMD["MTMD (Multi-Task Multi-Domain)<br/>llama_chat_format.py"]
    end
    
    subgraph "Layer4Webserver[Web Server (Optional)]"
        FastAPI["FastAPI app<br/>llama_cpp/server/app.py"]
        Proxy["LlamaProxy<br/>llama_cpp/server/app.py"]
        Routes["/v1/completions<br/>/v1/chat/completions<br/>/v1/embeddings<br/>/v1/responses"]
    end
    
    subgraph "Layer5InternalWrappers[Internal Wrappers]"
        Model["LlamaModel<br/>_internals.py"]
        Context["LlamaContext<br/>_internals.py"]
        Batch["LlamaBatch<br/>_internals.py"]
        Sampler["LlamaSampler<br/>_internals.py"]
    end
    
    subgraph "Layer6CBindings[C Bindings]"
        CTypes["ctypes interface<br/>llama_cpp/llama_cpp.py"]
        Functions["llama_model_load_from_file()<br/>llama_decode()<br/>llama_sampler_sample()"]
    end
    
    subgraph "Layer7NativeImplementation[Native Implementation]"
        Vendor["vendor/llama.cpp/<br/>libllama.so/dylib/dll"]
        GGML["ggml backends<br/>CPU/CUDA/Metal/Vulkan/ROCm"]
    end
    
    App1 --> Llama
    App2 --> Llama
    App3 --> FastAPI
    
    Llama --> Methods
    Methods --> Model
    Methods --> ChatFormat
    Methods --> Grammar
    Methods --> Cache
    Methods --> Tokenizer
    
    FastAPI --> Proxy
    Proxy --> Llama
    FastAPI --> Routes
    
    Model --> CTypes
    Context --> CTypes
    Batch --> CTypes
    Sampler --> CTypes
    
    CTypes --> Functions
    Functions --> Vendor
    Vendor --> GGML
```
Sources: [llama_cpp/llama.py:55-60](), [llama_cpp/_internals.py](), [llama_cpp/llama_cpp.py](), [README.md:15-28](), [CHANGELOG.md:35-50]()

**Layer descriptions:**

| Layer | Component | File Path | Purpose |
|-------|-----------|-----------|---------|
| 1 | User Applications | N/A | Python scripts, CLI tools, HTTP clients using the library |
| 2 | High-Level API | [llama_cpp/llama.py:55-122]() | `Llama` class providing managed interface for model interaction |
| 3 | Support Systems | [llama_cpp/llama_chat_format.py](), [llama_cpp/llama_grammar.py](), [llama_cpp/llama_cache.py]() | Specialized components for chat formatting, grammar constraints, caching, and multimodal (MTMD) processing |
| 4 | Web Server | [llama_cpp/server/app.py]() | FastAPI-based HTTP server with OpenAI-compatible endpoints, including new `/v1/responses` support |
| 5 | Internal Wrappers | [llama_cpp/_internals.py]() | `LlamaModel`, `LlamaContext`, `LlamaBatch`, `LlamaSampler` - thin object-oriented wrappers |
| 6 | C Bindings | [llama_cpp/llama_cpp.py]() | `ctypes` foreign function interface to C library |
| 7 | Native Implementation | `vendor/llama.cpp/` | Compiled C++ library (`llama.cpp`) with GGML backends |

Sources: [llama_cpp/llama.py:55-60](), [llama_cpp/_internals.py](), [llama_cpp/llama_cpp.py](), [README.md:15-28](), [CHANGELOG.md:35-50]()

### Data Flow During Text Generation

The following diagram illustrates the flow from a natural language prompt to the low-level C++ execution.

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Llama as "Llama Class (llama.py)"
    participant Context as "LlamaContext (_internals.py)"
    participant Sampler as "LlamaSampler (_internals.py)"
    participant Bindings as "llama_cpp.py (ctypes)"
    participant Native as "libllama (C++)"
    
    User->>Llama: create_completion("The quick brown fox...")
    Llama->>Llama: tokenize(prompt)
    Note over Llama: Converts String to List[int]
    
    loop Token Generation
        Llama->>Context: decode(LlamaBatch)
        Context->>Bindings: llama_decode()
        Bindings->>Native: [C Function Call]
        Native-->>Bindings: status
        
        Llama->>Sampler: sample(idx)
        Sampler->>Bindings: llama_sampler_sample()
        Bindings->>Native: [C Function Call]
        Native-->>Bindings: token_id (int)
        
        Llama->>Llama: detokenize([token_id])
        Note over Llama: Converts int to bytes/str
    end
    
    Llama-->>User: "jumps over the lazy dog"
```
Sources: [llama_cpp/llama.py:129-133](), [llama_cpp/llama.py:42-43](), [llama_cpp/_internals.py](), [llama_cpp/llama_cpp.py]()

## Core Components

### The Llama Class

The `Llama` class in [llama_cpp/llama.py:55-122]() serves as the primary user-facing interface. It initializes and manages the model lifecycle, exposing methods for text generation, chat completion, and embeddings. Recent versions have added `flash_attn` and `attention_type` support for non-causal embedding models.

**Key initialization parameters** (from [llama_cpp/llama.py:60-121]()):

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `model_path` | `str` | Path to GGUF model file | Required |
| `n_gpu_layers` | `int` | Number of layers to offload to GPU (-ngl) | `0` |
| `n_ctx` | `int` | Text context window size | `512` |
| `n_batch` | `int` | Maximum batch size for prompt processing | `512` |
| `chat_format` | `Optional[str]` | Chat template format (e.g., `"llama-2"`, `"chatml"`) | `None` |
| `flash_attn` | `bool` | Enable Flash Attention if supported | `False` |
| `verbose` | `bool` | Print diagnostic information to stderr | `True` |

Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama.py:150-182](), [CHANGELOG.md:117-118]()

### Internal Wrappers

The internal wrapper classes in `llama_cpp/_internals.py` provide object-oriented interfaces to specific subsystems of `llama.cpp`. These wrappers handle the complexity of the C API memory management.

| Class | Wraps | Primary Responsibilities |
|-------|-------|-------------------------|
| `LlamaModel` | `llama_model*` | Model loading, metadata access, and LoRA management |
| `LlamaContext` | `llama_context*` | KV cache management and token evaluation (decoding) |
| `LlamaBatch` | `llama_batch` | Efficient batch preparation for multi-token processing |
| `LlamaSampler` | `llama_sampler*` | Managing the sampling chain (Temperature, Top-P, etc.) |

Sources: [llama_cpp/_internals.py](), [llama_cpp/llama.py:50]()

### C Bindings Layer

The file [llama_cpp/llama_cpp.py]() contains the complete `ctypes` binding to the `llama.cpp` C API. This includes:

- **Function declarations**: Python signatures matching C API (e.g., `llama_decode`, `llama_sampler_sample`).
- **Structure definitions**: `ctypes.Structure` subclasses mirroring C structs (e.g., `llama_context_params`).
- **Enum constants**: Integer constants for configuration (e.g., `LLAMA_SPLIT_MODE_LAYER`).

Sources: [llama_cpp/llama_cpp.py](), [llama_cpp/llama.py:42]()

## Package Structure

```mermaid
graph TB
    subgraph "llama_cpp package"
        Init["__init__.py<br/>Exports Llama class"]
        
        subgraph "Core modules"
            LlamaModule["llama.py<br/>High-level API"]
            Bindings["llama_cpp.py<br/>ctypes Bindings"]
            Internals["_internals.py<br/>C++ Wrappers"]
        end
        
        subgraph "Support modules"
            ChatFormat["llama_chat_format.py<br/>Chat Templates & Multimodal"]
            Grammar["llama_grammar.py<br/>GBNF Constraints"]
            Cache["llama_cache.py<br/>KV Caching"]
            Tokenizer["llama_tokenizer.py<br/>Tokenization"]
        end
    end
    
    Init --> LlamaModule
    Init --> Bindings
    LlamaModule --> Internals
    LlamaModule --> ChatFormat
    LlamaModule --> Grammar
    LlamaModule --> Cache
    LlamaModule --> Tokenizer
    Internals --> Bindings
```
Sources: [llama_cpp/__init__.py:1-4](), [llama_cpp/llama.py:33-43]()

## Entry Points

1. **Direct Python API**: Instantiating `Llama` in a script [llama_cpp/llama.py:128-133]().
2. **Web Server**: Running the FastAPI server for OpenAI-compatible REST access [README.md:23-27]().
3. **Low-Level API**: Importing `llama_cpp.llama_cpp` for direct access to the C library functions [llama_cpp/llama.py:42]().
4. **Multimodal Handlers**: Specialized handlers like `Gemma4ChatHandler` for vision and multi-task models [examples/colab/notebook.ipynb:51-61]().

Sources: [README.md:18-28](), [llama_cpp/llama.py:125-148](), [CHANGELOG.md:54-55]()

---

