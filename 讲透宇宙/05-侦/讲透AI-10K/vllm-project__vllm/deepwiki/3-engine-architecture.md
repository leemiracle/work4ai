<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 3 Engine Architecture · fetched 2026-11-19 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/proto/control.proto](rust/proto/control.proto)
- [rust/src/engine-core-client/src/client.rs](rust/src/engine-core-client/src/client.rs)
- [rust/src/engine-core-client/src/client/imp.rs](rust/src/engine-core-client/src/client/imp.rs)
- [rust/src/engine-core-client/src/client/state.rs](rust/src/engine-core-client/src/client/state.rs)
- [rust/src/engine-core-client/src/error.rs](rust/src/engine-core-client/src/error.rs)
- [rust/src/engine-core-client/src/metrics.rs](rust/src/engine-core-client/src/metrics.rs)
- [rust/src/engine-core-client/src/mock_engine.rs](rust/src/engine-core-client/src/mock_engine.rs)
- [rust/src/engine-core-client/src/protocol/handshake.rs](rust/src/engine-core-client/src/protocol/handshake.rs)
- [rust/src/engine-core-client/src/protocol/lora.rs](rust/src/engine-core-client/src/protocol/lora.rs)
- [rust/src/engine-core-client/src/protocol/stats.rs](rust/src/engine-core-client/src/protocol/stats.rs)
- [rust/src/engine-core-client/src/tests/client.rs](rust/src/engine-core-client/src/tests/client.rs)
- [rust/src/engine-core-client/src/tests/python_compat.py](rust/src/engine-core-client/src/tests/python_compat.py)
- [rust/src/engine-core-client/src/transport.rs](rust/src/engine-core-client/src/transport.rs)
- [rust/src/llm/src/log_stats.rs](rust/src/llm/src/log_stats.rs)
- [rust/src/metrics/src/scheduler.rs](rust/src/metrics/src/scheduler.rs)
- [rust/src/server/src/grpc/control.rs](rust/src/server/src/grpc/control.rs)
- [rust/src/server/src/grpc/tests.rs](rust/src/server/src/grpc/tests.rs)
- [rust/src/server/src/lora.rs](rust/src/server/src/lora.rs)
- [rust/src/server/src/routes/lora.rs](rust/src/server/src/routes/lora.rs)
- [tests/compile/test_wrapper.py](tests/compile/test_wrapper.py)
- [tests/v1/engine/test_engine_core_client.py](tests/v1/engine/test_engine_core_client.py)
- [tests/v1/shutdown/test_delete.py](tests/v1/shutdown/test_delete.py)
- [vllm/compilation/wrapper.py](vllm/compilation/wrapper.py)
- [vllm/engine/protocol.py](vllm/engine/protocol.py)
- [vllm/entrypoints/llm.py](vllm/entrypoints/llm.py)
- [vllm/v1/engine/__init__.py](vllm/v1/engine/__init__.py)
- [vllm/v1/engine/async_llm.py](vllm/v1/engine/async_llm.py)
- [vllm/v1/engine/core.py](vllm/v1/engine/core.py)
- [vllm/v1/engine/core_client.py](vllm/v1/engine/core_client.py)
- [vllm/v1/engine/llm_engine.py](vllm/v1/engine/llm_engine.py)

</details>



This page provides a high-level overview of the core engine components in the vLLM V1 inference engine. It describes central abstractions such as the `EngineCore` class that runs the inner model execution loop [vllm/v1/engine/core.py:128-144](), client API abstractions (`EngineCoreClient`) [vllm/v1/engine/core_client.py:96-104](), request lifecycle management via `EngineCoreRequest` [vllm/v1/engine/__init__.py:164-188](), scheduling, KV cache management, input/output processing, and observability. Each subsection introduces key concepts and links to child pages for detailed technical documentation.

Sources: [vllm/v1/engine/core.py:128-144](), [vllm/v1/engine/core_client.py:96-104](), [vllm/v1/engine/__init__.py:164-188]()

---

## 3.1. EngineCore and Client APIs

The `EngineCore` class manages model execution, hardware resources, and scheduling iteration loops [vllm/v1/engine/core.py:128-144](). When running in multiprocessing mode, `EngineCore` operates inside a background process managed by `EngineCoreProc` [vllm/v1/engine/core_client.py:58]().

Client-facing interfaces (`LLM` and `AsyncLLM`) communicate with the engine core through the `EngineCoreClient` abstract base class [vllm/v1/engine/core_client.py:96-104](). Subclasses such as `InprocClient`, `SyncMPClient`, and `AsyncMPClient` implement various transport mechanisms (in-process calls, synchronous multiprocessing, and asynchronous ZeroMQ IPC/TCP communication) [vllm/v1/engine/core_client.py:96-150]().

