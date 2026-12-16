<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 3 Engine Architecture · fetched 2026-11-22 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/engine-core-client/src/client.rs](rust/src/engine-core-client/src/client.rs)
- [rust/src/engine-core-client/src/client/imp.rs](rust/src/engine-core-client/src/client/imp.rs)
- [rust/src/engine-core-client/src/client/state.rs](rust/src/engine-core-client/src/client/state.rs)
- [rust/src/engine-core-client/src/client/stream.rs](rust/src/engine-core-client/src/client/stream.rs)
- [rust/src/engine-core-client/src/metrics.rs](rust/src/engine-core-client/src/metrics.rs)
- [rust/src/engine-core-client/src/mock_engine.rs](rust/src/engine-core-client/src/mock_engine.rs)
- [rust/src/engine-core-client/src/protocol/handshake.rs](rust/src/engine-core-client/src/protocol/handshake.rs)
- [rust/src/engine-core-client/src/protocol/output.rs](rust/src/engine-core-client/src/protocol/output.rs)
- [rust/src/engine-core-client/src/protocol/stats.rs](rust/src/engine-core-client/src/protocol/stats.rs)
- [rust/src/engine-core-client/src/tests/client.rs](rust/src/engine-core-client/src/tests/client.rs)
- [rust/src/engine-core-client/src/tests/python_compat.py](rust/src/engine-core-client/src/tests/python_compat.py)
- [rust/src/llm/src/lib.rs](rust/src/llm/src/lib.rs)
- [rust/src/llm/src/log_stats.rs](rust/src/llm/src/log_stats.rs)
- [rust/src/llm/src/output.rs](rust/src/llm/src/output.rs)
- [rust/src/llm/src/request_metrics.rs](rust/src/llm/src/request_metrics.rs)
- [rust/src/llm/tests/generate.rs](rust/src/llm/tests/generate.rs)
- [rust/src/metrics/Cargo.toml](rust/src/metrics/Cargo.toml)
- [rust/src/metrics/src/buckets.rs](rust/src/metrics/src/buckets.rs)
- [rust/src/metrics/src/lib.rs](rust/src/metrics/src/lib.rs)
- [rust/src/metrics/src/renderer.rs](rust/src/metrics/src/renderer.rs)
- [rust/src/metrics/src/request.rs](rust/src/metrics/src/request.rs)
- [rust/src/metrics/src/scheduler.rs](rust/src/metrics/src/scheduler.rs)
- [tests/v1/engine/test_engine_core.py](tests/v1/engine/test_engine_core.py)
- [tests/v1/kv_connector/unit/test_handshake_pp_aggregation.py](tests/v1/kv_connector/unit/test_handshake_pp_aggregation.py)
- [vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/metrics.py](vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/metrics.py)
- [vllm/v1/engine/__init__.py](vllm/v1/engine/__init__.py)
- [vllm/v1/engine/core.py](vllm/v1/engine/core.py)

</details>



## Purpose and scope

This page introduces the main V1 engine components and how they fit together: `EngineCore`, frontend clients, request and output messages, scheduling, KV-cache setup, and observability. It is an architectural map; the linked child pages cover each subsystem in detail. `EngineCore` is described as the engine’s inner loop and is initialized with a `VllmConfig` and an executor class [vllm/v1/engine/core.py:130-140]().

Sources: [vllm/v1/engine/core.py:130-140]()

---

## 3.1. EngineCore and Client APIs

`EngineCore` is the Python engine’s central runtime component. During initialization it creates the model executor, initializes KV caches, and selects a scheduler class from the configuration [vllm/v1/engine/core.py:164-190](). The Rust `EngineCoreClient` provides a frontend-to-engine client abstraction; its transport configuration supports either frontend-owned startup handshaking or adopting listeners that a Python supervisor has already bound [rust/src/engine-core-client/src/client.rs:39-91]().

