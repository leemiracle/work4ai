# Page: UniRL Overview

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

# Page: Getting Started: Installation and Configuration

# Getting Started: Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [unirl/train_ar.py](unirl/train_ar.py)
- [unirl/train_diffusion.py](unirl/train_diffusion.py)
- [unirl/train_unified_model.py](unirl/train_unified_model.py)

</details>



This page provides a comprehensive guide to setting up the UniRL environment, understanding the Hydra-based recipe system, and executing reinforcement learning experiments across different model domains.

## Installation and Tooling

UniRL uses `uv` or `pip` for dependency management. The framework is designed to support multiple inference engines (SGLang and vLLM) which require specific CUDA versions and driver configurations.

### 1. Environment Requirements
*   **Python**: 3.12 to 3.13 (capped due to wheel compatibility for `sglang[diffusion]`) [pyproject.toml:12-12]().
*   **CUDA**: 
    *   **SGLang stack**: Requires CUDA 13.0 native binaries [pyproject.toml:37-45]().
    *   **vLLM stack**: Compiled against CUDA 12.9 [pyproject.toml:60-66]().
*   **Glibc**: 2.34+ is recommended for SGLang wheels, though forward-compat layers can support older drivers [pyproject.toml:41-45]().

### 2. Installation via uv (Recommended)
The `pyproject.toml` defines conflicting extras for different engines to ensure a clean environment.

```bash
# Install for SGLang (Diffusion/LLM)
uv sync --extra sglang --extra train --extra eval

# Install for vLLM (HunyuanImage3/Omni)
uv sync --extra vllm --extra train --extra eval
```
[pyproject.toml:34-86](), [pyproject.toml:88-90]()

### 3. Installation via pip
Alternatively, use the provided `requirements.txt` or `setup.py`.

```bash
pip install -r requirements.txt --no-build-isolation
pip install -e . --no-deps --no-build-isolation
pip install flash-attn==2.7.4.post1 --no-build-isolation
```
[requirements.txt:11-13](), [setup.py:18-33]()

### Dependency Mapping

| Extra | Key Components | Use Case |
| :--- | :--- | :--- |
| `sglang` | `sglang[diffusion]`, `torch==2.11.0+cu130` | SD3, Flux, Qwen-Image RL |
| `vllm` | `vllm-omni`, `torch==2.11.0+cu129` | HunyuanImage3, Video models |
| `train` | `wandb`, `math-verify` | Experiment tracking and Math rewards |
| `eval` | `torchvision`, `easyocr` | Model evaluation and OCR scoring |

Sources: [pyproject.toml:34-86](), [setup.py:34-52](), [requirements.txt:1-32]()

---

## Hydra Recipe System

UniRL uses **Hydra** for configuration. Every experiment is defined by a single YAML "recipe" that serves as the source of truth for the model, algorithm, engine, and hardware topology.

### Recipe Naming Convention
Recipes follow a strict segment-based naming scheme to ensure consistency and searchability:
`<model>[_<task>][_<size>][_<algorithm>][_<engine>][_<adapter>][_<topology>]`
[examples/README.md:60-67]()

*   **model**: e.g., `sd3`, `qwen3`, `hi3`.
*   **algorithm**: e.g., `grpo`, `drpo`, `nft`.
*   **engine**: `trainside` (in-process), `sglang`, or `vllmomni`.
*   **topology**: `colocate` (shared GPUs) vs `separate` (dedicated rollout nodes).

### Directory Structure
Recipes are located in `examples/` and grouped by trainer domain:
*   `examples/diffusion/`: Diffusion models (SD3, Flux, Wan).
*   `examples/ar/`: Autoregressive models (Qwen VL, Qwen3).
*   `examples/pe/`: Prompt Enhancement (Rewriter + Diffusion).
*   `examples/unified_model/`: Multi-mode models (HunyuanImage3).
[examples/README.md:16-21]()

### Data Flow: Config to Trainer
The following diagram illustrates how a Hydra recipe is resolved and passed into the code entities (Trainers).

**Configuration to Trainer Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Recipe: ar/qwen3_drpo_4b_base_dapo_sglang"]
    end

    subgraph "Code Entity Space"
        H["hydra.main"]
        cfg["DictConfig"]
        
        subgraph "Trainers"
            ART["ARTrainer"]
            DIFT["DiffusionTrainer"]
            UMT["UnifiedModelTrainer"]
        end
    end

    R -->|"--config-name"| H
    H -->|Resolves| cfg
    
    cfg -->|cfg.bundle| ART
    cfg -->|cfg.algorithm| ART
    cfg -->|cfg.rollout| ART
    
    H -- "unirl.train_ar.py" --> ART
    H -- "unirl.train_diffusion.py" --> DIFT
    H -- "unirl.train_unified_model.py" --> UMT
```
Sources: [unirl/train_ar.py:25-47](), [unirl/train_diffusion.py:22-42](), [unirl/train_unified_model.py:22-42]()

---

## Running Experiments

### Single Node Execution
Use the provided bash launchers or invoke the module directly.

```bash
# Using the launcher (default: train_diffusion)
bash examples/run_experiment_single_node.sh diffusion/sd3_trainside

# Running AR models
ENTRY=train_ar bash examples/run_experiment_single_node.sh ar/qwen_vl_grpo_geo3k_mc_4x8
```
[examples/README.md:31-38]()

### Multi-Node Execution
Multi-node setups often use separate rollout engines or specialized transport like Mooncake.

```bash
# Launching on a cluster (e.g., Taiji)
bash examples/run_experiment_multinode_taiji.sh diffusion/sd3_sglang_rollout_colocate
```
[examples/README.md:40-41]()

### Environment Overrides
Critical paths and logging flags are passed via environment variables to keep recipes portable across different clusters.
*   `PRETRAINED_MODEL`: Path to model weights.
*   `DATA_PATH`: Path to training JSONL.
*   `REPORT_TO_WANDB`: Set to `True` for logging.
[examples/README.md:47-48]()

---

## Code Entry Points and Logic

Each training domain has a dedicated entry point module. These modules are thin wrappers that instantiate the corresponding `BaseTrainer` subclass.

### Entry Point Logic Flow

**Execution Flow from CLI to Trainer**
```mermaid
sequenceDiagram
    participant CLI as Shell/CLI
    participant EP as unirl.train_ar.main
    participant CFG as Hydra Config
    participant T as ARTrainer (unirl.trainer.ar)

    CLI->>EP: python -m unirl.train_ar --config-name=...
    EP->>CFG: Resolve ${oc.env:...} and _target_
    EP->>T: __init__(cfg, batch_size, bundle_cfg, algorithm_cfg, ...)
    EP->>T: train(num_rollouts, weight_sync_interval, ...)
    T->>T: Start RL Loop (Rollout -> Reward -> Train)
```
Sources: [unirl/train_ar.py:26-55](), [unirl/train_diffusion.py:23-50](), [unirl/train_unified_model.py:23-50]()

### Domain Entry Points

| Entry Point Module | Trainer Class | Purpose |
| :--- | :--- | :--- |
| `unirl.train_diffusion` | `DiffusionTrainer` | Diffusion RL (FlowGRPO, NFT) [unirl/train_diffusion.py:19-24]() |
| `unirl.train_ar` | `ARTrainer` | LLM and VLM RL (GRPO, DRPO) [unirl/train_ar.py:22-27]() |
| `unirl.train_unified_model` | `UnifiedModelTrainer` | HunyuanImage3 (AR + DiT) [unirl/train_unified_model.py:19-24]() |
| `unirl.train_pe` | `PETrainer` | Prompt Enhancement pipelines [examples/README.md:20-20]() |

---

## Validation and Best Practices

Before committing a new recipe or starting a long-running job, verify the configuration:

1.  **Compose Check**: Verify that all environment variables and Hydra interpolations resolve correctly.
    ```bash
    python -m unirl.train_diffusion --config-name=diffusion/sd3_trainside --cfg job --resolve
    ```
    [examples/README.md:32-33]()
2.  **Syntax Check**: Ensure no Python syntax errors in the core logic.
    ```bash
    python -m compileall -q unirl
    ```
    [examples/README.md:117-118]()
3.  **Recipe Headers**: Every recipe file **must** start with `# @package _global_` to prevent Hydra from nesting configuration under sub-keys. [examples/README.md:99-101]()

Sources: [examples/README.md:97-124]()

---

# Page: Core RL Training Loop

# Core RL Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/trainer/README.md](unirl/trainer/README.md)
- [unirl/trainer/base.py](unirl/trainer/base.py)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



The Reinforcement Learning (RL) training loop in UniRL is a unified, five-phase orchestration cycle designed to support multimodal models including Autoregressive (AR) LLMs, Diffusion models, and Unified (AR+Diffusion) architectures. The loop is coordinated by a domain-specific **Trainer** which manages the transition between rollout workers, reward services, and training backends.

## Purpose and Scope

UniRL applies a single RL post-training loop—generate samples, score them, compute advantages, update the policy, and sync weights—across different modalities [README.md:23-25](). The architecture is layered and composable, allowing pluggable engines and algorithms to be swapped via Hydra configurations [README.md:31-39]().

## The Five-Phase Loop

The `train_step` function in the trainer orchestrates the following phases for every rollout [unirl/trainer/README.md:39-44]():

1.  **Rollout**: The driver builds a `RolloutReq` and dispatches it to the `RolloutEngine` to generate samples (text, images, or video).
2.  **Reward**: The `RewardService` scores the generated tracks and attaches rewards to the response.
3.  **Advantage**: The trainer (or algorithm) computes advantages, often using Group Relative Policy Optimization (GRPO) logic to normalize rewards within a prompt group.
4.  **Train**: The `TrainStack` performs a forward/backward pass (replay) to update the policy weights.
5.  **Sync**: The fresh weights (usually LoRA adapters) are synchronized back to the rollout engines to ensure the next rollout uses the updated policy.

### Data Flow: RolloutReq and RolloutResp

The communication between the driver and the workers is governed by two primary containers:

*   **`RolloutReq`**: A top-level container carrying primitives (raw inputs), `sampling_params`, and a single source-of-truth $\sigma$ schedule for diffusion models [unirl/types/rollout_req.py:1-38](). It also includes a driver-authored $x_T$ noise recipe to ensure bit-stable reproducibility across different engines [unirl/types/rollout_req.py:79-84]().
*   **`RolloutResp`**: A multi-track container holding the results. It uses a fan-out tree structure where tracks (e.g., "ar" and "diffusion") are linked by `parent_ids`, making lineage explicit for complex pipelines like Prompt Enhancement [unirl/types/rollout_resp.py:1-13]().

**Sources:** [unirl/trainer/README.md:39-44](), [unirl/types/rollout_req.py:1-84](), [unirl/types/rollout_resp.py:1-13]().

---

## System Orchestration Diagram

The following diagram illustrates how the `BaseTrainer` and its subclasses coordinate the flow of data through the system entities.

### RL Loop Orchestration
```mermaid
graph TD
    subgraph "Driver Process (Trainer)"
        A["BaseTrainer / PETrainer"] -- "1. build_req()" --> B["RolloutReq"]
        B -- "2. dispatch" --> C["RolloutEngine (Remote/Colocated)"]
        D["RolloutResp"] -- "3. score_and_attach()" --> E["RewardService"]
        E -- "4. compute_advantages()" --> F["Algorithm (DRPO/FlowGRPO)"]
        F -- "5. train_track()" --> G["TrainStack / FSDPBackend"]
        G -- "6. sync()" --> H["WeightSync Handler"]
    end

    subgraph "Worker Space"
        C -- "Generate" --> D
        H -- "Update Weights" --> C
    end

    subgraph "Data Entities"
        B
        D
    end
```
**Sources:** [unirl/trainer/base.py:52-82](), [unirl/trainer/pe.py:61-133](), [unirl/trainer/README.md:39-44]().

---

## Shared-Bundle Contract

A core architectural principle in UniRL is the **shared-bundle contract**. During the `__init__` phase, the trainer instantiates a single `ModelBundle` (e.g., `HunyuanImage3Bundle`) and threads it into all components: `bundle → pipeline(bundle) → backend(bundle) → algorithm → stack` [unirl/trainer/README.md:32-35]().

This ensures that the **Replay** phase (during training) reads the exact same weights that the **Rollout** phase uses, or that the training updates are correctly applied to the model that the `FSDPBackend` is wrapping. In `colocate` mode, the rollout engine and training stack share the same physical GPU memory, requiring careful management like `enable_sleep_mode` to time-share resources [examples/unified_model/hi3_vllmomni.yaml:115-123]().

### Model-Algorithm Association
```mermaid
graph LR
    subgraph "Code Entity Space"
        B["HunyuanImage3Bundle"] --> P["HunyuanImage3Pipeline"]
        B --> BK["FSDPBackend"]
        P --> ALG["DRPO / FlowGRPO"]
        BK --> STACK["TrainStack"]
        ALG --> STACK
    end

    subgraph "Logical Contract"
        B -- "Shared Weights" --> P
        B -- "Shared Weights" --> BK
        P -- "Provides Replay" --> ALG
    end
```
**Sources:** [unirl/trainer/README.md:32-35](), [examples/unified_model/hi3_vllmomni.yaml:46-75](), [unirl/trainer/pe.py:134-145]().

---

## Trainer Implementations

UniRL provides four specialized trainers for different domains:

| Trainer | Domain | Key Characteristic |
| :--- | :--- | :--- |
| **`DiffusionTrainer`** | Image/Video Diffusion | Manages FSDP-offload and EMA-adapter swapping during rollout [unirl/trainer/README.md:50](). |
| **`ARTrainer`** | LLM / VLM | Reference loop for token-level RL (e.g., GRPO, DRPO) [unirl/trainer/README.md:50](). |
| **`PETrainer`** | Prompt Enhancement | Two-track loop (`ar` + `diffusion`) using `propagate_rewards` to credit image rewards to the AR rewriter [unirl/trainer/pe.py:1-15](). |
| **`UnifiedModelTrainer`** | Shared-Backbone Models | Single backbone (e.g., HunyuanImage3) trained jointly by multiple algorithms [examples/unified_model/hi3_vllmomni.yaml:1-9](). |

### Weight Synchronization
The loop concludes with a `sync()` call. Depending on the deployment mode, this uses different handlers:
*   **`LocalLoraWeightSync`**: Hot-loads LoRA tensors into a colocated engine (e.g., SGLang) via local RPC or IPC [DRPO/config.yaml:76-80]().
*   **`RemoteLoraWeightSync`**: Synchronizes weights across disjoint Ray placement groups.

**Sources:** [unirl/trainer/README.md:46-52](), [unirl/trainer/pe.py:1-15](), [DRPO/config.yaml:76-80]().

---

# Page: Trainers

# Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/trainer/README.md](unirl/trainer/README.md)
- [unirl/trainer/base.py](unirl/trainer/base.py)

</details>



The **Trainer** is the orchestration hub of the UniRL framework. It acts as the driver-side conductor that instantiates the distributed worker graph, manages the device topology, and executes the core RL loop: **rollout → reward → advantage → train → sync**.

While the mathematical logic for losses resides in `unirl/algorithms` and the model architectures in `unirl/models`, the Trainer is the single location where these subsystems are wired together. It owns **placement and sequencing**, ensuring that the rollout engine and training stack share the same model weights (the "shared-bundle" contract) and are placed correctly on the available hardware.

### Trainer Architecture and Code Entities

The following diagram illustrates the relationship between the driver-side Trainer and the remote entities it manages across the `DevicePool`.

**Trainer Orchestration Map**
```mermaid
graph TD
    subgraph "Driver Process (CPU)"
        A["BaseTrainer [unirl/trainer/base.py]"] --> B["DevicePool [unirl/distributed/group/device_pool.py]"]
        A --> C["UniRLWandBLogger [unirl/utils/wandb_logger.py]"]
        A --> D["PhaseTimer [unirl/utils/wandb_logger.py]"]
    end

    subgraph "Remote Worker Graph (GPU Mesh)"
        B --> E["RolloutEngine [unirl/rollout/base.py]"]
        B --> F["TrainStack [unirl/train/stack.py]"]
        B --> G["WeightSyncHandler [unirl/distributed/remote/weight_sync.py]"]
    end

    A -- "train_step()" --> E
    E -- "RolloutTrack" --> H["RewardService [unirl/reward/service.py]"]
    H -- "Advantages" --> F
    F -- "Grad Step" --> G
    G -- "Sync Weights" --> E
```
**Sources:** [unirl/trainer/base.py:52-108](), [unirl/trainer/README.md:9-25](), [unirl/trainer/README.md:39-45]()

---

### Shared Infrastructure: BaseTrainer

All domain-specific trainers inherit from `BaseTrainer` [unirl/trainer/base.py:52](). This base class handles the heavy lifting of distributed initialization and lifecycle management:

*   **DevicePool & Transport**: It initializes the `DevicePool` and bootstraps the `TransferQueue` (TQ) if the `transport_kind` is set to `transfer_queue` [unirl/trainer/base.py:74-82]().
*   **Buffer Reclamation**: It automatically wraps the `train_step` method to reclaim zero-copy RDMA buffers (via Mooncake) after every rollout, preventing memory leaks in high-throughput scenarios [unirl/trainer/base.py:112-134]().
*   **Observability**: It integrates the `UniRLWandBLogger` and `PhaseTimer` to provide standardized wall-clock attribution for every phase of the RL loop [unirl/trainer/base.py:102-108]().
*   **Checkpointing**: It provides the logic for saving and loading model states, optimizer states, and trainer progress, supporting both `full` and `adapter` (LoRA-only) save modes [unirl/trainer/README.md:58-70]().

