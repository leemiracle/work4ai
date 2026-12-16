<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · extra page Megatron Policy Workers · fetched 2026-11-13 -->

# Megatron Policy Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [nemo_rl/models/megatron/community_import.py](nemo_rl/models/megatron/community_import.py)
- [nemo_rl/models/megatron/draft/eagle.py](nemo_rl/models/megatron/draft/eagle.py)
- [nemo_rl/models/megatron/draft/hidden_capture.py](nemo_rl/models/megatron/draft/hidden_capture.py)
- [nemo_rl/models/megatron/draft/utils.py](nemo_rl/models/megatron/draft/utils.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [nemo_rl/models/value/workers/megatron_value_worker.py](nemo_rl/models/value/workers/megatron_value_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/generation/test_vllm_spec_decode_clamp.py](tests/unit/models/generation/test_vllm_spec_decode_clamp.py)
- [tests/unit/models/megatron/test_draft_grad_norm_group.py](tests/unit/models/megatron/test_draft_grad_norm_group.py)
- [tests/unit/models/megatron/test_eagle_qkv_layout.py](tests/unit/models/megatron/test_eagle_qkv_layout.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This page documents the `MegatronPolicyWorker` implementation, which provides the Megatron Core training backend for NeMo RL. This backend is designed for models exceeding 70B parameters or requiring sequences longer than 32k tokens, leveraging 6D parallelism (Tensor, Pipeline, Context, Sequence, Expert, Data Parallel) through integration with Megatron-LM and `megatron-bridge`. It also supports advanced features like Mixture of Experts (MoE) and speculative decoding with Eagle3 draft models.

For information about the DTensor backend (suitable for models <70B parameters), see [DTensor Policy Workers](). For general backend selection criteria and configuration, see [Training Backends]().

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:100-127](), [nemo_rl/models/policy/lm_policy.py:107-123]()

---

## Architecture Overview

The Megatron Policy Worker is a Ray remote actor that implements both `AbstractPolicyWorker` and `ColocatablePolicyInterface`. It acts as a bridge between NeMo RL algorithms and the Megatron-LM ecosystem, utilizing `megatron-bridge` for model initialization and checkpoint management.

### System to Code Entity Mapping

The following diagram bridges the high-level system components to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "NeMo RL Worker (MegatronPolicyWorkerImpl)"
        Worker["MegatronPolicyWorkerImpl<br/>[megatron_policy_worker.py]"]
        
        subgraph "Training Logic"
            TrainFn["train()<br/>calls megatron_forward_backward"]
            LogprobFn["get_logprobs()<br/>uses LogprobsPostProcessor"]
        end
        
        subgraph "Weight Management"
            Refit["refit_weights()<br/>uses packed_broadcast_producer"]
            RefSwap["use_reference_model()<br/>swaps CUDA/CPU state_dicts"]
        end
    end
    
    subgraph "Megatron-Bridge & Core"
        MB_Setup["setup_model_and_optimizer()<br/>[setup.py]"]
        MB_Import["handle_model_import()<br/>[setup.py]"]
        MC_Parallel["parallel_state<br/>(TP/PP/CP/EP groups)"]
    end
    
    subgraph "Data Pipeline"
        MB_Data["process_global_batch<br/>[data.py]"]
        MB_Iter["get_microbatch_iterator<br/>[data.py]"]
    end

    Worker --> MB_Setup
    Worker --> MB_Import
    Worker --> TrainFn
    Worker --> LogprobFn
    TrainFn --> MB_Data
    TrainFn --> MB_Iter
    TrainFn --> MC_Parallel
```

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/models/megatron/setup.py:71-75](), [nemo_rl/models/megatron/train.py:168-185]()

---

## Initialization and Model Setup

The initialization process handles distributed setup, model conversion from HuggingFace via `AutoBridge`, and state management.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Worker as MegatronPolicyWorker
    participant Dist as setup_distributed()
    participant Bridge as Megatron-Bridge (AutoBridge)
    participant Model as setup_model_and_optimizer()
    
    Worker->>Dist: Initialize NCCL & destroy old states
    Dist-->>Worker: torch.distributed initialized
    
    Worker->>Bridge: validate_model_paths()
    Note right of Bridge: Checks if HF model needs import
    
    alt Needs Import
        Worker->>Bridge: handle_model_import()
        Note right of Bridge: import_model_from_hf_name() conversion
    end
    
    Worker->>Model: setup_model_and_optimizer()
    Note right of Model: Creates MCore Model & ChainedOptimizer
    
    Worker->>Worker: setup_reference_model_state()
    Note right of Worker: Offloads reference weights to CPU
```

**Key Setup Functions:**
- `setup_distributed`: Ensures a clean slate by calling `destroy_parallel_state` before initializing the NCCL process group [nemo_rl/models/megatron/setup.py:153-164]().
- `handle_model_import`: Uses `AutoBridge` and `import_model_from_hf_name` to convert Hugging Face models to Megatron format on-the-fly [nemo_rl/models/megatron/setup.py:69-70](), [nemo_rl/models/megatron/community_import.py:43-74]().
- `setup_model_and_optimizer`: Initializes the Megatron model, optimizer (supporting `ChainedOptimizer`), and learning rate scheduler [nemo_rl/models/megatron/setup.py:71-75](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:40]().
- `_patch_hf_config_double_instantiation`: A patch to address issues with HuggingFace config classes that fail with Megatron's recursive instantiation, specifically for models like `Qwen3OmniMoeTalkerConfig` [nemo_rl/models/megatron/setup.py:77-125](). This ensures `__post_init__` methods handle already-instantiated nested configs correctly.

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:151-186](), [nemo_rl/models/megatron/setup.py:101-150](), [nemo_rl/models/megatron/setup.py:77-125]()

