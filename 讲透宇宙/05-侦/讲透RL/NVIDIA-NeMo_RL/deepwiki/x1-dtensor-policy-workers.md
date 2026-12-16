<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · extra page DTensor Policy Workers · fetched 2026-11-13 -->

# DTensor Policy Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/recipes/llm/grpo-glm47-flash-4n8g-automodel.yaml](examples/configs/recipes/llm/grpo-glm47-flash-4n8g-automodel.yaml)
- [examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-2n8g-automodel-ep16.yaml](examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-2n8g-automodel-ep16.yaml)
- [examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.yaml](examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-automodel-ep16.yaml](examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-automodel-ep16.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-megatron-ep16.yaml](examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-megatron-ep16.yaml)
- [nemo_rl/models/automodel/checkpoint.py](nemo_rl/models/automodel/checkpoint.py)
- [nemo_rl/models/automodel/data.py](nemo_rl/models/automodel/data.py)
- [nemo_rl/models/automodel/setup.py](nemo_rl/models/automodel/setup.py)
- [nemo_rl/models/automodel/train.py](nemo_rl/models/automodel/train.py)
- [nemo_rl/models/dtensor/parallelize.py](nemo_rl/models/dtensor/parallelize.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker.py](nemo_rl/models/policy/workers/dtensor_policy_worker.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py](nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)
- [nemo_rl/utils/native_checkpoint.py](nemo_rl/utils/native_checkpoint.py)
- [tests/test_suites/llm/grpo-glm47-flash-4n8g-automodel.sh](tests/test_suites/llm/grpo-glm47-flash-4n8g-automodel.sh)
- [tests/test_suites/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.sh](tests/test_suites/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.sh)
- [tests/unit/models/automodel/test_automodel_data.py](tests/unit/models/automodel/test_automodel_data.py)
- [tests/unit/models/automodel/test_automodel_setup.py](tests/unit/models/automodel/test_automodel_setup.py)
- [tests/unit/models/automodel/test_automodel_train.py](tests/unit/models/automodel/test_automodel_train.py)
- [tests/unit/models/automodel/test_logprob_memory.py](tests/unit/models/automodel/test_logprob_memory.py)
- [tests/unit/models/dtensor/test_parallelize.py](tests/unit/models/dtensor/test_parallelize.py)
- [tests/unit/models/policy/test_dtensor_worker.py](tests/unit/models/policy/test_dtensor_worker.py)
- [tests/unit/models/policy/test_policy_validation.py](tests/unit/models/policy/test_policy_validation.py)
- [tests/unit/utils/test_native_checkpoint.py](tests/unit/utils/test_native_checkpoint.py)

</details>



This page details the DTensor backend implementation for policy training in NeMo RL, which uses PyTorch's FSDP2 (Fully Sharded Data Parallel 2) with tensor, context, and sequence parallelism for models under 70B parameters.