For details on these core mechanisms, see [BaseTrainer: DevicePool, TransferQueue, and Checkpointing](#2.1).

---

### Domain-Specific Trainers

UniRL provides four specialized trainers, categorized by their model tracks and training requirements.

| Trainer | Tracks | Training Stack | Distinctive Feature |
| :--- | :---: | :--- | :--- |
| `DiffusionTrainer` | 1 | `TrainStack` | Manages FSDP-offload and DiffusionNFT EMA-adapter swapping [unirl/trainer/README.md:50](). |
| `ARTrainer` | 1 | `TrainStack` | Reference loop for Autoregressive models (LLMs) [unirl/trainer/README.md:50](). |
| `PETrainer` | 2 | Two `TrainStack`s | Prompt Enhancement; trains an AR model and a Diffusion model simultaneously [unirl/trainer/README.md:51](). |
| `UnifiedModelTrainer` | 2 | `UnifiedModelTrainStack` | Trains a single MoE backbone (e.g., HunyuanImage3) for both text and image tasks [unirl/trainer/README.md:52](). |

#### Diffusion and AR Trainers
The `DiffusionTrainer` and `ARTrainer` are single-track trainers used for standard RL post-training. The `DiffusionTrainer` specifically handles the complexity of Diffusion models, including SDE scheduling and the `DiffusionNFT` EMA dance required to maintain stable training.
For details, see [DiffusionTrainer and ARTrainer](#2.2).

#### Multi-Track Trainers (PE and Unified)
The `PETrainer` (Prompt Enhancement) manages two distinct models: an AR "enhancer" and a Diffusion "generator". It uses `propagate_rewards` to credit the AR model for the quality of the final generated image. The `UnifiedModelTrainer` is designed for architectures like HunyuanImage3, where a single backbone performs multiple modalities; it uses a `UnifiedModelTrainStack` to accumulate gradients from different loss heads into a single optimizer step.
For details, see [PETrainer and UnifiedModelTrainer](#2.3).

**Trainer-to-Code Entity Relationship**
```mermaid
classDiagram
    class BaseTrainer {
        +DevicePool pool
        +UniRLWandBLogger wandb_logger
        +_init_wandb()
        +_reset_transport_buffers()
    }
    class DiffusionTrainer {
        +DiffusionStage stage
        +DiffusionNFT nft_handler
    }
    class ARTrainer {
        +ARStage stage
    }
    class PETrainer {
        +ARStage ar_stage
        +DiffusionStage diff_stage
    }
    class UnifiedModelTrainer {
        +HunyuanImage3Bundle bundle
        +UnifiedModelTrainStack stack
    }

    BaseTrainer <|-- DiffusionTrainer
    BaseTrainer <|-- ARTrainer
    BaseTrainer <|-- PETrainer
    BaseTrainer <|-- UnifiedModelTrainer
```
**Sources:** [unirl/trainer/base.py:52](), [unirl/trainer/README.md:46-53]()

**Sources:**
- [unirl/trainer/base.py:14-148]()
- [unirl/trainer/README.md:1-126]()

---

# Page: BaseTrainer: DevicePool, TransferQueue, and Checkpointing

# BaseTrainer: DevicePool, TransferQueue, and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/trainer/base.py](unirl/trainer/base.py)
- [unirl/utils/wandb_logger.py](unirl/utils/wandb_logger.py)

</details>



The `BaseTrainer` class serves as the foundational infrastructure for all domain-specific trainers in UniRL. it manages the distributed device topology, the high-performance tensor data plane, experiment logging via Weights & Biases (WandB), and the end-to-end checkpointing lifecycle.

## DevicePool and Distributed Topology

The `BaseTrainer` initializes a `DevicePool` during construction. This component is responsible for mapping the logical training requirements to physical Ray actors and GPU resources.

*   **Initialization**: The pool is configured using top-level configuration keys such as `num_devices`, `devices_per_node`, and `workers_per_device` [unirl/trainer/base.py:74-81]().
*   **Worker Management**: It orchestrates the creation of `Worker` actors and manages their placement across the cluster [unirl/trainer/base.py:82]().
*   **Transport Selection**: It configures the tensor transport mechanism (e.g., `colocate_store`, `gpu_store`, or `transfer_queue`) which dictates how data moves between rollout and training stages [unirl/trainer/base.py:79-81]().

### Data Flow: Trainer to DevicePool
The following diagram illustrates how `BaseTrainer` bootstraps the distributed environment.

**Trainer Initialization and DevicePool Setup**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Configuration (Hydra)"]
        B["Distributed Runtime"]
    end

    subgraph "Code Entity Space"
        A --> C["BaseTrainer.__init__"]
        C --> D["init_transfer_queue(cfg)"]
        C --> E["DevicePool(num_devices, ...)"]
        E --> F["DevicePool.setup()"]
        F --> G["Ray Actor Workers"]
    end
```
Sources: [unirl/trainer/base.py:63-82](), [unirl/trainer/base.py:14-27]()

## TransferQueue (TQ) Bootstrap

For large-scale training using the `transfer_queue` backend (often utilizing RDMA/Mooncake), `BaseTrainer` performs a driver-side bootstrap.

1.  **Runtime Installation**: The `TransferQueueRuntime` is installed process-globally on the driver [unirl/trainer/base.py:35]().
2.  **Handoff Mechanism**: It creates a `controller_handoff` and `actor_handoff`. The `actor_handoff` is passed to the `DevicePool` so that every remote worker can build its own queue client [unirl/trainer/base.py:44-49]().
3.  **Driver Transport**: A `TQTransport` is installed on the driver. This is critical because reward and advantage materialization happens on the driver; without a local transport, resolving `TQTensorHandle` references would fail [unirl/trainer/base.py:45-48]().

Sources: [unirl/trainer/base.py:14-49]()

## Train Step Wrapper and Buffer Reclamation

To prevent memory leaks when using zero-copy RDMA buffers, `BaseTrainer` implements an automatic reclamation mechanism.

*   **`_install_train_step_reset_hook`**: This method wraps the subclass's `train_step` function [unirl/trainer/base.py:112-124]().
*   **Automatic Reset**: After every `train_step` completes, `_reset_transport_buffers` is called, which triggers `self.pool.reset_transfer_queue_buffers()` [unirl/trainer/base.py:130-138]().
*   **Safety**: This ensures that once rewards/advantages are materialized and `TensorMeta` references are dropped, the underlying RDMA buffers are freed for the next rollout [unirl/trainer/base.py:118-121]().

Sources: [unirl/trainer/base.py:112-139]()

## WandB Logging and Phase Timing

The trainer integrates `UniRLWandBLogger` and `PhaseTimer` to provide granular observability into the RL loop.

### Phase Attribution
The `install_phase_timing` utility wraps standard collaborator methods to track wall-clock time [unirl/utils/wandb_logger.py:95-121]().

| Phase | Code Entity | Method Wrapped |
| :--- | :--- | :--- |
| `wake_up` | `rollout` | `wake_up` |
| `generate` | `rollout` | `generate` |
| `weight_sync` | `weight_sync` | `sync` |
| `reward` | `reward` | `score_and_attach` |
| `train` | `stack` | `train_track` |

Sources: [unirl/utils/wandb_logger.py:85-92](), [unirl/utils/wandb_logger.py:158-164]()

### Logging Lifecycle
1.  **Pre-init**: `self.wandb_logger` starts as a null-object to allow safe calls before the logger is live [unirl/trainer/base.py:92]().
2.  **`_init_wandb`**: Called at the start of training to initialize the actual WandB run, potentially resuming from a previous `run_id` [unirl/trainer/base.py:142-156]().
3.  **Step Logging**: `log_rollout_step` aggregates metrics from the `TrainStepResult` and the `PhaseTimer` [unirl/utils/wandb_logger.py:43-58]().

## Checkpointing and Resume Mechanism

`BaseTrainer` provides a robust lifecycle for saving and loading model weights and training states.

### Checkpoint Structure
A checkpoint directory contains:
1.  **Model Weights**: Managed via `FSDPBackend` or `TrainStack`.
2.  **`trainer_state.json`**: Stores the `wandb_run_id` and the current `optimizer_step` to ensure continuity across resumes [unirl/trainer/base.py:228-232]().

### Save/Load Flow
*   **`maybe_load_checkpoint`**: Checks for a `resume_from` path. It loads the `trainer_state.json` into `self._resume_state` and invokes the subclass `_load_checkpoint` implementation [unirl/trainer/base.py:179-201]().
*   **`save_checkpoint`**: Creates a timestamped or step-indexed directory, writes the `trainer_state.json`, and calls the subclass `_save_checkpoint` to persist weights [unirl/trainer/base.py:214-239]().

**Checkpoint and Resume Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        State["Training State"]
        FS["File System"]
    end

    subgraph "Code Entity Space"
        A["BaseTrainer.save_checkpoint"] --> B["trainer_state.json"]
        A --> C["Subclass._save_checkpoint"]
        D["BaseTrainer.maybe_load_checkpoint"] -- "reads" --> B
        D --> E["Subclass._load_checkpoint"]
        E -- "updates" --> F["FSDPBackend / Optimizer"]
    end
```
Sources: [unirl/trainer/base.py:179-201](), [unirl/trainer/base.py:214-239]()

## Key Methods Summary

| Method | Purpose |
| :--- | :--- |
| `__init__` | Bootstraps `DevicePool`, `TransferQueue`, and null-logger [unirl/trainer/base.py:63-109](). |
| `_init_wandb` | Initializes the live WandB run with resume support [unirl/trainer/base.py:142-177](). |
| `maybe_load_checkpoint` | Orchestrates the resume logic from a filesystem path [unirl/trainer/base.py:179-212](). |
| `save_checkpoint` | Persists model state and `trainer_state.json` [unirl/trainer/base.py:214-245](). |
| `_reset_transport_buffers` | Frees RDMA memory via the `DevicePool` [unirl/trainer/base.py:136-138](). |

Sources: [unirl/trainer/base.py:52-245]()

---

# Page: DiffusionTrainer and ARTrainer

# DiffusionTrainer and ARTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)
- [examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)
- [unirl/trainer/ar.py](unirl/trainer/ar.py)
- [unirl/trainer/diffusion.py](unirl/trainer/diffusion.py)

</details>



The `DiffusionTrainer` and `ARTrainer` serve as the reference single-track RL orchestrators in UniRL. While they share the core RL lifecycle (rollout → reward → advantage → train), they are specialized for the distinct mathematical and memory requirements of Diffusion models (SDE scheduling, EMA management, noise reproducibility) and Autoregressive (AR) models (periodic evaluation, KV cache management).

## DiffusionTrainer

`DiffusionTrainer` is the primary orchestrator for Diffusion-based RL (e.g., SD3, Flux, HunyuanVideo). It manages the "Colocate Memory Dance" and ensures bit-stable noise generation across distributed workers.

### Implementation and Layouts
The trainer supports two primary deployment layouts:
1.  **Colocate (Default):** Train and Rollout components share the same GPU resources. This requires careful memory management to avoid OOM when large models (like SD3.5) and their optimizers are resident alongside a rollout engine [unirl/trainer/diffusion.py:24-30]().
2.  **Separate:** Training and Rollout are placed on disjoint sets of GPUs (slabs), requiring explicit weight synchronization via NCCL [unirl/trainer/diffusion.py:115-129]().

### The Colocate Memory Dance
To enable large-scale diffusion RL on limited VRAM, `DiffusionTrainer` implements an offloading mechanism:
*   **`fsdp_offload`**: During the rollout phase, the FSDP training state (parameters, gradients, and optimizer states) is offloaded to CPU memory [unirl/trainer/diffusion.py:56-61]().
*   **`fsdp_onload`**: The state is brought back to the GPU before the training backward pass begins [unirl/trainer/diffusion.py:58-60]().

### DiffusionNFT and EMA Dance
For the `DiffusionNFT` algorithm, the trainer manages a dual-adapter setup. It performs an "EMA swap" around the rollout phase to ensure sampling uses the stable EMA weights while the training updates the online weights [unirl/trainer/diffusion.py:70-73]().

### Driver-Authored x_T Noise Recipe
To ensure reproducibility and eliminate divergence between the rollout engine (e.g., SGLang) and the training replay, the trainer generates a "noise recipe" on the driver side.
*   It resolves the `latent_shape` using the pipeline's metadata [unirl/trainer/diffusion.py:96-100]().
*   This recipe is attached to the `RolloutReq` and consumed by the engine to ensure $x_T$ (initial noise) is identical across the cluster [unirl/trainer/diffusion.py:80-95]().

### Data Flow: DiffusionTrainer
The following diagram illustrates the interaction between the trainer, the SDE runtime, and the distributed backend.

**Diffusion RL Orchestration Flow**
```mermaid
graph TD
    subgraph "Driver Process"
        DT["DiffusionTrainer"] -- "instantiate" --> DS["MultimodalRLDataSource"]
        DT -- "resolve_noise_latent_shape" --> PipeMeta["Pipeline Metadata"]
    end

    subgraph "Worker (Train Track)"
        Stack["TrainStack"] -- "train_track" --> Alg["Algorithm (FlowGRPO/NFT)"]
        Alg -- "replay" --> Stage["DiffusionStage"]
        Stage -- "compute_mu" --> SDE["SDE Kernels"]
    end

    subgraph "Rollout Engine (Colocated or Separate)"
        Engine["BaseRolloutEngine"] -- "generate(RolloutReq)" --> SDE_Sample["SDE Sampling"]
    end

    DS -- "RolloutInputs" --> DT
    DT -- "RolloutReq (with x_T recipe)" --> Engine
    Engine -- "RolloutResp (LatentSegment)" --> DT
    DT -- "score_and_attach" --> Reward["RewardService"]
    Reward -- "compute_advantages" --> DT
    DT -- "TrainTrack" --> Stack
```
Sources: [unirl/trainer/diffusion.py:24-100](), [unirl/trainer/diffusion.py:186-220](), [unirl/trainer/diffusion.py:245-260]()

---

## ARTrainer

`ARTrainer` is specialized for Autoregressive models (LLMs and VLMs like Qwen3 or Qwen-VL). It removes diffusion-specific SDE logic and introduces periodic evaluation cycles common in LLM post-training (e.g., AIME accuracy).

### Key Characteristics
*   **No SDE Scheduling:** Unlike `DiffusionTrainer`, `ARTrainer` does not interact with `DiffusionSamplingParams` or SDE step indices, ensuring the AR path remains lightweight and separate [unirl/trainer/ar.py:25-31]().
*   **Periodic Evaluation:** Supports `eval_interval` to run avg@k accuracy checks on evaluation datasets during the training run [unirl/trainer/ar.py:68-73]().
*   **Advantage Normalization:** Implements GRPO-style advantage normalization, allowing for either "group" (per-prompt) or "global" (batch-wide) scope [unirl/trainer/ar.py:62-67]().

### Configuration Example (Qwen3 DRPO)
The following snippet highlights how `ARTrainer` is configured for a full-parameter fine-tuning run using SGLang as the rollout engine.

```yaml
# examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml
_target_: unirl.trainer.ar.ARTrainer
batch_size: 64
adv_normalization_scope: group
normalize_adv_by_std: false
eval_interval: 10
eval_num_prompts: 60

rollout:
  _target_: unirl.rollout.engine.sglang_llm.engine.SGLangLLMRolloutEngine
  config:
    tp_size: 1
    max_new_tokens: 8192
    chat_template_kwargs:
      enable_thinking: true
```
Sources: [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:25-40](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:109-127]()

### Data Flow: ARTrainer
The AR flow focuses on token-level log-probabilities and text segments.

**AR RL Orchestration Flow**
```mermaid
graph TD
    subgraph "Driver"
        ART["ARTrainer"]
        Eval["Periodic Eval Logic"]
    end

    subgraph "Worker"
        AR_Stack["TrainStack"] -- "train_track" --> DRPO["DRPO Algorithm"]
        DRPO -- "replay" --> AR_Stage["Qwen3ARStage"]
        AR_Stage -- "forward" --> Model["FSDP Wrapped Model"]
    end

    subgraph "Rollout"
        SGL["SGLangLLMRolloutEngine"] -- "generate" --> Text["TextSegment"]
    end

    ART -- "RolloutReq" --> SGL
    SGL -- "RolloutResp" --> ART
    ART -- "score_and_attach" --> MathVerify["MathVerifyRewardScorer"]
    ART -- "compute_advantages" --> ART
    ART -- "train_track" --> AR_Stack
    ART -- "if eval_interval" --> Eval
```
Sources: [unirl/trainer/ar.py:101-118](), [unirl/trainer/ar.py:120-165](), [unirl/trainer/ar.py:175-190]()

---

## Comparison of Trainer Features

| Feature | DiffusionTrainer | ARTrainer |
| :--- | :--- | :--- |
| **Primary Algorithms** | FlowGRPO, DiffusionNFT, FlowDPPO | GRPO, DRPO |
| **Rollout Engine** | Trainside, SGLang (Diffusion), vLLM-Omni | SGLangLLM, Trainside |
| **Memory Management** | FSDP Offload/Onload Dance | `wake_up()` / `sleep()` (SGLang) |
| **Noise Handling** | Driver-authored $x_T$ recipe | N/A (Token Sampling) |
| **Advantage Norm** | Per-group or Batch-wide Std | Per-group Mean/Std |
| **Evaluation** | Media logging (WandB) | Periodic avg@k accuracy |

Sources: [unirl/trainer/diffusion.py:50-73](), [unirl/trainer/ar.py:22-35](), [unirl/trainer/ar.py:53-73]()

## Configuration Examples

### Diffusion: SD3 with Trainside Rollout
This configuration uses the `TrainsideRolloutEngine` which reuses the training model for sampling, eliminating the need for weight synchronization.

```yaml
# examples/diffusion/sd3_trainside.yaml
_target_: unirl.trainer.diffusion.DiffusionTrainer
adv_use_global_std: true
bundle:
  _target_: unirl.models.sd3.bundle.SD3Bundle.from_config
rollout:
  _target_: unirl.rollout.engine.trainside.engine.TrainsideRolloutEngine
sampling:
  _target_: unirl.types.sampling.DiffusionSamplingParams
  num_inference_steps: 10
  samples_per_prompt: 16
```
Sources: [examples/diffusion/sd3_trainside.yaml:8-10](), [examples/diffusion/sd3_trainside.yaml:97-104](), [examples/diffusion/sd3_trainside.yaml:158-165]()

### AR: Qwen3 with SGLang and Periodic Eval
This configuration targets mathematical reasoning (DAPO-Math) and uses `ARTrainer`'s evaluation hooks.

```yaml
# examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml
_target_: unirl.trainer.ar.ARTrainer
eval_interval: 10
eval_num_prompts: 60
adv_normalization_scope: group
normalize_adv_by_std: false
weight_sync_interval: 1 # Required for SGLang colocate
```
Sources: [examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml:27-41]()

---

# Page: PETrainer and UnifiedModelTrainer

# PETrainer and UnifiedModelTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/train_unified_model.py](unirl/train_unified_model.py)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/trainer/unified_model.py](unirl/trainer/unified_model.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



The multi-track trainers in UniRL are designed for complex RL workflows involving multiple models or multiple modalities. Unlike the reference single-track trainers, these trainers manage multiple `TrainStack` instances and complex data lineage across distinct rollout stages.

## PETrainer

The `PETrainer` (Prompt Enhancement Trainer) implements a joint training loop for two models: an Autoregressive (AR) LLM that rewrites prompts, and a Diffusion model that generates images from those rewrites `[unirl/trainer/pe.py:1-7]()`.

### Architecture and Data Flow

The `PETrainer` orchestrates two sibling `TrainStack` instances colocated on the same `DevicePool` `[unirl/trainer/pe.py:3-5]()`. It uses a composed `PEPipeline` which can be run in "trainside" mode (in-process, reading live FSDP weights) or via separate engines `[unirl/trainer/pe.py:102-119]()`.

#### Rollout and Credit Assignment
1.  **Generation**: The `PEPipeline` fans out a batch of prompts into $N$ rewrites (AR) and $M$ images per rewrite (Diffusion), returning a multi-track `RolloutResp` `[unirl/trainer/pe.py:10-15]()`.
2.  **Reward Scoring**: Only the final images are typically scored by the `RewardService` `[unirl/trainer/pe.py:11-12]()`.
3.  **Reward Propagation**: The image rewards are assigned back to the AR rewrites using `propagate_rewards("mean")`, which credit-assigns the average image quality to the prompt that generated them `[unirl/trainer/pe.py:12-13]()`.
4.  **Advantage Computation**: Each track computes its own advantages (e.g., GRPO) based on its respective grouping: the AR track groups by the original prompt, while the Diffusion track groups by the specific rewrite `[unirl/trainer/pe.py:13-14]()`.

### PETrainer Code Entity Mapping

The following diagram shows how the `PETrainer` coordinates the various code entities to manage the two-track RL loop.

**Diagram: PETrainer Entity Coordination**
```mermaid
graph TD
    subgraph "Driver Process"
        PET["PETrainer"]
        DS["MultimodalRLDataSource"]
    end

    subgraph "Worker Pool (Placement Scope)"
        PE_PIPE["PEPipeline (Remote)"]
        
        subgraph "AR Track Side"
            AR_B["Hunyuan3ARBundle"]
            AR_S["TrainStack (AR)"]
            AR_A["GRPO (AR)"]
        end

        subgraph "Diffusion Track Side"
            D_B["DiffusionBundle"]
            D_S["TrainStack (Diffusion)"]
            D_A["FlowGRPO (Diffusion)"]
        end
    end

    PET -- "instantiate" --> DS
    PET -- "wire_side" --> AR_S
    PET -- "wire_side" --> D_S
    PET -- "remote" --> PE_PIPE
    
    PE_PIPE -- "wraps" --> AR_B
    PE_PIPE -- "wraps" --> D_B
    
    AR_S -- "updates" --> AR_A
    D_S -- "updates" --> D_A
```
Sources: `[unirl/trainer/pe.py:61-145]()`, `[unirl/models/pe/pipeline.py:1-50]()`

## UnifiedModelTrainer

The `UnifiedModelTrainer` is specifically designed for the **HunyuanImage3 (HI3)** architecture, where a single MoE Transformer backbone operates in two modes: `gen_text` (AR) and `gen_image` (DiT) `[unirl/trainer/unified_model.py:3-7]()`.

### Key Features
*   **Shared Backbone**: Unlike `PETrainer`, which has two separate models, HI3 uses one set of weights. Both AR and Diffusion algorithms backward-accumulate into **one shared LoRA adapter** `[unirl/trainer/unified_model.py:22-25]()`.
*   **Two-Engine Rollout**: It drives two standalone `VLLMOmniRolloutEngine` remotes. The AR engine (GPUs 0-3) generates recaptions, and the DiT engine (GPUs 4-7) generates images `[unirl/trainer/unified_model.py:14-17]()`.
*   **Colocation Memory Dance**: Because the HI3 model is large (~150GB), the trainer offloads the FSDP train state (base weights, gradients, and optimizer states) to CPU during the rollout phase to allow the vLLM engines to fit on the GPUs `[unirl/trainer/unified_model.py:155-161]()`.

### UnifiedModelTrainStack
The `UnifiedModelTrainer` uses a specialized `UnifiedModelTrainStack` (configured via `stack_cfg`). This stack handles the interleaving of two different RL algorithms (e.g., GRPO for text and FlowGRPO for images) while ensuring they both contribute to a single optimizer step on the shared weights `[unirl/trainer/unified_model.py:45-46]()`.

### Implementation Details

| Component | Entity / Implementation |
| :--- | :--- |
| **Backbone** | `HunyuanImage3Bundle` (MoE Transformer) `[unirl/trainer/unified_model.py:138-140]()` |
| **AR Rollout** | `VLLMOmniRolloutEngine` (modality: `ar_recaption`) `[unirl/trainer/unified_model.py:141-142]()` |
| **DiT Rollout** | `VLLMOmniRolloutEngine` (modality: `dit_recaption`) `[unirl/trainer/unified_model.py:142-143]()` |
| **Lineage** | `make_root_track(N)` for AR → `fork_track(M)` for Image `[unirl/trainer/unified_model.py:19-21]()` |
| **Hydration** | `deep_hydrate` (materializes `TensorMeta` for driver-side manipulation) `[unirl/trainer/unified_model.py:86-127]()` |

**Diagram: UnifiedModelTrainer Memory and Data Flow**
```mermaid
graph TD
    subgraph "Phase 1: Rollout (Offloaded)"
        direction TB
        FSDP_OFF["FSDP State (CPU)"]
        AR_ENG["vLLM-Omni AR Engine (GPUs 0-3)"]
        DIT_ENG["vLLM-Omni DiT Engine (GPUs 4-7)"]
        AR_ENG -- "Recaptions" --> DIT_ENG
    end

    subgraph "Phase 2: Training (Onloaded)"
        direction TB
        FSDP_ON["FSDP State (GPU)"]
        UM_STACK["UnifiedModelTrainStack"]
        AR_ALG["GRPO (TextSegment)"]
        IMG_ALG["FlowGRPO (LatentSegment)"]
        
        UM_STACK --> AR_ALG
        UM_STACK --> IMG_ALG
        AR_ALG -- "grad" --> FSDP_ON
        IMG_ALG -- "grad" --> FSDP_ON
    end

    FSDP_ON -- "fsdp_offload()" --> FSDP_OFF
    FSDP_OFF -- "fsdp_onload()" --> FSDP_ON
    DIT_ENG -- "RolloutResp" --> UM_STACK
```
Sources: `[unirl/trainer/unified_model.py:37-50]()`, `[unirl/trainer/unified_model.py:155-161]()`, `[examples/unified_model/hi3_vllmomni.yaml:115-123]()`

### Reward and Advantage Logic
The `UnifiedModelTrainer` follows a similar credit assignment pattern to `PETrainer`:
1.  **Score**: The `IMAGE_TRACK` is scored by the `RewardService` `[unirl/trainer/unified_model.py:42]()`.
2.  **Propagate**: `resp.propagate_rewards("mean")` moves image rewards to the `AR_TRACK` `[unirl/trainer/unified_model.py:43]()`.
3.  **Advantages**: `compute_advantages()` is called per track. The AR track groups by the original prompt, while the image track groups by the AR-generated sample `[unirl/trainer/unified_model.py:44]()`.

Sources: `[unirl/trainer/unified_model.py:1-132]()`, `[unirl/trainer/pe.py:1-169]()`, `[examples/unified_model/hi3_vllmomni.yaml:1-175]()`, `[unirl/types/rollout_resp.py:1-104]()`.

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [FlowDPPO/README.md](FlowDPPO/README.md)
- [README.md](README.md)

</details>



UniRL unifies Reinforcement Learning (RL) across multimodal domains by abstracting algorithm logic from model architectures. The framework supports four primary algorithm families: **GRPO** (and its flow-matching variants), **DRPO**, **FlowDPPO**, and **DiffusionNFT**.

All algorithms in UniRL implement the `StageAlgorithm` contract, which defines how an algorithm interacts with the training loop, handles multi-update replays, and manages policy anchors.

### The StageAlgorithm Contract

The `StageAlgorithm` base class [unirl/algorithms/base.py:11-45]() defines the interface for all RL methods. It manages the relationship between the policy being trained and the "anchor" (old policy) used for trust-region constraints.

| Attribute | Role |
| :--- | :--- |
| `anchor_fields` | List of fields (e.g., `sde_logp`, `sde_means`) to be frozen in the `RolloutSegment` before training. |
| `supports_multi_update` | Boolean indicating if the algorithm can perform multiple gradient steps per rollout batch. |
| `requires_ema_rollout` | Boolean indicating if rollouts should use an EMA version of the model (common in DiffusionNFT). |

**Algorithm Execution Flow**
The `TrainStack` [unirl/train/stack.py:15-30]() orchestrates the algorithm lifecycle through three primary hooks:
1.  **`prepare_segment`**: Called once per rollout batch to populate anchor fields (e.g., calculating the behavior policy's log-probs).
2.  **`compute_loss_and_backward`**: Called for every mini-batch to calculate the RL loss and execute backpropagation.
3.  **`on_rollout_end`**: Optional cleanup or state update after a full rollout-train cycle.

Sources: [unirl/algorithms/base.py:11-45](), [unirl/train/stack.py:134-165]()

---

### Algorithm Families

#### GRPO and FlowGRPO (DanceGRPO, MixGRPO)
**GRPO** (Group Relative Policy Optimization) is the default algorithm for Autoregressive (AR) models, utilizing a critic-free approach where advantages are computed relative to a group of completions for the same prompt. **FlowGRPO** (also known as **DanceGRPO** or **MixGRPO** in specific recipes) extends this logic to Diffusion models by treating the SDE denoising steps as a sequence of actions, applying PPO-style ratio clipping to the transition probabilities.

For details, see [GRPO and FlowGRPO (DanceGRPO, MixGRPO)](#3.1).

#### DRPO: Divergence-Regularized Policy Optimization
**DRPO** is a specialized algorithm for LLM training that replaces the hard ratio clipping of PPO/GRPO with a smooth, advantage-weighted quadratic regularizer. It addresses the "long-tail" vocabulary problem where rare tokens can cause destabilizingly large importance ratios even with small probability shifts.

For details, see [DRPO: Divergence-Regularized Policy Optimization](#3.2).

#### FlowDPPO and DiffusionNFT
These algorithms focus on high-fidelity Diffusion model alignment:
*   **FlowDPPO**: Implements a Divergence Proximal Policy Optimization using an exact Gaussian KL-divergence mask instead of uniform clipping, providing a mathematically grounded trust region for flow-matching models.
*   **DiffusionNFT**: A ratio-free algorithm that uses a "Noise Fine-Tuning" approach. It minimizes the reconstruction MSE between the trained model and a reward-weighted noise target, often utilizing a dual-adapter EMA architecture.

For details, see [FlowDPPO and DiffusionNFT](#3.3).

---

### Mapping Algorithms to Code Entities

The following diagram illustrates how the abstract algorithm concepts map to specific classes and data structures within the UniRL codebase.

**Algorithm Architecture: Concept to Code Map**
```mermaid
graph TD
    subgraph "Algorithm Logic (unirl/algorithms/)"
        BASE["StageAlgorithm (base.py)"]
        GRPO_C["GRPO (grpo.py)"]
        DRPO_C["DRPO (drpo.py)"]
        FDPPO_C["FlowDPPO (flowdppo.py)"]
        NFT_C["DiffusionNFT (diffusion_nft.py)"]
    end

    subgraph "Data Entities (unirl/types/)"
        SEG["RolloutSegment"]
        TRACK["RolloutTrack"]
        COND["Conditions"]
    end

    subgraph "Execution (unirl/train/)"
        STACK["TrainStack"]
    end

    BASE -- "defines" --> SEG
    STACK -- "calls prepare_segment()" --> BASE
    STACK -- "calls compute_loss_and_backward()" --> GRPO_C
    STACK -- "calls compute_loss_and_backward()" --> DRPO_C
    
    GRPO_C -- "reads" --> TRACK
    DRPO_C -- "reads" --> SEG
    FDPPO_C -- "uses" --> COND
```
Sources: [unirl/algorithms/base.py:11-45](), [unirl/train/stack.py:134-165](), [unirl/types/rollout.py:65-90]()

---

### Domain and Algorithm Compatibility

Algorithms are generally tied to specific model domains (AR or Diffusion) based on the nature of their loss functions (token-level vs. SDE-step-level).

| Algorithm | Domain | Key File | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **GRPO** | AR | `unirl/algorithms/grpo.py` | LLM/VLM Group-relative RL |
| **FlowGRPO** | Diffusion | `unirl/algorithms/grpo.py` | Image/Video Diffusion PPO |
| **DRPO** | AR | `unirl/algorithms/drpo.py` | Stable LLM Math/Reasoning |
| **FlowDPPO** | Diffusion | `unirl/algorithms/flowdppo.py` | High-fidelity Flow-matching |
| **DiffusionNFT** | Diffusion | `unirl/algorithms/diffusion_nft.py` | Ratio-free reward alignment |

**Algorithm Dispatch in Trainer**
```mermaid
graph LR
    subgraph "Trainer Initialization"
        ART["ARTrainer"]
        DIFT["DiffusionTrainer"]
    end

    subgraph "Algorithm Selection"
        RECIPE["Hydra Recipe (.yaml)"]
        TARGET["_target_: unirl.algorithms..."]
    end

    RECIPE -- "instantiates" --> TARGET
    TARGET -- "injected into" --> ART
    TARGET -- "injected into" --> DIFT
```
Sources: [unirl/train/ar_trainer.py:45-60](), [unirl/train/diffusion_trainer.py:50-65](), [README.md:85-98]()

---

# Page: GRPO and FlowGRPO (DanceGRPO, MixGRPO)

# GRPO and FlowGRPO (DanceGRPO, MixGRPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)

</details>



This page explains the Group Relative Policy Optimization (GRPO) algorithm family in UniRL. This includes the standard GRPO for Autoregressive (AR) models and FlowGRPO for Diffusion/Flow-matching models. Both algorithms utilize a PPO-clipped ratio loss but adapt the "anchor" (the behavior policy $\pi_{old}$) to their respective modalities.

## Overview and Implementation

GRPO eliminates the need for a separate critic model by estimating advantages using the relative reward within a group of samples generated from the same prompt [examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml:37-41](). In UniRL, this logic is unified across modalities:

*   **GRPO (AR):** Implemented in `unirl.algorithms.grpo.GRPO`. It computes token-level log-probabilities and applies clipping to the importance sampling ratio between the current policy and the rollout policy [unirl/algorithms/grpo.py:10-15]().
*   **FlowGRPO (Diffusion):** Implemented in `unirl.algorithms.flowgrpo.FlowGRPO`. It applies the GRPO principle to the SDE log-probabilities of diffusion trajectories [unirl/algorithms/flowgrpo.py:10-20]().

### StageAlgorithm Contract

All algorithms in this family implement the `StageAlgorithm` contract, which defines how they interact with the `TrainStack` and the model `Stage` [unirl/algorithms/base.py:10-30]().

| Field / Method | Description |
|:---|:---|
| `anchor_fields` | Defines which fields from the `RolloutResp` are used as the behavior policy anchor (e.g., `log_probs`) [unirl/algorithms/grpo.py:25-30](). |
| `supports_multi_update` | Boolean indicating if the algorithm can perform multiple mini-batch updates per rollout. GRPO/FlowGRPO support this by freezing $\pi_{old}$ [unirl/algorithms/grpo.py:35-40](). |
| `requires_ema_rollout` | Whether the algorithm needs an EMA version of the model for rollout (typically false for GRPO) [unirl/algorithms/grpo.py:42-45](). |
| `compute_loss_and_backward` | The core execution method that calls `stage.replay()` to get new log-probs and computes the clipped loss [unirl/algorithms/grpo.py:110-150](). |

**Sources:** [unirl/algorithms/grpo.py:10-150](), [unirl/algorithms/flowgrpo.py:10-20](), [unirl/algorithms/base.py:10-30]()

---

## Data Flow: From Rollout to Clipped Loss

The following diagram illustrates how the GRPO algorithm bridges the Natural Language/Image space (Rollout) to the Gradient space (Train).

### GRPO System Interaction Diagram
"The transition from behavior policy ($\mu$) to updated policy ($\pi$)"

```mermaid
graph TD
    subgraph "Rollout Engine (e.g. SGLangLLM)"
        A["Prompt"] --> B["Sampling (Behavior μ)"]
        B --> C["RolloutResp (tokens, log_probs_old)"]
    end

    subgraph "Algorithm (GRPO/FlowGRPO)"
        C --> D["_expand_advantages_to_tokens"]
        E["TrainStack"] -- "Mini-batch" --> F["Stage.replay()"]
        F --> G["log_probs_new (Policy π)"]
        
        G & C --> H["Importance Ratio r = exp(π - μ)"]
        H --> I["_grpo_clip_loss"]
        D --> I
        I --> J["Backward Gradient"]
    end

    subgraph "FSDP Backend"
        J --> K["Optimizer.step()"]
        K --> L["Update Weights"]
    end

    L -. "Weight Sync" .-> B
```
**Sources:** [unirl/algorithms/grpo.py:110-150](), [unirl/train/stack.py:50-100](), [examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml:13-16]()

---

## Loss Formulations

### AR GRPO Loss
For AR models, the loss is computed per-token. The ratio $r_t$ is clipped to stay within $[1-\epsilon, 1+\epsilon]$.
The implementation in `_grpo_clip_loss` handles the sequence-level aggregation based on the `loss_agg_mode` (e.g., `seq-mean-token-sum-norm`) [examples/ar/qwen3_grpo_4b_base_dapo_sglang.yaml:9-11]().

### FlowGRPO Loss
In diffusion, the "tokens" are replaced by SDE steps. The algorithm uses `FlowSDEStrategy` to record log-probabilities at specific timesteps $\sigma$ [examples/diffusion/sd3_trainside.yaml:50-52]().
*   **$\pi_{old}$ Anchor Geometry:** The algorithm can use either the `rollout` log-probs (recorded during sampling) or `replay` log-probs (recomputed on the training device) as the anchor [examples/diffusion/sd3_trainside.yaml:129-130](). Using `replay` as the source for `old_logp` ensures that numerical drift between the rollout engine (e.g., SGLang) and the training backend (FSDP) does not corrupt the ratio $r=1$ on the first update [examples/diffusion/sd3_trainside.yaml:123-128]().

**Sources:** [unirl/algorithms/grpo.py:110-150](), [unirl/algorithms/flowgrpo.py:50-80](), [examples/diffusion/sd3_trainside.yaml:123-130]()

---

## Recipe Variants: DanceGRPO and MixGRPO

UniRL supports specialized variants of the GRPO logic via configuration recipes:

### DanceGRPO
Designed for video or complex image generation where the SDE trajectory requires specific noise handling. It utilizes the `DanceSDEStrategy` in the `SDE Runtime` to manage the coupling of noise across steps [README.md:52-53]().

### MixGRPO
Used in multimodal contexts (like `HunyuanImage3`) where the model may be trained on both AR (text) and Diffusion (image) objectives simultaneously. The `UnifiedModelTrainer` coordinates multiple `StageAlgorithm` instances—one for the AR stage and one for the Diffusion stage—applying the appropriate GRPO variant to each part of the shared backbone [README.md:95-96]().

### Code Entity Association

| Concept | Code Entity | File Path |
|:---|:---|:---|
| **Algorithm Class** | `FlowGRPO` | [unirl/algorithms/flowgrpo.py:10]() |
| **SDE Strategy** | `FlowSDEStrategy` | [unirl/sde/kernels.py:50]() |
| **Log-prob Source** | `old_logp_source` | [unirl/algorithms/flowgrpo.py:45]() |
| **Clipping Logic** | `_grpo_clip_loss` | [unirl/algorithms/grpo.py:150]() |

**Sources:** [README.md:52-53](), [unirl/algorithms/flowgrpo.py:10-50](), [unirl/sde/kernels.py:50-100]()

---

## Configuration Example (Diffusion)

This extract shows how `FlowGRPO` is configured for a Stable Diffusion 3 (SD3) task, emphasizing the anchor geometry and SDE scheduling.

```yaml
algorithm:
  _target_: unirl.algorithms.flowgrpo.FlowGRPO
  stage_attr: diffusion
  clip_range: 1.0e-4
  # Use 'replay' to re-calculate pi_old on the training hardware
  # to eliminate engine-mismatch noise in the ratio.
  old_logp_source: replay
  params: ${sampling}

sampling:
  _target_: unirl.types.sampling.DiffusionSamplingParams
  num_inference_steps: 10
  # SDE scheduler determines which steps contribute to the GRPO loss
  scheduler:
    _target_: unirl.utils.scheduler_utils.AllSDEScheduler
    num_timesteps: 10
    num_sde_steps: 3
    timestep_fraction: [0, 0.5]
```

**Sources:** [examples/diffusion/sd3_trainside.yaml:118-137](), [examples/diffusion/sd3_trainside.yaml:174-181]()

---

# Page: DRPO: Divergence-Regularized Policy Optimization

# DRPO: Divergence-Regularized Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)

</details>



Divergence-Regularized Policy Optimization (DRPO) is a token-level Reinforcement Learning (RL) algorithm for Autoregressive (AR) models, introduced in *"Rethinking the Divergence Regularization in LLM RL"* [README.md:18-18](). It replaces the hard ratio-clipping mechanism found in PPO and GRPO with a smooth, advantage-weighted quadratic regularizer [DRPO/README.md:29-32](). DRPO is specifically designed to handle the distributional shift between the behavior policy (rollout) and the current policy (training) more robustly than ratio-based trust regions, particularly for tokens with low behavior probability [DRPO/README.md:17-22]().

## Core Objective and Implementation

DRPO addresses the limitations of ratio clipping by utilizing a **Binary-TV trust region** [DRPO/README.md:24-25](). While traditional algorithms like GRPO clip the ratio $r_t = \frac{\pi}{\mu}$, DRPO constrains the absolute probability shift $|\pi - \mu| \le \delta$ [DRPO/README.md:47-49]().

### The `_drpo_loss` Function
The loss implementation in `unirl/algorithms/drpo.py` directly translates the paper's Equation 8 into a differentiable objective [DRPO/README.md:74-74](). Unlike hard-masking approaches, DRPO remains continuous, providing corrective signals even when the policy moves beyond the trust region boundary [DRPO/README.md:31-32]().

The mathematical objective is defined as:
$$ L_\text{DRPO} = \mathbb{E}_{y\sim\mu}\!\left[\sum_t r_t \hat A_t - \frac{|\hat A_t|}{2\delta}\,\mu(y_t|s_t)\,(r_t - 1)^2\right] $$

In the codebase, this is implemented as follows:
[unirl/algorithms/drpo.py:79-86]()
```python
log_diff = torch.clamp(new_logp - old_logp, min=-20.0, max=20.0)
ratio = torch.exp(log_diff)                          # r_t = π/μ
old_prob = torch.exp(old_logp).detach()              # μ = rollout policy prob

ratio_delta = ratio - 1.0
# Advantage-weighted quadratic regularizer with behavior prob scaling
quadratic_penalty = adv.abs() * old_prob * ratio_delta.square() / (2.0 * epsilon)
pg_losses = -adv * ratio + quadratic_penalty         
```
Sources: [DRPO/README.md:41-51](), [DRPO/README.md:78-87]()

### Comparison: DRPO vs. SPO
The critical distinction in DRPO is the inclusion of the behavior probability $\mu(y_t|s_t)$ in the quadratic penalty [DRPO/README.md:92-95]().
*   **SPO:** Penalizes $\chi^2$ divergence, making it hypersensitive to rare tokens (small $\mu$) [DRPO/README.md:98-99]().
*   **DRPO:** Penalizes $\ell_2^2$ distance, treating absolute probability shifts equally across the vocabulary [DRPO/README.md:99-101]().

## System Data Flow: Rollout to Training

The DRPO pipeline integrates the `ARTrainer` with the `SGLangLLMRolloutEngine` to perform RL on LLMs, specifically optimized for mathematical reasoning tasks like DAPO-Math [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:2-14]().

### Data Flow Diagram
The following diagram illustrates the transition from Natural Language prompts to the code entities that compute the DRPO loss.

"Natural Language to Code Entity Space: DRPO Training Loop"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt (DAPO-Math)"] --> B["LLM Response (CoT)"]
        B --> C["Reward (Correct/Incorrect)"]
    end

    subgraph "Code Entity Space (unirl)"
        direction TB
        D["RLDataSource"] -- "JSONL" --> E["ARTrainer"]
        E -- "RolloutReq" --> F["SGLangLLMRolloutEngine"]
        F -- "TextSegment" --> G["MathVerifyRewardScorer"]
        G -- "Advantages (Â)" --> H["DRPO Algorithm"]
        H -- "_drpo_loss" --> I["FSDPBackend"]
        I -- "Weight Sync" --> F
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
Sources: [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:16-23](), [DRPO/README.md:127-130](), [DRPO/config.yaml:16-24]()

## Configuration via `DRPO/config.yaml`

DRPO behavior is controlled via the `algorithm` and `adv_normalization_scope` keys in the Hydra configuration.

| Parameter | Default/Example | Description |
| :--- | :--- | :--- |
| `drpo_epsilon` | `12.5` | The regularization threshold $\delta$. Larger values weaken the penalty [DRPO/config.yaml:26-29](). |
| `loss_agg_mode` | `seq-mean-token-sum-norm` | Normalizes loss by summing token losses per sequence and dividing by `horizon` [DRPO/config.yaml:30-31](). |
| `adv_normalization_scope` | `group` | Uses per-prompt-group mean/std, enabling critic-free RL (GRPO-style) [DRPO/config.yaml:16-16](). |
| `normalize_adv_by_std` | `false` | Mean-center only; removing std division avoids GRPO's difficulty bias [DRPO/config.yaml:17-19](). |

### Model & Rollout Integration
For LLM RL (e.g., Qwen3-4B), DRPO typically uses the `SGLangLLMRolloutEngine` in a colocated mode, where the engine shares GPU memory with the FSDP training shard [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:109-112]().

"Component Interaction: DRPO and SGLang"
```mermaid
sequenceDiagram
    participant T as ARTrainer
    participant S as SGLangLLMRolloutEngine
    participant D as DRPO Algorithm
    participant B as FSDPBackend

    T->>S: rollout(prompts, sampling_params)
    S-->>T: TextSegment (tokens, log_probs)
    T->>D: prepare_step(TextSegment, advantages)
    D->>D: _drpo_loss(new_logp, old_logp, adv)
    D-->>B: gradients
    B->>B: optimizer_step()
    B->>S: sync_weights(LocalLoraWeightSync)
```
Sources: [DRPO/config.yaml:53-60](), [DRPO/config.yaml:76-80](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:28-28]()

## Usage with DAPO-Math

DRPO is the primary algorithm for reproducing the AIME curve results on the DAPO-Math dataset [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:4-6](). 

### Key Execution Steps:
1.  **Data Preparation**: Convert raw DAPO-Math to JSONL format using `unirl.utils.prepare_dapo_math` [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:16-18]().
2.  **Training**: Launch with the `qwen3_drpo_4b_base_dapo_sglang` recipe.
3.  **Reward**: Uses `MathVerifyRewardScorer`, which extracts final answers from CoT reasoning even without explicit `\boxed{}` tags, preventing under-counting of correct responses [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:141-145]().

### Hardware Requirements
The reference recipe is tuned for **32 GPUs** with a batch size of 64 prompts and 8 samples per prompt (512 total samples per rollout) [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:25-27](). Weight synchronization occurs every rollout to ensure the SGLang engine stays aligned with the updated policy [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:28-28]().

Sources: [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:1-33](), [DRPO/README.md:34-37]()

---

# Page: FlowDPPO and DiffusionNFT

# FlowDPPO and DiffusionNFT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlowDPPO/README.md](FlowDPPO/README.md)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)

</details>



This page details two specialized algorithms for Reinforcement Learning on Diffusion and Flow-Matching models: **FlowDPPO** and **DiffusionNFT**. FlowDPPO introduces a KL-divergence based trust region that replaces uniform clipping, while DiffusionNFT provides a "Ratio-Free" reconstruction approach using dual-adapter EMA and MSE loss.

## FlowDPPO: KL-Masked Policy Optimization

FlowDPPO (Divergence Proximal Policy Optimization) is designed specifically for flow-matching models like SD3.5 and HunyuanVideo. It builds upon the GRPO framework but replaces the standard uniform ratio clipping with a **KL-ADV mask** `[FlowDPPO/README.md:1-7]()`.

### The KL-ADV Mask Mechanism
In continuous latent Gaussian policies, a fixed ratio window (uniform clipping) can be a noisy proxy for policy divergence. FlowDPPO leverages the fact that SDE transitions in flow models are equal-covariance Gaussians, allowing for a cheap, closed-form KL divergence calculation `[FlowDPPO/README.md:24-30]()`.

The update for a specific step is masked to zero only if two conditions are met:
1.  **High Divergence**: The Gaussian KL between the old and new policy exceeds a threshold $\tau$ (`kl_mask_threshold`).
2.  **Over-Aggressive Push**: The update is pushing in the reward-improving direction (e.g., $A > 0$ and $\rho > 1$) `[FlowDPPO/README.md:51-56]()`.

### Data Flow and Math-to-Code Mapping
The algorithm records Gaussian means during the rollout and replay phases to compute the exact KL `[FlowDPPO/README.md:15-17]()`.

| Math Object | Code Entity | Description |
| :--- | :--- | :--- |
| $\mu_{old}$ | `segment.sde_means` | Frozen Gaussian means from the pre-update policy. |
| $\mu_{\theta}$ | `replay_result.prev_sample_means` | Gaussian means from the current model weights. |
| $\sigma_t$ | `FlowDPPO._compute_sigma_t` | The transition scale derived from the SDE strategy. |
| $\tau$ | `kl_mask_threshold` | The divergence limit (default: 1e-4). |
| $\rho$ | `ratio` | The probability ratio between new and old policies. |

**Natural Language to Code Entity: FlowDPPO Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rollout Step"]
        B["Compute Advantage"]
        C["KL Divergence"]
        D["Apply Mask"]
    end

    subgraph "Code Entity Space"
        A1["DiffusionStage.diffuse"]
        B1["RolloutTrack.compute_advantages"]
        C1["FlowDPPO._gaussian_kl_div"]
        D1["FlowDPPO._flowdppo_kl_adv_loss"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
```
Sources: `[FlowDPPO/README.md:74-88]()`, `[FlowDPPO/README.md:58-67]()`

### Implementation Details
*   **Anchor Freeze**: The `FlowDPPO.prepare_segment` method is called once per batch by the `TrainStack`. It performs a `no_grad` replay to populate `segment.sde_means` and `segment.sde_logp`, ensuring the "old" policy remains fixed across multiple mini-batch updates `[FlowDPPO/README.md:98-103]()`.
*   **Sigma Normalization**: If `add_kl_coefficient` is enabled, $\sigma_t$ mirrors the `FlowSDEStrategy` scale `[FlowDPPO/README.md:116-119]()`.
*   **KL Reduction**: The KL score is reduced over latent dimensions using a mean, making the `kl_mask_threshold` invariant to latent resolution `[FlowDPPO/README.md:45-50]()`.

Sources: `[FlowDPPO/README.md:1-120]()`, `[examples/diffusion/sd3_trainside.yaml:118-138]()`

---

## DiffusionNFT: Noise-Free Training

DiffusionNFT (Noise-Free Training) is a "Ratio-Free" RL algorithm. Unlike GRPO or FlowDPPO which use probability ratios and advantages to weight a policy gradient, DiffusionNFT treats RL as a reconstruction task where the "ground truth" is a high-reward sample `[FlowDPPO/README.md:214-220]()`.

### Dual-Adapter EMA Architecture
DiffusionNFT utilizes a unique weight-management strategy to prevent catastrophic forgetting and maintain a stable reference for reconstruction:
1.  **Online Adapter**: The active LoRA weights being optimized.
2.  **NFT Shadow (EMA) Adapter**: A slow-moving exponential moving average of the online weights `[FlowDPPO/README.md:243-248]()`.

During the `optimizer_step`, the `FSDPBackend` updates the online weights and then applies an EMA update to the NFT shadow parameters `[FlowDPPO/README.md:245-247]()`.

### Loss Function: Reconstruction MSE
The algorithm replaces the policy gradient loss with a reconstruction loss. It attempts to minimize the distance between the noise predicted by the current model and the noise that would reconstruct the high-reward rollout sample `[FlowDPPO/README.md:225-230]()`.

$$ \mathcal{L}_{NFT} = A_i \cdot \text{MSE}(\epsilon_\theta(x_t, t, c), \epsilon_{target}) $$

Where $A_i$ is the group-relative advantage. Samples with positive advantages are "reconstructed" (pulled toward), while samples with negative advantages are "pushed away" `[FlowDPPO/README.md:231-235]()`.

**Data Flow: DiffusionNFT Reconstruction**
```mermaid
graph LR
    subgraph "Rollout"
        Sample["x_0 (High Reward)"]
    end

    subgraph "Training (NFT)"
        Noise["x_t (Noisy Latent)"]
        Pred["predict_noise_at_step"]
        Adv["Advantage A_i"]
        MSE["weighted_mse_loss"]
    end

    Sample --> Noise
    Noise --> Pred
    Pred --> MSE
    Adv --> MSE
```
Sources: `[FlowDPPO/README.md:222-235]()`, `[FlowDPPO/README.md:260-265]()`

### Key Configuration Knobs
| Parameter | Role |
| :--- | :--- |
| `nft_ema_decay` | Controls the update speed of the NFT shadow adapter (default: 0.95). |
| `predict_noise_at_step` | Determines which timestep $t$ is used for the reconstruction loss. |
| `num_sde_steps: 0` | NFT does not require SDE log-probs, reducing rollout memory overhead. |

Sources: `[FlowDPPO/README.md:240-255]()`, `[examples/diffusion/sd3_trainside.yaml:172-173]()`

---

## Comparison of Flow-Based Algorithms

| Feature | FlowGRPO | FlowDPPO | DiffusionNFT |
| :--- | :--- | :--- | :--- |
| **Loss Type** | Policy Gradient (Ratio) | Policy Gradient (KL-Mask) | Reconstruction (MSE) |
| **Trust Region** | Uniform Clipping | Gaussian KL-ADV Mask | EMA Weights |
| **SDE Log-Probs** | Required | Required | Not Required |
| **Anchor Fields** | `old_logp` | `old_logp`, `old_means` | NFT Shadow Params |
| **Best For** | General Finetuning | High-Precision Aesthetic | Stability/Reconstruction |

Sources: `[FlowDPPO/README.md:1-268]()`, `[examples/diffusion/sd3_trainside.yaml:118-181]()`

---

# Page: Rollout Engines

# Rollout Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



The Rollout subsystem is responsible for generating model completions (rollouts) that are subsequently scored by reward models to drive the RL update. UniRL supports a diverse set of engines to accommodate different modalities (Autoregressive LLMs, Diffusion, and Unified models) and deployment constraints.

The system is built around the `BaseRolloutEngine` contract, which defines a unified interface for dispatching `RolloutReq` containers and receiving `RolloutResp` results.

## The BaseRolloutEngine Contract

Every rollout engine in UniRL implements a common interface that abstracts away the underlying inference backend (e.g., SGLang, vLLM, or in-process PyTorch). This allows the trainers to remain agnostic of the specific inference implementation.

*   **`RolloutReq`**: A State-of-the-Art (SoA) container carrying input primitives (text, images), sampling parameters, and the **$\sigma$ verification boundary** (the source-of-truth noise schedule) [unirl/types/rollout_req.py:65-92]().
*   **`RolloutResp`**: A multi-track container holding generated segments (tokens or latents), decoded media (PIL images or video tensors), and lineage metadata for credit assignment [unirl/types/rollout_resp.py:1-42]().

### Sigma Verification Boundary
For diffusion models, the `RolloutReq` carries a `sigmas` tensor [unirl/types/rollout_req.py:73-77](). This is the **single source of truth** for the noise schedule. Engines must consume this schedule rather than re-computing it locally to ensure that the rollout policy $\mu$ and the training policy $\pi$ are mathematically aligned during the advantage calculation.

**Sources:** [unirl/types/rollout_req.py:1-48](), [unirl/types/rollout_resp.py:1-42]()

## Deployment Modes

UniRL supports three primary deployment layouts for rollout engines, selectable via Hydra configuration:

| Mode | Description | Key Advantage |
| :--- | :--- | :--- |
| **Trainside** | Rollout runs in-process on the same GPUs as the FSDP training ranks. | No weight sync overhead; ratio=1 on the first update. |
| **Colocate** | Rollout runs as a separate process (e.g., SGLang server) on the same GPUs, time-sharing via sleep/wake. | High-throughput inference kernels with FSDP memory offloading. |
| **Separate** | Rollout runs on a distinct set of GPUs/nodes from the trainer. | Maximum throughput; enables massive rollout-to-train ratios. |

**Sources:** [README.md:31-39](), [unirl/trainer/pe.py:105-123]()

## Engine Taxonomy

UniRL provides five specialized engine types to cover the multimodal landscape:

### 1. Trainside Engine
The trainside engine performs sampling directly using the live FSDP-wrapped modules. Because it shares memory with the trainer, it requires no weight synchronization back-edge. In the `PETrainer`, it is used to sample the `PEPipeline` which composes AR and Diffusion stages [unirl/trainer/pe.py:109-119]().

### 2. SGLang Diffusion Engine
Used for high-performance diffusion sampling (e.g., SD3, Flux). It leverages SGLang's optimized kernels and supports the `FlowSDEStrategy` for bit-stable noise generation.

### 3. SGLangLLM Engine
The primary engine for Autoregressive (AR) models. It manages `TextSegment` objects, including tokens, log-probs, and sequence lengths. It supports hot-loading LoRA adapters via the `LocalLoraWeightSync` mechanism [DRPO/config.yaml:53-71]().

### 4. vLLM-Omni Engine
A specialized engine for unified models like **HunyuanImage3**. It supports dual-mode operation: `ar_recaption` (generating text prompts from images/noise) and `dit_recaption` (generating images from text) [examples/unified_model/hi3_vllmomni.yaml:124-154]().

### 5. Composed Engine
Used in Prompt Enhancement (PE) tasks. It chains multiple child engines (e.g., an AR engine for rewriting and a Diffusion engine for rendering) to form a complex fan-out rollout tree (Prompts $\to$ Rewrites $\to$ Images) [unirl/trainer/pe.py:1-19]().

**Sources:** [README.md:90-95](), [unirl/trainer/pe.py:1-19](), [examples/unified_model/hi3_vllmomni.yaml:124-154](), [DRPO/config.yaml:53-71]()

## System Architecture Diagrams

### Data Flow: Request to Response
This diagram illustrates how driver-side entities map to the rollout execution.

```mermaid
graph TD
    subgraph "Driver Space (Python)"
        A["RolloutReq [unirl/types/rollout_req.py]"] --> B["SamplingParams [unirl/types/sampling.py]"]
        A --> C["Sigmas (Source of Truth)"]
    end

    subgraph "Engine Space (Inference Backend)"
        D["BaseRolloutEngine [Contract]"]
        E["SGLang / vLLM-Omni / Trainside"]
    end

    subgraph "Response Space (Result)"
        F["RolloutResp [unirl/types/rollout_resp.py]"]
        G["RolloutTrack (AR/Diffusion)"]
        H["Segment (Text/Latent)"]
    end

    A -- "dispatch()" --> D
    D --> E
    E -- "generate()" --> F
    F --> G
    G --> H
```
**Sources:** [unirl/types/rollout_req.py:65-92](), [unirl/types/rollout_resp.py:72-104](), [unirl/trainer/pe.py:10-15]()

### Deployment Layout: Colocated SGLang
This diagram shows the "Code Entity Space" for a colocated setup using SGLang and FSDP.

```mermaid
graph LR
    subgraph "GPU Node (Process 1: Trainer)"
        T["ARTrainer [unirl/trainer/ar.py]"]
        B["FSDPBackend [unirl/train/backend/fsdp.py]"]
        S["LocalLoraWeightSync [unirl/distributed/weight_sync/lora.py]"]
    end

    subgraph "GPU Node (Process 2: SGLang Server)"
        E["SGLangLLMRolloutEngine [unirl/rollout/engine/sglang_llm/engine.py]"]
        L["LoRA Adapter Pool"]
    end

    T -- "1. sleep()" --> E
    B -- "2. train_step()" --> B
    T -- "3. wake_up()" --> E
    S -- "4. POST /load_lora_adapter" --> L
    L -- "5. Hot-swap weights" --> E
```
**Sources:** [DRPO/config.yaml:53-75](), [examples/unified_model/hi3_vllmomni.yaml:124-154](), [unirl/trainer/pe.py:82-84]()

## Child Pages
For deeper technical details on specific engine implementations and their configuration, see the following child pages:

*   [Trainside and SGLang Engines](#4.1): Details on in-process sampling and the SGLang-based LLM/Diffusion engines.
*   [vLLM-Omni Engine and Composed Engine](#4.2): Details on multimodal unified engines and the logic for chaining multiple rollout stages.

---

# Page: Trainside and SGLang Engines

# Trainside and SGLang Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)
- [examples/diffusion/flux2_klein_sglang.yaml](examples/diffusion/flux2_klein_sglang.yaml)
- [unirl/utils/prepare_dapo_math.py](unirl/utils/prepare_dapo_math.py)

</details>



This page describes the primary rollout engines used in UniRL for both diffusion and autoregressive (AR) models. It covers the in-process **Trainside** engine, which provides a zero-overhead baseline, and the **SGLang**-based engines (Diffusion and LLM), which offer high-throughput inference through specialized kernels and asynchronous execution.

## Trainside Rollout Engine

The Trainside engine (also referred to as the in-process engine) executes the rollout phase within the same process as the training loop [unirl/README.md:31-39](). It is primarily used for diffusion models (e.g., SD3) when the training and rollout weights are identical and no complex inference optimization is required [examples/diffusion/sd3_trainside.yaml:1-10]().

### Key Characteristics
- **Direct Sampling**: Calls the model's `diffuse` or `autoregress` methods directly without inter-process communication (IPC) [unirl/README.md:31-39]().
- **No Weight Sync**: Since it shares the same memory space as the trainer, no explicit weight synchronization is needed [unirl/README.md:31-39]().
- **Ratio Identity**: On the first update of a batch, the ratio $\pi/\mu$ is exactly 1.0 because the behavior policy and training policy are identical.
- **Memory Footprint**: Requires sufficient GPU memory to hold both the training gradients/optimizer states and the rollout activation buffers simultaneously.

**Sources:** [unirl/README.md:31-39](), [examples/diffusion/sd3_trainside.yaml:1-10]()

---

## SGLang Engines

SGLang engines offload the rollout phase to separate worker processes (often colocated on the same GPU via time-sharing) to leverage optimized inference kernels like FlashInfer or Triton-based attention [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:112-120](), [examples/diffusion/flux2_klein_sglang.yaml:160-165]().

### SGLang Diffusion Engine
The SGLang diffusion engine is used for high-speed sampling of Flow Matching or Diffusion models. It interacts with an upstream SGLang fork that registers specific model pipelines (e.g., FLUX.2-klein) and SDE kernels (e.g., DanceSDE) [examples/diffusion/flux2_klein_sglang.yaml:11-16]().

- **Data Flow**: The engine receives `RolloutReq` containing prompts, generates latents using the `DanceSDEStrategy` or `FlowSDEStrategy`, and returns a `RolloutResp` containing `LatentSegment` objects [examples/diffusion/flux2_klein_sglang.yaml:75-77](), [examples/diffusion/flux2_klein_sglang.yaml:160-167]().
- **LoRA Support**: Can hot-load trained LoRA adapters via a `POST /load_lora_adapter_from_tensors` endpoint to keep the rollout policy in sync with the trainer [DRPO/config.yaml:73-75]().

### SGLangLLM Engine
The `SGLangLLMRolloutEngine` is the standard engine for AR/LLM rollouts, such as Qwen3 training with DRPO [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:112-115]().

- **TextSegment Structure**: Outputs `TextSegment` objects containing tokens, log-probs, and lengths [DRPO/README.md:109-123]().
- **Thinking Mode**: Supports "Thinking" (CoT) through `chat_template_kwargs`, which must be synchronized with the training `pipeline` to avoid distribution shift [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:62-68](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:126-127]().
- **Concurrency**: Manages multiple samples per prompt (e.g., $n=8$) to support group-relative advantage estimation like GRPO or DRPO [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:11-14](), [DRPO/config.yaml:42-48]().

**Sources:** [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:112-120](), [examples/diffusion/flux2_klein_sglang.yaml:160-165](), [DRPO/README.md:109-123](), [DRPO/config.yaml:73-75]()

---

## Implementation and Data Flow

The rollout engine serves as the "Behavior Policy" ($\mu$) in the RL loop. The trainer dispatches prompts, and the engine returns the sampled trajectory along with the log-probabilities required for importance sampling ratios [DRPO/README.md:41-51]().

### Engine Interface Mapping

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Rollout Engine** | `SGLangLLMRolloutEngine` | Manages the SGLang server lifecycle and inference requests [unirl/rollout/engine/sglang_llm/engine.py](). |
| **Engine Config** | `SGLangLLMEngineConfig` | Defines `tp_size`, `mem_fraction_static`, and `max_new_tokens` [DRPO/config.yaml:56-60](). |
| **Output Data** | `TextSegment` | Container for `tokens`, `log_probs`, and `loss_mask` [DRPO/README.md:109-123](). |
| **Advantage** | `adv_normalization_scope` | Determines if advantages are normalized within a prompt group or globally [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:35-36](). |

### Diagram: Rollout to Algorithm Data Flow
This diagram shows how the SGLang engine outputs are consumed by the DRPO algorithm.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"]
        B["Model Response (CoT)"]
        C["Ground Truth Answer"]
    end

    subgraph "Code Entity Space (Rollout & Algorithm)"
        direction TB
        RE["SGLangLLMRolloutEngine"]
        TS["TextSegment"]
        AL["DRPO Algorithm"]
        MB["MathVerifyRewardScorer"]
        
        A -->|"RolloutReq"| RE
        RE -->|"sampling"| TS
        TS -->|"tokens & log_probs"| AL
        TS -->|"text"| MB
        MB -->|"reward"| AL
        AL -->|"_drpo_loss"| Loss["Training Loss"]
    end
```
**Sources:** [unirl/rollout/engine/sglang_llm/engine.py](), [DRPO/config.yaml:56-60](), [DRPO/README.md:109-123](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:146-148]()

---

## Weight Synchronization and Colocation

In most high-performance setups, the SGLang engine is **colocated** with the FSDP training shard. They share the same GPU but alternate execution [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:110-112]().

1.  **Sync Trigger**: Every $N$ rollouts (defined by `weight_sync_interval`), the trainer extracts weights [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:28]().
2.  **Sync Type**:
    *   **LoRA**: `LocalLoraWeightSync` extracts LoRA tensors and pushes them to SGLang [DRPO/config.yaml:76-80]().
    *   **Full Weights**: `TensorWeightSync` is used for full-parameter fine-tuning, requiring a larger `mem_fraction_static` reduction [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:128-134]().
3.  **Memory Management**: SGLang is configured with `mem_fraction_static` (e.g., 0.3 or 0.6) to leave headroom for FSDP's gradients and optimizer states [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:134](), [DRPO/config.yaml:67]().

### Diagram: Colocated Engine Memory & Sync
This diagram bridges the system architecture to the specific weight sync classes.

```mermaid
graph LR
    subgraph "GPU Memory"
        FSDP["FSDP Training Shard"]
        SGL["SGLang Server Process"]
    end

    subgraph "Sync Logic"
        LWS["LocalLoraWeightSync"]
        TWS["TensorWeightSync"]
    end

    FSDP --"Extracts Tensors"--> LWS
    LWS --"POST /load_lora_adapter"--> SGL
    
    FSDP --"All-Gather Full Weights"--> TWS
    TWS --"Push Dense Weights"--> SGL
    
    note1["mem_fraction_static"] -.-> SGL
```
**Sources:** [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:110-112](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:28](), [DRPO/config.yaml:76-80](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:134]()

---

# Page: vLLM-Omni Engine and Composed Engine

# vLLM-Omni Engine and Composed Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/trainer/unified_model.py](unirl/trainer/unified_model.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



This section covers the high-performance rollout engines used for multimodal generation and prompt enhancement. The **vLLM-Omni Engine** provides native support for unified models like HunyuanImage3 and HunyuanVideo, while the **Composed Engine** orchestrates multiple child engines to support multi-stage RL workflows like Prompt Enhancement (PE).

## vLLM-Omni Engine

The `VLLMOmniRolloutEngine` is designed to handle complex multimodal models that may operate in multiple modes (e.g., Autoregressive text generation and Diffusion image generation) within the same architecture [unirl/trainer/unified_model.py:1-7](). It is particularly utilized for **HunyuanImage3 (HI3)**, which uses a single MoE transformer backbone [unirl/trainer/unified_model.py:3-7]().

### Dual-Mode Modalities
The engine supports distinct "modalities" that determine which part of the unified backbone is activated [unirl/trainer/unified_model.py:14-17]():
*   `ar_recaption`: Operates in `mode="gen_text"` to transform an original prompt into $N$ "think/recaption" texts [unirl/trainer/unified_model.py:14-15]().
*   `dit_recaption`: Operates in `mode="gen_image"` to transform recaptions into $M$ images using distinct noise [unirl/trainer/unified_model.py:16-17]().

### Multi-GPU Partitioning
Unlike standard engines that bind to a whole Ray resource fraction, vLLM-Omni engines are often deployed as standalone Remotes anchored on specific GPUs [unirl/trainer/unified_model.py:27-31](). In a typical 8-GPU setup for HI3:
1.  **AR Engine**: Pins physical GPUs 0-3 [unirl/trainer/unified_model.py:32]().
2.  **DiT Engine**: Pins physical GPUs 4-7 [unirl/trainer/unified_model.py:32]().

This partitioning allows the trainer to wake/sleep engines independently during the "colocate memory dance," where FSDP train states are offloaded to CPU to make room for the engines during rollout [unirl/trainer/unified_model.py:33-35]().

### vLLM-Omni Engine Implementation
**Diagram: vLLM-Omni Dispatch and Modality Selection**
```mermaid
graph TD
    subgraph "Driver Side"
        A["UnifiedModelTrainer"] -- "generate(ar_req)" --> B["AR Remote Engine"]
        A -- "generate(dit_req)" --> C["DiT Remote Engine"]
    end

    subgraph "Worker Side (GPUs 0-3)"
        B -- "modality='ar_recaption'" --> B1["vLLM-Omni: gen_text"]
        B1 -- "returns" --> B2["TextSegment"]
    end

    subgraph "Worker Side (GPUs 4-7)"
        C -- "modality='dit_recaption'" --> C1["vLLM-Omni: gen_image"]
        C1 -- "returns" --> C2["LatentSegment"]
    end

    B2 -- "DP_SCATTER" --> A
    C2 -- "DP_SCATTER" --> A
```
Sources: [unirl/trainer/unified_model.py:12-35](), [examples/unified_model/hi3_vllmomni.yaml:124-154]()

## Composed Engine and Prompt Enhancement

The Composed Engine pattern (implemented via `PEPipeline` and `PETrainer`) chains an Autoregressive (AR) child engine with a Diffusion child engine to perform **Prompt Enhancement (PE)** [unirl/trainer/pe.py:1-6]().

### Data Flow and Lineage
The system uses a hierarchical `RolloutTrack` structure to maintain lineage across the stages [unirl/types/rollout_resp.py:3-13]():
1.  **AR Track**: The root track containing refined prompts. It groups samples by the original prompt ID [unirl/trainer/pe.py:10-13]().
2.  **Diffusion Track**: A child track containing images generated from the refined prompts. It groups samples by the AR sample ID [unirl/trainer/pe.py:10-13]().

### Reward Propagation
Because rewards (e.g., PickScore) are typically calculated on the final image, the `PETrainer` uses `propagate_rewards("mean")` to credit-assign the average image reward back to the AR "thinker" that produced the prompt [unirl/trainer/pe.py:12-13]().

**Diagram: Composed Engine Track Lineage**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Original Prompt"]
    end

    subgraph "Code Entity Space: RolloutResp"
        subgraph "RolloutTrack: 'ar'"
            T1["TextSegment (Refined 1)"]
            T2["TextSegment (Refined 2)"]
        end
        subgraph "RolloutTrack: 'diffusion'"
            I1["LatentSegment (Image 1a)"]
            I2["LatentSegment (Image 1b)"]
            I3["LatentSegment (Image 2a)"]
        end
    end

    P1 -- "RolloutReq.make_root_track" --> T1
    P1 -- "RolloutReq.make_root_track" --> T2
    T1 -- "RolloutTrack.fork_track" --> I1
    T1 -- "RolloutTrack.fork_track" --> I2
    T2 -- "RolloutTrack.fork_track" --> I3
```
Sources: [unirl/types/rollout_req.py:102-130](), [unirl/types/rollout_resp.py:159-172](), [unirl/trainer/pe.py:10-15]()

## DP_SCATTER Dispatch Pattern

When engines are deployed as standalone Remotes (common with vLLM-Omni), they return a single transport handle representing the entire batch [unirl/trainer/unified_model.py:89-91](). However, the training side is $N$-way Data Parallel (DP) and requires the batch to be sliced into per-rank shards.

### Driver-Side Hydration
The `deep_hydrate` function is used on the driver to resolve the `TensorMeta` proxies returned by the engines into real tensors [unirl/trainer/unified_model.py:86-106]().
*   It walks the nested structure (Batch, dict, list, tuple) [unirl/trainer/unified_model.py:109-127]().
*   It calls `_hydrate_tensor_meta` which performs a `ray.get` from the worker's object store [unirl/trainer/unified_model.py:95-97]().
*   Once hydrated, the driver can safely perform DP scattering to the training ranks [unirl/trainer/unified_model.py:91-93]().

### Engine Configuration Example (HunyuanImage3)
The following YAML snippet demonstrates the configuration of dual vLLM-Omni engines for a unified model training run.

| Parameter | AR Engine (ar_rollout) | DiT Engine (dit_rollout) |
| :--- | :--- | :--- |
| `modality` | `ar_recaption` | `dit_recapion` |
| `runtime.devices` | `0,1,2,3` | `4,5,6,7` |
| `enable_sleep_mode` | `true` | `true` |
| `target_class` | `VLLMOmniRolloutEngine` | `VLLMOmniRolloutEngine` |

Sources: [examples/unified_model/hi3_vllmomni.yaml:124-154](), [unirl/trainer/unified_model.py:27-35]()

## Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `VLLMOmniRolloutEngine` | `unirl/rollout/engine/vllm_omni/engine.py` | Primary engine for HI3/HunyuanVideo. |
| `UnifiedModelTrainer` | [unirl/trainer/unified_model.py:130]() | Orchestrates joint AR+DiT training on a shared backbone. |
| `PETrainer` | [unirl/trainer/pe.py:61]() | Orchestrates multi-engine prompt enhancement workflows. |
| `deep_hydrate` | [unirl/trainer/unified_model.py:86]() | Materializes `TensorMeta` on the driver for DP scattering. |
| `RolloutTrack.fork_track` | [unirl/types/rollout_resp.py:159]() | Creates a child track for multi-stage generation. |
| `propagate_rewards` | [unirl/types/rollout_resp.py]() | Assigns rewards from a child track to its parent track. |

Sources: [unirl/trainer/unified_model.py](), [unirl/trainer/pe.py](), [unirl/types/rollout_resp.py]()

---

# Page: Training Stack and FSDP Backend

# Training Stack and FSDP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/train/backend/fsdp.py](unirl/train/backend/fsdp.py)
- [unirl/train/fsdp_utils.py](unirl/train/fsdp_utils.py)
- [unirl/train/stack.py](unirl/train/stack.py)

</details>



The training subsystem in UniRL is responsible for the "optimizer half" of the RL loop. It manages model weights, gradient updates, and the orchestration of the training lifecycle. This system is divided into three primary layers: the **TrainStack** (the high-level driver), the **FSDPBackend** (the state and optimizer owner), and a set of **FSDP Utilities** (the distributed primitives).

### System Overview

The training architecture is designed to handle large-scale models using PyTorch Fully Sharded Data Parallel (FSDP). It supports advanced RL requirements such as multi-update mini-batching (replaying a rollout multiple times), gradient accumulation, and Exponential Moving Average (EMA) of weights.

#### Training Stack Architecture
The following diagram illustrates the relationship between the core training entities and their corresponding code implementations.

**Diagram: Training Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Layer"
        TS["TrainStack"]
        SA["StageAlgorithm"]
    end

    subgraph "State Layer"
        FB["FSDPBackend"]
        OPT["Optimizer/Scheduler"]
        EMA["EMA/Shadow"]
    end

    subgraph "Infrastructure Layer"
        FU["FSDP Utilities"]
        DCP["Distributed Checkpoint (DCP)"]
    end

    TS -- "orchestrates" --> SA
    TS -- "triggers step" --> FB
    FB -- "owns" --> OPT
    FB -- "manages" --> EMA
    FB -- "uses" --> FU
    FU -- "wraps" --> DCP

    style TS stroke-width:2px
    style FB stroke-width:2px
```
Sources: [unirl/train/stack.py:156-166](), [unirl/train/backend/fsdp.py:57-64](), [unirl/train/fsdp_utils.py:15-16]()

---

### 5.1 TrainStack: Mini-batch Sequencing and Multi-update
The `TrainStack` acts as the primary driver for a single training track. It coordinates the `StageAlgorithm` (which computes losses) and the `FSDPBackend` (which applies updates). 

Key responsibilities include:
*   **Rollout Alignment**: Moving training inputs (segments, conditions, advantages) from CPU/Ray IPC memory to the GPU device [unirl/train/stack.py:134-154]().
*   **Multi-update Lifecycle**: Implementing the `train_track` loop, which partitions a rollout into mini-batches and updates the model multiple times per rollout while keeping a consistent $\pi_{old}$ anchor via `prepare_segment` [unirl/train/stack.py:8-22]().
*   **Micro-batching**: Executing gradient accumulation by slicing mini-batches into smaller micro-batches to fit into GPU memory [unirl/train/stack.py:23-31]().

For details, see [TrainStack: Mini-batch Sequencing and Multi-update](#5.1).

Sources: [unirl/train/stack.py:1-31](), [unirl/train/stack.py:156-200]()

---

### 5.2 FSDPBackend: Model Wrapping and Optimizer
The `FSDPBackend` is the "Source of Truth" for the model's trainable state. It handles the structural preparation of the model before training begins.

Key features include:
*   **Structural Injection**: Injecting LoRA adapters, DiffusionNFT adapters, or mirror EMA weights into the model before FSDP wrapping [unirl/train/backend/fsdp.py:98-137]().
*   **Optimizer Management**: Building and stepping the optimizer and learning rate scheduler. It includes logic to skip updates if non-finite gradients (NaN/Inf) are detected [unirl/train/backend/fsdp.py:161-171]().
*   **Memory Management**: Providing `fsdp_onload` and `fsdp_offload` methods to move parameters between GPU and CPU, which is critical for "colocate" deployment modes where rollout and training share the same GPU [unirl/train/backend/fsdp.py:270-282]().

For details, see [FSDPBackend: Model Wrapping, LoRA Injection, and Optimizer](#5.2).

Sources: [unirl/train/backend/fsdp.py:1-9](), [unirl/train/backend/fsdp.py:57-150]()

---

### 5.3 FSDP Utilities: State Dict and CPU Offload
The `fsdp_utils` layer provides low-level primitives for interacting with sharded FSDP models. These utilities ensure that complex operations like checkpointing and gradient clipping work correctly in a distributed environment.

Key utilities include:
*   **Distributed Checkpointing (DCP)**: Functions like `gather_state_dict` and `load_model_state_dict` use DCP to efficiently collect or broadcast full model weights across the training mesh [unirl/train/fsdp_utils.py:15-49]().
*   **FSDP-Safe Clipping**: `clip_grad_norm` provides a fallback mechanism for gradient clipping when standard PyTorch methods fail due to mixed DTensor/Tensor types or CPU offloading [unirl/train/fsdp_utils.py:140-166]().
*   **Adapter Export**: Specialized logic to extract only LoRA or NFT (shadow) weights for lightweight inference deployment [unirl/train/fsdp_utils.py:106-138]().

For details, see [FSDP Utilities: State Dict, Gradient Clipping, and CPU Offload](#5.3).

Sources: [unirl/train/fsdp_utils.py:1-10](), [unirl/train/fsdp_utils.py:140-184]()

---

### Training Control Flow
The interaction between these components during a single training step is summarized below:

**Diagram: Training Step Flow**
```mermaid
sequenceDiagram
    participant TS as TrainStack
    participant FB as FSDPBackend
    participant SA as StageAlgorithm
    participant FU as FSDPUtils

    TS->>TS: _align_track_to_model()
    TS->>SA: prepare_segment(anchor_π_old)
    loop Mini-Batches
        TS->>FB: zero_grad()
        loop Micro-Batches
            TS->>SA: compute_loss_and_backward()
        end
        TS->>FB: optimizer_step()
        FB->>FU: clip_grad_norm()
        FB->>FB: EMA update
    end
    TS->>FB: on_rollout_end()
```
Sources: [unirl/train/stack.py:8-31](), [unirl/train/backend/fsdp.py:214-250](), [unirl/train/fsdp_utils.py:140-145]()

---

# Page: TrainStack: Mini-batch Sequencing and Multi-update

# TrainStack: Mini-batch Sequencing and Multi-update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/train/readme.md](unirl/train/readme.md)
- [unirl/train/stack.py](unirl/train/stack.py)

</details>



The `TrainStack` serves as the orchestration layer for the "train" phase of the RL loop (rollout → reward → advantage → **train** → sync). It is responsible for sequencing the data flow between a `RolloutTrack`, an RL algorithm (`StageAlgorithm`), and the distributed training backend (`FSDPBackend`). It manages the lifecycle of a training update, including mini-batch partitioning for multi-epoch replay, micro-batch gradient accumulation, and deferred gradient synchronization.

### Core Architecture and Lifecycle

The `TrainStack` (and its multi-track variant `UnifiedModelTrainStack`) manages the execution of `train_track`. This method encapsulates the entire process of moving data to the device, preparing the algorithm anchors, and executing the optimizer steps.

**Key Lifecycle Phases:**
1.  **Align**: Moving the `RolloutTrack` (segments, conditions, and advantages) from CPU/Host memory to the GPU device [unirl/train/stack.py:134-154]().
2.  **Prepare Segment**: Invoking `algorithm.prepare_segment` to freeze the $\pi_{old}$ (anchor) parameters. This is critical for algorithms like GRPO or PPO where the ratio is calculated against a fixed policy [unirl/train/stack.py:10-12]().
3.  **Mini-batch Loop**: Partitioning the local batch into `num_updates_per_batch` disjoint slices. Each slice corresponds to one full optimizer step [unirl/train/stack.py:11-12]().
4.  **Micro-batch Loop**: Inside each mini-batch, data is further sliced into micro-batches to fit into memory. Gradients are accumulated across these micro-batches [unirl/train/stack.py:25-27]().
5.  **On Rollout End**: Finalizing the update, which typically involves updating the EMA (Exponential Moving Average) shadow weights [unirl/train/stack.py:13-13]().

#### TrainStack Component Interaction
This diagram maps the natural language concepts of the training loop to the specific code entities in the `unirl/train` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rollout Data"]
        B["RL Algorithm"]
        C["Weight Updates"]
        D["Multi-epoch Replay"]
    end

    subgraph "Code Entity Space"
        A1["RolloutTrack"]
        B1["StageAlgorithm"]
        C1["FSDPBackend"]
        D1["num_updates_per_batch"]
        E1["TrainStack::train_track"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1

    E1 -- "aligns" --> A1
    E1 -- "calls prepare_segment" --> B1
    E1 -- "loops over" --> D1
    E1 -- "triggers optimizer_step" --> C1
```
Sources: [unirl/train/readme.md:32-49](), [unirl/train/stack.py:8-31]()

---

### Mini-batch and Micro-batch Sequencing

UniRL distinguishes between **mini-batches** (units of optimizer steps) and **micro-batches** (units of gradient accumulation).

*   **Mini-batches**: Controlled by `num_updates_per_batch`. If set > 1, the rollout batch is divided into $N$ equal slices. The `TrainStack` ensures that the anchor ($\pi_{old}$) is computed at the exact same geometry as the training forward pass to maintain numerical stability in `bf16` [unirl/train/stack.py:91-108]().
*   **Micro-batches**: Controlled by `micro_batch_size`. This allows training on large samples (e.g., high-resolution images or long sequences) that cannot fit in GPU memory simultaneously.

#### Data Flow and Slicing
The following diagram illustrates how a single `RolloutTrack` is partitioned during the `train_track` execution.

```mermaid
sequenceDiagram
    participant TS as TrainStack
    participant SA as StageAlgorithm
    participant FB as FSDPBackend

    TS->>TS: _align_track_to_model()
    TS->>SA: prepare_segment(resp_track)
    Note over TS, SA: Anchor (pi_old) frozen here

    loop Mini-batch (num_updates_per_batch)
        TS->>FB: zero_grad()
        loop Micro-batch (micro_batch_size)
            TS->>SA: compute_loss_and_backward()
            Note right of SA: Accumulates gradients
        end
        TS->>FB: optimizer_step()
        Note right of FB: clip -> step -> schedule
    end
    TS->>FB: on_rollout_end()
    Note right of FB: EMA update
```
Sources: [unirl/train/stack.py:186-224](), [unirl/train/stack.py:230-264]()

---

### Gradient Synchronization and Multi-update

To optimize performance, UniRL utilizes **deferred gradient synchronization** (`defer_grad_sync`). Instead of synchronizing gradients at every micro-batch, FSDP only triggers the `reduce_scatter` operation on the final micro-batch of an optimizer step [unirl/train/readme.md:85-89]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Multi-update Support** | Algorithm must set `supports_multi_update = True`. The `TrainStack` ctor enforces this if `num_updates_per_batch > 1` [unirl/train/stack.py:181-184](). |
| **Divisibility Check** | `num_updates_per_batch` must evenly divide the per-worker batch size to prevent ragged batches and DP desync [unirl/train/stack.py:101-106](). |
| **Grad Norm Safety** | `FSDPBackend.optimizer_step` silently skips updates if the grad norm is non-finite (Inf/NaN) to prevent parameter poisoning [unirl/train/readme.md:36-38](). |
| **Result Aggregation** | Results from multiple mini-batch updates are collapsed into a single `TrainStepResult` using `_aggregate_update_results`, averaging scalars and concatenating micro-batch metrics [unirl/train/stack.py:111-131](). |

Sources: [unirl/train/readme.md:58-66](), [unirl/train/stack.py:91-108](), [unirl/train/stack.py:111-131]()

---

### TrainStepResult and Metrics

The `TrainStepResult` dataclass is the primary vehicle for returning training telemetry to the `BaseTrainer`. It includes:
*   `loss`: The averaged loss across all micro-batches and mini-batches [unirl/train/stack.py:56-56]().
*   `grad_norm`: The global gradient norm (after FSDP reduction) [unirl/train/stack.py:57-57]().
*   `lr`: The learning rate after the optimizer step [unirl/train/stack.py:58-58]().
*   `micros`: A list of `AlgorithmStepResult` objects containing per-micro-batch metrics (e.g., KL divergence, policy ratios) [unirl/train/stack.py:60-60]().
*   `per_update`: A tuple of metric mappings for each mini-batch update, allowing high-resolution logging in WandB [unirl/train/stack.py:65-65]().

### UnifiedModelTrainStack
For models like **HunyuanImage3**, which utilize a shared backbone for multiple tasks (e.g., Autoregressive text and Diffusion image generation), the `UnifiedModelTrainStack` coordinates two separate `StageAlgorithm` instances. It ensures that gradients from both tasks are accumulated into the shared backbone parameters before a single `optimizer_step` is performed [unirl/train/readme.md:47-49]().

Sources: [unirl/train/stack.py:52-65](), [unirl/train/readme.md:47-49]()

---

# Page: FSDPBackend: Model Wrapping, LoRA Injection, and Optimizer

# FSDPBackend: Model Wrapping, LoRA Injection, and Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/train/backend/fsdp.py](unirl/train/backend/fsdp.py)
- [unirl/train/configs.py](unirl/train/configs.py)
- [unirl/train/inject.py](unirl/train/inject.py)

</details>



The `FSDPBackend` is the central authority for the training state of a single model track. It manages the structural transformation of a `Bundle`'s trainable module—including LoRA injection, DiffusionNFT adapter setup, and FSDP wrapping—while owning the lifecycle of the optimizer, learning rate scheduler, and Exponential Moving Average (EMA) states [unirl/train/backend/fsdp.py:1-9]().

## System Architecture and Data Flow

The `FSDPBackend` operates as a `Remote` object within the distributed runtime. It is responsible for taking a raw model from a `Bundle` and preparing it for distributed training.

### Initialization and Model Transformation
Upon construction, the backend performs a sequence of destructive and constructive mutations on the model in a specific order:
1.  **Adapter Injection**: Injects LoRA or DiffusionNFT (dual-adapter) layers before the model is sharded [unirl/train/backend/fsdp.py:98-119]().
2.  **Mirror Injection**: If full-parameter EMA is enabled, it registers "shadow" parameters [unirl/train/backend/fsdp.py:121-122]().
3.  **FSDP Wrapping**: Wraps the model using PyTorch FSDP2, applying sharding strategies, mixed precision, and activation checkpointing [unirl/train/backend/fsdp.py:124-137]().
4.  **Materialization**: Triggers the `bundle.materialize()` call to load weights into the now-sharded structure [unirl/train/backend/fsdp.py:139-141]().
5.  **Deferred Ops**: Executes operations that were queued during injection (like weight initialization) which could only run after the parameters were materialized [unirl/train/backend/fsdp.py:150]().

### Code Entity Mapping: Structural Injection

The following diagram illustrates how the `FSDPBackend` transforms a `Bundle` into a trainable FSDP module.

| Natural Language Concept | Code Entity |
| :--- | :--- |
| **Model Source** | `unirl.models.types.bundle.Bundle` [unirl/train/backend/fsdp.py:69]() |
| **LoRA Injector** | `unirl.train.inject.inject_lora` [unirl/train/inject.py:49]() |
| **NFT (Dual LoRA)** | `unirl.train.inject.inject_nft` [unirl/train/inject.py:92]() |
| **Full Model EMA** | `unirl.train.inject.inject_mirror` [unirl/train/inject.py:155]() |
| **FSDP Wrapper** | `unirl.train.inject.fsdp_wrap` [unirl/train/inject.py:189]() |

```mermaid
graph TD
    subgraph "FSDPBackend.__init__"
        B["Bundle.transformer"] --> L["inject_lora / inject_nft"]
        L --> M["inject_mirror (Optional)"]
        M --> W["fsdp_wrap (FSDP2)"]
        W --> MAT["Bundle.materialize()"]
        MAT --> DEF["apply_deferred_ops"]
    end
    
    DEF --> OPT["build_optimizer"]
    OPT --> SCH["build_lr_scheduler"]
    SCH --> EMA["EMA (Shadow Handle)"]
```
Sources: [unirl/train/backend/fsdp.py:94-168](), [unirl/train/inject.py:37-204]()

## Optimizer Step and Gradient Management

The `optimizer_step` function encapsulates the core update logic. It handles gradient clipping, optimizer updates, and EMA maintenance.

### The Update Lifecycle
1.  **Gradient Sync**: If `defer_grad_sync` is enabled (ZeRO-2), it manually triggers the FSDP gradient reduce-scatter [unirl/train/backend/fsdp.py:220-221]().
2.  **Clipping**: Calculates the global gradient norm across the FSDP mesh and clips it [unirl/train/backend/fsdp.py:223-224]().
3.  **Finite Check**: If the norm is non-finite (Inf/NaN), the entire step is skipped to prevent model corruption [unirl/train/backend/fsdp.py:226-228]().
4.  **Step**: Executes `optimizer.step()` and `scheduler.step()` [unirl/train/backend/fsdp.py:230-233]().
5.  **EMA Update**: If an EMA timing of `optimizer_step` is configured, it updates the shadow weights [unirl/train/backend/fsdp.py:235-236]().

### Optimizer Step Sequence

```mermaid
sequenceDiagram
    participant FB as FSDPBackend
    participant F2 as FSDP2_Internal
    participant OPT as Optimizer
    participant EMA as EMA_Module

    FB->>F2: set_grad_sync(True) if deferred
    FB->>FB: clip_grad_norm()
    alt Norm is Finite
        FB->>OPT: step()
        FB->>FB: scheduler.step()
        FB->>EMA: update() if timing=="optimizer_step"
    else Norm is NaN/Inf
        FB->>FB: Skip Step (Log Warning)
    end
    FB->>FB: zero_grad()
```
Sources: [unirl/train/backend/fsdp.py:215-244](), [unirl/train/fsdp_utils.py:36]()

## Memory Management: Onload and Offload

For "colocated" deployment (where training and rollout share the same GPU), the `FSDPBackend` provides `onload` and `offload` methods to manage GPU memory.

*   **`offload()`**: Moves FSDP-sharded parameters and optimizer states to CPU memory. This is typically called before a rollout phase begins to free up VRAM for the inference engine [unirl/train/backend/fsdp.py:276-278]().
*   **`onload()`**: Moves parameters and optimizer states back to the GPU. This is called before the training phase begins [unirl/train/backend/fsdp.py:272-274]().

These methods leverage `fsdp_offload` and `fsdp_onload` utilities which specifically handle the sharded `DTensor` structures used by FSDP2 [unirl/train/fsdp_utils.py:37-38]().

Sources: [unirl/train/backend/fsdp.py:271-278](), [unirl/train/fsdp_utils.py:37-38]()

## Checkpointing and Evaluation

The backend manages the persistence of the training state via Distributed Checkpointing (DCP).

### Save/Load Collectives
*   **`save_checkpoint`**: Gathers the sharded model and optimizer states. It uses `gather_state_dict` to produce a CPU-side state dict on Rank 0 for saving [unirl/train/backend/fsdp.py:285-304]().
*   **`load_checkpoint`**: Broadcasts the state dict from Rank 0 and loads it into the sharded parameters and optimizer [unirl/train/backend/fsdp.py:306-324]().

### EMA Swap for Evaluation
During evaluation, the model's active weights (e.g., the "default" LoRA adapter) need to be replaced with the EMA weights (e.g., the "old" shadow adapter).
*   **`swap_ema()`**: Uses the `Shadow` handle's `swap_in` or `swap_out` functions to toggle between training and evaluation weights [unirl/train/backend/fsdp.py:246-258]().
*   This is crucial for DiffusionNFT, where the `old` adapter represents the stabilized policy used for rollout and evaluation [unirl/train/backend/fsdp.py:98-109]().

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `swap_ema(True)` | Activate Eval Weights | Calls `shadow.swap_in()` [unirl/train/backend/fsdp.py:254]() |
| `swap_ema(False)` | Restore Train Weights | Calls `shadow.swap_out()` [unirl/train/backend/fsdp.py:256]() |

Sources: [unirl/train/backend/fsdp.py:246-258](), [unirl/train/inject.py:143-147](), [unirl/train/fsdp_utils.py:39-42]()

---

# Page: FSDP Utilities: State Dict, Gradient Clipping, and CPU Offload

# FSDP Utilities: State Dict, Gradient Clipping, and CPU Offload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/train/fsdp_utils.py](unirl/train/fsdp_utils.py)

</details>



The `fsdp_utils` module provides a specialized abstraction layer over PyTorch Fully Sharded Data Parallel (FSDP2). It addresses critical challenges in distributed RL training, such as unified checkpointing via Distributed Checkpoint (DCP), memory management for colocated deployment, and robust gradient clipping for hybrid parameter types.

## State Dict Management

UniRL utilizes PyTorch's Distributed Checkpoint (DCP) `state_dict` API to handle model and optimizer weights. Unlike standard `state_dict()` calls, which return local shards on each rank, these utilities coordinate collectives to gather full states on Rank 0 or broadcast weights from Rank 0 to all workers.

### Model State Dict
*   **`gather_state_dict(model)`**: Performs a Rank-0 DCP gather. It returns the full, unsharded state dictionary on Rank 0 and an empty dictionary on all other ranks [unirl/train/fsdp_utils.py:15-27](). It automatically applies CPU offload during the gather to prevent OOM on the master rank [unirl/train/fsdp_utils.py:19-21]().
*   **`load_model_state_dict(model, state_dict, strict=True)`**: Broadcasts a full state dictionary from Rank 0 to all ranks. It supports partial loading (e.g., for adapter-only checkpoints) when `strict=False` [unirl/train/fsdp_utils.py:30-47]().

### Optimizer State Dict
*   **`gather_optimizer_state_dict(model, optimizer)`**: Gathers the optimizer state (e.g., momentum buffers). Under FSDP2, standard `optimizer.state_dict()` returns `DTensor` shards; this utility ensures unsharded CPU tensors keyed by Parameter FQN are returned to Rank 0 [unirl/train/fsdp_utils.py:50-68]().
*   **`load_optimizer_state_dict(model, optimizer, state_dict)`**: Re-shards and loads the optimizer state across the mesh [unirl/train/fsdp_utils.py:71-88]().

### Adapter Export
For inference and publishing, UniRL provides filters to extract specific parameters from a full state dict:
*   **`lora_state_dict`**: Filters the gathered state dict for keys containing LoRA patterns [unirl/train/fsdp_utils.py:106-119]().
*   **`nft_state_dict`**: Specifically targets DiffusionNFT shadow adapters (typically identified by the `.old.` token) for checkpointing the reference policy [unirl/train/fsdp_utils.py:122-137]().

### Data Flow: State Dict Gathering
The following diagram illustrates how distributed shards are consolidated into a unified state dict.

**State Dict Consolidation Flow**
```mermaid
graph TD
    subgraph "Distributed Mesh (Ranks 0-N)"
        R0["Rank 0: Shard A"]
        R1["Rank 1: Shard B"]
        RN["Rank N: Shard Z"]
    end

    subgraph "fsdp_utils.gather_state_dict"
        DCP["torch.distributed.checkpoint"]
        COLL["Collective All-Gather (CPU Offload)"]
    end

    R0 --> DCP
    R1 --> DCP
    RN --> DCP
    DCP --> COLL
    COLL --> FINAL["Full State Dict (Rank 0 Only)"]
    COLL --> EMPTY["Empty Dict (Ranks 1-N)"]
```
Sources: [unirl/train/fsdp_utils.py:15-27](), [unirl/train/fsdp_utils.py:50-68]()

---

## Memory Management: Offload and Onload

In colocated deployment (where the Training Stack and Rollout Engine share the same GPU), memory must be strictly managed. `fsdp_utils` provides mechanisms to swap model weights between VRAM and RAM.

### Implementation Details
*   **`fsdp_offload(model)`**: Moves FSDP-wrapped parameters and gradients to CPU. It specifically avoids touching `meta` tensors [unirl/train/fsdp_utils.py:169-184](). This is critical for large models (e.g., 80B) where auxiliary modules (like VAE or ViT) may remain on `meta` to save space [unirl/train/fsdp_utils.py:172-177]().
*   **`fsdp_onload(model)`**: Moves the parameters back to the designated accelerator device (e.g., CUDA) [unirl/train/fsdp_utils.py:199-204]().

### Meta-Probe Guard
The `fsdp_offload` function includes a "Meta-Probe" [unirl/train/fsdp_utils.py:179-185](). It logs exactly which parameters remain on the `meta` device. This ensures that only intended "frozen aux" modules are unmaterialized, preventing silent failures where a required training layer is accidentally left as a `meta` tensor.

Sources: [unirl/train/fsdp_utils.py:169-204]()

---

## FSDP-Safe Gradient Clipping

Standard `torch.nn.utils.clip_grad_norm_` often fails in FSDP2 environments when dealing with mixed parameter types (standard `Tensor` vs. `DTensor`) or when `cpu_offload` is enabled.

**`clip_grad_norm(params, max_norm)`** implements a robust fallback logic:
1.  **Primary Path**: Attempts the standard PyTorch clipping [unirl/train/fsdp_utils.py:152-153]().
2.  **Fallback Path**: If a `RuntimeError` occurs due to "mixed torch.Tensor and DTensor" or missing CPU backends for collectives, it triggers `_global_clip_for_sharded_grads` [unirl/train/fsdp_utils.py:154-166]().
3.  **Manual Calculation**: The fallback manually calculates the L2 norm across the distributed mesh. It uses `local_view` to access underlying data [unirl/train/fsdp_utils.py:91-95](), computes the local sum of squares, and performs a `dist.all_reduce` to get the global norm before scaling [unirl/train/fsdp_utils.py:214-230]().

**Gradient Clipping Logic**
```mermaid
graph TD
    START["clip_grad_norm(params)"] --> TRY["Try torch.nn.utils.clip_grad_norm_"]
    TRY -- "Success" --> END["Return Norm"]
    TRY -- "RuntimeError (Mixed Tensors)" --> FALLBACK["_global_clip_for_sharded_grads"]
    TRY -- "RuntimeError (CPU Backend)" --> FALLBACK
    
    subgraph "Fallback Mechanism"
        LOCAL["Sum squares of local_view(p.grad)"]
        REDUCE["dist.all_reduce(sum_sq)"]
        SCALE["p.grad.detach().mul_(clip_coef)"]
    end
    
    FALLBACK --> LOCAL
    LOCAL --> REDUCE
    REDUCE --> SCALE
    SCALE --> END
```
Sources: [unirl/train/fsdp_utils.py:140-167](), [unirl/train/fsdp_utils.py:207-234]()

---

## Summary of Key Functions

| Function | Role | Context |
| :--- | :--- | :--- |
| `gather_state_dict` | Consolidation | Checkpointing full model to disk from Rank 0 [unirl/train/fsdp_utils.py:15](). |
| `load_model_state_dict` | Distribution | Resuming training or loading pre-trained weights [unirl/train/fsdp_utils.py:30](). |
| `clip_grad_norm` | Stability | Preventing gradient explosion in sharded training [unirl/train/fsdp_utils.py:140](). |
| `fsdp_offload` | Memory | Freeing VRAM for Rollout Engines in colocate mode [unirl/train/fsdp_utils.py:169](). |
| `local_view` | Access | Extracting the raw local `Tensor` from a sharded `DTensor` [unirl/train/fsdp_utils.py:91](). |
| `is_materialized` | Validation | Checking if any parameters remain on the `meta` device [unirl/train/fsdp_utils.py:98](). |

Sources: [unirl/train/fsdp_utils.py:1-234]()

---

# Page: Distributed Runtime

# Distributed Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/trainer/base.py](unirl/trainer/base.py)

</details>



The UniRL distributed runtime provides the infrastructure for orchestrating large-scale RL training across heterogeneous GPU clusters. It abstracts away the complexities of Ray actor management, device topology, and high-performance tensor movement. The system is built on three pillars: a **Worker/Handle model** for remote execution, a **Tensor Data Plane** for efficient cross-process data sharing, and a **Weight Synchronization** back-edge to keep rollout engines and training stacks aligned.

## Worker Model and Dispatching

UniRL uses a hierarchical model to manage distributed computation. At the lowest level, a `Worker` [unirl/distributed/group/worker.py:16-17]() is a Ray actor assigned to a specific GPU. These workers are organized into a `DevicePool` [unirl/distributed/group/device_pool.py:16-17](), which represents the physical topology of the cluster.

High-level components (like Rollout Engines or Reward Scorers) are implemented as `Remote` objects. A `Remote` is a named role that exists on a subset of workers. The driver interacts with these via a `Handle` [unirl/distributed/group/handle.py:15-16](), which manages the fan-out of requests and the fan-in of results.

### Dispatch Modes
When a `Handle` invokes a method, it uses one of four dispatch modes to distribute data across the workers:
*   **BROADCAST**: Sends the same input to all workers.
*   **SCATTER**: Splits the input list across workers.
*   **DP_SCATTER**: Specialized for Data Parallelism, ensuring inputs are aligned with the worker's rank in a specific group.
*   **DP_SCATTER_HEAD**: Similar to DP_SCATTER but only sends data to the "head" worker of a DP group (e.g., for global operations).

### System Topology Diagram
The following diagram illustrates how the driver orchestrates `Remote` instances across a `DevicePool`.

**Driver to Worker Orchestration**
```mermaid
graph TD
    subgraph "Driver Process"
        D["BaseTrainer"] -- "owns" --> DP["DevicePool"]
        D -- "invokes" --> H["Handle"]
    end

    subgraph "Ray Cluster (DevicePool)"
        subgraph "Node 1"
            W0["Worker (GPU 0)"]
            W1["Worker (GPU 1)"]
        end
        subgraph "Node 2"
            W2["Worker (GPU 2)"]
            W3["Worker (GPU 3)"]
        end
    end

    H -- "Dispatch (e.g. SCATTER)" --> W0
    H -- "Dispatch (e.g. SCATTER)" --> W1
    H -- "Dispatch (e.g. SCATTER)" --> W2
    H -- "Dispatch (e.g. SCATTER)" --> W3

    W0 -- "hosts" --> R0["Remote Instance"]
    W1 -- "hosts" --> R1["Remote Instance"]
```
Sources: [unirl/distributed/group/device_pool.py:16-40](), [unirl/distributed/group/handle.py:15-30](), [unirl/trainer/base.py:74-82]()

For details, see [Worker Model: Remote, Handle, and Dispatch Modes](#6.1).

---

## Tensor Data Plane

The Tensor Data Plane handles the movement of massive tensors (activations, log-probs, latents) between the Rollout Engine, Reward System, and Training Stack. To avoid expensive serialization and RPC overhead, UniRL uses a "dehydrate/hydrate" pattern via the `TensorMeta` proxy.

Instead of sending raw tensors over Ray RPC, workers send a `TensorMeta` object—a small metadata handle. The actual tensor data remains in a high-performance backend and is only "hydrated" (fetched) when needed by the consumer.

### Transport Backends
The system supports three primary backends, configured via `transport_kind` [unirl/trainer/base.py:79-80]():
1.  **colocate_store**: Uses shared memory for workers on the same node.
2.  **gpu_store**: Keeps tensors in GPU memory (for same-process access).
3.  **transfer_queue**: A global backend (e.g., Mooncake RDMA) for cross-node zero-copy transfers.

### Data Flow Diagram
This diagram shows the relationship between code entities involved in tensor movement.

**Tensor Dehydration and Hydration**
```mermaid
graph LR
    subgraph "Producer (e.g. RolloutEngine)"
        T["torch.Tensor"] -- "dehydrate()" --> TM["TensorMeta"]
        TM -- "stores data in" --> B["Transport Backend"]
    end

    subgraph "Control Plane (Ray RPC)"
        TM -- "sent via RPC" --> D["Driver / Consumer"]
    end

    subgraph "Consumer (e.g. TrainStack)"
        D -- "hydrate(TM)" --> T2["torch.Tensor"]
        T2 -- "fetches from" --> B
    end
```
Sources: [unirl/trainer/base.py:14-27](), [unirl/distributed/group/device_pool.py:127-133]()

For details, see [Tensor Data Plane: TensorMeta, Transport Backends, and Layouts](#6.2).

---

## Weight Synchronization

In RL, the Rollout Engine must use the same weights as the Training Stack to ensure the policy gradients are valid. Since training happens on a "train mesh" (often using FSDP), and rollout may happen on a different set of workers (separate layout) or the same workers (colocate layout), UniRL implements a robust weight synchronization back-edge.

The `sync()` operation is a collective operation. Depending on the deployment layout and whether LoRA or full-parameter tuning is used, one of five handlers is selected:
*   **LocalLoraWeightSync**: In-process update (Trainside).
*   **RemoteLoraWeightSync**: RPC-based update for separate LoRA.
*   **NCCLWeightSync**: High-speed GPU-to-GPU sync for full weights.
*   **TensorWeightSync / IPCWeightSync**: Optimized shared-memory transfers.

The system uses a `param_prefix` routing mechanism to ensure the correct weights are applied to the correct sub-modules in the rollout engine, and performs a checksum verification for LoRA adapters to prevent silent drift.

Sources: [unirl/trainer/base.py:102-103](), [unirl/distributed/group/device_pool.py:120-125]()

For details, see [Weight Synchronization: LoRA and Full-Weight Sync](#6.3).

---

# Page: Worker Model: Remote, Handle, and Dispatch Modes

# Worker Model: Remote, Handle, and Dispatch Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/trainer/base.py](unirl/trainer/base.py)
- [unirl/trainer/diffusion.py](unirl/trainer/diffusion.py)

</details>



The UniRL distributed runtime is built upon a hierarchical abstraction layer that manages GPU resources via Ray actors, facilitates cross-process object communication, and provides structured patterns for data distribution across the cluster.

## Worker: The Physical Execution Unit

A **Worker** is the fundamental unit of computation in UniRL, typically represented as a single Ray actor pinned to one GPU [unirl/distributed/group/device_pool.py:10-15]().

### DevicePool and Topology
The `DevicePool` orchestrates the lifecycle and topology of these Workers. It abstracts the physical layout (nodes, devices per node) into a logical pool of actors [unirl/distributed/group/device_pool.py:75-81]().

*   **Initialization**: The `BaseTrainer` initializes a `DevicePool` based on the configuration (`num_devices`, `devices_per_node`, `workers_per_device`) [unirl/trainer/base.py:74-82]().
*   **Placement Scopes**: Computational roles (Trainers, Rollout Engines) are assigned to Workers using the `placement` context manager. This allows for flexible resource partitioning, such as splitting a cluster between training and rollout slabs [unirl/trainer/diffusion.py:115-137]().

**Sources:** [unirl/distributed/group/device_pool.py:1-100](), [unirl/trainer/base.py:74-82](), [unirl/trainer/diffusion.py:115-137]()

## Remote and Handle: The Logical Programming Model

UniRL uses a "Remote-Handle" pattern to manage distributed objects. This allows the driver (CPU/Rank 0) to orchestrate complex GPU operations as if they were local function calls.

| Component | Description | Implementation |
| :--- | :--- | :--- |
| **Remote** | A distributed object residing on one or more Workers. | `unirl.distributed.group.placement.Remote` |
| **Handle** | A driver-side proxy that manages a collection of Remotes. | `unirl.distributed.group.placement.Handle` |
| **Placement** | A context manager that defines which Workers a `Remote` should be instantiated on. | `unirl.distributed.group.placement.placement` |

### Code Entity Mapping: Driver to Worker
The following diagram illustrates how driver-side code entities interact with remote Worker actors.

**Diagram: Remote-Handle Entity Mapping**
```mermaid
graph TD
    subgraph "Driver Process (CPU)"
        D_Trainer["DiffusionTrainer"] -- "owns" --> D_Handle["Handle (Proxy)"]
        D_Handle -- "dispatch(SCATTER)" --> D_Call["Remote Method Call"]
    end

    subgraph "Ray Worker 0 (GPU 0)"
        W0_Remote["Remote Object Instance"]
        W0_Remote -- "executes" --> W0_Method["pipeline.diffuse()"]
    end

    subgraph "Ray Worker 1 (GPU 1)"
        W1_Remote["Remote Object Instance"]
        W1_Remote -- "executes" --> W1_Method["pipeline.diffuse()"]
    end

    D_Call -. "RPC" .-> W0_Remote
    D_Call -. "RPC" .-> W1_Remote
```
**Sources:** [unirl/distributed/group/placement.py:1-50](), [unirl/trainer/diffusion.py:154-160]()

## Dispatch Modes

When the driver invokes a method on a `Handle`, it uses a **Dispatch Mode** to determine how arguments are distributed across the underlying `Remote` instances.

### 1. BROADCAST
The same argument is sent to every Worker in the `Handle`. This is typically used for configuration updates or global signals.

### 2. SCATTER
The input data (usually a list) is partitioned, and each Worker receives a distinct slice. This is the standard mode for distributed rollout generation where prompts are split across GPUs [unirl/trainer/diffusion.py:204-210]().

### 3. DP_SCATTER (Data Parallel Scatter)
Specifically designed for FSDP/Data Parallel contexts. It ensures that the data is partitioned according to the `world_size` of the training mesh, allowing each rank to process its specific shard of a mini-batch.

### 4. DP_SCATTER_HEAD
A specialized variant of `DP_SCATTER` where only the "head" (Rank 0) of a specific sub-group performs the operation, often used for logging or checkpointing tasks that should not be redundant across a data-parallel group.

**Sources:** [unirl/distributed/group/placement.py:80-120](), [unirl/trainer/diffusion.py:204-210]()

## Deployment Layouts

The interaction between Workers is governed by the `layout` configuration, which determines the physical proximity of training and rollout components.

### Colocate Layout
In the `colocate` layout, the Training Stack and the Rollout Engine reside on the same set of Workers (GPUs) [unirl/trainer/diffusion.py:132-137]().
*   **Memory Management**: Since both roles share GPU VRAM, UniRL performs a "memory dance" where FSDP parameters/optimizer states are offloaded to CPU during rollout and onloaded before training [unirl/trainer/diffusion.py:56-61]().
*   **Weight Sync**: Uses `TensorWeightSync` or `IPCWeightSync` for fast, local memory copies [unirl/trainer/diffusion.py:136-137]().

### Separate Layout
In the `separate` layout, the cluster is split into two disjoint "slabs": one for training and one for rollout [unirl/trainer/diffusion.py:115-129]().
*   **Communication**: Requires `NCCLWeightSync` to move weights across the network between the training slab and the rollout slab [unirl/trainer/diffusion.py:121-123]().
*   **Efficiency**: Allows for continuous training/rollout pipelining if resources are sufficient, as neither role competes for the same GPU memory.

**Diagram: Data Flow in Dispatch Modes**
```mermaid
graph LR
    subgraph "Driver"
        Data["[Prompt_A, Prompt_B, Prompt_C, Prompt_D]"]
    end

    subgraph "SCATTER Mode"
        Data -- "Slice 0" --> W0["Worker 0: [Prompt_A, Prompt_B]"]
        Data -- "Slice 1" --> W1["Worker 1: [Prompt_C, Prompt_D]"]
    end

    subgraph "BROADCAST Mode"
        Cfg["SamplingConfig"] -- "Same" --> W0_B["Worker 0: SamplingConfig"]
        Cfg -- "Same" --> W1_B["Worker 1: SamplingConfig"]
    end
```
**Sources:** [unirl/trainer/diffusion.py:48-61](), [unirl/trainer/diffusion.py:115-137](), [unirl/trainer/base.py:74-82]()

---

# Page: Tensor Data Plane: TensorMeta, Transport Backends, and Layouts

# Tensor Data Plane: TensorMeta, Transport Backends, and Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/diffusion/flux2_klein_sglang.yaml](examples/diffusion/flux2_klein_sglang.yaml)
- [unirl/trainer/base.py](unirl/trainer/base.py)
- [unirl/utils/prepare_dapo_math.py](unirl/utils/prepare_dapo_math.py)

</details>



The Tensor Data Plane is the high-performance communication layer of UniRL. It abstracts the movement of large tensors (activations, log-probs, latents) between heterogeneous components—such as the Rollout Engine, the Reward Service, and the Trainer—using a proxy pattern that minimizes serialization overhead and maximizes hardware-specific transport efficiency.

## The TensorMeta Proxy Pattern

UniRL uses a "dehydrate/hydrate" pattern to move tensors across process boundaries without eagerly serializing raw bytes into RPC payloads.

1.  **Dehydration**: When a `torch.Tensor` needs to be sent to another worker, it is "dehydrated" into a `TensorMeta` object. This metadata contains the tensor's shape, dtype, and a unique reference (handle) to its location in a transport backend [unirl/distributed/tensor/meta.py:1-50]().
2.  **Hydration**: The receiving worker "hydrates" the `TensorMeta` back into a live `torch.Tensor` by looking up the handle in its local instance of the same transport backend [unirl/distributed/tensor/meta.py:51-80]().

### Data Flow: Tensor Dehydration to Hydration

The following diagram illustrates how a tensor is moved from a Rollout Worker to a Trainer using the `TensorMeta` proxy.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Sender** | Dehydrates tensor into metadata | `TensorMeta.dehydrate(tensor)` |
| **Transport** | Stores raw bytes | `TensorTransport.put(tensor)` |
| **Receiver** | Hydrates metadata into tensor | `TensorMeta.hydrate()` |

**Diagram: Tensor Proxy Lifecycle**
```mermaid
sequenceDiagram
    participant W as "Rollout Worker"
    participant B as "Transport Backend"
    participant T as "Trainer (Driver/Worker)"

    Note over W: Generate [16, 4, 64, 64] Latents
    W->>B: put(tensor) -> returns handle_id
    W->>W: meta = TensorMeta(shape, dtype, handle_id)
    W->>T: Dispatch RPC(meta)
    Note over T: Receives meta
    T->>B: get(handle_id)
    B-->>T: returns torch.Tensor
    Note over T: Hydrated for Optimization
```
Sources: `unirl/distributed/tensor/meta.py:1-80`(), `unirl/distributed/tensor/transport.py:1-40`()

---

## Transport Backends

UniRL supports three primary transport backends, selected via the `transport_kind` configuration key [unirl/trainer/base.py:79-80]().

### 1. Colocate Store (`colocate_store`)
Used when the Rollout Engine and Trainer share the same process (e.g., `TrainsideRolloutEngine`).
*   **Implementation**: A simple local dictionary mapping UUIDs to `torch.Tensor` objects.
*   **Cost**: Zero-copy (pointer swap).
*   **Scope**: Intra-process only.

### 2. GPU Store (`gpu_store`)
Used for multi-process deployments on the same physical node where Ray's shared memory or IPC can be utilized.
*   **Implementation**: Leverages Ray's object store or shared GPU memory buffers.
*   **Cost**: Low (IPC overhead).

### 3. Transfer Queue / Mooncake RDMA (`transfer_queue`)
The high-performance backend for multi-node clusters, specifically optimized for RDMA-capable hardware (e.g., Mooncake).
*   **Implementation**: Uses a `TransferQueueRuntime` to manage zero-copy RDMA buffers [unirl/trainer/base.py:30-35]().
*   **Lifecycle**: The driver bootstraps the controller and storage backend via `init_transfer_queue` [unirl/trainer/base.py:14-27]().
*   **Reclamation**: To prevent memory leaks in RDMA buffers, the `BaseTrainer` installs a `_train_step_reset_hook` that calls `_reset_transport_buffers()` after every training step to reclaim per-rollout buffers [unirl/trainer/base.py:112-139]().

| Backend | Configuration | Typical Layout |
| :--- | :--- | :--- |
| **Colocate Store** | `transport_kind: colocate_store` | `trainside` |
| **GPU Store** | `transport_kind: gpu_store` | `colocate` (multi-process) |
| **Transfer Queue** | `transport_kind: transfer_queue`| `separate` (multi-node) |

Sources: `unirl/trainer/base.py:14-49`(), `unirl/trainer/base.py:112-139`()

---

## Deployment Layouts and Movement Cost

The physical placement of workers determines the transport overhead. These layouts are configured in the Hydra recipes (e.g., `examples/diffusion/flux2_klein_sglang.yaml`).

### Trainside Layout
The Rollout Engine runs inside the Trainer's FSDP process.
*   **Pros**: Zero communication cost for tensors; no weight synchronization needed.
*   **Cons**: Rollout and Training compete for the same GPU memory, often requiring aggressive FSDP offloading.
*   **Code Entity**: `unirl.rollout.engine.trainside.TrainsideRolloutEngine`.

### Colocate Layout
Rollout and Training run in separate processes but on the same GPU/Node.
*   **Pros**: Better isolation of CUDA contexts (e.g., SGLang vs. PyTorch).
*   **Cons**: Requires IPC for tensor movement and weight sync via LoRA or shared memory.
*   **Example**: SGLang-based engines often use this layout [examples/diffusion/flux2_klein_sglang.yaml:6-10]().

### Separate Layout
Rollout and Training run on different nodes.
*   **Pros**: Massive scale; Rollout can use hundreds of GPUs while Training uses a smaller FSDP cluster.
*   **Cons**: Highest communication cost; requires `transfer_queue` (RDMA) to remain performant.

**Diagram: Layout to Code Entity Mapping**
```mermaid
graph TD
    subgraph Layouts ["Deployment Layouts"]
        L1["Trainside"]
        L2["Colocate"]
        L3["Separate"]
    end

    subgraph Engines ["Rollout Engines"]
        E1["TrainsideRolloutEngine"]
        E2["SGLangRolloutEngine"]
        E3["vLLMOmniRolloutEngine"]
    end

    subgraph Transport ["Transport Backends"]
        B1["colocate_store"]
        B2["gpu_store"]
        B3["transfer_queue (RDMA)"]
    end

    L1 --- E1
    L1 --- B1
    
    L2 --- E2
    L2 --- B2
    
    L3 --- E3
    L3 --- B3

    style L1 stroke-dasharray: 5 5
    style L2 stroke-dasharray: 5 5
    style L3 stroke-dasharray: 5 5
```
Sources: `unirl/trainer/base.py:74-82`(), `examples/diffusion/flux2_klein_sglang.yaml:6-25`()

---

## Implementation Details: `BaseTrainer` Integration

The `BaseTrainer` orchestrates the data plane initialization during the `__init__` phase.

1.  **DevicePool Setup**: The trainer initializes a `DevicePool`, which encapsulates the `transport_kind` and the `tq_handoff` (if using TransferQueue) [unirl/trainer/base.py:74-82]().
2.  **TQ Bootstrap**: If `transfer_queue` is selected, `init_transfer_queue` is called on the driver to spin up the controller and storage actors [unirl/trainer/base.py:14-49]().
3.  **Buffer Reset Hook**: To ensure the RDMA buffers do not overflow, the trainer wraps the `train_step` method. This ensures that once the trainer has finished using the hydrated tensors for advantage calculation and gradient updates, the backend buffers are cleared [unirl/trainer/base.py:128-134]().

```python
# Simplified logic from unirl/trainer/base.py
def _train_step(self, *args, **kwargs):
    result = inner(*args, **kwargs) # Rollout -> Reward -> Advantage -> Train
    self._reset_transport_buffers()  # Reclaim RDMA slots
    return result
```

Sources: `unirl/trainer/base.py:14-140`()

---

# Page: Weight Synchronization: LoRA and Full-Weight Sync

# Weight Synchronization: LoRA and Full-Weight Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)

</details>



Weight synchronization is the "back-edge" of the Reinforcement Learning loop in UniRL. After the training stack updates the policy parameters using computed advantages, these updated weights must be propagated back to the rollout engines to ensure the next iteration of sampling uses the latest policy $\pi$.

UniRL supports a diverse matrix of synchronization strategies based on the deployment layout (colocated vs. separate), the training method (LoRA vs. Full-Weight), and the specific rollout engine backend (SGLang, vLLM-Omni, or Trainside).

### The Sync Lifecycle

The `sync()` operation is a collective process coordinated by the `BaseTrainer`. Because training often uses **Fully Sharded Data Parallel (FSDP)**, the weights are distributed across the training mesh. Synchronization typically involves an `all_gather` to reconstruct the parameters before dispatching them to the rollout workers.

1.  **Trigger**: The trainer calls `sync()` at the end of a training iteration [unirl/train/trainer/base.py:255-260]().
2.  **Collection**: The `FSDPBackend` gathers sharded parameters (either LoRA adapters or full weights) into a contiguous or structured format [unirl/train/backend/fsdp.py:410-425]().
3.  **Dispatch**: The `WeightSync` handler routes these tensors to the rollout engines via the `DevicePool`.
4.  **Verification**: For specific engines like vLLM-Omni, a checksum-based verification ensures the rollout engine has successfully ingested the new weights [unirl/distributed/weight_sync/lora.py:110-120]().

**Sources:** [unirl/train/trainer/base.py:250-270](), [unirl/train/backend/fsdp.py:400-430]().

---

### Weight Sync Handler Matrix

UniRL implements five primary handlers to cover the [LoRA vs. Full] × [Colocate vs. Separate] grid.

| Handler Class | Mode | Deployment | Mechanism |
| :--- | :--- | :--- | :--- |
| `LocalLoraWeightSync` | LoRA | Colocated | Direct memory access to local engine instance. |
| `RemoteLoraWeightSync` | LoRA | Separate | RPC-based tensor transfer to remote Ray actors. |
| `NCCLWeightSync` | Full | Separate | High-speed collective transfer for dense weights. |
| `TensorWeightSync` | Full | Colocated | Shared-memory or IPC transfer of full parameters. |
| `IPCWeightSync` | Full/LoRA | Mixed | Inter-process communication for non-Ray backends. |

#### Weight Sync Class Hierarchy
The following diagram maps the logical sync modes to the specific code entities in the `unirl.distributed.weight_sync` module.

```mermaid
graph TD
    subgraph "Logic Space"
        Sync["Weight Synchronization"]
        LoRA["LoRA Adapter Sync"]
        Full["Full Weight Sync"]
    end

    subgraph "Code Entity Space (unirl.distributed.weight_sync)"
        Base["BaseWeightSync (Abstract)"]
        
        L_Local["LocalLoraWeightSync"]
        L_Remote["RemoteLoraWeightSync"]
        F_NCCL["NCCLWeightSync"]
        F_Tensor["TensorWeightSync"]
        F_IPC["IPCWeightSync"]
    end

    Sync --> LoRA
    Sync --> Full

    LoRA -.-> L_Local
    LoRA -.-> L_Remote
    Full -.-> F_NCCL
    Full -.-> F_Tensor
    Full -.-> F_IPC

    L_Local -- "Inherits" --> Base
    L_Remote -- "Inherits" --> Base
    F_NCCL -- "Inherits" --> Base
    F_Tensor -- "Inherits" --> Base
    F_IPC -- "Inherits" --> Base
```
**Sources:** [unirl/distributed/weight_sync/lora.py:15-150](), [unirl/distributed/weight_sync/base.py:10-40]().

---

### LoRA Synchronization

When training with LoRA, only the low-rank adapters (e.g., `lora_A` and `lora_B` tensors) are synchronized. This is significantly more bandwidth-efficient than full-weight sync.

#### Local vs. Remote LoRA Sync
*   **`LocalLoraWeightSync`**: Used when the rollout engine (like SGLang or vLLM) resides on the same node/GPU as the trainer. It extracts the state dict from the FSDP model and calls the engine's internal `load_lora_adapter` method [unirl/distributed/weight_sync/lora.py:45-60]().
*   **`RemoteLoraWeightSync`**: Used in "Separate" deployment. The driver gathers LoRA weights from the training ranks and broadcasts them to remote rollout workers via Ray [unirl/distributed/weight_sync/lora.py:85-100]().

#### Param Prefix Routing
Rollout engines often use different naming conventions than the training model (e.g., HuggingFace vs. internal engine keys). The `param_prefix` configuration allows the sync handler to strip or prepend strings to parameter keys to ensure compatibility [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:76-80]().

#### Checksum Verification
To prevent "stale rollout" (sampling with old weights because a sync failed silently), UniRL supports LoRA verification. The handler computes a checksum of the LoRA tensors and compares it against a value reported by the engine's `/verify_lora` endpoint [unirl/distributed/weight_sync/lora.py:115-125]().

**Sources:** [unirl/distributed/weight_sync/lora.py:15-130](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:70-85]().

---

### Full-Weight Synchronization

In full fine-tuning scenarios (e.g., DRPO on Qwen3-4B-Base), the entire model weight must be synchronized. This is a heavy operation that typically occurs every rollout iteration.

#### `TensorWeightSync` (Colocated)
In colocated setups, the FSDP parameters are gathered on each rank. Since the rollout engine (e.g., SGLang) is running in a separate process or a time-shared thread on the same GPU, `TensorWeightSync` pushes the gathered dense tensors into the engine's memory space [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:106-108]().

#### Data Flow: Full-Weight Sync (FSDP to Engine)
This diagram illustrates the movement of full weights from sharded FSDP blocks to a rollout engine.

```mermaid
sequenceDiagram
    participant TS as TrainStack
    participant FSDP as FSDPBackend
    participant WS as TensorWeightSync
    participant RE as RolloutEngine (SGLang/vLLM)

    TS->>FSDP: trigger_sync()
    activate FSDP
    FSDP->>FSDP: all_gather(sharded_params)
    FSDP-->>WS: full_dense_tensors
    deactivate FSDP

    activate WS
    WS->>WS: apply_param_prefix()
    WS->>RE: push_weights(tensors)
    deactivate WS

    RE-->>WS: ack_sync
    WS-->>TS: sync_complete
```
**Sources:** [unirl/train/backend/fsdp.py:410-425](), [unirl/distributed/weight_sync/lora.py:50-70](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:28-28]().

---

### Implementation Details: Key Functions

#### `FSDPBackend._get_lora_state_dict`
This function is critical for LoRA sync. It iterates through the FSDP-wrapped model, identifies modules containing "lora_", and handles the un-sharding (gathering) of these parameters across the training mesh so they can be sent to the rollout engine [unirl/train/backend/fsdp.py:435-450]().

#### `LocalLoraWeightSync.sync`
The core implementation for colocated LoRA updates:
1.  Calls `backend.get_lora_state_dict()`.
2.  Filters keys based on `param_prefix`.
3.  Invokes the `engine.update_weights(tensors)` method.
4.  (Optional) Performs `verify_checksum()` if enabled in the recipe [unirl/distributed/weight_sync/lora.py:55-80]().

#### `NCCLWeightSync`
For multi-node separate deployment, `NCCLWeightSync` establishes a dedicated NCCL communicator between the training mesh and the rollout mesh. This allows for direct GPU-to-GPU transfer of dense weights, bypassing the CPU/Host memory bottleneck.

**Sources:** [unirl/train/backend/fsdp.py:430-460](), [unirl/distributed/weight_sync/lora.py:15-130]().

---

# Page: Model Packages

# Model Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/models/qwen3/ar.py](unirl/models/qwen3/ar.py)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



Model packages in UniRL provide the unified interface for multimodal models, ensuring that the same weights and logic are used across rollout (sampling) and training (replay). Each package adheres to a shared contract involving a **Bundle**, a **Pipeline**, and multiple **Stages**.

### The Shared Contract: Bundle, Pipeline, and Stage

To ensure weight consistency between the rollout engine and the training stack, UniRL uses a tiered abstraction model. This is critical for Reinforcement Learning, where the policy being optimized must be the same policy that generated the trajectories.

*   **Bundle**: The owner of the model weights and configuration. It handles loading (often via `from_meta_config` to support FSDP sharding) and ensures that all sub-components share the same underlying `nn.Module` instances [unirl/models/hunyuan_image3/bundle.py:51-51]().
*   **Pipeline**: A high-level orchestrator that composes multiple stages (e.g., text encoder, transformer, VAE) to perform end-to-end tasks like image generation or autoregressive text completion [unirl/models/hunyuan_image3/pipeline.py:69-70]().
*   **Stage**: A modular component representing a single functional unit (e.g., `DiffusionStage` or `ARStage`). Stages implement the `diffuse`/`replay` or `autoregress`/`replay` interfaces required by RL algorithms [unirl/models/qwen3/ar.py:10-15]().

#### System Architecture: Model Component Hierarchy

The following diagram illustrates how these entities relate in the "Code Entity Space":

| Entity | Role in Codebase |
| :--- | :--- |
| `Bundle` | Weight management and initialization (e.g., `HunyuanImage3Bundle`). |
| `Pipeline` | Task orchestration (e.g., `HunyuanImage3Pipeline`). |
| `Stage` | Algorithmic interface (e.g., `Qwen3ARStage`, `DiffusionStage`). |
| `Segment` | Data container for trajectories (e.g., `TextSegment`, `LatentSegment`). |

**Model Component Relationship**
```mermaid
graph TD
    subgraph "Code Entity Space"
        B["Bundle (e.g. HunyuanImage3Bundle)"]
        P["Pipeline (e.g. HunyuanImage3Pipeline)"]
        S1["Stage 1 (e.g. ARStage)"]
        S2["Stage 2 (e.g. DiffusionStage)"]
        Seg["Segment (e.g. TextSegment)"]
    end

    B -->|Provides Weights| P
    P -->|Orchestrates| S1
    P -->|Orchestrates| S2
    S1 -->|Produces/Consumes| Seg
    S2 -->|Produces/Consumes| Seg
```
Sources: [unirl/models/hunyuan_image3/bundle.py:51-51](), [unirl/models/hunyuan_image3/pipeline.py:69-70](), [unirl/models/qwen3/ar.py:10-15]()

### Weight Consistency and Synchronization

In a **Colocated** setup, the `Trainer` instantiates a single `Bundle` that is shared by both the `RolloutEngine` and the `TrainStack`. This ensures that any gradient updates applied by the optimizer are immediately visible to the next rollout phase without explicit copying [unirl/trainer/pe.py:107-119]().

In a **Separate** setup (e.g., using `vLLM-Omni`), weights are synchronized from the training ranks to the engine ranks via a `WeightSync` bridge. The `Bundle` config defines the `param_prefix` used to route these updates correctly [examples/unified_model/hi3_vllmomni.yaml:17-19]().

### Autoregressive (AR) Model Packages
AR packages (such as Qwen3, QwenVL, and QwenImage) focus on token-by-token generation. They implement a `_replay_aware_forward` patch that allows the model to compute log-probabilities for an entire sequence in a single teacher-forced pass during training, while using a KV-cache optimized loop during rollout [unirl/models/qwen3/ar.py:39-57]().

*   **Key Entity**: `TextSegment` (stores tokens and log-probs).
*   **Sampling**: Controlled by `ARSamplingParams` (temperature, top-p, top-k).

For details, see [Autoregressive Model Packages (Qwen3, QwenVL, QwenImage)](#7.1).

### Diffusion Model Packages
Diffusion packages (SD3, Flux, WAN, HunyuanVideo) manage the denoising process. They utilize a `DiffusionStage` that supports `diffuse` (adding noise), `predict_noise_at_step` (for NFT algorithms), and `replay` (recomputing scores for FlowGRPO/DPPO) [unirl/models/hunyuan_image3/pipeline.py:71-72]().

*   **Key Entity**: `LatentSegment` (stores $x_t$ trajectories and sigmas).
*   **SDE Integration**: Uses `FlowSDEStrategy` or `DanceSDEStrategy` for the sampling math.

For details, see [Diffusion Model Packages (SD3, Flux2-Klein, WAN, HunyuanVideo, Bagel)](#7.2).

### Unified Model Packages (HunyuanImage3)
The HunyuanImage3 (HI3) package represents a unified MoE transformer that can operate in both AR and Diffusion modes. It uses a single backbone and a single LoRA adapter to handle "think/recaption" (AR) and "image generation" (Diffusion) tasks simultaneously [examples/unified_model/hi3_vllmomni.yaml:4-9]().

**Unified Model Data Flow**
```mermaid
graph LR
    subgraph "Trainer Logic"
        UT["UnifiedModelTrainer"]
        TS["UnifiedModelTrainStack"]
    end

    subgraph "Model Components"
        HIB["HunyuanImage3Bundle"]
        HIP["HunyuanImage3Pipeline"]
        MOE["MoE Transformer Backbone"]
    end

    UT -->|Uses| TS
    TS -->|Updates| MOE
    HIB -->|Loads| MOE
    HIP -->|Wraps| MOE
    HIP -->|AR Mode| AR["gen_text"]
    HIP -->|DiT Mode| DiT["gen_image"]
```
Sources: [examples/unified_model/hi3_vllmomni.yaml:4-13](), [unirl/trainer/pe.py:47-47]()

For details, see [HunyuanImage3 Unified Model Package](#7.3).

### Model-Specific Configurations
Each model package includes a `PipelineConfig` that defines precision (e.g., `bf16` for weights, `fp32` for log-probs) and architectural constants like the `shift` for Flow Matching schedules [examples/unified_model/hi3_vllmomni.yaml:52-60]().

| Feature | AR Models | Diffusion Models |
| :--- | :--- | :--- |
| **Output Type** | `TextSegment` | `LatentSegment` |
| **Core Kernel** | `ARStep` (Sampling) | `SDEStrategy` (Denoising) |
| **Training Loss** | GRPO (Log-prob ratio) | FlowGRPO / NFT (MSE/Score) |
| **Weight Loading** | `from_pretrained` | `from_meta_config` + `materialize` |

Sources: [unirl/types/rollout_req.py:16-21](), [unirl/types/rollout_resp.py:31-40](), [unirl/models/qwen3/ar.py:117-125]()

---

# Page: Autoregressive Model Packages (Qwen3, QwenVL, QwenImage)

# Autoregressive Model Packages (Qwen3, QwenVL, QwenImage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)
- [unirl/models/qwen3/ar.py](unirl/models/qwen3/ar.py)

</details>



The Autoregressive (AR) model packages provide a unified interface for LLM and VLM post-training within UniRL. These packages implement the core logic for token-by-token generation (rollout) and teacher-forced re-computation (replay) required for Reinforcement Learning algorithms like PPO and GRPO. The system is designed to handle diverse modalities including text-only (Qwen3), vision-language (QwenVL), and unified multi-modal models (HunyuanImage3/QwenImage).

### AR Model Architecture and Contracts

All AR models in UniRL adhere to a strict structural contract composed of a **Bundle**, a **Pipeline**, and a **Stage**. This ensures that the training process (FSDP-sharded) and the rollout process (sampling) share the same underlying weights and configuration.

*   **Bundle**: Manages the lifecycle of the raw model and tokenizer. It handles sharded loading and weight materialization [unirl/models/qwen3/bundle.py:1-20]().
*   **Pipeline**: Wraps the bundle to provide high-level task logic, such as prompt formatting (e.g., chat templates with "thinking" blocks) [unirl/models/qwen3/pipeline.py:1-15]().
*   **Stage**: Implements the `ARStage` protocol, which defines how to `autoregress` (generate tokens) and `replay` (compute log-probabilities for a given response) [unirl/models/qwen3/ar.py:10-16]().

#### Data Flow: Rollout to Replay
The following diagram illustrates the relationship between the code entities during a single RL step for an AR model.

**AR Model Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["User Prompt: 'What is 2+2?'"]
        Response["Model Response: '4'"]
        Advantage["Advantage (Reward - Baseline)"]
    end

    subgraph "Code Entity Space"
        Bundle["Qwen3Bundle"]
        Pipe["Qwen3Pipeline"]
        Stage["Qwen3ARStage"]
        Step["Qwen3ARStep"]
        Segment["TextSegment"]
        
        Pipe -- "uses" --> Bundle
        Stage -- "uses" --> Pipe
        
        Stage -- "autoregress()" --> Step
        Step -- "returns" --> Segment
        Segment -- "contains" --> Response
        
        Stage -- "replay()" --> LogP["log_probs"]
        LogP -- "loss calculation" --> GRPO["GRPO Algorithm"]
    end

    Prompt --> Pipe
    Response --> Advantage
    Advantage --> GRPO
```
Sources: [unirl/models/qwen3/ar.py:1-16](), [unirl/models/qwen3/pipeline.py:1-15](), [unirl/types/segments.py:1-10]()

---

### Qwen3ARStage: Autoregress and Replay

The `Qwen3ARStage` is the primary implementation for the Qwen3 family. It manages the dual-mode execution required for RL:

1.  **Autoregress (Sampling)**: Drives a per-token loop using a KV cache. It utilizes `Qwen3ARStep` to sample from the model's logits at each step [unirl/models/qwen3/ar.py:117-125]().
2.  **Replay (Training)**: Performs a single teacher-forced forward pass. It is optimized to compute log-probabilities without materializing the full `[Batch, Length, Vocab]` logit tensor in memory, which is critical for large vocabulary models [unirl/models/qwen3/ar.py:50-57]().

#### Replay-Aware Forward Patching
To ensure memory efficiency and FSDP2 compatibility, UniRL uses a `_replay_aware_forward` patch. This function is dynamically installed on the model instance [unirl/models/qwen3/ar.py:39-47]().

*   **Chunked Log-Probs**: It computes log-probabilities in temporal chunks (e.g., 64-2048 tokens) to keep transient memory usage around 1.2 GiB [unirl/models/qwen3/ar.py:82-89]().
*   **Gradient Checkpointing**: Each chunk is wrapped in `torch.utils.checkpoint` to save memory during the backward pass [unirl/models/qwen3/ar.py:93-96]().
*   **FP32 Precision**: Log-probabilities are computed in FP32 to avoid the noise (±0.008 nat/token) associated with BF16 casting, which can interfere with the small gradient signals in RL [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:70-74]().

Sources: [unirl/models/qwen3/ar.py:39-100](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:57-74]()

---

### Qwen3ARStep: Per-Token Sampling

`Qwen3ARStep` implements the sampling kernel. It is responsible for applying temperature scaling, top-k, and top-p (nucleus) filtering [unirl/models/qwen3/ar.py:117-137]().

| Parameter | Role | Implementation Detail |
| :--- | :--- | :--- |
| `temperature` | Scaling logits | `logits.float() / self.temperature` [unirl/models/qwen3/ar.py:149]() |
| `top_k` | Truncation | Masks all but the top K logits with `-inf` [unirl/models/qwen3/ar.py:158-161]() |
| `top_p` | Nucleus sampling | Masks logits outside the cumulative probability threshold [unirl/models/qwen3/ar.py:163-171]() |
| `log_probs` | Behavior tracking | Returns log-probs computed **before** top-k/top-p filtering to match replay [unirl/models/qwen3/ar.py:151-156]() |

Sources: [unirl/models/qwen3/ar.py:117-171]()

---

### Multi-modal Support: QwenVL and QwenImage

The AR package structure extends to Vision-Language models (VLMs) and multi-modal models like HunyuanImage3 (QwenImage).

*   **Vision Encoding**: These models incorporate a vision tower (e.g., SigLIP or ViT) that produces image tokens. These tokens are prepended or interleaved with text tokens in the `TextSegment` or a specialized `MultimodalSegment` [unirl/types/segments.py:1-20]().
*   **Unified Backbone**: In models like HunyuanImage3, the same MoE transformer backbone is used for both text generation (AR mode) and image generation (Diffusion mode). The `HunyuanImage3Bundle` manages this dual-mode weight sharing [unirl/models/hunyuan_image3/bundle.py:1-15]().

### Configuration and Hyperparameters

AR models are configured via `ARSamplingParams` and model-specific config classes like `Qwen3PipelineConfig`.

**Sample Configuration (Qwen3-4B-Base)**
```yaml
bundle:
  _target_: unirl.models.qwen3.bundle.Qwen3Bundle.from_config
  config:
    pretrained_model_ckpt_path: "Qwen/Qwen3-4B-Base"
    model_precision: fp32 # Master weights in fp32
    autocast_precision: bf16
    logprob_precision: fp32 # Critical for DRPO/GRPO stability

rollout:
  _target_: unirl.rollout.engine.sglang_llm.engine.SGLangLLMRolloutEngine
  config:
    max_new_tokens: 8192
    temperature: 1.0
    chat_template_kwargs:
      enable_thinking: true # Enables <thought> blocks
```
Sources: [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:48-74](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:109-127]()

### Logic Flow for Autoregressive Generation

The interaction between the Rollout Engine and the AR Stage components is detailed below.

**AR Generation Sequence**
```mermaid
sequenceDiagram
    participant RE as SGLangLLMRolloutEngine
    participant Stage as Qwen3ARStage
    participant Model as Qwen3CausalLM
    participant Step as Qwen3ARStep

    RE->>Stage: autoregress(prompts, params)
    Stage->>Model: prepare_inputs_for_generation()
    loop For each token
        Stage->>Model: forward(input_ids, kv_cache)
        Model-->>Stage: logits
        Stage->>Step: step(logits)
        Step-->>Stage: token_id, log_p
        Stage->>Stage: update_kv_cache()
        Note over Stage: Check stop_token_ids
    end
    Stage-->>RE: TextSegment(tokens, log_probs)
```
Sources: [unirl/models/qwen3/ar.py:10-16](), [unirl/rollout/engine/sglang_llm/engine.py:1-20](), [unirl/models/types/ar.py:31-32]()

---

# Page: Diffusion Model Packages (SD3, Flux2-Klein, WAN, HunyuanVideo, Bagel)

# Diffusion Model Packages (SD3, Flux2-Klein, WAN, HunyuanVideo, Bagel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/diffusion/bagel/bagel_trainside_lora.yaml](examples/diffusion/bagel/bagel_trainside_lora.yaml)
- [examples/diffusion/flux2_klein_sglang.yaml](examples/diffusion/flux2_klein_sglang.yaml)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)
- [unirl/utils/prepare_dapo_math.py](unirl/utils/prepare_dapo_math.py)

</details>



This page details the implementation and integration of various diffusion model families within the UniRL framework. It covers the lifecycle of a diffusion model from metadata-based configuration to materialized FSDP training, the internal logic of the `DiffusionStage` (diffuse, replay, and noise prediction), and model-specific σ-schedule overrides.

## Diffusion Architecture Overview

UniRL employs a unified interface for diffusion models, abstracting the complexities of different backends (Diffusers, custom modeling code) into a standard `Bundle` and `Pipeline` contract.

### Core Data Flow: Natural Language to Code Entities

The following diagram maps the conceptual RL diffusion loop to the specific code entities responsible for each phase.

**Diagram: Diffusion RL Data Flow**
```mermaid
graph TD
    subgraph "Natural Language / Prompt Space"
        P["User Prompt (str)"]
    end

    subgraph "Code Entity Space: unirl.models.*"
        Bundle["Bundle (e.g., SD3Bundle)"]
        Pipe["Pipeline (e.g., SD3Pipeline)"]
        Stage["DiffusionStage (Stage Contract)"]
        Cond["Conditions (e.g., SD3Conditions)"]
        Seg["LatentSegment (Trajectory Data)"]
    end

    subgraph "Math / SDE Space: unirl.sde.kernels"
        SDE["FlowSDEStrategy / DanceSDEStrategy"]
    end

    P -->|Hydrated by| Cond
    Bundle -->|Materialize| Pipe
    Pipe -->|Wrapped by| Stage
    Stage -->|Calls| SDE
    SDE -->|Generates| Seg
    Seg -->|Advantage/Loss| Stage
```
**Sources:** [unirl/models/sd3/bundle.py:34-40](), [unirl/models/bagel/pipeline.py:54-62](), [unirl/models/flux2_klein/config.py:37-52]()

---

## DiffusionStage and LatentSegment

The `DiffusionStage` is the primary entry point for the RL trainer and rollout engines. It manages the denoising process and the re-computation of log-probabilities during the training phase.

### Key Functions
*   **`diffuse`**: Executes the forward sampling process. It uses a provided `SDEStrategy` to step through the noise schedule, returning a `LatentSegment` containing the generated latents and their associated log-probabilities.
*   **`replay`**: Re-evaluates a previously generated trajectory. This is critical for FlowGRPO to compute the ratio $\frac{\pi_{\theta}(a|s)}{\pi_{old}(a|s)}$ when `old_logp_source` is set to `replay` [examples/diffusion/sd3_trainside.yaml:129-137]().
*   **`predict_noise_at_step`**: Specialized for **DiffusionNFT** (No-Free-Lunch Training). Instead of full trajectory log-probs, it predicts the added noise at a specific timestep to compute reconstruction MSE [unirl/algorithms/diffusion_nft.py:1-20]().

### LatentSegment
The `LatentSegment` is the "tensor-carrying" object for diffusion trajectories. It stores:
1.  `latents`: The final generated image/video latents.
2.  `sde_logp`: A tensor of log-probabilities for the sampled noise at each SDE step.
3.  `timesteps`: The specific σ values used during the trajectory.

**Sources:** [unirl/models/sd3/pipeline.py:45-52](), [unirl/models/bagel/diffusion.py:160-170](), [unirl/rollout/engine/trainside/engine.py:111-113]()

---

## Model Materialization Path

For large-scale models (e.g., WAN 2.1, HunyuanVideo), UniRL uses a `from_meta_config` + `materialize()` path to avoid OOM during initialization.

1.  **Metadata Config**: The `Bundle` is initialized with a configuration object (e.g., `BagelPipelineConfig`) [examples/diffusion/bagel/bagel_trainside_lora.yaml:38-51]().
2.  **Sharded Loading**: Parameters are loaded rank-by-rank or via FSDP's `sync_module_states` to ensure the full model never resides on a single GPU's CPU RAM [unirl/train/configs.py:68-81]().
3.  **LoRA Injection**: LoRA adapters are injected into the materialized model before FSDP wrapping [examples/diffusion/sd3_trainside.yaml:80-96]().

**Diagram: Initialization & Materialization**
```mermaid
sequenceDiagram
    participant Driver
    participant Worker (FSDP Rank)
    participant Disk

    Driver->>Worker: Dispatch Bundle Config
    Worker->>Worker: Init Meta-Device Model
    Worker->>Disk: Load Shard (Rank-Specific)
    Worker->>Worker: materialize() to GPU
    Worker->>Worker: inject_lora()
    Worker->>Worker: FSDP Wrap (JointTransformerBlock)
```
**Sources:** [examples/diffusion/sd3_trainside.yaml:54-67](), [examples/diffusion/flux2_klein_sglang.yaml:93-109]()

---

## Model-Specific Implementations

### SD3 (Stable Diffusion 3)
*   **Architecture**: Uses the `JointTransformerBlock` as the FSDP wrapping unit [examples/diffusion/sd3_trainside.yaml:55]().
*   **SDE Strategy**: Typically uses `FlowSDEStrategy` with a `shift=3.0` schedule [examples/diffusion/sd3_trainside.yaml:42-51]().
*   **Precision**: Supports `bf16` for trajectories and `fp32` for log-probability accumulation to maintain numerical stability [examples/diffusion/sd3_trainside.yaml:41-49]().

### Flux2-Klein
*   **Dual-Stream Blocks**: Flux2-Klein utilizes both `Flux2TransformerBlock` (dual-stream) and `Flux2SingleTransformerBlock` (single-stream) [examples/diffusion/flux2_klein_sglang.yaml:94-97]().
*   **Schedule Override**: Implements `compute_mu` for empirical-mu dynamic shifting, allowing the σ-schedule to adapt based on the checkpoint's learned priors [examples/diffusion/flux2_klein_sglang.yaml:44-46]().
*   **DanceSDE**: Often paired with `DanceSDEStrategy` for refined sampling [examples/diffusion/flux2_klein_sglang.yaml:75-76]().

### WAN (2.1 / 2.2) & HunyuanVideo
*   **Video Diffusion**: These packages extend the `DiffusionStage` to handle 3D spatio-temporal latents.
*   **Memory Management**: Due to the massive size of video DiT models, `reshard_after_forward` is typically enabled in the `FSDPConfig` [examples/diffusion/bagel/bagel_trainside_lora.yaml:74-75]().

### Bagel
*   **Architecture**: A 7B Mixture-of-Experts (MoE) DiT based on `Qwen2MoTDecoderLayer` [examples/diffusion/bagel/bagel_trainside_lora.yaml:66]().
*   **LoRA Targets**: Specifically targets MoE experts (`q_proj_moe_gen`, `mlp_moe_gen.up_proj`, etc.) to allow the model to learn reward-aligned generation without collapsing the base MoE routing [examples/diffusion/bagel/bagel_trainside_lora.yaml:101-108]().
*   **Precision Lever**: Uses `fp32` for the LoRA master weights (`master_dtype: fp32`) while compute remains in `bf16`. This is documented as a critical fix for "reward collapse" in Bagel GRPO training [examples/diffusion/bagel/bagel_trainside_lora.yaml:12-14]().

---

## Sigma Schedule and `compute_mu`

Diffusion models in UniRL rely on a σ-schedule (Timesteps) to define the noise levels. While many models use a linear or sigmoid shift, some require dynamic calculation.

| Model | Default Shift | Schedule Strategy |
| :--- | :--- | :--- |
| **SD3** | 3.0 | `FlowMatch` (Linear) |
| **Flux2-Klein** | Dynamic | `compute_mu` (Empirical) |
| **Bagel** | 3.0 | `FlowMatch` |
| **WAN** | 1.0 | `FlowMatch` |

The `compute_mu` function (or `shift` parameter in the config) determines the "center" of the noise distribution. In `Flux2-Klein`, this is extracted from the model's metadata to ensure the RL training matches the pre-training noise distribution exactly [examples/diffusion/flux2_klein_sglang.yaml:37-46]().

**Sources:** [examples/diffusion/sd3_trainside.yaml:42](), [examples/diffusion/bagel/bagel_trainside_lora.yaml:50](), [examples/diffusion/flux2_klein_sglang.yaml:84]()

---

# Page: HunyuanImage3 Unified Model Package

# HunyuanImage3 Unified Model Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/trainer/unified_model.py](unirl/trainer/unified_model.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



The HunyuanImage3 (HI3) unified model package implements a joint training framework for the HunyuanImage-3.0-Instruct model. This model features a single MoE (Mixture-of-Experts) transformer backbone capable of operating in two distinct modes: `gen_text` for Autoregressive (AR) prompt enhancement/thinking and `gen_image` for Diffusion Transformer (DiT) image generation [unirl/trainer/unified_model.py:3-7](). The package enables simultaneous RL optimization of both modalities using a shared LoRA adapter [unirl/trainer/unified_model.py:6-7]().

## System Architecture and Data Flow

The HI3 package uses a two-engine design that mirrors the Prompt Enhancement (PE) architecture but shares a single backbone across two standalone `vLLM-Omni` engine Remotes [unirl/trainer/unified_model.py:9-12]().

### Unified Model Entity Map

The following diagram maps the natural language concepts of the HI3 unified training to their specific code entities and data structures.

**Diagram: HI3 Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        Trainer["UnifiedModelTrainer"]
        Stack["UnifiedModelTrainStack"]
        Sync["WeightSyncBridge"]
    end

    subgraph "Engine Space (vLLM-Omni)"
        AR_Engine["AR Engine (modality: ar_recaption)"]
        DiT_Engine["DiT Engine (modality: dit_recaption)"]
    end

    subgraph "Data Structures"
        TrackAR["RolloutTrack ('ar')"]
        TrackImg["RolloutTrack ('image')"]
        SharedLoRA["Shared LoRA Adapter"]
    end

    Trainer -- "manages" --> Stack
    Trainer -- "dispatches to" --> AR_Engine
    Trainer -- "dispatches to" --> DiT_Engine
    
    AR_Engine -- "produces" --> TrackAR
    DiT_Engine -- "produces" --> TrackImg
    
    TrackAR -- "input to" --> Stack
    TrackImg -- "input to" --> Stack
    
    Stack -- "updates" --> SharedLoRA
    SharedLoRA -- "synced via" --> Sync
    Sync -- "updates" --> AR_Engine
    Sync -- "updates" --> DiT_Engine
```
**Sources:** [unirl/trainer/unified_model.py:9-25](), [examples/unified_model/hi3_vllmomni.yaml:115-123]()

### The Rollout and Training Loop

The `UnifiedModelTrainer` orchestrates a complex lifecycle where GPUs are partitioned between the AR engine and the DiT engine [unirl/trainer/unified_model.py:27-31]().

1.  **AR Rollout**: The original prompt is processed by the AR engine (typically on a subset of GPUs) to produce $N$ "think" or "recaption" texts [unirl/trainer/unified_model.py:14-15]().
2.  **DiT Rollout**: Each recaption is fed into the DiT engine to generate $M$ images with distinct noise [unirl/trainer/unified_model.py:16-17]().
3.  **Reward Propagation**: Rewards are typically scored on the image track. These rewards are then propagated back to the AR track using a "mean" strategy to assign credit to the recaptions that led to high-quality images [unirl/trainer/unified_model.py:21-23]().
4.  **Joint Optimization**: The `UnifiedModelTrainStack` performs a backward pass on both tracks (AR via GRPO and DiT via FlowGRPO) and applies a single optimizer step to the shared LoRA adapter [unirl/trainer/unified_model.py:23-25]().

**Sources:** [unirl/trainer/unified_model.py:14-25](), [unirl/trainer/unified_model.py:39-45]()

## Core Components

### HunyuanImage3Bundle
The `HunyuanImage3Bundle` manages the heavy 80B parameter model. It utilizes `from_meta_config` to perform meta-initialization, avoiding OOM errors by not loading the full model on a single rank [examples/unified_model/hi3_vllmomni.yaml:46-51](). The model is subsequently materialized on each rank via Distributed Checkpoint (DCP) loading [examples/unified_model/hi3_vllmomni.yaml:47-50]().

### HunyuanImage3Pipeline
The pipeline is assembled from the shared bundle via `HunyuanImage3Pipeline.from_bundle` [examples/unified_model/hi3_vllmomni.yaml:69-70](). This ensures that the RL algorithms' replay phase reads the exact same FSDP-trained weights being updated in the backbone [examples/unified_model/hi3_vllmomni.yaml:63-68]().

### FSDP Wrapping and Memory Management
The package uses `FSDPBackend` with specific configuration for the HI3 architecture:
*   **Block Wrapping**: It targets `HunyuanImage3DecoderLayer` for FSDP sharding [examples/unified_model/hi3_vllmomni.yaml:75-77]().
*   **Colocate Memory Dance**: To fit the massive model and the rollout engines on the same GPUs, the trainer offloads the FSDP train state (parameters, gradients, and optimizer states) to the CPU during the rollout phase and onloads them before the training step [unirl/trainer/unified_model.py:156-159]().

**Sources:** [examples/unified_model/hi3_vllmomni.yaml:46-90](), [unirl/trainer/unified_model.py:156-159]()

## Technical Implementation Details

### Multi-Track Lineage
Lineage is maintained through the `RolloutTrack` structure. The AR track serves as the root, and the image track is a child created via `fork_track` [unirl/trainer/unified_model.py:19-20](). This hierarchical structure allows the trainer to group samples correctly for advantage computation: AR samples group by prompt, while image samples group by their parent AR recaption [unirl/trainer/unified_model.py:44]().

### Driver-Side Hydration
Because the engines return track data as `TensorMeta` handles (proxies), the trainer must perform a "deep hydration" on the driver side [unirl/trainer/unified_model.py:86-98](). This materializes the actual tensors so they can be re-sharded across the training ranks during the DP scatter operation [unirl/trainer/unified_model.py:90-93]().

### Configuration and Synchronization
The weight synchronization is critical because the single LoRA adapter must be kept in sync across both the AR and DiT engine instances. The `sync.param_prefix` must be carefully configured to match the engine-side LoRA key naming, accounting for how vLLM maps packed QKV modules [examples/unified_model/hi3_vllmomni.yaml:17-19]().

**Diagram: HI3 Training Stack Data Flow**
```mermaid
sequenceDiagram
    participant Driver
    participant AREngine as "AR Engine (vLLM)"
    participant DiTEngine as "DiT Engine (vLLM)"
    participant FSDP as "FSDP TrainStack"

    Driver->>AREngine: RolloutReq (Original Prompts)
    AREngine-->>Driver: RolloutTrack (AR Recaptions)
    Driver->>DiTEngine: RolloutReq (Recaptions as Input)
    DiTEngine-->>Driver: RolloutTrack (Images)
    Driver->>Driver: propagate_rewards("mean")
    Driver->>FSDP: train_track(AR + Image Tracks)
    Note over FSDP: Joint Backward (GRPO + FlowGRPO)
    FSDP->>FSDP: Optimizer Step (Shared LoRA)
    Driver->>AREngine: Weight Sync (Update LoRA)
    Driver->>DiTEngine: Weight Sync (Update LoRA)
```

**Sources:** [unirl/trainer/unified_model.py:37-46](), [unirl/trainer/unified_model.py:86-106](), [examples/unified_model/hi3_vllmomni.yaml:1-19]()

---

# Page: SDE Runtime

# SDE Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [FlowDPPO/README.md](FlowDPPO/README.md)
- [README.md](README.md)
- [examples/diffusion/sd3_trainside.yaml](examples/diffusion/sd3_trainside.yaml)

</details>



The **SDE Runtime** is the mathematical core of UniRL's diffusion reinforcement learning subsystem. It provides a unified layer for Stochastic Differential Equation (SDE) integration, noise scheduling, and bit-stable reproducibility. It bridges high-level RL algorithms (like FlowGRPO and FlowDPPO) with low-level model architectures (like SD3, Flux, and HunyuanVideo) by providing a shared interface for both **Sampling** (rollout) and **Replay** (training) modes.

## System Architecture

The SDE Runtime is organized around three primary abstractions:
1.  **Step Kernels (`SDEStrategy`)**: Implementation of specific numerical solvers (e.g., Flow, Dance, DPM-Solver++).
2.  **$\sigma$ Schedule Policy**: Logic for mapping discrete timesteps to noise levels.
3.  **Noise Recipe**: A CPU-side, fp32-seeded generator that ensures the exact same $x_T$ noise and SDE transitions can be reconstructed during training.

### Dual-Mode Design: Sampling vs. Replay

The runtime supports two execution modes to ensure mathematical consistency between the rollout worker and the training engine:

| Mode | Purpose | Key Behavior |
| :--- | :--- | :--- |
| **Sampling** | Rollout | Generates a full trajectory $x_T \to x_0$. Records `sde_logp` and `sde_means` for the policy anchor [FlowDPPO/README.md:91-94](). |
| **Replay** | Training | Re-evaluates a specific transition $(x_t, x_{t+1})$ at the current policy weights $\theta$ to compute `new_logp` and `new_means` [FlowDPPO/README.md:101-103](). |

### Data Flow: Natural Language to Code Entity Space

The following diagram maps SDE concepts to their specific code implementations:

"SDE Runtime Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SDE Step Solver"]
        B["Noise Schedule"]
        C["Transition Prob"]
        D["Initial Noise"]
    end

    subgraph "Code Entity Space"
        A1["unirl.sde.kernels.FlowSDEStrategy"]
        A2["unirl.sde.kernels.DanceSDEStrategy"]
        B1["unirl.models.sd3.pipeline.SD3Pipeline.shift"]
        C1["unirl.algorithms.flowdppo._gaussian_kl_div"]
        D1["unirl.types.sampling.DiffusionSamplingParams.seed"]
    end

    A -- "implements" --> A1
    A -- "implements" --> A2
    B -- "configures" --> B1
    C -- "calculates" --> C1
    D -- "reproducibility" --> D1
```
Sources: [unirl/sde/kernels.py](), [unirl/models/sd3/pipeline.py](), [unirl/algorithms/flowdppo.py](), [unirl/types.sampling.py]()

---

## Step Kernels (SDE Strategies)

The `SDEStrategy` interface defines how the model's velocity or noise prediction is converted into a stochastic step.

### FlowSDEStrategy
Used primarily for Flow-Matching models (SD3, Flux, HunyuanVideo). It implements a stochastic variant of the flow ODE.
*   **Transition Scale**: $\sigma_t = \sqrt{\frac{s_k}{1-s_k}} \cdot \eta \cdot \sqrt{-(s_{k+1}-s_k)}$ [FlowDPPO/README.md:116-119]().
*   **Use Case**: Standard for `FlowGRPO` and `FlowDPPO` recipes [examples/diffusion/sd3_trainside.yaml:51-52]().

### DanceSDEStrategy
A variant optimized for "Dance" style RL, which focuses on specific frequency bands or motion-consistent noise in video generation.

### CPS and DPM2
UniRL includes support for traditional diffusion samplers like Consistency Policy Sampling (CPS) and DPM-Solver++ (DPM2) for models following the $L_{simple}$ (predict noise) objective rather than flow-matching.

Sources: [unirl/sde/kernels.py](), [FlowDPPO/README.md:10-10](), [examples/diffusion/sd3_trainside.yaml:50-52]()

---

## The $x_T$ Noise Recipe

Reproducibility is critical for RL stability. If the training engine cannot reconstruct the exact noise used during rollout, the importance sampling ratio $\rho = \pi_\theta / \pi_{old}$ becomes invalid.

1.  **CPU Seeded Generator**: UniRL uses a CPU-side `torch.Generator` with `fp32` precision to generate the initial latent noise $x_T$ [unirl/types/sampling.py]().
2.  **Bit-Stable Reconstruction**: By using CPU-fp32, the framework avoids GPU-architecture-specific noise variations (e.g., A100 vs. H100), ensuring that the `TrainStack` can perfectly recreate the rollout trajectory for replay [examples/diffusion/sd3_trainside.yaml:166-167]().
3.  **SDE Indices**: The `AllSDEScheduler` or `WindowScheduler` determines which timesteps are treated as "SDE steps" (recording log-probs) vs. "ODE steps" (deterministic) [examples/diffusion/sd3_trainside.yaml:174-180]().

Sources: [unirl/types/sampling.py](), [examples/diffusion/sd3_trainside.yaml:166-180]()

---

## FlowMatch $\sigma$ Schedule Policy

The mapping of discrete steps $i \in [0, N]$ to continuous time $t \in [0, 1]$ is governed by the `Pipeline` configuration.

*   **Shift Parameter**: Flow models like SD3.5 use a `shift` parameter (e.g., `shift: 3.0`) to adjust the noise schedule density toward higher or lower noise levels [examples/diffusion/sd3_trainside.yaml:42-46]().
*   **Trajectory Precision**: The runtime allows decoupled precision for the trajectory ($x_t$) and the log-probability calculations. Typically, `trajectory_precision: bf16` is used for memory efficiency, while `logprob_precision: fp32` is used for numerical stability in the RL loss [examples/diffusion/sd3_trainside.yaml:48-49]().

### Code Mapping: Logic to Implementation

"SDE Execution Logic"
```mermaid
graph LR
    subgraph "unirl.sde"
        S1["kernels.py"]
        S2["scheduler_utils.py"]
    end

    subgraph "unirl.models"
        M1["sd3/pipeline.py"]
        M2["sd3/diffusion.py"]
    end

    M1 -- "defines sigma via" --> S2
    M2 -- "calls step via" --> S1
    S1 -- "returns" --> LogP["sde_logp"]
    S1 -- "returns" --> Means["sde_means"]
```
Sources: [unirl/sde/kernels.py](), [unirl/sde/scheduler_utils.py](), [unirl/models/sd3/pipeline.py](), [unirl/models/sd3/diffusion.py]()

---

## FlowDPPO Math Integration

`FlowDPPO` utilizes the SDE Runtime to calculate exact Gaussian KL divergence. Since the SDE transition policies are Gaussians with the same variance $\sigma_t^2$, the KL is a closed-form squared difference of means:

$$ D_{KL}(\pi_{old} \| \pi_\theta) = \frac{\|\mu_{old} - \mu_\theta\|_2^2}{2\sigma_t^2} $$

The implementation in `_flowdppo_kl_adv_loss` performs the following:
1.  **Mean Reduction**: The KL is reduced over latent dimensions (C, H, W) to produce a `kl_score` [FlowDPPO/README.md:45-48]().
2.  **Masking**: Updates are masked to zero if the `kl_score` exceeds `kl_mask_threshold` AND the update is "over-aggressive" (moving in the direction of the advantage) [FlowDPPO/README.md:53-56]().

```python
# Implementation snippet from FlowDPPO
kl = ((new_means - old_means) ** 2 / (2 * sigma_t ** 2)).mean(dim=latent_dims)
keep = kl < kl_mask_threshold
# ... apply mask to loss
```
Sources: [unirl/algorithms/flowdppo.py](), [FlowDPPO/README.md:34-67]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/reward/local/pickscore.py](unirl/reward/local/pickscore.py)
- [unirl/reward/remote.py](unirl/reward/remote.py)

</details>



The Reward System in UniRL is responsible for evaluating the outputs generated by the [Rollout Engines](#4) and assigning scalar scores that guide the RL optimization process. It supports both local, in-process scoring for high-performance training on unified hardware and a remote, service-oriented architecture for complex or resource-heavy reward models.

The system is orchestrated by the `RewardService`, which manages the lifecycle of reward computation, including batching, backend selection (local vs. remote), and post-processing of scores into a final reward tensor used for advantage computation.

### Reward System Architecture

The following diagram illustrates the flow from generated media to final rewards, bridging the high-level Reward System concepts to the underlying code entities.

**Reward Computation Flow**
```mermaid
graph TD
    subgraph "Trainer Process"
        A["BaseTrainer.train_step"] -- "1. Get Samples" --> B["RolloutResponse"]
        B -- "2. Score" --> C["RewardService.score_and_attach"]
        
        subgraph "RewardService [unirl/reward/service.py]"
            C --> D{"Backend Type?"}
            D -- "Local" --> E["LocalRewardBackend"]
            D -- "Remote" --> F["RemoteRewardBackend"]
        end
        
        E -- "In-process" --> G["Local Scorer (e.g., PickScore)"]
        F -- "HTTP POST /score" --> H["unirl-reward-service"]
    end

    subgraph "Advantage Computation"
        C -- "3. Attach Rewards" --> I["RewardResponse"]
        I -- "4. Compute Adv" --> J["Algorithm.compute_advantages"]
    end

    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
**Sources:** [unirl/reward/service.py:116-140](), [unirl/reward/base.py:112-140](), [unirl/reward/remote.py:135-150]()

---

### Core Components

#### RewardService
The `RewardService` is the primary entry point for the training loop. It wraps one or more `RewardBackend` instances and provides the `score_and_attach` method, which mutates the `RolloutResponse` to include computed rewards.
*   **Fail-Fast Mechanism:** It performs a critical check for non-finite rewards (NaN/Inf). If any reward is non-finite, it raises a `ValueError` to prevent corrupting the policy gradients [unirl/reward/service.py:138-140]().
*   **Interface:** `score_and_attach(response: RolloutResponse)` [unirl/reward/service.py:116-120]().

#### Local vs. Remote Backends
UniRL provides two primary ways to execute reward models:

1.  **LocalRewardBackend:** Executes models within the same process (or Ray worker) as the trainer. This is preferred for models like CLIP or PickScore that can share GPU resources with the training stack.
    *   For details, see [Local Reward Scorers](#9.1).
2.  **RemoteRewardBackend:** Acts as an HTTP client to a standalone `unirl-reward-service`. This is used when reward models require specific environments, massive VRAM, or are shared across multiple training jobs.
    *   For details, see [Remote Reward Service (unirl-reward-service)](#9.2).

#### Reward Request/Response Contract
The communication between the trainer and the reward system is governed by standard types:
*   **RewardRequest:** Contains the prompts and the generated media (images or video tensors) [unirl/types/reward.py:11-20]().
*   **RewardResponse:** Contains a flat list of scalar rewards corresponding to the request batch [unirl/types/reward.py:23-28]().

**Sources:** [unirl/reward/service.py:35-50](), [unirl/reward/local/base.py:16-30](), [unirl/reward/remote.py:135-155]()

---

### Advantage Computation Flow

Once rewards are attached to the `RolloutResponse`, they are passed to the [Algorithms](#3) to compute advantages. This typically involves:

1.  **Normalization:** Rewards are often whitened (mean-subtracted and scaled by standard deviation) within the algorithm's `compute_advantages` call.
2.  **Group-Based Comparison:** In algorithms like GRPO, rewards are compared against the average of other samples generated from the same prompt to determine the relative advantage [unirl/algos/grpo/grpo.py:80-100]().
3.  **Advantage Mapping:** The scalar reward is mapped to the relevant sequence positions (for AR models) or diffusion steps (for Flow/NFT models).

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Fail-Fast** | Detects NaN/Inf rewards before training starts | [unirl/reward/service.py:138]() |
| **Multi-Reward** | Aggregates multiple scores (e.g., CLIP + Aesthetic) | [unirl/reward/remote.py:171]() |
| **Batching** | Handles internal batching for large rollout sets | [unirl/reward/local/pickscore.py:59]() |

**Sources:** [unirl/reward/service.py:135-145](), [unirl/reward/remote.py:152-175]()

---

### Sub-Pages

#### [Local Reward Scorers](#9.1)
Covers the in-process local reward scorers including `PickScore`, `CLIP`, `HPS v2/v3`, `ImageReward`, `GOT-OCR-2.0`, and mathematical verifiers. Explains the `LocalRewardBackend` base class and the `_compute_model_rewards` interface.

#### [Remote Reward Service (unirl-reward-service)](#9.2)
Covers the standalone FastAPI-based reward service. Explains the gateway architecture, Ray WorkerGroup management for scorers, and how to deploy the service for multi-host RL training.

---

# Page: Local Reward Scorers

# Local Reward Scorers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [unirl/reward/local/pickscore.py](unirl/reward/local/pickscore.py)

</details>



Local reward scorers are in-process reward models or rule-based evaluators that execute within the training loop. Unlike remote reward services that require a separate FastAPI infrastructure, local scorers are instantiated directly by the `RewardService` and run on the trainer's compute resources. They provide high-throughput scoring for image-text alignment, aesthetic quality, OCR accuracy, and mathematical correctness.

## Architecture and Base Class

All local reward scorers inherit from the `LocalRewardBackend` base class. This abstraction manages model loading, device placement, and batching logic, ensuring a consistent interface for the `RewardService`.

### LocalRewardBackend Interface
The base class defines the lifecycle and execution contract for every local scorer:
*   **`canonical_model_name`**: A unique string identifier used to route configuration from the Hydra recipe to the specific class [unirl/reward/local/pickscore.py:20-20]().
*   **`_load_model()`**: An abstract method where the scorer initializes its underlying model (e.g., loading a CLIP model from HuggingFace) [unirl/reward/local/pickscore.py:30-42]().
*   **`_compute_model_rewards(request)`**: The core execution logic that takes a `RewardRequest` (containing images, prompts, and completions) and returns a list of float rewards [unirl/reward/local/pickscore.py:43-95]().

### Data Flow: From Rollout to Score
The diagram below illustrates how a `RewardRequest` is processed by a local scorer entity.

**Diagram: Local Scorer Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt (Text)"]
        C["Completion (Text/Image)"]
    end

    subgraph "Code Entity Space (LocalRewardBackend)"
        RR["RewardRequest"]
        LRB["LocalRewardBackend subclass"]
        LM["_load_model()"]
        CMR["_compute_model_rewards()"]
        PROC["Processor / Tokenizer"]
        GPU["GPU Model (Eval Mode)"]
    end

    P --> RR
    C --> RR
    RR --> CMR
    LM --> GPU
    CMR --> PROC
    PROC --> GPU
    GPU --> RES["List[float] Rewards"]
```
Sources: [unirl/reward/local/pickscore.py:17-95](), [unirl/types/reward.py:1-20]()

---

## Supported Local Scorers

UniRL includes a variety of specialized scorers for different modalities and tasks.

### Image-Text Alignment and Aesthetic
These scorers evaluate how well a generated image matches a prompt or how visually appealing it is.

| Scorer | Class / Code Reference | Description |
| :--- | :--- | :--- |
| **PickScore** | `PickScoreRewardScorer` | Evaluates image-text alignment using the PickScore v1 model. It normalizes scores by a factor of 26 [unirl/reward/local/pickscore.py:17-95](). |
| **CLIP** | `CLIPRewardScorer` | Uses OpenAI/LAION CLIP models to calculate cosine similarity between image and text embeddings. |
| **HPS v2/v3** | `HPSRewardScorer` | Human Preference Score for images, focusing on alignment with human aesthetic and prompt following. |
| **ImageReward** | `ImageRewardScorer` | A general-purpose text-to-image human preference model. |
| **Aesthetic** | `AestheticRewardScorer` | Predicts a scalar aesthetic score (typically 1-10) for generated images. |

### Mathematical and Reasoning Verification
For Autoregressive (AR) models, UniRL provides rule-based scorers that verify the correctness of mathematical answers against ground truth.

| Scorer | Class / Code Reference | Description |
| :--- | :--- | :--- |
| **MathBoxed** | `MathBoxedRewardScorer` | Extracts the answer within `\boxed{}` and compares it to the ground truth using string or symbolic matching [DRPO/README.md:34-37](). |
| **MathVerify** | `MathVerifyRewardScorer` | A more robust mathematical verifier for complex LaTeX expressions. |
| **MultipleChoice** | `MultipleChoiceRewardScorer` | Evaluates models on multiple-choice datasets by checking the predicted option against the metadata. |

### Multimodal and Video Evaluation
Advanced scorers for OCR tasks and temporal video consistency.

| Scorer | Class / Code Reference | Description |
| :--- | :--- | :--- |
| **OCR (GOT-OCR)** | `GOTOCRRewardScorer` | Uses the GOT-OCR-2.0 model to verify if text requested in a prompt actually appears in the generated image. |
| **GenEval2** | `GenEval2RewardScorer` | A suite of compositional evaluations for text-to-image models. |
| **VideoPickScore**| `VideoPickScoreScorer` | Extends PickScore logic to video sequences by averaging or pooling scores across frames. |

---

## Implementation Detail: PickScore Example

The `PickScoreRewardScorer` serves as the reference implementation for embedding-based local scorers. It uses a `CLIPProcessor` to tokenize text and process images, then computes a scaled dot product between the normalized features.

**Code Entity Map: PickScore Logic**
```mermaid
graph LR
    subgraph "Input Processing"
        I["request.images"]
        PR["request.prompts"]
        P["self.processor"]
    end

    subgraph "Model Execution"
        M["self.model (CLIPModel)"]
        IF["get_image_features"]
        TF["get_text_features"]
    end

    subgraph "Reward Calculation"
        NORM["L2 Normalization"]
        DOT["Matrix Multiplication"]
        SCALE["logit_scale / 26"]
    end

    I --> P
    PR --> P
    P --> IF
    P --> TF
    IF --> NORM
    TF --> NORM
    NORM --> DOT
    DOT --> SCALE
    SCALE --> RET["List[float]"]
```
Sources: [unirl/reward/local/pickscore.py:43-95]()

### Configuration via Spec Classes
Each scorer has a corresponding `dataclass` for configuration, such as `PickScoreSpec`. This spec defines the `batch_size`, `device` (supporting "auto" or specific CUDA IDs), and the HuggingFace `model_id` [unirl/reward/local/pickscore.py:98-106]().

---

## Usage in Algorithms (e.g., DRPO)

Local scorers are often used to provide the reward signal for algorithms like **DRPO** (Divergence-Regularized Policy Optimization). In the DRPO pipeline, the `MathBoxedRewardScorer` evaluates the generated completions against the DAPO-Math dataset. These rewards are then used to compute the group-relative advantages that drive the smooth quadratic loss [DRPO/README.md:34-37]().

Sources: [DRPO/README.md:1-12](), [DRPO/config.yaml:23-31]()

---

# Page: Remote Reward Service (unirl-reward-service)

# Remote Reward Service (unirl-reward-service)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl-reward-service/configs/editreward_service.yaml](unirl-reward-service/configs/editreward_service.yaml)
- [unirl-reward-service/configs/service.example.yaml](unirl-reward-service/configs/service.example.yaml)
- [unirl-reward-service/envs/editreward.txt](unirl-reward-service/envs/editreward.txt)
- [unirl-reward-service/reward_service/scorers/_editreward/__init__.py](unirl-reward-service/reward_service/scorers/_editreward/__init__.py)
- [unirl-reward-service/reward_service/scorers/editreward.py](unirl-reward-service/reward_service/scorers/editreward.py)
- [unirl-reward-service/reward_service/scorers/registry.py](unirl-reward-service/reward_service/scorers/registry.py)

</details>



The `unirl-reward-service` is a standalone, high-performance reward inference system designed to decouple heavy reward model dependencies from the main RL training process. It leverages **FastAPI** for the HTTP gateway and **Ray** for distributed execution, providing resource isolation and dependency sandboxing for a wide variety of multimodal reward models.

### Purpose and Scope
In multimodal RL (especially for image and video generation), reward models often have conflicting dependencies (e.g., specific versions of `transformers`, `vLLM`, or custom CUDA kernels like `mmcv`). The Remote Reward Service solves this by:
1.  **Dependency Isolation**: Running each reward model type in its own Ray `runtime_env` (virtual environment) [unirl-reward-service/reward_service/scorers/registry.py:46-49]().
2.  **Resource Management**: Allocating specific GPU/CPU budgets per reward model replica [unirl-reward-service/configs/service.example.yaml:6-11]().
3.  **Horizontal Scaling**: Deploying multiple replicas of a scorer across a Ray cluster to handle high-throughput rollout batches.

---

### System Architecture

The service follows a "Gateway + WorkerGroup" topology. The Gateway receives HTTP requests, validates them, and dispatches scoring tasks to the appropriate Ray Actor groups.

#### Architecture Diagram: Reward Service Data Flow
This diagram shows how a `ScoreRequest` moves from the HTTP entry point through the Ray orchestration layer to the specific model implementations.

```mermaid
graph TD
    subgraph "HTTP Gateway (FastAPI)"
        A["/score POST"] --> B["GatewayServer"]
        B --> C["RewardManager"]
    end

    subgraph "Ray Cluster"
        C --> D["ScorerActorGroup (CLIP)"]
        C --> E["ScorerActorGroup (HPSv3)"]
        C --> F["ScorerActorGroup (EditReward)"]

        subgraph "Isolated Worker (Ray Actor)"
            D --> D1["clip.txt venv"]
            D1 --> D2["CLIPScorer.score()"]
        end

        subgraph "VLLM Worker (Ray Actor)"
            E --> E1["hpsv3.txt venv"]
            E1 --> E2["HPSv3Scorer.score()"]
        end
        
        subgraph "EditReward Worker"
            F --> F1["editreward.txt venv"]
            F1 --> F2["EditRewardScorer.score()"]
        end
    end

    D2 --> G["ScoreResponse"]
    E2 --> G
    F2 --> G
```
**Sources:** [unirl-reward-service/reward_service/scorers/registry.py:50-63](), [unirl-reward-service/configs/service.example.yaml:26-40]()

---

### Scorer Implementation and Registry

The service uses a registry pattern to map reward names to their respective `BaseScorer` implementations. This allows the gateway to dynamically load the correct class only within the isolated Ray worker process, avoiding dependency leaks in the main server process.

#### Key Code Entities
| Entity | Role | Location |
| :--- | :--- | :--- |
| `BaseScorer` | Abstract base class defining the `score()` and `close()` interface. | `reward_service/scorers/base.py` |
| `SCORER_MODULES` | Dictionary mapping scorer names (e.g., `clip`) to module paths. | [unirl-reward-service/reward_service/scorers/registry.py:50-63]() |
| `register()` | Decorator/Function to add a scorer to the global registry. | [unirl-reward-service/reward_service/scorers/registry.py:19-22]() |
| `EditRewardScorer` | Specialized scorer for image editing (Qwen2.5-VL-7B based). | [unirl-reward-service/reward_service/scorers/editreward.py:27-32]() |

#### Code Entity Mapping: EditReward Example
This diagram bridges the configuration name to the specific code classes and their initialization parameters.

```mermaid
graph LR
    subgraph "Configuration (YAML)"
        CONF["name: editreward"]
        PARAMS["params: checkpoint_path, rm_head_type"]
    end

    subgraph "Registry & Factory"
        REG["SCORER_MODULES['editreward']"]
        IMPL["EditRewardScorer"]
    end

    subgraph "Model Logic"
        INF["EditRewardInferencer"]
        SCORE["_score_single()"]
    end

    CONF --> REG
    REG --> IMPL
    IMPL -- "instantiates" --> INF
    PARAMS -- "passed to" --> IMPL
    IMPL -- "implements" --> SCORE
```
**Sources:** [unirl-reward-service/reward_service/scorers/editreward.py:33-60](), [unirl-reward-service/reward_service/scorers/registry.py:62]()

---

### Supported Models and Metrics

The service supports a wide range of reward models, categorized by their underlying engine:

| Scorer Name | Underlying Model | Metrics Produced | Resource Requirement |
| :--- | :--- | :--- | :--- |
| `clip` | OpenAI CLIP ViT-L/14 | Alignment score | 1 GPU |
| `pickscore` | PickScore v1 | Aesthetic/Preference | 1 GPU |
| `imagereward` | ImageReward v1.0 | Human preference | 1 GPU |
| `hpsv2`/`hpsv3` | HPS v2.1 / v3 | Human preference | 1 GPU |
| `unified_reward` | UnifiedReward-qwen-7b | alignment, coherence, style | 1 GPU (TP=1) |
| `geneval2` | Qwen3-VL-8B-Instruct | Soft-TIFA (VQA) | 2 GPUs (TP=2) |
| `ocr` | GOT-OCR-2.0 | Edit-distance similarity | 1 GPU |
| `editreward` | MiMo-VL-7B | edit_following, edit_quality | 1 GPU [unirl-reward-service/reward_service/scorers/editreward.py:30-31]() |

---

### Dependency Isolation via per-scorer venvs

A critical feature of the service is the use of `runtime_env` to isolate Python environments. Each scorer in the `service.yaml` can specify a `runtime_env` file (e.g., `envs/clip.txt`). 

When Ray starts a `ScorerActor`, it:
1.  Creates a fresh virtual environment.
2.  Installs the dependencies listed in the `.txt` file.
3.  Imports the scorer module only within that environment [unirl-reward-service/reward_service/scorers/registry.py:46-49]().

For complex models like **EditReward**, the environment includes heavy-duty libraries like `deepspeed`, `peft`, and `transformers==4.57.0` [unirl-reward-service/envs/editreward.txt:19-27]().

---

### Deployment and Configuration

The service is configured via a YAML file that defines the server settings and the list of active reward models.

#### Example Configuration (EditReward)
[unirl-reward-service/configs/editreward_service.yaml:10-28]()
```yaml
server:
  host: 0.0.0.0
  port: 8080
  score_timeout_s: 300.0

rewards:
  - name: editreward
    scorer: editreward
    runtime_env: envs/editreward.txt
    num_replicas: 1
    num_gpus: 1
    params:
      checkpoint_path: TIGER-Lab/EditReward-MiMo-VL-7B-SFT-2508
      rm_head_type: ranknet_multi_head
```

#### Multi-Host Deployment
For large-scale training, the reward service can be deployed on a dedicated node (or cluster of nodes).
1.  **Start Ray Head**: `ray start --head --port=6379 --num-gpus=X` [unirl-reward-service/configs/editreward_service.yaml:7]()
2.  **Launch Service**: `python -m reward_service --config configs/service.yaml` [unirl-reward-service/configs/editreward_service.yaml:8]()
3.  **Connect Trainer**: Set the environment variable `REWARD_SERVICE_URL=http://<node_ip>:8080` on the training nodes [unirl-reward-service/configs/editreward_service.yaml:4]().

### Error Handling and Timeouts
The service implements a `score_timeout_s` per reward. If a specific model exceeds this deadline (e.g., due to a cold-start or heavy vLLM batch), the service returns `NaN` for that specific reward but does not block other rewards in the same batch [unirl-reward-service/configs/service.example.yaml:20-24](). Individual scorers like `EditRewardScorer` also wrap their internal `_score_single` calls in try-except blocks to ensure robust operation [unirl-reward-service/reward_service/scorers/editreward.py:69-74]().

**Sources:**
- [unirl-reward-service/configs/editreward_service.yaml]()
- [unirl-reward-service/configs/service.example.yaml]()
- [unirl-reward-service/reward_service/scorers/editreward.py]()
- [unirl-reward-service/reward_service/scorers/registry.py]()
- [unirl-reward-service/envs/editreward.txt]()

---

# Page: Data Sources and Datasets

# Data Sources and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/image_edit/README.md](datasets/image_edit/README.md)
- [datasets/image_edit/test.jsonl](datasets/image_edit/test.jsonl)
- [datasets/image_edit/train.jsonl](datasets/image_edit/train.jsonl)
- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)
- [examples/diffusion/flux2_klein_sglang.yaml](examples/diffusion/flux2_klein_sglang.yaml)
- [unirl/utils/prepare_dapo_math.py](unirl/utils/prepare_dapo_math.py)

</details>



The data layer in UniRL is responsible for ingesting, shuffling, and distributing prompts and metadata to the RL training loop. It supports both pure text (Autoregressive) and multimodal (Diffusion) workloads through a unified JSONL format.

## Data Infrastructure

UniRL utilizes two primary data source classes to manage the flow of training and evaluation samples. These classes handle the conversion of raw JSONL records into internal data structures used by the rollout engines and reward systems.

### RLDataSource and MultimodalRLDataSource

*   **`RLDataSource`**: The base class for managing prompt data. It handles file I/O, shuffling, and the core iteration logic for training epochs.
*   **`MultimodalRLDataSource`**: An extension of the base data source specifically designed to handle complex media types (images, videos). It processes the `media` field in JSONL records, remapping URIs and setting up conditioning roles for multimodal models like HunyuanImage3 or Stable Diffusion 3 [datasets/image_edit/README.md:35-37]().

### Data Flow Diagram

The following diagram illustrates how data moves from the physical JSONL files on disk into the distributed RL pipeline.

**Data Ingestion and Distribution Flow**
```mermaid
graph TD
    subgraph "Storage Layer"
        JSONL["JSONL Files (.jsonl)"]
    end

    subgraph "Data Layer (Driver Process)"
        DS["MultimodalRLDataSource"]
        BUF["Internal Prompt Buffer"]
    end

    subgraph "Code Entities"
        Recipe["Recipe YAML (data_path)"]
        Trainer["BaseTrainer"]
        Engine["RolloutEngine"]
    end

    JSONL -->|"Read"| DS
    Recipe -->|"Configures"| DS
    DS -->|"Shuffle/Batch"| BUF
    BUF -->|"Dispatch"| Trainer
    Trainer -->|"RolloutReq"| Engine
```
Sources: [datasets/image_edit/README.md:35-44](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:21-23]()

## Dataset Formats

UniRL standardizes on a line-delimited JSON (JSONL) format. Each line represents a single sample (prompt + metadata).

### JSONL Schema

A typical record contains the following fields:
1.  **`prompt`**: The text instruction or question [datasets/image_edit/README.md:18]().
2.  **`media`** (Optional): A list of media objects. Each object includes a `modality` (e.g., "image"), a `role` ("condition" for input, "target" for reference), and a `uri` [datasets/image_edit/README.md:19]().
3.  **`metadata`**: A dictionary of auxiliary information, such as ground-truth answers for math problems or source dataset IDs [datasets/image_edit/README.md:20]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `prompt` | String | The input text for the model. |
| `media` | List[Dict] | Multimodal inputs (e.g., source images for editing). |
| `metadata` | Dict | Ground truth, IDs, or pre-computed scores. |

Sources: [datasets/image_edit/README.md:16-29](), [unirl/utils/prepare_dapo_math.py:86-86]()

## Key Datasets and Preparation

### DAPO-Math (LLM Reasoning)
The DAPO-Math dataset is used for training reasoning models like Qwen3-4B-Base using the DRPO algorithm. It consists of 17,000 rule-verifiable competition math problems [unirl/utils/prepare_dapo_math.py:8-9]().

*   **Preparation Script**: `unirl/utils/prepare_dapo_math.py` converts raw HuggingFace datasets (DAPO-Math-17k, AIME 2024, AIME 2025) into the local JSONL format [unirl/utils/prepare_dapo_math.py:1-22]().
*   **Prompt Processing**: The script includes a `BOXED_SUFFIX` to instruct models to output final answers within LaTeX `\boxed{}` tags for consistent reward parsing [unirl/utils/prepare_dapo_math.py:31-31]().
*   **Schema Mapping**: The `_extract_prompt` and `_extract_answer` functions handle various upstream schemas, including the `verl` chat format and plain question/answer columns [unirl/utils/prepare_dapo_math.py:34-60]().

### Image Editing Dataset
This dataset is curated for instruction-guided image editing RL. It contains 19,000 training samples and 1,000 test samples [datasets/image_edit/README.md:48-49]().

*   **Sources**: Derived from OpenGPT-4o-Image and ShareGPT-4o-Image [datasets/image_edit/README.md:7-10]().
*   **Configuration**: Samples specify a source image with `role: "condition"`, which `MultimodalRLDataSource` loads as the starting point for the diffusion model [datasets/image_edit/README.md:25-25]().

### Evaluation Datasets
*   **AIME 2024/2025**: Used for evaluating mathematical reasoning performance. The preparation script combines these into a single `aime_eval.jsonl` [unirl/utils/prepare_dapo_math.py:122-133]().
*   **GenEval2 & PickScore**: Datasets often paired with specific reward models to benchmark visual alignment and prompt adherence.

Sources: [unirl/utils/prepare_dapo_math.py:1-138](), [datasets/image_edit/README.md:1-51]()

## Recipe Integration

Data paths are wired into training recipes (Hydra YAML configs) via the `data_path` and `eval_data_path` variables.

### Configuration Example (Diffusion)
In a diffusion recipe, the `model_config` and `strategy` are often shared between the data source and the rollout engine to ensure consistent preprocessing [examples/diffusion/flux2_klein_sglang.yaml:34-46]().

```yaml
data_source:
  _target_: unirl.data.data_source.MultimodalRLDataSource
  args:
    run:
      data_path: ${oc.env:DATA_PATH}
      eval_data_path: ${oc.env:EVAL_DATA_PATH}
    algorithm:
      prompts_per_rollout: ${batch_size}
```

### Configuration Example (AR/LLM)
For AR models, the trainer uses `adv_normalization_scope: group` which requires the data source to provide enough samples per prompt (defined by `n` in the recipe) to calculate group-relative advantages [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:35-36]().

Sources: [examples/diffusion/flux2_klein_sglang.yaml:34-46](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:21-39](), [datasets/image_edit/README.md:32-44]()

---

# Page: Tooling and Observability

# Tooling and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [unirl/tools/__init__.py](unirl/tools/__init__.py)
- [unirl/tools/export_hf.py](unirl/tools/export_hf.py)
- [unirl/utils/wandb_logger.py](unirl/utils/wandb_logger.py)

</details>



The UniRL framework provides a robust suite of developer-facing tools for monitoring experiments, profiling performance, and managing the model lifecycle from training to production deployment. This includes high-fidelity logging with Weights & Biases (WandB), a detailed phase-based timing system, and offline tools for merging LoRA adapters into standard Hugging Face formats.

### Observability and Performance Tracking

UniRL uses a specialized logging infrastructure centered around the `UniRLWandBLogger` [unirl/utils/wandb_logger.py:178-190](). This logger is designed to provide parity across different RL algorithms (GRPO, FlowGRPO, NFT) while handling the complexities of multimodal data, such as logging generated images or videos at specific intervals [unirl/utils/wandb_logger.py:189-190]().

To provide deep insight into the RL loop's efficiency, UniRL implements a "Phase Timing" system. The `PhaseTimer` class [unirl/utils/wandb_logger.py:43-62]() tracks wall-clock time for distinct operations within a single training step. The `install_phase_timing` utility [unirl/utils/wandb_logger.py:95-144]() automatically wraps trainer methods—such as `rollout.generate`, `reward.score_and_attach`, and `stack.train_track`—to attribute time to specific phases without requiring manual instrumentation in the trainer code [unirl/utils/wandb_logger.py:85-92]().

**Tooling and Logging Architecture**

The following diagram illustrates how the `BaseTrainer` orchestrates logging and timing entities.

| Entity | Role |
| :--- | :--- |
| `UniRLWandBLogger` | Centralized metric and media sink [unirl/utils/wandb_logger.py:178](). |
| `PhaseTimer` | Accumulates wall-clock time per named phase (e.g., "generate", "reward") [unirl/utils/wandb_logger.py:43](). |
| `install_phase_timing` | Monkey-patches the `BaseTrainer` to enable automatic profiling [unirl/utils/wandb_logger.py:95](). |
| `_STEP_PHASE_SPECS` | Defines the standard methods and phase names to be timed [unirl/utils/wandb_logger.py:85](). |

```mermaid
graph TD
    subgraph "Observability Space"
        Trainer["BaseTrainer"]
        Timer["PhaseTimer"]
        Logger["UniRLWandBLogger"]
    end

    subgraph "Code Entity Space"
        install_phase_timing["install_phase_timing()"]
        log_rollout_step["log_rollout_step()"]
        train_step["train_step()"]
        STEP_PHASE_SPECS["_STEP_PHASE_SPECS"]
    end

    Trainer -- "wraps via" --> install_phase_timing
    install_phase_timing -- "reads" --> STEP_PHASE_SPECS
    train_step -- "triggers" --> Timer
    Timer -- "populates" --> log_rollout_step
    log_rollout_step -- "sends to" --> Logger
```
**Sources:** [unirl/utils/wandb_logger.py:43-178](), [unirl/utils/wandb_logger.py:85-95]()

For details on metric aggregation and media logging, see [Experiment Logging: UniRLWandBLogger and PhaseTimer](#11.1).

### Model Export and Deployment

UniRL checkpoints are saved as raw trainer pickles containing the policy state dict (often with PEFT/LoRA keys), optimizer state, and scheduler state [unirl/tools/export_hf.py:3-9](). To bridge the gap between training and inference, the `export_hf` tool [unirl/tools/export_hf.py:1-34]() provides an offline workflow to:
1.  **Fold LoRA Adapters**: Merges `lora_A` and `lora_B` weights into the base weights using the recorded `lora_alpha` [unirl/tools/export_hf.py:56-60]().
2.  **Restore Upstream Names**: Maps internal PEFT-injected names (e.g., `*.base_layer.weight`) back to standard Hugging Face parameter names [unirl/tools/export_hf.py:85-93]().
3.  **Standard HF Export**: Writes a folder compatible with `save_pretrained`, supporting both `transformers` (for AR models) and `diffusers` (for DiT models) libraries [unirl/tools/export_hf.py:134-164]().

**Model Export Flow**

```mermaid
graph LR
    subgraph "Storage"
        CKPT["checkpoint.pt"]
        BASE["Base Model (HF)"]
    end

    subgraph "Logic: unirl.tools.export_hf"
        Merge["merge_lora_state_dict()"]
        Fold["fold_adapter_into_base()"]
    end

    CKPT -- "policy_state_dict" --> Merge
    BASE -- "state_dict" --> Fold
    Merge -- "if save_mode=full" --> Fold
    Fold -- "outputs" --> HF_DIR["HF save_pretrained folder"]
```
**Sources:** [unirl/tools/export_hf.py:62-125](), [unirl/tools/export_hf.py:148-152]()

### CI/CD and Configuration
UniRL includes a GitHub Actions workflow for publishing the package to PyPI or TestPyPI [ .github/workflows/publish.yml:1-14](). This workflow uses OpenID Connect (OIDC) for Trusted Publishing, eliminating the need for stored secrets [ .github/workflows/publish.yml:48-50]().

The framework also utilizes a Hydra-based configuration system that supports validation of complex RL recipes, ensuring that hyperparameters (like LoRA alpha or sampling parameters) are correctly propagated from the config to the `FSDPBackend` and subsequently recorded in checkpoints [unirl/tools/export_hf.py:150-152]().

For details on the checkpoint lifecycle and the publish workflow, see [Checkpoint Export and Model Publishing](#11.2).

***

### Child Pages
- [Experiment Logging: UniRLWandBLogger and PhaseTimer](#11.1) — Deep dive into `UniRLWandBLogger` methods, the `optimizer_step` axis, and `PhaseTimer` wall-clock attribution.
- [Checkpoint Export and Model Publishing](#11.2) — Covers the `export_hf` tool, LoRA folding logic, and the GitHub Actions `publish` workflow.

---

# Page: Experiment Logging: UniRLWandBLogger and PhaseTimer

# Experiment Logging: UniRLWandBLogger and PhaseTimer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/utils/wandb_logger.py](unirl/utils/wandb_logger.py)

</details>



The UniRL framework provides a specialized observability suite designed for reinforcement learning workflows. The primary components are `UniRLWandBLogger`, which handles metric and media synchronization with Weights & Biases (WandB), and `PhaseTimer`, which provides granular wall-clock attribution across the five-phase RL loop (rollout, reward, advantage, train, sync).

### UniRLWandBLogger

`UniRLWandBLogger` is the centralized logging entity used by all trainers in UniRL. It is typically initialized via the `init_logger` factory function [unirl/utils/wandb_logger.py:9-12](). The logger is designed to maintain compatibility with various RL algorithms like DanceGRPO, FlowGRPO, and DiffusionNFT by providing standardized logging interfaces [unirl/utils/wandb_logger.py:181-182]().

#### Key Methods and Data Flow

The logger operates on two primary axes: the **Rollout ID** (total number of environment interactions) and the **Optimizer Step** (total number of gradient updates).

| Method | Purpose | Key Parameters |
|:---|:---|:---|
| `log_step` | Logs training-side metrics (loss, grad norm). | `step` (optimizer step), `metrics` |
| `log_rollout` | Logs rollout-side metrics (rewards, advantages). | `rollout_id`, `metrics` |
| `log_rollout_step` | High-level wrapper for a complete RL iteration. | `rollout_id`, `TrainStepResult`, `RolloutResp` |
| `log_perf` | Logs system performance (throughput, memory). | `rollout_id`, `metrics` |
| `log_generated_media` | Logs images or video generated during rollout. | `rollout_id`, `RolloutResp` |
| `log_eval` | Logs evaluation results. | `rollout_id`, `metrics` |

#### Media Logging Intervals
To prevent excessive storage usage and network overhead, media logging (images/videos) is governed by `media_log_interval` [unirl/utils/wandb_logger.py:189-190](). This determines how frequently the `log_generated_media` method actually uploads data to WandB based on the `rollout_id`.

#### Multi-Track Result Aggregation
In multi-track trainers (like `PETrainer` or `UnifiedModelTrainer`), results from multiple training tracks (e.g., an AR track and a Diffusion track) are aggregated. The logger handles `TrainStepResult` objects, which contain lists of metrics for each track, and flattens them for visualization.

**Sources:** [unirl/utils/wandb_logger.py:178-200](), [unirl/utils/wandb_logger.py:43-62]()

### PhaseTimer and Performance Attribution

UniRL uses a non-invasive timing mechanism to attribute wall-clock time to specific phases of the training loop. This is critical for identifying bottlenecks in distributed setups where "rollout" might be bottlenecked by network latency or "train" might be bottlenecked by GPU compute.

#### PhaseTimer Class
`PhaseTimer` is a context-manager-based accumulator. It tracks wall-clock seconds from construction and allows nested or sequential phase blocks to accumulate time under specific keys [unirl/utils/wandb_logger.py:43-62]().

#### install_phase_timing
The `install_phase_timing` function is a framework-level extension that wraps a trainer's `train_step` without requiring manual edits to the trainer code [unirl/utils/wandb_logger.py:95-97](). It uses `functools.wraps` to intercept calls to major collaborators:

1.  **Rollout**: `wake_up`, `generate`, `sleep`
2.  **Weight Sync**: `sync`
3.  **Reward**: `score_and_attach`
4.  **Train Stack**: `train_track`

**Sources:** [unirl/utils/wandb_logger.py:43-80](), [unirl/utils/wandb_logger.py:85-92](), [unirl/utils/wandb_logger.py:95-121]()

### System Entity Mapping

The following diagrams illustrate the relationship between the logging infrastructure and the training loop entities.

**Diagram 1: Logger Factory and Trainer Integration**
This diagram shows how `BaseTrainer` initializes the logging subsystem and how `install_phase_timing` hooks into the trainer's lifecycle.

```mermaid
graph TD
    subgraph "Initialization Space"
        A["BaseTrainer._init_wandb()"] --> B["init_logger()"]
        B --> C["UniRLWandBLogger"]
        A --> D["install_phase_timing(trainer)"]
    end

    subgraph "Code Entities"
        D -- "wraps" --> E["trainer.train_step"]
        D -- "wraps" --> F["rollout.generate"]
        D -- "wraps" --> G["stack.train_track"]
        D -- "wraps" --> H["weight_sync.sync"]
    end

    subgraph "Data Sink"
        C -- "log_step" --> I["WandB Dashboard"]
        C -- "log_rollout" --> I
    end
```
**Sources:** [unirl/utils/wandb_logger.py:9-12](), [unirl/utils/wandb_logger.py:95-121](), [unirl/utils/wandb_logger.py:178-182]()

**Diagram 2: Phase Timing Data Flow**
This diagram maps the natural language "Phases" to the specific code methods being timed and how they are reported.

```mermaid
graph LR
    subgraph "Natural Language Phases"
        P1["Generation Phase"]
        P2["Training Phase"]
        P3["Synchronization Phase"]
    end

    subgraph "Code Entity Space"
        P1 --> CE1["rollout.generate()"]
        P2 --> CE2["stack.train_track()"]
        P3 --> CE3["weight_sync.sync()"]
    end

    subgraph "Timing Logic"
        CE1 -- "timer.phase('generate')" --> T["PhaseTimer.phases"]
        CE2 -- "timer.phase('train')" --> T
        CE3 -- "timer.phase('weight_sync')" --> T
    end

    T --> L["UniRLWandBLogger.log_rollout_step"]
    L --> W["perf/generate_time_s"]
    L --> X["perf/train_time_s"]
```
**Sources:** [unirl/utils/wandb_logger.py:43-62](), [unirl/utils/wandb_logger.py:85-92](), [unirl/utils/wandb_logger.py:168-175]()

### Implementation Details

#### The Optimizer Step Axis
While standard RL logs by "environment steps" (Rollout ID), UniRL also tracks `optimizer_step`. This is crucial because `num_updates_per_batch` (multi-epoch training) can cause the optimizer step to decouple from the rollout count. `UniRLWandBLogger` ensures that training loss is plotted against the correct gradient update index [unirl/utils/wandb_logger.py:181-190]().

#### Phase Timing Semantics
The `install_phase_timing` wrapper handles the "blocking barrier" nature of UniRL's distributed dispatch. Because `handle_fn` in the distributed runtime performs a `ray.get` on all workers before returning, the time recorded by `PhaseTimer` represents the true critical-path wall-clock for that phase [unirl/utils/wandb_logger.py:114-116]().

If a collaborator were to become asynchronous (returning before work finishes), the phase time would collapse to the submission time, and the remaining duration would appear in the "residual" (total step time minus the sum of phase times) [unirl/utils/wandb_logger.py:117-120]().

**Sources:** [unirl/utils/wandb_logger.py:95-121](), [unirl/utils/wandb_logger.py:127-143]()

---

# Page: Checkpoint Export and Model Publishing

# Checkpoint Export and Model Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [unirl/tools/__init__.py](unirl/tools/__init__.py)
- [unirl/tools/export_hf.py](unirl/tools/export_hf.py)

</details>



This page describes the lifecycle of a UniRL model after training: from the raw trainer checkpoint to a merged, Hugging Face-compatible model ready for deployment. It details the `export_hf` tool, the mechanisms for folding LoRA adapters, and the automated publishing workflows for the UniRL library itself.

## The Training-to-Deployment Lifecycle

The UniRL workflow transitions through three distinct phases:
1.  **Training & Checkpointing**: The `BaseTrainer` periodically saves `checkpoint.pt` files containing the FSDP-wrapped state dict (including LoRA adapters), optimizer states, and trainer metadata [unirl/tools/export_hf.py:3-11]().
2.  **Offline Export**: The `export_hf` tool processes these raw checkpoints, merges PEFT adapters into the base weights, and converts the result into a standard `save_pretrained` format [unirl/tools/export_hf.py:1-11]().
3.  **Publishing**: Models are uploaded to the Hugging Face Hub, while the UniRL library itself is published via GitHub Actions [unirl/tools/export_hf.py:31-34](), [.github/workflows/publish.yml:1-15]().

### Data Flow: Checkpoint to HF Model

The following diagram illustrates how the `export_hf` tool bridges the internal trainer state to the external Hugging Face ecosystem.

**Diagram: Checkpoint Export Data Flow**
```mermaid
graph TD
    subgraph "Internal Trainer State"
        A["checkpoint.pt"] -- "policy_state_dict" --> B["Raw State Dict"]
        A -- "lora_config" --> C["Scaling Metadata"]
    end

    subgraph "export_hf Tool"
        B --> D["merge_lora_state_dict"]
        C --> D
        E["Base Model (HF Hub)"] -- "AutoModel.from_pretrained" --> F["Base State Dict"]
        F --> G["fold_adapter_into_base"]
        D -- "If save_mode=full" --> H["Merged State Dict"]
        G -- "If save_mode=adapter" --> H
    end

    subgraph "Hugging Face Output"
        H --> I["model.save_pretrained()"]
        I --> J["config.json"]
        I --> K["model.safetensors"]
    end
```
Sources: [unirl/tools/export_hf.py:1-34](), [unirl/tools/export_hf.py:62-125]()

## The export_hf Tooling

The `unirl.tools.export_hf` script is the primary utility for converting UniRL checkpoints. It handles two specific "flavors" of checkpoints produced by the `FSDPBackend`:

1.  **Full Checkpoints (`save_mode=full`)**: These contain the base weights plus the LoRA adapters in a single state dict. The tool uses `merge_lora_state_dict` to fold them [unirl/tools/export_hf.py:62-68]().
2.  **Adapter Checkpoints (`save_mode=adapter`)**: These contain only the LoRA weights. The tool uses `fold_adapter_into_base` to merge these onto a freshly downloaded base model [unirl/tools/export_hf.py:100-107]().

### Implementation Details

The core of the export process is the `_fold` function, which performs a high-precision merge.

*   **Precision Management**: The merge is performed in `fp32` to prevent rounding errors (e.g., when a `bf16` base is updated by a small `bf16` delta) before being cast back to the target `dtype` [unirl/tools/export_hf.py:56-59]().
*   **Scaling**: The LoRA delta is scaled by $\frac{\alpha}{r}$, where $\alpha$ is the `lora_alpha` and $r$ is the rank (determined by the tensor shape) [unirl/tools/export_hf.py:58-59]().
*   **Key Mapping**: The tool strips PEFT-specific naming conventions (like `.base_layer.`) to restore the original parameter names expected by `transformers` or `diffusers` [unirl/tools/export_hf.py:85-93]().

### Configuration Parameters

| Parameter | Purpose | Code Reference |
| :--- | :--- | :--- |
| `--library` | Choice between `transformers` (LLMs) or `diffusers` (Diffusion/DiT). | [unirl/tools/export_hf.py:134]() |
| `--subfolder` | Target sub-component (e.g., `transformer` for SD3). | [unirl/tools/export_hf.py:133]() |
| `--adapter` | The adapter name to export. Defaults to `default`. | [unirl/tools/export_hf.py:135]() |
| `--adapter old` | Special case for **DiffusionNFT** to export the EMA shadow/anchor model. | [unirl/tools/export_hf.py:135]() |
| `--lora-alpha` | Manual override if the checkpoint lacks a recorded `lora_config`. | [unirl/tools/export_hf.py:137-141]() |

Sources: [unirl/tools/export_hf.py:44-60](), [unirl/tools/export_hf.py:128-143]()

## Model Publishing and CI/CD

UniRL uses GitHub Actions for library distribution, ensuring that the package metadata and build artifacts are verified before reaching PyPI.

### Library Publishing Workflow

The `publish.yml` workflow is a manual-only process (`workflow_dispatch`) to prevent accidental releases. It supports two targets: `pypi` and `testpypi` [.github/workflows/publish.yml:5-14]().

**Diagram: Library Publishing Pipeline**
```mermaid
graph LR
    subgraph "GitHub Actions: Build Job"
        A["checkout@v4"] --> B["python -m build"]
        B --> C["twine check dist/*"]
        C --> D["upload-artifact@v4"]
    end

    subgraph "GitHub Actions: Publish Job"
        D --> E["Download Artifacts"]
        E --> F{"Target?"}
        F -- "testpypi" --> G["pypa/gh-action-pypi-publish"]
        F -- "pypi" --> H["pypa/gh-action-pypi-publish"]
    end

    G --> I[("TestPyPI")]
    H --> J[("PyPI")]
```
Sources: [.github/workflows/publish.yml:17-70]()

### Security and Verification
*   **Trusted Publishing**: The workflow uses OpenID Connect (OIDC) tokens (`id-token: write`) for PyPI's Trusted Publishing, eliminating the need for stored long-lived secrets [.github/workflows/publish.yml:49-50]().
*   **Metadata Validation**: Before uploading, `twine check` is run to ensure the `sdist` and `wheel` packages have valid metadata [.github/workflows/publish.yml:34]().
*   **Environment Isolation**: Deployment targets are gated by GitHub Environments, allowing for reviewer requirements or branch policies to be applied at the repository level [.github/workflows/publish.yml:48]().

Sources: [.github/workflows/publish.yml:32-35](), [.github/workflows/publish.yml:43-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [FlowDPPO/README.md](FlowDPPO/README.md)
- [README.md](README.md)
- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/models/qwen3/ar.py](unirl/models/qwen3/ar.py)
- [unirl/train/backend/fsdp.py](unirl/train/backend/fsdp.py)
- [unirl/train/fsdp_utils.py](unirl/train/fsdp_utils.py)
- [unirl/train/inject.py](unirl/train/inject.py)
- [unirl/trainer/base.py](unirl/trainer/base.py)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/trainer/unified_model.py](unirl/trainer/unified_model.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)
- [unirl/utils/wandb_logger.py](unirl/utils/wandb_logger.py)

</details>



This page provides definitions for the core technical terms, domain concepts, and abbreviations used throughout the UniRL codebase.

## System Architecture Concepts

### 1. Core RL Loop (Rollout-Reward-Advantage-Train)
The central orchestration cycle of the framework. It consists of five distinct phases coordinated by the `BaseTrainer`:
1.  **Rollout**: Generating samples using the policy model via a `BaseRolloutEngine`.
2.  **Reward**: Scoring samples using a `RewardService`.
3.  **Advantage**: Computing advantages (e.g., GRPO/PPO) on the driver side.
4.  **Train**: Updating model weights using a `TrainStack`.
5.  **Sync**: Synchronizing updated weights back to remote rollout workers.

### 2. DevicePool
The abstraction for distributed resource management. It manages a set of Ray workers (one per GPU) and handles the placement of `Remote` objects across the cluster.
*   **Code Pointer**: `DevicePool` in [unirl/distributed/group/device_pool.py]() (referenced in [unirl/trainer/base.py:75-82]()).

### 3. Remote / Handle
*   **Remote**: A class that lives on one or more Ray workers in the `DevicePool`.
*   **Handle**: The driver-side proxy used to dispatch methods to `Remote` objects. It supports various dispatch modes like `BROADCAST` and `DP_SCATTER`.
*   **Code Pointer**: `Remote` in [unirl/distributed/group/remote.py](); `Handle` in [unirl/distributed/group/dispatch.py]().

### 4. Bundle / Pipeline / Stage
The "Model Contract" used to wrap different model families:
*   **Bundle**: Owns the raw model weights and handles loading (e.g., `HunyuanImage3Bundle`).
*   **Pipeline**: Composes multiple stages into a functional generation flow (e.g., `HunyuanImage3Pipeline`).
*   **Stage**: A single functional unit of the model (e.g., `DiffusionStage`, `ARStage`).
*   **Code Pointer**: [unirl/models/hunyuan_image3/bundle.py:51-60](); [unirl/models/hunyuan_image3/pipeline.py:69-70]().

---

## Data Structures

### 5. RolloutReq / RolloutResp
The standardized "on-wire" containers for RL data.
*   **RolloutReq**: Carries input prompts (`primitives`), sampling parameters, and the $\sigma$ schedule.
*   **RolloutResp**: Carries the generated results organized into **Tracks**.
*   **Code Pointer**: `RolloutReq` in [unirl/types/rollout_req.py:66-92](); `RolloutResp` in [unirl/types/rollout_resp.py]().

### 6. Track
A coherent slice of a rollout representing one modality or lifecycle stage (e.g., an "ar" track for text followed by an "image" track for diffusion). Tracks form a fan-out tree linked by `parent_ids`.
*   **Code Pointer**: `RolloutTrack` in [unirl/types/rollout_resp.py:72-104]().

### 7. Segment (TextSegment / LatentSegment)
The mathematical representation of a generated sample within a Track.
*   **TextSegment**: Varlen tokens, log-probs, and `cu_seqlens` for AR models.
*   **LatentSegment**: Diffusion latents ($x_0, x_t$) and noise indices.
*   **Code Pointer**: `Segment` in [unirl/types/segments.py]().

---

## Distributed Runtime & Memory

### 8. TransferQueue (TQ) / Mooncake
A high-performance RDMA-based transport backend used to move large tensors (like latents) between rollout workers and the training mesh without going through the Ray object store.
*   **Code Pointer**: `init_transfer_queue` in [unirl/trainer/base.py:14-49]().

### 9. Colocate Memory Dance (Onload/Offload)
A memory management strategy where FSDP training states (optimizer/grads) are offloaded to CPU during the rollout phase to make room for inference engines, and then onloaded back to GPU for the training phase.
*   **Code Pointer**: `fsdp_offload` and `fsdp_onload` in [unirl/train/fsdp_utils.py:169-184](); usage in `UnifiedModelTrainer` [unirl/trainer/unified_model.py:152-158]().

---

## Algorithms & Training

### 10. TrainStack
The object that manages the "Optimizer half" of the RL loop. It handles mini-batching, gradient accumulation, and the algorithm-specific loss computation.
*   **Code Pointer**: `TrainStack` in [unirl/train/stack.py]().

### 11. FSDPBackend
Wraps the model with PyTorch Fully Sharded Data Parallel (FSDP) and manages LoRA/NFT injection, optimizers, and schedulers.
*   **Code Pointer**: `FSDPBackend` in [unirl/train/backend/fsdp.py:57-190]().

### 12. NFT (Non-Freezing Training / DiffusionNFT)
A specific parameter-efficient fine-tuning (PEFT) method involving dual-adapter EMA (an "active" adapter and a "shadow/old" adapter).
*   **Code Pointer**: `inject_nft` in [unirl/train/inject.py:50](); `nft_state_dict` in [unirl/train/fsdp_utils.py:122-138]().

---

## Visual Glossary: Space Mapping

### Diagram 1: Natural Language to Code Entity Mapping (The RL Loop)
This diagram maps the conceptual phases of the RL loop to the specific classes and methods that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["1. Generate Samples"]
        B["2. Calculate Rewards"]
        C["3. Compute Advantages"]
        D["4. Update Weights"]
        E["5. Sync Weights"]
    end

    subgraph "Code Entity Space"
        A1["BaseRolloutEngine.generate()"]
        B1["RewardService.score_and_attach()"]
        C1["RolloutTrack.compute_advantages()"]
        D1["TrainStack.train_track()"]
        E1["WeightSync.sync()"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
    E -.-> E1

    A1 --> B1
    B1 --> C1
    C1 --> D1
    D1 --> E1
    E1 --> A1
```
**Sources**: [unirl/trainer/pe.py:8-15](), [unirl/trainer/unified_model.py:37-46](), [unirl/utils/wandb_logger.py:85-92]().

### Diagram 2: Model Hierarchy Mapping
This diagram shows how conceptual model components map to the "Bundle/Pipeline/Stage" contract.

```mermaid
graph LR
    subgraph "Conceptual Component"
        ModelWeights["Model Weights"]
        InferenceLogic["Inference Logic"]
        FunctionalBlock["Functional Block"]
    end

    subgraph "Code Entity"
        Bundle["HunyuanImage3Bundle"]
        Pipeline["HunyuanImage3Pipeline"]
        Stage["DiffusionStage / ARStage"]
    end

    ModelWeights --> Bundle
    InferenceLogic --> Pipeline
    FunctionalBlock --> Stage

    Bundle -- "materialize()" --> FSDP["FSDPBackend"]
    Pipeline -- "contains" --> Stage
    Stage -- "runs" --> SDE["FlowSDEStrategy"]
```
**Sources**: [unirl/models/hunyuan_image3/bundle.py](), [unirl/models/hunyuan_image3/pipeline.py](), [unirl/train/backend/fsdp.py:90-137](), [examples/unified_model/hi3_vllmomni.yaml:46-72]().

---

## Metrics & Observability

### 13. PhaseTimer
A utility that tracks wall-clock time for each phase of the RL loop (e.g., `generate`, `reward`, `train`) to provide performance attribution in W&B.
*   **Code Pointer**: `PhaseTimer` in [unirl/utils/wandb_logger.py:43-80](); `install_phase_timing` in [unirl/utils/wandb_logger.py:95-144]().

### 14. MediaPreview
A container for images and videos generated during rollout, used for visual logging in W&B.
*   **Code Pointer**: `MediaPreview` in [unirl/types/media_preview.py:25-85]().

---

**Sources**:
*   [unirl/trainer/base.py]()
*   [unirl/trainer/unified_model.py]()
*   [unirl/trainer/pe.py]()
*   [unirl/train/backend/fsdp.py]()
*   [unirl/train/fsdp_utils.py]()
*   [unirl/types/rollout_req.py]()
*   [unirl/types/rollout_resp.py]()
*   [unirl/utils/wandb_logger.py]()
*   [unirl/types/media_preview.py]()