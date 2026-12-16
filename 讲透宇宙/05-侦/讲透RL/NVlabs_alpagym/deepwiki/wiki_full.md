# Page: AlpaGym Overview

# AlpaGym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/ONBOARDING.md](docs/ONBOARDING.md)

</details>



AlpaGym is a reinforcement learning (RL) framework designed for developing and training end-to-end autonomous driving policies in a closed-loop environment. Unlike traditional imitation learning that relies on static datasets, AlpaGym enables policies to learn from the consequences of their own actions by interacting with a high-fidelity simulator [README.md:3-6]().

The system acts as a "harness" that bridges three major components:
1.  **[AlpaSim](https://github.com/NVlabs/alpasim)**: The environment/simulator providing physics, rendering, and traffic simulation [README.md:8-9]().
2.  **[Cosmos-RL](https://github.com/nvidia-cosmos/cosmos-rl)**: The orchestration engine for distributed rollout generation and training [README.md:10-11]().
3.  **Driving Policies**: Modular policy bundles (e.g., Alpamayo 1.5) that process sensor data and output driving trajectories [README.md:15-18]().

### High-Level Architecture

AlpaGym is structured into a two-plane architecture to separate experiment management from heavy-duty GPU computation [README.md:64-70]().

*   **Host Control Plane (`alpagym_host`)**: Manages the experiment lifecycle, configuration, and infrastructure setup (e.g., Slurm, AlpaSim Wizard) [README.md:77-79]().
*   **Runtime Data Plane (`alpagym_runtime`)**: Executes the RL loop on GPUs, handling gRPC communication with the simulator, batched inference, and reward calculation [README.md:80-84]().

#### System Context Diagram
The following diagram illustrates how the logical system components map to specific code entities and packages.

```mermaid
graph TD
    subgraph "Host Control Plane"
        CLI["alpagym_host.cli"]
        Wizard["AlpaSim Wizard"]
        Registry["FileTopologyRegistry"]
    end

    subgraph "Runtime Data Plane (GPU)"
        Adapter["Cosmos-RL Adapter (AlpagymRollout)"]
        Runner["StreamingRolloutWorker"]
        Policy["AlpamayoPolicy"]
        Engine["InferenceEngine"]
        Rewards["compute_reward"]
    end

    subgraph "External Systems"
        AlpaSim["AlpaSim gRPC Server"]
        Cosmos["Cosmos-RL Trainer"]
    end

    CLI --> Wizard
    CLI --> Registry
    Wizard -.->|"Endpoint Info"| Registry
    Registry -.->|"Read Topology"| Adapter
    Adapter --> Runner
    Runner --> Policy
    Policy --> Engine
    Runner --> AlpaSim
    Runner --> Rewards
    Rewards --> Cosmos
    Cosmos --> Adapter
```
Sources: [README.md:64-114](), [packages/runtime/src/alpagym_runtime/cosmos/adapter.py](), [packages/host/src/alpagym_host/cli.py]()

### Key Integration Points

AlpaGym's primary value is the "wiring" between disparate systems:

| System | Integration Mechanism | Key Code Entities |
| :--- | :--- | :--- |
| **AlpaSim** | gRPC (EgodriverService) | `EgodriverService`, `TickBuffer` [README.md:104-107]() |
| **Cosmos-RL** | Class Inheritance/Adapters | `AlpagymRollout`, `AlpaQwenPacker` [README.md:80-84]() |
| **Transport** | Disk or NCCL | `DiskEpisodeWriter`, `NcclEpisodeWriter` [README.md:83-84]() |
| **Policy** | Plugin System | `PluginRegistry`, `PolicyBundle` [README.md:88-89]() |

#### Data Flow: Tick-to-Training
This diagram maps the natural language "RL Step" to the specific code-level flow across package boundaries.

```mermaid
sequenceDiagram
    participant S as AlpaSim (External)
    participant R as alpagym_runtime.alpasim
    participant P as alpagym_runtime.policies
    participant I as alpagym_runtime.inference
    participant T as alpagym_runtime.transport

    S->>R: Send Observations (gRPC)
    Note over R: proto_conversion.py
    R->>P: Policy.step(Observation)
    P->>I: InferenceEngine.enqueue(ModelInput)
    I-->>P: Return Trajectory (PolicyOutput)
    P->>R: Return Action
    R->>S: Apply Action (gRPC)
    Note over R: Episode Completion
    R->>T: EpisodeWriter.write(EpisodeOutput)
```
Sources: [README.md:90-114](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py](), [packages/runtime/src/alpagym_runtime/inference/engine.py]()

### Child Pages Navigation

For detailed technical documentation, please refer to the following sub-pages:

*   **[Getting Started & Onboarding](#1.1)**: Step-by-step guide for environment setup, dependency installation with `uv`, model checkpoint conversion, and launching your first local run [docs/ONBOARDING.md:1-20]().
*   **[Design Philosophy & Contribution Guidelines](#1.2)**: Core coding principles including "Locality of Behavior," "YAGNI," and the "Single Source of Truth" for configuration [AGENTS.md:3-40]().

### Workspace Package Map

*   **`packages/host`**: CLI and configuration [README.md:77-79]().
*   **`packages/runtime`**: The RL harness and simulation drivers [README.md:80-84]().
*   **`packages/policies`**: Specific model implementations (e.g., Alpamayo R1) [README.md:85-86]().
*   **`packages/alpasim_configs`**: Pre-defined GPU topology layouts [README.md:87]().
*   **`packages/plugins`**: Discovery logic for external policy bundles [README.md:88-89]().

Sources: [README.md:72-89](), [AGENTS.md:1-40](), [docs/ONBOARDING.md:1-114]()

---

# Page: Getting Started & Onboarding

# Getting Started & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ONBOARDING.md](docs/ONBOARDING.md)
- [install/Dockerfile](install/Dockerfile)
- [install/build_image.sh](install/build_image.sh)
- [install/check_env.sh](install/check_env.sh)
- [install/check_nccl_p2p.py](install/check_nccl_p2p.py)
- [packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py](packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py)
- [packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py](packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py)

</details>



This page provides a step-by-step guide for new contributors to set up their local environment, prepare model checkpoints, and launch their first AlpaGym run. AlpaGym is a reinforcement learning harness that integrates with AlpaSim for simulation and Cosmos-RL for training.

## Environment Setup

The AlpaGym environment requires specific host-side tools and system headers to facilitate communication between the simulator, the policy engine, and the RL controller.

### Prerequisites

The following system dependencies must be installed on the host machine:
*   **uv**: Python package and environment management `[docs/ONBOARDING.md:44-45]()`.
*   **Docker & Docker Compose**: Required by the AlpaSim Wizard to manage simulator containers `[docs/ONBOARDING.md:47-48]()`.
*   **CUDA, cuDNN, and NCCL Headers**: Necessary for the runtime to compile and link against GPU acceleration libraries `[docs/ONBOARDING.md:50-59]()`.
*   **Redis Server**: Used as a control plane by Cosmos-RL `[docs/ONBOARDING.md:61-63]()`.
*   **Git LFS**: Required for pulling large assets in AlpaSim checkouts `[docs/ONBOARDING.md:65-68]()`.

### Pre-flight Check and Sync

Before installing Python packages, run the pre-flight script to validate the host environment:

```bash
install/check_env.sh
```
This script validates `uv` versions (>= 0.10.0), `git-lfs` initialization, `redis-server` availability, and the presence of `cudnn.h` and `nccl.h` `[install/check_env.sh:36-105]()`.

Once the host is validated, sync the workspace:
```bash
uv sync --all-packages
```

**Sources:** `[docs/ONBOARDING.md:39-90]()`, `[install/check_env.sh:1-146]()`

---

## Model Checkpoint Conversion

AlpaGym uses a specific "ExpertModel" format for training in Cosmos-RL. Standard Alpamayo release checkpoints must be converted before they can be used in the RL harness.

### Release to AlpaGym (Training Format)
The script `convert_release_to_alpagym_checkpoint.py` performs the following:
1.  **Config Remapping**: Updates `_target_` paths from inference modules to RL-compatible submodules `[packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py:40-53]()`.
2.  **Architecture Update**: Changes `model_type` to `alpamayo_reasoning_vla_expert` and `architectures` to `ExpertModel` `[packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py:73-74]()`.
3.  **Tokenizer Generation**: Generates an expanded tokenizer (vocab size ~155k) including trajectory and special tokens `[packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py:89-101]()`.

### AlpaGym to Inference (Evaluation Format)
The inverse script `convert_alpagym_checkpoint_to_inference.py` converts a Cosmos-RL safetensors export back into a format the AlpaSim driver can load for closed-loop evaluation. This involves nesting flattened VLM tensors back under the `vlm.` prefix `[packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py:88-100]()`.

### Model Data Flow Diagram

The following diagram associates the conversion scripts with the state of the model checkpoints.

**Checkpoint Lifecycle**
```mermaid
graph TD
    subgraph "Hugging Face / Release Space"
        A["Released Alpamayo-1.5-10B"]
    end

    subgraph "AlpaGym Code Space"
        B["convert_release_to_alpagym_checkpoint.py"]
        C["convert_alpagym_checkpoint_to_inference.py"]
    end

    subgraph "Runtime / Training Space"
        D["AlpaGym RL Checkpoint (ExpertModel)"]
        E["Cosmos-RL Safetensors Export"]
        F["Inference Checkpoint (Alpamayo1_5)"]
    end

    A -->|"--input"| B
    B -->|"--output"| D
    D -->|"Training Loop"| E
    E -->|"--input"| C
    C -->|"--output"| F
    F -->|"AlpaSim Evaluation"| G["Closed-loop Driver"]
```

**Sources:** `[packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py:1-181]()`, `[packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py:1-169]()`

---

## Launching a Local Run

### GPU Peer-to-Peer (P2P) Troubleshooting
AlpaGym replicas often live on separate GPUs and exchange weights via NCCL P2P. On some hardware, P2P may stall. 

**Diagnostic:**
```bash
uv run --no-sync torchrun --nproc-per-node=2 install/check_nccl_p2p.py
```
This script sends a ~256 MB tensor between ranks to verify the data path `[install/check_nccl_p2p.py:62-72]()`. If it hangs, users must set `NCCL_P2P_DISABLE=1` to force weight sync through host memory `[install/check_nccl_p2p.py:15-21]()`.

### Execution Command
To launch a local smoke test on 2 GPUs:
```bash
uv run --no-sync --all-packages python -m alpagym_host.cli \
  experiment=alpamayo_1_5_local_2gpu_smoke \
  policy.model.path="$(pwd)/tmp/checkpoints/alpamayo-1.5-10B_alpagym_ckpt" \
  reward=progress_safety
```
`[docs/ONBOARDING.md:180-184]()`

### Host and Runtime Interaction Diagram

This diagram maps the CLI entry point to the underlying system entities.

**Launch and Initialization Flow**
```mermaid
graph LR
    subgraph "alpagym_host"
        CLI["alpagym_host.cli"]
        Hydra["Hydra Config System"]
        Wizard["AlpaSim Wizard"]
    end

    subgraph "alpagym_runtime"
        Cosmos["Cosmos-RL Adapter"]
        Policy["AlpamayoPolicy"]
        NCCL["NCCL Transport"]
    end

    CLI --> Hydra
    CLI --> Wizard
    CLI --> Cosmos
    Cosmos --> Policy
    Policy -->|Weight Sync| NCCL
```

**Sources:** `[docs/ONBOARDING.md:148-186]()`, `[install/check_nccl_p2p.py:1-84]()`

---

## Common Troubleshooting

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| **NCCL P2P Hang** | PCIe ACS/IOMMU settings blocking direct GPU-to-GPU transfer. | Run with `NCCL_P2P_DISABLE=1` `[docs/ONBOARDING.md:161-172]()`. |
| **Zombie Processes** | Crashed runs leaving Docker containers or simulator processes active. | Use `docker compose down` in the checkout or `killall` on simulator binaries `[docs/ONBOARDING.md:20-21]()`. |
| **Missing Headers** | `cudnn.h` or `nccl.h` not in standard include paths. | Install `libcudnn9-dev-cuda-12` and `libnccl-dev` `[docs/ONBOARDING.md:50-59]()`. |
| **Hugging Face 403** | Lack of access to the NuRec dataset. | Request access on the `nvidia/PhysicalAI-Autonomous-Vehicles-NuRec` HF page `[docs/ONBOARDING.md:94-104]()`. |

**Sources:** `[docs/ONBOARDING.md:1-210]()`, `[install/check_env.sh:83-105]()`

---

# Page: Design Philosophy & Contribution Guidelines

# Design Philosophy & Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.license-header.txt](.license-header.txt)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This page outlines the foundational principles and operational standards for the AlpaGym codebase. AlpaGym is designed as a lightweight, researcher-focused RL harness for autonomous driving, prioritizing readability and directness over complex abstractions. These guidelines ensure that the codebase remains maintainable for both human developers and AI-assisted workflows.

## Design Philosophy

The core objective of AlpaGym is to provide a codebase that is easy to read, understand, and modify by researchers who may need to adapt the system for unique experiments [AGENTS.md:8-12]().

### Guiding Principles

| Principle | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Locality of Behavior** | Code behavior should be obvious by looking at the call site. | Avoid indirections, one-line wrappers, and gratuitous delegation [AGENTS.md:25-31](). |
| **YAGNI** | "You Ain't Gonna Need It." | Do not introduce abstractions until they reduce net complexity or solve a present problem [AGENTS.md:16-21](). |
| **Single Source of Truth** | Centralized configuration. | Use Hydra/YAML for all config; avoid env-variable overrides or `constants.py` shadows [AGENTS.md:32-34](). |
| **Fail Fast** | Errors should be immediate and explicit. | Never silently fall back. Rely on default exceptions like `KeyError` rather than custom wrappers [AGENTS.md:64-82](). |
| **One Way of Doing Things** | Opinionated API design. | Aggressively remove legacy paths and avoid "also accepts X" overloads [AGENTS.md:22-24, 179-183](). |

### Minimal Abstraction Layers
New classes or wrappers are only permitted when they remove duplication across three or more call sites [AGENTS.md:86-87](). If logic is used by only one caller, it must be inlined [AGENTS.md:87-88]().

### Use of Constants
Literals should be inlined by default [AGENTS.md:103-108](). Named constants are reserved for values that must be synchronized across multiple decoupled components, such as environment variable names or schema keys shared by producers and consumers [AGENTS.md:109-114]().

**Natural Language Space to Code Entity Space: Design Principles**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Avoid Hidden State"]
        B["No Over-Engineering"]
        C["Immediate Feedback"]
    end

    subgraph "Code Entity Space (AGENTS.md)"
        A1["Single Source of Truth"]
        B1["YAGNI / Minimal Abstractions"]
        C1["Fail Fast"]
    end

    subgraph "Implementation Rules"
        A1 -->|"Rule"| R1["Hydra YAML Config Only"]
        B1 -->|"Rule"| R2["Inline Literals by Default"]
        C1 -->|"Rule"| R3["Raise KeyError / ValueError"]
    end

    A --- A1
    B --- B1
    C --- C1
```
**Sources:** [AGENTS.md:16-34](), [AGENTS.md:64-82](), [AGENTS.md:101-114]()

---

## Coding Standards

AlpaGym follows the **Google Python Style Guide** as a baseline, with specific local enforcements [AGENTS.md:39]().

### Type Hints and Signatures
*   **Explicit Local Call Signatures:** Do not use dataclasses to bundle arguments for local helpers (e.g., avoid `FooArgs`). Use explicit keyword parameters so the signature is self-documenting [AGENTS.md:45-50]().
*   **Type Annotations:** Annotate local variables when the return value comes from untyped or boundary-crossing calls (e.g., factory methods) where the type is critical for readability [AGENTS.md:51-58]().

### Documentation
*   **Docstrings:** All methods must have docstrings. Public methods require detailed descriptions of behavior, arguments, and return values [AGENTS.md:35-38]().
*   **Style:** Prefer simple, clear explanations over jargon-rich descriptions [AGENTS.md:44]().

**Sources:** [AGENTS.md:35-58]()

---

## Contribution Workflow

The contribution process is designed to maintain high human oversight while experimenting with AI-assisted reviews [CONTRIBUTING.md:37-43]().

### Merge Request (MR) Requirements
1.  **Self-Review:** The author must review every changed line (excluding generated files) before requesting human review [CONTRIBUTING.md:47-48]().
2.  **Human Reviews:** Every MR requires two human reviews:
    *   One **Code Owner** review [CONTRIBUTING.md:49-51]().
    *   One **Non-Code Owner** review to spread codebase familiarity [CONTRIBUTING.md:49-54]().
3.  **AI Integration:** Automated AI reviews are integrated, but reviewers must cross-check AI judgment against human oversight [CONTRIBUTING.md:46, 58-60]().

### Developer Certificate of Origin (DCO)
All commits must be signed off to certify original work or rights to the contribution [CONTRIBUTING.md:68-73]().
*   **Command:** `git commit -s -m "Message"` [CONTRIBUTING.md:78-80]()
*   **Result:** Appends `Signed-off-by: Name <email>` to the commit message [CONTRIBUTING.md:82-86]().

### Licensing
All files must include the standard SPDX license header for Apache-2.0 [LICENSE:3-6]().
```text
SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
SPDX-License-Identifier: Apache-2.0
```
**Sources:** [.license-header.txt:1-2](), [CONTRIBUTING.md:44-60](), [CONTRIBUTING.md:68-86]()

---

## Technical Flow: Contribution to Codebase

The following diagram illustrates how the principles and guidelines intersect during the lifecycle of a code change.

**Natural Language Space to Code Entity Space: Contribution Workflow**

```mermaid
graph TD
    subgraph "Developer Intent"
        Start["Write Feature"]
        Check["Verify Quality"]
    end

    subgraph "Contribution Entities (CONTRIBUTING.md)"
        S1["git commit --signoff"]
        S2["MR Creation"]
        S3["Code Owner Review"]
        S4["AI Review Integration"]
    end

    subgraph "Validation Rules (AGENTS.md)"
        V1["Google Python Style"]
        V2["Docstring Check"]
        V3["Type Hint Check"]
    end

    Start --> S1
    S1 --> S2
    S2 --> S4
    S4 --> S3
    S3 --> V1
    S3 --> V2
    S3 --> V3
    V1 --> Finish["Merge to Main"]
```
**Sources:** [CONTRIBUTING.md:37-60](), [CONTRIBUTING.md:68-86](), [AGENTS.md:35-58]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ONBOARDING.md](docs/ONBOARDING.md)
- [packages/alpasim_configs/pyproject.toml](packages/alpasim_configs/pyproject.toml)
- [packages/host/pyproject.toml](packages/host/pyproject.toml)
- [packages/plugins/pyproject.toml](packages/plugins/pyproject.toml)
- [packages/policies/alpamayo_r1/pyproject.toml](packages/policies/alpamayo_r1/pyproject.toml)

</details>



AlpaGym is structured as a decoupled system consisting of a **Host Control Plane** and a **Runtime Data Plane**. This separation allows the system to manage complex environment dependencies (like AlpaSim and Slurm) on a lightweight host while executing high-performance RL rollouts and training on GPU-accelerated infrastructure.

### Two-Plane Architecture

The system distinguishes between the orchestration of the experiment and the execution of the simulation/training loop:

1.  **Host Control Plane (`alpagym_host`)**: Responsible for configuration management, environment setup, and job dispatch. It handles the "before" and "after" of a run.
2.  **Runtime Data Plane (`alpagym_runtime`)**: The performance-critical harness that runs inside GPU containers. It manages the high-frequency gRPC interaction with AlpaSim, policy inference, and the Cosmos-RL training integration.

### High-Level Component Interaction

The following diagram illustrates the relationship between the host, the runtime, and the external systems (AlpaSim and Cosmos-RL).

**System Plane Interaction**
```mermaid
graph TD
    subgraph "Host Control Plane (CPU/Login Node)"
        [alpagym_host.cli] --> [HydraConfig]
        [alpagym_host.cli] --> [AlpaSimWizard]
        [alpagym_host.cli] --> [CosmosDispatch]
    end

    subgraph "Runtime Data Plane (GPU Cluster)"
        [CosmosDispatch] -- "torchrun / Slurm" --> [AlpagymRollout]
        [AlpagymRollout] --> [StreamingRolloutWorker]
        [StreamingRolloutWorker] --> [AlpamayoPolicy]
        [StreamingRolloutWorker] --> [InferenceEngine]
    end

    subgraph "External Systems"
        [AlpaSimWizard] -- "Docker/Slurm" --> [AlpaSim_Service]
        [AlpagymRollout] -- "gRPC" --> [AlpaSim_Service]
        [AlpagymRollout] -- "NCCL/Disk" --> [Cosmos_Trainer]
    end

    [HydraConfig] -. "Serialized Config" .-> [AlpagymRollout]
```
**Sources:** [README.md:64-70](), [README.md:90-114]()

---

### Workspace Package Layout

AlpaGym uses a modular workspace design where each package has a specific responsibility. This isolation simplifies dependency management, especially for Slurm environments where login nodes should not load heavy ML libraries.

| Package | Role | Key Entities |
| :--- | :--- | :--- |
| `packages/host` | Orchestration & CLI | `alpagym_host.cli`, `AlpaSimWizard`, `FileTopologyRegistry` |
| `packages/runtime` | Execution Harness | `AlpagymRollout`, `StreamingRolloutWorker`, `InferenceEngine` |
| `packages/policies` | Policy Bundles | `AlpamayoR1InferenceModel`, `PluginRegistry` |
| `packages/alpasim_configs` | Simulation Topologies | `1gpu.yaml`, `8gpu.yaml` |
| `packages/plugins` | Discovery | `alpagym_plugins.info` |

**Sources:** [README.md:72-89](), [packages/host/pyproject.toml:1-15](), [packages/plugins/pyproject.toml:1-13]()

---

### Host Control Plane (`alpagym_host`)

The Host Control Plane is the entry point for all experiments. It uses **Hydra** for hierarchical configuration and manages the lifecycle of a run.

*   **Configuration**: Aggregates experiment, policy, reward, and deployment settings [README.md:50-62]().
*   **AlpaSim Management**: Resolves the simulator checkout and uses the "Wizard" to launch the simulator services (Renderer, Physics, etc.) [README.md:95-100]().
*   **Job Dispatch**: For local runs, it starts processes directly; for cluster runs, it generates and submits Slurm scripts.

For details, see [Host Control Plane (alpagym_host)](#2.1).

**Sources:** [README.md:77-79](), [packages/host/pyproject.toml:22-25]()

---

### Runtime Data Plane (`alpagym_runtime`)

The Runtime Data Plane is the "worker" layer. It is instantiated by Cosmos-RL and performs the actual simulation ticks and weight updates.

*   **Egodriver Service**: A gRPC server that translates AlpaSim observations into policy inputs and returns trajectories [README.md:104-107]().
*   **Rollout Worker**: Manages the episode lifecycle, including retries and reward computation [README.md:108-110]().
*   **Inference Engine**: Handles batched model execution, allowing multiple simulation environments to share GPU resources efficiently.
*   **Cosmos-RL Adapter**: Bridges the AlpaGym runtime into the Cosmos-RL training framework, handling the `RolloutBase` interface.

For details, see [Runtime Data Plane (alpagym_runtime)](#2.2).

**Sources:** [README.md:80-84](), [README.md:102-110]()

---

### Data Flow: From Observation to Action

This diagram bridges the natural language concept of a "simulation tick" to the code entities responsible for processing it.

**Per-Tick Data Flow**
```mermaid
sequenceDiagram
    participant AS as "AlpaSim (External)"
    participant GR as "EgodriverService (gRPC)"
    participant PL as "AlpamayoPolicy"
    participant IE as "InferenceEngine"
    participant RW as "RewardSystem"

    AS->>GR: "Tick (Camera/Ego/Route)"
    GR->>PL: "step(PolicyInput)"
    PL->>IE: "submit(ModelInput)"
    Note over IE: "Batching & GPU Exec"
    IE-->>PL: "ModelOutput"
    PL-->>GR: "Trajectory (PolicyOutput)"
    GR-->>AS: "Drive Action"
    
    rect gray
    Note over RW: "End of Episode"
    RW->>RW: "compute_reward(EpisodeOutput)"
    end
```
**Sources:** [README.md:104-110](), [docs/ONBOARDING.md:102-110]()

---

### Subsystem Directory

| Layer | Description | Link |
| :--- | :--- | :--- |
| **Host** | CLI, Hydra, and Slurm Dispatch | [Host Control Plane (alpagym_host)](#2.1) |
| **Simulator** | gRPC Boundary and AlpaSim Ticks | [AlpaSim gRPC Boundary (Simulator Layer)](#2.2.1) |
| **Policy** | Inference Engine and Model Adapters | [Policy & Inference Engine Layer](#2.2.2) |
| **Runner** | Episode Streaming and Batching | [Episode Runner & Streaming Worker](#2.2.3) |
| **Adapter** | Cosmos-RL Integration | [Cosmos-RL Adapter Layer](#2.2.4) |
| **Reward** | Scoring and Metrics | [Reward System](#2.2.5) |
| **Transport** | NCCL and Disk Data Movement | [Transport Layer](#3) |

---

# Page: Host Control Plane (alpagym_host)

# Host Control Plane (alpagym_host)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/src/alpagym_host/alpasim_dependency.py](packages/host/src/alpagym_host/alpasim_dependency.py)
- [packages/host/src/alpagym_host/alpasim_wizard.py](packages/host/src/alpagym_host/alpasim_wizard.py)
- [packages/host/src/alpagym_host/cli.py](packages/host/src/alpagym_host/cli.py)
- [packages/host/src/alpagym_host/config.py](packages/host/src/alpagym_host/config.py)
- [packages/host/src/alpagym_host/config_validation.py](packages/host/src/alpagym_host/config_validation.py)
- [packages/host/src/alpagym_host/endpoint_registry.py](packages/host/src/alpagym_host/endpoint_registry.py)
- [packages/host/src/alpagym_host/huggingface_validation.py](packages/host/src/alpagym_host/huggingface_validation.py)
- [packages/host/src/alpagym_host/log_organizer.py](packages/host/src/alpagym_host/log_organizer.py)
- [packages/host/src/alpagym_host/run_artifacts.py](packages/host/src/alpagym_host/run_artifacts.py)
- [packages/host/src/alpagym_host/run_lifecycle.py](packages/host/src/alpagym_host/run_lifecycle.py)
- [packages/host/src/alpagym_host/run_topology.py](packages/host/src/alpagym_host/run_topology.py)
- [packages/host/src/alpagym_host/slurm.py](packages/host/src/alpagym_host/slurm.py)
- [packages/host/src/alpagym_host/transport_env.py](packages/host/src/alpagym_host/transport_env.py)

</details>



The **Host Control Plane** (`alpagym_host`) is the orchestration layer of AlpaGym. It manages the lifecycle of an experiment, from configuration parsing and artifact generation to the deployment of complex topologies across local or Slurm-based environments. It acts as the "bridge" that wires together the AlpaSim simulator, the Cosmos-RL training framework, and the AlpaGym runtime components.

## Core Responsibilities

The host package is responsible for:
*   **Configuration Management:** Resolving Hydra-based configs into a concrete, immutable `RunConfig`.
*   **Dependency Resolution:** Fetching and building specific versions of AlpaSim (via `git` and `uv`).
*   **Process Orchestration:** Launching the AlpaSim Wizard and dispatching Cosmos-RL workers.
*   **Topology Mapping:** Calculating GPU and node assignments for disaggregated or colocated runs.
*   **Rendezvous Handoff:** Writing the `FileTopologyRegistry` that allows runtime processes to discover each other.

### System Flow: From CLI to Runtime
The following diagram illustrates how a user command traverses the host entities to reach the execution phase.

**Host Execution Flow**
```mermaid
graph TD
    User["User CLI"] --> CLI["alpagym_host.cli:main"]
    CLI --> Config["alpagym_host.run_artifacts:build_run_config"]
    Config --> Artifacts["alpagym_host.run_artifacts:write_run_artifacts"]
    Artifacts --> Lifecycle["alpagym_host.run_lifecycle:execute_run"]
    
    subgraph "Orchestration"
        Lifecycle --> Dependency["alpagym_host.alpasim_dependency:resolve_alpasim_checkout"]
        Lifecycle --> Topology["alpagym_host.run_topology:build_slurm_topology"]
        Lifecycle --> Wizard["alpagym_host.alpasim_wizard:start_wizard"]
    end
    
    Wizard --> Registry["alpagym_host.endpoint_registry:FileTopologyRegistry"]
    Lifecycle --> Cosmos["alpagym_host.slurm:build_cosmos_srun_command"]
    Cosmos --> Runtime["alpagym_runtime (Data Plane)"]
```
**Sources:** [packages/host/src/alpagym_host/cli.py:44-79](), [packages/host/src/alpagym_host/run_lifecycle.py:84-200](), [packages/host/src/alpagym_host/run_artifacts.py:42-74]()

---

## Configuration System

AlpaGym uses [Hydra](https://hydra.cc/) to manage its hierarchical configuration. The entry point `alpagym_host.cli:main` loads a `DictConfig`, which is then validated and converted into a type-safe `RunConfig` dataclass.

*   **Schema Registration:** The system uses `ConfigStore` to register structured schemas, ensuring that configuration errors are caught at startup [packages/host/src/alpagym_host/config.py:11-14]().
*   **Validation:** Extensive validation is performed in `alpagym_host.config_validation`, checking everything from GPU capacity to HuggingFace dataset access [packages/host/src/alpagym_host/config_validation.py:27-86]().
*   **Artifacts:** Every run generates a `resolved_config.yaml` in the run directory, serving as a single source of truth for reproducibility [packages/host/src/alpagym_host/run_artifacts.py:70-73]().

For details on specific configuration groups, see [Host Configuration Reference](#2.1.1).

**Sources:** [packages/host/src/alpagym_host/config.py:15-225](), [packages/host/src/alpagym_host/config_validation.py:1-150]()

---

## AlpaSim Lifecycle Management

A critical role of the host is managing the AlpaSim simulator dependency. AlpaGym does not assume AlpaSim is pre-installed; instead, it resolves a specific "checkout" based on the configuration.

### Checkout Resolution (`alpasim_dependency.py`)
The function `resolve_alpasim_checkout` handles two modes:
1.  **Local Path:** Uses an existing AlpaSim directory on disk [packages/host/src/alpagym_host/alpasim_dependency.py:25-32]().
2.  **Remote Ref:** Clones a specific `repo_url` and `repo_ref`, building a content-addressed cache using `uv` to ensure multiple concurrent runs can share the same build without corruption [packages/host/src/alpagym_host/alpasim_dependency.py:34-77]().

### Wizard Launch (`alpasim_wizard.py`)
The "Wizard" is the AlpaSim entry point that manages simulator services (physics, renderer, etc.). The host launches this as a subprocess (or via `srun` on Slurm) and waits for it to write a `generated-runtime-server.yaml` file [packages/host/src/alpagym_host/alpasim_wizard.py:72-108](), [packages/host/src/alpagym_host/alpasim_wizard.py:132-180]().

**Sources:** [packages/host/src/alpagym_host/alpasim_dependency.py:17-77](), [packages/host/src/alpagym_host/alpasim_wizard.py:19-180]()

---

## Topology and Execution Backends

AlpaGym supports multiple execution backends, primarily `local_process` and `slurm`. The `RunTopologyPlan` determines how GPUs are partitioned between AlpaSim and Cosmos-RL.

### Topology Mapping
The `alpagym_host.run_topology` module expands high-level requests into per-host plans:
*   **All-In-One:** Colocates simulator and training on the same node, splitting GPUs between them [packages/host/src/alpagym_host/run_topology.py:133-157]().
*   **Separate Nodes:** Allocates disjoint sets of nodes for AlpaSim and Cosmos-RL, often used for large-scale disaggregated training [packages/host/src/alpagym_host/run_topology.py:160-200]().

### Slurm Submission
When `command=submit` is used, the host generates an `.sbatch` script and submits it to the Slurm scheduler [packages/host/src/alpagym_host/cli.py:62-72](). It handles container image preparation (using Enroot/Pyxis) and complex `srun` dispatching for multi-node tasks [packages/host/src/alpagym_host/slurm.py:80-126]().

**Sources:** [packages/host/src/alpagym_host/run_topology.py:15-68](), [packages/host/src/alpagym_host/slurm.py:34-126]()

---

## The Handoff: FileTopologyRegistry

The final step of the host control plane is "publishing" the resolved topology so that the runtime data plane can begin work. This is handled by the `FileTopologyRegistry`.

**Discovery Entity Map**
```mermaid
graph LR
    subgraph "Host Control Plane"
        Wiz["alpasim_wizard"]
        Host["run_lifecycle"]
    end

    subgraph "Shared Filesystem (Run Dir)"
        Registry["FileTopologyRegistry"]
        RT_File["alpasim_runtimes/*.yaml"]
        NCCL_File["nccl_master.yaml"]
    end

    subgraph "Runtime Data Plane"
        Worker["StreamingRolloutWorker"]
        Policy["AlpamayoPolicy"]
    end

    Wiz -- "publish_alpasim_runtime" --> RT_File
    Host -- "publish_nccl_master" --> NCCL_File
    RT_File -- "list_alpasim_runtimes" --> Worker
    NCCL_File -- "read_nccl_master" --> Policy
```

The registry uses atomic file writes and mandatory file locking to ensure that workers distributed across a cluster can reliably discover gRPC endpoints and NCCL rendezvous masters without a centralized database [packages/host/src/alpagym_host/endpoint_registry.py:50-161]().

**Sources:** [packages/host/src/alpagym_host/endpoint_registry.py:13-161]()

---

# Page: Host Configuration Reference

# Host Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/src/alpagym_host/conf/default.yaml](packages/host/src/alpagym_host/conf/default.yaml)
- [packages/host/src/alpagym_host/conf/deploy/local.yaml](packages/host/src/alpagym_host/conf/deploy/local.yaml)
- [packages/host/src/alpagym_host/conf/deploy/slurm.yaml](packages/host/src/alpagym_host/conf/deploy/slurm.yaml)
- [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml](packages/host/src/alpagym_host/conf/policy/alpamayo.yaml)
- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml](packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml)
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml](packages/host/src/alpagym_host/conf/reward/metrics.yaml)
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml](packages/host/src/alpagym_host/conf/reward/progress_safety.yaml)
- [packages/host/src/alpagym_host/conf/run/public_2507_1epoch.yaml](packages/host/src/alpagym_host/conf/run/public_2507_1epoch.yaml)
- [packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml](packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml)
- [packages/host/src/alpagym_host/conf/topology/local_disaggregated_2gpu.yaml](packages/host/src/alpagym_host/conf/topology/local_disaggregated_2gpu.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml](packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_2_2.yaml](packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_2_2.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_distributed_shared_cosmos_2_3.yaml](packages/host/src/alpagym_host/conf/topology/slurm_distributed_shared_cosmos_2_3.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_full_node_1_3_4.yaml](packages/host/src/alpagym_host/conf/topology/slurm_full_node_1_3_4.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_partial_node_1_2_1.yaml](packages/host/src/alpagym_host/conf/topology/slurm_partial_node_1_2_1.yaml)
- [packages/host/src/alpagym_host/conf/transport/disk.yaml](packages/host/src/alpagym_host/conf/transport/disk.yaml)
- [packages/host/src/alpagym_host/conf/transport/nccl.yaml](packages/host/src/alpagym_host/conf/transport/nccl.yaml)
- [packages/host/src/hydra_plugins/alpagym_config_discovery/__init__.py](packages/host/src/hydra_plugins/alpagym_config_discovery/__init__.py)
- [packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py](packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py)

</details>



The AlpaGym host configuration system is built on **Hydra**, providing a hierarchical, composable schema for defining Reinforcement Learning (RL) experiments. It manages the lifecycle of a run by orchestrating simulator topologies, policy parameters, reward functions, and hardware deployment settings (Local vs. Slurm).

## Configuration Architecture

The configuration is structured into several primary groups that define the execution environment and RL logic. The discovery of these configurations is handled by the `AlpagymSearchPathPlugin` [packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py:7-21](), which ensures that the `alpagym_host.conf` package is available to Hydra.

### Configuration Groups Relationship
The following diagram illustrates how different configuration groups interact to form a complete `resolved_config` [packages/host/src/alpagym_host/conf/default.yaml:27-27]().

**Hydra Configuration Composition**
```mermaid
graph TD
    subgraph "Base Layer"
        Default["default.yaml"]
        Schema["config_schema.yaml"]
    end

    subgraph "Deployment & Topology"
        Deploy["deploy/ (local | slurm)"]
        Topo["topology/ (colocated | disaggregated)"]
    end

    subgraph "RL Logic"
        Policy["policy/ (alpamayo)"]
        Reward["reward/ (distance_to_gt | metrics)"]
        Transport["transport/ (disk | nccl)"]
    end

    subgraph "Experiment Overrides"
        Run["run/ (dataset | batch_size)"]
        Exp["experiment/ (one-off tweaks)"]
    end

    Default --> Schema
    Default --> Deploy
    Default --> Topo
    Default --> Policy
    Default --> Reward
    Default --> Transport
    Run -.-> Default
    Exp -.-> Run
```
**Sources:** [packages/host/src/alpagym_host/conf/default.yaml:1-12](), [packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py:7-21]()

---

## Core Configuration Groups

### 1. Default Schema (`default.yaml`)
The `default.yaml` file serves as the root schema. It defines global paths like `run_root` [packages/host/src/alpagym_host/conf/default.yaml:14-14]() and `cache_root_dir` [packages/host/src/alpagym_host/conf/default.yaml:19-19]().

Key parameters include:
*   **`expected_valid_steps`**: The number of policy steps the trainer's packer expects per rollout [packages/host/src/alpagym_host/conf/default.yaml:47-47]().
*   **`alpasim`**: Controls the AlpaSim checkout via `repo_url` and `repo_ref` [packages/host/src/alpagym_host/conf/default.yaml:66-67](), and defines Wizard arguments like `topology` and `control_timestep_us` [packages/host/src/alpagym_host/conf/default.yaml:71-75]().
*   **`perf`**: Configures instrumentation, including `sample_every_n` and resource monitoring intervals [packages/host/src/alpagym_host/conf/default.yaml:85-98]().

**Sources:** [packages/host/src/alpagym_host/conf/default.yaml:1-167]()

### 2. Deployment Presets (`deploy/`)
Deployment presets determine how the AlpaGym CLI behaves when launched.

| Preset | Command | Description |
| :--- | :--- | :--- |
| `local` | `run` | Executes the host CLI inline in the current shell [packages/host/src/alpagym_host/conf/deploy/local.yaml:4-4](). |
| `slurm` | `submit` | Submits a Slurm job using the configured `partition`, `account`, and `container_image` [packages/host/src/alpagym_host/conf/deploy/slurm.yaml:5-17](). |

**Sources:** [packages/host/src/alpagym_host/conf/deploy/local.yaml:1-13](), [packages/host/src/alpagym_host/conf/deploy/slurm.yaml:1-34]()

### 3. Topology Presets (`topology/`)
Topologies define the physical mapping of processes to GPUs and nodes.

*   **`local_colocated_1gpu`**: Sets `backend: local_process` and runs AlpaSim and Cosmos on a single GPU [packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml:8-17]().
*   **`slurm_distributed_1_1_1`**: A 3-node Slurm configuration (1 Policy node, 1 Rollout node, 1 AlpaSim node) [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:10-18](). It overrides the transport to `nccl` for cross-node data flow [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:7-7]().

**Sources:** [packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml:1-21](), [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:1-34]()

---

## Policy and Reward Configuration

### Policy Config (`policy/alpamayo.yaml`)
Defines the `InferenceModel` and `Policy` behavior. It specifies the `kind: alpamayo` [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:2-2](), input resolutions [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:12-12](), and sampling parameters like `top_p` and `temperature` [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:22-24]().

### Reward Config (`reward/`)
Rewards are defined as a list of `terms`.
*   **`distance_to_gt`**: Penalizes deviation from ground truth trajectory [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:4-5]().
*   **`metrics`**: Assigns weights to simulator metrics like `progress` or `collision_any` [packages/host/src/alpagym_host/conf/reward/metrics.yaml:4-9]().

**Sources:** [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:1-35](), [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:1-6](), [packages/host/src/alpagym_host/conf/reward/metrics.yaml:1-10]()

---

## Data Flow: Config to Execution

The configuration determines the `Transport` mechanism used to move episodes from Rollout Workers to Trainers.

**Transport Selection Logic**
```mermaid
graph LR
    subgraph "Host Config Decision"
        A["Topology Choice"] --> B{Cross-Node?}
        B -- "No (Local/Colocated)" --> C["transport: disk"]
        B -- "Yes (Distributed)" --> D["transport: nccl"]
    end

    subgraph "Code Entity Space"
        C --> E["DiskEpisodeWriter"]
        D --> F["NcclEpisodeWriter"]
        E --> G["JSON Artifacts"]
        F --> H["NCCL Tensors"]
    end
```
**Sources:** [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:7-7](), [packages/host/src/alpagym_host/conf/default.yaml:6-6]()

### Execution Overrides (`run/`)
Specific experiments are defined in the `run/` directory. For example, `public_2507_1epoch.yaml` overrides the `test_suite_id` and configures Cosmos training hyperparameters like `train_batch_per_replica` and `mini_batch` sizes [packages/host/src/alpagym_host/conf/run/public_2507_1epoch.yaml:4-19]().

---

## Configuration Parameter Reference

| Group | Parameter | Description |
| :--- | :--- | :--- |
| `execution` | `backend` | Either `local_process` or `slurm` [packages/host/src/alpagym_host/conf/default.yaml:24-24](). |
| `cosmos` | `mode` | `colocated` (Policy+Rollout share GPU) or `disaggregated` [packages/host/src/alpagym_host/conf/default.yaml:101-101](). |
| `cosmos.train` | `optm_lr` | Learning rate for the AdamW optimizer [packages/host/src/alpagym_host/conf/default.yaml:111-111](). |
| `cosmos.rollout`| `prefetch_rollout`| Overlaps batch generation with simulation [packages/host/src/alpagym_host/conf/default.yaml:157-157](). |
| `alpasim` | `wizard_args` | Dictionary of arguments passed to the AlpaSim Wizard launcher [packages/host/src/alpagym_host/conf/default.yaml:70-83](). |

**Sources:** [packages/host/src/alpagym_host/conf/default.yaml:21-167]()

---

# Page: Runtime Data Plane (alpagym_runtime)

# Runtime Data Plane (alpagym_runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ONBOARDING.md](docs/ONBOARDING.md)

</details>



The Runtime Data Plane (`alpagym_runtime`) is the execution harness that runs inside the GPU container. While the Host Control Plane handles orchestration and environment preparation, the runtime owns the active rollout loop, model inference, and the integration with the training backend.

The runtime is structured as a series of per-tick layers that process data from the simulator into a driving policy, and cross-cutting layers that manage the lifecycle of an episode and its transport to the trainer.

### Per-Tick Rollout Layers

The rollout process follows a five-layer stack for every simulation tick:
1.  **Simulator Layer**: Manages the gRPC connection to AlpaSim, receiving raw sensor data and sending back ego-vehicle trajectories.
2.  **Policy Layer**: Translates simulator observations into model-specific inputs and selects the final trajectory from model outputs.
3.  **Inference Engine Layer**: Handles the batching of requests across multiple concurrent rollout workers to maximize GPU utilization.
4.  **Inference Model Layer**: The framework-specific wrapper (e.g., Alpamayo R1) that executes the forward pass.
5.  **Released Model**: The underlying neural network weights and architecture.

For details on the simulator boundary, see [AlpaSim gRPC Boundary (Simulator Layer)](#2.2.1).
For details on the policy and batching logic, see [Policy & Inference Engine Layer](#2.2.2).

### Cross-Cutting Layers

Four major subsystems cut across the per-tick layers to manage the end-to-end RL lifecycle:
*   **Episode Runner**: Orchestrates the rollout workers, managing a pool of episodes and handling retries/failures. See [Episode Runner & Streaming Worker](#2.2.3).
*   **Cosmos-RL Adapter**: Wires the AlpaGym runtime into the Cosmos-RL framework, providing the necessary `RolloutBase` implementation. See [Cosmos-RL Adapter Layer](#2.2.4).
*   **Reward System**: Evaluates completed episodes against configurable metrics (e.g., safety, progress). See [Reward System](#2.2.5).
*   **Transport Layer**: Handles the movement of completed episode data from rollout workers to the trainer (via Disk or NCCL). See [Transport Layer](#3).

### System Data Flow

The following diagram illustrates how the runtime components interact during a single rollout session.

**Runtime Component Interaction Map**
```mermaid
graph TD
    subgraph "Simulator Boundary"
        A["EgodriverService (gRPC)"] <--> B["TickBuffer"]
    end

    subgraph "Policy Execution"
        B <--> C["AlpamayoPolicy"]
        C <--> D["InferenceEngine (Batching)"]
    end

    subgraph "Model Execution"
        D <--> E["InferenceModel"]
    end

    subgraph "Orchestration & Output"
        F["StreamingRolloutWorker"] --> C
        C --> G["Reward System"]
        G --> H["Transport (NCCL/Disk)"]
    end

    I["AlpagymRollout (Cosmos-RL Adapter)"] --> F
```
**Sources:**
- [README.md:80-84]()
- [README.md:102-111]()

### Code Entity Mapping

The runtime package maps conceptual layers to specific Python modules and classes. The entry point for the runtime is typically managed by the `AlpagymRollout` adapter which initializes the `StreamingRolloutWorker`.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class AlpagymRollout {
        +run_rollout()
    }
    class StreamingRolloutWorker {
        +simulate_pool: PriorityQueue
        +run_episode()
    }
    class EgodriverService {
        +Drive(TickRequest) TickResponse
    }
    class AlpamayoPolicy {
        +step(Observation)
    }
    class InferenceEngine {
        +batch_thread
        +submit(ModelInput)
    }
    class RewardConfig {
        +terms: List[RewardTermConfig]
    }

    AlpagymRollout *-- StreamingRolloutWorker : manages
    StreamingRolloutWorker *-- EgodriverService : drives
    EgodriverService *-- AlpamayoPolicy : invokes
    AlpamayoPolicy *-- InferenceEngine : requests inference
    StreamingRolloutWorker *-- RewardConfig : scores with
```
**Sources:**
- [README.md:80-84]()
- [packages/runtime/src/alpagym_runtime/cosmos/adapter.py]() (Inferred from [README.md:80-84]())
- [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py]() (Inferred from [README.md:80-84]())

### Subsystem Summaries

#### AlpaSim gRPC Boundary (Simulator Layer)
This layer implements the `EgodriverService` defined in AlpaSim's proto files. It maintains a `TickBuffer` to synchronize the asynchronous gRPC calls from the simulator with the synchronous policy stepping. It is responsible for converting simulator `Observation` protos into internal Python types.
For details, see [AlpaSim gRPC Boundary (Simulator Layer)](#2.2.1).

#### Policy & Inference Engine Layer
The `AlpamayoPolicy` (or other implementations) manages the state of a single episode, including `ObservationBuffers`. It interacts with the `InferenceEngine`, which runs a background thread to collect `ModelInput` objects from multiple workers and execute them as a single batch on the GPU.
For details, see [Policy & Inference Engine Layer](#2.2.2).

#### Episode Runner & Streaming Worker
The `StreamingRolloutWorker` is the high-level manager for rollouts. It uses a priority-queue-based pool to manage multiple concurrent episodes, handles the prefetch pipeline to overlap data movement with computation, and manages the lifecycle of `SharedPayloadState`.
For details, see [Episode Runner & Streaming Worker](#2.2.3).

#### Cosmos-RL Adapter Layer
The `AlpagymRollout` class inherits from Cosmos-RL's `RolloutBase`. It serves as the bridge that allows Cosmos-RL to trigger AlpaGym rollouts. This layer also handles `torchrun` setup and ensures NCCL cleanup hooks are properly registered.
For details, see [Cosmos-RL Adapter Layer](#2.2.4).

#### Reward System
Once an episode completes, the Reward System processes the `EpisodeOutput`. It uses a `RewardConfig` consisting of multiple `RewardTermConfig` entries (e.g., `distance_to_gt`) to calculate a scalar reward and various metrics used for training and logging.
For details, see [Reward System](#2.2.5).

**Sources:**
- [README.md:66-70]()
- [README.md:80-84]()
- [docs/ONBOARDING.md:150-153]()

---

# Page: AlpaSim gRPC Boundary (Simulator Layer)

# AlpaSim gRPC Boundary (Simulator Layer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/endpoint_registry.py](packages/host/src/alpagym_host/endpoint_registry.py)

</details>



The AlpaSim gRPC Boundary is the interface between the AlpaGym runtime and the AlpaSim simulator. It implements the ego-vehicle control logic via a gRPC server, manages the bidirectional flow of simulation ticks and policy trajectories, and handles the lifecycle of simulation sessions.

## Overview

In AlpaGym, the simulator (AlpaSim) acts as a gRPC client that calls into the AlpaGym runtime, which acts as the gRPC server ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:22-24]()). This inversion allows AlpaSim to drive the clock, requesting a trajectory for the ego vehicle at every simulation tick.

### System Entity Map

The following diagram maps high-level system concepts to their specific implementation entities in the codebase.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation Session"]
        B["Ego Vehicle Control"]
        C["Tick Synchronization"]
        D["Data Transformation"]
    end

    subgraph "Code Entity Space"
        A --> E["SessionRecord"]
        A --> F["EgodriverService.start_session"]
        B --> G["EgodriverService.drive"]
        C --> H["TickBuffer"]
        D --> I["proto_conversion.py"]
    end

    E["SessionRecord (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:43)"]
    F["start_session (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:101)"]
    G["drive (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:116)"]
    H["TickBuffer (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:72)"]
    I["proto_conversion.py (packages/runtime/src/alpagym_runtime/alpasim/proto_conversion.py:1)"]
```
**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:22-116](), [packages/runtime/src/alpagym_runtime/alpasim/proto_conversion.py:1-10]()

---

## EgodriverService & Session Lifecycle

The `EgodriverService` class implements the `EgoDriverServicer` gRPC interface. It manages multiple concurrent simulation sessions, each identified by a unique `session_id`.

### Session Management
1.  **start_session**: Initializes a `SessionRecord` and a `TickBuffer` for a new simulation run. It captures the initial scene configuration and ego vehicle state ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:101-114]()).
2.  **drive**: The primary per-tick callback. AlpaSim sends a `TickRequest` containing current observations (camera, ego state, route). The server pushes these into the `TickBuffer` and waits for the policy to produce a `Trajectory` ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:116-136]()).
3.  **close_session**: Finalizes the session, marking the `TickBuffer` as closed and allowing the `StreamingRolloutWorker` to collect the final results ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:138-146]()).

### SessionRecord
The `SessionRecord` class stores the state of an active episode, including the initial `start_session_request` and the `TickBuffer` used for synchronization ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:43-50]()).

**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:43-146]()

---

## Tick Synchronization: TickBuffer

The `TickBuffer` is a synchronization primitive that facilitates the handoff between the gRPC server thread (receiving AlpaSim ticks) and the rollout worker thread (running the policy).

**Diagram: Tick Flow and Synchronization**
```mermaid
sequenceDiagram
    participant AS as AlpaSim (gRPC Client)
    participant ES as EgodriverService (gRPC Server)
    participant TB as TickBuffer
    participant RW as StreamingRolloutWorker

    AS->>ES: drive(TickRequest)
    ES->>TB: push_tick(observation)
    TB-->>RW: get_next_tick() [blocks]
    RW->>RW: Policy Inference
    RW->>TB: set_trajectory(trajectory)
    TB-->>ES: [unblocks]
    ES->>AS: TickResponse(trajectory)
```

### Key Functions
*   `push_tick(observation)`: Called by the gRPC thread to provide new data from the simulator ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:84-88]()).
*   `get_next_tick()`: Called by the policy loop to wait for the next available observation ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:90-93]()).
*   `set_trajectory(trajectory)`: Called by the policy loop to send the calculated trajectory back to the waiting gRPC thread ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:95-99]()).

**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:72-99]()

---

## Data Transformation: proto_conversion.py

AlpaSim communicates using Protobuf messages. `proto_conversion.py` provides utility functions to convert these Protobuf messages into native Python/NumPy types used by AlpaGym policies and vice versa.

| Function | Direction | Description |
| :--- | :--- | :--- |
| `to_numpy_image` | Proto → NumPy | Converts Protobuf byte streams into NumPy arrays for camera observations. |
| `to_ego_state` | Proto → Internal | Parses vehicle dynamics (velocity, acceleration, orientation). |
| `from_trajectory` | Internal → Proto | Converts policy-generated waypoints into the `Trajectory` Protobuf message. |

**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/proto_conversion.py:1-50]()

---

## Connection Lifecycle & Topology Handoff

The connection between AlpaGym and AlpaSim is managed via the `FileTopologyRegistry`. This system ensures that rollout workers can discover and connect to the correct AlpaSim instances, especially in distributed Slurm environments.

### FileTopologyRegistry Handoff
1.  **Host Launch**: The host control plane starts AlpaSim instances and publishes their gRPC endpoints to a shared directory using `publish_alpasim_runtime` ([packages/host/src/alpagym_host/endpoint_registry.py:62-67]()).
2.  **Runtime Discovery**: When a runtime worker starts, it calls `list_alpasim_runtimes` to see available simulators ([packages/host/src/alpagym_host/endpoint_registry.py:133-147]()).
3.  **Assignment**: The worker calls `acquire_alpasim_runtime(driver_id)`, which uses a file lock (`alpasim_assignments.lock`) to assign the driver to the least-used AlpaSim runtime ([packages/host/src/alpagym_host/endpoint_registry.py:149-156]()).
4.  **Driver Publication**: Once the `EgodriverService` starts on the runtime, it publishes its own endpoint via `publish_driver` so AlpaSim knows where to send tick requests ([packages/host/src/alpagym_host/endpoint_registry.py:69-74]()).

**Sources:** [packages/host/src/alpagym_host/endpoint_registry.py:50-156](), [README.md:95-114]()

---

# Page: Policy & Inference Engine Layer

# Policy & Inference Engine Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/constants.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/constants.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/data_utils.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/data_utils.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py)

</details>



The **Policy & Inference Engine Layer** is the core decision-making component of the `alpagym_runtime`. It transforms raw simulator observations into actionable vehicle trajectories using high-capacity models (e.g., Alpamayo R1). This layer manages the lifecycle of observations, coordinates batching for GPU efficiency, and ensures deterministic execution during reinforcement learning rollouts.

## Layer Overview and Data Flow

The policy layer sits between the Simulator Layer (gRPC boundary) and the Inference Model. It receives `PolicyInput` from the simulator and returns `PolicyOutput` containing sampled trajectories and metadata.

### Per-Tick Flow
1.  **Observation Buffering**: `ObservationBuffers` store a sliding window of historical frames and ego-states [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:34-40]().
2.  **Input Preparation**: The `AlpamayoPolicy` converts buffered observations into a `ModelInput` [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:202-215]().
3.  **Inference Engine Dispatch**: Inputs are sent to the `InferenceEngine`, which batches requests from multiple parallel rollouts [packages/runtime/src/alpagym_runtime/inference/engine.py:24-30]().
4.  **Model Execution**: The `InferenceModel` (e.g., `AlpamayoR1InferenceModel`) executes the forward pass, typically involving a VLM (Qwen-based) and a Diffusion head [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:139-164]().
5.  **Trajectory Selection**: From the batched output, a `TrajectorySelector` picks the specific action to execute in the simulator [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:228-233]().

### Natural Language to Code Entity Space: Policy Components
The following diagram maps high-level policy concepts to the specific classes and files implementing them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Policy Logic"]
        B["Memory / History"]
        C["Batching Engine"]
        D["Model Adapter"]
        E["Action Choice"]
    end

    subgraph "Code Entity Space"
        A1["AlpamayoPolicy"]
        B1["ObservationBuffers"]
        C1["InferenceEngine"]
        D1["AlpamayoR1InferenceModel"]
        E1["TrajectorySelector"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    style A1 fill:none,stroke-dasharray: 5 5
    style B1 fill:none,stroke-dasharray: 5 5
    style C1 fill:none,stroke-dasharray: 5 5
    style D1 fill:none,stroke-dasharray: 5 5
    style E1 fill:none,stroke-dasharray: 5 5
```
**Sources:** [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:34-110](), [packages/runtime/src/alpagym_runtime/inference/engine.py:24-50](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:30-55]()

---

## Inference Engine & Batching

The `InferenceEngine` decouples the rollout workers from the GPU execution. It runs a dedicated batching thread that collects `ModelInput` objects from various rollout instances and combines them into a `BatchedModelInput`.

### Implementation Details
-   **Thread Safety**: Uses a `queue.Queue` to collect inputs and a `threading.Event` per request to signal completion [packages/runtime/src/alpagym_runtime/inference/engine.py:100-115]().
-   **Batch Sizing**: Batches are formed based on a `max_batch_size` or a timeout, ensuring high throughput without excessive latency [packages/runtime/src/alpagym_runtime/inference/engine.py:140-155]().
-   **Model Switching**: The engine supports `set_model`, allowing the `Cosmos-RL` trainer to update weights mid-rollout [packages/runtime/src/alpagym_runtime/inference/engine.py:85-95]().

### Data Types
| Type | Description | Key Fields |
| :--- | :--- | :--- |
| `ModelInput` | Single rollout observation. | `camera_frames`, `ego_history_xyz`, `ego_history_rot` |
| `BatchedModelInput` | Stacked tensors for GPU. | Tensors with leading batch dimension `[B, ...]` |
| `ModelOutput` | Single rollout results. | `trajectories`, `log_probs`, `vlm_generated_ids` |
| `BatchedModelOutput` | Stacked results from GPU. | `trajectories` of shape `[B, S, N, 3]` |

**Sources:** [packages/runtime/src/alpagym_runtime/inference/types.py:10-50](), [packages/runtime/src/alpagym_runtime/inference/engine.py:24-160]()

---

## Alpamayo R1 Inference Model

The `AlpamayoR1InferenceModel` acts as the bridge between AlpaGym and the `ExpertModelRL` from the `alpamayo1_x_rl` library.

### Tokenization & Prompting
The model uses a complex conversation template to interleave images and text.
-   **Conversation Templates**: Managed in `conversation.py`, supporting layouts like `timetick_camera` for streaming-friendly KV cache eviction [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py:140-155]().
-   **Streaming Markers**: Uses fixed-width `<dt NNN ms>` markers to represent time gaps between frames, allowing the model to perceive capture rates [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py:22-34]().
-   **Online Tokenization**: The `tokenize_for_generation` function converts raw image tensors into the `pixel_values` and `input_ids` required by the Qwen backbone [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/tokenize_online.py:30-60]().

### Determinism Controls
To ensure reproducible rollouts (critical for RL debugging), the engine implements `_sample_trajectories_with_determinism`.
-   **Per-Sample Seeding**: Instead of a global GPU seed, it samples each row in the batch independently using a pre-allocated seed queue [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:120-137]().
-   **Diffusion Seeding**: Seeds are passed into the Diffusion head's `sample` call via `seeded_diffusion_kwargs` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:180-195]().

**Sources:** [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:30-150](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py:100-120]()

---

## Per-Tick Flow Diagram

This diagram traces the execution from the `AlpamayoPolicy` receiving a tick to the final trajectory selection.

```mermaid
sequenceDiagram
    participant P as AlpamayoPolicy
    participant B as ObservationBuffers
    participant E as InferenceEngine
    participant M as AlpamayoR1InferenceModel
    participant S as TrajectorySelector

    P->>B: update(policy_input)
    Note over B: Stores image_frames & ego_state
    P->>B: get_history()
    B-->>P: ModelInput
    P->>E: infer(ModelInput)
    Note over E: Batching Thread collects B inputs
    E->>M: sample_trajectories_from_data(BatchedModelInput)
    M->>M: tokenize_for_generation()
    M-->>E: BatchedModelOutput
    E-->>P: ModelOutput
    P->>S: select(ModelOutput)
    S-->>P: ActionSelection
    P-->>P: return PolicyOutput
```
**Sources:** [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:180-240](), [packages/runtime/src/alpagym_runtime/inference/engine.py:100-130](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:139-160]()

---

## Policy Factory & Registry

Policies are instantiated via the `PolicyFactory`. This system uses a registry to map configuration strings to specific implementation classes.

-   **Registry**: The `alpagym.policy_bundles` entry point allows external packages to register new policy types [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:12-20]().
-   **Initialization**: The factory handles device placement (GPU/CPU) and dtype configuration (typically `bfloat16` for R1) [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-155]().
-   **Bundle Resolution**: `resolve_model_bundle_path` is used to locate model checkpoints and configuration files within the workspace or on disk [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:156-160]().

**Sources:** [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:17-45](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-170]()

---

# Page: Episode Runner & Streaming Worker

# Episode Runner & Streaming Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/run_lifecycle.py](packages/host/src/alpagym_host/run_lifecycle.py)

</details>



The Episode Runner and Streaming Worker represent the core execution loop of the `alpagym_runtime`. This layer is responsible for managing the lifecycle of simulation episodes, interfacing with the `InferenceEngine`, and ensuring a continuous stream of rollouts is provided to the trainer.

### 2.2.3.1 Rollout Vocabulary & Data Flow

To manage the high-throughput requirements of distributed RL, the system uses a specific hierarchy of data units:

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Episode** | A single complete run in the simulator from start to terminal state. | `EpisodeRecord` [packages/runtime/src/alpagym_runtime/alpasim/driver.py:35-43]() |
| **Payload** | The unit of work for the worker, containing the environment parameters for one episode. | `SharedPayloadState` [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:45-62]() |
| **Rollout** | The process of executing an episode and collecting its results for training. | `AlpagymRollout` [packages/runtime/src/alpagym_runtime/cosmos/rollout.py:27-35]() |
| **Batch** | A collection of steps from multiple episodes processed simultaneously by the `InferenceEngine`. | `BatchedModelInput` [packages/runtime/src/alpagym_runtime/inference/engine.py:40-45]() |

### 2.2.3.2 StreamingRolloutWorker

The `StreamingRolloutWorker` is the central orchestrator within a rollout process. It manages a pool of concurrent simulation sessions and coordinates between the gRPC simulator boundary and the local policy inference.

**Key Responsibilities:**
*   **Priority-Queue-Based Simulate Pool:** Maintains a set of active episodes. It uses a priority queue or internal list to track which episodes are ready for a simulator "tick" versus those waiting for model inference [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:102-115]().
*   **Per-Payload Retry Budget:** Each simulation payload is assigned a retry budget. If a gRPC connection drops or a simulator error occurs, the worker attempts to restart the episode up to the budget limit before marking it as failed [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:150-165]().
*   **SharedPayloadState:** Tracks the progress, rewards, and status of every payload currently in flight within the worker [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:45-55]().

**Worker Execution Loop**
The following diagram illustrates the interaction between the `StreamingRolloutWorker`, the `InferenceEngine`, and the `EgodriverService` (gRPC server).

**Diagram: Streaming Worker Control Flow**
```mermaid
sequenceDiagram
    participant W as StreamingRolloutWorker
    participant IE as InferenceEngine
    participant S as EgodriverService (gRPC)
    participant SIM as AlpaSim

    W->>W: Initialize SharedPayloadState
    loop Continuous Streaming
        W->>S: start_session(Payload)
        S->>SIM: Launch Scene
        SIM-->>S: First Observation
        S-->>W: tick(Observation)
        W->>IE: enqueue(ModelInput)
        Note over IE: Batching Logic
        IE-->>W: dequeue(ModelOutput)
        W->>S: drive(Trajectory)
        S->>SIM: Apply Controls
        SIM-->>S: Next Observation
        W->>W: Update SharedPayloadState
    end
```
Sources: [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:100-200](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py:150-180](), [packages/runtime/src/alpagym_runtime/inference/engine.py:120-150]()

### 2.2.3.3 The Prefetch Pipeline

To maximize GPU utilization and minimize simulator idle time, AlpaGym implements a prefetch pipeline that overlaps the execution of current batches with the preparation of future episodes.

1.  **Overlap Strategy:** While the `InferenceEngine` is processing a batch on the GPU, the `StreamingRolloutWorker` is simultaneously receiving gRPC observations for the *next* tick of other active episodes [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:210-225]().
2.  **Scene Pre-loading:** The worker attempts to keep the simulator's `max_supported_concurrent_rollouts` (fetched via `fetch_runtime_info` [packages/host/src/alpagym_host/run_lifecycle.py:42-59]()) fully saturated by requesting new sessions as soon as current ones enter a terminal state.
3.  **Buffering:** Observations are held in `ObservationBuffers` within the policy layer to ensure that when the `InferenceEngine` is ready for a new batch, the data is already localized in memory [packages/runtime/src/alpagym_runtime/inference/engine.py:80-95]().

### 2.2.3.4 Code Entity Mapping

This diagram maps the natural language concepts of "Streaming" and "Rollouts" to the specific classes and methods implemented in the `alpagym_runtime` package.

**Diagram: Entity Association Map**
```mermaid
graph TD
    subgraph "Rollout Management"
        SRW["StreamingRolloutWorker"]
        SPS["SharedPayloadState"]
        EP_RUN["run_episode()"]
    end

    subgraph "Inference Integration"
        IE["InferenceEngine"]
        BMI["BatchedModelInput"]
        POL["AlpamayoPolicy"]
    end

    subgraph "Simulator Boundary"
        EGS["EgodriverService"]
        TBUF["TickBuffer"]
        ALPA_DRV["AlpaSimDriver"]
    end

    SRW -- "manages" --> SPS
    SRW -- "calls" --> EP_RUN
    EP_RUN -- "submits to" --> IE
    IE -- "aggregates" --> BMI
    IE -- "uses" --> POL
    EP_RUN -- "communicates via" --> ALPA_DRV
    ALPA_DRV -- "gRPC" --> EGS
    EGS -- "buffers with" --> TBUF
```
Sources: [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:20-80](), [packages/runtime/src/alpagym_runtime/inference/engine.py:30-60](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py:100-140]()

### 2.2.3.5 Implementation Details

#### Session Lifecycle
The worker manages sessions through the `AlpaSimDriver`. A session follows a strict state machine:
1.  **Initialization:** `start_session` is called with a scene ID and configuration [packages/runtime/src/alpagym_runtime/alpasim/driver.py:165]().
2.  **Ticking:** The worker enters a loop calling `drive_tick`. Inside this, it waits for the `TickBuffer` to be populated by the gRPC server [packages/runtime/src/alpagym_runtime/alpasim/driver.py:180-195]().
3.  **Termination:** Once the simulator returns a `done` flag or the `expected_valid_steps` limit is reached [README.md:55](), the worker calls `close_session` and triggers the reward computation pipeline.

#### Error Handling & Retries
The worker is designed to be resilient to transient network issues between the GPU node and the AlpaSim service:
*   **Timeout Handling:** If a tick takes longer than the configured `startup_timeout_s`, the worker flags the payload for retry [packages/host/src/alpagym_host/run_lifecycle.py:157]().
*   **State Cleanliness:** Before retrying, the worker ensures the previous gRPC session is closed to prevent "zombie" sessions on the simulator side [packages/host/src/alpagym_host/alpasim_wizard.py:20]().

Sources: [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:1-250](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py:1-200](), [packages/host/src/alpagym_host/run_lifecycle.py:42-180](), [README.md:64-114]()

---

# Page: Cosmos-RL Adapter Layer

# Cosmos-RL Adapter Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/__init__.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/__init__.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/__init__.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/__init__.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py)

</details>



The **Cosmos-RL Adapter Layer** provides the integration between the AlpaGym runtime and the [Cosmos-RL](https://github.com/NVlabs/cosmos-rl) framework. It enables AlpaGym to function as a rollout provider for Cosmos-RL training loops, handling the conversion of simulator states into RL-ready datasets and managing the lifecycle of the inference engine within a distributed `torchrun` environment.

## Overview and Entrypoint

AlpaGym is typically invoked by Cosmos-RL as a subprocess or via a distributed launcher. The primary entrypoint for the runtime data plane is `alpagym_runtime.cosmos_adapter.entrypoint`, which initializes the environment, sets up NCCL communication, and wires the `AlpagymRollout` class into the Cosmos-RL execution flow.

### System Flow: Cosmos-RL to AlpaGym
The following diagram illustrates how Cosmos-RL entities map to AlpaGym implementation classes and the data flow between them.

**Cosmos-RL to AlpaGym Mapping**
```mermaid
graph TD
    subgraph "Cosmos-RL Space"
        C_Rollout["RolloutBase"]
        C_Trainer["Trainer"]
        C_DataPacker["DataPacker"]
        C_Dataset["Dataset"]
    end

    subgraph "AlpaGym Adapter Layer"
        A_Rollout["AlpagymRollout"]
        A_Packer["AlpaQwenPacker"]
        A_Dataset["AlpagymDataset"]
    end

    subgraph "AlpaGym Runtime"
        R_Runner["StreamingRolloutWorker"]
        R_Engine["InferenceEngine"]
        R_Policy["AlpamayoPolicy"]
    end

    C_Rollout -->|Implemented by| A_Rollout
    C_DataPacker -->|Implemented by| A_Packer
    C_Dataset -->|Implemented by| A_Dataset
    
    A_Rollout -->|Triggers| R_Runner
    A_Rollout -->|Instantiates| R_Engine
    R_Engine -->|Uses| R_Policy
```
Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:18-18](), [packages/runtime/src/alpagym_runtime/cosmos_adapter/rollout.py:28-28]()

## AlpagymRollout Class

The `AlpagymRollout` class (subclassing `RolloutBase`) is the central coordinator for the adapter. It manages the transition between the training phase (gradient updates) and the rollout phase (data collection).

### Key Responsibilities
1.  **Inference Engine Lifecycle**: Instantiates and manages the `InferenceEngine` used for generating actions during rollouts.
2.  **Policy Factory Integration**: Uses the `PolicyFactory` to create policy instances that wrap the model weights being trained.
3.  **Rollout Execution**: Interfaces with the `StreamingRolloutWorker` to execute episodes in the simulator.
4.  **Reward Function Binding**: Wires the AlpaGym reward system into the Cosmos-RL feedback loop.

### Initialization and Cleanup
The adapter ensures that distributed resources are handled correctly, particularly during the teardown of NCCL groups to prevent zombie processes or hangs in multi-node Slurm environments.

| Function | Description |
| :--- | :--- |
| `setup_rollout` | Initializes the `InferenceEngine` and `StreamingRolloutWorker`. |
| `run_rollout` | Triggers the collection of new episodes and returns them to the trainer. |
| `nccl_cleanup_hook` | A registered hook to safely close NCCL sockets and communicators. |

Sources: [packages/runtime/src/alpagym_runtime/cosmos_adapter/rollout.py:28-50]()

## Data Packaging and Dataset Adapters

Data collected from AlpaSim must be transformed into the specific format expected by the VLM (Vision Language Model) for Supervised Fine-Tuning (SFT) or RL updates.

### AlpaQwenPacker
The `AlpaQwenPacker` is responsible for converting AlpaGym trajectory data into tokenized inputs for Qwen-based models. It handles:
*   **Chat Templates**: Applying templates via `hf_processor.apply_chat_template` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:134-141]().
*   **Tokenization**: Adding special tokens like `<i0>`...`<iN>` for trajectory indices [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:95-101]().
*   **Image Processing**: Normalizing image frames from `uint8` to `float32` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:145-146]().
*   **Padding**: Supporting fixed-length padding to `model_max_length` to optimize GPU memory utilization during training [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:25-31]().

**Data Flow: Simulation to Training**
```mermaid
sequenceDiagram
    participant S as AlpaSim
    participant R as StreamingRolloutWorker
    participant A as AlpagymDataset
    participant P as AlpaQwenPacker
    participant T as Cosmos-RL Trainer

    S->>R: Raw Episode (States/Actions)
    R->>A: EpisodeOutput (Tensors)
    A->>P: sft_process_sample(sample)
    P->>P: apply_chat_template()
    P->>P: tokenize()
    P->>T: Collated Batch (input_ids, pixel_values)
```
Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:112-161]()

## Distributed Execution and Torchrun Setup

The adapter layer is designed to run within a `torchrun` (DDP) environment. This is critical for synchronizing weights between the trainer and the inference engine.

### Weight Synchronization
When `AlpagymRollout` is active, it ensures that the `InferenceEngine` uses the latest weights from the model being optimized.
1.  The `Trainer` performs a gradient step.
2.  `AlpagymRollout` triggers a weight sync to the `InferenceEngine`'s local copy of the model.
3.  The `InferenceEngine` starts a new batch of rollouts using the updated policy.

### NCCL Cleanup Hooks
To ensure reliability in Slurm clusters, the adapter implements specific cleanup logic. This prevents a common issue where the trainer process exits but the rollout worker's NCCL threads keep the GPU resources locked.

Sources: [packages/runtime/src/alpagym_runtime/cosmos_adapter/rollout.py:55-70]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml](packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml)
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml](packages/host/src/alpagym_host/conf/reward/metrics.yaml)
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml](packages/host/src/alpagym_host/conf/reward/progress_safety.yaml)

</details>



The reward system in AlpaGym is responsible for evaluating agent performance by processing simulation data and ground-truth trajectories into scalar signals. It operates as a post-processing pipeline within the runtime data plane, executing after an episode completes but before the data is transmitted to the trainer via the transport layer.

## Overview and Configuration

The reward logic is driven by a hierarchical configuration system defined in `RewardConfig` and `RewardTermConfig`. Users select reward structures via Hydra configuration groups, which define a list of "terms" to be summed.

### Configuration Structure
Each reward configuration consists of multiple `RewardTermConfig` objects. These terms specify the type of reward calculation (`kind`), a multiplier (`scale`), and term-specific parameters like metric names.

| Component | Role |
| :--- | :--- |
| `RewardConfig` | A collection of reward terms that defines the total reward for an episode. |
| `RewardTermConfig` | Defines a single component of the reward (e.g., a penalty for collisions). |
| `kind` | The identifier for the reward implementation (e.g., `distance_to_gt`, `metric`). |
| `scale` | A floating-point multiplier applied to the raw value of the term. |

**Sources:**
- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:1-6]()
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml:1-10]()
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:1-15]()