For information about the alternative Megatron backend for larger models, see [Megatron Policy Workers](#3.5.2). For the high-level policy abstraction, see [Policy Abstraction and Lifecycle](#3.3). For backend selection criteria, see [Training Backends](#3.5).

## Overview

DTensor Policy Workers provide a PyTorch-native distributed training implementation that leverages:

- **FSDP2**: Next-generation fully sharded data parallelism for memory-efficient training via `fully_shard` [nemo_rl/models/dtensor/parallelize.py:30]().
- **Tensor Parallelism (TP)**: Sharding model layers across GPUs using `parallelize_module` [nemo_rl/models/dtensor/parallelize.py:38]().
- **Context Parallelism (CP)**: Distributing sequence contexts across GPUs using `create_context_parallel_ctx` [nemo_automodel/components/distributed/cp_utils.py:24-26]().
- **Sequence Parallelism (SP)**: Additional sequence-level sharding for memory reduction via `SequenceParallel` styles [nemo_rl/models/dtensor/parallelize.py:37]().
- **Direct HuggingFace Integration**: Loads models directly from HuggingFace checkpoints using `AutoModelForCausalLM` or `AutoModelForImageTextToText` [nemo_rl/models/policy/utils.py:181-185]().

The DTensor backend is implemented in two versions:
- **V1** (`DTensorPolicyWorker`): Base implementation for standard training [nemo_rl/models/policy/workers/dtensor_policy_worker.py:191]().
- **V2** (`DTensorPolicyWorkerV2`): Enhanced version with LoRA support and integration with the `nemo_automodel` backend [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:200]().

**Typical Use Cases:**
- Models < 70B parameters (e.g., Llama-3.1-8B, Qwen2.5-32B) [tests/test_suites/release.txt:9-12]().
- Sequence lengths ≤ 32k tokens.
- Research prototyping with native PyTorch.
- Quick iteration without checkpoint conversion overhead.

Sources: [nemo_rl/models/policy/lm_policy.py:84-133](), [nemo_rl/models/dtensor/parallelize.py:15-41](), [nemo_rl/models/policy/workers/dtensor_policy_worker.py:191](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:200](), [tests/test_suites/release.txt:9-12](), [nemo_automodel/components/distributed/cp_utils.py:24-26]()

---

## Architecture Overview

### Worker Selection and Initialization

The `Policy` class in `lm_policy.py` acts as the entry point for backend selection.

Title: DTensor Worker Selection Logic
```mermaid
graph TB
    subgraph "Policy Creation"
        PolicyInit["Policy.__init__()<br/>(nemo_rl/models/policy/lm_policy.py)"]
        CheckConfig["Check Configuration"]
    end
    
    subgraph "Worker Class Selection"
        CheckMegatron{"megatron_cfg.enabled?"}
        CheckDTensor{"dtensor_cfg.enabled?"}
        CheckV2{"dtensor_cfg._v2?"}
        V1Worker["DTensorPolicyWorkerImpl<br/>(nemo_rl/models/policy/workers/dtensor_policy_worker.py)"]
        V2Worker["DTensorPolicyWorkerV2Impl<br/>(nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)"]
        MegatronWorker["MegatronPolicyWorker"]
    end
    
    subgraph "Ray Infrastructure"
        BuildWorker["RayWorkerBuilder<br/>(nemo_rl/distributed/worker_groups.py)"]
        WorkerGroup["RayWorkerGroup"]
        Registry["ACTOR_ENVIRONMENT_REGISTRY<br/>(nemo_rl/distributed/ray_actor_environment_registry.py)"]
    end
    
    PolicyInit --> CheckConfig
    CheckConfig --> CheckMegatron
    CheckMegatron -->|Yes| MegatronWorker
    CheckMegatron -->|No| CheckDTensor
    CheckDTensor -->|Yes| CheckV2
    CheckDTensor -->|No| Error["ValueError"]
    CheckV2 -->|True| V2Worker
    CheckV2 -->|False| V1Worker
    
    V1Worker --> BuildWorker
    V2Worker --> BuildWorker
    BuildWorker --> WorkerGroup
    V1Worker -.->|Uses FSDP Env| Registry
    V2Worker -.->|Uses AUTOMODEL Env| Registry
```

**Worker Class Resolution**

The `Policy` class determines which worker to instantiate based on configuration flags [nemo_rl/models/policy/lm_policy.py:86-133]():

| Configuration | Worker Class | Python Executable |
|--------------|--------------|-------------|
| `dtensor_cfg._v2=False` | `DTensorPolicyWorker` | `PY_EXECUTABLES.FSDP` |
| `dtensor_cfg._v2=True` | `DTensorPolicyWorkerV2` | `PY_EXECUTABLES.AUTOMODEL` |
| `megatron_cfg.enabled=True` | `MegatronPolicyWorker` | `PY_EXECUTABLES.MCORE` |

Sources: [nemo_rl/models/policy/lm_policy.py:84-133](), [nemo_rl/distributed/ray_actor_environment_registry.py:30-36]()

---

### Parallelism Layout and Sharding

DTensor workers utilize a multi-dimensional `DeviceMesh` for sharding.

Title: Parallelism Sharding Structure
```mermaid
graph TB
    subgraph "Device Mesh Construction"
        Mesh["create_device_mesh<br/>(nemo_automodel/components/distributed/mesh_utils.py)"]
        Layout["4D Array: [PP, DP, CP, TP]"]
    end
    
    subgraph "DTensor Configuration"
        Config["dtensor_cfg"]
        TPSize["tensor_parallel_size"]
        CPSize["context_parallel_size"]
        PPSize["PP = 1 (Fixed for DTensor)"]
    end
    
    subgraph "Resource Allocation"
        WorldSize["cluster.world_size()"]
        ModelParallel["model_parallel_size =<br/>pp * cp * tp"]
        ValidDP["DP = world_size / model_parallel"]
    end
    
    Config --> TPSize
    Config --> CPSize
    TPSize --> TP[TP Dimension]
    CPSize --> CP[CP Dimension]
    PPSize --> PP[PP Dimension]
    
    WorldSize --> ModelParallel
    ModelParallel --> ValidDP
    ValidDP --> DP[DP Dimension]
    
    PP --> Layout
    DP --> Layout
    CP --> Layout
    TP --> Layout
    Layout --> Mesh
```

**Sharding Constraints:**

DTensor workers always use `pp_size=1` (no pipeline parallelism) [nemo_rl/models/policy/lm_policy.py:82](). The world size must be evenly divisible by `CP * TP`, otherwise configuration fails [nemo_rl/models/policy/lm_policy.py:157-160](). Validation ensures `world_size = DP * PP * CP * TP` where `DP >= 1` [tests/unit/models/policy/test_policy_validation.py:167-184]().

Sources: [nemo_rl/models/policy/lm_policy.py:81-187](), [nemo_automodel/components/distributed/mesh_utils.py:31](), [tests/unit/models/policy/test_policy_validation.py:167-184]()

---

## Worker Versions: V1 vs V2

### Version Comparison

| Feature | DTensorPolicyWorker (V1) | DTensorPolicyWorkerV2 (V2) |
|---------|-------------------------|---------------------------|
| **Core Library** | PyTorch FSDP2 / DTensor | `nemo_automodel` |
| **LoRA Training** | Not Supported [nemo_rl/models/policy/lm_policy.py:138-141]() | Supported via `LinearLoRA` [nemo_automodel/components/_peft/lora.py:23]() |
| **MoE Support** | Limited | Enhanced via `DeepEP` and `update_moe_gate_bias` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:79-98]() |
| **Data Handling** | Native `BatchedDataDict` | `ProcessedMicrobatch` [nemo_rl/models/automodel/data.py]() |
| **Checkpointing** | `ModelState` / `OptimizerState` [nemo_rl/utils/native_checkpoint.py]() | `AutomodelCheckpointManager` [nemo_rl/models/automodel/checkpoint.py]() |