---

## Training and Inference Features

### Mixture of Experts (MoE) Support
The Megatron backend provides robust support for MoE models, including:
- **Parallelism:** Supports Expert Parallelism (`expert_model_parallel_size`) and Expert Tensor Parallelism (`expert_tensor_parallel_size`) [nemo_rl/models/policy/__init__.py:212-213]().
- **MoE Metrics:** `get_moe_metrics` aggregates expert load balancing and routing statistics [nemo_rl/models/megatron/common.py:124-144]().
- **Router Replay:** Support for replaying routing decisions during the backward pass for memory efficiency. This is controlled by `policy.router_replay.enabled` and requires the `routed_experts` field in the input data [nemo_rl/models/megatron/router_replay.py:66-67](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:100-118]().

### Speculative Decoding (Eagle3)
NeMo RL integrates Eagle3 draft models within the Megatron backend for speculative decoding.
- **Draft Model Training:** The worker can train a draft model alongside the base model using `build_draft_model` [nemo_rl/models/megatron/setup.py:81-85]().
- **Hidden Capture:** Uses `get_capture_context` to capture base model hidden states required for draft model training [nemo_rl/models/megatron/train.py:55-57]().
- **Draft Loss:** Uses `DraftLossWrapper` to compute losses specific to the speculative draft model [nemo_rl/models/megatron/train.py:37]().
- **Eagle3 Integration**: The `Eagle3DraftModel` class is specifically designed for this purpose, handling the draft model's architecture and training [nemo_rl/models/megatron/draft/eagle.py]().
- **Hidden Capture**: The `HiddenCaptureModule` and related utilities in `nemo_rl/models/megatron/draft/hidden_capture.py` are used to efficiently capture intermediate activations from the main policy model, which are then used as input for the draft model.

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:56-62](), [nemo_rl/models/megatron/train.py:163-168](), [nemo_rl/models/megatron/setup.py:81-85](), [nemo_rl/models/megatron/draft/eagle.py](), [nemo_rl/models/megatron/draft/hidden_capture.py]()

---

## Training Workflow and Data Flow

The training loop leverages Megatron's pipeline engine to handle large-scale distribution.

```mermaid
graph LR
    subgraph "Data Preparation"
        Data["BatchedDataDict<br/>(Global Batch)"]
        Shard["process_global_batch<br/>(DP Sharding)"]
        Iter["get_microbatch_iterator<br/>(PP Microbatching)"]
    end
    
    subgraph "Execution Engine"
        FwdBwd["megatron_forward_backward<br/>(Pipeline Engine)"]
        LossProc["LossPostProcessor<br/>(Metrics Aggregation)"]
    end
    
    subgraph "Optimization"
        Grad["Optimizer.zero_grad()"]
        Step["Optimizer.step()"]
    end

    Data --> Shard --> Iter
    Iter --> Grad --> FwdBwd
    FwdBwd --> LossProc
    LossProc --> Step
```

