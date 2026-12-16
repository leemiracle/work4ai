<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · extra page vLLM Integration · fetched 2026-11-13 -->

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/guides/use-custom-vllm.md](docs/guides/use-custom-vllm.md)
- [nemo_rl/models/generation/interfaces.py](nemo_rl/models/generation/interfaces.py)
- [nemo_rl/models/generation/vllm/quantization/fp8.py](nemo_rl/models/generation/vllm/quantization/fp8.py)
- [nemo_rl/models/generation/vllm/quantization/fp8_train_utils.py](nemo_rl/models/generation/vllm/quantization/fp8_train_utils.py)
- [nemo_rl/models/generation/vllm/utils.py](nemo_rl/models/generation/vllm/utils.py)
- [nemo_rl/models/generation/vllm/vllm_backend.py](nemo_rl/models/generation/vllm/vllm_backend.py)
- [nemo_rl/models/generation/vllm/vllm_generation.py](nemo_rl/models/generation/vllm/vllm_generation.py)
- [nemo_rl/models/generation/vllm/vllm_worker.py](nemo_rl/models/generation/vllm/vllm_worker.py)
- [nemo_rl/models/generation/vllm/vllm_worker_async.py](nemo_rl/models/generation/vllm/vllm_worker_async.py)
- [tests/unit/environments/test_nemo_gym_router_replay.py](tests/unit/environments/test_nemo_gym_router_replay.py)
- [tests/unit/models/generation/test_vllm_fp8_quantization.py](tests/unit/models/generation/test_vllm_fp8_quantization.py)
- [tests/unit/models/generation/test_vllm_generation.py](tests/unit/models/generation/test_vllm_generation.py)
- [tests/unit/models/generation/test_vllm_utils.py](tests/unit/models/generation/test_vllm_utils.py)
- [tools/build-custom-flashinfer.sh](tools/build-custom-flashinfer.sh)
- [tools/build-custom-vllm.sh](tools/build-custom-vllm.sh)

</details>



This document describes the vLLM generation backend integration in NeMo RL, including worker architecture, parallelism strategies, weight synchronization, and asynchronous generation capabilities. For general information about generation backends, see [Generation Backends](#3.6). For policy training backends, see [Training Backends](#3.5).

## Overview

The vLLM integration provides high-throughput inference capabilities for RL training workflows through:

- **Distributed worker management**: Ray-based orchestration with support for tensor, pipeline, and expert parallelism.
- **Weight synchronization (Refit)**: IPC and collective communication mechanisms for updating generation workers with trained policy weights without restarting the engine.
- **Async generation**: HTTP server endpoints for multi-turn environments and background trajectory generation.
- **Optimization features**: FP8 quantization, PagedAttention KV caching, and prefix caching support.

The main entry point is the `VllmGeneration` class in `nemo_rl/models/generation/vllm/vllm_generation.py`, which manages worker groups and coordinates generation requests.

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:50-101](), [nemo_rl/models/generation/vllm/vllm_worker.py:1-48]()

## Architecture

### Component Structure

```mermaid
graph TB
    subgraph "Generation Layer"
        VG["VllmGeneration"]
        WG["RayWorkerGroup"]
    end
    
    subgraph "Worker Types"
        SYNC["VllmGenerationWorkerImpl<br/>Synchronous Engine"]
        ASYNC["VllmAsyncGenerationWorkerImpl<br/>Async Engine + HTTP"]
    end
    
    subgraph "vLLM Engine Integration"
        BASE["BaseVllmGenerationWorker<br/>Shared Configuration"]
        EXT["VllmInternalWorkerExtension<br/>Weight Updates + IPC"]
        ENGINE["vLLM LLM/AsyncLLM<br/>Inference Engine"]
    end
    
    subgraph "Parallelism Support"
        TP["Tensor Parallel<br/>tensor_parallel_size"]
        PP["Pipeline Parallel<br/>pipeline_parallel_size"]
        EP["Expert Parallel<br/>expert_parallel_size"]
        DP["Data Parallel<br/>Computed from world_size"]
    end
    
    subgraph "Weight Synchronization"
        IPC_ZMQ["IPC via ZMQ<br/>Colocated Mode"]
        COLLECTIVE["NCCL Collective<br/>Non-Colocated Mode"]
    end
    
    VG --> WG
    WG --> SYNC
    WG --> ASYNC
    
    SYNC --> BASE
    ASYNC --> BASE
    
    BASE --> ENGINE
    ENGINE --> EXT
    
    BASE --> TP
    BASE --> PP
    BASE --> EP
    BASE --> DP
    
    EXT --> IPC_ZMQ
    EXT --> COLLECTIVE
```

