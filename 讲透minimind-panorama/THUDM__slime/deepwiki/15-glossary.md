<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 15 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)
- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



This page defines codebase-specific terms, abbreviations, and architectural concepts used within the `slime` framework. It serves as a technical reference for onboarding engineers to understand the mapping between high-level RL scaling concepts and their specific implementations in code.

## Core System Entities

The following terms describe the primary actors and data structures that drive the rollout-train loop.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Actor** | The policy model being trained (typically via PPO or GRPO). In Megatron, it is managed by `MegatronTrainRayActor`. | [slime/backends/megatron_utils/actor.py:63-63]() |
| **Critic** | The value function model used to estimate returns and reduce variance in advantage computation. | [slime/backends/megatron_utils/actor.py:123-123]() |
| **RolloutManager** | The central orchestrator for data generation. It manages a pool of SGLang engines and handles request routing. | [slime/ray/rollout.py:35-36]() |
| **SGLangEngine** | A Ray actor wrapper around an SGLang HTTP server instance, used for high-throughput inference. | [slime/backends/sglang_utils/sglang_engine.py:132-132]() |
| **Sample** | The basic unit of data, containing a prompt, generated response, logprobs, and associated rewards. | [slime/rollout/sglang_rollout.py:32-32]() |
| **RolloutBatch** | A collection of `Sample` objects generated in one rollout iteration, passed from the RolloutManager to the Trainers. | [slime/backends/megatron_utils/actor.py:39-39]() |
| **ServerGroup** | A group of homogeneous SGLang engines sharing the same configuration (e.g., TP size, worker type). | [slime/backends/sglang_utils/sglang_engine.py:132-147]() |

Sources: [slime/backends/megatron_utils/actor.py:39-123](), [slime/ray/rollout.py:35-36](), [slime/backends/sglang_utils/sglang_engine.py:132-147](), [slime/rollout/sglang_rollout.py:32-32]()

---

## Technical Jargon & Implementation Concepts

### 1. Colocated Mode (`--colocate`)
A resource optimization strategy where training (Megatron) and inference (SGLang) processes share the same physical GPUs. When enabled, `slime` automatically manages memory offloading via `offload_train` and `offload_rollout` and uses tensor-based weight updates for fast intra-node weight synchronization via shared memory pointers.
Sources: [slime/utils/arguments.py:72-101]()

### 2. Weight Backuper (`TensorBackuper`)
A system that maintains multiple versions of model parameters in host memory (CPU). This allows the system to switch between `actor`, `ref` (reference), `teacher`, `old_actor`, and rollout weights without reloading from disk, saving GPU memory by offloading inactive models.
Sources: [slime/backends/megatron_utils/actor.py:128-132]()

### 3. PD Disaggregation (Prefill-Decode)
An SGLang optimization where the "Prefill" phase (processing the prompt) and "Decode" phase (generating tokens) are handled by separate sets of GPUs to optimize throughput. In `slime`, this is managed via `ServerGroup` configurations with specific `worker_type` (`prefill` or `decode`).
Sources: [slime/backends/sglang_utils/sglang_engine.py:46-48](), [slime/backends/sglang_utils/sglang_engine.py:132-144]()

### 4. THD vs BSHD Formats
These refer to the memory layout of sequences in the Megatron backend:
*   **THD**: `[Total_tokens, Heads, Dim]`. Used for variable-length sequence packing via `PackedSeqParams` to avoid padding waste. `slime` uses this by default for RL efficiency, often combined with `allgather_cp` for DSA (Distributed Sequence Attention).
*   **BSHD**: `[Batch, SeqLen, Heads, Dim]`. Traditional padded format where every sequence in a batch is padded to the maximum length.
Sources: [slime/backends/megatron_utils/data.py:15-27](), [slime/backends/megatron_utils/data.py:107-114]()

### 5. Context Parallelism (CP) Slicing
Methods to handle sequence parallelism during training. `slice_log_prob_with_cp` splits tensors according to the CP rank to ensure each GPU only processes its assigned chunk of the sequence. `allgather_cp` (DSA mode) gathers the full sequence before attention computation.
Sources: [slime/backends/megatron_utils/actor.py:43-43](), [slime/backends/megatron_utils/loss.py:33-38]()

### 6. MBridge (Megatron-Bridge)
A specialized conversion layer that bridges Megatron-LM's distributed checkpoint format with HuggingFace-compatible formats used by SGLang. It handles parameter mapping for complex architectures.
Sources: [slime/backends/megatron_utils/actor.py:45-45]()

Sources: [slime/utils/arguments.py:72-101](), [slime/backends/megatron_utils/actor.py:43-132](), [slime/backends/megatron_utils/data.py:15-114](), [slime/backends/megatron_utils/loss.py:33-38](), [slime/backends/sglang_utils/sglang_engine.py:46-144]()

---

## Data Flow & Entity Mapping

The following diagram bridges the gap between high-level natural language concepts and specific classes/functions in the `slime` codebase.

