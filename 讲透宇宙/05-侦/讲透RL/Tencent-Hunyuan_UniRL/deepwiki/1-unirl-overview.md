<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 1 UniRL Overview · fetched 2026-11-13 -->

# UniRL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



UniRL is a unified reinforcement learning (RL) post-training framework designed to optimize multimodal models across diverse domains, including image/video diffusion and autoregressive (AR) language or vision-language models. The framework provides a layered, composable architecture that allows researchers to mix and match models, algorithms, and rollout engines through a centralized configuration system [README.md:21-39]().

## Core Purpose and Design
The fundamental philosophy of UniRL is to apply a single, consistent RL post-training loop across multimodal model families:
1.  **Generate**: Sample completions or images from the current policy.
2.  **Score**: Evaluate samples using reward models or rule-based scorers.
3.  **Advantage**: Compute relative performance (e.g., via group-relative advantage).
4.  **Update**: Optimize the policy using specialized RL algorithms.
5.  **Sync**: Synchronize updated weights back to rollout workers for the next iteration [README.md:23-25]().

### System Architecture
The following diagram illustrates how the major subsystems are orchestrated by a domain-specific `Trainer`.

**UniRL System Orchestration**
```mermaid
graph TD
    subgraph "Driver Process"
        Trainer["Trainer (e.g., DiffusionTrainer)"]
        Hydra["Hydra Config"]
        WandB["UniRLWandBLogger"]
    end

    subgraph "Distributed Runtime (Ray + FSDP)"
        DP["DevicePool (Ray Workers)"]
        TS["TrainStack (FSDP Backend)"]
        RE["RolloutEngine (vLLM/SGLang)"]
        TQ["TransferQueue (Data Plane)"]
    end

    subgraph "External Services"
        RS["RewardService (FastAPI)"]
    end

    Trainer --> Hydra
    Trainer --> DP
    Trainer --> TS
    Trainer --> RE
    Trainer --> RS
    TS -- "Weight Sync" --> RE
    RE -- "RolloutResp" --> TQ
    TQ -- "Dehydrated Tensors" --> TS
    TS -- "Metrics" --> WandB
```
Sources: [README.md:31-39](), [examples/README.md:3-7]()

---

## Training Domains
UniRL categorizes models into four primary training domains, each with a dedicated entrypoint and specialized `Trainer` class [README.md:84-96]().

| Domain | Entrypoint | Trainer Class | Description |
| :--- | :--- | :--- | :--- |
| **Diffusion** | `train_diffusion` | `DiffusionTrainer` | Image and Video models (SD3, Flux, Wan, HunyuanVideo) |
| **AR** | `train_ar` | `ARTrainer` | LLMs and VLMs (Qwen3, Qwen-VL) |
| **PE** | `train_pe` | `PETrainer` | Prompt-Enhancer (AR rewriter + Diffusion reward) |
| **Unified** | `train_unified_model` | `UnifiedModelTrainer` | Combined architectures (HunyuanImage3) |

For details on how to launch these domains, see [Getting Started: Installation and Configuration](#1.1).

---

## Core RL Loop
The RL loop in UniRL is orchestrated by the `BaseTrainer` and its subclasses. It manages the lifecycle of a `RolloutReq` (request) as it transforms into a `RolloutResp` (response) containing sampled tokens or latents, and eventually into training gradients [README.md:23-25]().

### The Training Stack and Algorithms
The `TrainStack` manages the optimization half of the loop, handling mini-batch sequencing and multi-update epochs [examples/README.md:77](). It interacts with the `StageAlgorithm` contract to compute losses.

**Bridging Natural Language to Code: Algorithm Execution**
```mermaid
graph LR
    subgraph "Logic Space"
        Direction["Compute Loss"]
        Regularize["Trust Region"]
        Update["Optimizer Step"]
    end

    subgraph "Code Entity Space"
        Direction --> DRPO["unirl.algorithms.drpo._drpo_loss"]
        Regularize --> FlowDPPO["unirl.algorithms.flow_dppo.FlowDPPO"]
        Update --> FSDPBackend["unirl.distributed.fsdp_backend.FSDPBackend"]
    end

    DRPO --> TS["unirl.train_stack.TrainStack"]
    FlowDPPO --> TS
    TS --> FSDPBackend
```
Sources: [DRPO/README.md:72-87](), [README.md:47-53](), [examples/README.md:74-77]()

For a deep dive into the orchestration of these components, see [Core RL Training Loop](#1.2).

---

## Major Subsystems

### Rollout Engines
UniRL supports multiple rollout backends to balance throughput and memory. These can be deployed **trainside** (in-process), **colocated** (sharing GPUs with training shards), or **separate** (dedicated GPUs) [README.md:31-39]().
*   **SGLangLLMRolloutEngine**: Optimized for AR models [DRPO/config.yaml:54-71]().
*   **vLLM-Omni Engine**: Supports unified multimodal models like HunyuanImage3 [examples/README.md:21]().

### Distributed Runtime
The framework sits on a Ray-based distributed runtime. It uses a `DevicePool` to manage worker placement and a `TransferQueue` (TQ) for high-performance tensor movement between rollout and training nodes [README.md:37-39]().

### Model Bundles
Models are encapsulated in "Bundles" (e.g., `HunyuanImage3Bundle`) which ensure that the rollout engine and the training stack use identical model architectures and weights [README.md:36]().

**Bridging Natural Language to Code: Weight Synchronization**
```mermaid
graph TD
    subgraph "Training State"
        FSDP["FSDP Model Shards"]
        LoRA["LoRA Adapters"]
    end

    subgraph "Rollout State"
        SGLang["SGLang Server"]
        vLLM["vLLM-Omni Engine"]
    end

    subgraph "Sync Mechanisms"
        LocalLora["unirl.distributed.weight_sync.lora.LocalLoraWeightSync"]
        NCCL["unirl.distributed.weight_sync.nccl.NCCLWeightSync"]
    end

    LoRA --> LocalLora
    LocalLora -- "POST /load_lora_adapter" --> SGLang
    FSDP --> NCCL
    NCCL -- "All-Gather" --> vLLM
```
Sources: [DRPO/config.yaml:73-80](), [README.md:37-39](), [examples/README.md:77]()

---

## Child Pages
*   **[Getting Started: Installation and Configuration](#1.1)**: Guide to environment setup, Hydra recipes, and launching experiments.
*   **[Core RL Training Loop](#1.2)**: Technical breakdown of the rollout-to-sync data flow and trainer orchestration.

---

