<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 1 AlpaGym Overview · fetched 2026-12-07 -->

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

