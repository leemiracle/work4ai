<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 4 Model Execution on GPU · fetched 2026-11-19 -->

# Model Execution on GPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/v1/cudagraph/test_cudagraph_manager.py](tests/v1/cudagraph/test_cudagraph_manager.py)
- [tests/v1/spec_decode/test_dflash_prepare_inputs.py](tests/v1/spec_decode/test_dflash_prepare_inputs.py)
- [tests/v1/spec_decode/test_dflash_profile.py](tests/v1/spec_decode/test_dflash_profile.py)
- [tests/v1/worker/test_gpu_model_runner_v2.py](tests/v1/worker/test_gpu_model_runner_v2.py)
- [tests/v1/worker/test_gpu_model_runner_v2_cudagraph_profiling.py](tests/v1/worker/test_gpu_model_runner_v2_cudagraph_profiling.py)
- [tests/v1/worker/test_gpu_model_runner_v2_eplb.py](tests/v1/worker/test_gpu_model_runner_v2_eplb.py)
- [tests/v1/worker/test_gpu_target_dependent_ar_speculator.py](tests/v1/worker/test_gpu_target_dependent_ar_speculator.py)
- [vllm/models/kimi_k3/common/dsa_cache.py](vllm/models/kimi_k3/common/dsa_cache.py)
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



## Purpose and Scope

This page provides a high-level overview of GPU model execution in vLLM, detailing how worker-side execution connects scheduled batches to model computation, KV cache management, speculative decoding, and generation outputs. It introduces `GPUModelRunner`, `Worker`, and the main execution stages, then links to child pages for implementation details. The stable runner file explicitly aims to keep shared logic minimal and move model-specific behavior into dedicated modules [vllm/v1/worker/gpu/model_runner.py:3-17]().

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17]()

## Architecture Overview

GPU execution sits between the engine’s scheduling decisions and the hardware-accelerated model computation. The runner prepares batch inputs and execution metadata, coordinates the forward pass and related cache work, and returns model outputs. Worker and executor coordination layers manage device setup, process boundaries, and parallelism [vllm/v1/worker/gpu/model_runner.py:3-17]().

### GPU Execution Entity Map: Natural Language to Code Entities

```mermaid
graph TB
    subgraph "Execution orchestration"
        Worker["Worker"] --> GPUModelRunner["GPUModelRunner"]
    end

    subgraph "Batch preparation"
        SchedulerOutput["SchedulerOutput"] --> InputBatch["InputBatch"]
        InputBuffers["InputBuffers"] --> InputBatch
        InputBatch --> BlockTables["BlockTables"]
    end

    subgraph "GPU computation"
        GPUModelRunner --> ModelState["ModelState"]
        GPUModelRunner --> AttentionMetadata["Attention metadata"]
        GPUModelRunner --> KVCache["KV cache"]
        GPUModelRunner --> Sampler["Sampler"]
        GPUModelRunner --> ModelRunnerOutput["ModelRunnerOutput"]
    end

    InputBatch --> GPUModelRunner
    BlockTables --> GPUModelRunner
```

The diagram connects execution concepts to code names: `Worker` and `GPUModelRunner` coordinate execution in the V1 worker infrastructure [vllm/v1/worker/gpu/model_runner.py:3-17](); `InputBatch` and `InputBuffers` manage request state on device [vllm/v1/worker/gpu/input_batch.py:137-147](); and runner components interact with `ModelState`, `BlockTables`, and `Sampler` [vllm/v1/worker/gpu/model_runner.py:122-173]().

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17](), [vllm/v1/worker/gpu/model_runner.py:122-173](), [vllm/v1/worker/gpu/input_batch.py:137-147]()

