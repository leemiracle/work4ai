<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/supported_models.md](docs/models/supported_models.md)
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
- [tests/compile/test_config.py](tests/compile/test_config.py)
- [tests/config/test_config_utils.py](tests/config/test_config_utils.py)
- [tests/config/test_model_arch_config.py](tests/config/test_model_arch_config.py)
- [tests/config/test_speculative_draft_hf_overrides.py](tests/config/test_speculative_draft_hf_overrides.py)
- [tests/config/test_speculative_draft_limits_max_model_len.py](tests/config/test_speculative_draft_limits_max_model_len.py)
- [tests/config/test_speculative_draft_max_position_embeddings.py](tests/config/test_speculative_draft_max_position_embeddings.py)
- [tests/engine/test_arg_utils.py](tests/engine/test_arg_utils.py)
- [tests/models/multimodal/pooling/test_embedding_gemma2.py](tests/models/multimodal/pooling/test_embedding_gemma2.py)
- [tests/models/registry.py](tests/models/registry.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/v1/engine/test_engine_core.py](tests/v1/engine/test_engine_core.py)
- [tests/v1/kv_connector/unit/test_handshake_pp_aggregation.py](tests/v1/kv_connector/unit/test_handshake_pp_aggregation.py)
- [vllm/config/attention.py](vllm/config/attention.py)
- [vllm/config/cache.py](vllm/config/cache.py)
- [vllm/config/compilation.py](vllm/config/compilation.py)
- [vllm/config/model.py](vllm/config/model.py)
- [vllm/config/model_arch.py](vllm/config/model_arch.py)
- [vllm/config/speculative.py](vllm/config/speculative.py)
- [vllm/config/utils.py](vllm/config/utils.py)
- [vllm/config/vllm.py](vllm/config/vllm.py)
- [vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/metrics.py](vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/metrics.py)
- [vllm/engine/arg_utils.py](vllm/engine/arg_utils.py)
- [vllm/model_executor/models/config.py](vllm/model_executor/models/config.py)
- [vllm/model_executor/models/registry.py](vllm/model_executor/models/registry.py)
- [vllm/models/inkling/common/mm_preprocess.py](vllm/models/inkling/common/mm_preprocess.py)
- [vllm/transformers_utils/config.py](vllm/transformers_utils/config.py)
- [vllm/transformers_utils/configs/__init__.py](vllm/transformers_utils/configs/__init__.py)
- [vllm/transformers_utils/model_arch_config_convertor.py](vllm/transformers_utils/model_arch_config_convertor.py)
- [vllm/transformers_utils/processors/__init__.py](vllm/transformers_utils/processors/__init__.py)
- [vllm/v1/engine/__init__.py](vllm/v1/engine/__init__.py)
- [vllm/v1/engine/core.py](vllm/v1/engine/core.py)
- [vllm/v1/worker/gpu/spec_decode/speculator_config.py](vllm/v1/worker/gpu/spec_decode/speculator_config.py)

</details>



## Purpose and scope

This page introduces vLLM’s major components, the V1 engine’s high-level request path, and the repository areas an engineer will encounter. It is an orientation page; detailed installation, usage, and deployment guidance is covered by the child pages. The V1 engine’s `EngineCore` coordinates model execution, KV-cache initialization, and scheduler setup [vllm/v1/engine/core.py:128-193](). `VllmConfig` brings together configuration for model, cache, compilation, parallel execution, scheduling, and other subsystems [vllm/config/vllm.py:32-69]().

Sources: [vllm/v1/engine/core.py:128-193](), [vllm/config/vllm.py:32-69]()

## What is vLLM

vLLM is an inference and serving codebase for generative and pooling models. Its supported-model documentation describes both native vLLM implementations and a Transformers modeling backend, and lists language, embedding, vision-language, and audio-language use cases [docs/models/supported_models.md:3-24](). At a high level, the system combines configuration, request processing, scheduling, KV-cache management, and model execution; the V1 `EngineCore` initializes the executor and cache before constructing its scheduler [vllm/v1/engine/core.py:137-193]().

