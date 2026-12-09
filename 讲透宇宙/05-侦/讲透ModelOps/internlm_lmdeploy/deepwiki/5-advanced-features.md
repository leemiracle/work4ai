<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 5 Advanced Features · fetched 2026-11-28 -->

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
- [lmdeploy/serve/processors/multimodal.py](lmdeploy/serve/processors/multimodal.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [lmdeploy/vl/engine.py](lmdeploy/vl/engine.py)
- [lmdeploy/vl/model/base.py](lmdeploy/vl/model/base.py)
- [tests/test_lmdeploy/test_content_merge.py](tests/test_lmdeploy/test_content_merge.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This document covers LMDeploy's advanced capabilities that extend beyond basic single-device inference. For basic model loading and inference, see [Overview](#1). For serving and API details, see [Serving and APIs](#4).

The advanced features documented here include:
- **Vision-Language Model Support** ([Vision-Language Model Support](#5.1)): Processing multimodal inputs with image encoders and specialized preprocessors.
- **Distributed Execution and Parallelism** ([Distributed Execution and Parallelism](#5.2)): Scaling inference across multiple devices and nodes using Ray or multi-processing backends.

---

## Vision-Language Model Processing Architecture

LMDeploy supports vision-language models (VLMs) through a modular pipeline that separates vision processing from language model inference. The system uses the `ImageEncoder` class to orchestrate vision model operations and integrate them with both TurboMind and PyTorch engines.

### ImageEncoder Orchestration

The `ImageEncoder` class ([lmdeploy/vl/engine.py:73-83]()) serves as the entry point for VLM processing. It loads the appropriate vision model based on the model architecture via `load_vl_model` ([lmdeploy/vl/engine.py:84-87]()) and coordinates preprocessing and feature extraction. It also handles feature data type management by resolving `mm_feature_dtype` from the HuggingFace configuration and backend settings ([lmdeploy/vl/engine.py:44-60]()).

**ImageEncoder Workflow**

```mermaid
graph TB
    subgraph "ImageEncoder_Lifecycle"
        Init["ImageEncoder.__init__()<br/>lmdeploy/vl/engine.py:76"]
        LoadVL["load_vl_model()<br/>lmdeploy/vl/model/builder.py:12"]
        VisionModel["VisionModel_instance<br/>lmdeploy/vl/model/base.py:24"]
    end
    
    subgraph "Processing_Pipeline"
        Preprocess["preprocess()<br/>lmdeploy/vl/engine.py:109"]
        AsyncInfer["async_infer()<br/>lmdeploy/vl/engine.py:124"]
        WrapPT["wrap_for_pytorch()<br/>lmdeploy/vl/engine.py:137"]
        WrapTM["wrap_for_turbomind()<br/>lmdeploy/vl/engine.py:180"]
    end
    
    subgraph "Backend_Integration"
        PTEngine["PytorchEngineConfig<br/>lmdeploy/messages.py:10"]
        TMEngine["TurbomindEngineConfig<br/>lmdeploy/messages.py:10"]
    end
    
    Init --> LoadVL
    LoadVL --> VisionModel
    VisionModel --> Preprocess
    Preprocess --> AsyncInfer
    AsyncInfer --> WrapPT
    AsyncInfer --> WrapTM
    WrapPT --> PTEngine
    WrapTM --> TMEngine
```

Sources: [lmdeploy/vl/engine.py:15-188](), [lmdeploy/messages.py:10](), [lmdeploy/vl/model/base.py:24-71]()

### Multimodal Preprocessing

The `MultimodalProcessor` ([lmdeploy/serve/processors/multimodal.py:20]()) handles the normalization of message content. It includes logic to merge multiple text blocks using newline separators to match industry standards ([lmdeploy/serve/processors/multimodal.py:43-91]()) and provides parsing for various media types including images, videos, audios, and time-series data ([lmdeploy/serve/processors/multimodal.py:94-159]()).

**Supported Modalities**
- **Images**: Handled via `ImageMediaIO` and `PIL.Image` ([lmdeploy/serve/processors/multimodal.py:137-146]()).
- **Videos**: Handled via `VideoMediaIO` with frame sampling and metadata extraction ([lmdeploy/serve/processors/multimodal.py:147-151]()).
- **Audios**: Handled via `AudioMediaIO` ([lmdeploy/serve/processors/multimodal.py:152-154]()).
- **Time Series**: Handled via `TimeSeriesMediaIO` ([lmdeploy/serve/processors/multimodal.py:155-157]()).

Sources: [lmdeploy/serve/processors/multimodal.py:20-161](), [lmdeploy/vl/constants.py:13-45]()

### VisionModel Implementations

The `VisionModel` abstract base class ([lmdeploy/vl/model/base.py:24]()) defines the interface for visual feature extraction. It provides utilities for casting floating MM feature tensors to the target model dtype ([lmdeploy/vl/model/base.py:78-92]()) and collecting multimodal items from messages ([lmdeploy/vl/model/base.py:133-151]()).

For details, see [Vision-Language Model Support](#5.1).

---

## Distributed Execution Architecture

LMDeploy's distributed execution system enables inference across multiple devices and nodes using different executor implementations.

### Executor Selection and Factory

The `build_executor()` factory ([lmdeploy/pytorch/engine/executor/__init__.py:55-67]()) automatically selects the appropriate executor backend. The selection logic is handled by `get_distributed_executor_backend` ([lmdeploy/pytorch/engine/executor/__init__.py:11-54]()), which checks environment variables like `LMDEPLOY_EXECUTOR_BACKEND` ([lmdeploy/pytorch/envs.py:111]()) and hardware capabilities.

**Executor System Map**

```mermaid
graph TD
    subgraph "Executor_Factory"
        BuildExec["build_executor()<br/>lmdeploy/pytorch/engine/executor/__init__.py:55"]
        GetBackend["get_distributed_executor_backend()<br/>lmdeploy/pytorch/engine/executor/__init__.py:11"]
    end
    
    subgraph "Execution_Entities"
        UniExec["UniExecutor<br/>lmdeploy/pytorch/engine/executor/uni_executor.py:16"]
        RayExec["RayExecutor<br/>lmdeploy/pytorch/engine/executor/ray_executor.py:196"]
        MPExec["MPExecutor<br/>lmdeploy/pytorch/engine/executor/mp_executor.py:207"]
    end
    
    subgraph "Worker_Layer"
        RayWorker["RayWorkerWrapper<br/>lmdeploy/pytorch/engine/executor/ray_executor.py:118"]
        ModelAgent["ModelAgent<br/>lmdeploy/pytorch/engine/model_agent.py"]
    end
    
    BuildExec --> GetBackend
    GetBackend -->|"world_size == 1"| UniExec
    GetBackend -->|"dp > 1 or ray_support"| RayExec
    GetBackend -->|"fallback"| MPExec
    
    RayExec --> RayWorker
    UniExec --> ModelAgent
    RayWorker --> ModelAgent
```

Sources: [lmdeploy/pytorch/engine/executor/__init__.py:11-147](), [lmdeploy/pytorch/engine/executor/uni_executor.py:16-54](), [lmdeploy/pytorch/engine/executor/ray_executor.py:118-203]()

### Executor Implementations

1.  **UniExecutor**: Used for single-node, single-device execution ([lmdeploy/pytorch/engine/executor/uni_executor.py:16-17]()). It directly builds a `ModelAgent` to manage the model and cache ([lmdeploy/pytorch/engine/executor/uni_executor.py:44-54]()).
2.  **RayExecutor**: The primary distributed executor. It uses Ray to manage a pool of `RayWorkerWrapper` actors ([lmdeploy/pytorch/engine/executor/ray_executor.py:118-194]()). It supports tensor parallelism (TP) and data parallelism (DP) by coordinating workers across a Ray `PlacementGroup` ([lmdeploy/pytorch/engine/executor/ray_executor.py:10-11]()).
3.  **MPExecutor**: A multi-processing based executor ([lmdeploy/pytorch/engine/executor/mp_executor.py:207-208]()) that uses shared memory (`SharedBuffer`) ([lmdeploy/pytorch/engine/executor/mp_executor.py:95-114]()) and `Notifier` for synchronization.

### P2P Disaggregation and KV Cache Migration

LMDeploy implements an advanced disaggregated serving architecture where prefill and decode phases can be separated. This is supported by the P2P Disaggregation API in the `ExecutorBase` ([lmdeploy/pytorch/engine/executor/base.py:149-163]()).

Key methods include:
- `p2p_initialize`: Initializes the RDMA/P2P link for KV transfer ([lmdeploy/pytorch/engine/executor/base.py:151-153]()).
- `p2p_connect`: Connects to a remote engine instance via `DistServeKVTransferEndpointInfo` ([lmdeploy/pytorch/engine/executor/base.py:155-157]()).
- `migrate`: Executes the actual migration of KV cache blocks using a `MigrationExecutionBatch` ([lmdeploy/pytorch/engine/executor/base.py:159-161]()).

Both `UniExecutor` ([lmdeploy/pytorch/engine/executor/uni_executor.py:126-143]()) and `WorkerWrapperBase` ([lmdeploy/pytorch/engine/executor/base_worker.py:188-198]()) implement these interfaces by delegating to the underlying `ModelAgent` and its `CacheEngine`.

### Memory and Environment Configuration

The system provides extensive environment variable control via `lmdeploy/pytorch/envs.py` ([lmdeploy/pytorch/envs.py:95-180]()). This includes settings for:
- **Distributed Serving**: `LMDEPLOY_DIST_MASTER_ADDR` and `LMDEPLOY_DIST_MASTER_PORT` ([lmdeploy/pytorch/envs.py:132-133]()).
- **Profiling**: `LMDEPLOY_RAY_NSYS_ENABLE` and `LMDEPLOY_PROFILE_CUDA` ([lmdeploy/pytorch/envs.py:100-115]()).
- **DeepEP Optimizations**: `DEEPEP_BUFFER_NUM_SMS` and `DEEPEP_MAX_TOKENS_PER_RANK` ([lmdeploy/pytorch/envs.py:151-156]()).
- **Multimodal Optimization**: `LMDEPLOY_MULTIMODAL_SESSION_TRIM_COUNT` for memory management ([lmdeploy/pytorch/envs.py:166]()).

For details, see [Distributed Execution and Parallelism](#5.2).

Sources: [lmdeploy/pytorch/engine/executor/base.py:29-163](), [lmdeploy/pytorch/engine/executor/base_worker.py:20-198](), [lmdeploy/pytorch/envs.py:1-185]()

---

