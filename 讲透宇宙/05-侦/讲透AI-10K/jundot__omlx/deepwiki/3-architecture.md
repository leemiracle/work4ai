<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-api.md](docs/admin-api.md)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/server.py](omlx/server.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page provides a high-level overview of oMLX's system architecture, detailing how major components—including the API layer, `EnginePool`, `Scheduler`, cache system, and admin interface—interact to deliver high-throughput, low-latency LLM inference optimized for Apple Silicon.

## Component Summary

| Component | Class / Symbol | File | Responsibility |
|-----------|----------------|------|----------------|
| API Server | `FastAPI` app | [omlx/server.py:60-65]() | HTTP routing, authentication, SSE streaming, and server lifecycle |
| Engine Pool | `EnginePool` | [omlx/engine_pool.py:17-54]() | Multi-model lifecycle management, LRU eviction, TTL unloading, and model pinning |
| Engine Entry | `EngineEntry` | [omlx/engine_pool.py:16-24]() | Per-model state tracking including path, type, size, and resident engine instance |
| LLM Engine | `BatchedEngine` | [omlx/engine/batched.py:62-68]() | Continuous batching wrapper for text-only language models |
| VLM Engine | `VLMBatchedEngine` | [omlx/engine/vlm.py:3-24]() | Image-conditioned and OCR-supported multi-modal inference |
| Scheduler | `Scheduler` | [omlx/scheduler.py:3-12]() | Request scheduling, waiting/running queues, and continuous batching integration |
| Cache Manager | `PagedCacheManager` | [omlx/scheduler.py:56-56]() | Block-based memory management with copy-on-write semantics |
| Admin Routes | `APIRouter` | [omlx/admin/routes.py:31-31]() | Management endpoints for stats, settings modification, and model downloading |

**Sources:** [omlx/server.py:60-65](), [omlx/engine_pool.py:17-54](), [omlx/engine/batched.py:62-68](), [omlx/engine/vlm.py:3-24](), [omlx/scheduler.py:3-12](), [omlx/admin/routes.py:31-31]()

---

## System Architecture

oMLX is structured into distinct architectural layers that bridge high-level API requests down to Metal-accelerated execution on Apple Silicon Unified Memory. The architecture integrates model distribution, serving endpoints, concurrent engine management, and tiered caching.

**Diagram: oMLX Component Hierarchy and Code Entities**

```mermaid
graph TB
    subgraph Distribution ["Distribution Layer"]
        Homebrew["Homebrew Formula (omlx.rb)"]
        MacApp["macOS Menu Bar App (PyObjC)"]
    end

    subgraph APILayer ["API Server Layer"]
        FastAPIApp["FastAPI app (omlx/server.py:60)"]
        AdminRouter["Admin Routes (omlx/admin/routes.py:31)"]
    end

    subgraph CoreEngine ["Inference & Scheduling Layer"]
        EnginePool["EnginePool (omlx/engine_pool.py:17)"]
        BatchedEngine["BatchedEngine (omlx/engine/batched.py:62)"]
        VLMEngine["VLMBatchedEngine (omlx/engine/vlm.py:3)"]
        Scheduler["Scheduler (omlx/scheduler.py:3)"]
    end

    subgraph StorageLayer ["Cache & Memory Layer"]
        PagedCache["PagedCacheManager (omlx/scheduler.py:56)"]
        PrefixCache["BlockAwarePrefixCache (omlx/scheduler.py:58)"]
    end

    Homebrew --> FastAPIApp
    MacApp --> FastAPIApp
    FastAPIApp --> EnginePool
    AdminRouter --> EnginePool
    EnginePool --> BatchedEngine
    EnginePool --> VLMEngine
    BatchedEngine --> Scheduler
    VLMEngine --> Scheduler
    Scheduler --> PagedCache
    Scheduler --> PrefixCache
```

**Sources:** [omlx/server.py:60-65](), [omlx/admin/routes.py:31-31](), [omlx/engine_pool.py:17-54](), [omlx/engine/batched.py:62-68](), [omlx/engine/vlm.py:3-24](), [omlx/scheduler.py:3-12]()

---

## Request Processing Pipeline

When an inference request arrives, it passes through authentication, model resolution via the engine pool, and entry into the continuous batching scheduler.

**Diagram: Request Lifecycle and Execution Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Server as "FastAPI (omlx/server.py)"
    participant Pool as "EnginePool (omlx/engine_pool.py)"
    participant Engine as "BatchedEngine (omlx/engine/batched.py)"
    participant Sched as "Scheduler (omlx/scheduler.py)"

    Client->>Server: "POST /v1/chat/completions"
    Server->>Pool: "get_engine(model_id)"
    
    alt "Model Not Loaded"
        Pool->>Pool: "_evict_for_model(model_id)"
        Pool->>Engine: "load_model()"
    end
    
    Pool-->>Server: "Return Active Engine"
    Server->>Engine: "generate(ChatCompletionRequest)"
    Engine->>Sched: "add_request(Request)"
    
    loop "Continuous Batching Loop"
        Sched->>Sched: "step() / BatchGenerator"
        Sched-->>Engine: "Yield RequestOutput"
        Engine-->>Server: "Stream Token Chunk"
        Server-->>Client: "SSE Event"
    end
```

**Sources:** [omlx/server.py:60-65](), [omlx/engine_pool.py:17-54](), [omlx/engine/batched.py:62-68](), [omlx/scheduler.py:3-12]()

---

## Engine Pool and Memory Management

The `EnginePool` [omlx/engine_pool.py:17-54]() coordinates model loading, memory limits, and LRU eviction across concurrent models. 

### Lifecycle and Eviction
- **Pre-load Validation**: Before loading a checkpoint, `EnginePool` checks available memory against device limits.
- **LRU Eviction**: Unpinned models that are least recently used are unloaded when memory headroom is exhausted [omlx/engine_pool.py:9-10]().
- **Model Pinning**: Critical models can be pinned to prevent eviction [omlx/engine_pool.py:10-10]().

**Sources:** [omlx/engine_pool.py:17-54]()

---

## Scheduler and Continuous Batching

The `Scheduler` [omlx/scheduler.py:3-12]() manages waiting and active execution queues to maximize token throughput.

### Key Responsibilities
- **Continuous Batching**: Dynamically merges new prefill prompts with ongoing decode iterations using underlying `BatchGenerator` mechanics [omlx/scheduler.py:11-11]().
- **Prefix Caching**: Integrates with `BlockAwarePrefixCache` [omlx/scheduler.py:58-58]() to reuse KV cache blocks across shared prompt prefixes.
- **Paged Cache Management**: Uses `PagedCacheManager` [omlx/scheduler.py:56-56]() for block-granular memory allocation.

**Sources:** [omlx/scheduler.py:3-12](), [omlx/scheduler.py:56-58]()

---

## Configuration Hierarchy

Configuration settings flow through a strict precedence hierarchy:

1. **Request-level Parameters**: Overrides passed directly in API payloads [omlx/api/openai_models.py:128-128]().
2. **Model-Specific Settings**: Stored per model via `ModelSettingsManager` [omlx/admin/routes.py:65-77]().
3. **Global Settings**: Loaded via `GlobalSettings` from environment variables or `settings.json` [omlx/settings.py:13-20]().
4. **System Defaults**: Hardcoded fallback parameters in `SchedulerConfig` [omlx/scheduler.py:116-134]() and `ServerSettings` [omlx/settings.py:44-61]().

**Sources:** [omlx/admin/routes.py:65-77](), [omlx/settings.py:13-61](), [omlx/scheduler.py:116-134]()

---

