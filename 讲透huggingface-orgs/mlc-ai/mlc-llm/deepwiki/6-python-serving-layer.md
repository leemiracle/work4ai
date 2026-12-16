<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 6 Python Serving Layer · fetched 2026-11-18 -->

# Python Serving Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/mlc_llm/cli/calibrate.py](python/mlc_llm/cli/calibrate.py)
- [python/mlc_llm/cli/chat.py](python/mlc_llm/cli/chat.py)
- [python/mlc_llm/cli/serve.py](python/mlc_llm/cli/serve.py)
- [python/mlc_llm/interface/chat.py](python/mlc_llm/interface/chat.py)
- [python/mlc_llm/interface/help.py](python/mlc_llm/interface/help.py)
- [python/mlc_llm/interface/serve.py](python/mlc_llm/interface/serve.py)
- [python/mlc_llm/json_ffi/__init__.py](python/mlc_llm/json_ffi/__init__.py)
- [python/mlc_llm/json_ffi/engine.py](python/mlc_llm/json_ffi/engine.py)
- [python/mlc_llm/protocol/mlc_chat_config.py](python/mlc_llm/protocol/mlc_chat_config.py)
- [python/mlc_llm/protocol/openai_api_protocol.py](python/mlc_llm/protocol/openai_api_protocol.py)
- [python/mlc_llm/serve/__init__.py](python/mlc_llm/serve/__init__.py)
- [python/mlc_llm/serve/config.py](python/mlc_llm/serve/config.py)
- [python/mlc_llm/serve/embedding_engine.py](python/mlc_llm/serve/embedding_engine.py)
- [python/mlc_llm/serve/engine.py](python/mlc_llm/serve/engine.py)
- [python/mlc_llm/serve/engine_base.py](python/mlc_llm/serve/engine_base.py)
- [python/mlc_llm/serve/engine_utils.py](python/mlc_llm/serve/engine_utils.py)
- [python/mlc_llm/serve/entrypoints/openai_entrypoints.py](python/mlc_llm/serve/entrypoints/openai_entrypoints.py)
- [python/mlc_llm/serve/server/server_context.py](python/mlc_llm/serve/server/server_context.py)
- [python/mlc_llm/serve/sync_engine.py](python/mlc_llm/serve/sync_engine.py)
- [tests/python/serve/server/test_embedding_server.py](tests/python/serve/server/test_embedding_server.py)
- [tests/python/serve/test_embedding_engine.py](tests/python/serve/test_embedding_engine.py)

</details>



## Purpose and Scope

This page documents the Python-based serving interfaces that sit on top of the C++ runtime engine. The Python serving layer provides production-ready APIs for model inference, including OpenAI-compatible interfaces, asynchronous request handling, and streaming support.