**Diagram: vLLM Integration Architecture**

The architecture consists of four layers:

1.  **Generation Layer**: `VllmGeneration` class manages the overall lifecycle, coordinating with `RayWorkerGroup` for distributed execution [nemo_rl/models/generation/vllm/vllm_generation.py:80-113]().
2.  **Worker Types**: Two worker implementations (`VllmGenerationWorkerImpl` for sync, `VllmAsyncGenerationWorkerImpl` for async) handle different generation modes [nemo_rl/models/generation/vllm/vllm_worker.py:329-335](), [nemo_rl/models/generation/vllm/vllm_worker_async.py:158-167]().
3.  **vLLM Engine Integration**: `BaseVllmGenerationWorker` provides shared configuration, while `VllmInternalWorkerExtension` enables weight updates via ZMQ or NCCL [nemo_rl/models/generation/vllm/vllm_worker.py:59-160](), [nemo_rl/models/generation/vllm/vllm_backend.py:51-60]().
4.  **Infrastructure**: Parallelism strategies and weight synchronization mechanisms using `StatelessProcessGroup` [nemo_rl/models/generation/vllm/vllm_backend.py:61-70]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:80-113](), [nemo_rl/models/generation/vllm/vllm_worker.py:59-160](), [nemo_rl/models/generation/vllm/vllm_backend.py:51-81]()

### Worker Initialization Flow

```mermaid
sequenceDiagram
    participant VC as RayVirtualCluster
    participant VG as VllmGeneration
    participant WG as RayWorkerGroup
    participant VW as VllmGenerationWorkerImpl
    participant VLLM as vLLM Engine
    
    VC->>VG: __init__(cluster, config)
    VG->>VG: Validate config<br/>(top_k, top_p thresholds)
    VG->>VG: Calculate parallelism<br/>(dp_size, tp_size, pp_size)
    
    VG->>WG: Create RayWorkerGroup<br/>(cluster, builder)
    
    WG->>VW: Initialize workers<br/>(bundle_indices)
    
    VW->>VW: configure_worker()<br/>(compute seed, env_vars)
    VW->>VW: _apply_vllm_patches()
    
    VW->>VLLM: Create LLM/AsyncLLM<br/>(model, tp_size, pp_size)
    VLLM-->>VW: Engine ready
    
    VW->>VW: maybe_init_zmq()<br/>(if colocated)
    
    VW-->>WG: Worker initialized
    WG-->>VG: Worker group ready
```

**Diagram: Worker Initialization Sequence**

The initialization process:

1.  **Configuration Validation**: `VllmGeneration.__init__` validates sampling parameters (top_k/top_p thresholds) and computes parallelism dimensions [nemo_rl/models/generation/vllm/vllm_generation.py:102-147]().
2.  **Worker Creation**: `RayWorkerGroup` initializes workers using computed bundle indices and a specific `VLLM_EXECUTABLE` [nemo_rl/distributed/ray_actor_environment_registry.py:20-32]().
3.  **vLLM Engine Setup**: Each worker applies necessary patches via `_apply_vllm_patches`, creates the engine with parallelism settings, and initializes IPC sockets if in colocated mode [nemo_rl/models/generation/vllm/vllm_worker.py:38-42](), [nemo_rl/models/generation/vllm/vllm_backend.py:82-97]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:102-147](), [nemo_rl/models/generation/vllm/vllm_worker.py:68-160](), [nemo_rl/distributed/ray_actor_environment_registry.py:20-32]()

## Worker Configuration

### Static Configuration Method

The `configure_worker` static method in `BaseVllmGenerationWorker` determines resource allocation and environment setup:

```python
# From nemo_rl/models/generation/vllm/vllm_worker.py:68-160
@staticmethod
def configure_worker(num_gpus, bundle_indices):
    resources = {"num_gpus": num_gpus}
    init_kwargs = {}
    env_vars = {}
    
    # Seed computation for reproducibility
    # node_idx * 1024 + bundle_id
    
    # VLLM_CACHE_ROOT is unique per seed to avoid multi-process contention
    # VLLM_PORT is assigned deterministically based on engine index
```

Key decisions:

-   **Seed Generation**: Each worker receives a unique seed based on `node_idx * 1024 + bundle_id` to ensure reproducible generation across parallel workers [nemo_rl/models/generation/vllm/vllm_worker.py:158-163]().
-   **GPU Assignment**: For parallel workers (TP/PP), `num_gpus` is set to 0 in Ray resources, and `RAY_EXPERIMENTAL_NOSET_CUDA_VISIBLE_DEVICES` is set to 1, allowing vLLM to manage GPU assignment internally [nemo_rl/models/generation/vllm/vllm_worker.py:144-148]().
-   **Port Management**: vLLM engines are given deterministic starting ports via `VLLM_PORT` based on `DEFAULT_VLLM_PORT_RANGE_LOW` to avoid collisions during rendezvous [nemo_rl/models/generation/vllm/vllm_worker.py:126-135]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_worker.py:68-160]()

