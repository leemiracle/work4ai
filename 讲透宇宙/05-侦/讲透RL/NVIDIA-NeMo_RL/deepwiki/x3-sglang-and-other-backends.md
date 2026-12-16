<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · extra page SGLang and Other Backends · fetched 2026-11-13 -->

# SGLang and Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/swe_qwen3_swe1_reward.png](docs/assets/swe_qwen3_swe1_reward.png)
- [docs/assets/swe_qwen3_swe2_reward_turns.png](docs/assets/swe_qwen3_swe2_reward_turns.png)
- [docs/assets/swe_qwen3_swebench_eval.png](docs/assets/swe_qwen3_swebench_eval.png)
- [docs/guides/swe-rl-qwen3.md](docs/guides/swe-rl-qwen3.md)
- [examples/configs/recipes/llm/grpo-llama3.2-1b-instruct-2n8g-megatron_generation-noncolocated.yaml](examples/configs/recipes/llm/grpo-llama3.2-1b-instruct-2n8g-megatron_generation-noncolocated.yaml)
- [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.yaml](examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.yaml)
- [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml](examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml)
- [examples/swe_bench/grpo_qwen3_30b_async_swe_trtllm.yaml](examples/swe_bench/grpo_qwen3_30b_async_swe_trtllm.yaml)
- [nemo_rl/models/generation/megatron/megatron_generation.py](nemo_rl/models/generation/megatron/megatron_generation.py)
- [nemo_rl/models/generation/openai_server_utils.py](nemo_rl/models/generation/openai_server_utils.py)
- [nemo_rl/models/generation/sglang/sglang_generation.py](nemo_rl/models/generation/sglang/sglang_generation.py)
- [nemo_rl/models/generation/sglang/sglang_router.py](nemo_rl/models/generation/sglang/sglang_router.py)
- [nemo_rl/models/generation/sglang/sglang_worker.py](nemo_rl/models/generation/sglang/sglang_worker.py)
- [nemo_rl/models/generation/sglang/utils/ip_port_utils.py](nemo_rl/models/generation/sglang/utils/ip_port_utils.py)
- [nemo_rl/models/generation/sglang/utils/patches.py](nemo_rl/models/generation/sglang/utils/patches.py)
- [nemo_rl/models/generation/sglang/utils/ray_utils.py](nemo_rl/models/generation/sglang/utils/ray_utils.py)
- [nemo_rl/models/generation/trtllm/config.py](nemo_rl/models/generation/trtllm/config.py)
- [nemo_rl/models/generation/trtllm/trtllm_backend.py](nemo_rl/models/generation/trtllm/trtllm_backend.py)
- [nemo_rl/models/generation/trtllm/trtllm_generation.py](nemo_rl/models/generation/trtllm/trtllm_generation.py)
- [nemo_rl/models/generation/trtllm/trtllm_http_server.py](nemo_rl/models/generation/trtllm/trtllm_http_server.py)
- [nemo_rl/models/generation/trtllm/trtllm_worker_async.py](nemo_rl/models/generation/trtllm/trtllm_worker_async.py)
- [tests/functional/L1_Functional_Tests_Megatron_4.sh](tests/functional/L1_Functional_Tests_Megatron_4.sh)
- [tests/functional/L1_Functional_Tests_Trtllm.sh](tests/functional/L1_Functional_Tests_Trtllm.sh)
- [tests/functional/grpo_megatron_generation_colocated_gym.sh](tests/functional/grpo_megatron_generation_colocated_gym.sh)
- [tests/functional/grpo_megatron_generation_topology.sh](tests/functional/grpo_megatron_generation_topology.sh)
- [tests/test_suites/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.sh](tests/test_suites/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.sh)
- [tests/unit/distributed/test_megatron_placement_groups.py](tests/unit/distributed/test_megatron_placement_groups.py)
- [tests/unit/models/generation/sglang/helpers.py](tests/unit/models/generation/sglang/helpers.py)
- [tests/unit/models/generation/sglang/test_sglang_router.py](tests/unit/models/generation/sglang/test_sglang_router.py)
- [tests/unit/models/generation/sglang/test_utils_smoke.py](tests/unit/models/generation/sglang/test_utils_smoke.py)
- [tests/unit/models/generation/sglang/test_weight_update_real.py](tests/unit/models/generation/sglang/test_weight_update_real.py)
- [tests/unit/models/generation/test_megatron_generation.py](tests/unit/models/generation/test_megatron_generation.py)
- [tests/unit/models/generation/trtllm/test_trtllm_backend.py](tests/unit/models/generation/trtllm/test_trtllm_backend.py)
- [tests/unit/models/generation/trtllm/test_trtllm_http_server.py](tests/unit/models/generation/trtllm/test_trtllm_http_server.py)
- [tests/unit/models/generation/trtllm/test_trtllm_refit.py](tests/unit/models/generation/trtllm/test_trtllm_refit.py)
- [tests/unit/models/generation/trtllm/test_trtllm_worker_async.py](tests/unit/models/generation/trtllm/test_trtllm_worker_async.py)