## Reward Computation Pipeline

The reward computation is orchestrated by a dispatcher that iterates through configured terms and applies them to the episode's state.

### Data Flow Diagram: Reward Calculation
The following diagram illustrates how the `compute_reward` dispatcher transforms simulation outputs into scalar rewards stamped onto the `EpisodeOutput`.

"Reward Pipeline Flow"
```mermaid
graph TD
    subgraph "Episode Execution"
        A["AlpaSim / Simulator"] -->|"SessionRecord"| B["EpisodeRunner"]
    end

    subgraph "Reward System (alpagym_runtime)"
        B -->|"compute_reward()"| C["Reward Dispatcher"]
        D["RewardConfig"] --> C
        
        C --> E["distance_to_gt term"]
        C --> F["metric-based term"]
        
        E --> G["Summation Engine"]
        F --> G
    end

    subgraph "Output & Transport"
        G -->|"stamp reward"| H["EpisodeOutput"]
        H --> I["Transport Layer (NCCL/Disk)"]
    end
```
**Sources:**
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:1-15]()

## Reward Term Implementations

AlpaGym supports several built-in reward terms that can be composed to create complex objective functions.

### 1. Metric-Based Rewards
These terms extract values directly from the metrics reported by the simulator or the environment. Common metrics include `progress`, `collision_any`, and `offroad`.
- **Logic:** The dispatcher looks up the `metric_name` in the episode's metric dictionary and multiplies it by the `scale`.
- **Example:** A `collision_any` term with a scale of `-10.0` applies a heavy penalty if a collision is detected.

