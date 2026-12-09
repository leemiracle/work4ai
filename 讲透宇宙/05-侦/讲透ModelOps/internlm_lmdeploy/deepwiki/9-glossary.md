<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 9 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/quantization/w4a16.md](docs/en/quantization/w4a16.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/quantization/w4a16.md](docs/zh_cn/quantization/w4a16.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/lite.py](lmdeploy/cli/lite.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/lite/apis/auto_awq.py](lmdeploy/lite/apis/auto_awq.py)
- [lmdeploy/lite/apis/calibrate.py](lmdeploy/lite/apis/calibrate.py)
- [lmdeploy/lite/apis/gptq.py](lmdeploy/lite/apis/gptq.py)
- [lmdeploy/lite/apis/smooth_quant.py](lmdeploy/lite/apis/smooth_quant.py)
- [lmdeploy/lite/quantization/activation/observer.py](lmdeploy/lite/quantization/activation/observer.py)
- [lmdeploy/lite/quantization/awq.py](lmdeploy/lite/quantization/awq.py)
- [lmdeploy/lite/quantization/calibration.py](lmdeploy/lite/quantization/calibration.py)
- [lmdeploy/lite/utils/calib_dataloader.py](lmdeploy/lite/utils/calib_dataloader.py)
- [lmdeploy/lite/utils/load.py](lmdeploy/lite/utils/load.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/backends/cuda/graph_runner.py](lmdeploy/pytorch/backends/cuda/graph_runner.py)
- [lmdeploy/pytorch/backends/cuda/op_backend.py](lmdeploy/pytorch/backends/cuda/op_backend.py)
- [lmdeploy/pytorch/backends/graph_runner.py](lmdeploy/pytorch/backends/graph_runner.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/base.py](lmdeploy/pytorch/engine/base.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/engine_loop.py](lmdeploy/pytorch/engine/engine_loop.py)
- [lmdeploy/pytorch/engine/executor/__init__.py](lmdeploy/pytorch/engine/executor/__init__.py)
- [lmdeploy/pytorch/engine/executor/base.py](lmdeploy/pytorch/engine/executor/base.py)
- [lmdeploy/pytorch/engine/executor/base_worker.py](lmdeploy/pytorch/engine/executor/base_worker.py)
- [lmdeploy/pytorch/engine/executor/mp_executor.py](lmdeploy/pytorch/engine/executor/mp_executor.py)
- [lmdeploy/pytorch/engine/executor/ray_executor.py](lmdeploy/pytorch/engine/executor/ray_executor.py)
- [lmdeploy/pytorch/engine/executor/uni_executor.py](lmdeploy/pytorch/engine/executor/uni_executor.py)
- [lmdeploy/pytorch/engine/inputs_maker.py](lmdeploy/pytorch/engine/inputs_maker.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/envs.py](lmdeploy/pytorch/envs.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [lmdeploy/pytorch/model_inputs.py](lmdeploy/pytorch/model_inputs.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/models/q_modules.py](lmdeploy/pytorch/models/q_modules.py)
- [lmdeploy/pytorch/models/utils/cudagraph.py](lmdeploy/pytorch/models/utils/cudagraph.py)
- [lmdeploy/pytorch/multimodal/data_type.py](lmdeploy/pytorch/multimodal/data_type.py)
- [lmdeploy/pytorch/paging/scheduler.py](lmdeploy/pytorch/paging/scheduler.py)
- [lmdeploy/serve/core/__init__.py](lmdeploy/serve/core/__init__.py)
- [lmdeploy/serve/core/health.py](lmdeploy/serve/core/health.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py](tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py)
- [tests/pytorch/engine/test_inputs_maker.py](tests/pytorch/engine/test_inputs_maker.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This page provides definitions and technical context for codebase-specific terms, domain concepts, and architectural components within LMDeploy. It serves as a reference for onboarding engineers to understand the internal language and implementation details of the system.

## Core Architectural Terms

### TurboMind
The high-performance C++/CUDA inference engine of LMDeploy. It is designed for maximum throughput and low latency, featuring custom CUDA kernels for attention and quantization. It supports weight-only 4-bit quantization (W4A16), KV cache quantization, and recently MXFP4 on NVIDIA GPUs [README.md:38-40](), [README.md:100-110](). Implementation is handled via the `TurboMind` class which interfaces with the `_turbomind` C++ extension [lmdeploy/turbomind/turbomind.py:111-132]().

### PyTorch Engine
A secondary inference backend developed entirely in Python [README.md:68](). It allows for rapid experimentation and supports features like CUDA Graph optimization, graph mode on Ascend platforms, and speculative decoding [README.md:50-52](). The main entry point is the `Engine` class [lmdeploy/pytorch/engine/engine.py:92-107]().

### AsyncEngine
The top-level asynchronous wrapper used for serving. It manages the lifecycle of requests and coordinates with the underlying inference backend (TurboMind or PyTorch) [lmdeploy/serve/openai/api_server.py:50](). It maintains an `epoch` to coordinate session-wide aborts or terminations [lmdeploy/serve/openai/api_server.py:126-128]().

### Continuous Batching (Persistent Batching)
A technique where requests are inserted into the running batch as soon as they arrive, rather than waiting for the entire current batch to finish. This significantly increases GPU utilization and request throughput [README.md:100]().

---

## Model & Chat System

### Chat Template
A structure that defines how raw user messages (roles like `user`, `assistant`, `system`) are formatted into a single string (prompt) that the model understands.
*   **Registry**: Managed via the `MODELS` registry [lmdeploy/model.py:13]().
*   **Config**: Defined in `ChatTemplateConfig`, which allows overriding system prompts, stop words, and separators [lmdeploy/model.py:35-70]().
*   **Base Template**: The `BaseChatTemplate` provides the default logic for concatenating messages into a prompt string [lmdeploy/model.py:113-142]().

### Stop Words / Bad Words
*   **Stop Words**: Specific strings or token IDs that, when generated, signal the engine to terminate generation for that request [lmdeploy/messages.py:125-127]().
*   **Bad Words**: Tokens that the model is explicitly prohibited from generating [lmdeploy/messages.py:126-128]().

### Model Entity Mapping
The following diagram bridges the conceptual chat template to the code entities that implement it.

**Chat Template Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SysPrompt["System Prompt"]
    end

    subgraph "Code Entity Space"
        CTC["ChatTemplateConfig (lmdeploy/model.py)"]
        Registry["MODELS Registry (lmdeploy/model.py)"]
        BaseTempl["BaseChatTemplate (lmdeploy/model.py)"]
        
        CTC -->|model_name| Registry
        Registry -->|returns| BaseTempl
        BaseTempl -->|get_prompt| FinalStr["Formatted Prompt String"]
    end

    UserMsg --> CTC
    SysPrompt --> CTC
```
Sources: [lmdeploy/model.py:13-110](), [lmdeploy/model.py:113-167]()

---

## Inference & Execution

### Blocked KV Cache
A memory management strategy that divides the Key-Value cache into fixed-size "blocks" (paged attention). This prevents memory fragmentation and allows for efficient prefix caching [README.md:100](). Configuration is managed via `CacheConfig`, which defines `block_size` and `num_gpu_blocks` [lmdeploy/pytorch/config.py:108-130]().

### Executor
The component responsible for hardware-level execution. It abstracts the differences between single-GPU and multi-GPU (distributed) environments.
*   **RayExecutor**: Uses Ray for multi-node/multi-GPU distribution [lmdeploy/pytorch/engine/executor/ray_executor.py:23]().
*   **build_executor**: A factory function used by the `Engine` to initialize the appropriate executor based on `device_type` and `distributed_executor_backend` [lmdeploy/pytorch/engine/engine.py:152-164]().

### Tensor Parallelism (TP)
A model parallelism strategy where individual layers (tensors) are split across multiple GPUs. LMDeploy supports TP for both engines to handle large models [README.md:88-90](). TurboMind uses a specific `update_parallel_config` to handle `attn_tp_size` and `mlp_tp_size` [lmdeploy/turbomind/turbomind.py:83-104](). PyTorch engine manages TP via `DistConfig` [lmdeploy/pytorch/config.py:158-199]().

### Data Flow: Request to Token
The following diagram maps the logical flow of a request through the system's code entities.

**Request Processing Pipeline**
```mermaid
sequenceDiagram
    participant API as "api_server.py (lmdeploy/serve/openai)"
    participant AE as "AsyncEngine (lmdeploy/serve/core)"
    participant RM as "RequestManager (lmdeploy/pytorch/engine/request)"
    participant SCHED as "Scheduler (lmdeploy/pytorch/paging/scheduler)"
    participant EXE as "Executor (lmdeploy/pytorch/engine/executor/base)"

    API->>AE: generate(ChatCompletionRequest)
    AE->>RM: add_request(session_id, input_ids)
    RM->>SCHED: schedule()
    Note over SCHED: Allocates KV Cache Blocks
    SCHED->>EXE: execute(batch)
    EXE->>EXE: _tm_model.step() / model.forward()
    EXE-->>API: Yields tokens/logprobs
```
Sources: [lmdeploy/serve/openai/api_server.py:116-128](), [lmdeploy/pytorch/engine/engine.py:152-185](), [lmdeploy/pytorch/engine/request.py:33]()

---

## Quantization Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **W4A16** | 4-bit Weight, 16-bit Activation. Common for AWQ. | [docs/en/supported_models/supported_models.md:7-13]() |
| **KV INT8/INT4** | Quantizing the Key-Value cache to 8-bit or 4-bit to save memory. | [README.md:60](), [lmdeploy/messages.py:20-27]() |
| **AWQ** | Activation-aware Weight Quantization, a popular 4-bit quantization method. | [README.md:87](), [lmdeploy/pytorch/config.py:46-50]() |
| **SmoothQuant** | A technique to migrate quantization difficulty from activations to weights. | [lmdeploy/lite/apis/smooth_quant.py]() |
| **FP8** | 8-bit floating point quantization (e4m3fn or e5m2) for KV cache. | [lmdeploy/messages.py:25-26]() |
| **MXFP4** | Microscaling 4-bit floating point, supported in TurboMind for V100+ GPUs. | [README.md:38]() |

---

## Serving & Protocols

### OpenAI Protocol
LMDeploy implements an OpenAI-compatible API. Key data structures include:
*   `ChatCompletionRequest`: The standard input format supporting `messages`, `tools`, and `response_format` [lmdeploy/serve/openai/protocol.py:142-201]().
*   `UsageInfo`: Tracks prompt and completion token counts [lmdeploy/serve/openai/protocol.py:59-74]().

### Session
A sequence of related requests from a single user. LMDeploy uses `session_id` to manage KV cache persistence across multiple turns in a conversation [lmdeploy/serve/openai/api_server.py:116-128](). The `VariableInterface` in the API server handles session creation and mapping [lmdeploy/serve/openai/api_server.py:103-149]().

### Disaggregated Serving
A deployment mode where Prefill (computing KV cache for the prompt) and Decoding (generating new tokens) are separated into different instances or nodes. This uses specialized configurations like `EngineRole` (Prefill, Decoding, or Hybrid) [lmdeploy/pytorch/disagg/config.py:14]() and migration protocols to move cache blocks between engines [lmdeploy/pytorch/engine/engine.py:54-56](). Migration requests are handled via the `MigrationRequest` protocol [lmdeploy/messages.py:145]().

Sources: [lmdeploy/messages.py:11-12](), [lmdeploy/serve/openai/api_server.py:31-88](), [lmdeploy/pytorch/config.py:108-134](), [lmdeploy/pytorch/engine/engine.py:14-20]()