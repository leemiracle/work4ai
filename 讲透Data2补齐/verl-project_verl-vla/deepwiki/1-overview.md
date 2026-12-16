<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/_static/images/architecture.excalidraw](docs/_static/images/architecture.excalidraw)
- [docs/_static/images/architecture.png](docs/_static/images/architecture.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/framework-overview/architecture.md](docs/framework-overview/architecture.md)
- [docs/framework-overview/index.md](docs/framework-overview/index.md)
- [docs/framework-overview/model-integration.md](docs/framework-overview/model-integration.md)
- [docs/framework-overview/resource-and-configuration.md](docs/framework-overview/resource-and-configuration.md)
- [docs/framework-overview/train-cluster.md](docs/framework-overview/train-cluster.md)
- [docs/framework-overview/workflows-and-trainers.md](docs/framework-overview/workflows-and-trainers.md)
- [docs/index.md](docs/index.md)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [docs/troubleshooting/simulators/libero/index.md](docs/troubleshooting/simulators/libero/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/compile_tracked_python.py](scripts/compile_tracked_python.py)
- [scripts/patch_robosuite_egl.py](scripts/patch_robosuite_egl.py)
- [tests/special_sanity/check_wheel.py](tests/special_sanity/check_wheel.py)
- [tests/special_sanity/test_config_docs.py](tests/special_sanity/test_config_docs.py)
- [tests/workers/rollout/test_weight_sync.py](tests/workers/rollout/test_weight_sync.py)

</details>



`verl-vla` is a unified cloud-edge post-training framework for Vision-Language-Action (VLA) policies, built on top of [verl](https://github.com/verl-project/verl) [README.md:1-6](). Large VLA models often require distributed resources where high-performance inference and fine-tuning occur on cloud GPU clusters, while physical robots or simulators run on edge devices [README.md:8-10]().

The framework connects these distributed resources into a single system, providing a continuous path from human-in-the-loop data collection to supervised fine-tuning (SFT), reinforcement learning (RL), and policy evaluation [README.md:10-13]().

### Key Capabilities

*   **Distributed Post-Training**: Orchestrates model training, rollout, and environment interaction across multi-node GPU clusters and robot-side devices using `TrainCluster` [README.md:32-41]().
*   **Web-Based Teleoperation**: Provides a browser-based interaction loop for teleoperation and demonstration recording, allowing operators to control robots via keyboard, gamepad, or XR controllers without being physically attached to the simulator or robot host [README.md:46-52]().
*   **Human Intervention (DAgger)**: Supports interrupting autonomous execution to provide recovery segments, which are recorded as part of a continuous trajectory for imitation learning [README.md:70-76]().
*   **Composable Workflows**: Developers can compose reusable workflows for different optimization algorithms (e.g., SFT, SAC, RECAP, FPO) on a shared execution stack [README.md:15-19](), [README.md:99]().
*   **Flow-Matching Policy Optimization (FPO)**: A specialized RL algorithm for flow-matching policies (like PI0.5) that uses clipped PPO-style surrogates and Semi-Markov GAE to optimize native VLA weights [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:82-94]().

### System Architecture

The framework is organized into three primary layers that separate orchestration, algorithms, and execution.

verl-vla Architecture Layers
```mermaid
graph TD
    subgraph "Orchestration Layer"
        Workflow["Workflow (verl_vla.workflows)"]
    end

    subgraph "Algorithm Layer"
        Trainer["Trainer (verl_vla.trainers)"]
        ModelAdapter["Model Adapter (TrainableVLAModelBase)"]
    end

    subgraph "Execution Layer (Distributed)"
        TC["TrainCluster"]
        ActorWorker["Actor Worker"]
        EnvWorker["Env Worker"]
        RolloutWorker["Rollout Worker"]
    end

    Workflow --> Trainer
    Workflow --> TC
    Trainer --> ModelAdapter
    TC --> ActorWorker
    TC --> EnvWorker
    TC --> RolloutWorker
```
Sources: [README.md:30-35](), [docs/index.md:20-21]()

### Subsystem Relationships

`verl-vla` bridges the gap between high-level natural language/vision tasks and the underlying code entities that execute them.

Code Entity Space Mapping
```mermaid
graph LR
    subgraph "CLI Entrypoints"
        VTele["vvla-teleop"]
        VRec["vvla-record"]
        VSFT["vvla-train-sft"]
        VSAC["vvla-train-sac"]
        VFPO["vvla-train-fpo"]
    end

    subgraph "Core Classes"
        TC["TrainCluster"]
        BaseEnv["BaseEnv"]
        TVMB["TrainableVLAModelBase"]
    end

    subgraph "Distributed Workers"
        VARW["VLAActorRolloutRefWorker"]
        HFR["HFRollout"]
    end

    VTele --> BaseEnv
    VRec --> BaseEnv
    VSFT --> TC
    VSAC --> TC
    VFPO --> TC
    TC --> VARW
    VARW --> HFR
    VARW --> TVMB
```
Sources: [pyproject.toml:30-39](), [README.md:37-44](), [tests/special_sanity/check_wheel.py:32-42]()

### Supported Integrations

The framework is designed to be model and environment agnostic through a shared lifecycle and observation-action contract [README.md:102-105]().

| Area | Supported Entities |
| :--- | :--- |
| **Models** | ACT, Gaussian Actor, Pi0.5, and GR00T N1.6 [README.md:97]() |
| **Environments** | LIBERO (MuJoCo), Isaac Lab Arena (Humanoids), and Piper (Real Robot) [README.md:98]() |
| **Training** | SFT, SAC, TD3+BC, DSRL, RECAP, and FPO [README.md:99]() |
| **Input Devices** | Keyboard, Gamepad, and XR Controller [README.md:100]() |

### Documentation Sections

For deeper exploration of specific subsystems, refer to the following sections:

*   **[Getting Started](#1.1)**: Step-by-step setup and running your first ACT workflow on LIBERO.
*   **[CLI Entrypoints Reference](#1.2)**: Reference for all `vvla-*` commands (e.g., `vvla-train-fpo`, `vvla-train-sft`) and their configurations [pyproject.toml:30-39]().
*   **Core Architecture**: Details on `TrainCluster`, Workflows, and the Resource System.
*   **Model Integration**: How to use `TrainableVLAModelBase` and FSDP for new models.
*   **Training Algorithms**: Deep dives into SFT, SAC, FPO, and the RECAP iterative loop.
*   **Environment System**: The `BaseEnv` contract and simulator backend details.
*   **Teleoperation & Data Collection**: Using the web dashboard and recording demonstrations.
*   **Distributed Execution**: Internals of `VLAActorRolloutRefWorker` and weight synchronization.

Sources: [README.md:1-127](), [pyproject.toml:30-39](), [docs/index.md:1-42](), [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:1-12]()

---