### 2. Distance to Ground Truth (`distance_to_gt`)
This term rewards the agent for staying close to a reference trajectory (usually the expert/ground-truth path).
- **Logic:** It calculates the spatial divergence between the agent's actual path and the `gt_trajectory` provided in the simulation session.
- **Example:** A scale of `-0.01` penalizes every meter of deviation from the reference path.

### Configuration Examples

| Config File | Terms Included | Primary Purpose |
| :--- | :--- | :--- |
| `distance_to_gt.yaml` | `distance_to_gt` | Imitation-style tracking reward. |
| `metrics.yaml` | `progress`, `collision_any` | Basic goal-reaching and safety. |
| `progress_safety.yaml` | `progress`, `collision_any`, `offroad`, `distance_to_gt` | Comprehensive multi-objective reward. |

**Sources:**
- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:3-6]()
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml:3-10]()
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:3-15]()

## System Integration: Reward Stamping

The reward system does not operate in isolation; it is a critical bridge between the `Simulator Layer` and the `Transport Layer`.

### Mapping Natural Language Space to Code Entities
This diagram maps the conceptual reward steps to the specific code structures used during the "stamping" process.

"Reward Stamping Entity Map"
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["Reward Configuration"]
        N2["Reward Calculation"]
        N3["Final Episode Result"]
    end

    subgraph "Code Entity Space"
        C1["RewardConfig / RewardTermConfig"]
        C2["compute_reward()"]
        C3["EpisodeOutput"]
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3

    C1 --> C2
    C2 -->|"writes to"| C3