| Concept | Code entity | Role in the overview |
|---|---|---|
| GPU execution coordinator | `GPUModelRunner` | Coordinates per-step execution; see [GPUModelRunner](#4.1). [vllm/v1/worker/gpu/model_runner.py:3-17]() |
| Device worker | `Worker` | Worker-side entry into GPU execution; see [Worker and Executor Architecture](#4.2). [vllm/v1/worker/gpu/model_runner.py:3-17]() |
| Per-step batch | `InputBatch` | Carries request mappings, token inputs, sequence metadata, and execution flags. [vllm/v1/worker/gpu/input_batch.py:137-147]() |
| Attention and cache setup | `get_kv_cache_spec`, `init_attn_backend`, `init_kv_cache` | Functions used by GPU attention utilities for cache specifications and backend/cache initialization. [vllm/v1/worker/gpu/attn_utils.py:115-121]() |
| Captured execution dispatch | `BatchExecutionDescriptor`, `CudaGraphManager` | Describes execution shape and CUDA graph capture/dispatch coordination. [vllm/v1/worker/gpu/cudagraph_utils.py:75-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-180]() |
| Model result | `ModelRunnerOutput`, `SamplerOutput` | Output types returned by model execution and sampling. [vllm/v1/worker/gpu/model_runner.py:92-96](), [vllm/v1/worker/gpu/model_runner.py:170-173]() |

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17](), [vllm/v1/worker/gpu/model_runner.py:92-96](), [vllm/v1/worker/gpu/model_runner.py:170-173](), [vllm/v1/worker/gpu/input_batch.py:137-147](), [vllm/v1/worker/gpu/attn_utils.py:115-121](), [vllm/v1/worker/gpu/cudagraph_utils.py:75-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-180]()

## 4.1. GPUModelRunner

`GPUModelRunner` serves as the primary coordination point for a GPU execution step. It manages input batching, attention metadata construction, forward pass execution, KV cache interaction, and sampling [vllm/v1/worker/gpu/model_runner.py:3-17](). The V1 model runner implementation maintains a stable, minimal core shared across generative, embedding, text, and multimodal models.

For deep-dive coverage of forward passes, model states, CUDA graph management via `CudaGraphManager` and `BatchExecutionDescriptor`, block tables, and pooling or multimodal subcomponents, see the dedicated child page.

For details, see [GPUModelRunner](#4.1).

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17](), [vllm/v1/worker/gpu/cudagraph_utils.py:75-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-180]()

## 4.2. Worker and Executor Architecture

The `Worker` class provides the device-level context for execution, handling GPU memory profiling, allocator configuration, and weight initialization [vllm/v1/worker/gpu/model_runner.py:80-81](). It coordinates with Executor classes (such as multiproc and Ray executors) to distribute model execution across multiple devices and nodes.

Worker initialization, device lifecycle management, and executor topologies are documented extensively in the child page.

For details, see [Worker and Executor Architecture](#4.2).

Sources: [vllm/v1/worker/gpu/model_runner.py:80-81]()

## 4.3. InputBatch and Request State Management

`InputBatch` encapsulates the batched execution state for a single model step. It aggregates request identifiers, token IDs, sequence lengths, tensor indices (`idx_mapping`), and query location markers (`query_start_loc`) [vllm/v1/worker/gpu/input_batch.py:137-147](). Reusable device tensors are managed via `InputBuffers` to avoid allocation overhead during active serving [vllm/v1/worker/gpu/input_batch.py:137-147]().

For detailed explanations of `CachedRequestState`, block table indexing, and batched state updates across execution iterations, see the child page.

For details, see [InputBatch and Request State Management](#4.3).

Sources: [vllm/v1/worker/gpu/input_batch.py:137-147]()

## 4.4. Sampling and Token Generation

Token generation concludes each model forward pass through the `Sampler` module and logits-processing utilities [vllm/v1/worker/gpu/model_runner.py:170-173](). This subsystem handles constraints, logprobs computation, temperature scaling, top-k/top-p filtering, and penalty applications.

For comprehensive documentation on `SamplingParams`, logits processors, structured output masking, and token selection strategies, see the child page.

For details, see [Sampling and Token Generation](#4.4).

Sources: [vllm/v1/worker/gpu/model_runner.py:170-173]()

## 4.5. Speculative Decoding

Speculative decoding integrates proposal and verification mechanisms into the execution pipeline. Speculators such as `BaseSpeculator`, `DraftModelSpeculator`, `AutoRegressiveSpeculator`, and `TargetDependentARSpeculator` propose speculative tokens using draft models, N-gram matching, or multi-token prediction (MTP) heads [vllm/v1/worker/gpu/spec_decode/speculator.py:68-77](), [vllm/v1/worker/gpu/spec_decode/autoregressive/speculator.py:24-25](), [vllm/v1/worker/gpu/spec_decode/target_dependent_ar/speculator.py:23-28]().

For detailed coverage of draft token management, rejection sampling estimators, and acceptance metrics, see the child page.

For details, see [Speculative Decoding](#4.5).

Sources: [vllm/v1/worker/gpu/spec_decode/speculator.py:68-77](), [vllm/v1/worker/gpu/spec_decode/autoregressive/speculator.py:24-25](), [vllm/v1/worker/gpu/spec_decode/target_dependent_ar/speculator.py:23-28]()

## 4.6. Determinism and Batch Invariance

To guarantee stable outputs and reproducible execution, vLLM supports batch-invariant kernels and deterministic operating modes. Execution descriptors (`BatchExecutionDescriptor`) enforce shape consistency across captures and replays [vllm/v1/worker/gpu/cudagraph_utils.py:75-90]().

For documentation on batch-invariant kernels, deterministic execution flags, and the determinism test suite, see the child page.

For details, see [Determinism and Batch Invariance](#4.6).

Sources: [vllm/v1/worker/gpu/cudagraph_utils.py:75-90]()

### GPU Model Execution Pipeline Overview

```mermaid
flowchart LR
    SchedulerOutput["SchedulerOutput"] --> InputBatch["InputBatch"]
    InputBatch --> PrepareInputs["Prepare inputs"]
    PrepareInputs --> AttnMeta["Attention metadata & KV cache"]
    AttnMeta --> ModelForward["Model forward"]
    ModelForward --> LogitsProc["Logits processing"]
    LogitsProc --> Sampler["Sampler"]
    Sampler --> SpecDecode["Optional speculative proposal & verification"]
    SpecDecode --> ModelRunnerOutput["ModelRunnerOutput"]
```

This pipeline links scheduling outputs (`SchedulerOutput`) to batch formatting (`InputBatch`), execution dispatch, model forward computation, and final token generation (`ModelRunnerOutput`) [vllm/v1/core/sched/output.py:84-84](), [vllm/v1/outputs.py:92-96](), [vllm/v1/worker/gpu/input_batch.py:137-147]().

Sources: [vllm/v1/core/sched/output.py:84-84](), [vllm/v1/outputs.py:92-96](), [vllm/v1/worker/gpu/input_batch.py:137-147]()

## Summary

GPU execution bridges engine-level scheduling with hardware-accelerated tensor computations. `InputBatch` provides structural request state, while `GPUModelRunner` orchestrates the forward pass, KV cache layout, sampling, and speculative execution. Detailed architectural breakdowns are maintained in the respective child pages.

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17](), [vllm/v1/worker/gpu/input_batch.py:137-147]()

---