</details>



## Purpose and Scope

This page documents alternative generation backends to vLLM, including SGLang, Megatron native inference, and TRT-LLM. While vLLM is the primary high-throughput engine, these alternatives provide specialized optimizations for shared prefixes, native Megatron compatibility, or specialized model architectures like MoE. This page covers when to use each backend, their configuration options, and how HTTP-based weight streaming is handled.

## Backend Overview

NeMo RL supports multiple generation backends selectable via the `policy.generation.backend` configuration field. The selection of a backend often depends on the corresponding training backend (DTensor or Megatron).

| Backend | Implementation Class | Primary Use Case | Key Technology |
|---------|----------------------|------------------|----------------|
| `vllm` | `VllmGeneration` | High-throughput inference | PagedAttention + KV cache |
| `sglang` | `SGLangGeneration` | Prefix-sharing optimization | RadixAttention |
| `megatron` | `MegatronGeneration` | Native Megatron workflows | Zero-copy weight sharing, Megatron-Core |
| `trtllm` | `TrtllmGeneration` | NVIDIA TensorRT-LLM optimized inference | TensorRT-LLM, AsyncLLM |
| `hf` | `DTensorPolicyWorker` | DTensor/FSDP2 workflows | HF `.generate()` |

Sources: [nemo_rl/models/policy/lm_policy.py:92-127](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:27]()

---

## SGLang Backend

### Overview

SGLang is integrated into NeMo RL to leverage **RadixAttention**, which is particularly efficient for scenarios with long shared prompt prefixes (e.g., few-shot prompting or multi-turn RL). The integration follows a similar pattern to vLLM, utilizing Ray workers for distributed generation.

```mermaid
graph LR
    subgraph "Generation_Control_Plane"
        SGLG[SGLangGeneration]
        SGLW[SGLangGenerationWorker]
    end
    
    subgraph "SGLang_Runtime"
        SRUN[SGLang Runtime Engine]
        RADIX[RadixAttention Cache]
        SRUN --> RADIX
    end

    SGLG -->|"manages"| SGLW
    SGLW -->|"wraps"| SRUN
    
    subgraph "Data_Flow"
        BADD[BatchedDataDict]
        BADD --> SGLG
        SGLW -->|"returns"| GENS[Generated Tokens]
    end
```

**Diagram: SGLang Backend Architecture**

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:1-50](), [nemo_rl/models/generation/sglang/sglang_worker.py:36-51]()

### Implementation and Data Flow

