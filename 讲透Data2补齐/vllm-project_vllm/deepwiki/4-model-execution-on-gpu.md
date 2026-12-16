<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 4 Model Execution on GPU · fetched 2026-11-22 -->

# Model Execution on GPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/compile/fullgraph/test_full_cudagraph.py](tests/compile/fullgraph/test_full_cudagraph.py)
- [tests/v1/cudagraph/test_cudagraph_manager.py](tests/v1/cudagraph/test_cudagraph_manager.py)
- [tests/v1/e2e/spec_decode/mtp/qwen3_5/test_mtp.py](tests/v1/e2e/spec_decode/mtp/qwen3_5/test_mtp.py)
- [tests/v1/spec_decode/test_dflash_profile.py](tests/v1/spec_decode/test_dflash_profile.py)
- [tests/v1/spec_decode/test_dynamic_sd_cug.py](tests/v1/spec_decode/test_dynamic_sd_cug.py)
- [tests/v1/spec_decode/test_eagle_draft_attn_metadata.py](tests/v1/spec_decode/test_eagle_draft_attn_metadata.py)
- [tests/v1/worker/test_gpu_batch_ordering.py](tests/v1/worker/test_gpu_batch_ordering.py)
- [tests/v1/worker/test_gpu_model_runner_v2.py](tests/v1/worker/test_gpu_model_runner_v2.py)
- [tests/v1/worker/test_gpu_model_runner_v2_cudagraph_profiling.py](tests/v1/worker/test_gpu_model_runner_v2_cudagraph_profiling.py)
- [tests/v1/worker/test_gpu_model_runner_v2_eplb.py](tests/v1/worker/test_gpu_model_runner_v2_eplb.py)
- [tests/v1/worker/test_gpu_pcp_manager.py](tests/v1/worker/test_gpu_pcp_manager.py)
- [tests/v1/worker/test_gpu_target_dependent_ar_speculator.py](tests/v1/worker/test_gpu_target_dependent_ar_speculator.py)
- [tests/v1/worker/test_gpu_ubatch_slicing.py](tests/v1/worker/test_gpu_ubatch_slicing.py)
- [tests/v1/worker/test_pp_utils.py](tests/v1/worker/test_pp_utils.py)
- [vllm/v1/worker/cp_utils.py](vllm/v1/worker/cp_utils.py)
- [vllm/v1/worker/gpu/cp_utils.py](vllm/v1/worker/gpu/cp_utils.py)
- [vllm/v1/worker/gpu/cudagraph_utils.py](vllm/v1/worker/gpu/cudagraph_utils.py)
- [vllm/v1/worker/gpu/dp_utils.py](vllm/v1/worker/gpu/dp_utils.py)
- [vllm/v1/worker/gpu/eplb_utils.py](vllm/v1/worker/gpu/eplb_utils.py)
- [vllm/v1/worker/gpu/input_batch.py](vllm/v1/worker/gpu/input_batch.py)
- [vllm/v1/worker/gpu/model_runner.py](vllm/v1/worker/gpu/model_runner.py)
- [vllm/v1/worker/gpu/pcp_manager.py](vllm/v1/worker/gpu/pcp_manager.py)
- [vllm/v1/worker/gpu/pp_utils.py](vllm/v1/worker/gpu/pp_utils.py)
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
- [vllm/v1/worker/gpu/ubatch_utils.py](vllm/v1/worker/gpu/ubatch_utils.py)

</details>



## Purpose and Scope

This page gives a high-level view of GPU model execution in vLLM: how scheduled work is represented as a batch, how the GPU execution path coordinates model computation and related components, and where sampling and optional speculative decoding fit. It links to child pages for implementation details. The shared `model_runner.py` file is intended to remain minimal and keep model-specific behavior elsewhere. [vllm/v1/worker/gpu/model_runner.py:3-17]()

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17]()

## Architecture Overview

GPU execution connects scheduler output to batch preparation and model execution. In the GPU worker code, `GPUModelRunner.execute_model` accepts `SchedulerOutput`; `InputBatch` represents per-step request and token state, while `InputBuffers` provides reusable device buffers. The runner’s imports show the components it coordinates, including model state, attention utilities, block tables, sampling, and output types. [tests/v1/worker/test_gpu_model_runner_v2.py:48-49](), [vllm/v1/worker/gpu/input_batch.py:23-39](), [vllm/v1/worker/gpu/input_batch.py:42-105](), [vllm/v1/worker/gpu/model_runner.py:111-173]()

### GPU Execution Entity Map: Natural Language to Code Entities