Title: "Natural Language to Code Entity Mapping for Training and Rollout"
```mermaid
graph TD
    NL_Rollout[""Natural Language: Rollout Orchestrator""] --> Code_RolloutManager[""RolloutManager (slime.ray.rollout.RolloutManager)""]
    NL_Engine[""Natural Language: Inference Engine""] --> Code_SGLangEngine[""SGLangEngine (slime.backends.sglang_utils.sglang_engine.SGLangEngine)""]
    NL_Trainer[""Natural Language: Megatron Actor Trainer""] --> Code_Actor[""MegatronTrainRayActor (slime.backends.megatron_utils.actor.MegatronTrainRayActor)""]
    NL_DataIter[""Natural Language: Data Iterator Pipeline""] --> Code_DataIter[""DataIterator (slime.backends.megatron_utils.data.DataIterator)""]
    NL_Loss[""Natural Language: Advantage & Loss Computation""] --> Code_Loss[""compute_advantages_and_returns (slime.backends.megatron_utils.loss.compute_advantages_and_returns)""]

    Code_RolloutManager --> Code_SGLangEngine
    Code_RolloutManager --> Code_Actor
    Code_Actor --> Code_DataIter
    Code_DataIter --> Code_Loss

    subgraph "Natural Language Space"
        NL_Rollout
        NL_Engine
        NL_Trainer
        NL_DataIter
        NL_Loss
    end

    subgraph "Code Entity Space"
        Code_RolloutManager
        Code_SGLangEngine
        Code_Actor
        Code_DataIter
        Code_Loss
    end
```
Sources: [slime/ray/rollout.py:35-36](), [slime/backends/sglang_utils/sglang_engine.py:132-132](), [slime/backends/megatron_utils/actor.py:63-63](), [slime/backends/megatron_utils/data.py:167-167](), [slime/backends/megatron_utils/loss.py:48-48]()

---

## Weight Synchronization Concepts

Weight synchronization is critical in RL scaling to ensure the Rollout engines are using the latest policy.

| Term | Implementation Detail | Code Pointer |
|:---|:---|:---|
| **UpdateWeightFromTensor** | Used in `--colocate` mode. Pulls weights directly from the Ray Actor's memory. | [slime/backends/megatron_utils/actor.py:153-159]() |
| **UpdateWeightFromDistributed** | Used in distributed mode. Synchronizes weights across different GPU pools via NCCL communication. | [slime/utils/arguments.py:150-164]() |
| **UpdateWeightFromDisk** | Writes a complete HF checkpoint to a shared directory for engines to reload. | [slime/utils/arguments.py:150-164]() |

Title: "Weight Synchronization Natural Language to Code Mapping"
```mermaid
graph LR
    NL_WeightSync[""Natural Language: Weight Update Manager""] --> Code_Updater[""create_weight_updater (slime.backends.megatron_utils.actor.create_weight_updater)""]
    NL_Backuper[""Natural Language: Weight Backup Storage""] --> Code_Backuper[""TensorBackuper (slime.backends.megatron_utils.actor.TensorBackuper)""]
    NL_RolloutServer[""Natural Language: Rollout Engine Loader""] --> Code_Engine[""SGLangEngine (slime.backends.sglang_utils.sglang_engine.SGLangEngine)""]

    Code_Backuper --> Code_Updater
    Code_Updater --> Code_Engine

    subgraph "Natural Language Space"
        NL_WeightSync
        NL_Backuper
        NL_RolloutServer
    end

    subgraph "Code Entity Space"
        Code_Updater
        Code_Backuper
        Code_Engine
    end
```
Sources: [slime/backends/megatron_utils/actor.py:128-159](), [slime/utils/arguments.py:150-164](), [slime/backends/sglang_utils/sglang_engine.py:132-132]()

---

## Abbreviations Summary

*   **CP**: Context Parallelism (Megatron-LM feature for long sequences, handled in `slime` via `slice_log_prob_with_cp` and `allgather_cp` modes). [slime/backends/megatron_utils/actor.py:115-116]()
*   **TP**: Tensor Parallelism. [slime/backends/megatron_utils/actor.py:115-115]()
*   **DP**: Data Parallelism. [slime/backends/megatron_utils/actor.py:115-115]()
*   **EP**: Expert Parallelism (for MoE models). [slime/utils/arguments.py:40-43]()
*   **GAE**: Generalized Advantage Estimation. [slime/backends/megatron_utils/loss.py:48-48]()
*   **GRPO**: Group Relative Policy Optimization. [slime/backends/megatron_utils/loss.py:24-24]()
*   **REINFORCE++**: An RL algorithm variant supported in the loss computation. [slime/backends/megatron_utils/loss.py:26-26]()
*   **NSA**: Non-Sequential Attention (SGLang optimization for long context). [docker/patch/latest/sglang.patch:24-25]()
*   **QAT**: Quantization Aware Training (specifically INT4 QAT support for Megatron models). [slime/utils/arguments.py:140-148]()
*   **MLA**: Multi-head Latent Attention (architecture used in DeepSeek/GLM5). [docker/patch/latest/sglang.patch:24-25]()
*   **MTP**: Multi-Token Prediction (supported via Megatron and SGLang). [slime/backends/megatron_utils/actor.py:63-71]()
*   **VLM**: Vision Language Model (supported via `multimodal_train_inputs`). [slime/backends/megatron_utils/data.py:152-152]()
*   **OPSM**: Off-Policy Sequence Masking (A technique to handle distribution shift in RL). [slime/utils/ppo_utils.py:21-21]()
*   **CISPO**: Conservative Importance Sampling Policy Optimization (mini-batch RL loss variant). [slime/utils/ppo_utils.py:19-20]()
*   **GDN**: Gated Delta Net (Hybrid attention layer used in Qwen linear-attention layers). [slime/utils/arguments.py:121-125]()
*   **OPD**: On-Policy Distillation. A mechanism to distill knowledge from a teacher model during RL. [slime/backends/megatron_utils/actor.py:70-70]()

Sources: [slime/backends/megatron_utils/actor.py:63-116](), [slime/backends/megatron_utils/loss.py:24-48](), [slime/utils/arguments.py:40-148](), [slime/utils/ppo_utils.py:19-21](), [slime/backends/megatron_utils/data.py:152-152](), [docker/patch/latest/sglang.patch:24-25]()