The Rust `EngineCoreLlm` is a thin generate-and-abort facade over `EngineCoreClient`, while the `Llm` trait describes the higher-level tokenized generation interface [rust/src/llm/src/lib.rs:67-80](), [rust/src/llm/src/lib.rs:123-147](). For details, see [EngineCore and Client APIs](#3.1).

**Diagram: Engine core and client code entities**

```mermaid
flowchart LR
    Frontend["Frontend caller"]
    Llm["Llm"]
    EngineCoreLlm["EngineCoreLlm"]
    EngineCoreClient["EngineCoreClient"]
    TransportMode["TransportMode"]
    EngineCore["EngineCore"]
    Executor["model_executor"]
    Scheduler["Scheduler"]

    Frontend --> Llm
    Llm --> EngineCoreLlm
    EngineCoreLlm --> EngineCoreClient
    EngineCoreClient --> TransportMode
    TransportMode --> EngineCore
    EngineCore --> Executor
    EngineCore --> Scheduler
```

Sources: [vllm/v1/engine/core.py:130-140](), [vllm/v1/engine/core.py:164-190](), [rust/src/engine-core-client/src/client.rs:39-91](), [rust/src/llm/src/lib.rs:67-80](), [rust/src/llm/src/lib.rs:123-147]()

---

## 3.2. Request Lifecycle and State Management

`EngineCoreRequest` is the engine-facing request message type. Its definition begins with fields for the request ID and prompt token IDs [vllm/v1/engine/__init__.py:175-184](). The corresponding Rust protocol also defines `EngineCoreRequest`; its client maintains a request registry that associates request IDs with output receivers [rust/src/engine-core-client/src/protocol/request.rs:42-43](), [rust/src/engine-core-client/src/client/imp.rs:125-143]().

Engine outputs are represented by `EngineCoreOutput` and grouped in `EngineCoreOutputs`; the message types include generated token IDs and may carry a finish reason [vllm/v1/engine/__init__.py:69-90](), [vllm/v1/engine/__init__.py:175-184](). For the request state model and processing pipeline, see [Request Lifecycle and State Management](#3.2).

**Diagram: Request and output entities across the engine boundary**

```mermaid
flowchart LR
    Caller["Frontend caller"]
    Request["EngineCoreRequest"]
    Registry["RequestRegistry"]
    Core["EngineCore"]
    Output["EngineCoreOutput"]
    Outputs["EngineCoreOutputs"]
    Receiver["OutputReceiver"]

    Caller --> Request
    Request --> Core
    Request --> Registry
    Core --> Outputs
    Outputs --> Output
    Output --> Receiver
```

Sources: [vllm/v1/engine/__init__.py:69-90](), [vllm/v1/engine/__init__.py:175-184](), [rust/src/engine-core-client/src/client/imp.rs:125-143]()

---

## 3.3. Scheduler and Resource Allocation

`EngineCore` obtains the scheduler implementation through `vllm_config.scheduler_config.get_scheduler_cls()` and sets up scheduling as part of engine initialization [vllm/v1/engine/core.py:187-193](). The scheduler interface and `SchedulerOutput` are imported as engine components, connecting scheduling decisions to the engine’s execution loop [vllm/v1/engine/core.py:76-77]().

Scheduling limits and algorithms, preemption, token budgets, and the async scheduler variant are covered in [Scheduler and Resource Allocation](#3.3).

Sources: [vllm/v1/engine/core.py:76-77](), [vllm/v1/engine/core.py:187-193]()

---

## 3.4. KV Cache Management and Prefix Caching

KV-cache setup is part of `EngineCore` initialization: the engine initializes caches and receives a `KVCacheConfig` before completing setup [vllm/v1/engine/core.py:178-180](). The engine also imports KV-cache planning and utility components, including functions for resolving cache layouts and block sizes [vllm/v1/engine/core.py:58-74]().

The startup-ready response can report KV-cache capacity and prefix-hash configuration to a frontend [vllm/v1/engine/__init__.py:109-153](). For block allocation, prefix caching, and KV event publishing, see [KV Cache Management and Prefix Caching](#3.4).

Sources: [vllm/v1/engine/core.py:58-74](), [vllm/v1/engine/core.py:178-180](), [vllm/v1/engine/__init__.py:109-153]()

---

## 3.5. Input and Output Processing

The engine-facing request type is `EngineCoreRequest`; engine output types include `EngineCoreOutput` and the batched `EngineCoreOutputs` [vllm/v1/engine/__init__.py:69-90](), [vllm/v1/engine/__init__.py:175-184](). The output schema includes generated token IDs, finish reasons, and optional logprob-related fields [vllm/v1/engine/__init__.py:69-90]().

Input rendering, multimodal preparation, detokenization, and streaming response construction are detailed in [Input and Output Processing](#3.5).

Sources: [vllm/v1/engine/__init__.py:69-90](), [vllm/v1/engine/__init__.py:175-184]()

---

## 3.6. Metrics and Observability

`EngineCore` imports scheduler statistics types, and its initialization accepts a `log_stats` option [vllm/v1/engine/core.py:115-116](), [vllm/v1/engine/core.py:133-140](). The Rust engine-core client creates scheduler-stat and iteration-metric recorders when engine statistics are enabled [rust/src/engine-core-client/src/client/imp.rs:68-109]().

For metrics collection, logging, tracing, and monitoring interfaces, see [Metrics and Observability](#3.6).

Sources: [vllm/v1/engine/core.py:115-116](), [vllm/v1/engine/core.py:133-140](), [rust/src/engine-core-client/src/client/imp.rs:68-109]()

---

