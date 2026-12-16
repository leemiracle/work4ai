<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/engine/executor/__init__.py](lmdeploy/pytorch/engine/executor/__init__.py)
- [lmdeploy/pytorch/engine/executor/base.py](lmdeploy/pytorch/engine/executor/base.py)
- [lmdeploy/pytorch/engine/executor/base_worker.py](lmdeploy/pytorch/engine/executor/base_worker.py)
- [lmdeploy/pytorch/engine/executor/mp_executor.py](lmdeploy/pytorch/engine/executor/mp_executor.py)
- [lmdeploy/pytorch/engine/executor/ray_executor.py](lmdeploy/pytorch/engine/executor/ray_executor.py)
- [lmdeploy/pytorch/engine/executor/uni_executor.py](lmdeploy/pytorch/engine/executor/uni_executor.py)
- [lmdeploy/pytorch/envs.py](lmdeploy/pytorch/envs.py)
- [lmdeploy/vl/engine.py](lmdeploy/vl/engine.py)
- [lmdeploy/vl/model/base.py](lmdeploy/vl/model/base.py)
- [lmdeploy/vl/model/cogvlm.py](lmdeploy/vl/model/cogvlm.py)
- [lmdeploy/vl/model/deepseek.py](lmdeploy/vl/model/deepseek.py)
- [lmdeploy/vl/model/deepseek_vl2.py](lmdeploy/vl/model/deepseek_vl2.py)
- [lmdeploy/vl/model/gemma3_vl.py](lmdeploy/vl/model/gemma3_vl.py)
- [lmdeploy/vl/model/glm4_v.py](lmdeploy/vl/model/glm4_v.py)
- [lmdeploy/vl/model/internvl.py](lmdeploy/vl/model/internvl.py)
- [lmdeploy/vl/model/llama4.py](lmdeploy/vl/model/llama4.py)
- [lmdeploy/vl/model/llava.py](lmdeploy/vl/model/llava.py)
- [lmdeploy/vl/model/llava_hf.py](lmdeploy/vl/model/llava_hf.py)
- [lmdeploy/vl/model/llava_next.py](lmdeploy/vl/model/llava_next.py)
- [lmdeploy/vl/model/minicpmv.py](lmdeploy/vl/model/minicpmv.py)
- [lmdeploy/vl/model/molmo.py](lmdeploy/vl/model/molmo.py)
- [lmdeploy/vl/model/qwen2.py](lmdeploy/vl/model/qwen2.py)
- [tests/pytorch/engine/test_executor_base.py](tests/pytorch/engine/test_executor_base.py)

</details>



This document covers LMDeploy's advanced capabilities that extend beyond basic single-device inference. For basic model loading and inference, see [Overview](#1). For serving and API details, see [Serving and APIs](#4).

