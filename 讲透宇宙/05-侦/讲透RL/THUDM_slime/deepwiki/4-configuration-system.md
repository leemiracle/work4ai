<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 4 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)

</details>



The Configuration System consolidates configuration options from three distinct sources: Megatron-LM training arguments, SGLang inference engine arguments, and SLIME-specific RL training parameters. This system serves as cyclical truth for runtime configuration across training orchestration, rollout generation, and data management subsystems.

---

## 4.1 Argument System Overview

The argument parsing architecture follows a three-tier design: base Megatron-LM arguments, SGLang arguments prefixed for namespacing, and SLIME-specific cluster, algorithm, and data arguments. These are unified through `get_slime_extra_args_provider()` [slime/utils/arguments.py:36](), which returns a builder function appending all custom argument groups to the parser.

```mermaid
graph TB
    subgraph ConfigSources["Configuration Sources"]
        MegatronArgs["Megatron Args<br/>--tensor-model-parallel-size<br/>--pipeline-model-parallel-size"]
        SGLangArgs["SGLang Args<br/>sglang_parse_args() [slime/backends/sglang_utils/arguments.py:11]"]
        SlimeArgs["Slime Args<br/>--colocate, --offload<br/>--rollout-batch-size"]
    end
    
    subgraph Provider["Argument Provider Layer"]
        GetProvider["get_slime_extra_args_provider() [slime/utils/arguments.py:36]"]
        AddSlime["add_slime_arguments() [slime/utils/arguments.py:37]"]
        ResetArg["reset_arg() [slime/utils/arguments.py:20]"]
    end
    
    subgraph Components["Runtime Actors"]
        TrainActor["MegatronTrainRayActor.init() [slime/backends/megatron_utils/actor.py:64]"]
        RolloutMgr["RolloutManager Ray Actor [slime/ray/rollout.py:36]"]
    end
    
    MegatronArgs --> ResetArg
    SGLangArgs --> AddSlime
    SlimeArgs --> AddSlime
    ResetArg --> GetProvider
    AddSlime --> GetProvider
    GetProvider --> TrainActor
    GetProvider --> RolloutMgr
```
*Figure 4.1: Three-tier argument parsing and flow into system actors.*