For details about the underlying C++ engine that executes model inference, see [C++ Runtime Engine](#5). For information about the FastAPI REST endpoints, see [REST API Server](#6.2). For configuration options and runtime tuning, see [OpenAI API Protocol and Configuration](#6.3). For specialized orchestration, see [Microserving and Disaggregated Serving](#6.4).

**Sources:** [python/mlc_llm/serve/engine_base.py:1-32]()

## Architecture Overview

The Python serving layer wraps the C++ threaded engine with Python interfaces that manage request lifecycle, streaming callbacks, and API protocol handling. The layer consists of four main components:

1. **Engine Classes** - Python wrappers around the C++ engine with different concurrency models.
2. **State Management** - Thread-safe callback system for streaming results.
3. **Protocol Handlers** - OpenAI API-compatible request/response processing.
4. **Server Context** - Multi-model registration and routing for the REST server.

**Component map — Python Serving Layer**

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tools\nmlc_llm chat/serve"]
        REST["FastAPI Server\n/v1/chat/completions\n/v1/completions\n/v1/embeddings"]
        SDK["Python SDK\nDirect API calls"]
    end

    subgraph "Python Serving Layer (python/mlc_llm/serve/)"
        subgraph "Engine Variants (engine.py, json_ffi/engine.py)"
            AsyncEngine["AsyncMLCEngine\nProduction async"]
            SyncEngine["MLCEngine\nTesting/debugging"]
            JSONEngine["JSONFFIEngine\nCLI/simple use"]
            EmbEngine["AsyncEmbeddingEngine\nEmbeddings"]
        end

        subgraph "Core (engine_base.py)"
            EngineBase["MLCEngineBase\nCommon init & FFI"]
            EngineState["EngineState\nCallback management"]
            AsyncStream["AsyncRequestStream\nAsync iteration"]
        end

        subgraph "Request Processing (engine_base.py)"
            ChatProc["process_chat_completion_request\nValidation & tokenization"]
            CompProc["process_completion_request\nPrompt processing"]
            GenConfig["GenerationConfig\nSampling parameters"]
        end

        subgraph "Server (server/)"
            ServerCtx["ServerContext\nModel registry"]
        end
    end

    subgraph "C++ Runtime (mlc.serve.*)"
        ThreadedEngine["create_threaded_engine\nBackground loops"]
        Callback["request_stream_callback\nFFI boundary"]
    end

    CLI --> JSONEngine
    REST --> AsyncEngine
    REST --> EmbEngine
    SDK --> AsyncEngine
    SDK --> SyncEngine

    AsyncEngine --> EngineBase
    SyncEngine --> EngineBase

    EngineBase --> EngineState
    EngineBase --> ThreadedEngine

    AsyncEngine --> AsyncStream
    EngineState --> AsyncStream

    ChatProc --> GenConfig
    CompProc --> GenConfig

    ThreadedEngine --> Callback
    Callback --> EngineState

    AsyncEngine --> ServerCtx
    EmbEngine --> ServerCtx
```

**Sources:** [python/mlc_llm/serve/engine_base.py:551-680](), [python/mlc_llm/serve/engine.py:835-900](), [python/mlc_llm/serve/server/server_context.py:11-72](), [python/mlc_llm/serve/embedding_engine.py:11-105]()

## Engine Class Hierarchy

The serving layer provides multiple engine variants built on a common base class. Each variant serves different use cases with different concurrency and API models. For details, see [Engine Classes](#6.1).

| Engine Class | Use Case | API Style | Threading | Location |
|--------------|----------|-----------|-----------|----------|
| `MLCEngineBase` | Base implementation | N/A | Background threads | [python/mlc_llm/serve/engine_base.py:551]() |
| `AsyncMLCEngine` | Production serving | Async/await | Event loop + threads | [python/mlc_llm/serve/engine.py:835]() |
| `MLCEngine` | Testing/debugging | Synchronous | Blocking + threads | [python/mlc_llm/serve/engine.py:1353]() |
| `JSONFFIEngine` | CLI/simple usage | Iterator-based | Background threads | [python/mlc_llm/json_ffi/engine.py:210]() |
| `SyncMLCEngine` | Low-level debugging | Step-by-step | Manual stepping | [python/mlc_llm/serve/sync_engine.py:45]() |

```mermaid
classDiagram
    class MLCEngineBase {
        +EngineState state
        +Dict~str,Callable~ _ffi
        +Tokenizer tokenizer
        +EngineConfig engine_config
        +Conversation conv_template
        +__init__(kind, model, device, ...)
        +terminate()
        +reset()
    }
    
    class AsyncMLCEngine {
        +AsyncChat chat
        +AsyncCompletion completions
        +__init__(model, device, ...)
        +_chat_completion(...) AsyncGenerator
        +_completion(...) AsyncGenerator
    }
    
    class MLCEngine {
        +Chat chat
        +Completion completions
        +__init__(model, device, ...)
        +_chat_completion(...) Iterator
        +_completion(...) Iterator
    }
    
    class JSONFFIEngine {
        +Chat chat
        +EngineState _state
        +BackgroundLoops _background_loops
        +__init__(model, device, ...)
        +metrics() EngineMetrics
    }
    
    class SyncMLCEngine {
        +Dict~str,Callable~ _ffi
        +Tokenizer tokenizer
        +EventTraceRecorder trace_recorder
        +generate(prompts, config)
        +step()
        +add_request(request)
    }
    
    MLCEngineBase <|-- AsyncMLCEngine
    MLCEngineBase <|-- MLCEngine
    
    note for AsyncMLCEngine "Production use<br/>FastAPI servers<br/>Async/await style"
    note for MLCEngine "Testing/debugging<br/>Synchronous calls<br/>Blocking API"
    note for JSONFFIEngine "CLI applications<br/>Simple integration<br/>Iterator-based"
    note for SyncMLCEngine "Low-level access<br/>Manual stepping<br/>Direct C++ wrapper"
```

**Sources:** [python/mlc_llm/serve/engine_base.py:551-680](), [python/mlc_llm/serve/engine.py:835-900](), [python/mlc_llm/serve/engine.py:1353-1400](), [python/mlc_llm/json_ffi/engine.py:210-272](), [python/mlc_llm/serve/sync_engine.py:45-155]()

## REST API Server

The Python serving layer includes a `FastAPI`-based REST server that exposes OpenAI-compatible endpoints. The server is launched via the `mlc_llm serve` CLI command. For details, see [REST API Server](#6.2).

The server uses `ServerContext` to manage multiple hosted models and their corresponding `AsyncMLCEngine` or `AsyncEmbeddingEngine` instances.

**REST Entrypoint Diagram**

```mermaid
graph TD
    CLI["mlc_llm.cli.serve.main"] --> Serve["mlc_llm.interface.serve.serve"]
    Serve --> Engine["AsyncMLCEngine"]
    Serve --> SrvCtx["ServerContext.add_model"]
    Serve --> FastAPI["fastapi.FastAPI"]
    
    FastAPI --> OpenAI["openai_entrypoints.app"]
    FastAPI --> Metrics["metrics_entrypoints.app"]
    FastAPI --> Micro["microserving_entrypoints.app"]
    
    OpenAI -->|"/v1/chat/completions"| ChatReq["request_chat_completion"]
    OpenAI -->|"/v1/embeddings"| EmbReq["request_embedding"]
    
    ChatReq -->|Lookup| SrvCtx
    SrvCtx -->|Return| Engine
    Engine -->|Generate| Response
```

**Sources:** [python/mlc_llm/interface/serve.py:24-132](), [python/mlc_llm/serve/entrypoints/openai_entrypoints.py:1-132](), [python/mlc_llm/serve/server/server_context.py:11-73]()

## OpenAI API Protocol and Configuration

The serving layer implements the OpenAI API protocol using `pydantic` models defined in `openai_api_protocol.py`. This ensures strict validation of incoming requests and standardized responses. Configuration is handled through `EngineConfig` (for runtime engine parameters) and `GenerationConfig` (for sampling parameters). For details, see [OpenAI API Protocol and Configuration](#6.3).

**Key Protocol Entities:**
- `ChatCompletionRequest`: Schema for `/v1/chat/completions`.
- `EmbeddingRequest`: Schema for `/v1/embeddings`.
- `EngineConfig`: Controls `max_num_sequence`, `gpu_memory_utilization`, and speculative decoding modes.
- `GenerationConfig`: Controls `temperature`, `top_p`, and `stop` sequences.

**Sources:** [python/mlc_llm/protocol/openai_api_protocol.py:1-226](), [python/mlc_llm/serve/config.py:9-170](), [python/mlc_llm/protocol/generation_config.py:1-120]()

## Microserving and Disaggregated Serving

For advanced orchestration and distributed deployment, MLC LLM provides a "Microserving" API. This allows for sub-request-level LLM orchestration, such as disaggregating prefill and decode steps across different nodes. For details, see [Microserving and Disaggregated Serving](#6.4).

**Sources:** [python/mlc_llm/serve/entrypoints/microserving_entrypoints.py:1-50](), [python/mlc_llm/serve/server/server_context.py:1-73]()

---