**Key Components:**
- **Pipeline Execution:** `megatron_forward_backward` manages the interleaved forward and backward passes across pipeline stages [nemo_rl/models/megatron/train.py:81-82]().
- **Post-Processors:** Classes like `LossPostProcessor`, `LogprobsPostProcessor`, and `TopkLogitsPostProcessor` handle the distributed aggregation of results from the last pipeline stage [nemo_rl/models/megatron/train.py:77-80]().
- **Logprob Computation:** `DistributedLogprob` (autograd function) computes stable log-softmax across tensor-parallel ranks [nemo_rl/distributed/model_utils.py:108-147]().
- **Model-Owned Packing:** Some models, particularly VLM wrappers from `megatron-bridge`, handle sequence packing and Context Parallel (CP) sharding internally. The `_model_self_packs_for_cp` and `_model_self_packs_mtp_loss_mask` functions detect this capability, allowing NeMo-RL to provide unpacked batches [nemo_rl/models/policy/workers/megatron_policy_worker.py:138-170]().
- **Context Parallel Input Slicing:** Models that consume full input and slice CP after embedding are identified by `_model_slices_context_parallel_inputs` [nemo_rl/models/policy/workers/megatron_policy_worker.py:172-181]().

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:242-445](), [nemo_rl/models/megatron/train.py:169-185](), [nemo_rl/distributed/model_utils.py:108-147](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:138-170](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:172-181]()

---

## Configuration

The Megatron backend is configured via the `MegatronConfig` TypedDict.

| Parameter | Type | Description |
|-----------|------|-------------|
| `tensor_model_parallel_size` | `int` | Degree of tensor parallelism [nemo_rl/models/policy/__init__.py:206](). |
| `pipeline_model_parallel_size` | `int` | Degree of pipeline parallelism [nemo_rl/models/policy/__init__.py:207](). |
| `context_parallel_size` | `int` | Degree of context parallelism for long sequences [nemo_rl/models/policy/__init__.py:214](). |
| `expert_model_parallel_size` | `int` | Degree of expert parallelism for MoE [nemo_rl/models/policy/__init__.py:212](). |
| `optimizer_cpu_offload` | `bool` | Whether to offload optimizer states to CPU memory [nemo_rl/models/policy/__init__.py:192](). |
| `empty_unused_memory_level` | `int` | Controls aggressive memory clearing [nemo_rl/models/policy/workers/megatron_policy_worker.py:68]().
| `sequence_parallel` | `bool` | Enables sequence parallelism [nemo_rl/models/policy/__init__.py:215](). |
| `gradient_accumulation_fusion` | `bool` | Enables gradient accumulation fusion [nemo_rl/models/policy/__init__.py:216](). |
| `pipeline_dtype` | `str` | Data type for pipeline communication (e.g., "bf16", "fp32") [nemo_rl/models/policy/__init__.py:217](). |
| `transformer_layer_spec` | `str` | Fully qualified name of the Transformer layer spec to use [nemo_rl/models/policy/__init__.py:218](). |
| `mamba_stack_spec` | `str` | Fully qualified name of the Mamba stack spec to use [nemo_rl/models/policy/__init__.py:219](). |
| `fp8_cfg` | `FP8Config` | Configuration for FP8 training [nemo_rl/models/policy/__init__.py:220](). |

**Sources:** [nemo_rl/models/policy/__init__.py:205-220](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:150-175]()

---

## Weight Synchronization (Refit)

When generation is not colocated, the worker uses a "refit" mechanism to stream updated weights to generation workers (like vLLM).

- **`MegatronGenerationRefitMixin`**: Provides the interface for identifying parameters to synchronize [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-54]().
- **`packed_broadcast_producer`**: Efficiently packages and broadcasts tensors from the training ranks to the generation ranks using NCCL [nemo_rl/models/policy/workers/megatron_policy_worker.py:94]().
- **Pipeline Awareness**: Weights are gathered from different pipeline stages using `broadcast_tensors_from_last_stage` and similar utilities [nemo_rl/models/megatron/pipeline_parallel.py:62-64]().
- **Offload Before/After Refit**: The `offload_before_refit` and `offload_after_refit` methods manage GPU memory by offloading model and optimizer states to CPU before and after the refit operation. This includes finalizing any async checkpoint saves to release tensor references before offloading [nemo_rl/models/policy/workers/megatron_policy_worker.py:203-210](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:212-219]().
- **Refit Tensor Size Estimation**: The `_estimate_refit_tensor_size_in_bytes` function calculates the size of tensors to be refitted, accounting for export dtype, TP size, and EP size [nemo_rl/models/policy/workers/megatron_policy_worker.py:183-190]().

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-54](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/models/megatron/pipeline_parallel.py:62-65](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:203-210](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:212-219](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:183-190]()

---