For details on the three-tier argument parsing system, validation logic, and argument merging, see [Argument System Overview](#4.1).

Sources: [slime/utils/arguments.py:1-106](), [slime/backends/sglang_utils/arguments.py:1](), [slime/backends/megatron_utils/actor.py:64](), [slime/ray/rollout.py:36]()

---

## 4.2 Cluster and Resource Configuration

Resource allocation for distributed actors, critics, and rollout engines is managed via Ray placement groups and command-line flags such as `--actor-num-nodes`, `--actor-num-gpus-per-node`, and `--rollout-num-gpus` [slime/utils/arguments.py:40-44](). Colocated mode (`--colocate`) allows training actors and inference engines to share physical GPUs by automatically enabling CPU offloading (`--offload-train`, `--offload-rollout`) during alternating execution phases [slime/utils/arguments.py:72-100]().

```mermaid
graph LR
    subgraph CLI["Cluster Parameters"]
        ActorNodes["--actor-num-nodes [slime/utils/arguments.py:40]"]
        RolloutGPUs["--rollout-num-gpus [slime/utils/arguments.py:46]"]
        Colocate["--colocate [slime/utils/arguments.py:72]"]
    end
    
    subgraph Allocation["Resource Management"]
        RayPG["Ray PlacementGroup"]
        TrainActor["MegatronTrainRayActor [slime/backends/megatron_utils/actor.py:62]"]
        SGLActor["SGLangEngine [slime/backends/sglang_utils/sglang_engine.py:132]"]
    end
    
    ActorNodes --> RayPG
    RolloutGPUs --> RayPG
    Colocate --> TrainActor
    Colocate --> SGLActor
```
*Figure 4.2: Cluster resource allocation and colocation mapping.*

For details on resource allocation, colocated mode execution, and multi-node deployment topologies, see [Cluster and Resource Configuration](#4.2).

Sources: [slime/utils/arguments.py:38-105](), [slime/backends/megatron_utils/actor.py:62](), [slime/backends/sglang_utils/sglang_engine.py:132]()

---

## 4.3 Training Backend Configuration

The training backend configuration wraps Megatron-LM parameters, controlling tensor, pipeline, and context parallelism, activation recomputation, and checkpoint management. Role-based overrides for actors and critics are supported via configuration paths which inject specific parameter updates into the training backend.

| Parameter Category | Key Arguments | Target Code Entity |
|---|---|---|
| Parallelism | `--tensor-model-parallel-size`, `--pipeline-model-parallel-size` | `mpu` [slime/backends/megatron_utils/actor.py:11]() |
| Weight Sync | `--update-weight-mode`, `--update-weight-transport` | `TensorBackuper` [slime/backends/megatron_utils/actor.py:41]() |
| Checkpointing | `--load`, `--save`, `--ckpt-step` | `load_checkpoint` [slime/backends/megatron_utils/actor.py:42]() |

For details on Megatron-specific parameters, parallelism strategies, and role-based overrides, see [Training Backend Configuration](#4.3).

Sources: [slime/utils/arguments.py:1-165](), [slime/backends/megatron_utils/actor.py:11](), [slime/backends/megatron_utils/actor.py:41](), [slime/backends/megatron_utils/actor.py:42]()

---

## 4.4 Rollout and SGLang Configuration

Rollout generation relies on SGLang integration, configured via command-line arguments and multi-model deployments. Sampling controls such as `--rollout-temperature` and `--rollout-top-p` dictate generation behaviors, while top-p token tracking handles custom sampling parameter requirements [slime/rollout/sglang_rollout.py:99-112]().

```mermaid
graph TB
    subgraph SGLangConfig["Rollout Configuration"]
        GenArgs["--rollout-temperature<br/>--rollout-top-p"]
    end
    
    subgraph Execution["Rollout Subsystem"]
        RM["RolloutManager [slime/ray/rollout.py:36]"]
        Engine["SGLangEngine [slime/backends/sglang_utils/sglang_engine.py:132]"]
        State["GenerateState [slime/rollout/sglang_rollout.py:84]"]
    end
    
    GenArgs --> State
    State --> Engine
    RM --> Engine
```
*Figure 4.3: SGLang rollout configuration and generation state integration.*

For details on SGLang configuration, server groups, router settings, and external rollout engines, see [Rollout and SGLang Configuration](#4.4).

Sources: [slime/utils/arguments.py:1-165](), [slime/ray/rollout.py:36-151](), [slime/rollout/sglang_rollout.py:84-112](), [slime/backends/sglang_utils/sglang_engine.py:132]()

---

## 4.5 RL Algorithm Configuration

The RL algorithm configuration governs policy optimization strategies including GRPO, PPO, and REINFORCE++. Parameters such as advantage estimation configurations and clipping thresholds define objective function properties handled by policy utilities and loss computation modules [slime/backends/megatron_utils/actor.py:47-53]().

| Argument Category | Key Parameters | Target Code Entity |
|---|---|---|
| Advantage Estimation | `--advantage-estimator` | `compute_advantages_and_returns` [slime/backends/megatron_utils/actor.py:48]() |
| Policy Loss & KL | `--kl-coef`, `--eps-clip` | `get_log_probs_and_entropy` [slime/backends/megatron_utils/actor.py:51]() |

For details on algorithm selection, hyperparameters, and advantage estimation methods, see [RL Algorithm Configuration](#4.5).

Sources: [slime/utils/arguments.py:1-165](), [slime/backends/megatron_utils/actor.py:47-53]()

---

## 4.6 Data and Generation Configuration

Data management arguments specify dataset paths, prompt schema key mappings, and dynamic batching controls. The data iterators and processing routines consume these parameters to format batches for sequence packing and context parallel processing.

```mermaid
graph LR
    subgraph DataArgs["Data Arguments"]
        PromptData["Dataset Paths"]
        InputKey["Input/Label Keys"]
    end
    
    subgraph Pipeline["Data Processing"]
        State["GenerateState [slime/rollout/sglang_rollout.py:84]"]
        Iterator["DataIterator [slime/backends/megatron_utils/actor.py:44]"]
        BatchBuilder["BatchBuilder [slime/ray/rollout.py:129]"]
    end
    
    PromptData --> Iterator
    InputKey --> Iterator
    State --> BatchBuilder
```
*Figure 4.4: Data configuration and micro-batch construction pipeline.*

For details on data format settings, sampling parameters, dynamic batching, and generation control arguments, see [Data and Generation Configuration](#4.6).

Sources: [slime/utils/arguments.py:1-165](), [slime/backends/megatron_utils/actor.py:44](), [slime/ray/rollout.py:129](), [slime/rollout/sglang_rollout.py:84]()

---