```

### Process Flow
1. **Trigger:** Once the `StreamingRolloutWorker` detects that an episode has finished (e.g., via `close_session`), it retrieves the final `SessionRecord`.
2. **Dispatch:** The `compute_reward` function is called, passing the `SessionRecord` and the active `RewardConfig`.
3. **Calculation:** Each `kind` of reward term is resolved. For `metric` types, the system queries the simulator's metric map. For `distance_to_gt`, it compares `actual_trajectory` vs `gt_trajectory`.
4. **Stamping:** The resulting scalar (or vector of rewards) is assigned to the `reward` field of the `EpisodeOutput` object.
5. **Transport:** The `EpisodeOutput` is handed over to the `NcclEpisodeWriter` or `DiskEpisodeWriter` for delivery to the training process.

**Sources:**
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:1-15]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/conf/transport/disk.yaml](packages/host/src/alpagym_host/conf/transport/disk.yaml)
- [packages/host/src/alpagym_host/conf/transport/nccl.yaml](packages/host/src/alpagym_host/conf/transport/nccl.yaml)

</details>



The Transport Layer in AlpaGym is responsible for moving completed episode data—including observations, trajectories, rewards, and metadata—from the rollout workers to the training workers. Because AlpaGym operates in a distributed environment where rollouts and training may occur on different nodes or processes, the transport layer provides a unified interface to abstract the underlying data movement mechanism.

### The EpisodeWriter Interface

All transport implementations must adhere to the `EpisodeWriter` interface. This ensures that the `EpisodeRunner` and `Cosmos-RL` adapters can remain agnostic of whether data is being written to a local disk or streamed over a high-performance interconnect.

The transport mechanism is determined at runtime via the Hydra configuration system [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-5]() [packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-9]().

### Transport Architecture Overview

The following diagram illustrates how the Transport Layer bridges the gap between the simulation environment and the training loop.

**Transport Data Flow**
```mermaid
graph TD
    subgraph "Rollout Worker (Sender)"
        A["StreamingRolloutWorker"] -- "EpisodeOutput" --> B["EpisodeWriter Interface"]
        B --> C["DiskEpisodeWriter"]
        B --> D["NcclEpisodeWriter"]
    end

    subgraph "Data Plane"
        C -- "JSON/Numpy" --> E[("Local/Shared Disk")]
        D -- "Tensors" --> F["NCCL Collective"]
    end

    subgraph "Trainer Worker (Receiver)"
        E -- "read_episode_json" --> G["Cosmos-RL Adapter"]
        F -- "NcclReceiver" --> G
        G -- "Training Batch" --> H["Policy Optimizer"]
    end
