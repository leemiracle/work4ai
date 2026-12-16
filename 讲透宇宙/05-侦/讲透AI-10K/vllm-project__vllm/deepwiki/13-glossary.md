<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/automatic_prefix_caching.md](docs/features/automatic_prefix_caching.md)
- [docs/models/supported_models.md](docs/models/supported_models.md)
- [docs/serving/data_parallel_deployment.md](docs/serving/data_parallel_deployment.md)
- [tests/config/base_model_arch_groundtruth.json](tests/config/base_model_arch_groundtruth.json)
- [tests/config/test_model_arch_config.py](tests/config/test_model_arch_config.py)
- [tests/engine/test_arg_utils.py](tests/engine/test_arg_utils.py)
- [tests/models/multimodal/generation/test_common.py](tests/models/multimodal/generation/test_common.py)
- [tests/models/multimodal/generation/vlm_utils/model_utils.py](tests/models/multimodal/generation/vlm_utils/model_utils.py)
- [tests/models/multimodal/pooling/test_embedding_gemma2.py](tests/models/multimodal/pooling/test_embedding_gemma2.py)
- [tests/models/registry.py](tests/models/registry.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/v1/core/prefix_cache/test_mamba_eagle_resume_checkpoint.py](tests/v1/core/prefix_cache/test_mamba_eagle_resume_checkpoint.py)
- [tests/v1/core/prefix_cache/test_partial_prefix_cache_hits.py](tests/v1/core/prefix_cache/test_partial_prefix_cache_hits.py)
- [tests/v1/core/test_async_scheduler.py](tests/v1/core/test_async_scheduler.py)
- [tests/v1/core/test_contiguous_kv_packing.py](tests/v1/core/test_contiguous_kv_packing.py)
- [tests/v1/core/test_deferred_block_free.py](tests/v1/core/test_deferred_block_free.py)
- [tests/v1/core/test_kv_cache_utils.py](tests/v1/core/test_kv_cache_utils.py)
- [tests/v1/core/test_mamba_align_chunk_split.py](tests/v1/core/test_mamba_align_chunk_split.py)
- [tests/v1/core/test_prefix_caching.py](tests/v1/core/test_prefix_caching.py)
- [tests/v1/core/test_scheduler.py](tests/v1/core/test_scheduler.py)
- [tests/v1/core/test_single_type_kv_cache_manager.py](tests/v1/core/test_single_type_kv_cache_manager.py)
- [tests/v1/core/utils.py](tests/v1/core/utils.py)
- [tests/v1/cudagraph/test_cudagraph_manager.py](tests/v1/cudagraph/test_cudagraph_manager.py)
- [tests/v1/e2e/general/test_pooling_chunked_prefill.py](tests/v1/e2e/general/test_pooling_chunked_prefill.py)
- [tests/v1/spec_decode/test_dflash_prepare_inputs.py](tests/v1/spec_decode/test_dflash_prepare_inputs.py)
- [tests/v1/spec_decode/test_dflash_profile.py](tests/v1/spec_decode/test_dflash_profile.py)
- [tests/v1/worker/test_gpu_model_runner_v2.py](tests/v1/worker/test_gpu_model_runner_v2.py)
- [tests/v1/worker/test_gpu_model_runner_v2_cudagraph_profiling.py](tests/v1/worker/test_gpu_model_runner_v2_cudagraph_profiling.py)
- [tests/v1/worker/test_gpu_model_runner_v2_eplb.py](tests/v1/worker/test_gpu_model_runner_v2_eplb.py)
- [tests/v1/worker/test_gpu_target_dependent_ar_speculator.py](tests/v1/worker/test_gpu_target_dependent_ar_speculator.py)
- [vllm/config/attention.py](vllm/config/attention.py)
- [vllm/config/model.py](vllm/config/model.py)
- [vllm/config/model_arch.py](vllm/config/model_arch.py)
- [vllm/config/scheduler.py](vllm/config/scheduler.py)
- [vllm/config/speculative.py](vllm/config/speculative.py)
- [vllm/config/vllm.py](vllm/config/vllm.py)
- [vllm/engine/arg_utils.py](vllm/engine/arg_utils.py)
- [vllm/model_executor/models/config.py](vllm/model_executor/models/config.py)
- [vllm/model_executor/models/registry.py](vllm/model_executor/models/registry.py)
- [vllm/models/inkling/common/mm_preprocess.py](vllm/models/inkling/common/mm_preprocess.py)
- [vllm/models/kimi_k3/common/dsa_cache.py](vllm/models/kimi_k3/common/dsa_cache.py)
- [vllm/transformers_utils/config.py](vllm/transformers_utils/config.py)
- [vllm/transformers_utils/configs/__init__.py](vllm/transformers_utils/configs/__init__.py)
- [vllm/transformers_utils/model_arch_config_convertor.py](vllm/transformers_utils/model_arch_config_convertor.py)
- [vllm/transformers_utils/processors/__init__.py](vllm/transformers_utils/processors/__init__.py)
- [vllm/v1/core/block_pool.py](vllm/v1/core/block_pool.py)
- [vllm/v1/core/kv_cache_coordinator.py](vllm/v1/core/kv_cache_coordinator.py)
- [vllm/v1/core/kv_cache_manager.py](vllm/v1/core/kv_cache_manager.py)
- [vllm/v1/core/kv_cache_utils.py](vllm/v1/core/kv_cache_utils.py)
- [vllm/v1/core/sched/scheduler.py](vllm/v1/core/sched/scheduler.py)
- [vllm/v1/core/single_type_kv_cache_manager.py](vllm/v1/core/single_type_kv_cache_manager.py)
- [vllm/v1/hisparse/layout.py](vllm/v1/hisparse/layout.py)
- [vllm/v1/kv_cache_interface.py](vllm/v1/kv_cache_interface.py)
- [vllm/v1/worker/gpu/cp_utils.py](vllm/v1/worker/gpu/cp_utils.py)
- [vllm/v1/worker/gpu/cudagraph_utils.py](vllm/v1/worker/gpu/cudagraph_utils.py)
- [vllm/v1/worker/gpu/dp_utils.py](vllm/v1/worker/gpu/dp_utils.py)
- [vllm/v1/worker/gpu/eplb_utils.py](vllm/v1/worker/gpu/eplb_utils.py)
- [vllm/v1/worker/gpu/model_runner.py](vllm/v1/worker/gpu/model_runner.py)
- [vllm/v1/worker/gpu/spec_decode/autoregressive/__init__.py](vllm/v1/worker/gpu/spec_decode/autoregressive/__init__.py)
- [vllm/v1/worker/gpu/spec_decode/autoregressive/cudagraph_utils.py](vllm/v1/worker/gpu/spec_decode/autoregressive/cudagraph_utils.py)
- [vllm/v1/worker/gpu/spec_decode/autoregressive/speculator.py](vllm/v1/worker/gpu/spec_decode/autoregressive/speculator.py)
- [vllm/v1/worker/gpu/spec_decode/dflash/cudagraph.py](vllm/v1/worker/gpu/spec_decode/dflash/cudagraph.py)
- [vllm/v1/worker/gpu/spec_decode/dflash/speculator.py](vllm/v1/worker/gpu/spec_decode/dflash/speculator.py)
- [vllm/v1/worker/gpu/spec_decode/extract_hidden_states.py](vllm/v1/worker/gpu/spec_decode/extract_hidden_states.py)
- [vllm/v1/worker/gpu/spec_decode/multi_module_mtp/speculator.py](vllm/v1/worker/gpu/spec_decode/multi_module_mtp/speculator.py)
- [vllm/v1/worker/gpu/spec_decode/speculator.py](vllm/v1/worker/gpu/spec_decode/speculator.py)
- [vllm/v1/worker/gpu/spec_decode/standalone_ar/speculator.py](vllm/v1/worker/gpu/spec_decode/standalone_ar/speculator.py)
- [vllm/v1/worker/gpu/spec_decode/target_dependent_ar/speculator.py](vllm/v1/worker/gpu/spec_decode/target_dependent_ar/speculator.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for onboarding engineers working on vLLM. It bridges high-level architectural concepts with concrete code entities, files, and classes across the repository.

---

## A

### Attention Backend
The specific implementation of the attention mechanism (e.g., FlashAttention, FlashInfer, Triton, or custom ROCm AITER/MLA kernels). vLLM selects an attention backend based on hardware platform, model architecture, and optimization configuration.

- **Implementation**: Managed via `AttentionBackend` and metadata builders such as common attention utilities [vllm/v1/worker/gpu/model_runner.py:115-121]().
- **Registry**: Backends are selected through the `AttentionBackendEnum` mapping [vllm/config/model.py:61-61]().
- **Integration**: Dispatches underlying hardware-accelerated attention operations during model execution.

Sources: [vllm/config/model.py:61-61](), [vllm/v1/worker/gpu/model_runner.py:115-121]()

---

## B

### BlockPool
The physical memory manager responsible for allocating, recycling, and tracking fixed-size Key-Value (KV) cache blocks across devices (GPU, CPU offload tiers, or disk).

- **Implementation**: Backed by `KVCacheManager` and core scheduler integrations [vllm/v1/core/sched/scheduler.py:40-40]().
- **Block Representation**: Individual memory segments are tracked via cache block structures and hash indices [vllm/v1/core/sched/scheduler.py:42-42]().

Sources: [vllm/v1/core/sched/scheduler.py:40-42]()

---

## C

### CompilationConfig
Configuration structure governing PyTorch's `torch.compile` (Dynamo + Inductor) pipeline, operator fusion passes, and CUDA graph capture scopes.

- **Definition**: Defined in `CompilationConfig` [vllm/config/vllm.py:33-33]().
- **Optimization Levels**: Controlled via `OptimizationLevel` (ranging from `O0` for no compilation/instant startup to `O2`/`O3` for full piecewise and complete CUDA graph capture) [vllm/config/vllm.py:160-172]().

Sources: [vllm/config/vllm.py:33-33](), [vllm/config/vllm.py:160-172]()

### CUDA Graph
An optimization technique that records sequences of CUDA kernel launches on the host and replays them with minimal CPU overhead during token decoding.

- **Modes**: Governed by `CUDAGraphMode` supporting execution semantics [vllm/config/vllm.py:35-35]().
- **Manager**: Coordinated via compilation and execution utilities handling batch descriptors and memory pools [vllm/v1/worker/gpu/model_runner.py:125-130]().

Sources: [vllm/config/vllm.py:35-35](), [vllm/v1/worker/gpu/model_runner.py:125-130]()

---

## D

### DSpark
A speculative decoding method specifically designed for Qwen3-Omni models. It utilizes a standalone draft checkpoint with a particular architecture (`Qwen3OmniDSparkModel`) and requires `num_speculative_tokens` to match the `block_size` trained into the draft model.

- **Validation**: `_validate_qwen3_omni_dspark` ensures the target model is a Qwen3-Omni variant and the draft model adheres to the DSpark contract [tests/test_config.py:52-52]().
- **Configuration**: `SpeculativeConfig` defines `DSparkModelTypes` and `SpeculativeMethod` to enable this feature [vllm/config/speculative.py:119-120]().

Sources: [tests/test_config.py:52-52](), [vllm/config/speculative.py:119-120]()

---

## E

### EngineCore
The core asynchronous execution orchestrator in vLLM's V1 engine architecture. It manages request queues, scheduling rounds, block allocation, and coordinates model runners.

- **Scheduler Integration**: Works tightly with `Scheduler` to admit, schedule, and preempt requests [vllm/v1/core/sched/scheduler.py:86-100]().
- **Request Lifecycle**: Processes request state transitions from waiting to running and finished [tests/v1/core/test_scheduler.py:62-62]().

Sources: [vllm/v1/core/sched/scheduler.py:86-100](), [tests/v1/core/test_scheduler.py:62-62]()

### EPLB (Expert Placement Load Balancing)
A specialized load-balancing subsystem for Mixture-of-Experts (MoE) models that redistributes experts across data-parallel ranks to prevent computational hot-spotting.

- **Controller**: Managed via `EPLBController` and state structures within worker execution loops [vllm/v1/worker/gpu/model_runner.py:136-136]().

Sources: [vllm/v1/worker/gpu/model_runner.py:136-136]()

---

## F

### FusedMoE
An optimized implementation of Mixture-of-Experts layers that fuses the router dispatch logic and expert GEMM operations into high-performance custom kernels.

- **Integration**: Invoked via model definition layers and configuration options [vllm/engine/arg_utils.py:87-87]().

Sources: [vllm/engine/arg_utils.py:87-87]()

---

## K

### KV Cache Manager
The subsystem coordinating KV cache layout, allocation strategies, prefix caching hashing, and block tables.

- **Manager**: Implemented through `KVCacheManager` [vllm/v1/core/sched/scheduler.py:40-40]().
- **Utilities**: Employs block hash indexing and block state management [vllm/v1/core/sched/scheduler.py:40-42]().

Sources: [vllm/v1/core/sched/scheduler.py:40-42]()

---

## M

### MLA (Multi-Latent Attention)
An attention architecture used in models like DeepSeek-V3/V4 that compresses Key-Value representations into lower-dimensional latent vectors to drastically reduce memory footprint and bandwidth during prefill and decode.

- **Metadata & Backends**: Supported by specialized attention metadata builders and flashinfer/sparse MLA backends [vllm/v1/worker/gpu/model_runner.py:115-121]().

Sources: [vllm/v1/worker/gpu/model_runner.py:115-121]()

### ModelConfig
The core configuration container specifying model weights, tokenizer settings, runner types, and architecture flags.

- **Definition**: Encapsulated by `ModelConfig` [vllm/config/model.py:158-160]().
- **Model Registry**: `_TEXT_GENERATION_MODELS` maps Hugging Face model architecture names to their vLLM implementations [vllm/model_executor/models/registry.py:73-75]().
- **Transformers Backend**: Allows using models implemented in Hugging Face Transformers directly, configurable via `model_impl="transformers"` [docs/models/supported_models.md:43-46]().

Sources: [vllm/config/model.py:158-160](), [vllm/model_executor/models/registry.py:73-75](), [docs/models/supported_models.md:43-46]()

---

## O

### OptimizationLevel
An enumeration defining different levels of optimization applied to the vLLM engine, primarily affecting compilation and CUDA graph usage.

- **Levels**:
    - `O0`: No optimization, immediate startup [vllm/config/vllm.py:163-165]().
    - `O1`: Quick optimizations, Dynamo+Inductor compilation, piecewise CUDA graphs [vllm/config/vllm.py:166-168]().
    - `O2`: Full optimizations, includes `O1` plus full and piecewise CUDA graphs [vllm/config/vllm.py:169-170]().
    - `O3`: Currently same as `O2` [vllm/config/vllm.py:171-172]().
- **Definition**: `OptimizationLevel` [vllm/config/vllm.py:160-161]().

Sources: [vllm/config/vllm.py:160-172]()

---

## P

### PerformanceMode
A literal type defining high-level performance profiles for the vLLM engine.

- **Modes**:
    - `"balanced"`: A general-purpose mode.
    - `"interactivity"`: Prioritizes low latency for interactive use cases.
    - `"throughput"`: Optimizes for maximum token generation rate.
- **Definition**: `PerformanceMode` [vllm/config/vllm.py:175-175]().

Sources: [vllm/config/vllm.py:175-175]()

---

## S

### Scheduler
The core component responsible for managing the lifecycle of requests, allocating KV cache blocks, and determining which requests run in each iteration.

- **Initialization**: `Scheduler` is initialized with configuration objects like `VllmConfig`, `KVCacheConfig`, and `StructuredOutputManager` [vllm/v1/core/sched/scheduler.py:86-97]().
- **Scheduling Logic**: Implements policies for preemption, token budget management, and handling multimodal inputs [vllm/v1/core/sched/scheduler.py:128-161]().

Sources: [vllm/v1/core/sched/scheduler.py:86-97](), [vllm/v1/core/sched/scheduler.py:128-161]()

### Speculative Decoding
A technique to accelerate LLM inference by using a smaller, faster draft model to predict a sequence of tokens, which are then verified by the larger target model.

- **Configuration**: `SpeculativeConfig` defines parameters such as the method (`ngram`, `draft_model`, `dspark`, `eagle`, etc.), number of speculative tokens, and rejection sampling strategy [vllm/config/speculative.py:113-120]().

Sources: [vllm/config/speculative.py:113-120]()

---

## Diagrams: Mapping Concepts to Code

### Request Pipeline Mapping
Bridging the natural language prompt input to its concrete code entity lifecycle across the scheduler and GPU runner.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserPromptInput"]
    end

    subgraph "CodeEntitySpace"
        ReqObj["Request (vllm/v1/request.py)"]
        Sched["Scheduler (vllm/v1/core/sched/scheduler.py)"]
        Runner["GPUModelRunner (vllm/v1/worker/gpu/model_runner.py)"]
    end

    UserPrompt -->|"Instantiates"| ReqObj
    ReqObj -->|"QueuedAndScheduled"| Sched
    Sched -->|"BatchedForward"| Runner
```

Sources: [vllm/v1/core/sched/scheduler.py:86-100](), [vllm/v1/worker/gpu/model_runner.py:4-7]()

---

### KV Cache Architecture
Relating logical caching concepts to the physical block pool and management classes.

```mermaid
graph LR
    subgraph "ConceptualMemory"
        LogicalCache["LogicalKVCache"]
        PhysicalMem["PhysicalGPUBlocks"]
    end

    subgraph "CodeEntities"
        CacheCfg["CacheConfig (vllm/config/cache.py)"]
        Mgr["Scheduler (vllm/v1/core/sched/scheduler.py)"]
        Block["KVCacheBlock (vllm/v1/core/kv_cache_utils.py)"]
    end

    CacheCfg -->|"Configures"| Mgr
    Mgr -->|"Allocates"| Block
    LogicalCache -.-> Mgr
    PhysicalMem -.-> Block
```

Sources: [vllm/v1/core/sched/scheduler.py:40-42]()

---

## Technical Terms Table

| Term | Definition | Code Pointer |
|---|---|---|
| **TP (Tensor Parallelism)** | Sharding weights across multiple devices horizontally. | `ParallelConfig` [vllm/config/vllm.py:56-56]() |
| **PP (Pipeline Parallelism)** | Partitioning layers sequentially across devices. | `ParallelConfig` [vllm/config/vllm.py:56-56]() |
| **VllmConfig** | Root configuration object unifying all sub-configs. | `VllmConfig` [vllm/config/vllm.py:33-33]() |
| **CompilationMode** | Strategy for `torch.compile` integration (`NONE`, `VLLM_COMPILE`, etc.). | `CompilationMode` [vllm/config/compilation.py:34-34]() |
| **CUDAGraphMode** | Granularity of CUDA graph capture (`NONE`, `PIECEWISE`, `FULL`). | `CUDAGraphMode` [vllm/config/compilation.py:35-35]() |
| **Scheduler** | Core token scheduler managing admission and batches. | `Scheduler` [vllm/v1/core/sched/scheduler.py:86-86]() |
| **GPUModelRunner** | Coordinates execution pipeline, attention, and sampling on GPU. | `GPUModelRunner` [vllm/v1/worker/gpu/model_runner.py:4-7]() |

Sources: [vllm/config/vllm.py:33-33](), [vllm/config/vllm.py:56-56](), [vllm/config/compilation.py:34-35](), [vllm/v1/core/sched/scheduler.py:86-86](), [vllm/v1/worker/gpu/model_runner.py:4-7]()