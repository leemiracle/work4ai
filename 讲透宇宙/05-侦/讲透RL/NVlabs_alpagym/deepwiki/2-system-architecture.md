<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 2 System Architecture · fetched 2026-12-07 -->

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

