<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/admin-api.md](docs/admin-api.md)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/server.py](omlx/server.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)

</details>



## Purpose and Scope

oMLX is an LLM inference server optimized for Apple Silicon [README.md:10]() that exposes OpenAI and Anthropic-compatible APIs for running large language models locally [omlx/server.py:5-13](). This page introduces the project's core architecture, key features (such as tiered KV caching and continuous batching), and design philosophy.

oMLX bridges the gap between convenience and control by providing features like model memory pinning, automatic context limit management, and KV cache persistence across server restarts, managed via a native macOS experience or a CLI [README.md:45-54]().

Sources: [omlx/server.py:1-40](), [README.md:49-84]()

---

## What is oMLX

oMLX enables production-grade local LLM inference on Apple Silicon through continuous batching, tiered KV caching, and multi-model serving [omlx/server.py:8-11](). It supports text LLMs, vision-language models (VLMs), OCR models, text embeddings, and document rerankers through a unified server architecture [README.md:148-151]().

The server exposes its capabilities via several core API surfaces and management modules implemented in `omlx/server.py`:
- **OpenAI-compatible endpoints**: `POST /v1/chat/completions`, `POST /v1/completions`, `POST /v1/embeddings`, and `POST /v1/rerank` [omlx/server.py:30-38]()
- **Anthropic Messages API**: `POST /v1/messages` for Claude compatibility [omlx/server.py:32]()
- **OpenAI Responses API**: `POST /v1/responses` for Codex compatibility [omlx/server.py:33]()
- **Model Context Protocol (MCP)**: Tool discovery and execution via `/v1/mcp/tools` and `/v1/mcp/execute` [omlx/server.py:36-38]()
- **Admin Dashboard**: A web UI hosted at `/admin` for real-time monitoring, model management, and benchmarking [README.md:152-154]()

Sources: [omlx/server.py:5-39](), [README.md:124-134]()

---

## Key Features

### Tiered KV Cache System (Hot + Cold)

oMLX implements a block-based KV cache management system inspired by vLLM, featuring prefix sharing and Copy-on-Write semantics [README.md:147-149](). The cache operates across distinct tiers managed by `omlx/engine/` subsystems:

| Tier | Storage Layer | Purpose |
|------|---------------|---------|
| **GPU Blocks** | MLX Device Memory | Active generation context for the current batch |
| **Hot Cache** | System RAM | Frequently accessed blocks kept in memory for fast lookup [README.md:151]() |
| **Cold Cache** | SSD (`safetensors`) | Offloaded blocks persisting across server restarts, restored on prefix match [README.md:152]() |

This architecture ensures that even when context changes mid-conversation, past context remains cached and reusable, making local LLMs practical for long-context tasks with tools like Claude Code [README.md:47]()

Sources: [README.md:147-156]()

### Continuous Batching

The server handles concurrent requests through `mlx-lm`'s `BatchGenerator` [README.md:158-160](). It utilizes a `Scheduler` component to manage request queuing and batch formation, maintaining high throughput under heavy concurrent load [README.md:160]().

Sources: [README.md:158-161]()

### Multi-Model Serving and Memory Management

The `EnginePool` manages the lifecycle of LLMs, VLMs, embedding models, and rerankers within a single process [omlx/server.py:182](). It employs several memory management strategies for Apple Silicon's unified memory:

- **LRU Eviction**: Least-recently-used models are evicted automatically when memory limits are exceeded [README.md:170]()
- **Model Pinning**: Frequently used models can be pinned to prevent eviction [README.md:172]()
- **Per-Model TTL**: Models can be configured to auto-unload after a specific idle duration [README.md:173]()
- **Process Memory Enforcement**: Prevents system-wide OOM by monitoring total memory usage via `ProcessMemoryEnforcer` [omlx/server.py:226]()

Sources: [omlx/server.py:182-226](), [README.md:166-175]()

### Advanced Inference Optimizations

oMLX includes specialized optimizations for Apple Silicon:
- **TurboQuant KV Cache**: 3-bit and 4-bit vector quantization for KV cache, reducing memory usage by 60–75% for long contexts.
- **Native Custom Kernels**: Highly optimized Metal kernels for GLM-5.2 (30x faster prefill), MiniMax M3, and Qwen3.5 [README.md:85-89]()
- **Multi-Token Prediction (MTP)**: Support for Qwen3.5 and DeepSeek-V4 MTP for accelerated generation speed.
- **Speculative Prefill**: Attention-based sparse prefill using a draft model to speed up long-context processing.