```
**Sources:** [README.md:64-70](), [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-5](), [packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-9]()

---

### Available Implementations

AlpaGym provides two primary transport implementations tailored for different execution environments.

#### 1. Disk Transport
The Disk Transport is the default for local development and single-node validation. It serializes episode data into a JSON artifact schema. This implementation is straightforward and allows for offline inspection of episode results.

*   **Usage:** Local smoke tests, debugging, and small-scale runs.
*   **Storage:** Artifacts are written to the directory specified in `artifact_paths.artifacts_dir` [packages/host/src/alpagym_host/conf/transport/disk.yaml:2-3]().
*   **Details:** See [Disk Transport](#3.1) for details on the `_episode_to_artifact_dict` schema and the `read_episode_json` contract.

#### 2. NCCL Transport
The NCCL Transport is designed for high-throughput distributed training on GPU clusters. It uses a two-plane architecture: a **TCPStore** control plane for metadata/rendezvous and a **NCCL tensor data plane** for bulk data transfer.

*   **Usage:** Multi-node Slurm deployments and large-scale reinforcement learning.
*   **Performance:** Minimizes CPU-GPU copies and bypasses the filesystem bottleneck by streaming tensors directly between GPU memories.
*   **Configuration:** Managed via environment variables like `NCCL_SOCKET_IFNAME` and `NCCL_TIMEOUT` to ensure stability across cluster interconnects (e.g., AWS EFA) [packages/host/src/alpagym_host/conf/transport/nccl.yaml:10-26]().
*   **Details:** See [NCCL Transport](#3.2) for details on the `NcclReceiver` protocol and pipelining.

---

### Implementation Mapping

The following diagram maps the logical transport concepts to their specific code entities within the `alpagym_runtime` package.

**Transport Code Map**
```mermaid
classDiagram
    class EpisodeWriter {
        <<interface>>
        +write(episode_output)
    }
    class DiskEpisodeWriter {
        +write()
        -_episode_to_artifact_dict()
    }
    class NcclEpisodeWriter {
        +write()
        +send_tensors()
    }
    class NcclReceiver {
        +recv_tensors()
    }
    
    EpisodeWriter <|-- DiskEpisodeWriter
    EpisodeWriter <|-- NcclEpisodeWriter
    
    style EpisodeWriter stroke-dasharray: 5 5
```
**Sources:** [packages/host/src/alpagym_host/conf/transport/disk.yaml:5](), [packages/host/src/alpagym_host/conf/transport/nccl.yaml:9]()

| Feature | Disk Transport | NCCL Transport |
| :--- | :--- | :--- |
| **Primary Use Case** | Local Dev / Debugging | Distributed Training |
| **Configuration Kind** | `disk` | `nccl` |
| **Data Format** | JSON / Filesystem | Tensors / Memory |
| **Control Plane** | OS Filesystem | `torch.distributed.TCPStore` |
| **Data Plane** | Local Disk I/O | NCCL Collectives |

**Sources:** [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-6](), [packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-10]()

---

# Page: Disk Transport

# Disk Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/conf/transport/disk.yaml](packages/host/src/alpagym_host/conf/transport/disk.yaml)

</details>



The Disk Transport implementation provides a file-system-based mechanism for moving episode data between the rollout worker and the trainer. It is primarily used for local development, single-process validation, and smoke tests where high-throughput distributed communication via NCCL is not required.

In this mode, rollout artifacts are serialized as JSON files and stored within the experiment's artifact directory.

### Overview and Usage
Disk transport is selected via the Hydra configuration system. When active, the system uses `DiskEpisodeWriter` to commit completed episodes to the local disk.

| Component | Description |
| :--- | :--- |
| **Trigger** | Set `transport=disk` in Hydra config [packages/host/src/alpagym_host/conf/transport/disk.yaml:5-5](). |
| **Storage Location** | Files are written under `artifact_paths.artifacts_dir` [packages/host/src/alpagym_host/conf/transport/disk.yaml:2-3](). |
| **Primary Use Case** | Local development and debugging [packages/host/src/alpagym_host/conf/transport/disk.yaml:3-4](). |

Sources: [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-6](), [README.md:66-70]()

### Implementation Architecture
The disk transport layer bridges the `alpagym_runtime` episode generation logic with the persistent storage on the host. The following diagram illustrates the relationship between the runtime entities and the disk transport implementation.

**Disk Transport Entity Mapping**
```mermaid
graph TD
    subgraph "alpagym_runtime Space"
        A["EpisodeRunner"] -- "provides" --> B["EpisodeOutput"]
        C["DiskEpisodeWriter"] -- "implements" --> D["EpisodeWriter Interface"]
    end

    subgraph "Disk Transport Implementation"
        C -- "calls" --> E["_episode_to_artifact_dict"]
        E -- "serializes to" --> F["JSON Artifact (.json)"]
        G["read_episode_json"] -- "deserializes from" --> F
    end

    subgraph "Data Contract"
        F -- "contains" --> H["replay_data"]
        F -- "contains" --> I["model_extra"]
    end

    B -- "passed to" --> C
```
Sources: [README.md:80-84](), [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-6]()

### Data Flow and Serialization
When an episode completes, the `DiskEpisodeWriter` is responsible for transforming the `EpisodeOutput` into a format suitable for disk storage. This process follows a strict round-trip contract to ensure that data written by the rollout worker can be perfectly reconstructed by the trainer or during replay.

#### The Artifact Schema
The core of the disk transport is the `_episode_to_artifact_dict` function, which maps the runtime objects to a JSON-compatible dictionary.

1.  **Metadata Extraction**: The writer extracts episode identifiers, success metrics, and configuration hashes.
2.  **Replay Data**: The `replay_data` field contains the sequence of observations and actions required to re-simulate or visualize the drive.
3.  **Model Extras**: The `model_extra` field stores auxiliary data generated by the policy (e.g., attention maps, log-probs, or hidden states) that are required for training but not for simulation.

#### Round-trip Contract
The system guarantees a symmetric relationship between writing and reading:
*   **Write**: `DiskEpisodeWriter` uses `_episode_to_artifact_dict` to generate the JSON payload.
*   **Read**: `read_episode_json` parses the file back into a structured format used by the `Cosmos-RL` adapter or the offline replay tools.

**Data Flow: Rollout to Disk**
```mermaid
sequenceDiagram
    participant ER as EpisodeRunner
    participant DEW as DiskEpisodeWriter
    participant FS as File System (JSON)
    
    ER->>DEW: write(episode_output)
    Note over DEW: Invoke _episode_to_artifact_dict
    DEW->>DEW: Map replay_data & model_extra
    DEW->>FS: Atomic write to <uuid>.json
    Note over FS: Stored in artifacts_dir
```
Sources: [README.md:102-110](), [packages/host/src/alpagym_host/conf/transport/disk.yaml:2-3]()

### Key Functions and Classes

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `DiskEpisodeWriter` | `packages/runtime/...` | The primary implementation of the `EpisodeWriter` interface for disk-based transport. |
| `_episode_to_artifact_dict` | `packages/runtime/...` | Internal utility that converts internal episode objects into a JSON-serializable dictionary. |
| `read_episode_json` | `packages/runtime/...` | Utility function to load and parse episode artifacts from disk back into runtime structures. |

Sources: [README.md:80-84](), [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-6]()

---

# Page: NCCL Transport

# NCCL Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ONBOARDING.md](docs/ONBOARDING.md)
- [packages/host/src/alpagym_host/conf/transport/nccl.yaml](packages/host/src/alpagym_host/conf/transport/nccl.yaml)

</details>



The NCCL transport architecture provides a high-performance, GPU-accelerated data plane for moving episode tensors from rollout workers to trainer workers. It is designed to minimize CPU overhead and serialization bottlenecks by using NVIDIA Collective Communications Library (NCCL) point-to-point primitives for bulk data transfer, while using a lightweight `TCPStore` for control plane coordination.

## Architecture Overview

The NCCL transport operates as a two-plane system integrated into the `alpagym_runtime`. It coexists with the standard weight-sync mesh used by Cosmos-RL, sharing the same NCCL environment configuration to ensure consistent network interface selection and timeout behavior.

### Control Plane: TCPStore
A `torch.distributed.TCPStore` acts as the rendezvous point. When a rollout worker (sender) completes an episode, it generates a unique handle and publishes the necessary metadata (tensor shapes, dtypes, and NCCL rendezvous information) to the store.

### Data Plane: NCCL Tensors
The bulk data (observations, rewards, actions) is transferred using `torch.distributed.isend` and `torch.distributed.irecv`. This allows for zero-copy (or near zero-copy) transfers directly between GPU memories where available, or via optimized system memory paths.

### Cleanup: Redis
To prevent resource leaks and handle discarded episodes (e.g., due to simulator crashes or rollout filtering), the transport uses the Cosmos-RL Redis instance to track the lifecycle of episode handles.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Sender** | Encapsulates episode data into tensors and initiates NCCL send. | `NcclEpisodeWriter` |
| **Receiver** | Listens for handles, allocates buffers, and initiates NCCL recv. | `NcclReceiver` |
| **Rendezvous** | Global key-value store for NCCL group initialization. | `torch.distributed.TCPStore` |
| **Metadata** | Unique identifier for an episode transfer. | `nccl:<rollout_idx>:<uuid>` |

Sources: `[packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-28]()`, `[README.md:64-84]()`

## System Data Flow

The following diagram illustrates the lifecycle of an episode from the moment it is completed in the `StreamingRolloutWorker` to its arrival at the trainer.

### NCCL Transport Sequence
```mermaid
sequenceDiagram
    participant S as NcclEpisodeWriter (Rollout)
    participant TS as TCPStore (Control Plane)
    participant R as NcclReceiver (Trainer)
    participant RD as Redis (Cleanup)

    S->>S: _episode_to_tensor_dict()
    S->>TS: Set metadata (Handle: nccl:idx:uuid)
    R->>TS: Watch/Get Handle
    R->>R: Allocate Tensors (Shapes from Metadata)
    
    rect rgb(240, 240, 240)
    Note over S,R: NCCL Data Plane
    S->>R: torch.distributed.isend(tensors)
    R->>S: torch.distributed.irecv(tensors)
    end

    R->>RD: Mark Handle as Consumed
    S->>RD: Check for Discard/Cleanup
```
Sources: `[packages/host/src/alpagym_host/conf/transport/nccl.yaml:2-8]()`, `[README.md:102-110]()`

## Implementation Details

### Configuration and Environment
The transport is configured via Hydra. Key parameters include `NCCL_SOCKET_IFNAME`, which is crucial for preventing NCCL from binding to virtual interfaces like `docker0` or `lo` in multi-node AWS/Slurm environments.

*   **`NCCL_TIMEOUT`**: Defines the budget for communicator creation and data transfer. It is read by the runtime to size Python-level timeouts [packages/host/src/alpagym_host/conf/transport/nccl.yaml:21-25]().
*   **`nccl_read_device`**: Typically set to `cpu` to ensure that tensors are staged correctly before being passed to the NCCL backend [packages/host/src/alpagym_host/conf/transport/nccl.yaml:27-27]().

### Handle Model and Rendezvous
The transport uses a specific handle string format: `nccl:<rollout_idx>:<uuid>`.
1.  **`rollout_idx`**: Identifies which rollout worker produced the data.
2.  **`uuid`**: Ensures uniqueness across episodes within the same worker.

This handle is passed through the Cosmos-RL `Packer` and `Adapter` layers. The `NcclReceiver` on the trainer side uses this handle to look up the corresponding tensor shapes in the `TCPStore` before initiating the NCCL receive call.

### Pipelining and Performance
To maximize throughput, the NCCL transport supports pipelining:
*   **Asynchronous Dispatch**: `NcclEpisodeWriter` uses non-blocking sends.
*   **Overlapping**: Rollout workers can begin simulating the next episode while the previous episode's data is still being transferred over the wire.
*   **Coexistence**: The transport is designed to run alongside the policy weight synchronization. Both use NCCL but operate on different communicators/groups to avoid blocking the trainer's gradient updates [packages/host/src/alpagym_host/conf/transport/nccl.yaml:5-8]().

## Code Entity Map

The following diagram maps the logical transport steps to the specific classes and files in the `alpagym_runtime` package.

### Transport Logic Mapping
```mermaid
graph TD
    subgraph "Rollout Worker (Sender)"
        EW["NcclEpisodeWriter"]
        TU["tensor_utils.py"]
        EW -- "converts to" --> TU
    end

    subgraph "Trainer Worker (Receiver)"
        RCV["NcclReceiver"]
        ADPT["Cosmos-RL Adapter"]
        ADPT -- "triggers" --> RCV
    end

    subgraph "Control & Coordination"
        TCP["TCPStore"]
        RED["Redis (Cleanup)"]
    end

    EW -- "Register Metadata" --> TCP
    RCV -- "Fetch Metadata" --> TCP
    EW -- "isend" --> RCV
    RCV -- "irecv" --> EW
    RCV -- "cleanup" --> RED
