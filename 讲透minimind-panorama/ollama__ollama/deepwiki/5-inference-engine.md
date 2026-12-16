<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 5 Inference Engine · fetched 2026-11-26 -->

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLAMA_CPP_VERSION](LLAMA_CPP_VERSION)
- [cmake/apply-git-patches.cmake](cmake/apply-git-patches.cmake)
- [cmake/windows-arm64-llvm-mingw.cmake](cmake/windows-arm64-llvm-mingw.cmake)
- [llama/compat/001-llama-cpp-hooks.patch](llama/compat/001-llama-cpp-hooks.patch)
- [llama/compat/README.md](llama/compat/README.md)
- [llama/compat/compat.cmake](llama/compat/compat.cmake)
- [llama/compat/llama-ollama-compat.cpp](llama/compat/llama-ollama-compat.cpp)
- [llama/compat/llama-ollama-compat.h](llama/compat/llama-ollama-compat.h)
- [llama/server/CMakeLists.txt](llama/server/CMakeLists.txt)
- [llm/llama_server.go](llm/llama_server.go)
- [llm/llama_server_test.go](llm/llama_server_test.go)
- [mlxrunner/cache/kvcache.go](mlxrunner/cache/kvcache.go)
- [mlxrunner/cache/lazy_test.go](mlxrunner/cache/lazy_test.go)
- [mlxrunner/embed.go](mlxrunner/embed.go)
- [mlxrunner/evaluation.go](mlxrunner/evaluation.go)
- [mlxrunner/evaluation_test.go](mlxrunner/evaluation_test.go)
- [mlxrunner/prefix_cache.go](mlxrunner/prefix_cache.go)
- [mlxrunner/prefix_cache_shared_test.go](mlxrunner/prefix_cache_shared_test.go)
- [mlxrunner/request_test.go](mlxrunner/request_test.go)
- [mlxrunner/runner.go](mlxrunner/runner.go)

</details>



The inference engine is the core execution system responsible for loading models into memory, processing input tokens and embeddings, and generating predictions. It encompasses backend abstraction layers that interface with hardware accelerators (`ml` package), subprocess runners (`llm.llamaServerRunner`, `mlxrunner.Runner`) that orchestrate batch processing and sequence generation, and scheduling logic that manages concurrent model requests.