The configuration includes optimization levels `O0` through `O3`; the documented descriptions distinguish no optimization, quick optimizations, and fuller CUDA-graph optimizations [vllm/config/vllm.py:175-188](). For details on installation and hardware prerequisites, see [Getting Started and Installation](#1.1). For example workflows, see [Examples and Usage Patterns](#1.2), and for per-model deployment guidance, see [Model Recipes and Deployment Guides](#1.3).

Sources: [docs/models/supported_models.md:3-24](), [vllm/v1/engine/core.py:137-193](), [vllm/config/vllm.py:175-188]()

## System Architecture

V1 separates the user-facing engine client from the `EngineCore` inner loop. `AsyncLLM` builds a renderer and `InputProcessor`, while `EngineCore` owns the executor, initializes KV caches, and constructs the scheduler [vllm/v1/engine/core.py:137-193](). The client can also be configured with externally launched engine addresses, which reflects the client/core boundary without requiring a particular process arrangement.

### High-level system components

Title: "vLLM Concepts Mapped to Code Entities"
```mermaid
flowchart LR
    User["User-facing asynchronous engine"] --> AsyncLLM["AsyncLLM"]
    AsyncLLM --> Renderer["renderer_from_config"]
    AsyncLLM --> InputProcessor["InputProcessor"]
    InputProcessor --> Request["EngineCoreRequest"]
    AsyncLLM --> Client["EngineCoreClient"]
    Client --> Core["EngineCore"]
    Core --> Executor["Executor"]
    Core --> Cache["KV cache initialization"]
    Core --> Scheduler["SchedulerInterface"]
    Scheduler --> Output["SchedulerOutput"]
```

Sources: [vllm/v1/engine/core.py:137-193]()

Title: "Configuration Concepts Mapped to Code Entities"
```mermaid
flowchart LR
    Arguments["Engine arguments and CLI options"] --> EngineArgs["EngineArgs and AsyncEngineArgs"]
    EngineArgs --> Config["VllmConfig"]
    Config --> ModelConfig["ModelConfig"]
    Config --> ParallelConfig["ParallelConfig"]
    Config --> CacheConfig["CacheConfig"]
    Config --> SchedulerConfig["SchedulerConfig"]
    Config --> CompilationConfig["CompilationConfig"]
    Config --> Runtime["EngineCore initialization"]
```

`arg_utils.py` imports the configuration types used by the argument layer, including `VllmConfig`, `ModelConfig`, `ParallelConfig`, `CacheConfig`, `SchedulerConfig`, and `CompilationConfig` [vllm/engine/arg_utils.py:37-72](). The `VllmConfig` module imports these subsystem configurations [vllm/config/vllm.py:32-69](), and `EngineCore` receives a `VllmConfig` at initialization [vllm/v1/engine/core.py:137-156]().

Sources: [vllm/engine/arg_utils.py:37-72](), [vllm/config/vllm.py:32-69](), [vllm/v1/engine/core.py:137-156]()

### Layered architecture overview

| Area | Role at a glance | Representative code entities |
|---|---|---|
| User-facing engine | Exposes asynchronous inference through an engine client | `AsyncLLM` |
| Input preparation | Creates a renderer and converts engine inputs toward core requests | `renderer_from_config`, `InputProcessor` |
| Engine coordination | Owns the executor and brings up cache and scheduling components | `EngineCore`, `Executor`, `SchedulerInterface` [vllm/v1/engine/core.py:137-193]() |
| Configuration | Collects subsystem settings used by engine initialization | `VllmConfig`, `ModelConfig`, `ParallelConfig`, `CompilationConfig` [vllm/config/vllm.py:32-69]() |
| Model support | Maps Hugging Face architectures to vLLM implementations and exposes capability queries | `_TEXT_GENERATION_MODELS`, model interfaces [vllm/model_executor/models/registry.py:73-108]() |

Sources: [vllm/v1/engine/core.py:137-193](), [vllm/config/vllm.py:32-69](), [vllm/model_executor/models/registry.py:73-108]()

## Repository Layout

The repository’s top-level areas include `vllm/`, `rust/`, `csrc/`, `tests/`, `examples/`, and `recipes/`. At a high level, `vllm/` contains the Python package, including configuration, engine, and model-support code; `tests/` includes model registry and configuration tests [vllm/config/vllm.py:32-69](), [vllm/v1/engine/core.py:137-193](), [vllm/model_executor/models/registry.py:73-108](), [tests/models/registry.py:16-39](), [tests/test_config.py:27-46](). The other top-level areas provide useful entry points for Rust frontend work, native extensions, examples, and deployment recipes; their detailed contents are outside this page’s scope.

For installation and platform-specific setup, see [Getting Started and Installation](#1.1). For the examples tree, see [Examples and Usage Patterns](#1.2). For the recipes tree and sweep tooling, see [Model Recipes and Deployment Guides](#1.3).

Sources: [vllm/config/vllm.py:32-69](), [vllm/v1/engine/core.py:137-193](), [vllm/model_executor/models/registry.py:73-108](), [tests/models/registry.py:16-39](), [tests/test_config.py:27-46]()

## Request Processing Flow

The following diagram summarizes the principal request-path concepts. `AsyncLLM` creates its renderer and `InputProcessor`; `EngineCore` initializes the executor and KV caches, then selects and constructs a scheduler [vllm/v1/engine/core.py:137-193](). This is a high-level orientation, not a complete account of all message and output-processing steps.

Title: "V1 Request-Path Concepts Mapped to Code Entities"
```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant AsyncLLM as "AsyncLLM"
    participant InputProcessor as "InputProcessor"
    participant Client as "EngineCoreClient"
    participant Core as "EngineCore"
    participant Scheduler as "SchedulerInterface"
    participant Executor as "Executor"
    Caller->>AsyncLLM: "Submit engine input"
    AsyncLLM->>InputProcessor: "Prepare input"
    InputProcessor-->>AsyncLLM: "EngineCoreRequest"
    AsyncLLM->>Client: "Send request"
    Client->>Core: "Deliver request"
    Core->>Scheduler: "Schedule work"
    Scheduler-->>Core: "SchedulerOutput"
    Core->>Executor: "Run model work"
    Executor-->>Core: "ModelRunnerOutput"
    Core-->>Client: "EngineCoreOutputs"
    Client-->>AsyncLLM: "Return outputs"
    AsyncLLM-->>Caller: "Deliver response"
```

Sources: [vllm/v1/engine/core.py:137-193]()

## Getting Started and Installation

For pip wheels, source builds, Docker installation, quickstart guidance, hardware requirements, and platform-specific installation instructions, see [Getting Started and Installation](#1.1).

Sources: [docs/models/supported_models.md:1-1]()

## Examples and Usage Patterns

For a tour of `examples/`—including offline inference, serving, disaggregated serving, pooling, weight transfer, speech-to-text, tool calling, and observability—see [Examples and Usage Patterns](#1.2).

Sources: [docs/models/supported_models.md:1-1]()

## Model Recipes and Deployment Guides

For the `recipes/models/` tree, recipe tooling, and the relationship between deployment recipes, supported models, and benchmarks, see [Model Recipes and Deployment Guides](#1.3).

Sources: [docs/models/supported_models.md:8-18]()

This page is the high-level entry point to vLLM’s codebase. Its child pages cover installation, examples, and model deployment recipes; the remaining wiki sections expand on configuration, engine internals, GPU execution, model support, serving, optimizations, distributed execution, platforms, builds, and testing. vLLM’s model registry maps architecture names to implementations, while the supported-model documentation distinguishes native implementations from the Transformers modeling backend [vllm/model_executor/models/registry.py:73-108](), [docs/models/supported_models.md:8-24]().

Sources: [vllm/model_executor/models/registry.py:73-108](), [docs/models/supported_models.md:8-24]()

---