```
Sources: `[packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-28]()`, `[README.md:80-84]()`

## Troubleshooting NCCL Transport

### Peer-to-Peer (P2P) Issues
In many local or multi-GPU environments, NCCL may attempt to use PCIe P2P or NVLink paths that are restricted by system settings (e.g., IOMMU or PCIe ACS). This manifests as a hang during the first transfer.

*   **Diagnostic**: Run `install/check_nccl_p2p.py` to verify the topology [docs/ONBOARDING.md:158-159]().
*   **Workaround**: Set `NCCL_P2P_DISABLE=1` to force transfers through host system memory [docs/ONBOARDING.md:165-172]().

### Zombie Processes
Since NCCL and gRPC (used by AlpaSim) involve complex multi-process coordination, crashes can leave "zombie" processes holding GPU memory or network ports.
*   **Cleanup**: Use the provided scripts or manually kill processes associated with the run before restarting [docs/ONBOARDING.md:20-20]().

Sources: `[docs/ONBOARDING.md:148-172]()`

---

# Page: Policy Bundles & Model Integration

# Policy Bundles & Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugins/pyproject.toml](packages/plugins/pyproject.toml)
- [packages/plugins/src/alpagym_plugins/__init__.py](packages/plugins/src/alpagym_plugins/__init__.py)
- [packages/plugins/src/alpagym_plugins/info.py](packages/plugins/src/alpagym_plugins/info.py)
- [packages/plugins/src/alpagym_plugins/plugins.py](packages/plugins/src/alpagym_plugins/plugins.py)

</details>



The AlpaGym system uses a plugin-based architecture to decouple the core RL harness from specific model implementations and model families. This allows the framework to support diverse architectures (e.g., Qwen-based vision-language models, specialized transformer policies) without modifying the runtime or host control planes. Integration is managed through **Policy Bundles**, which package model weights, inference logic, data processing, and experiment configurations into a single distributable unit.

### Plugin Architecture Overview

The foundation of the integration system is the `PluginRegistry` [packages/plugins/src/alpagym_plugins/plugins.py:19-20](). This registry leverages Python entry points to discover and load external packages that implement the `PolicyBundle` protocol. By using the `alpagym.policy_bundles` entry-point group [packages/plugins/src/alpagym_plugins/plugins.py:58-58](), developers can register new model families that become immediately available to the `alpagym_host` and `alpagym_runtime`.

The following diagram illustrates how the `PluginRegistry` bridges the gap between the installed Python environment and the AlpaGym runtime entities.

**Plugin Discovery and Registry Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Family"]
        B["Plugin Discovery"]
    end

    subgraph "Code Entity Space"
        C["alpagym.policy_bundles (Entry Point Group)"]
        D["PluginRegistry (Class)"]
        E["metadata.EntryPoint (Object)"]
        F["alpagym_plugins.info (CLI)"]
    end

    A --> C
    B --> D
    D -->|loads| E
    F -->|queries| D
    C -.->|defines| E
```
Sources: [packages/plugins/src/alpagym_plugins/plugins.py:19-60](), [packages/plugins/src/alpagym_plugins/info.py:10-20]()

### Policy Bundle Plugin System

The plugin system ensures that the host plane can validate model checkpoints and configurations before dispatching a run, while the runtime plane can dynamically load the correct inference engine. The `alpagym-info` CLI tool [packages/plugins/src/alpagym_plugins/info.py:10-20]() provides a diagnostic utility to verify which bundles are correctly registered in the current environment.

Key components include:
*   **`PluginRegistry`**: Manages the lifecycle of plugin discovery, including duplicate detection and lazy loading of entry points [packages/plugins/src/alpagym_plugins/plugins.py:22-52]().
*   **`alpagym.policy_bundles`**: The primary entry-point group used to register a `PolicyBundle` [packages/plugins/src/alpagym_plugins/plugins.py:58-58]().
*   **`alpagym.configs`**: An auxiliary group for registering Hydra configuration plugins [packages/plugins/src/alpagym_plugins/plugins.py:59-59]().

For details on implementing the `PolicyBundle` protocol and registering new plugins, see [Plugin Registry & Bundle System](#4.1).

Sources: [packages/plugins/src/alpagym_plugins/plugins.py:1-72](), [packages/plugins/src/alpagym_plugins/info.py:1-25]()

### Alpamayo R1 Bundle

The **Alpamayo R1 Bundle** is the reference implementation of the policy bundle system. it integrates the Alpamayo model family (based on Qwen/Cosmos architectures) into AlpaGym. This bundle includes specialized inference models, data packers for the Cosmos-RL trainer, and bridge functions to patch external libraries.

The integration flow for Alpamayo R1 involves several layers of the stack, as shown below:

**Alpamayo R1 Integration Flow**
```mermaid
graph LR
    subgraph "Model Integration"
        M["AlpamayoR1InferenceModel"]
        B["bundle.py"]
        P["AlpaQwenPacker"]
    end

    subgraph "Runtime Layers"
        IE["InferenceEngine"]
        CA["Cosmos-RL Adapter"]
    end

    B -->|installs| IE
    M -->|executes in| IE
    P -->|provides data to| CA
```
Sources: [alpagym_runtime/inference/alpamayo_r1/bundle.py](), [alpagym_runtime/inference/alpamayo_r1/model.py]() (Note: File paths based on project structure described in child page scope).

Key features of the Alpamayo R1 bundle:
*   **Runtime Bridge**: Functions like `install_alpamayo_r1_runtime_bridge` that configure the inference environment [4.2]().
*   **Data Pipeline**: The `AlpaQwenPacker` and custom `collate_fn` handle the transformation of simulator observations into model-ready tokens [4.2]().
*   **Checkpoint Management**: Scripts for converting between release formats, AlpaGym internal formats, and inference-optimized formats [4.2]().

For details on the Alpamayo R1 implementation, including checkpoint conversion and data packing, see [Alpamayo R1 Bundle](#4.2).

Sources: [packages/plugins/src/alpagym_plugins/plugins.py:55-60](), [packages/plugins/pyproject.toml:12-13]()

---

# Page: Plugin Registry & Bundle System

# Plugin Registry & Bundle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugins/pyproject.toml](packages/plugins/pyproject.toml)
- [packages/plugins/src/alpagym_plugins/__init__.py](packages/plugins/src/alpagym_plugins/__init__.py)
- [packages/plugins/src/alpagym_plugins/info.py](packages/plugins/src/alpagym_plugins/info.py)
- [packages/plugins/src/alpagym_plugins/plugins.py](packages/plugins/src/alpagym_plugins/plugins.py)
- [packages/plugins/tests/test_plugins.py](packages/plugins/tests/test_plugins.py)

</details>



The Plugin Registry and Bundle System provide a decentralized mechanism for extending AlpaGym with new model families and configuration sets. By utilizing Python entry-points, the system allows external packages to register "bundles" that AlpaGym can discover and load at runtime without modifying the core codebase.

### Purpose and Scope
The primary goal of this system is to decouple the core RL harness logic from specific model implementations (e.g., Alpamayo R1). It defines a standard protocol for what constitutes a "Policy Bundle" and provides the `PluginRegistry` utility to manage these extensions.

---

### PluginRegistry Implementation

The `PluginRegistry` class in `alpagym_plugins.plugins` is the central utility for discovering installed extensions via Python's `importlib.metadata` API.

#### Key Functions and Classes
- **`PluginRegistry(group: str)`**: Manages discovery for a specific entry-point group (e.g., `alpagym.policy_bundles`) [packages/plugins/src/alpagym_plugins/plugins.py:19-24]().
- **`get_entry_points()`**: Retrieves all registered entry points for the group, enforcing a uniqueness constraint on names [packages/plugins/src/alpagym_plugins/plugins.py:27-35]().
- **`get(name: str)`**: Loads and returns the object associated with a specific plugin name, utilizing an internal `_cache` to prevent redundant imports [packages/plugins/src/alpagym_plugins/plugins.py:41-52]().
- **`PluginNotFoundError`**: A specialized exception raised when a requested plugin is missing, which helpfully lists all currently available plugins in the error message [packages/plugins/src/alpagym_plugins/plugins.py:15-16](), [packages/plugins/src/alpagym_plugins/plugins.py:46-50]().

#### Plugin Discovery Data Flow
The following diagram illustrates how the `PluginRegistry` bridges the gap between the Python environment's installed packages and the AlpaGym runtime entities.

**Diagram: Plugin Discovery to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Python Environment (Natural Language Space)"
        A["pyproject.toml [project.entry-points]"]
        B["pip install my-bundle-pkg"]
    end

    subgraph "alpagym_plugins (Code Entity Space)"
        C["PluginRegistry._group"]
        D["importlib.metadata.entry_points()"]
        E["PluginRegistry.get(name)"]
        F["PluginRegistry._cache"]
    end

    A -->|"Defines group & name"| B
    B -->|"Registered in Metadata"| D
    C -->|"Filters by group string"| D
    D -->|"Returns EntryPoint objects"| E
    E -->|"Loads object"| F
    F -->|"Returns PolicyBundle"| G["Runtime Policy Factory"]
```
Sources: [packages/plugins/src/alpagym_plugins/plugins.py:19-52](), [packages/plugins/pyproject.toml:12-13]()

---

### Entry-Point Groups

AlpaGym currently recognizes two primary entry-point groups:

| Group Name | Purpose |
| :--- | :--- |
| `alpagym.policy_bundles` | Registers `PolicyBundle` implementations that provide inference models, data packers, and training bridges. |
| `alpagym.configs` | Registers Hydra configuration plugins to extend the available experiment and model configs. |

The CLI tool `alpagym-info` (defined in `alpagym_plugins.info:main`) provides a summary of all discovered plugins across these groups [packages/plugins/src/alpagym_plugins/info.py:10-20]().

Sources: [packages/plugins/src/alpagym_plugins/plugins.py:55-60](), [packages/plugins/src/alpagym_plugins/info.py:12-16]()

---

### PolicyBundle Protocol

While the `PluginRegistry` can load any object, the `alpagym.policy_bundles` group specifically expects objects adhering to the `PolicyBundle` protocol (typically found in `model_bundle.py` or `bundle.py` within the plugin package).

A `PolicyBundle` serves as a container for:
1.  **Inference Model**: The implementation of the model architecture.
2.  **Runtime Bridges**: Functions to patch external systems (like Cosmos-RL) to work with the model.
3.  **Data Pipelines**: Model-specific packers and collators for training data.

#### Adding a New Model Family
To add a new model family, a developer must:
1.  Create a new Python package.
2.  Define a `PolicyBundle` class or factory.
3.  Register the bundle in the package's `pyproject.toml`:
    ```toml
    [project.entry-points."alpagym.policy_bundles"]
    my_new_model = "my_package.bundle:MyBundle"
    ```
4.  Install the package in the AlpaGym environment.

---

### Bundle Validation & Information

The system includes utilities to verify the integrity of the plugin ecosystem.

#### check_policy_bundles.py
This utility (typically used in CI or diagnostic contexts) iterates through all registered bundles and verifies that they can be loaded and that they satisfy the required interface. It prevents "zombie" plugins where an entry point is registered but the underlying code is broken or missing dependencies.

#### alpagym-info CLI
The `alpagym-info` command is the primary user-facing tool for inspecting the registry.

**Diagram: alpagym-info Execution Flow**
```mermaid
graph LR
    subgraph "CLI Layer"
        CMD["alpagym-info"]
    end

    subgraph "Logic Layer"
        INFO["alpagym_plugins.info.main()"]
        GET_INFO["get_plugin_info()"]
    end

    subgraph "Registry Layer"
        REG["PluginRegistry('alpagym.policy_bundles')"]
        REG2["PluginRegistry('alpagym.configs')"]
    end

    CMD --> INFO
    INFO --> GET_INFO
    GET_INFO --> REG
    GET_INFO --> REG2
    REG -->|"get_names()"| INFO
    REG2 -->|"get_names()"| INFO
    INFO -->|"Print to stdout"| STDOUT["Policy bundles: ... \n Configs: ..."]
```
Sources: [packages/plugins/src/alpagym_plugins/info.py:10-20](), [packages/plugins/src/alpagym_plugins/plugins.py:55-60]()

### Error Handling and Constraints
- **Duplicate Names**: The registry explicitly forbids multiple plugins from claiming the same name within a group. If duplicates are found, `get_entry_points()` raises a `ValueError` listing the offending names [packages/plugins/src/alpagym_plugins/plugins.py:29-34]().
- **Sorting**: To ensure deterministic behavior in logs and UI, `get_names()` and `get_entry_points()` always return results in lexicographical order [packages/plugins/src/alpagym_plugins/plugins.py:35-39]().

Sources: [packages/plugins/src/alpagym_plugins/plugins.py:63-71](), [packages/plugins/tests/test_plugins.py:38-47]()

---

# Page: Alpamayo R1 Bundle

# Alpamayo R1 Bundle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/policies/alpamayo_r1/pyproject.toml](packages/policies/alpamayo_r1/pyproject.toml)
- [packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py](packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py)
- [packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py](packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_clrl_test_run.yaml](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_clrl_test_run.yaml)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_local_2gpu_smoke.yaml](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_local_2gpu_smoke.yaml)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/policy/alpamayo_r1.yaml](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/policy/alpamayo_r1.yaml)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/constants.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/constants.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/data_utils.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/data_utils.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py)

</details>



The Alpamayo R1 Bundle is a policy plugin for AlpaGym that integrates the **Alpamayo Reasoning VLA** (Vision-Language-Action) model family. It provides the necessary bridges between the Alpamayo R1/1.5 model architecture and the AlpaGym runtime, enabling closed-loop evaluation in AlpaSim and Reinforcement Learning (RL) training via Cosmos-RL.

## Bundle Entry Point and Initialization

The bundle is registered as an entry point in the `alpagym.policy_bundles` group [packages/policies/alpamayo_r1/pyproject.toml:10-11](). The primary entry point is `get_bundle`, which returns a `PolicyBundle` protocol implementation.

### Runtime Bridge and Patching
To support the AlpaGym trainer contract, the bundle performs runtime patching of the upstream model wrappers.

*   **`install_alpamayo_r1_runtime_bridge`**: Registers the `alpamayo_reasoning_vla_expert` HuggingFace model type and the `ExpertModelCosmos` wrapper [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:17-22]().
*   **`_patch_expert_model_cosmos_bt_flatten`**: This function replaces the standard `ExpertModelCosmos.forward` with a patched version [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:27-51]().

The patched forward method performs two critical tasks:
1.  **Online Tokenization**: It rebuilds `tokenized_data` from raw `image_frames` and `camera_indices` during the trainer forward pass [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:32-39](). This allows the rollout artifacts to remain small by storing only raw pixels rather than processed VLM tokens.
2.  **Log-Prob Alignment**: It aliases the model's `logits` output (which represents CFM SDE log-probability) to `log_probs` and reshapes it from `[B, 1]` to the `[BT]` format expected by the AlpaGym trainer [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:40-45]().

Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:17-119](), [packages/policies/alpamayo_r1/pyproject.toml:10-11]()

## Inference Architecture

The `AlpamayoR1InferenceModel` serves as the interface between the `InferenceEngine` and the underlying `ExpertModelRL`.

### Data Flow: Inference Request to Model Input
The following diagram illustrates how raw observation data is transformed into the specific tensors required by the Alpamayo R1 model.

**Alpamayo R1 Inference Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt ('output the future trajectory')"]
        B["System Prompt ('You are a driving assistant...')"]
    end

    subgraph "Code Entity Space (alpagym_alpamayo_r1)"
        C["construct_user_prompt"]
        D["construct_system_prompt"]
        E["construct_image"]
        F["tokenize_for_generation"]
        G["AlpamayoR1InferenceModel.step"]
    end

    subgraph "Model Input Space (ExpertModelRL)"
        H["tokenized_data (input_ids, pixel_values)"]
        I["ego_history_xyz / ego_history_rot"]
    end

    A --> C
    B --> D
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    G --> I
```
Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-166](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py:64-126]()

### Model Loading
The bundle loads the model using `ExpertModelRL.from_pretrained` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:157-162](). It strictly enforces `bfloat16` precision [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:151-152]().

## Data Pipeline and Tokenization

The Alpamayo R1 bundle uses a specialized data pipeline to handle multi-camera inputs and streaming-aware tokens.

### AlpaQwenPacker
The `AlpaQwenPacker` (subclass of `DataPacker`) manages the conversion of rollout episodes into training samples [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:18-19]().
*   **Token Management**: It programmatically adds trajectory tokens (`<i0>` to `<iN>`) and special tokens (e.g., `<|box_start|>`) to the tokenizer [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:94-110]().
*   **Fixed-Length Padding**: It supports an optional `pad_to_fixed_length` mode, which truncates and pads every batch to exactly `policy.model_max_length` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:21-31]().

### Chat Templates and Δt Markers
The conversation is structured using `construct_image` and `construct_user_prompt` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py:77-126]().
*   **Streaming Support**: For streaming-friendly inference, the bundle uses `dt_marker` to inject plain-text `<dt NNN ms>` tokens into the prompt [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py:22-33](). These tokens represent the time delta between frames and are clamped to 999ms to ensure a fixed 8-token representation in the Qwen3-VL tokenizer [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py:10-19]().

### Collation
`qwen_collate_processed_samples` handles the batching of VLM samples [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py:67-73](). It performs **right-truncation** on the sequence dimension (`input_ids`, `labels`) to ensure the system prompt and image-placeholder tokens (the prefix) are preserved [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py:34-42]().

Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py]()

## Checkpoint Conversion Scripts

The bundle provides scripts to move models between "Release" (Inference-only) and "AlpaGym" (RL-ready) formats.

| Script | Direction | Key Transformations |
| :--- | :--- | :--- |
| `convert_release_to_alpagym_checkpoint.py` | Release → AlpaGym | Changes `model_type` to `alpamayo_reasoning_vla_expert`; generates expanded tokenizer (vocab 155697) including trajectory tokens. |
| `convert_alpagym_checkpoint_to_inference.py` | AlpaGym → Release | Rewrites `config.json` back to `alpamayo1_5` schema; un-flattens VLM tensors (moving them back under `vlm.*`). |

**Weight Key Remapping (AlpaGym to Inference)**
When converting back to the inference format, flattened VLM tensors are nested:
*   `lm_head.weight` → `vlm.lm_head.weight` [packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py:94-95]()
*   `visual.*` → `vlm.model.visual.*` [packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py:96-97]()
*   `model.*` → `vlm.model.language_model.*` [packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py:98-99]()

Sources: [packages/policies/alpamayo_r1/scripts/convert_release_to_alpagym_checkpoint.py](), [packages/policies/alpamayo_r1/scripts/convert_alpagym_checkpoint_to_inference.py]()

## Configuration

The bundle includes Hydra configuration defaults for the policy and common experiments.

### Policy Defaults (`alpamayo_r1.yaml`)
Configures the standard 4-camera setup and diffusion sampling parameters:
*   **Cameras**: `cross_left`, `front_wide`, `cross_right`, `front_tele` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/policy/alpamayo_r1.yaml:9-13]().
*   **Diffusion**: Uses the `sde` method with 5 inference steps by default [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/policy/alpamayo_r1.yaml:34-37]().
*   **Determinism**: `force_determinism: true` is enabled to mitigate intermittent NaN issues in VLM prefill [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/policy/alpamayo_r1.yaml:32]().

### Experiment Presets
*   **`alpamayo_1_5_local_2gpu_smoke.yaml`**: A lightweight config for local testing using the `local_disaggregated_2gpu` topology [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_local_2gpu_smoke.yaml:7]().
*   **`alpamayo_1_5_clrl_test_run.yaml`**: A full-scale Slurm configuration for Reinforcement Learning [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_clrl_test_run.yaml:7]().

Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/policy/alpamayo_r1.yaml](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/configs/experiment/alpamayo_1_5_clrl_test_run.yaml]()