The SGLang backend is managed through `SGLangGeneration` [nemo_rl/models/generation/sglang/sglang_generation.py:30](). It follows the standard lifecycle:
1.  **Initialization**: `SGLangGeneration.__init__` configures the Ray worker group and the underlying SGLang runtime [nemo_rl/models/generation/sglang/sglang_generation.py:30-100](). The `SGLangGenerationWorker` actor is responsible for launching the SGLang HTTP server process [nemo_rl/models/generation/sglang/sglang_worker.py:83-104]().
2.  **Generation**: Receives `BatchedDataDict` and produces generated tokens.
3.  **Refit**: Updates weights from the training policy using IPC or collective communication mechanisms. The `update_weights_from_tensor` method handles this by making an HTTP request to the SGLang server [nemo_rl/models/generation/sglang/sglang_worker.py:207-211]().

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:1-50](), [nemo_rl/models/generation/sglang/sglang_worker.py:36-211]()

---

## Megatron Native Inference

### Overview

The Megatron native inference backend (`MegatronGeneration`) is designed for models trained with the Megatron backend. It can operate in two modes:
1.  **Colocated**: Reuses the existing training policy (`Policy` instance) for generation, enabling zero-copy weight sharing [nemo_rl/models/generation/megatron/megatron_generation.py:126-132]().
2.  **Non-colocated**: Stands up a dedicated inference-only policy, merging `mcore_generation_config` into the base Megatron configuration [nemo_rl/models/generation/megatron/megatron_generation.py:135-154]().

This backend is particularly relevant for large-scale models, including Mixture-of-Experts (MoE) models, and supports advanced features like speculative decoding with Eagle3 draft models.

```mermaid
graph TB
    subgraph "Megatron_Worker_Process"
        MPW[MegatronPolicyWorker]
        MCORE[Megatron-Core Model Instance]
        MGEN[MegatronGeneration Logic]
        
        MPW -->|"updates"| MCORE
        MCORE -->|"shared weights (colocated)"| MGEN
        MGEN -->|"generate()"| ROLL[Rollouts]
    end
    
    subgraph "Configuration"
        PCFG[PolicyConfig]
        MCFG[megatron_cfg]
        GMCFG[mcore_generation_config]
    end
    
    PCFG --> MPW
    PCFG --> MGEN
    MCFG --> MGEN
    GMCFG --> MGEN
```

**Diagram: Megatron Native Inference Flow**

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:35-52](), [nemo_rl/models/generation/megatron/megatron_generation.py:126-154](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:15-38]()

### Configuration

The `MegatronGeneration` backend is configured via the `policy.generation` section of the YAML configuration.
-   `policy.generation.backend: megatron` [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:19]()
-   `policy.generation.colocated.enabled`: Controls whether generation reuses the training policy or creates a dedicated one [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:38-40]().
-   `policy.generation.mcore_generation_config`: Specific configurations for the Megatron-Core generation engine, such as `async_engine`, `transformer_impl`, `inference_grouped_gemm_backend`, and parallelism settings [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:28-37]().

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:28](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:19-40]()

### Router Replay (R3)

For Mixture-of-Experts (MoE) models, NeMo RL implements **Router Replay (R3)**. This ensures that the expert assignments made during rollout generation (e.g., in vLLM) are exactly replayed during the Megatron training forward pass.

-   **Purpose**: Prevents train-vs-rollout logprob mismatch caused by different router implementations or floating-point variations [docs/guides/router-replay.md:3-8]().
-   **Activation**: Enabled via `policy.router_replay.enabled=true` [docs/guides/router-replay.md:18-24]().
-   **Mechanism**: vLLM returns routed expert indices which are stored in the `routed_experts` field of the rollout payload [docs/guides/router-replay.md:26-29]().

Sources: [docs/guides/router-replay.md:1-30]()

---

## TRT-LLM Backend

### Overview

The TRT-LLM backend leverages NVIDIA TensorRT-LLM for highly optimized inference. It is implemented via `TrtllmGeneration` and `TrtllmAsyncGenerationWorkerImpl` [nemo_rl/models/generation/trtllm/trtllm_generation.py:30](), [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47](). This backend is particularly suited for production deployments requiring maximum throughput and minimal latency.