### LoRA Implementation (V2 Only)

V2 workers utilize `nemo_automodel` components to inject LoRA adapters. Weights are merged during generation backend refits using `_maybe_merge_lora_weight` which handles scaling via `alpha / dim` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:117-151]().

Sources: [nemo_automodel/components/_peft/lora.py:23](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:117-151](), [nemo_rl/models/policy/lm_policy.py:138-141]()

---

## Parallelism Strategies

### Tensor Parallelism (TP)

TP shards weights and activations across the `tp` dimension of the mesh. For `TP >= 4`, a batch-variant accuracy check is enforced to ensure `train_micro_batch_size == logprob_batch_size` to maintain numerical parity [nemo_rl/models/policy/lm_policy.py:161-180]().

### Context Parallelism (CP)

CP shards along the sequence dimension. When `cp_size > 1`, the system attaches hooks to attention modules to strip explicit attention masks and set `is_causal=True`, allowing SDPA to handle causal masking internally [nemo_rl/models/policy/workers/dtensor_policy_worker.py:115-133]().

### FSDP2 Parallel Plan Fallback

The system applies parallelization plans in a specific priority:
1. **Custom Plan**: Provided via `dtensor_cfg.custom_parallel_plan` [nemo_rl/models/dtensor/parallelize.py:20]().
2. **Model-Specific Plan**: Built-in plans for Llama, Qwen, Gemma3, Mistral3, etc., in `nemo_rl/models/dtensor/parallelize.py` [nemo_rl/models/dtensor/parallelize.py:170-400]().
3. **Default Plan**: Fallback to standard sharding if no specific plan matches.

Sources: [nemo_rl/models/dtensor/parallelize.py:170-400](), [nemo_rl/models/policy/workers/dtensor_policy_worker.py:115-133]()