---

# Page: AlpaSim Topology Configurations

# AlpaSim Topology Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/alpasim_configs/pyproject.toml](packages/alpasim_configs/pyproject.toml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/__init__.py](packages/alpasim_configs/src/alpagym_alpasim_configs/__init__.py)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/__init__.py](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/__init__.py)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml)

</details>



The `alpasim_configs` package provides the static configuration files required to define the resource allocation and service placement for AlpaSim within the AlpaGym environment. These configurations determine how many GPUs are assigned to specific simulation tasks (rendering, physics, etc.) and define the concurrent rollout capacity for the runtime data plane.

## Package Architecture

The `alpagym-alpasim-configs` package is structured as a Hydra configuration plugin. It registers its internal `configs` directory with the AlpaSim Wizard via entry points, allowing the Wizard to discover these topologies during the setup phase of a rollout session.

### Entry Point Registration
The package uses `setuptools` entry points to expose the YAML configurations to the AlpaSim system:
*   **Group**: `alpasim.configs` [packages/alpasim_configs/pyproject.toml:20-21]()
*   **Module**: `alpagym_alpasim_configs.configs` [packages/alpasim_configs/pyproject.toml:21-21]()

### Data Flow: Config to Service Placement
The following diagram illustrates how the YAML topology files map logical AlpaSim services to physical hardware resources.

**Topology Mapping Overview**
```mermaid
graph TD
    subgraph "YAML Configuration File"
        YAML_DEFS["defines (Cache Sizes)"]
        YAML_SRV["services (Resource Assignment)"]
        YAML_RT["runtime (Capacity Planning)"]
    end

    subgraph "AlpaSim Service Placement"
        RENDER["Renderer Service"]
        PHYS["Physics Service"]
        CTRL["Controller Service"]
        TRAFF["TrafficSim Service"]
    end

    YAML_SRV -->|"gpus: [id]"| RENDER
    YAML_SRV -->|"gpus: [id]"| PHYS
    YAML_SRV -->|"replicas_per_container"| CTRL
    YAML_RT -->|"n_concurrent_rollouts"| RENDER
    YAML_RT -->|"n_concurrent_rollouts"| PHYS
```
Sources: [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml:4-47](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:4-47]()

## Topology Variants

AlpaGym provides four standard topology configurations to support different hardware environments, ranging from single-GPU development machines to full 8-GPU nodes.

### 1. Single GPU Topologies
These configurations are designed for local development or constrained environments where only one GPU is available for the entire simulation stack.

*   **`alpagym_gpu1.yaml`**: Targets physical GPU ID 1. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml:1-52]()
*   **`alpagym_gpu_id3.yaml`**: Targets physical GPU ID 3. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml:1-52]()

| Service | GPU Assignment | Replicas | Concurrent Rollouts | Total Capacity |
| :--- | :--- | :--- | :--- | :--- |
| `renderer` | `[1]` or `[3]` | 1 | 4 | 4 |
| `physics` | `[1]` or `[3]` | 1 | 4 | 4 |
| `controller` | `null` (CPU) | 2 | 2 | 4 |
| `trafficsim` | `[1]` or `[3]` | 1 | N/A | `skip: true` |

Sources: [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml:8-51](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml:8-51]()

### 2. Multi-GPU Topologies
These configurations are optimized for high-throughput training on multi-GPU nodes (e.g., DGX).

*   **`alpagym_4gpu.yaml`**: Assigns physical GPUs 4, 5, 6, and 7 to AlpaSim. This is typically used in split-node scenarios where the policy/inference engine occupies the first 4 GPUs. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml:2-20]()
*   **`alpagym_8gpu.yaml`**: Assigns all 8 GPUs (0-7) to AlpaSim. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:2-20]()

| Configuration | Renderer GPUs | Physics GPUs | Controller Replicas | Total Capacity |
| :--- | :--- | :--- | :--- | :--- |
| **4-GPU** | `[4, 5, 6, 7]` | `[4, 5, 6, 7]` | 6 | 12 |
| **8-GPU** | `[0-7]` | `[0-7]` | 12 | 24 |

Sources: [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml:30-47](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:30-47]()

## Configuration Schema Detail

The YAML files are structured into three primary blocks that the AlpaSim Wizard parses:

### `defines`
Sets global parameters for the simulation engine.
*   `nre_cache_size`: Set to 16 across all topologies to manage memory for the Neural Rendering Engine. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:5-5]()
*   `physics_cache_size`: Set to 16 to manage state caching for physics steps. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:6-6]()

### `services`
Defines the deployment of the gRPC microservices.
*   `renderer` & `physics`: Assigned specific GPU IDs. `OMP_NUM_THREADS=1` is set to prevent CPU oversubscription. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:9-21]()
*   `controller`: A CPU-bound service. The number of `replicas_per_container` is scaled based on the total GPU count to ensure the controller doesn't become a bottleneck for the renderers. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:22-25]()
*   `driver`: Set to `null` or configured with `external_dynamic` in AlpaGym runs, as the AlpaGym `EgodriverService` takes over vehicle control. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml:16-18]()

### `runtime`
Calculates the effective throughput of the system.
*   **Capacity Formula**: `Total Capacity = nr_gpus * replicas_per_container * n_concurrent_rollouts`. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:33-33]()
*   **`endpoints`**: Specifies whether a service is active (`skip: false`) or bypassed (`skip: true`). In all AlpaGym topologies, `trafficsim` is currently skipped. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:45-46]()

**Entity Association: Config to Runtime Capacity**
```mermaid
classDiagram
    class TopologyYAML {
        +defines.nre_cache_size
        +services.renderer.gpus
        +services.controller.replicas_per_container
        +runtime.endpoints.renderer.n_concurrent_rollouts
    }
    class AlpaSimWizard {
        +discover_configs()
        +launch_services()
    }
    class RuntimeCapacity {
        +total_slots
    }

    TopologyYAML --|> AlpaSimWizard : "Loaded via alpasim.configs entrypoint"
    AlpaSimWizard --|> RuntimeCapacity : "Calculates capacity via Formula"
```
Sources: [packages/alpasim_configs/pyproject.toml:20-21](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:33-40]()

---

# Page: Performance Instrumentation

# Performance Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/config.py](packages/host/src/alpagym_host/config.py)

</details>



The `alpagym.perf` package provides a high-performance, low-overhead instrumentation suite designed for distributed RL training. It supports hierarchical timing via scopes, point-in-time markers, and asynchronous resource monitoring (CPU/GPU). The system is designed to minimize interference with the simulation and inference loops by using nanosecond-resolution counters and a background flushing mechanism.

### System Overview

The instrumentation system is centered around a global `PerfStore` that aggregates samples from various instrumentation primitives. It is governed by a `PerfConfig` that controls sampling rates, resource collection, and I/O behavior.

#### Data Flow and Component Interaction

The following diagram illustrates how performance data flows from the instrumentation calls to the final JSON artifacts.

**Performance Data Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instrumentation Call"]
        B["In-Memory Buffer"]
        C["Background Worker"]
        D["JSON Artifact"]
    end

    subgraph "Code Entity Space"
        A -->|measure_perf| E["perf.store.PerfStore"]
        A -->|timed_scope| F["perf.scope.PerfScope"]
        A -->|record_perf_marker| G["perf.marker.PerfMarker"]
        
        F -->|__exit__| E
        G --> E
        
        E -->|flush| H["perf.monitor.PerfMonitor"]
        H -->|JSON Serialization| I["perf_dir/rank_*.json"]
    end

    E -.->|Configured by| J["PerfConfig"]
    H -.->|Polls| K["psutil / pynvml"]
```
Sources: [packages/runtime/src/alpagym_runtime/perf/store.py:1-50](), [packages/runtime/src/alpagym_runtime/perf/monitor.py:1-40](), [packages/host/src/alpagym_host/config.py:32-76]()

---

### Public API

The `alpagym.perf` package exposes a simplified API for developers to instrument code without managing internal state.

| Function | Description |
| :--- | :--- |
| `initialize_perf(config, rank)` | Global entry point to configure the instrumentation engine and start the background monitor. |
| `measure_perf(key, value)` | Records a scalar value (e.g., a counter or custom metric) to the store. |
| `timed_scope(name)` | A context manager that records the wall-clock duration of a code block. |
| `record_perf_marker(name)` | Records a point-in-time timestamp for event sequencing. |

#### Usage Examples
- **Timing a block:**
  ```python
  with timed_scope("inference_forward"):
      output = model(input)
  ```
- **Recording a metric:**
  ```python
  measure_perf("batch_size", len(input))
  ```

Sources: [packages/runtime/src/alpagym_runtime/perf/__init__.py:1-20](), [packages/runtime/src/alpagym_runtime/perf/scope.py:1-30]()

---

### Internal Implementation

#### PerfStore and Sampling
The `PerfStore` maintains multiple time-series buffers. To reduce overhead, it implements a `sample_every_n` logic [packages/host/src/alpagym_host/config.py:43-43](). If instrumentation is disabled via `PerfConfig.enabled = False`, the public API calls return immediately, avoiding calls to `time.perf_counter_ns()` [packages/host/src/alpagym_host/config.py:35-40]().

#### PerfMonitor (Background Thread)
The `PerfMonitor` runs as a daemon thread. Its responsibilities include:
1. **Resource Sampling:** Periodically polling CPU usage via `psutil` and GPU utilization/memory via `pynvml` [packages/host/src/alpagym_host/config.py:48-49]().
2. **Periodic Flushing:** Periodically serializing the `PerfStore` buffers to disk as JSON files to prevent memory bloat during long-running experiments [packages/host/src/alpagym_host/config.py:46-47]().

**Class Relationships**
```mermaid
classDiagram
    class PerfStore {
        +dict series
        +add_sample(key, value)
        +get_all_series()
    }
    class PerfMonitor {
        +PerfStore store
        +Thread monitor_thread
        +run()
        +flush_to_disk()
    }
    class PerfScope {
        +str name
        +int start_ns
        +__enter__()
        +__exit__()
    }
    PerfMonitor --> PerfStore : manages
    PerfScope ..> PerfStore : records to
```
Sources: [packages/runtime/src/alpagym_runtime/perf/store.py:10-30](), [packages/runtime/src/alpagym_runtime/perf/monitor.py:15-55]()

---

### Artifact Contract and Analysis

Performance data is stored in the run directory defined by `ArtifactPaths.perf_dir` [packages/host/src/alpagym_host/config.py:29-29]().

#### JSON Schema
Each rank produces a JSON file containing:
- **Metadata:** Rank ID, hostname, and start timestamp.
- **Series:** A dictionary where keys are metric names (e.g., `scope:inference_forward`) and values are lists of `[timestamp_ns, value]` pairs.
- **Markers:** A list of `[timestamp_ns, marker_name]` pairs.

#### Offline Analysis CLI
The `alpagym_perf` CLI (defined in the `runtime` package) provides tools to process these artifacts. It can:
1. **Aggregate:** Combine JSON files from multiple ranks into a single summary.
2. **Visualize:** Generate flame graphs from `PerfScope` data or timeline plots showing GPU utilization relative to simulation ticks.
3. **Statistics:** Calculate mean, P95, and P99 latencies for critical paths like `alpasim_step` and `inference_batch_wait`.

Sources: [packages/host/src/alpagym_host/config.py:15-30](), [packages/runtime/src/alpagym_runtime/perf/monitor.py:60-80]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [packages/host/src/alpagym_host/tests/conftest.py](packages/host/src/alpagym_host/tests/conftest.py)

</details>



The AlpaGym testing infrastructure is designed to validate the two primary planes of the system: the **Host Control Plane** (`alpagym_host`) and the **Runtime Data Plane** (`alpagym_runtime`). The test suite is organized into package-specific test directories and is governed by a global CI gating strategy to manage execution in multi-project environments.

### CI Gating & Execution Strategy

AlpaGym utilizes a specific gating mechanism in its root `conftest.py` to prevent accidental execution of the full suite during generic CI runs unless explicitly requested. This is controlled via the `RUN_ALPAGYM_TESTS` environment variable and path-based filtering.

*   **Global Skip Logic**: The `pytest_ignore_collect` function [conftest.py:10-18]() checks if the `CI` environment variable is set. If so, it ignores files under `projects/alpagym` unless `RUN_ALPAGYM_TESTS` is set to `"1"`.
*   **Explicit Requests**: Tests will still run if a developer explicitly points `pytest` at an AlpaGym-specific path [conftest.py:21-30](), even if the environment variable is missing.
*   **Path Identification**: The system identifies AlpaGym-related code by checking if the file path contains the `projects/alpagym` hierarchy [conftest.py:33-39]().

### Test Suite Organization

The infrastructure is split across the two main packages, each containing a `tests/` directory with localized `conftest.py` helpers.

#### High-Level Test Mapping

| Category | Package | Key Focus Areas |
| :--- | :--- | :--- |
| **Host Tests** | `alpagym_host` | CLI, Hydra configuration, Slurm submission, and workspace orchestration. |
| **Runtime Tests** | `alpagym_runtime` | gRPC drivers, inference engines, reward computation, and transport round-trips. |

### System Integration & Code Mapping

The following diagram illustrates how the testing infrastructure interacts with the codebase entities to ensure environment consistency, such as pinning external simulator dependencies.

**Testing Dependency Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CI Environment"]
        B["Workspace Config"]
        C["Dependency Pinning"]
    end

    subgraph "Code Entity Space"
        D["conftest.py"]
        E["pytest_ignore_collect()"]
        F["pinned_alpasim_repo_ref()"]
        G["pyproject.toml"]
    end

    A --> E
    D -- "governs" --> E
    B -- "contains" --> G
    F -- "parses" --> G
    C -- "verified by" --> F
```
Sources: [conftest.py:10-18](), [packages/host/src/alpagym_host/tests/conftest.py:10-15]()

### Component-Level Coverage

#### Host Package Tests
The host tests validate the management of the run lifecycle and the configuration system. This includes verifying that the `alpagym` CLI correctly interprets Hydra overrides and that Slurm job scripts are generated with the expected resource allocations. A critical helper in this suite is `pinned_alpasim_repo_ref`, which ensures that tests are running against the version of AlpaSim defined in the workspace `pyproject.toml` [packages/host/src/alpagym_host/tests/conftest.py:10-14]().

