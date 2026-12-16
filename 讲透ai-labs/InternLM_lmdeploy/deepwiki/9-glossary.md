<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_checker.py](lmdeploy/pytorch/engine/engine_checker.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/logits_process.py](lmdeploy/pytorch/engine/logits_process.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/pytorch/engine/test_request.py](tests/pytorch/engine/test_request.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This page provides definitions and technical context for codebase-specific terms, domain concepts, and architectural components within LMDeploy. It serves as a reference for onboarding engineers to understand the internal language and implementation details of the system.

## Core Architectural Terms

### TurboMind
The high-performance C++/CUDA inference engine of LMDeploy. It is designed for maximum throughput and low latency, featuring custom CUDA kernels specialized for attention, quantization, and sampling optimizations. TurboMind supports weight-only 4-bit quantization (W4A16), KV cache quantization in INT4/INT8 and FP8 formats, and advanced tensor parallelism (TP), expert parallelism (EP) for MoE models, and multi-node distributed inference. TurboMind also supports MXFP4 FP4 expert weights on NVIDIA GPUs from V100 onwards. 

Key implementation:
- Class `TurboMind` in `lmdeploy/turbomind/turbomind.py` encapsulates the engine lifecycle, model loading (including direct HuggingFace model loading), tokenizer integration, and inference orchestration. It relies on a core C++ extension `_tm` that manages device interfaces and kernel calls.  
- Parallelism configuration (DP, TP, CP, EP sizes) and multi-node setup are derived and updated in `complete_parallel_config` and `update_parallel_config` [lmdeploy/turbomind/turbomind.py:62-106](), [lmdeploy/turbomind/turbomind.py:107-165]().

### PyTorch Engine
A secondary inference engine implemented entirely in Python, designed for flexibility, rapid experimentation, and compatibility with various hardware backends including NVIDIA CUDA and Huawei Ascend NPUs. Features include dynamic graph optimizations, CUDA graph capture support, speculative decoding, and disaggregated serving.

Key implementation:
- Class `Engine` in `lmdeploy/pytorch/engine/engine.py` handles model loading (supporting adapters and lora), environment checks, request management, sequence scheduling, and interaction with executors for actual computation.  
- Uses a modular backend design, configurable with options in `PytorchEngineConfig`.  
- Fully integrates support for model strategies, KV cache blocking, and speculative decoding [lmdeploy/pytorch/engine/engine.py:93-173]().

### AsyncEngine
An asynchronous serving-level wrapper for LMDeploy inference engines (both TurboMind and PyTorch). It manages the lifecycle of sessions and requests, handles concurrency, coordinates request scheduling, and processes generation results via callbacks. It tracks an internal generation epoch for session-wide aborts or resets.

Found at `lmdeploy/serve/core/async_engine.py` (not fully shown here), but referenced in the FastAPI API server which forms the front-facing OpenAI-compatible serving endpoint [lmdeploy/serve/openai/api_server.py:51-63]().

### Continuous Batching (Persistent Batching)
A technique used to increase GPU utilization by enabling the engine to insert incoming requests into ongoing batches without waiting for batch completion cycles. This results in higher throughput and better latency profiles during inference [README.md:100]().

---

## Model & Chat System

### Chat Template
Defines how user input messages with roles (e.g., `user`, `assistant`, `system`) are formatted into prompt strings consumed by the model. Chat templates handle separators, start/end tokens, and system prompts.

- The registry `MODELS` (from `mmengine.Registry`) manages all chat template classes registered under `lmdeploy.model` [lmdeploy/model.py:14-40]().  
- `ChatTemplateConfig` dataclass contains the user-configurable parameters for templates, including system prompts, user/assistant delimiting tokens, tool invocation prompts, and stop words [lmdeploy/model.py:36-71]().  
- The `BaseChatTemplate` class provides the default implementation of prompt formatting and message concatenation, supporting plain string or JSON style messages [lmdeploy/model.py:113-181]().

**Chat Template Implementation Flow Diagram**
```mermaid
graph TD
  subgraph "Natural Language Space"
    UM["User Message"] --> CTC["ChatTemplateConfig (lmdeploy/model.py)"]
    SP["System Prompt"] --> CTC
  end

  subgraph "Code Entity Space"
    CTC -->|model_name| Reg["MODELS Registry (lmdeploy/model.py)"]
    Reg -->|returns| BaseTemp["BaseChatTemplate (lmdeploy/model.py)"]
    BaseTemp -->|messages2prompt| PromptStr["Formatted Prompt String"]
  end
```

Sources: [lmdeploy/model.py:14-110](), [lmdeploy/model.py:113-188]()

---

### Stop Words / Bad Words
- **Stop Words**: Tokens or strings that signal the generation process to stop when encountered.  
- **Bad Words**: Tokens forbidden from being generated by the model to prevent undesired outputs.  
These are supported and propagated through the generation configuration and logits processing layers [lmdeploy/messages.py:20-28]().

---

## Inference & Execution

### Blocked KV Cache
A memory management system which divides the key-value cache into fixed-sized blocks. This "paged attention" scheme allows for efficient memory reuse, reduced fragmentation, and automatic prefix caching optimizations. It supports advanced eviction policies and multi-GPU block distribution.

Configuration and parameters are encapsulated in the `CacheConfig` dataclass, which includes fields like `block_size`, `num_gpu_blocks`, and `quant_policy` (for INT4/INT8/FP8 caching) [lmdeploy/pytorch/config.py:155-170]().

---

### Executor
Executor abstracts the execution of inference compute kernels on devices. It supports different backend executors, including:
- **RayExecutor**: For multi-node and distributed multi-GPU orchestration via Ray.
- **DistributedExecutor**: Backend-aware executor optimized for device types and parallelism strategies.

Executors are instantiated via the `build_executor` factory method invoked by the `Engine` class based on configuration [lmdeploy/pytorch/engine/engine.py:160-174]().

---

### Tensor Parallelism (TP)
A model parallelism method where model weights (tensors) are split across multiple GPUs to increase effective model size and throughput. LMDeploy supports TP for both TurboMind and PyTorch engines.  
TurboMind manages TP dimensions through configuration fields like `attn_tp_size` and `mlp_tp_size` handled in parallel config updates [lmdeploy/turbomind/turbomind.py:62-106]().  
In PyTorch, tensor parallelism is configured via `DistConfig` in engine setup [lmdeploy/pytorch/config.py:140-200]().

---

### Natural Language to Code Request Flow
The below sequence diagram shows how a chat completion request flows from the OpenAI-compatible REST API server through LMDeploy internal structures down to token generation.

```mermaid
sequenceDiagram
    participant API as "API Server\n(lmdeploy/serve/openai/api_server.py)"
    participant AsyncEng as "AsyncEngine\n(lmdeploy/serve/core/async_engine.py)"
    participant ReqMgr as "RequestManager\n(lmdeploy/pytorch/engine/request.py)"
    participant Scheduler as "Scheduler\n(lmdeploy/pytorch/paging/scheduler.py)"
    participant Executor as "Executor\n(lmdeploy/pytorch/engine/executor/base.py)"

    API->>AsyncEng: generate(ChatCompletionRequest)
    AsyncEng->>ReqMgr: add_request(session_id, input_ids)
    ReqMgr->>Scheduler: schedule()
    Note over Scheduler: Allocates KV Cache Blocks & Manages Batching
    Scheduler->>Executor: execute(batch)
    Executor->>Executor: Run Model Step (forward)
    Executor-->>AsyncEng: Yield Token IDs and Logits
    AsyncEng-->>API: Stream Tokens / Response
```

Sources: [lmdeploy/serve/openai/api_server.py:72-84](), [lmdeploy/pytorch/engine/engine.py:160-185](), [lmdeploy/pytorch/engine/request.py:30-80]()

---

## Quantization Jargon

| Term         | Definition                                                                                  | Code Pointer                                       |
|--------------|---------------------------------------------------------------------------------------------|---------------------------------------------------|
| **W4A16**    | 4-bit weight, 16-bit activation quantization, common for AWQ                                | [docs/en/supported_models/supported_models.md:7-13]() |
| **KV INT8/INT4** | Key-Value cache quantized to 8-bit or 4-bit to reduce memory usage                       | [README.md:60](), [lmdeploy/messages.py:20-27]()  |
| **AWQ**      | Activation-aware Weight Quantization, a 4-bit quantization scheme                           | [README.md:87](), [lmdeploy/pytorch/config.py:18-50]() |
| **FP8**      | 8-bit floating point quantization (e4m3fn or e5m2) for KV cache                            | [lmdeploy/messages.py:25-26]()                     |
| **TurboQuant** | Custom TurboMind KV cache quantization: 4bit QJL4 weights + 2bit MSE for values            | [lmdeploy/messages.py:27]()                         |
| **MXFP4**    | Microscaling 4-bit floating point format supported by TurboMind, uses expert weights       | [README.md:38](), [lmdeploy/turbomind/turbomind.py]()|

---

## Serving & Protocols

### OpenAI Protocol Compatibility
LMDeploy provides an API server compatible with OpenAI's chat completion protocol, processing JSON requests including chat messages, temperature, stop sequences, and tool-calling configurations.

Key classes:
- `ChatCompletionRequest`: Defines request schema including tools and response formats [lmdeploy/serve/openai/protocol.py:171-205]().
- `UsageInfo`: Tracks prompt and completion token counts, including prefix cache tokens [lmdeploy/serve/openai/protocol.py:74-81]().

---

### Session
A logical conversation unit where multiple requests share context and cache KV states. Managed via session ID mappings for user to internal sessions in the `ServerContext` of the API server. Sessions allow persistent KV caches and generation state across turns.

Session creation, lookup, and epoch stamping are implemented in `ServerContext` [lmdeploy/serve/openai/api_server.py:54-98]().

---

### Disaggregated Serving
A deployment mode that separates prefill computation (building KV cache) and decoding (generating tokens) across different inference nodes or processes. This reduces load and can optimize resource usage.

- Engine roles (`EngineRole`) define the node responsibility (Prefill, Decode, Hybrid) [lmdeploy/pytorch/disagg/config.py:14]().  
- Migration protocols using messages like `MigrationRequest` manage cache block migration [lmdeploy/pytorch/engine/engine.py:54-67](), [lmdeploy/messages.py:11-12]().  
- The PyTorch engine supports this via special `EngineRole` config and KVConnector components.

---

Sources:  
- [lmdeploy/turbomind/turbomind.py:62-165]()  
- [lmdeploy/pytorch/engine/engine.py:93-173]()  
- [lmdeploy/model.py:14-110](), [lmdeploy/model.py:113-181]()  
- [lmdeploy/messages.py:20-28]()  
- [lmdeploy/pytorch/config.py:155-170]()  
- [lmdeploy/serve/openai/api_server.py:51-98]()  
- [lmdeploy/serve/openai/protocol.py:70-200]()  
- [lmdeploy/pytorch/engine/request.py:30-80]()  

# End of Glossary