---

## Key Workflows

### Training Loop (V2)

Title: DTensor V2 Training Data Flow
```mermaid
graph TD
    subgraph "Policy Interface"
        TrainCall["Policy.train(data, loss_fn)"]
    end
    
    subgraph "Worker Execution"
        WorkerTrain["DTensorPolicyWorkerV2Impl.train()<br/>(nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)"]
        GlobalProc["process_global_batch()<br/>(nemo_rl/models/automodel/data.py)"]
        MBIter["get_microbatch_iterator()<br/>(nemo_rl/models/automodel/data.py)"]
    end
    
    subgraph "Step Execution"
        FwdBwd["automodel_forward_backward()<br/>(nemo_rl/models/automodel/train.py)"]
        ModelFwd["model_forward()<br/>(nemo_rl/models/automodel/train.py)"]
        LossProc["LossPostProcessor<br/>(nemo_rl/models/automodel/train.py)"]
        Step["Optimizer.step()"]
    end
    
    TrainCall --> WorkerTrain
    WorkerTrain --> GlobalProc
    GlobalProc --> MBIter
    MBIter --> FwdBwd
    FwdBwd --> ModelFwd
    ModelFwd --> LossProc
    LossProc --> Step
```

**Code Reference:**
- Data processing: `process_global_batch` handles sequence sharding and multimodal data [nemo_rl/models/automodel/data.py:46]().
- Execution: `automodel_forward_backward` uses PyTorch autograd for the backward pass [nemo_rl/models/automodel/train.py:24]().
- V2 Training: Implemented in `DTensorPolicyWorkerV2Impl.train` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:530]().

Sources: [nemo_rl/models/automodel/data.py:46](), [nemo_rl/models/automodel/train.py:15-24](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:530]()

---

### Weight Synchronization (Refit)

DTensor workers stream weights to generation backends (like vLLM) via `stream_weights_via_ipc_zmq` [nemo_rl/models/policy/workers/dtensor_policy_worker.py:186]().

**Double Buffering:**
The implementation uses a "ping-pong" double buffering strategy in `stream_weights_via_ipc_zmq_impl` to overlap tensor packing/quantization with ZMQ transmission [nemo_rl/models/policy/utils.py:333-395]().

**LoRA Merging:**
For V2 workers, `dtensor_params_generator` automatically merges LoRA weights into the base weights before streaming to the inference engine to ensure the generation backend sees a single unified model [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:91-122]().

Sources: [nemo_rl/models/policy/utils.py:333-395](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:91-122]()

---

## Configuration Reference

### DTensor Config (YAML)

```yaml
policy:
  dtensor_cfg:
    enabled: true
    _v2: true                  # Use DTensorPolicyWorkerV2
    tensor_parallel_size: 2
    context_parallel_size: 1
    sequence_parallel: true
    activation_checkpointing: true
    cpu_offload: false
    lora:
      enabled: true
      dim: 32
      alpha: 32
      match_all_linear: true
```

Sources: [tests/unit/models/policy/test_dtensor_worker.py:103-124](), [nemo_rl/models/policy/lm_policy.py:86-148]()

---

## Testing and Validation

### Unit Testing
DTensor workers are validated using `RayVirtualCluster` in [tests/unit/models/policy/test_dtensor_worker.py](). Tests cover:
- **Optimizer Restoration**: Verified in `test_dtensor_prepare_for_training_restores_optimizer` [tests/unit/models/policy/test_dtensor_worker.py:41-63]().
- **V2 Preparation**: Verified in `test_dtensor_v2_prepare_for_training_restores_optimizer` [tests/unit/models/policy/test_dtensor_worker.py:41-63]().
- **MoE Support**: Verified in `test_dtensor_v2_update_moe_gate_bias_called_when_supported` [tests/unit/models/policy/test_dtensor_worker.py:41-63]().
- **Checkpointing**: Round-trip validation for `ModelState` and `OptimizerState` [nemo_rl/utils/native_checkpoint.py:34-136]().

Sources: [tests/unit/models/policy/test_dtensor_worker.py:41-63](), [nemo_rl/utils/native_checkpoint.py:34-136]()

---