The advanced features documented here include:
- **Vision-Language Model Support** ([Vision-Language Model Support](#5.1)): Processing multimodal inputs with image encoders and specialized preprocessors.
- **Distributed Execution and Parallelism** ([Distributed Execution and Parallelism](#5.2)): Scaling inference across multiple devices and nodes using Ray or multi-processing backends.
- **Speculative Decoding and Disaggregated Serving** ([Speculative Decoding and Disaggregated Serving](#5.3)): Techniques for latency reduction and KV cache migration between decode engines and prefill engines.

---

## 5.1 Vision-Language Model Support

LMDeploy supports vision-language models (VLMs) via a modular pipeline that cleanly separates vision feature extraction from language model inference. This enables flexible multimodal processing across different backend engines like TurboMind and PyTorch.

### ImageEncoder Orchestration

The central orchestration class, `ImageEncoder` ([lmdeploy/vl/engine.py:73-135]()), handles loading the vision model, coordinating preprocessing, asynchronous inference of vision features, and integration with downstream engines.

The class performs:
- Loading the correct vision-language model via `load_vl_model`.
- Resolving precision/dtype for multimodal features based on HuggingFace config and backend overrides.
- Running preprocessing asynchronously on message batches, supporting both legacy and new preprocess APIs.
- Providing wrappers to prepare inputs for both PyTorch and TurboMind engines.

### VisionModel Interface and Implementations

The abstract base `VisionModel` ([lmdeploy/vl/model/base.py:24-105]()) defines the interface for vision feature extractors including multimodal data collection, dtype casting, and preprocessing template methods. Supported vision-language architectures include (each linked to detailed child page content):

- **InternVL**: Dynamic multi-patch preprocessing for variable aspect ratios and resolutions ([lmdeploy/vl/model/internvl.py:38-70]()).
- **Qwen2-VL**: Image processor integration using HuggingFace's AutoProcessor with image token management ([lmdeploy/vl/model/qwen2.py:6-32]()).
- **MiniCPM-V**: Sliced patch-based processing supporting version 2.5 and 2.6, integrating with transformer backbones ([lmdeploy/vl/model/minicpmv.py:17-131]()).
- **DeepSeek-VL**: Specialized vision tower and aligner architectures with external dependency on deepseek_vl ([lmdeploy/vl/model/deepseek.py:25-103]()).

The vision preprocessing outputs enriched message batches embedding pixel tensors or other modality-specific features which are converted into model input formats for downstream engines.

For full details, see [Vision-Language Model Support](#5.1).

**ImageEncoder and VisionModel Pipeline**

```mermaid
graph TB
    subgraph "ImageEncoder_Lifecycle"
        Init["ImageEncoder.__init__()<br>lmdeploy/vl/engine.py:73-99"]
        LoadVL["load_vl_model()<br>lmdeploy/vl/model/builder.py"]
        VisionModelInstance["VisionModel instance<br>lmdeploy/vl/model/base.py:24-105"]
    end

    subgraph "Processing"
        Preprocess["preprocess() async<br>lmdeploy/vl/engine.py:109-122"]
        AsyncInfer["async_infer() async<br>lmdeploy/vl/engine.py:124-135"]
        WrapPT["wrap_for_pytorch()<br>lmdeploy/vl/engine.py:137-177"]
        WrapTM["wrap_for_turbomind()<br>lmdeploy/vl/engine.py:178-"]
    end

    subgraph "Backends"
        PytorchEngine["PytorchEngineConfig<br>lmdeploy/messages.py"]
        TurbomindEngine["TurbomindEngineConfig<br>lmdeploy/messages.py"]
    end

    Init --> LoadVL
    LoadVL --> VisionModelInstance
    VisionModelInstance --> Preprocess
    Preprocess --> AsyncInfer
    AsyncInfer --> WrapPT
    AsyncInfer --> WrapTM
    WrapPT --> PytorchEngine
    WrapTM --> TurbomindEngine
```

Sources: [lmdeploy/vl/engine.py:73-135](), [lmdeploy/vl/model/base.py:24-105](), [lmdeploy/vl/model/internvl.py:38-70](), [lmdeploy/vl/model/qwen2.py:6-32](), [lmdeploy/vl/model/minicpmv.py:17-131](), [lmdeploy/vl/model/deepseek.py:25-103]()

---

## 5.2 Distributed Execution and Parallelism

LMDeploy supports scalable distributed inference through an executor abstraction layer that accommodates single-device, multi-device, and multi-node setups, leveraging frameworks like Ray for cluster resource management.

### Executor Architecture and Backend Selection

The factory function `build_executor` ([lmdeploy/pytorch/engine/executor/__init__.py:55-67]()) selects and instantiates the executor appropriate to the environment and configuration. Executors include:

- `UniExecutor`: For single-device, single-node deployments using a direct `ModelAgent` ([lmdeploy/pytorch/engine/executor/uni_executor.py:16-139]()).
- `RayExecutor`: A distributed executor utilizing Ray actors (`RayWorkerWrapper`) with support for data, tensor, and expert parallelism implemented via placement groups ([lmdeploy/pytorch/engine/executor/ray_executor.py:135-190]()).
- `MPExecutor`: A fallback multi-processing executor using shared memory and IPC ([lmdeploy/pytorch/engine/executor/mp_executor.py]()).

### RayExecutor and Worker Model

The `RayExecutor` manages workers (`RayWorkerWrapper`) which encapsulate a model agent and handle device affinity, backend initialization, and distributed process group setup. It supports:

- GPU device visibility setup compatible with Ray (handling physical vs. local IDs).
- Remote logging and profiling integration.
- Distributed communications with NCCL, CUDA IPC, and other mechanisms.

### Disaggregated Serving and KV Cache Migration

LMDeploy supports a disaggregated serving mode, separating prefill and decode stages to optimize throughput and latency. The `ExecutorBase` interface ([lmdeploy/pytorch/engine/executor/base.py:174-177]()) defines P2P disaggregation methods for RDMA-based KV cache migration:

- `p2p_initialize`: Setup communication infrastructure.
- `p2p_connect`: Establish connections between segmented engines.
- `migrate`: Execute migration of KV cache blocks using `MigrationExecutionBatch` messages.

Both `UniExecutor` and remote workers implement these APIs by delegating to their cache engines or model agents ([lmdeploy/pytorch/engine/executor/uni_executor.py:142-156](), [lmdeploy/pytorch/engine/executor/base_worker.py:140-181]()).

### Environment Configuration and Memory Management

Key environment variables controlling distributed execution are parsed in `lmdeploy.pytorch.envs` ([lmdeploy/pytorch/envs.py:110-220]()), including:

- `LMDEPLOY_DIST_MASTER_ADDR` and `LMDEPLOY_DIST_MASTER_PORT` for master node discovery.
- CUDA allocator configuration and limitations for worker isolation.
- Ray profiling and timeline output toggles.
- Tensor parallelism and expert parallelism (MoE) environment tuning.

Executors gather memory information and configure cache block sizes based on available GPU memory and model requirements ([lmdeploy/pytorch/engine/executor/base.py:124-179]()).

**Executor System Map**

```mermaid
graph TD
    subgraph "Executor Factory"
        BuildExecutor["build_executor() dispatcher<br>lmdeploy/pytorch/engine/executor/__init__.py:55"]
        GetBackend["get_distributed_executor_backend()<br>lmdeploy/pytorch/engine/executor/__init__.py:11"]
    end

    subgraph "Executors"
        UniExecutor["UniExecutor (single device)<br>lmdeploy/pytorch/engine/executor/uni_executor.py:16"]
        RayExecutor["RayExecutor (distributed)<br>lmdeploy/pytorch/engine/executor/ray_executor.py:135"]
        MPExecutor["MPExecutor (multiprocess fallback)"]
    end

    subgraph "Workers"
        RayWorker["RayWorkerWrapper actor<br>lmdeploy/pytorch/engine/executor/ray_executor.py:135"]
        ModelAgent["ModelAgent<br>lmdeploy/pytorch/engine/model_agent.py"]
    end

    BuildExecutor --> GetBackend
    GetBackend -->|World Size = 1| UniExecutor
    GetBackend -->|DP > 1 or Ray support| RayExecutor
    GetBackend -->|Fallback| MPExecutor

    RayExecutor --> RayWorker
    RayWorker --> ModelAgent
    UniExecutor --> ModelAgent
```

Sources: [lmdeploy/pytorch/engine/executor/__init__.py:11-67](), [lmdeploy/pytorch/engine/executor/uni_executor.py:16-139](), [lmdeploy/pytorch/engine/executor/ray_executor.py:135-190](), [lmdeploy/pytorch/envs.py:110-220](), [lmdeploy/pytorch/engine/executor/base.py:174-177](), [lmdeploy/pytorch/engine/executor/base_worker.py:140-181]()

---

## 5.3 Speculative Decoding and Disaggregated Serving

LMDeploy includes cutting-edge latency optimization via speculative decoding techniques and KV cache migration between specialized decoding engines.

### Speculative Decoding

Speculative decoding methods leverage multiple transformer propose-and-verify steps to accelerate token generation. Key strategies and implementations integrate:

- MTP (Multi-Token Proposer)
- Eagle3 proposers
- ar_spec strategies
- Guided speculative decoding helpers

They dynamically balance model tradeoffs to reduce latency while maintaining output quality.

### Disaggregated Serving and KV Cache Migration

P2P disaggregation enables distinct prefill and decoding engines to communicate KV cache segments remotely, a feature valuable for large-scale deployments.

Components include:
- Maintaining transfer endpoints (`DistServeKVTransferEndpointInfo`).
- Executing state migrations via `MigrationExecutionBatch`.
- APIs in executor and cache engine layers to orchestrate migration lifecycle.

This layered approach allows LMDeploy to flexibly scale inference parallelism and exploit heterogeneous clusters effectively.

For comprehensive details, please refer to the child page [Speculative Decoding and Disaggregated Serving](#5.3).

Sources: [lmdeploy/pytorch/engine/executor/base.py:172-178](), [lmdeploy/pytorch/engine/executor/uni_executor.py:141-156]()

---

# Summary

LMDeploy's advanced features encompass:

- A robust multimodal pipeline for vision-language interaction via `ImageEncoder` and modular `VisionModel` implementations.
- Flexible executors supporting single-device, Ray-based distributed, and multiprocessing setups for scalable inference.
- State-of-the-art speculative decoding and disaggregated serving techniques for optimized latency and throughput.
- Extensive environment configuration and memory management integrating CUDA, Ray, and communication frameworks.

Together, these capabilities empower LMDeploy to deploy cutting-edge LLMs in demanding, production-grade settings.

For more details, please see the respective child pages:  
- [Vision-Language Model Support](#5.1)  
- [Distributed Execution and Parallelism](#5.2)  
- [Speculative Decoding and Disaggregated Serving](#5.3)

---