For details, see [Host Package Tests](#7.1).

#### Runtime Package Tests
The runtime tests focus on the high-frequency data loop. This includes unit tests for `tensor_utils`, integration tests for the `InferenceEngine` batching logic, and round-trip validation for both Disk and NCCL transport implementations. These tests ensure that observations from the simulator are correctly processed by the policy and that rewards are accurately calculated before being transmitted back to the trainer.

For details, see [Runtime Package Tests](#7.2).

### Workspace-to-Test Association

The testing infrastructure relies on the physical layout of the workspace to determine scope and resolve dependencies.

**Workspace Path Logic**
```mermaid
graph LR
    subgraph "Filesystem Hierarchy"
        ROOT["/"]
        PROJ["projects/"]
        AG["alpagym/"]
        HOST["packages/host/"]
        RUN["packages/runtime/"]
    end

    subgraph "Test Logic Entities"
        PATH["_path_points_to_alpagym()"]
        REF["pinned_alpasim_repo_ref()"]
    end

    AG -- "Matched by" --> PATH
    ROOT -- "Parent 5 of Host Tests" --> REF
```
Sources: [conftest.py:33-39](), [packages/host/src/alpagym_host/tests/conftest.py:12-14]()

---
**Sources:**
- [conftest.py:1-40]()
- [packages/host/src/alpagym_host/tests/conftest.py:1-15]()

---

# Page: Host Package Tests

# Host Package Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/src/alpagym_host/tests/conftest.py](packages/host/src/alpagym_host/tests/conftest.py)
- [packages/host/src/alpagym_host/tests/test_alpasim_config_plugin.py](packages/host/src/alpagym_host/tests/test_alpasim_config_plugin.py)
- [packages/host/src/alpagym_host/tests/test_alpasim_dependency.py](packages/host/src/alpagym_host/tests/test_alpasim_dependency.py)
- [packages/host/src/alpagym_host/tests/test_alpasim_wizard.py](packages/host/src/alpagym_host/tests/test_alpasim_wizard.py)
- [packages/host/src/alpagym_host/tests/test_alpasim_wizard_e2e.py](packages/host/src/alpagym_host/tests/test_alpasim_wizard_e2e.py)
- [packages/host/src/alpagym_host/tests/test_cli.py](packages/host/src/alpagym_host/tests/test_cli.py)
- [packages/host/src/alpagym_host/tests/test_config.py](packages/host/src/alpagym_host/tests/test_config.py)
- [packages/host/src/alpagym_host/tests/test_deploy_local.py](packages/host/src/alpagym_host/tests/test_deploy_local.py)
- [packages/host/src/alpagym_host/tests/test_endpoint_registry.py](packages/host/src/alpagym_host/tests/test_endpoint_registry.py)
- [packages/host/src/alpagym_host/tests/test_huggingface_validation.py](packages/host/src/alpagym_host/tests/test_huggingface_validation.py)
- [packages/host/src/alpagym_host/tests/test_hydra_config_discovery.py](packages/host/src/alpagym_host/tests/test_hydra_config_discovery.py)
- [packages/host/src/alpagym_host/tests/test_log_organizer.py](packages/host/src/alpagym_host/tests/test_log_organizer.py)
- [packages/host/src/alpagym_host/tests/test_run_lifecycle.py](packages/host/src/alpagym_host/tests/test_run_lifecycle.py)
- [packages/host/src/alpagym_host/tests/test_run_topology.py](packages/host/src/alpagym_host/tests/test_run_topology.py)
- [packages/host/src/alpagym_host/tests/test_slurm.py](packages/host/src/alpagym_host/tests/test_slurm.py)
- [packages/host/src/alpagym_host/tests/test_slurm_launch.py](packages/host/src/alpagym_host/tests/test_slurm_launch.py)
- [packages/host/src/alpagym_host/tests/test_transport_config.py](packages/host/src/alpagym_host/tests/test_transport_config.py)
- [packages/host/src/alpagym_host/tests/test_transport_env.py](packages/host/src/alpagym_host/tests/test_transport_env.py)

</details>



The `alpagym_host` test suite validates the control plane logic responsible for configuration composition, AlpaSim dependency management, Slurm job generation, and the coordination of the AlpaSim Wizard. These tests ensure that the handoff between the host (control plane) and the runtime (data plane) is robust and correctly configured across local and distributed environments.

## Core Test Categories

### Configuration & Validation
Tests in `test_cli.py` and `test_config.py` verify the Hydra-based configuration system. They ensure that topology presets correctly override defaults and that the `validate_run_config` function catches invalid combinations (e.g., NCCL transport with colocated mode) before execution begins.

*   **Topology Overrides**: Validates that selecting a preset like `slurm_full_node_1_3_4` correctly sets `cosmos.mode` to `disaggregated` and configures the appropriate AlpaSim GPU count [packages/host/src/alpagym_host/tests/test_cli.py:21-36]().
*   **Handoff Artifacts**: Verifies that `write_run_artifacts` produces valid YAML and TOML files that the runtime can ingest, ensuring round-trip consistency of parameters like GRPO clip ratios and model paths [packages/host/src/alpagym_host/tests/test_config.py:29-109]().
*   **Slurm Path Validation**: Ensures that all paths (models, cache, run root) are visible under identity mounts in Slurm containers to prevent runtime file-not-found errors [packages/host/src/alpagym_host/tests/test_cli.py:38-51]().

### AlpaSim Dependency & Wizard Lifecycle
The host manages AlpaSim as an external dependency. `test_alpasim_dependency.py` focuses on the content-addressed caching mechanism, while `test_alpasim_wizard.py` covers the process management of the simulator.

*   **Atomic Checkouts**: `resolve_alpasim_checkout` is tested for thread-safety. If multiple runs attempt to clone the same AlpaSim commit simultaneously, the system uses an atomic `os.replace` to ensure only one intact checkout is published [packages/host/src/alpagym_host/tests/test_alpasim_dependency.py:108-163]().
*   **Process Group Cleanup**: Tests confirm that `start_wizard` launches the simulator in a new process group (`start_new_session=True`) so that `ensure_process_terminated` can kill the entire tree (including Docker Compose) via `os.killpg` [packages/host/src/alpagym_host/tests/test_alpasim_wizard.py:90-149]().
*   **Environment Scrubbing**: Validates that internal AlpaGym `uv` environment variables (like `UV_PROJECT_ENVIRONMENT`) are stripped before launching the Wizard to prevent them from leaking into the simulator's virtual environment [packages/host/src/alpagym_host/tests/test_alpasim_wizard.py:151-187]().

### Topology & Endpoint Registry
The `FileTopologyRegistry` is the bridge that allows disaggregated components (Simulator, Policy, Rollout) to find each other.

*   **Load Balancing**: `test_endpoint_registry.py` verifies that `acquire_alpasim_runtime` correctly balances driver assignments across multiple available AlpaSim runtimes [packages/host/src/alpagym_host/tests/test_endpoint_registry.py:12-28]().
*   **Rendezvous Polling**: Confirms that `read_nccl_master` correctly blocks and polls until the master node publishes its endpoint, facilitating synchronized startup in Slurm clusters [packages/host/src/alpagym_host/tests/test_endpoint_registry.py:44-60]().

## System Interaction Diagrams

### AlpaSim Checkout & Cache Flow
This diagram maps the `resolve_alpasim_checkout` logic to the physical filesystem operations and Git commands.

| System Name | Code Entity |
| :--- | :--- |
| **Cache Key** | `_content_key(repo_url, commit)` |
| **Resolver** | `resolve_alpasim_checkout()` |
| **Publisher** | `os.replace(src, dst)` |

**AlpaSim Dependency Resolution Logic**
```mermaid
sequenceDiagram
    participant H as alpagym_host
    participant FS as FileSystem (XDG_CACHE_HOME)
    participant G as Git/UV

    H->>H: Generate Key via _content_key()
    H->>FS: Check if [key] exists
    alt Cache Miss
        H->>FS: Create private temp build dir
        H->>G: git clone && git checkout [commit]
        H->>G: uv run compile-protos
        H->>G: uv sync --no-editable
        H->>FS: Atomic os.replace(temp, [key])
    else Cache Hit
        H->>FS: Return existing path
    end
    H-->>H: Return Path to Checkout
```
Sources: [packages/host/src/alpagym_host/tests/test_alpasim_dependency.py:18-46](), [packages/host/src/alpagym_host/tests/test_alpasim_dependency.py:108-158]()

### Wizard Launch & Handoff
This diagram illustrates how the Host CLI initializes the simulation environment and waits for the data plane to become ready.

| System Name | Code Entity |
| :--- | :--- |
| **Wizard CLI** | `alpasim_wizard` (module) |
| **Endpoint File** | `generated-runtime-server.yaml` |
| **Handoff Logic** | `wait_for_runtime_ready()` |

**Wizard Startup Sequence**
```mermaid
graph TD
    subgraph "Host Control Plane"
        A["alpagym_host.cli"] --> B["_build_wizard_command()"]
        B --> C["start_wizard()"]
        C --> D["subprocess.Popen(start_new_session=True)"]
    end

    subgraph "AlpaSim Wizard Process"
        D --> E["Initialize Services"]
        E --> F["Write generated-runtime-server.yaml"]
    end

    subgraph "Handoff Detection"
        G["wait_for_runtime_ready()"] -- "Polls" --> F
        F -- "Partial Write" --> H["_read_runtime_endpoint() returns None"]
        F -- "Valid YAML" --> I["_read_runtime_endpoint() returns Endpoint"]
    end
```
Sources: [packages/host/src/alpagym_host/tests/test_alpasim_wizard.py:45-71](), [packages/host/src/alpagym_host/tests/test_alpasim_wizard.py:108-118](), [packages/host/src/alpagym_host/tests/test_alpasim_wizard.py:189-200]()

## Specialized Test Modules

| Module | Purpose | Key Symbols |
| :--- | :--- | :--- |
| `test_log_organizer` | Validates symlinking of timestamped Cosmos logs into role-based folders. | `link_role_logs` |
| `test_huggingface_validation` | Ensures HF tokens are present and have access to the NuRec dataset. | `validate_huggingface_access` |
| `test_hydra_config_discovery` | Checks for provider name collisions and duplicate config files in the search path. | `AlpagymConfigDiscoveryPlugin` |
| `test_alpasim_config_plugin` | Verifies that the `alpasim_configs` package is registered as a Hydra entry point. | `alpasim.configs` |
| `test_alpasim_wizard_e2e` | Performs a full end-to-end run of the CLI with a real AlpaSim rollout (gated). | `test_host_runs_real_alpasim_rollout` |

### Log Organization
The `link_role_logs` function is tested for idempotency and relative pathing. It ensures that even if a rollout worker starts late, its logs are eventually linked into the `rollout/` subdirectory [packages/host/src/alpagym_host/tests/test_log_organizer.py:15-67]().

### Configuration Discovery
The `AlpagymConfigDiscoveryPlugin` includes a custom detector to prevent multiple plugins from providing the same configuration file (e.g., two plugins both trying to define `deploy/cluster.yaml`), which would lead to non-deterministic composition [packages/host/src/alpagym_host/tests/test_hydra_config_discovery.py:36-48]().

Sources: [packages/host/src/alpagym_host/tests/test_log_organizer.py:1-67](), [packages/host/src/alpagym_host/tests/test_hydra_config_discovery.py:10-58](), [packages/host/src/alpagym_host/tests/test_huggingface_validation.py:13-42](), [packages/host/src/alpagym_host/tests/test_alpasim_config_plugin.py:9-18]()

---

# Page: Runtime Package Tests

# Runtime Package Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [packages/plugins/tests/test_plugins.py](packages/plugins/tests/test_plugins.py)

</details>



The `packages/runtime` test suite validates the data plane components of AlpaGym, ensuring high-fidelity interaction between the simulator, the inference engine, and the transport layers. These tests cover the full lifecycle of an episode rollout, from gRPC communication with AlpaSim to the final serialization of tensors for training consumption.

## Test Infrastructure & CI Integration

AlpaGym tests are integrated into the root project's pytest configuration. By default, these tests are skipped in generic CI runs to prevent resource contention unless specifically requested via environment variables or explicit path invocation.

- **Selective Execution**: The `pytest_ignore_collect` function in `conftest.py` ensures that AlpaGym tests only run if `RUN_ALPAGYM_TESTS=1` is set or if the test path is explicitly targeted [conftest.py:10-18]().
- **Path Validation**: The utility `_path_points_to_alpagym` identifies tests residing within the `projects/alpagym` directory structure to apply these filtering rules [conftest.py:33-39]().

Sources: [conftest.py:1-40]()

---

## Core Runtime Test Modules

### Transport Disk Round-Trip Tests
These tests validate the `DiskEpisodeWriter` and the integrity of the JSON artifact schema. They ensure that complex nested structures, such as `replay_data` and `model_extra` (containing model-specific logits or hidden states), can be serialized to disk and reconstructed without data loss.
- **Key Verification**: Ensures the `_episode_to_artifact_dict` mapping correctly handles NumPy arrays and PyTorch tensors during the conversion to JSON-compatible formats.

### Tensor Utilities Tests
Validates the low-level tensor manipulation functions used throughout the runtime. This includes:
- **Batching/Unbatching**: Testing the transition between `ModelInput` and `BatchedModelInput`.
- **Type Conversion**: Verification of the `proto_conversion.py` logic that translates between gRPC protobuf messages and internal tensor representations.

### Replay & Determinism Tests
Focuses on the reproducibility of trajectories.
- **Trajectory Selection**: Tests the logic within the `InferenceEngine` that selects specific trajectories based on policy outputs.
- **Seed Consistency**: Ensures that the `alpasim_driver` respects global and local seeds to produce deterministic simulation results across multiple runs.

### Inference Engine & Policy Tests
These tests verify the asynchronous batching thread and the `AlpamayoPolicy` lifecycle.
- **Batching Logic**: Validates that the `InferenceEngine` correctly groups requests from multiple `StreamingRolloutWorker` instances.
- **Policy Factory**: Tests the instantiation of policies via the `PluginRegistry` to ensure that model-specific bundles (like Alpamayo R1) are correctly loaded [packages/plugins/tests/test_plugins.py:18-30]().

### Episode Runner & AlpaSim Driver Tests
Tests the orchestration layer responsible for managing the simulation loop.
- **gRPC Boundary**: Mocks the `EgodriverService` to test the `TickBuffer` and the `start_session` / `drive_ticks` / `close_session` sequence.
- **Retry Logic**: Validates the `StreamingRolloutWorker` priority-queue-based simulate pool and its ability to handle payload retries within the defined budget.

### Reward System Tests
Verifies the `RewardConfig` dispatcher and individual reward terms.
- **Metric Computation**: Tests `distance_to_gt` and other metric-based reward terms against known trajectories.
- **Stamping**: Ensures that rewards are correctly calculated and appended to the `EpisodeOutput` before being handed off to the transport layer.

### NCCL Transport Tests
The most complex part of the test suite, requiring a multi-process environment.
- **Rendezvous Protocol**: Tests the `TCPStore` control plane setup and the `NcclReceiver` / `NcclEpisodeWriter` handshake.
- **Pipelining**: Validates that tensor data is correctly streamed over the NCCL data plane while maintaining synchronization with the training process.

---

## Plugin System Validation

The plugin system, which manages policy bundles and configurations, is validated to ensure that external models can be seamlessly integrated into the runtime.

### Plugin Registry Contract
The `test_plugins.py` module ensures that the `PluginRegistry` behaves predictably when discovering entry points.

| Test Case | Description | File Reference |
| :--- | :--- | :--- |
| `test_package_init_is_doc_only` | Confirms the root package does not leak internal registry APIs. | [packages/plugins/tests/test_plugins.py:9-16]() |
| `test_get_missing_raises` | Verifies that requesting a non-existent plugin returns a list of available alternatives. | [packages/plugins/tests/test_plugins.py:18-30]() |
| `test_get_names_is_sorted` | Ensures deterministic ordering of discovered plugins. | [packages/plugins/tests/test_plugins.py:32-35]() |
| `test_duplicate_entry_points` | Validates that naming collisions in `alpagym.policy_bundles` are caught early. | [packages/plugins/tests/test_plugins.py:38-47]() |

### Data Flow: Plugin Discovery to Runtime
The following diagram illustrates how the test suite verifies the path from a registered entry point to an active runtime component.

**Plugin Discovery and Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Policy Bundle Definition"]
        B["Registry Search"]
        C["Error Handling"]
    end

    subgraph "Code Entity Space"
        A1["metadata.EntryPoint(name='known_bundle')"]
        B1["PluginRegistry.get('known_bundle')"]
        C1["PluginNotFoundError"]
        D1["alpagym.policy_bundles"]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 -- "registered in" --> D1
    B1 -- "queries" --> D1
    B1 -- "if missing raises" --> C1
    B1 -- "returns" --> E1["PolicyBundle Protocol Object"]
```
Sources: [packages/plugins/tests/test_plugins.py:1-48]()

---

## Runtime Data Flow Validation

Testing the runtime requires verifying the handoff between the `EpisodeRunner` and the `Transport` layer.

**Episode Serialization and Transport Round-trip**
```mermaid
graph LR
    subgraph "Runtime Logic"
        ER["StreamingRolloutWorker"]
        EO["EpisodeOutput"]
        REW["Reward System"]
    end

    subgraph "Transport Implementation"
        DW["DiskEpisodeWriter"]
        NW["NcclEpisodeWriter"]
        JSON["_episode_to_artifact_dict"]
    end

    ER -- "generates" --> EO
    EO -- "processed by" --> REW
    REW -- "stamped output" --> DW
    REW -- "stamped output" --> NW
    DW -- "serializes via" --> JSON
    NW -- "transmits via" --> NCCL["NCCL Tensor Data Plane"]
```
Sources: [conftest.py:10-30](), [packages/plugins/tests/test_plugins.py:20-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ONBOARDING.md](docs/ONBOARDING.md)
- [packages/host/src/alpagym_host/config.py](packages/host/src/alpagym_host/config.py)
- [packages/host/src/alpagym_host/endpoint_registry.py](packages/host/src/alpagym_host/endpoint_registry.py)
- [packages/plugins/src/alpagym_plugins/plugins.py](packages/plugins/src/alpagym_plugins/plugins.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py)

</details>



This page provides a technical reference for the domain-specific terminology, architectural concepts, and abbreviations used within the AlpaGym codebase.

## Core Concepts & Roles

### Host Control Plane
The `alpagym_host` package manages the lifecycle of a run before and after the heavy ML workload. It handles Hydra configuration, AlpaSim simulator bring-up, and Slurm job submission.
*   **File Pointer:** [packages/host/src/alpagym_host/config.py:1-12]()
*   **Key Class:** `RunConfig` (The root Hydra configuration object).

### Runtime Data Plane
The `alpagym_runtime` package contains the performance-critical loops that run on GPUs. This includes the gRPC server for AlpaSim, the inference engine, and the Cosmos-RL adapters.
*   **File Pointer:** [README.md:79-84]()

### AlpaSim
The external simulator providing the physics, rendering, and traffic simulation for autonomous driving. AlpaGym communicates with it via gRPC.
*   **File Pointer:** [README.md:8-9]()

### Cosmos-RL
The orchestration framework (external) used by AlpaGym to manage distributed rollout workers and trainers. AlpaGym provides "Adapters" to wire its internal logic into Cosmos-RL.
*   **File Pointer:** [README.md:10-13]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Artifacts** | Files persisted during a run (episodes, metrics, logs, model exports). | [packages/host/src/alpagym_host/config.py:16-29]() |
| **BT-Flatten** | A process in the trainer where Batch (B) and Time (T) dimensions are collapsed for optimization. | [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:27-45]() |
| **CFM SDE** | Continuous Flow Matching Stochastic Differential Equation; the generative approach used by Alpamayo models. | [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:68-71]() |
| **Egodriver** | The gRPC service in AlpaGym that receives observations from AlpaSim and returns trajectories. | [packages/host/src/alpagym_host/endpoint_registry.py:69-74]() |
| **Last Component** | A configuration knob determining the final token in a prompt (e.g., `traj_future` or `cot`). | [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:48-55]() |
| **NuRec** | The dataset format used by AlpaSim for recorded driving scenes. | [docs/ONBOARDING.md:27-29]() |
| **TCPStore** | The NCCL/Torch distributed control plane used for rendezvous between workers. | [packages/host/src/alpagym_host/endpoint_registry.py:54-56]() |
| **Wizard** | The AlpaSim launcher utility that manages simulator containers and endpoints. | [README.md:99-99]() |

---

## System Entities to Code Mapping

The following diagrams bridge the gap between high-level system concepts and the specific Python classes and registry mechanisms that implement them.

### Policy and Inference Architecture
This diagram shows how a `PolicyBundle` is resolved and transformed into a running `InferenceModel` within the runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Driving Policy"]
        B["Model Weights"]
        C["Sampling Logic"]
    end

    subgraph "Code Entity Space"
        D["PluginRegistry('alpagym.policy_bundles')"]
        E["PolicyBundle (Protocol)"]
        F["AlpamayoR1InferenceModel"]
        G["SamplingParamsConfig"]
    end

    A --> D
    D -- "loads" --> E
    E -- "builds" --> F
    B -- "path in" --> G
    C -- "defined by" --> G
    G -- "passed to" --> F
```
**Sources:** [packages/plugins/src/alpagym_plugins/plugins.py:19-25](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-150](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:30-38]()

### Network & Topology Discovery
This diagram illustrates how disparate processes (Host, AlpaSim, and Runtime) find each other using the `FileTopologyRegistry`.

```mermaid
graph LR
    subgraph "External Systems"
        AS["AlpaSim Runtime"]
    end

    subgraph "Host Control Plane"
        HCLI["alpagym_host.cli"]
        FTR["FileTopologyRegistry"]
    end

    subgraph "Runtime Data Plane"
        ED["EgodriverService"]
        RW["Rollout Worker"]
    end

    HCLI -- "publishes" --> FTR
    AS -- "registers at" --> FTR
    FTR -- "publish_alpasim_runtime()" --> AS
    ED -- "publish_driver()" --> FTR
    RW -- "read_nccl_master()" --> FTR
    RW -- "acquire_alpasim_runtime()" --> FTR
```
**Sources:** [packages/host/src/alpagym_host/endpoint_registry.py:50-56](), [packages/host/src/alpagym_host/endpoint_registry.py:62-68](), [packages/host/src/alpagym_host/endpoint_registry.py:149-155]()

---

## Configuration & Performance Terminology

### Performance Instrumentation
The performance system uses specific "knobs" defined in the `PerfConfig` class.
*   **`sample_every_n`**: Frequency of metric collection.
*   **`flush_interval_s`**: Time between writing metrics to disk.
*   **`max_samples_per_series`**: Memory limit for in-flight metrics.
*   **File Pointer:** [packages/host/src/alpagym_host/config.py:33-50]()

### Inference & Sampling
*   **`TrajectorySelectorKind`**: Strategy for picking one trajectory from a batch (e.g., `identity`, `closest_to_previous`). [packages/host/src/alpagym_host/config.py:119-125]()
*   **`force_determinism`**: When true, forces row-by-row execution with specific seeds to ensure reproducible outputs. [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:108-118]()
*   **`retry_on_nonfinite`**: A safety mechanism for VLMs that intermittently produce NaN values. [packages/host/src/alpagym_host/config.py:112-116]()

**Sources:** [packages/host/src/alpagym_host/config.py:33-125](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:108-118]()