Sources: [README.md:85-109]()

---

## Architectural Philosophy

### Pre-emptive Memory Management

The system prioritizes stability by checking memory availability before attempting to load a model. The `EnginePool` coordinates with the `ProcessMemoryEnforcer` to ensure the system stays within defined limits, evicting LRU models if necessary [README.md:170-174]().

Diagram: EnginePool Loading and Memory Enforcement Flow
```mermaid
graph TB
    subgraph "omlx/engine/pool.py"
        Request["EnginePool.get_engine(model_id)"]
        Check["EnginePool.is_loaded(model_id)"]
        Evict["EnginePool.evict_lru_model()"]
        Enforce["ProcessMemoryEnforcer.check_limit()"]
        Load["EnginePool._load_engine_instance()"]
    end

    Request --> Check
    Check -- "False" --> Evict
    Evict --> Enforce
    Enforce --> Load
    Check -- "True" --> Return["Return_Engine_Instance"]
    Load --> Return
```
Sources: [omlx/server.py:220-226](), [README.md:170-175]()

### Specialized Engine Architecture

oMLX uses specialized engine implementations to handle different model modalities, enabling model-specific optimizations:

| Engine Type | Code Entity | Purpose |
|-------------|-------------|---------|
| **Batched LLM** | `BaseEngine` / `BatchedEngine` | Continuous batching for text LLMs [omlx/server.py:217]() |
| **VLM** | `VLMBatchedEngine` | Vision-Language and OCR model serving [omlx/server.py:217]() |
| **Embedding** | `EmbeddingEngine` | Text embedding generation [omlx/server.py:220]() |
| **Reranker** | `RerankerEngine` | Document reranking and scoring [tests/integration/test_server_endpoints.py:23]() |

Sources: [omlx/server.py:217-220](), [tests/integration/test_server_endpoints.py:20-23]()

---

## System Architecture

The following diagram maps the high-level request flow to specific classes and modules within the oMLX codebase.

Diagram: oMLX System Component Architecture
```mermaid
graph TD
    subgraph "omlx/server.py"
        Server["FastAPIApp"]
        OpenAI["/v1/chat/completions"]
        Anthropic["/v1/messages"]
        Responses["/v1/responses"]
    end

    subgraph "omlx/engine/"
        Pool["EnginePool"]
        BE["BatchedEngine"]
        VLM["VLMBatchedEngine"]
        EE["EmbeddingEngine"]
        RE["RerankerEngine"]
    end

    subgraph "omlx/cache/"
        Sched["Scheduler"]
        Cache["PagedCacheManager"]
        SSD["PagedSSDCacheManager"]
    end

    Client(("Client")) --> Server
    Server --> OpenAI & Anthropic & Responses
    Server --> Pool
    Pool --> BE & VLM & EE & RE
    BE & VLM --> Sched
    Sched --> Cache
    Cache <--> SSD
```
Sources: [omlx/server.py:30-38](), [omlx/server.py:178-226](), [README.md:147-160]()

---

## Configuration and Deployment

### Configuration Hierarchy
oMLX employs a tiered configuration hierarchy:
1.  **CLI Arguments**: Overrides all other settings (e.g., `--model-dir`) [omlx/server.py:21-27]()
2.  **Environment Variables**: `OMLX_MODEL_DIR`, `OMLX_PORT`, etc. [README.md:142]()
3.  **`settings.json`**: Persisted server-wide settings [README.md:142]()
4.  **`ModelSettings`**: Per-model overrides (TTL, pinning, sampling) managed via the Admin Dashboard [README.md:176-182]()

### Deployment Modes
- **macOS App**: A native application with a menu bar interface and auto-update support [README.md:51-54]()
- **Homebrew Service**: Runs as a background daemon using `brew services` [README.md:65-71]()
- **CLI**: Standard terminal execution via `omlx serve` [README.md:122]()

Sources: [README.md:51-142](), [omlx/server.py:21-27]()

---