### Prefix Caching

Prefix caching is automatically enabled for hardware with compute capability 8.0 or higher (Ampere and newer), unless explicitly overridden in the configuration [nemo_rl/models/generation/vllm/vllm_worker.py:51-55]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_worker.py:51-55](), [tests/unit/models/generation/test_vllm_generation.py:192-211]()

## Parallelism Strategies

### Parallelism Dimensions

vLLM supports multiple parallelism dimensions configured via `vllm_cfg`:

```yaml
vllm_cfg:
  tensor_parallel_size: 2      # TP: Shard model weights across GPUs
  pipeline_parallel_size: 1    # PP: Split model layers across GPUs
  expert_parallel_size: 1      # EP: Shard MoE experts (must be multiple of TP)
```

The relationship between dimensions is validated in `VllmGeneration.__init__`. For example, `expert_parallel_size` must be a multiple of `tensor_parallel_size` because vLLM implements EP as DP \* TP internally [nemo_rl/models/generation/vllm/vllm_generation.py:123-134]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:105-134]()

### Sharding Annotation

`VllmGeneration` creates a `NamedSharding` with layout `[DP, PP, TP]`:

```python
# From nemo_rl/models/generation/vllm/vllm_generation.py:164-168
self.sharding_annotations = NamedSharding(
    layout=np.arange(cluster.world_size()).reshape(
        self.dp_size, self.pp_size, self.tp_size
    ),
)
```

This sharding annotation is used to distribute data across workers and replicate along parallelism axes during generation [nemo_rl/models/generation/vllm/vllm_generation.py:164-168]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:164-168]()

## Weight Synchronization (Refit)

The refit process updates generation weights from the training policy. It supports two paths:

1.  **IPC Path (Colocated)**: Uses CUDA IPC handles streamed via ZMQ for zero-copy transfer when training and generation workers share the same node [nemo_rl/models/generation/vllm/vllm_backend.py:78-97]().
2.  **Collective Path (Non-Colocated)**: Uses NCCL broadcast via `StatelessProcessGroup` for cross-node synchronization [nemo_rl/models/generation/vllm/vllm_backend.py:52-70]().

### FP8 KV Cache Support

When using FP8 KV caches, the refit process includes a specialized step `_maybe_process_fp8_kv_cache` to handle static scales after weights are loaded [nemo_rl/models/generation/vllm/vllm_backend.py:107-137]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_backend.py:52-137]()

## Asynchronous Generation and HTTP API

### Async Engine

The `VllmAsyncGenerationWorkerImpl` utilizes vLLM's `AsyncLLMEngine`. It can optionally expose a FastAPI HTTP server providing OpenAI-compatible endpoints (`/v1/chat/completions`) [nemo_rl/models/generation/vllm/vllm_worker_async.py:158-167]().

### Monotonic Token Preservation

In multi-turn RL training (e.g., NeMo Gym), re-tokenizing previous turns can lead to off-policy data if the chat template tokenization doesn't match the model's original output tokens. The `replace_prefix_tokens` function fixes this by splicing the exact prior model tokens up to the EOS token with the new template tokens [nemo_rl/models/generation/vllm/openai_server_utils.py:1-10](), [nemo_rl/models/generation/vllm/vllm_worker_async.py:56]().

**Sources**: [nemo_rl/models/generation/vllm/openai_server_utils.py:1-10](), [nemo_rl/models/generation/vllm/vllm_worker_async.py:56]()

## Custom vLLM Builds

NeMo RL provides a utility script `tools/build-custom-vllm.sh` to build and link a local vLLM clone. This is useful for applying custom patches or using specific vLLM versions not yet available in official releases.

The script performs the following:
1.  Clones vLLM and checks out a specific ref [tools/build-custom-vllm.sh:23-55]().
2.  Uses `uv` to manage a hermetic build environment [tools/build-custom-vllm.sh:57-62]().
3.  Patches vLLM requirements to use the existing PyTorch version [tools/build-custom-vllm.sh:72]().
4.  Updates the local `pyproject.toml` to point the `vllm` dependency to the local clone in `3rdparty/vllm` [tools/build-custom-vllm.sh:87-158]().

**Sources**: [tools/build-custom-vllm.sh:1-179]()

---