Title: "Engine Core and Client Communication Architecture"
```mermaid
classDiagram
    direction LR
    class EngineCoreClient {
        <<abstract>>
        +shutdown()
        +get_output() EngineCoreOutputs
    }
    class AsyncMPClient {
        +make_async_mp_client()
    }
    class InprocClient {
        +__init__()
    }
    class EngineCore {
        +__init__()
        +model_executor: Executor
        +scheduler: SchedulerInterface
    }
    class EngineCoreProc {
        +run_engine_core()
    }

    EngineCoreClient <|-- AsyncMPClient : "implements"
    EngineCoreClient <|-- InprocClient : "implements"
    AsyncMPClient ..> EngineCoreProc : "ZMQ IPC/TCP"
    EngineCoreProc --> EngineCore : "wraps"
    InprocClient --> EngineCore : "direct"
```

For details, see [EngineCore and Client APIs](#3.1).

Sources: [vllm/v1/engine/core.py:128-144](), [vllm/v1/engine/core_client.py:58](), [vllm/v1/engine/core_client.py:96-150]()

---

## 3.2. Request Lifecycle and State Management

Incoming prompts and requests are converted into `EngineCoreRequest` structures, which encapsulate prompt token IDs (`np.ndarray`), sampling parameters (`SamplingParams`), multimodal specifications, and LoRA routing tags [vllm/v1/engine/__init__.py:164-188](). 

Within the engine, requests transition through distinct execution phases—such as waiting, running, and finished—tracked via request state structures and managed by input/output processors [vllm/v1/request.py:1-10]().

For a comprehensive understanding of state transitions and the request pipeline, refer to [Request Lifecycle and State Management](#3.2).

Sources: [vllm/v1/engine/__init__.py:164-188](), [vllm/v1/request.py:1-10]()

---

## 3.3. Scheduler and Resource Allocation

The `Scheduler` class governs request prioritization, token budgets, and memory block allocation, adhering to the `SchedulerInterface` contract [vllm/v1/core/sched/interface.py:75](). It evaluates waiting and running request queues against concurrency limits and produces `SchedulerOutput` objects that dictate the execution graph for each engine step [vllm/v1/core/sched/output.py]() (see also [vllm/v1/engine/core.py:180-193]()).

It handles chunked prefill, preemption, and asynchronous scheduling variants to optimize GPU utilization. For full technical details, see [Scheduler and Resource Allocation](#3.3).

Sources: [vllm/v1/core/sched/interface.py:75](), [vllm/v1/core/sched/output.py](), [vllm/v1/engine/core.py:180-193]()

---

## 3.4. KV Cache Management and Prefix Caching

The KV cache subsystem allocates and recycles intermediate attention key-value states via `KVCacheManager` and `BlockPool` components [vllm/v1/core/kv_cache_utils.py:65-74](). It utilizes `PrefixHashConfig` and block hashes (`BlockHash`) to enable prefix caching, allowing requests with shared prompt prefixes to reuse cached blocks [vllm/v1/core/kv_cache_utils.py:65-74](), [vllm/v1/engine/__init__.py:94-108]().

Event publishers (`KVEventsConfig`) enable synchronization with distributed connectors for remote KV caching and offloading [vllm/v1/engine/__init__.py:138](). For an in-depth explanation, see [KV Cache Management and Prefix Caching](#3.4).

Sources: [vllm/v1/core/kv_cache_utils.py:65-74](), [vllm/v1/engine/__init__.py:94-108](), [vllm/v1/engine/__init__.py:138]()

---

## 3.5. Input and Output Processing

Input processing handles prompt tokenization, validation, embedding injection, and multimodal tensor preparation into `EngineCoreRequest` payloads [vllm/v1/engine/__init__.py:164-188](). On the output side, raw model outputs (`EngineCoreOutputs`) are decoded, detokenized, and formatted into streaming responses or final completion objects containing logprobs and finish reasons (`FinishReason`) [vllm/v1/engine/__init__.py:69-90]().

See [Input and Output Processing](#3.5) for more details.

Sources: [vllm/v1/engine/__init__.py:69-90](), [vllm/v1/engine/__init__.py:164-188]()

---

## 3.6. Metrics and Observability

vLLM collects iteration statistics, scheduler metrics (`SchedulerStats`), and resource utilization data through dedicated stat loggers and recording structures [vllm/v1/metrics/stats.py]() (referenced in [vllm/v1/engine/core.py:113]()). OpenTelemetry tracing is integrated across engine components to capture spans during inference and streaming execution [vllm/v1/engine/core.py:47]().

For detailed instrumentation infrastructure, see [Metrics and Observability](#3.6).

Sources: [vllm/v1/engine/core.py:47](), [vllm/v1/engine/core.py:113](), [vllm/v1/metrics/stats.py]()

---

This parent page links to child pages that provide technical deep dives into each core subsystem mentioned here, enabling contributors and advanced users to explore engine internals on-demand.

---