For information about how requests flow from the HTTP API to execution, see [Model Execution Pipeline](#2.3). For details on model file formats and quantization, see [Model File Formats](#4.4). For GPU hardware detection and configuration, see [GPU Discovery and Backend Loading](#6.1).

## Architecture Overview

The inference engine follows a modular architecture where requests move from the HTTP server through the scheduler into runner instances, which delegate tensor computation to specific hardware backends:

```mermaid
graph TB
    subgraph "API Layer"
        HTTPHandler["Route Handlers<br/>server/routes.go"]
    end
    
    subgraph "Scheduling Layer"
        Scheduler["Scheduler<br/>server/sched.go"]
        LlmRequest["LlmRequest<br/>server/sched.go"]
    end
    
    subgraph "Runner Layer"
        LlamaServerIface["LlamaServer interface<br/>llm/llama_server.go"]
        LlamaServerRunner["llamaServerRunner<br/>llm/llama_server.go"]
        MLXClient["mlxrunner.Client<br/>mlxrunner/client.go"]
    end
    
    subgraph "Backend Layer"
        LlamaCpp["llama.cpp Subprocess<br/>llm/llama_server.go"]
        MLXBackend["mlxrunner.Runner<br/>mlxrunner/runner.go"]
    end
    
    HTTPHandler -->|getRunner| Scheduler
    Scheduler -->|pendingReqCh| LlmRequest
    LlmRequest --> LlamaServerIface
    
    LlamaServerIface --> LlamaServerRunner
    LlamaServerIface --> MLXClient
    
    LlamaServerRunner --> LlamaCpp
    MLXClient --> MLXBackend
```

**Sources:** [llm/llama_server.go:147-197]()

---

## 5.1. llama.cpp Backend and Compatibility Layer

The backend integration relies on vendored `llama.cpp` builds integrated via the `llm/` package and version pinning (`LLAMA_CPP_VERSION`) [LLAMA_CPP_VERSION:1](). It handles CMake compilation for `llama-server`, compatibility patches (`llama/compat/`), and hooks required for cross-platform execution [llama/compat/README.md:1-35](). The shared device abstraction (`ml/` package) manages device discovery and tensor operations across backends [llm/llama_server.go:1-52]().

For details, see [llama.cpp Backend and Compatibility Layer](#5.1).

**Sources:** [LLAMA_CPP_VERSION:1](), [llm/llama_server.go:1-52](), [llama/compat/README.md:1-35]()

---

## 5.2. LlamaServer and Runner Implementation

Ollama decouples model execution from the main server process by utilizing subprocess runners. The `LlamaServer` interface defines standard controls for lifecycle management, tokenization, embeddings, and chat/completion inference. `llamaServerRunner` orchestrates the `llama-server` binary over HTTP, managing process lifecycles, health checks, and request forwarding [llm/llama_server.go:147-197]().

For details, see [LlamaServer and Runner Implementation](#5.2).

**Sources:** [llm/llama_server.go:147-197](), [llm/llama_server_test.go:33-108]()

---

## 5.3. KV Cache System

The Key-Value (KV) cache system manages historical activations during autoregressive generation to avoid redundant computation. In the MLX runner (`mlxrunner/cache`), it supports multi-sequence management, prefix caching (`mlxrunner/prefix_cache.go`), sliding window attention, and cache trimming to optimize memory residency [mlxrunner/prefix_cache.go:47-118]().

For details, see [KV Cache System](#5.3).

**Sources:** [mlxrunner/prefix_cache.go:47-118]()

---

## 5.4. Memory Management and GPU Allocation

Memory management handles VRAM tracking, layer offloading decisions, tensor splitting across multiple GPUs, and fallback layout optimizations when a model exceeds available hardware limits. The inference engine tracks device memory allocations via logs and dynamic queries during initialization [llm/llama_server.go:147-197]().

For details, see [Memory Management and GPU Allocation](#5.4).

**Sources:** [llm/llama_server.go:147-197]()

---

## 5.5. Thinking Models and Reasoning

Reasoning models emit intermediate "thinking" tokens encapsulated within specialized tags. The inference engine includes dedicated parsers and prompt template detection to capture, extract, and structure reasoning blocks separate from final responses, mapping parameters like `reasoning_effort` [llm/llama_server.go:1-52]().

For details, see [Thinking Models and Reasoning](#5.5).

**Sources:** [llm/llama_server.go:1-52]()

---

## 5.6. Model Architectures

Ollama supports a wide variety of open-weight model architectures. Model configurations, tensor name mappings, and architecture-specific execution features are registered automatically upon startup via the `mlxrunner/model/architectures` package [mlxrunner/runner.go:21-27]().

For details, see [Model Architectures](#5.6).

**Sources:** [mlxrunner/runner.go:21-27]()

---

## 5.7. MLX Runner (Apple Silicon)

On Apple Silicon hardware, Ollama provides an alternative execution pathway via the MLX framework (`mlxrunner`), leveraging unified memory architectures. The MLX runner implements optimized pipelines, native Go bindings (`mlx/`), sampling mechanisms (`mlxrunner/sample`), grammar masking, multi-token prediction (MTP), and speculative decoding [mlxrunner/runner.go:105-140]().

For details, see [MLX Runner (Apple Silicon)](#5.7).

**Sources:** [mlxrunner/runner.go:105-140]()

---

## 5.8. Image Generation

Ollama includes experimental image generation capabilities via specialized MLX pipelines. It exposes endpoints such as `/v1/images/generations`, utilizing per-tensor blob storage and streaming progress events to deliver generated artifacts [mlxrunner/embed.go:37-115]().

For details, see [Image Generation](#5.8).

**Sources:** [mlxrunner/embed.go:37-115]()

---

## 5.9. Tokenizers

Tokenizer implementations translate raw strings into token IDs and vice versa. The `mlxrunner/tokenizer` package handles Byte-Pair Encoding (BPE), SentencePiece models, vocabulary loading, normalization, added tokens, and correctness validation [mlxrunner/runner.go:26]().

For details, see [Tokenizers](#5.9).

**Sources:** [mlxrunner/runner.go:26]()

---