```mermaid
graph TB
    subgraph "Execution orchestration"
        SchedulerOutput["SchedulerOutput"] --> GPUModelRunner["GPUModelRunner.execute_model"]
    end

    subgraph "Batch preparation"
        InputBuffers["InputBuffers"] --> InputBatch["InputBatch"]
        InputBatch --> BlockTables["BlockTables"]
    end

    subgraph "GPU computation"
        GPUModelRunner --> ModelState["ModelState"]
        GPUModelRunner --> AttnUtils["attn_utils"]
        GPUModelRunner --> Sampler["Sampler"]
        GPUModelRunner --> ModelRunnerOutput["ModelRunnerOutput"]
    end

    InputBatch --> GPUModelRunner
    BlockTables --> GPUModelRunner
```

This diagram maps the execution concepts to code identifiers: the runner entry point and its imported components are in `model_runner.py`; batch data structures are defined in `input_batch.py`; and the test suite exercises `GPUModelRunner.execute_model` with a `SchedulerOutput`. [vllm/v1/worker/gpu/model_runner.py:111-173](), [vllm/v1/worker/gpu/input_batch.py:23-105](), [tests/v1/worker/test_gpu_model_runner_v2.py:48-49](), [tests/v1/worker/test_gpu_model_runner_v2.py:54-77]()

Sources: [vllm/v1/worker/gpu/model_runner.py:111-173](), [vllm/v1/worker/gpu/input_batch.py:23-105](), [tests/v1/worker/test_gpu_model_runner_v2.py:48-49](), [tests/v1/worker/test_gpu_model_runner_v2.py:54-77]()