```mermaid
graph LR
    subgraph "Generation_Control_Plane"
        TRTGEN[TrtllmGeneration]
        TRTAW[TrtllmAsyncGenerationWorker]
    end
    
    subgraph "TRT-LLM_Runtime"
        ASYNCLLM[AsyncLLM]
        TRTENGINE[TensorRT-LLM Engine]
        ASYNCLLM --> TRTENGINE
    end

    TRTGEN -->|"manages"| TRTAW
    TRTAW -->|"wraps"| ASYNCLLM
    
    subgraph "Data_Flow"
        BADD[BatchedDataDict]
        BADD --> TRTGEN
        TRTAW -->|"returns"| GENS[Generated Tokens]
    end
```

**Diagram: TRT-LLM Backend Architecture**

Sources: [nemo_rl/models/generation/trtllm/trtllm_generation.py:30](), [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47]()

### Implementation Details

The `TrtllmAsyncGenerationWorkerImpl` is the core component, wrapping `tensorrt_llm._torch.async_llm.AsyncLLM` [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:117]().
-   **Ray Integration**: The worker is a Ray actor, and methods calling into `AsyncLLM` are exposed as `async def` to run on the actor's asyncio loop [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:15-20]().
-   **Resource Management**: The worker gives up its GPU reservation, as TRT-LLM's internal `RayGPUWorker` creates its own actors that need GPUs [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:60-63]().
-   **Placement Groups**: It must be scheduled within a Ray placement group, which is passed to TRT-LLM's `AsyncLLM` constructor [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:136-155]().

Sources: [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:15-155]()

### HTTP-based Weight Streaming

TRT-LLM supports weight updates through an HTTP server, which is particularly useful for in-flight weight updates during training.
-   **`_build_sampling_params`**: Ensures that HTTP rollout paths sample identically to direct `generate()` calls [tests/unit/models/generation/trtllm/test_trtllm_http_server.py:55-74]().
-   **Tool Parsing**: The HTTP server can infer or be explicitly configured with a tool parser (e.g., `qwen3_coder`) for models that support tool use [tests/unit/models/generation/trtllm/test_trtllm_http_server.py:100-101]().
-   **Refit**: Weight updates flow through `NcclExtension` inside TRT-LLM's internal `RayGPUWorker`, invoked via `llm.collective_rpc()` [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:25-26]().

Sources: [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:25-26](), [tests/unit/models/generation/trtllm/test_trtllm_http_server.py:55-101]()

---

## Weight Streaming and Refit

Weight synchronization (Refit) is critical in RL to ensure the generation policy stays updated with the training policy. NeMo RL supports two primary communication modes, implemented largely in `VllmInternalWorkerExtension` but shared by logic across backends.

### 1. IPC Weight Streaming (ZMQ)
For **colocated** workers, weights are streamed via Inter-Process Communication (IPC) using ZeroMQ.
-   **Socket Creation**: `maybe_init_zmq` establishes a local socket [nemo_rl/models/generation/vllm/vllm_backend.py:82-97]().
-   **Addressing**: Uses the device UUID to create unique socket addresses: `f"ipc:///tmp/{self.report_device_id()}.sock"` [nemo_rl/models/generation/vllm/vllm_backend.py:78-80]().
-   **Timeout**: Set to 120 seconds to handle large weight transfers [nemo_rl/models/generation/vllm/vllm_backend.py:89-94]().