| Concept | Code entity | Role in the overview |
|---|---|---|
| GPU execution coordinator | `GPUModelRunner` | Executes a scheduled model step; see [GPUModelRunner](#4.1). [tests/v1/worker/test_gpu_model_runner_v2.py:48-49](), [tests/v1/worker/test_gpu_model_runner_v2.py:54-77]() |
| Worker and executor layer | Worker and Executor architecture | Provides the broader device and process context; see [Worker and Executor Architecture](#4.2). |
| Per-step batch | `InputBatch` | Carries request mappings, token inputs, sequence metadata, and execution flags. [vllm/v1/worker/gpu/input_batch.py:42-105]() |
| Reusable device buffers | `InputBuffers` | Holds device tensors used to prepare batch inputs. [vllm/v1/worker/gpu/input_batch.py:23-39]() |
| Attention and cache-related components | `init_attn_backend`, `init_kv_cache`, `BlockTables` | GPU runner dependencies for attention and KV-cache setup. [vllm/v1/worker/gpu/model_runner.py:111-118]() |
| Captured execution description | `BatchExecutionDescriptor`, `CudaGraphManager` | Represents batch shape and manages CUDA graph capture and dispatch. [vllm/v1/worker/gpu/cudagraph_utils.py:74-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-180]() |
| Execution output types | `ModelRunnerOutput`, `SamplerOutput` | Output structures used by the GPU execution and sampling path. [vllm/v1/worker/gpu/model_runner.py:88-92](), [vllm/v1/worker/gpu/model_runner.py:160-169]() |

Sources: [vllm/v1/worker/gpu/model_runner.py:88-92](), [vllm/v1/worker/gpu/model_runner.py:111-118](), [vllm/v1/worker/gpu/model_runner.py:160-173](), [vllm/v1/worker/gpu/input_batch.py:23-39](), [vllm/v1/worker/gpu/input_batch.py:42-105](), [vllm/v1/worker/gpu/cudagraph_utils.py:74-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-180]()

## 4.1. GPUModelRunner

`GPUModelRunner` is the central GPU execution component covered by this section. Its shared runner module imports batch, attention, model-state, KV-cache, sampling, and output components, while its file-level guidance says that model-specific behavior belongs in model-specific modules. [vllm/v1/worker/gpu/model_runner.py:3-17](), [vllm/v1/worker/gpu/model_runner.py:111-173]()

The child page covers forward-pass coordination, KV cache, sampling, model states, CUDA graph management, block tables, and pooling or multimodal subcomponents. For details, see [GPUModelRunner](#4.1).

Sources: [vllm/v1/worker/gpu/model_runner.py:3-17](), [vllm/v1/worker/gpu/model_runner.py:111-173]()

## 4.2. Worker and Executor Architecture

GPU model execution is part of a larger worker and executor architecture. This parent page does not detail worker initialization, device management, memory profiling, or executor variants; those responsibilities are covered in the child page.

For details, see [Worker and Executor Architecture](#4.2).

Sources: [vllm/v1/worker/gpu/model_runner.py:80-84]()

## 4.3. InputBatch and Request State Management

`InputBatch` represents one batched execution step. Its fields include request identifiers and mappings, scheduled-token counts, sequence lengths, token inputs, logits indices, and flags such as whether the batch contains prefill or structured-output requests. `InputBuffers` holds reusable device tensors including token IDs, positions, padding flags, query locations, and sequence lengths. [vllm/v1/worker/gpu/input_batch.py:23-39](), [vllm/v1/worker/gpu/input_batch.py:42-105]()

For details on `CachedRequestState`, block-table indexing, and batch-state updates, see [InputBatch and Request State Management](#4.3).

Sources: [vllm/v1/worker/gpu/input_batch.py:23-39](), [vllm/v1/worker/gpu/input_batch.py:42-105]()

## 4.4. Sampling and Token Generation

Sampling is one part of the GPU execution path: `model_runner.py` imports `Sampler`, logits-processing utilities, and `SamplerOutput`. The detailed sampling behavior is covered by the child page. [vllm/v1/worker/gpu/model_runner.py:160-169]()

For details on `SamplingParams`, logits processors, structured output masking, and token selection, see [Sampling and Token Generation](#4.4).

Sources: [vllm/v1/worker/gpu/model_runner.py:160-169]()

## 4.5. Speculative Decoding

Speculative decoding is integrated through speculator components. `BaseSpeculator` defines an interface that includes draft proposal and lifecycle operations; `AutoRegressiveSpeculator` provides shared CUDA graph and decode-loop behavior for autoregressive speculators. The runner imports speculator initialization, while individual implementations provide method-specific behavior. [vllm/v1/worker/gpu/spec_decode/speculator.py:74-83](), [vllm/v1/worker/gpu/spec_decode/speculator.py:91-128](), [vllm/v1/worker/gpu/spec_decode/autoregressive/speculator.py:24-25](), [vllm/v1/worker/gpu/model_runner.py:170-178]()

For details on speculative methods, draft-token management, verification, and acceptance metrics, see [Speculative Decoding](#4.5).

Sources: [vllm/v1/worker/gpu/spec_decode/speculator.py:74-83](), [vllm/v1/worker/gpu/spec_decode/speculator.py:91-128](), [vllm/v1/worker/gpu/spec_decode/autoregressive/speculator.py:24-25](), [vllm/v1/worker/gpu/model_runner.py:170-178]()

## 4.6. Determinism and Batch Invariance

CUDA graph execution uses a `BatchExecutionDescriptor` to represent batch shape and graph mode. `CudaGraphManager` captures and dispatches graphs for a runner, and its compatibility checks compare descriptors with runtime batch properties. This is relevant context for deterministic and batch-invariant execution, which the child page documents in detail. [vllm/v1/worker/gpu/cudagraph_utils.py:74-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:115-142](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-164]()

For details on batch-invariant kernels, deterministic execution modes, and tests, see [Determinism and Batch Invariance](#4.6).

Sources: [vllm/v1/worker/gpu/cudagraph_utils.py:74-90](), [vllm/v1/worker/gpu/cudagraph_utils.py:115-142](), [vllm/v1/worker/gpu/cudagraph_utils.py:154-164]()

### GPU Model Execution Pipeline Overview

```mermaid
flowchart LR
    SchedulerOutput["SchedulerOutput"] --> GPUModelRunner["GPUModelRunner.execute_model"]
    GPUModelRunner --> InputBatch["InputBatch"]
    InputBatch --> AttnMetadata["Attention metadata"]
    AttnMetadata --> ModelState["ModelState"]
    ModelState --> Forward["Model forward"]
    Forward --> Sampler["Sampler"]
    Sampler --> Speculator["Optional speculator"]
    Sampler --> ModelRunnerOutput["ModelRunnerOutput"]
    Speculator --> ModelRunnerOutput
```

This high-level map links scheduler output to the runner’s batch and model-state dependencies, then to sampling and optional speculative decoding. `execute_model` is exercised with `SchedulerOutput` in the runner tests; the relevant batch, model-state, sampler, speculator, and output components are imported by `model_runner.py`. [tests/v1/worker/test_gpu_model_runner_v2.py:54-77](), [vllm/v1/worker/gpu/model_runner.py:111-118](), [vllm/v1/worker/gpu/model_runner.py:157-173]()

Sources: [tests/v1/worker/test_gpu_model_runner_v2.py:54-77](), [vllm/v1/worker/gpu/model_runner.py:111-118](), [vllm/v1/worker/gpu/model_runner.py:157-173]()

## Summary

GPU execution connects scheduled work to GPU-side batch preparation and model execution. `InputBatch` and `InputBuffers` represent the per-step data, while `GPUModelRunner` coordinates shared execution components such as model state, attention utilities, sampling, and optional speculative decoding. The child pages provide the implementation details for each subsystem. [vllm/v1/worker/gpu/input_batch.py:23-39](), [vllm/v1/worker/gpu/input_batch.py:42-105](), [vllm/v1/worker/gpu/model_runner.py:111-173]()

Sources: [vllm/v1/worker/gpu/input_batch.py:23-39](), [vllm/v1/worker/gpu/input_batch.py:42-105](), [vllm/v1/worker/gpu/model_runner.py:111-173]()

---