### 2. Collective Communication (NCCL)
For **non-colocated** workers (where generation and training are on different nodes), weights are synchronized across the network.
-   **Group Initialization**: `init_collective` sets up a `StatelessProcessGroup` [nemo_rl/models/generation/vllm/vllm_backend.py:51-70]().
-   **Rank Alignment**: vLLM ranks are placed after training ranks to allow all workers to join the same communicator [nemo_rl/models/generation/vllm/vllm_backend.py:63-65]().
-   **TRT-LLM Specifics**: For TRT-LLM, `NcclExtension.init_collective` initializes the NCCL communicator, calculating the global rank based on `train_world_size` and `rank_prefix` [nemo_rl/models/generation/trtllm/trtllm_backend.py:71-94](). The `update_weights_from_collective` method receives weights via NCCL broadcast and updates model parameters [nemo_rl/models/generation/trtllm/trtllm_backend.py:144-176](). This process always resets the prefix cache [tests/unit/models/generation/trtllm/test_trtllm_refit.py:45]().

Sources: [nemo_rl/models/generation/vllm/vllm_backend.py:51-97](), [nemo_rl/models/policy/utils.py:22-26](), [nemo_rl/models/generation/trtllm/trtllm_backend.py:71-176](), [tests/unit/models/generation/trtllm/test_trtllm_refit.py:45]()

---

## Advanced Backend Features

### Speculative Decoding Support
The generation backends support speculative decoding, specifically for the Eagle3 online-training flow.
-   **Weight Splitting**: `_split_policy_and_draft_weights` separates trainer-owned draft parameters (prefixed with `draft.`) from the main policy weights before refitting the inference engine [nemo_rl/models/generation/vllm/vllm_backend.py:139-158]().
-   **Vocab Trimming**: `_trim_vocab_padding` is used to align Megatron's padded vocab dimensions with vLLM's strict shape requirements [nemo_rl/models/generation/vllm/vllm_backend.py:160-165]().

### FP8 KV Cache Processing
When using FP8 KV caches, the backend must process scales after weight loading.
-   **Detection**: The system checks `cache_config` for `fp8` dtypes [nemo_rl/models/generation/vllm/vllm_backend.py:107-116]().
-   **Processing**: `process_weights_after_loading` is called to handle static KV scales [nemo_rl/models/generation/vllm/vllm_backend.py:121-136]().

Sources: [nemo_rl/models/generation/vllm/vllm_backend.py:107-165]()

---

## Summary of Code Entities

-   **`SGLangGeneration`**: The main class for managing SGLang-backed generation [nemo_rl/models/generation/sglang/sglang_generation.py:30]().
-   **`SGLangGenerationWorker`**: Ray actor responsible for launching and managing the SGLang HTTP server [nemo_rl/models/generation/sglang/sglang_worker.py:36]().
-   **`MegatronGeneration`**: The main class for managing Megatron-backed generation, supporting both colocated and non-colocated modes [nemo_rl/models/generation/megatron/megatron_generation.py:35]().
-   **`TrtllmGeneration`**: The main class for managing TRT-LLM-backed generation [nemo_rl/models/generation/trtllm/trtllm_generation.py:30]().
-   **`TrtllmAsyncGenerationWorkerImpl`**: The core implementation for TRT-LLM asynchronous generation, wrapping `AsyncLLM` [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47]().
-   **`NcclExtension`**: TRT-LLM specific worker extension for NCCL-based weight synchronization [nemo_rl/models/generation/trtllm/trtllm_backend.py:59]().
-   **`VllmInternalWorkerExtension`**: Provides the low-level refit logic and communication setup for vLLM and SGLang backends [nemo_rl/models/generation/vllm/vllm_backend.py:51]().
-   **`StatelessProcessGroup`**: Used by `init_collective` to manage NCCL communicators across disparate worker groups [nemo_rl/models/generation/vllm/vllm_backend.py:67-70]().

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:30](), [nemo_rl/models/generation/sglang/sglang_worker.py:36](), [nemo_rl/models/generation/megatron/megatron_generation.py:35](), [nemo_rl/models/generation/trtllm/trtllm_generation.py:30](), [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47](), [nemo_rl/models/generation/trtllm/trtllm_backend.py:59](), [nemo_rl/models/generation/vllm/vllm_backend.py:51](), [nemo_rl/models/generation/vllm/vllm_backend.py:67-70]()

---

