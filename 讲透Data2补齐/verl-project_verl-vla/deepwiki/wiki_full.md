# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/fine-tuning/act/self-collected-libero-spatial.md](docs/fine-tuning/act/self-collected-libero-spatial.md)
- [docs/fine-tuning/pi05/index.md](docs/fine-tuning/pi05/index.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/fine_tuning/act/self_collected_libero_spatial/act_sft.yaml](examples/fine_tuning/act/self_collected_libero_spatial/act_sft.yaml)
- [examples/fine_tuning/act/self_collected_libero_spatial/run_eval.sh](examples/fine_tuning/act/self_collected_libero_spatial/run_eval.sh)
- [examples/fine_tuning/act/self_collected_libero_spatial/run_train.sh](examples/fine_tuning/act/self_collected_libero_spatial/run_train.sh)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [requirements.txt](requirements.txt)
- [scripts/compute_norm_stats.py](scripts/compute_norm_stats.py)
- [setup.py](setup.py)

</details>



This guide provides a comprehensive technical walkthrough for setting up the `verl-vla` environment and executing the end-to-end workflow on the LIBERO simulator. The workflow covers environment configuration, teleoperation, demonstration recording, Supervised Fine-Tuning (SFT) of an Action Chunking Transformer (ACT) model, and Reinforcement Learning via Flow-Matching Policy Optimization (FPO).

## Environment Setup

The `verl-vla` framework requires a specific set of system dependencies to handle MuJoCo rendering (via LIBERO) and distributed execution via Ray.

### 1. System Dependencies
Install the required libraries for building extensions and supporting both GPU (EGL) and CPU (OSMesa) rendering backends:
```bash
sudo apt-get update
sudo apt-get install -y build-essential cmake ffmpeg git libgl1 libglib2.0-0 libosmesa6 python3-dev python3-venv
```
[docs/getting-started/index.md:24-34]()

### 2. Python Environment and Core Packages
`verl-vla` relies on a specific version of `lerobot` and `verl`. The installation uses the `--no-deps` flag for `lerobot` to prevent dependency conflicts with the VLA-optimized environment.
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install --requirement requirements-lerobot.txt
python -m pip install --no-deps lerobot==0.4.4
python -m pip install --editable ".[libero]"
```
[docs/getting-started/index.md:36-57]()

### 3. Simulator Assets
The LIBERO simulator requires external assets not included in the PyPI package. These are installed via a dedicated script.
```bash
python scripts/install_libero_assets.py
python scripts/install_checks/check_libero.py
```
[docs/getting-started/index.md:63-65]()

**Sources:** [docs/getting-started/index.md:18-71](), [requirements.txt:1-6](), [setup.py:15-20]()

---

## Teleoperation and Data Collection

The teleoperation system bridges the user's browser-based input to the environment implementation.

### System Data Flow: Teleoperation
The following diagram illustrates how user inputs from the browser are routed through the `TeleopServer` to the environment.

**Teleoperation Input Path**
```mermaid
graph TD
    subgraph "Browser (Client)"
        A["Keyboard/Gamepad Input"] --> B["Teleop Dashboard (JS)"]
        B --> C["WebSocket /ws/input"]
    end

    subgraph "Teleop Infrastructure (Python)"
        C --> D["TeleopServer (FastAPI)"]
        D --> E["TeleopController.apply_action"]
    end

    subgraph "Environment Execution"
        E --> F["BaseEnv.step"]
        F --> G["LiberoEnv.env_step"]
        G --> H["MuJoCo Backend"]
    end

    H --> I["Observation (Images/State)"]
    I --> J["TeleopServer.publish_obs"]
    J --> K["WebSocket /ws/obs"]
    K --> B
```
Sources: [docs/getting-started/index.md:95-104](), [requirements.txt:3-6]()

### Running Teleoperation
To verify the setup, launch the teleoperation server. This command initializes a simulator worker and starts the FastAPI-based dashboard at `http://localhost:18000`.
```bash
vvla-teleop \
  cluster.env.env_worker.simulator.libero.task_suite_name=libero_spatial \
  cluster.env.env_worker.simulator.libero.task_ids='[0]' \
  cluster.env.env_worker.teleop.devices='[keyboard]'
```
[docs/getting-started/index.md:78-82]()

### Recording Demonstrations
Recording is handled by the `MultiRecorder` class. For training, the `LeRobotDatasetRecorder` formats these transitions into a LeRobot-compatible dataset.
```bash
vvla-record \
  num_episodes=10 \
  cluster.env.env_worker.simulator.libero.task_suite_name=libero_spatial \
  cluster.env.env_worker.simulator.libero.task_ids='[0]' \
  cluster.env.env_worker.teleop.devices='[keyboard]' \
  cluster.env.env_worker.recorder.lerobot.root="./outputs/record/lerobot" \
  cluster.env.env_worker.recorder.lerobot.repo_id=local/libero_spatial
```
[docs/getting-started/index.md:111-120]()

**Sources:** [docs/getting-started/index.md:73-151]()

---

## ACT Training Workflow (SFT)

The training phase uses the `vvla-train-sft` entrypoint, which orchestrates a `TrainCluster` to perform supervised fine-tuning.

### ACT Model Initialization
The ACT model is initialized as a native policy. The `processor_dataset_root` informs the `TrainableVLAModel` how to normalize actions and states based on the recorded dataset statistics.
[docs/getting-started/index.md:190-191]()

### Execution Logic: SFT Trainer
The `RobRaySFTTrainer` manages the distributed training loop, utilizing FSDP (Fully Sharded Data Parallel) for model sharding.

**ACT SFT Data Flow**
```mermaid
graph TD
    subgraph "Data Loading"
        A["LeRobot Dataset (Disk)"] --> B["StatefulDataLoader"]
        B --> C["build_lerobot_sft_dataloader"]
    end

    subgraph "Training Cluster"
        C --> D["SFTTrainingWorker"]
        D --> E["VLAFSDPEngine (FSDP2)"]
        E --> F["ACT Model (Encoder/Decoder)"]
    end

    subgraph "Optimization"
        F --> G["Loss Calculation (L1 + KL)"]
        G --> H["Optimizer Step (AdamW)"]
        H --> I["NativePolicyFSDPCheckpointManager"]
    end
```
Sources: [docs/getting-started/index.md:178-208]()

### Launching Training
The following command initiates training for 100 epochs:
```bash
vvla-train-sft \
  --config-dir "./examples/fine_tuning/act/self_collected_libero_spatial" \
  --config-name act_sft \
  cluster.actor_rollout_ref.model.path="./assets/hf_models/act_libero" \
  data.repo_id=local/libero_spatial \
  data.root="./outputs/record/lerobot/local/libero_spatial" \
  cluster.resource.model.gpus_per_node=1 \
  trainer.total_epochs=100
```
[docs/getting-started/index.md:187-200]()

---

## Reinforcement Learning Workflow (FPO)

After initial SFT, policies can be further improved using Flow-Matching Policy Optimization (FPO). This example uses the `PI0.5` model on LIBERO Spatial Task 2.

### FPO Algorithm Logic
FPO applies a PPO-style clipped objective to flow-matching policies. It uses a semi-Markov Generalized Advantage Estimation (GAE) to handle action chunking.

**FPO Training Architecture**
```mermaid
graph TD
    subgraph "Rollout Mesh"
        A["EnvWorker (LIBERO)"] --> B["VLAActorRolloutRefWorker.generate_sequences"]
        B --> C["EpisodeBuffer"]
    end

    subgraph "Training Mesh"
        C --> D["FPORayTrainer"]
        D --> E["Compute GAE (Semi-Markov)"]
        E --> F["Clipped CFM Loss"]
        F --> G["VLAFSDPEngine.update_actor"]
    end

    subgraph "Value Head"
        D --> H["MLP Value Head"]
        H --> I["Value Loss (MSE)"]
    end
```
Sources: [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:82-94](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:43-60]()

### Launching FPO Training
Run the maintained launcher to optimize a `PI0.5` policy:
```bash
bash examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh
```
[docs/reinforcement-learning/fpo/pi05/libero-spatial.md:27-31]()

This script invokes `vvla-train-fpo` with a configuration that enables the `fpo` adapter and a value head:
- **Model Path**: `Miical/pi05-libero-spatial-sft-step-100` [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:15]()
- **FPO Config**: `clip_coef: 0.01`, `n_action_samples: 4` [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:47-48]()
- **Value Head**: MLP with dims `[512, 256]` [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:37-38]()

**Sources:** [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:1-124](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:1-24](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:1-91]()

---

# Page: CLI Entrypoints Reference

# CLI Entrypoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/_static/images/teleop-dashboard.png](docs/_static/images/teleop-dashboard.png)
- [pyproject.toml](pyproject.toml)
- [scripts/compile_tracked_python.py](scripts/compile_tracked_python.py)
- [scripts/install_libero_assets.py](scripts/install_libero_assets.py)
- [src/verl_vla/entrypoints/eval.py](src/verl_vla/entrypoints/eval.py)
- [src/verl_vla/workflows/config/dagger.yaml](src/verl_vla/workflows/config/dagger.yaml)
- [src/verl_vla/workflows/config/env/teleop/teleop.yaml](src/verl_vla/workflows/config/env/teleop/teleop.yaml)
- [src/verl_vla/workflows/config/eval.yaml](src/verl_vla/workflows/config/eval.yaml)
- [src/verl_vla/workflows/config/record.yaml](src/verl_vla/workflows/config/record.yaml)
- [src/verl_vla/workflows/config/replay.yaml](src/verl_vla/workflows/config/replay.yaml)
- [src/verl_vla/workflows/config/teleop.yaml](src/verl_vla/workflows/config/teleop.yaml)
- [src/verl_vla/workflows/config/train/recap/policy_eval.yaml](src/verl_vla/workflows/config/train/recap/policy_eval.yaml)
- [src/verl_vla/workflows/eval.py](src/verl_vla/workflows/eval.py)
- [src/verl_vla/workflows/replay.py](src/verl_vla/workflows/replay.py)
- [tests/special_sanity/check_wheel.py](tests/special_sanity/check_wheel.py)
- [tests/special_sanity/test_config_docs.py](tests/special_sanity/test_config_docs.py)
- [tests/workers/rollout/test_weight_sync.py](tests/workers/rollout/test_weight_sync.py)

</details>



The `verl-vla` framework provides a suite of CLI commands that serve as the primary interface for users to execute robot learning workflows. These entrypoints are built on top of the `verl` distributed runtime and utilize Hydra for flexible configuration management. Each command corresponds to a specific workflow that orchestrates `TrainCluster` resources to perform tasks such as teleoperation, data recording, evaluation, and various training paradigms.

## Entrypoint Mapping

All CLI commands are prefixed with `vvla-` and are mapped to specific Python functions within the `verl_vla.entrypoints` module [pyproject.toml:30-39]().

| CLI Command | Python Entrypoint | Primary Workflow |
| :--- | :--- | :--- |
| `vvla-teleop` | `verl_vla.entrypoints.teleop:main` | Teleoperation & Observation Streaming |
| `vvla-record` | `verl_vla.entrypoints.record:main` | Demonstration Recording |
| `vvla-replay` | `verl_vla.entrypoints.replay:main` | Dataset Validation & Replay |
| `vvla-dagger` | `verl_vla.entrypoints.dagger:main` | Dataset Aggregation (Human-in-the-loop) |
| `vvla-eval` | `verl_vla.entrypoints.eval:main` | Policy Evaluation |
| `vvla-train-sft` | `verl_vla.entrypoints.train.sft:main` | Supervised Fine-Tuning |
| `vvla-train-sac` | `verl_vla.entrypoints.train.sac:main` | Soft Actor-Critic / RL |
| `vvla-train-fpo` | `verl_vla.entrypoints.train.fpo:main` | Flow-Matching Policy Optimization |
| `vvla-train-recap` | `verl_vla.entrypoints.train.recap:main` | Recursive Advantage Conditioning Post-Training |

**Sources:** [pyproject.toml:30-39](), [tests/special_sanity/check_wheel.py:32-42]()

---

## Data Collection & Interaction Entrypoints

### `vvla-teleop`
Starts a teleoperation session. It initializes a `TrainCluster` in `env-only` mode and launches a web-based observation server [src/verl_vla/workflows/config/teleop.yaml:18-61]().
*   **Key Arguments**: `cluster.env.env_worker.teleop.devices` (e.g., `[keyboard, gamepad, xr_controller]`) [src/verl_vla/workflows/config/teleop.yaml:58-61]().
*   **Workflow**: Executes the environment loop without a policy, relying entirely on human input via the `TeleopController` [src/verl_vla/workflows/config/env/teleop/teleop.yaml:37-79]().

### `vvla-record`
Extends `vvla-teleop` by adding persistence. It captures state-action-observation trajectories and saves them in the LeRobot dataset format [src/verl_vla/workflows/config/record.yaml:76-94]().
*   **Key Arguments**: `num_episodes` (target count), `resume` (boolean to append to existing datasets) [src/verl_vla/workflows/config/record.yaml:36-40]().
*   **Data Flow**: Human input -> `EnvWorker` -> `LeRobotDatasetRecorder` -> Disk.

### `vvla-replay`
Used to verify recorded demonstrations by re-running the environment using the recorded actions to ensure state consistency [src/verl_vla/workflows/replay.py:74-101]().
*   **Implementation**: Loads episodes via `load_lerobot_episode` [src/verl_vla/workflows/replay.py:114-157]() and calls `cluster.replay(payload)` [src/verl_vla/workflows/replay.py:95]().
*   **Key Arguments**: `root` (dataset path), `episode_indices`, `speed` [src/verl_vla/workflows/replay.py:33-38]().

### `vvla-dagger`
Enables human-in-the-loop intervention during autonomous rollouts. The policy controls the robot until a human provides input via a teleop device, at which point the intervention is recorded for dataset aggregation [src/verl_vla/workflows/config/dagger.yaml:1-30]().

**Sources:** [src/verl_vla/workflows/config/teleop.yaml:1-61](), [src/verl_vla/workflows/config/record.yaml:1-94](), [src/verl_vla/workflows/config/env/teleop/teleop.yaml:1-79](), [src/verl_vla/workflows/replay.py:32-157]()

---

## Training & Evaluation Entrypoints

### `vvla-train-sft`
Invokes the `RobRaySFTTrainer`. This is the standard entrypoint for supervised fine-tuning of VLA models (ACT, PI0, GR00T) on expert demonstrations.
*   **Data Flow**: `LeRobot SFT Dataloader` -> `VLAFSDPEngine` -> `SFTTrainingWorker`.

### `vvla-train-sac`
Invokes the RL post-training workflow. It manages the interaction between the `ActorRollout` workers (collecting data) and `SACTrainingWorker` (updating the policy and critic).
*   **Weight Sync**: Periodically calls `update_weights` on rollout workers to synchronize parameters from the training mesh [tests/workers/rollout/test_weight_sync.py:30-49]().

### `vvla-train-fpo`
Executes Flow-Matching Policy Optimization. This entrypoint is specifically designed for flow-matching models like PI0, applying a clipped PPO-style surrogate objective to the conditional flow-matching loss.

### `vvla-train-recap`
A multi-stage iterative workflow. It alternates between evaluating the policy, computing returns, training a value model, and performing advantage-conditioned policy updates [src/verl_vla/workflows/config/train/recap/policy_eval.yaml:1-30]().

**Sources:** [pyproject.toml:36-39](), [tests/workers/rollout/test_weight_sync.py:30-49](), [src/verl_vla/workflows/config/train/recap/policy_eval.yaml:1-30]()

---

## System Architecture & Data Flow

The following diagram illustrates how CLI entrypoints bridge the gap between user commands and the underlying distributed components.

### Diagram: Entrypoint to Cluster Execution
"This diagram maps the CLI entrypoints to the `TrainCluster` abstractions and data handling classes."

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["vvla-train-sft"]
        B["vvla-train-sac"]
        C["vvla-record"]
        D["vvla-replay"]
    end

    subgraph "Code Entity Space (verl-vla Implementation)"
        A --> SFT["RobRaySFTTrainer"]
        B --> SAC["RobRaySACTrainer"]
        C --> REC["LeRobotDatasetRecorder"]
        D --> REP["run_replay"]

        SFT --> TC["TrainCluster"]
        SAC --> TC
        REC --> TC
        REP --> TC

        TC --> EW["EnvWorker"]
        TC --> RW["VLAActorRolloutRefWorker"]
        TC --> TW["SACTrainingWorker"]
        
        RW --> HFR["HFRollout"]
        HFR -- "update_weights()" --> TW
    end

    subgraph "Data Handling"
        DP["DataProto"]
        EW -- "yields" --> DP
        DP -- "consumed by" --> TW
    end
```
**Sources:** [pyproject.toml:30-39](), [src/verl_vla/workflows/replay.py:74-84](), [tests/workers/rollout/test_weight_sync.py:20-49]()

---

## Configuration Hierarchy

Entrypoints rely on a hierarchical Hydra configuration. The root configs for each entrypoint are located in `src/verl_vla/workflows/config/` [tests/special_sanity/check_wheel.py:20-30]().

### Diagram: Hydra Config Composition
"This diagram shows how `vvla-record` composes its final configuration from sub-modules."

```mermaid
graph TD
    subgraph "vvla-record Entrypoint"
        RC["record.yaml"]
    end

    subgraph "Component Configs"
        RC --> CL["cluster/env_cluster.yaml"]
        RC --> RY["ray/default.yaml"]
        RC --> TL["env/teleop/teleop.yaml"]
    end

    subgraph "Entity Mapping"
        CL --> TC_CODE["verl_vla.train_cluster.TrainCluster"]
        TL --> TP_CODE["verl_vla.teleop.config.TeleopConfig"]
    end
```
**Sources:** [src/verl_vla/workflows/config/record.yaml:23-32](), [src/verl_vla/workflows/config/env/teleop/teleop.yaml:18-37](), [tests/special_sanity/check_wheel.py:44-53]()

## Execution Summary Table

| Entrypoint | Ray Worker Groups Required | Interaction Loop |
| :--- | :--- | :--- |
| `vvla-teleop` | Env | Synchronous Teleop |
| `vvla-record` | Env | Synchronous Teleop + Disk I/O |
| `vvla-replay` | Env | `cluster.replay(payload)` [src/verl_vla/workflows/replay.py:95]() |
| `vvla-train-sac` | Env + Rollout + Train | Pipelined `EnvLoop` |

**Sources:** [src/verl_vla/workflows/replay.py:74-100](), [src/verl_vla/workflows/config/teleop.yaml:34-61]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)

</details>



The `verl-vla` framework is a unified cloud-edge post-training system designed for Vision-Language-Action (VLA) policies [README.md:5-13](). It bridges the gap between high-compute cloud GPU clusters and edge-side robot simulators or physical hardware by organizing resources into functional roles rather than physical locations [README.md:37-41]().

The architecture is built on three primary layers:
1.  **Workflows**: Define end-to-end procedures, managing the lifecycle of data and checkpoints between stages [README.md:30-31]().
2.  **Trainers**: Advance specific optimization algorithms (e.g., SFT, SAC, RECAP, FPO) [README.md:31-31]().
3.  **TrainCluster**: Orchestrates distributed workers across heterogeneous hardware for rollout, training, and evaluation [README.md:32-33]().

### System Hierarchy and Data Flow

The following diagram illustrates how high-level system components map to specific code entities and how data flows through the layered architecture.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Workflow Layer"
        WF["Workflow (e.g., vvla-train-fpo)"]
        HY["Hydra Config System"]
    end

    subgraph "Orchestration Layer"
        TC["TrainCluster Class"]
        RP["VLAResourcePoolManager"]
    end

    subgraph "Worker Layer"
        RW["VLAActorRolloutRefWorker"]
        TW["SACTrainingWorker / FPORayTrainer"]
        EW["EnvWorker"]
        EL["EnvLoop"]
    end

    subgraph "Model & Environment"
        MA["Model Adapter (ACT, PI0.5, GR00T)"]
        BE["BaseEnv / Simulator Backend"]
    end

    WF --> TC
    HY -.-> WF
    TC --> RP
    TC --> RW
    TC --> TW
    TC --> EL
    EL --> EW
    RW --> MA
    EW --> BE
```
**Sources:** [README.md:30-35](), [src/verl_vla/train_cluster/cluster.py:82-100](), [src/verl_vla/train_cluster/cluster.py:125-150](), [README.md:95-100]()

---

### Distributed Orchestration: TrainCluster
The `TrainCluster` abstraction is the foundation of the framework's distributed execution. It organizes resources into specific topologies—such as `actor`, `env-actor-rollout`, `env-rollout`, and `env-only`—allowing the same workflow to run on a single machine or across a multi-node cluster [src/verl_vla/train_cluster/cluster.py:85-98]().

It provides a unified API for:
*   **Interaction**: `rollout()` and trajectory collection via `EnvLoop` [src/verl_vla/train_cluster/cluster.py:93]().
*   **Optimization**: `train()` and `update_weights()` for policy improvement [src/verl_vla/train_cluster/cluster.py:93]().
*   **Management**: `load_checkpoint()` and `save_checkpoint()` via `CheckpointHelper` [src/verl_vla/train_cluster/cluster.py:95]().

For details, see [TrainCluster](#2.1).

**Sources:** [src/verl_vla/train_cluster/cluster.py:82-121](), [README.md:39-45]()

---

### Execution Patterns: Workflows and Trainers
`verl-vla` separates **what** to run (Workflows) from **how** to update models (Trainers). This allows developers to compose complex, multi-stage procedures like RECAP or FPO without rebuilding the execution stack [README.md:84-88](). For example, the FPO workflow uses Monte Carlo sampling of flow-matching losses to update the policy [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:82-88]().

| Component | Role | Examples |
| :--- | :--- | :--- |
| **Workflow** | End-to-end procedure & lifecycle | `vvla-dagger`, `vvla-train-recap`, `vvla-train-fpo` |
| **Trainer** | Algorithm implementation | `RobRaySFTTrainer`, `FPORayTrainer` |
| **CLI** | Entrypoint to workflows | `vvla-train-sft`, `vvla-train-fpo` |

For details, see [Workflows and Trainers](#2.2).

**Sources:** [README.md:30-35](), [src/verl_vla/workflows/train/recap/collect_data.py:42-62](), [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:27-38]()

---

### Model and Environment Adapters
To maintain flexibility, the framework uses a trainable wrapper pattern for models and a standardized lifecycle for environments.

*   **Model Adapters**: Preserve upstream-native implementations (e.g., ACT, PI0.5, GR00T) while exposing a consistent interface for FSDP training and rollout [README.md:95-98](), [README.md:102-105]().
*   **Environment Workers**: Abstract the differences between simulators like LIBERO and Isaac Lab Arena, or real robots like Piper, through a shared observation-action contract [README.md:98-98](), [src/verl_vla/workers/env/env_worker.py:1-50]().

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["VLA Policy"]
        N2["Simulator"]
        N3["Distributed Training"]
    end

    subgraph "Code Entity Space"
        C1["TrainableVLAModelBase"]
        C2["BaseEnv / EnvWorker"]
        C3["TrainCluster / RayWorkerGroup"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
```
**Sources:** [README.md:95-105](), [src/verl_vla/train_cluster/cluster.py:27-28]()

---

### Resource and Configuration System
The framework utilizes a hierarchical Hydra-based configuration system. This system manages GPU/CPU placement, Ray resource labels, and cluster composition via YAML files [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:11-24](). It ensures that experiments are reproducible by combining verified environments with minimal launchers and documentation [README.md:88-91]().

For details, see [Resource and Configuration System](#2.3).

**Sources:** [README.md:88-91](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:11-24](), [src/verl_vla/train_cluster/config.py:34-40]()

---

# Page: TrainCluster

# TrainCluster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)

</details>



The `TrainCluster` is the central orchestration abstraction in `verl-vla`, responsible for managing the lifecycle and interaction of distributed Ray workers. It encapsulates resource allocation via `VLAResourcePoolManager`, worker group initialization, and the execution of environment-model interaction loops through `EnvLoop` [src/verl_vla/train_cluster/cluster.py:82-98]().

### Cluster Topologies

`TrainCluster` supports four primary topologies defined by the configuration type passed during initialization [src/verl_vla/train_cluster/cluster.py:100-109](). These topologies determine which worker groups (Actor, Rollout, Ref, Env) are instantiated.

| Topology | Config Class | Primary Workers | Use Case |
| :--- | :--- | :--- | :--- |
| **Actor-Only (SFT)** | `SFTTrainClusterConfig` | `VLAActorWorker` | Supervised Fine-Tuning where no environment interaction is needed [src/verl_vla/train_cluster/cluster.py:102-103](). |
| **Env-Actor-Rollout** | `EnvLoopTrainClusterConfig` | `VLAActorRolloutRefWorker`, `EnvWorker` | RL training (SAC/RECAP) where the model is updated and used for rollouts [src/verl_vla/train_cluster/cluster.py:104-105](). |
| **Env-Rollout** | `EnvLoopTrainClusterConfig` | `VLARolloutWorker`, `EnvWorker` | Evaluation or inference-only runs where the model is not updated [src/verl_vla/train_cluster/cluster.py:43](). |
| **Env-Only** | `EnvTrainClusterConfig` | `EnvWorker` | Data recording, teleoperation, or dataset replay [src/verl_vla/train_cluster/cluster.py:106-107](). |

#### Entity Mapping: Topology to Code
The following diagram illustrates how high-level topologies map to specific Ray worker classes and resource management entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Actor-Only Cluster"]
        B["Env-Loop Cluster"]
        C["Env-Only Cluster"]
    end

    subgraph "Code Entity Space (verl_vla.train_cluster)"
        TC["TrainCluster Class"]
        RPM["VLAResourcePoolManager"]
        EL["EnvLoop"]
        
        subgraph "Workers (verl_vla.workers)"
            AW["VLAActorWorker"]
            RW["VLARolloutWorker"]
            ARW["VLAActorRolloutRefWorker"]
            EW["EnvWorker"]
        end
    end

    A -->|Config: SFTTrainClusterConfig| TC
    B -->|Config: EnvLoopTrainClusterConfig| TC
    C -->|Config: EnvTrainClusterConfig| TC

    TC --> RPM
    TC -->|instantiates| AW
    TC -->|instantiates| RW
    TC -->|instantiates| ARW
    TC -->|instantiates| EW
    TC -->|manages| EL
```
**Sources:** [src/verl_vla/train_cluster/cluster.py:41-45](), [src/verl_vla/train_cluster/cluster.py:100-109](), [src/verl_vla/train_cluster/cluster.py:132-148]().

---

### Lifecycle Management

#### Start and Initialization
When `start()` is called, the cluster performs the following sequence:
1.  **Resource Planning**: Builds a placement plan using `_build_resource_pool_plan()` and initializes `VLAResourcePoolManager` to handle GPU/CPU affinity [src/verl_vla/train_cluster/cluster.py:125-131]().
2.  **Worker Spawning**: Creates `RayWorkerGroup` instances for the required roles (Actor, Rollout, Env) [src/verl_vla/train_cluster/cluster.py:132]().
3.  **EnvLoop Setup**: For `env_loop` types, it links the `env_wg` and `rollout_wg` into an `EnvLoop` instance [src/verl_vla/train_cluster/cluster.py:134-148]().
4.  **Engine Initialization**: Initializes the `CheckpointEngineManager` for weight synchronization [src/verl_vla/train_cluster/cluster.py:149]().

#### Shutdown
The `shutdown()` method ensures clean resource release by:
1.  Canceling any pending asynchronous rollout futures [src/verl_vla/train_cluster/cluster.py:161-167]().
2.  Explicitly killing Ray actors to free GPU memory [src/verl_vla/train_cluster/cluster.py:170-180]().
3.  Removing Ray placement groups with a timeout to prevent resource leaks [src/verl_vla/utils/ray_utils.py:42]().

**Sources:** [src/verl_vla/train_cluster/cluster.py:124-159](), [src/verl_vla/train_cluster/cluster.py:160-183]().

---

### Trainer-Facing API

The `TrainCluster` provides a unified interface for trainers to interact with the distributed backend.

#### Rollout and Training
*   **`rollout()`**: Triggers the `EnvLoop` to collect trajectories. It supports an `async_rollout` mode where the environment interaction runs in a background Ray task while the trainer performs updates [src/verl_vla/train_cluster/cluster.py:69-79](), [src/verl_vla/train_cluster/env_loop.py:61-66]().
*   **`train()`**: Delegates the training step to the `actor_worker_group`. It handles data transfer to the workers and returns training metrics [src/verl_vla/train_cluster/cluster.py:93]().
*   **`update_weights()`**: Synchronizes weights between the Actor (training mesh) and Rollout (inference mesh). The `HFRollout` worker implements this by receiving an async generator of weights and updating its local module [src/verl_vla/workers/rollout/hf_rollout.py:124-163]().

#### Evaluation and Recording
*   **`eval()`**: Similar to rollout but sets `eval=True`, which typically disables exploration noise and enables video recording [src/verl_vla/train_cluster/env_loop.py:71-72]().
*   **`record()`**: Used in teleoperation to capture environment states and actions into `LeRobot` format datasets [src/verl_vla/train_cluster/cluster.py:94]().
*   **`replay()`**: Replays recorded trajectories through the environment workers to validate data or compute rewards [src/verl_vla/train_cluster/cluster.py:94]().

#### Checkpointing and Diagnostics
*   **`save_checkpoint()` / `load_checkpoint()`**: Manages FSDP-sharded model states using the `CheckpointHelper` [src/verl_vla/train_cluster/cluster.py:95]().
*   **Diagnostics**: Provides `start_profiling()`, `stop_profiling()`, and `dump_memory_snapshot()` to debug performance bottlenecks or OOM issues [src/verl_vla/train_cluster/cluster.py:96]().

**Sources:** [src/verl_vla/train_cluster/cluster.py:91-98](), [src/verl_vla/train_cluster/env_loop.py:61-102](), [src/verl_vla/workers/rollout/hf_rollout.py:124-163]().

---

### Data Flow in EnvLoop

The `EnvLoop` manages the ping-pong interaction between the `rollout_wg` (Model) and `env_wg` (Environment).

```mermaid
sequenceDiagram
    participant EL as EnvLoop
    participant RW as Rollout Worker Group
    participant EW as Env Worker Group

    EL->>EW: env_reset()
    EW-->>EL: reset_results (DataProto)
    
    Loop interaction_steps
        EL->>RW: generate_sequences(obs)
        Note over RW: Model Inference (FSDP Rollout Mode)
        RW-->>EL: action_result (DataProto)
        
        EL->>EW: env_interact_step(action)
        Note over EW: Simulator Step (MuJoCo/Isaac)
        EW-->>EL: env_result (obs, reward, done)
    end
    
    EL->>EL: stack_dataproto_with_padding()
    EL-->>EL: return Trajectories
```

#### Key Implementation Details:
*   **Pipelining**: The loop uses `asyncio` to parallelize interactions across multiple environment "stages" defined by `pipeline_stage_num` [src/verl_vla/train_cluster/env_loop.py:108-143]().
*   **Mode Switching**: If the Actor and Rollout share the same GPUs, `EnvLoop` calls `switch_to_rollout()` before the loop and `switch_to_train()` after to toggle FSDP states [src/verl_vla/train_cluster/env_loop.py:80-87]().
*   **Data Structure**: All data is passed as `verl.DataProto` objects, ensuring consistent key-based access to `OBS_KEY`, `ACTION_KEY`, and `FEEDBACK_KEY` [src/verl_vla/train_cluster/env_loop.py:31](), [src/verl_vla/train_cluster/env_loop.py:115-121]().
*   **ACP Tagging**: During `generate_sequences`, the `HFRollout` worker can optionally append Advantage-Conditioned Prompt (ACP) tags to the task description based on `RolloutACPConfig` [src/verl_vla/workers/rollout/hf_rollout.py:82-105]().

**Sources:** [src/verl_vla/train_cluster/env_loop.py:37-52](), [src/verl_vla/train_cluster/env_loop.py:104-183](), [src/verl_vla/workers/rollout/hf_rollout.py:82-105](), [src/verl_vla/utils/keys.py:17]().

---

# Page: Workflows and Trainers

# Workflows and Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hf_models/recap_resnet18_value_critic/config.json](assets/hf_models/recap_resnet18_value_critic/config.json)
- [src/verl_vla/entrypoints/train/recap.py](src/verl_vla/entrypoints/train/recap.py)
- [src/verl_vla/entrypoints/train/sft.py](src/verl_vla/entrypoints/train/sft.py)
- [src/verl_vla/models/recap_resnet18_value_critic/__init__.py](src/verl_vla/models/recap_resnet18_value_critic/__init__.py)
- [src/verl_vla/models/recap_resnet18_value_critic/configuration_recap_resnet18_value_critic.py](src/verl_vla/models/recap_resnet18_value_critic/configuration_recap_resnet18_value_critic.py)
- [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py](src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py)
- [src/verl_vla/trainer/sft/config.py](src/verl_vla/trainer/sft/config.py)
- [src/verl_vla/workflows/config/actor/profiler/default.yaml](src/verl_vla/workflows/config/actor/profiler/default.yaml)
- [src/verl_vla/workflows/config/base/sft.yaml](src/verl_vla/workflows/config/base/sft.yaml)
- [src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml](src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml)
- [src/verl_vla/workflows/config/train/recap.yaml](src/verl_vla/workflows/config/train/recap.yaml)
- [src/verl_vla/workflows/config/train/recap/train_policy.yaml](src/verl_vla/workflows/config/train/recap/train_policy.yaml)
- [src/verl_vla/workflows/config/train/recap/train_value_model.yaml](src/verl_vla/workflows/config/train/recap/train_value_model.yaml)
- [src/verl_vla/workflows/config/train/sft.yaml](src/verl_vla/workflows/config/train/sft.yaml)
- [src/verl_vla/workflows/config/trainer/sft_trainer.yaml](src/verl_vla/workflows/config/trainer/sft_trainer.yaml)
- [src/verl_vla/workflows/train/fpo.py](src/verl_vla/workflows/train/fpo.py)
- [src/verl_vla/workflows/train/recap/value_infer.py](src/verl_vla/workflows/train/recap/value_infer.py)
- [src/verl_vla/workflows/train/recap/workflow.py](src/verl_vla/workflows/train/recap/workflow.py)
- [src/verl_vla/workflows/train/sft.py](src/verl_vla/workflows/train/sft.py)
- [tests/workflows/test_configs.py](tests/workflows/test_configs.py)
- [tests/workflows/train/recap/test_workflow.py](tests/workflows/train/recap/test_workflow.py)

</details>



This page describes the separation between **Workflows** (which define the execution logic and stage sequencing) and **Trainers** (which handle the optimization loop and weight updates). The `verl-vla` framework uses a composable architecture where workflows orchestrate high-level tasks like data collection, evaluation, and training, while trainers manage the specific mechanics of model updates using distributed engines.

## Architecture Overview

The system distinguishes between the **Workflow**, which is the entry point that manages the lifecycle of a training or operational run, and the **Trainer**, which encapsulates the `fit()` loop and interacts with the `TrainCluster` to execute distributed compute.

### Entity Relationship: Workflow to Trainer
The following diagram illustrates how the CLI entrypoints invoke specific workflows, which in turn instantiate trainers to perform the actual model updates.

**Workflow and Trainer Interaction**
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        SFT_BIN["vvla-train-sft"]
        SAC_BIN["vvla-train-sac"]
        RECAP_BIN["vvla-train-recap"]
        FPO_BIN["vvla-train-fpo"]
    end

    subgraph "Workflows (verl_vla.workflows)"
        SFT_WF["sft.py: run_sft"]
        SAC_WF["sac.py: run_sac"]
        RECAP_WF["recap/workflow.py: run_recap"]
        FPO_WF["fpo.py: run_fpo"]
    end

    subgraph "Trainers (verl_vla.trainer)"
        SFT_TR["sft_ray_trainer.py: RobRaySFTTrainer"]
        SAC_TR["sac_ray_trainer.py: RobRaySACTrainer"]
        FPO_TR["fpo_ray_trainer.py: FPORayTrainer"]
    end

    subgraph "Execution"
        TC["train_cluster.py: TrainCluster"]
    end

    SFT_BIN --> SFT_WF
    SAC_BIN --> SAC_WF
    RECAP_BIN --> RECAP_WF
    FPO_BIN --> FPO_WF

    SFT_WF --> SFT_TR
    SAC_WF --> SAC_TR
    FPO_WF --> FPO_TR
    RECAP_WF -- "Stage 4 & 6" --> SFT_TR

    SFT_TR --> TC
    SAC_TR --> TC
    FPO_TR --> TC
```
Sources: `src/verl_vla/entrypoints/train/recap.py:18-22` (), `src/verl_vla/workflows/train/recap/workflow.py:47-145` (), `src/verl_vla/workflows/train/fpo.py:1-50` (), `src/verl_vla/workflows/train/sft.py:1-50` ()

---

## Supervised Fine-Tuning (SFT) Workflow

The SFT workflow is the primary mechanism for imitation learning. It uses `RobRaySFTTrainer` to update the VLA model using expert demonstrations.

### Implementation Details
*   **Trainer Class**: `RobRaySFTTrainer`.
*   **Data Flow**: It consumes data from the `LeRobot` dataset format. The configuration defines the `repo_id` and `root` for the dataset [src/verl_vla/workflows/config/train/sft.yaml:19-20]().
*   **Configuration**: The workflow composes a `TrainCluster` (actor-only), a `lerobot_dataloader`, and the `sft_trainer` settings [src/verl_vla/workflows/config/base/sft.yaml:16-22]().
*   **Checkpointing**: It supports resuming dataloader state to ensure continuity across preemptions [src/verl_vla/trainer/sft/config.py:35]().

### Configuration Composition
The SFT workflow is composed via Hydra using `train/sft.yaml`, which merges the cluster resource definitions, the `SFTTrainerConfig`, and the dataset parameters. The `SFTTrainerConfig` defaults to 30 epochs and console logging [src/verl_vla/trainer/sft/config.py:23-31]().

Sources: `src/verl_vla/trainer/sft/config.py:22-40` (), `src/verl_vla/workflows/config/trainer/sft_trainer.yaml:15-41` (), `src/verl_vla/workflows/config/base/sft.yaml:1-23` ()

---

## Soft Actor-Critic (SAC) Workflow

The SAC workflow enables Reinforcement Learning (RL) post-training. It handles the complex interaction between rolling out trajectories in an environment and updating actor/critic networks.

### Transition Processing
The `RobRaySACTrainer` manages the lifecycle of RL training, including:
1.  **Episode Buffering**: Collecting substeps from environment rollouts.
2.  **Reward Processing**: Applying penalties or shaping rewards before training.
3.  **Update Loop**: Orchestrating updates for the actor and critic networks on the `TrainCluster`.

The configuration for SAC requires specific keys including `cluster`, `ray_kwargs`, and `trainer` [tests/workflows/test_configs.py:24]().

Sources: `tests/workflows/test_configs.py:19-27` (), `src/verl_vla/workflows/config/train/sac.yaml:1-30` ()

---

## RECAP Workflow

RECAP is a multi-stage iterative workflow that implements Advantage-Conditioned Prompting (ACP). Unlike SFT or SAC, which are single-loop trainers, RECAP orchestrates six distinct stages.

### The Six Stages of RECAP
The `run_recap` function [src/verl_vla/workflows/train/recap/workflow.py:47]() manages the following sequence:

| Stage | Name | Description | Entity |
| :--- | :--- | :--- | :--- |
| 1 | `policy_eval` | Benchmarks the current policy in the simulator. | `eval_recap_policy` |
| 2 | `collect_data` | Collects new rollouts into a LeRobot dataset. | `collect_recap_env_data` |
| 3 | `compute_return` | Calculates discounted returns and advantage indicators. | `ensure_recap_fields` |
| 4 | `train_value_model` | Trains a Value Critic (e.g., ResNet-18) using SFT. | `train_recap_value_model` |
| 5 | `value_infer` | Annotates the dataset with predicted values for advantage calculation. | `infer_recap_values` |
| 6 | `train_policy` | Fine-tunes the VLA policy using ACP via SFT. | `train_recap_policy` |

### Multi-Iteration Handling
RECAP supports multiple iterations (`num_iterations`) and can resume from any specific stage using `resume_iteration` and `resume_step` [src/verl_vla/workflows/config/train/recap.yaml:45-60](). It dynamically updates experiment names (e.g., adding `_iter_0001`) to track progress across iterations [src/verl_vla/workflows/train/recap/workflow.py:31-45]().

### Value Inference Details
The `value_infer` stage [src/verl_vla/workflows/train/recap/value_infer.py:93]() uses a trained value model to predict returns for every frame in a dataset. It supports multi-GPU inference [src/verl_vla/workflows/train/recap/value_infer.py:167]() and writes the results back to the LeRobot dataset columns for `recap.value`, `recap.advantage`, and `recap.indicator` [src/verl_vla/workflows/train/recap/value_infer.py:38-43]().

Sources: `src/verl_vla/workflows/train/recap/workflow.py:47-145` (), `src/verl_vla/workflows/train/recap/value_infer.py:93-130` (), `src/verl_vla/workflows/config/train/recap.yaml:17-64` (), `src/verl_vla/workflows/config/train/recap/train_value_model.yaml:1-109` (), `src/verl_vla/workflows/config/train/recap/train_policy.yaml:1-107` ()

---

## Flow-Matching Policy Optimization (FPO) Workflow

FPO is an on-policy RL workflow designed specifically for flow-matching policies. It uses `FPORayTrainer` to optimize the model using a clipped PPO-style surrogate objective applied to Conditional Flow Matching (CFM) losses.

### Implementation Details
*   **Trainer Class**: `FPORayTrainer`.
*   **Objective**: Computes GAE (Generalized Advantage Estimation) for flow-matching policies and applies the surrogate objective to the flow loss.
*   **Optimization**: Includes value head warmup and KV-cache prefix reuse for efficient on-policy rollouts.

Sources: `tests/workflows/test_configs.py:22` (), `src/verl_vla/workflows/train/fpo.py:1-50` ()

---

## Configuration Composition and Required Keys

The workflows are heavily dependent on Hydra's composition system. The following table lists the required configuration keys validated by the test suite for each workflow type:

| Workflow | Required Keys |
| :--- | :--- |
| `train/sft` | `cluster`, `data`, `ray_kwargs`, `trainer` |
| `train/sac` | `cluster`, `ray_kwargs`, `trainer` |
| `train/fpo` | `cluster`, `ray_kwargs`, `trainer` |
| `train/recap` | `ray_kwargs`, `recap` |
| `teleop` | `cluster`, `ray_kwargs` |
| `eval` | `cluster`, `max_episodes`, `output_dir`, `ray_kwargs` |

Sources: `tests/workflows/test_configs.py:19-54` ()

---

# Page: Resource and Configuration System

# Resource and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml](examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml)
- [examples/fine_tuning/openvla/libero_spatial/run_train.sh](examples/fine_tuning/openvla/libero_spatial/run_train.sh)
- [src/verl_vla/models/builder.py](src/verl_vla/models/builder.py)
- [src/verl_vla/models/openvla_oft/adapter_config.py](src/verl_vla/models/openvla_oft/adapter_config.py)
- [src/verl_vla/models/openvla_oft/trainable_model.py](src/verl_vla/models/openvla_oft/trainable_model.py)
- [src/verl_vla/workers/config/model.py](src/verl_vla/workers/config/model.py)
- [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py](src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py)
- [src/verl_vla/workflows/config/actor/checkpoint/default.yaml](src/verl_vla/workflows/config/actor/checkpoint/default.yaml)
- [src/verl_vla/workflows/config/model/adapter/openvla.yaml](src/verl_vla/workflows/config/model/adapter/openvla.yaml)
- [src/verl_vla/workflows/config/model/lora/default.yaml](src/verl_vla/workflows/config/model/lora/default.yaml)
- [tests/models/openvla_oft/test_sft_adapter.py](tests/models/openvla_oft/test_sft_adapter.py)
- [tests/workflows/test_sft_entrypoint.py](tests/workflows/test_sft_entrypoint.py)

</details>



The verl-vla framework utilizes a hierarchical configuration system built on **Hydra** and a flexible resource model that maps logical distributed roles (Actor, Rollout, Environment) to physical hardware (GPU/CPU) via **Ray**. This system ensures that workflows remain independent of the specific cluster topology, allowing the same training code to run on a single workstation or a multi-node GPU cluster.

## Configuration Architecture

The configuration tree is designed to mirror runtime ownership. Each component (model, trainer, environment) owns its specific settings, while the **Workflow** configuration acts as the root that composes these sub-configs.

### Config Tree Structure
The following hierarchy represents the logical ownership of configuration values:

*   **Workflow**: Root config selecting the procedure and composing all other blocks.
*   **Cluster**: Defines worker composition (Actor, Rollout, Env).
*   **Resource**: Physical placement, node counts, and GPU/CPU allocation.
*   **ActorRolloutRef**: Model-specific training (Actor) and inference (Rollout) settings.
    *   **Model**: Defines architecture, path, and LoRA parameters [src/verl_vla/workers/config/model.py:48-76]().
    *   **Checkpoint**: Controls what payloads (model, optimizer, HF-native) are saved or restored [src/verl_vla/workflows/config/actor/checkpoint/default.yaml:8-20]().
*   **Trainer**: Algorithm-specific hyperparameters (e.g., SAC, SFT).
*   **Data**: Dataset paths, batch sizes, and embodiment-specific key mappings [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:52-57]().
*   **Ray_kwargs**: Ray initialization and runtime environment settings.

### Composable Hydra Defaults
Workflows use Hydra's `defaults` list to assemble these components. For example, an OpenVLA SFT run overrides the default model adapter to use the `openvla` specific configuration [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:15-18](). This allows the system to resolve the correct `image_key` and `prompt_template` for the specific model architecture [src/verl_vla/workflows/config/model/adapter/openvla.yaml:15-31]().

**Sources:** [src/verl_vla/workers/config/model.py:48-76](), [src/verl_vla/workflows/config/actor/checkpoint/default.yaml:1-20](), [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:1-72](), [src/verl_vla/workflows/config/model/adapter/openvla.yaml:1-31]().

---

## Model and Adapter Configuration

The configuration system includes a specialized `VLAModelConfig` that handles the transition from flat Hydra configs to the complex requirements of native VLA policies.

### VLAModelConfig and Architecture Detection
`VLAModelConfig` extends the base `HFModelConfig` to include VLA-specific fields like `adapter` and `lora` [src/verl_vla/workers/config/model.py:48-64](). During initialization, it automatically detects the `native_architecture` (e.g., `pi0`, `act`, `openvla_oft`) by inspecting the `config.json` in the model path [src/verl_vla/workers/config/model.py:92-127]().

### LoRA Configuration
The system maps a nested `lora` dictionary to the flat FSDP LoRA contract required by the underlying `verl` engine [src/verl_vla/workers/config/model.py:79-85](). Key parameters include:
*   `rank`: Set to a positive value to enable training [src/verl_vla/workflows/config/model/lora/default.yaml:8]().
*   `target_modules`: Specifies which native policy modules to wrap (e.g., `all-linear`) [src/verl_vla/workflows/config/model/lora/default.yaml:14]().
*   `merge`: Boolean determining if rollout workers consume merged weights [src/verl_vla/workflows/config/model/lora/default.yaml:26]().

**Sources:** [src/verl_vla/workers/config/model.py:48-156](), [src/verl_vla/workflows/config/model/lora/default.yaml:1-26]().

---

## Resource Model and Placement

The resource system defines how Ray workers are instantiated and pinned to hardware.

### Resource Configuration Parameters
The `ResourceConfig` (typically located under `cluster.resource`) includes:

| Field | Description |
| :--- | :--- |
| `gpus_per_node` | Number of GPUs to allocate per physical node [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:26](). |
| `workers_per_node` | Number of Ray workers to spawn per node [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:27](). |
| `resource_label` | Custom Ray resource string (e.g., "model") used for placement constraints [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:25](). |

### Checkpoint Management
The `NativePolicyFSDPCheckpointManager` handles the complexity of exporting checkpoints that remain compatible with the original model's native format (e.g., Hugging Face or Diffusers). It intercepts the `hf_model` export to ensure that LoRA adapters are saved via the PEFT API and that the base policy is exported using the adapter's `export_policy` method [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]().

**Sources:** [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:20-51](), [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]().

---

## Cluster Compositions and Data Flow

The system bridges the gap between high-level Hydra configurations and the instantiation of specific model classes via `build_vla_model`.

### Natural Language to Code Entity Space: Model Construction

```mermaid
graph TD
    subgraph "Hydra Config (YAML)"
        CFG["openvla_sft.yaml"]
        ADP["adapter: openvla"]
        LORA["lora: {rank: 32}"]
    end

    subgraph "Config Entities (verl_vla.workers.config.model)"
        VMC["VLAModelConfig"]
        CFG --> VMC
        VMC -- "detects" --> ARCH["native_architecture: openvla_oft"]
    end

    subgraph "Model Builder (verl_vla.models.builder)"
        BVM["build_vla_model"]
        VMC --> BVM
        BVM -- "if openvla_oft" --> OTM["OpenVLATrainableModel"]
    end
    
    subgraph "Native Implementation"
        OTM -- "wraps" --> NVLA["OpenVLAForActionPrediction"]
    end
```
**Sources:** [src/verl_vla/workers/config/model.py:127-128](), [src/verl_vla/models/builder.py:31-38](), [src/verl_vla/models/builder.py:154-161]().

### Data Flow: Config to Checkpoint Export

```mermaid
sequenceDiagram
    participant W as Workflow Controller
    participant CM as NativePolicyFSDPCheckpointManager
    participant A as Trainable Model Adapter
    participant P as Native PEFT/HF Policy

    W->>CM: save_checkpoint(local_path)
    CM->>CM: Extract FSDP Full State Dict
    
    alt is LoRA Training
        CM->>A: extract_policy_state_dict(state_dict)
        CM->>P: policy.save_pretrained(lora_dir)
    end

    CM->>A: export_policy(hf_dir, state_dict)
    A->>P: save_pretrained(hf_dir, state_dict)
    Note over A,P: Restores native config.json & weights
```

### Implementation Details
*   **Architecture Mapping**: The `build_vla_model` function acts as the central registry, mapping detected architecture strings to specific `TrainableModel` wrappers (e.g., `PI0TrainableModel`, `ACTTrainableModel`, `Gr00tN1d6TrainableModel`) [src/verl_vla/models/builder.py:38-161]().
*   **Override Handling**: For architectures like `PI0` or `GR00T`, `model.override_config` allows modifying internal model hyperparameters directly from the Hydra CLI [src/verl_vla/models/builder.py:26-36]().
*   **Adapter Validation**: Adapters like `OpenVLAAdapterConfig` validate runtime inputs such as `action_transform` conventions (e.g., `libero` vs `identity`) to ensure environment compatibility [src/verl_vla/models/openvla_oft/adapter_config.py:21-33]().

**Sources:** [src/verl_vla/models/builder.py:1-170](), [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126](), [src/verl_vla/models/openvla_oft/adapter_config.py:21-33]().

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml](examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml)
- [examples/fine_tuning/openvla/libero_spatial/run_train.sh](examples/fine_tuning/openvla/libero_spatial/run_train.sh)
- [src/verl_vla/models/__init__.py](src/verl_vla/models/__init__.py)
- [src/verl_vla/models/builder.py](src/verl_vla/models/builder.py)
- [src/verl_vla/models/openvla_oft/adapter_config.py](src/verl_vla/models/openvla_oft/adapter_config.py)
- [src/verl_vla/models/openvla_oft/trainable_model.py](src/verl_vla/models/openvla_oft/trainable_model.py)
- [src/verl_vla/workers/config/model.py](src/verl_vla/workers/config/model.py)
- [src/verl_vla/workers/engine/fsdp/fsdp_utils.py](src/verl_vla/workers/engine/fsdp/fsdp_utils.py)
- [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py](src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py)
- [src/verl_vla/workers/engine/fsdp/vla_impl.py](src/verl_vla/workers/engine/fsdp/vla_impl.py)
- [src/verl_vla/workflows/config/model/adapter/openvla.yaml](src/verl_vla/workflows/config/model/adapter/openvla.yaml)
- [src/verl_vla/workflows/config/model/hf_model.yaml](src/verl_vla/workflows/config/model/hf_model.yaml)
- [tests/models/openvla_oft/test_sft_adapter.py](tests/models/openvla_oft/test_sft_adapter.py)
- [tests/models/test_lora.py](tests/models/test_lora.py)
- [tests/workflows/test_sft_entrypoint.py](tests/workflows/test_sft_entrypoint.py)

</details>



The `verl-vla` library provides a unified interface for integrating Vision-Language-Action (VLA) models into high-performance distributed training workflows. Rather than forcing models into a specific framework-internal format, `verl-vla` uses a **Trainable Wrapper Pattern**. This allows native policy implementations (e.g., from Hugging Face, LeRobot, or custom research code) to be used directly while exposing the necessary hooks for FSDP2 sharding, SAC reinforcement learning, and SFT.

### Core Integration Pattern

Every supported model is wrapped in a subclass of `TrainableVLAModelBase` [src/verl_vla/models/base.py:32-46](). This wrapper acts as the bridge between the `verl` execution engine and the native policy's internal logic. Integration is driven by the `VLAModelConfig`, which automatically detects the `native_architecture` from a checkpoint's `config.json` [src/verl_vla/workers/config/model.py:92-127]().

The `build_vla_model` factory function [src/verl_vla/models/builder.py:31-32]() uses this architecture identifier to instantiate the correct trainable wrapper, such as `PI0TrainableModel` [src/verl_vla/models/builder.py:41-46](), `ACTTrainableModel` [src/verl_vla/models/builder.py:86-92](), or `OpenVLATrainableModel` [src/verl_vla/models/builder.py:171-175]().

#### Model Integration Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Config (Hydra)"]
        B["HF Checkpoint"]
    end

    subgraph "Code Entity Space"
        A --> C["VLAModelConfig"]
        B --> C
        C -- "native_architecture" --> D["build_vla_model()"]
        D --> E["TrainableVLAModelBase Wrapper"]
        
        subgraph "Training Contracts"
            E -- "implements" --> F["SupportSFTTraining"]
            E -- "implements" --> G["SupportSACTraining"]
        end
        
        E --> H["Native Policy (ACT, PI0, OpenVLA, etc.)"]
    end
```
**Sources:** [src/verl_vla/models/base.py:32-46](), [src/verl_vla/models/builder.py:31-175](), [src/verl_vla/workers/config/model.py:49-156]()

---

### Trainable Wrapper and FSDP Engine

The `TrainableVLAModelBase` defines the interface for policy execution and weight management. For distributed training, `VLAFSDPEngine` [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-53]() manages the sharding of these models using PyTorch FSDP2.

A key feature of the VLA engine is its support for **LoRA (Low-Rank Adaptation)** that only targets the native policy while keeping auxiliary heads (like critics) fully trainable. The engine handles the complexity of `switch_to_rollout` and `switch_to_train` modes, ensuring that LoRA weights are merged for efficient inference during rollouts and unmerged for gradient updates during training [src/verl_vla/workers/engine/fsdp/vla_impl.py:169-178](). It also uses `NativePolicyFSDPCheckpointManager` to ensure that exported models maintain their native format (e.g., standard PEFT or Transformers structure) rather than the internal wrapper structure [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]().

For details, see [TrainableVLAModelBase and FSDP Engine](#3.1).

**Sources:** [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-156](), [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]()

---

### Supported Model Adapters

`verl-vla` includes specialized adapters for several state-of-the-art VLA architectures. Each adapter handles the specific observation processing, action chunking, and loss computation requirements of the underlying model:

| Model Architecture | Adapter Class | Training Support |
| :--- | :--- | :--- |
| **ACT** | `ACTTrainableModel` | SFT, SAC |
| **PI0 / PI0.5** | `PI0TrainableModel` | SFT, DSRL (SAC) |
| **GR00T N1.6** | `Gr00tN1d6TrainableModel` | SFT, DSRL (SAC) |
| **OpenVLA-OFT** | `OpenVLATrainableModel` | SFT |
| **Gaussian Actor** | `GaussianActorTrainableModel` | SFT, SAC |

For details, see [Supported Model Adapters](#3.2).

**Sources:** [src/verl_vla/models/builder.py:38-175](), [src/verl_vla/models/openvla_oft/trainable_model.py:98-113](), [src/verl_vla/workers/config/model.py:104-119]()

---

### DSRL: Decoupled Steering Reinforcement Learning

For large VLA models where full fine-tuning is computationally prohibitive or risks catastrophic forgetting, `verl-vla` implements **DSRL**. In this paradigm, the base VLA policy is frozen, and a lightweight actor is trained to "steer" the initial noise of a flow-matching or diffusion-based policy. 

This system allows models like PI0.5 and GR00T to be adapted to new tasks using reinforcement learning without modifying the massive pre-trained backbone. The steering is applied to the initial latent noise before the denoising or flow-matching process begins.

For details, see [DSRL: Decoupled Steering Reinforcement Learning](#3.3).

**Sources:** [src/verl_vla/models/builder.py:38-46](), [src/verl_vla/models/builder.py:141-152]()

---

### Critic Architectures

Reinforcement learning via SAC requires value functions (Critics) to estimate the expected return of state-action pairs. `verl-vla` provides several critic backends:
* **CNN Critics:** Often used in DSRL steering for visual state representation.
* **RECAP Critics:** Discretized value models like `ReCapResNet18ValueCriticTrainableModel` used for iterative post-training [src/verl_vla/workers/config/model.py:112-115]().
* **Architecture-Specific Critics:** Integrated heads for ACT and GR00T that share the backbone features of the actor to maintain efficiency.

For details, see [Critic Architectures](#3.4).

#### Critic Integration Map
```mermaid
graph LR
    subgraph "Training Workflow"
        TR["RobRaySACTrainer"]
    end

    subgraph "Code Entities"
        TR --> SM["SupportSACTraining"]
        SM -- "calls" --> GV["sac_get_critic_value()"]
        SM -- "calls" --> FC["sac_forward_critic()"]
        
        subgraph "Implementations"
            FC --> R18["ReCapResNet18ValueCritic"]
            FC --> GRT["Gr00tTransformerCritic"]
            FC --> CNN["DSRLCNNEncoder"]
        end
    end
```
**Sources:** [src/verl_vla/models/base.py:59-65](), [src/verl_vla/models/base.py:85-110](), [src/verl_vla/workers/config/model.py:112-115]()

---

# Page: TrainableVLAModelBase and FSDP Engine

# TrainableVLAModelBase and FSDP Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml](examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml)
- [examples/fine_tuning/openvla/libero_spatial/run_train.sh](examples/fine_tuning/openvla/libero_spatial/run_train.sh)
- [src/verl_vla/models/__init__.py](src/verl_vla/models/__init__.py)
- [src/verl_vla/models/builder.py](src/verl_vla/models/builder.py)
- [src/verl_vla/models/openvla_oft/adapter_config.py](src/verl_vla/models/openvla_oft/adapter_config.py)
- [src/verl_vla/models/openvla_oft/trainable_model.py](src/verl_vla/models/openvla_oft/trainable_model.py)
- [src/verl_vla/workers/config/model.py](src/verl_vla/workers/config/model.py)
- [src/verl_vla/workers/engine/fsdp/fsdp_utils.py](src/verl_vla/workers/engine/fsdp/fsdp_utils.py)
- [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py](src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py)
- [src/verl_vla/workers/engine/fsdp/vla_impl.py](src/verl_vla/workers/engine/fsdp/vla_impl.py)
- [src/verl_vla/workflows/config/model/adapter/openvla.yaml](src/verl_vla/workflows/config/model/adapter/openvla.yaml)
- [src/verl_vla/workflows/config/model/hf_model.yaml](src/verl_vla/workflows/config/model/hf_model.yaml)
- [tests/models/openvla_oft/test_sft_adapter.py](tests/models/openvla_oft/test_sft_adapter.py)
- [tests/models/test_lora.py](tests/models/test_lora.py)
- [tests/workflows/test_sft_entrypoint.py](tests/workflows/test_sft_entrypoint.py)

</details>



This section describes the core model abstraction and distributed execution engine used in `verl-vla`. The system is designed to wrap native VLA (Vision-Language-Action) policies, such as PI0, ACT, and OpenVLA, into a unified interface compatible with `verl`'s distributed training workflows while preserving the ability to export native checkpoints.

## TrainableVLAModelBase

The `TrainableVLAModelBase` class is the fundamental wrapper for all models in the library. It acts as a bridge between the raw policy (e.g., a `lerobot` ACT policy or a `diffusers` PI0 model) and the `verl` trainers.

### Model Contracts

To support different training paradigms, models implement specific contracts:

*   **SupportSFTTraining**: Defines the `sft_loss` interface used for Supervised Fine-Tuning. It includes a `sft_init` method that registers the loss function with FSDP forward hooks [src/verl_vla/models/base.py:159-178]().
*   **SupportSACTraining**: Defines the interface for Soft Actor-Critic RL. This includes methods for sampling actions, computing Q-values (critic), and updating target networks via Polyak averaging [src/verl_vla/models/base.py:32-157]().

### LoRA Integration
`TrainableVLAModelBase` provides a unified `apply_lora` method that applies Parameter-Efficient Fine-Tuning (PEFT) specifically to the native policy backbone while keeping auxiliary training heads (like SAC critics) fully trainable [src/verl_vla/models/base.py:284-290]().

**Sources:** [src/verl_vla/models/base.py:15-290](), [tests/models/test_lora.py:33-64]()

## VLAFSDPEngine

The `VLAFSDPEngine` is a specialized implementation of the `verl` `FSDPEngine` tailored for VLA models. It utilizes PyTorch FSDP2 (`fully_shard` API) to handle distributed parameters and gradients.

### Key Implementation Details

| Feature | Implementation Detail |
| :--- | :--- |
| **FSDP Strategy** | Exclusively supports `fsdp2` for VLA models [src/verl_vla/workers/engine/fsdp/vla_impl.py:89-91](). |
| **Wrapping Policy** | Uses a custom `apply_fsdp2` that avoids wrapping individual `nn.Embedding` modules. This prevents `DTensor` mismatches in native policies that access `.weight` directly [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:25-39](). |
| **LoRA Merging** | Requires `model.lora.merge=True`. Weights are merged before rollout to ensure the rollout worker (which may be on a different mesh) sees the updated parameters [src/verl_vla/workers/engine/fsdp/vla_impl.py:136-137](). |
| **State Management** | Manages `switch_to_rollout` and `switch_to_train` transitions, including RNG state preservation and parameter unharding [src/verl_vla/workers/engine/fsdp/vla_impl.py:183-228](). |

### Model Building Flow
The engine uses `build_vla_model` to instantiate the architecture based on the `native_architecture` detected in the checkpoint's `config.json` [src/verl_vla/workers/engine/fsdp/vla_impl.py:69-86](). `VLAModelConfig` performs the initial detection by inspecting `_class_name` or `model_type` in the checkpoint metadata [src/verl_vla/workers/config/model.py:92-127]().

**Code Entity Space: Model Construction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Config"] --> B["Model Loading"]
    end

    subgraph "Code Entity Space"
        B --> C["VLAModelConfig"]
        C --> D["build_vla_model"]
        D --> E["PI0TrainableModel"]
        D --> F["ACTTrainableModel"]
        D --> G["OpenVLATrainableModel"]
        D --> H["Gr00tN1d6TrainableModel"]
        D --> I["GaussianActorTrainableModel"]
    end
    
    C -- "detects architecture" --> D
    D -- "imports from" --> E
    D -- "imports from" --> F
    D -- "imports from" --> G
    D -- "imports from" --> H
    D -- "imports from" --> I
```
**Sources:** [src/verl_vla/workers/engine/fsdp/vla_impl.py:48-156](), [src/verl_vla/models/builder.py:31-180](), [src/verl_vla/workers/config/model.py:49-128]()

## Checkpoint Management

`NativePolicyFSDPCheckpointManager` handles the complexities of saving FSDP-sharded models back into standard formats.

### Native Policy Export
When saving a checkpoint, the manager:
1.  Summons the full parameters across the FSDP mesh [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:97-112]().
2.  Optionally merges LoRA weights into the base model using `merged_lora_context` [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:107-110]().
3.  Calls the model's `export_policy` or `save_pretrained` method to write files (e.g., `model.safetensors`) that are compatible with the original model's ecosystem (e.g., LeRobot or Hugging Face) [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:114-124]().

**Sources:** [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126](), [src/verl_vla/models/base.py:226-234]()

## Integrating a New Model

To integrate a new VLA architecture, the following steps are required:

1.  **Define a Trainable Wrapper**: Create a class inheriting from `TrainableVLAModelBase` [src/verl_vla/models/openvla_oft/trainable_model.py:98-109]().
2.  **Implement Contracts**: Implement `SupportSFTTraining` (mandatory for SFT) or `SupportSACTraining` (for RL) [src/verl_vla/models/openvla_oft/trainable_model.py:98-110]().
3.  **Update the Builder**: Add the architecture detection logic to `VLAModelConfig` [src/verl_vla/workers/config/model.py:99-127]() and the instantiation logic to `build_vla_model` [src/verl_vla/models/builder.py:31-180]().
4.  **Configure FSDP Wrapping**: Specify the transformer layer class names in the Hydra config under `fsdp_config.wrap_policy.transformer_layer_cls_to_wrap` to ensure efficient sharding [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml:39-42]().

**System Data Flow: FSDP to Native Export**
```mermaid
graph LR
    subgraph "Distributed Mesh (FSDP2)"
        P1["Rank 0 Shard"]
        P2["Rank 1 Shard"]
    end

    subgraph "Checkpoint Manager"
        SM["get_fsdp_full_state_dict"]
        MA["merged_lora_context"]
        EP["export_policy"]
    end

    subgraph "Disk"
        F1["policy.safetensors"]
        F2["config.json"]
    end

    P1 & P2 --> SM
    SM --> MA
    MA --> EP
    EP --> F1 & F2
```
**Sources:** [src/verl_vla/workers/engine/fsdp/vla_impl.py:158-181](), [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:82-124](), [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:25-58]()

---

# Page: Supported Model Adapters

# Supported Model Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hf_models/act_piper/config.json](assets/hf_models/act_piper/config.json)
- [assets/hf_models/act_piper/initialization.json](assets/hf_models/act_piper/initialization.json)
- [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml](examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml)
- [examples/fine_tuning/openvla/libero_spatial/run_train.sh](examples/fine_tuning/openvla/libero_spatial/run_train.sh)
- [src/verl_vla/models/AGENTS.md](src/verl_vla/models/AGENTS.md)
- [src/verl_vla/models/act_torch/adapter_config.py](src/verl_vla/models/act_torch/adapter_config.py)
- [src/verl_vla/models/act_torch/policy/__init__.py](src/verl_vla/models/act_torch/policy/__init__.py)
- [src/verl_vla/models/act_torch/policy/base.py](src/verl_vla/models/act_torch/policy/base.py)
- [src/verl_vla/models/act_torch/policy/libero_policy.py](src/verl_vla/models/act_torch/policy/libero_policy.py)
- [src/verl_vla/models/act_torch/policy/piper_policy.py](src/verl_vla/models/act_torch/policy/piper_policy.py)
- [src/verl_vla/models/act_torch/processor.py](src/verl_vla/models/act_torch/processor.py)
- [src/verl_vla/models/act_torch/trainable_model.py](src/verl_vla/models/act_torch/trainable_model.py)
- [src/verl_vla/models/builder.py](src/verl_vla/models/builder.py)
- [src/verl_vla/models/gaussian_actor/modeling.py](src/verl_vla/models/gaussian_actor/modeling.py)
- [src/verl_vla/models/gaussian_actor/trainable_model.py](src/verl_vla/models/gaussian_actor/trainable_model.py)
- [src/verl_vla/models/gr00t_n1d6/adapter_config.py](src/verl_vla/models/gr00t_n1d6/adapter_config.py)
- [src/verl_vla/models/gr00t_n1d6/critic/__init__.py](src/verl_vla/models/gr00t_n1d6/critic/__init__.py)
- [src/verl_vla/models/gr00t_n1d6/critic/backends.py](src/verl_vla/models/gr00t_n1d6/critic/backends.py)
- [src/verl_vla/models/gr00t_n1d6/trainable_model.py](src/verl_vla/models/gr00t_n1d6/trainable_model.py)
- [src/verl_vla/models/openvla_oft/adapter_config.py](src/verl_vla/models/openvla_oft/adapter_config.py)
- [src/verl_vla/models/openvla_oft/trainable_model.py](src/verl_vla/models/openvla_oft/trainable_model.py)
- [src/verl_vla/models/pi0_torch/adapter_config.py](src/verl_vla/models/pi0_torch/adapter_config.py)
- [src/verl_vla/models/pi0_torch/critic/__init__.py](src/verl_vla/models/pi0_torch/critic/__init__.py)
- [src/verl_vla/models/pi0_torch/critic/critic_cnn.py](src/verl_vla/models/pi0_torch/critic/critic_cnn.py)
- [src/verl_vla/models/pi0_torch/trainable_model.py](src/verl_vla/models/pi0_torch/trainable_model.py)
- [src/verl_vla/workers/config/model.py](src/verl_vla/workers/config/model.py)
- [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py](src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py)
- [src/verl_vla/workflows/config/actor/sac_actor.yaml](src/verl_vla/workflows/config/actor/sac_actor.yaml)
- [src/verl_vla/workflows/config/model/adapter/act.yaml](src/verl_vla/workflows/config/model/adapter/act.yaml)
- [src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml](src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml)
- [src/verl_vla/workflows/config/model/adapter/gaussian_actor.yaml](src/verl_vla/workflows/config/model/adapter/gaussian_actor.yaml)
- [src/verl_vla/workflows/config/model/adapter/gr00t.yaml](src/verl_vla/workflows/config/model/adapter/gr00t.yaml)
- [src/verl_vla/workflows/config/model/adapter/openvla.yaml](src/verl_vla/workflows/config/model/adapter/openvla.yaml)
- [src/verl_vla/workflows/config/model/adapter/pi0.yaml](src/verl_vla/workflows/config/model/adapter/pi0.yaml)
- [src/verl_vla/workflows/config/model/override/gr00t.yaml](src/verl_vla/workflows/config/model/override/gr00t.yaml)
- [tests/models/act_torch/test_native_artifact.py](tests/models/act_torch/test_native_artifact.py)
- [tests/models/act_torch/test_training_contracts.py](tests/models/act_torch/test_training_contracts.py)
- [tests/models/gaussian_actor/test_integration.py](tests/models/gaussian_actor/test_integration.py)
- [tests/models/openvla_oft/test_sft_adapter.py](tests/models/openvla_oft/test_sft_adapter.py)
- [tests/models/pi0_torch/test_dsrl_cnn_critic.py](tests/models/pi0_torch/test_dsrl_cnn_critic.py)
- [tests/models/test_dsrl_noise_actor.py](tests/models/test_dsrl_noise_actor.py)
- [tests/workflows/test_sft_entrypoint.py](tests/workflows/test_sft_entrypoint.py)

</details>



The `verl-vla` framework integrates various Vision-Language-Action (VLA) models through a standardized adapter pattern. Each supported model is wrapped in a class inheriting from `TrainableVLAModelBase` [src/verl_vla/models/base.py](), which implements the necessary contracts for Supervised Fine-Tuning (`SupportSFTTraining`) and Reinforcement Learning (`SupportSACTraining` and `SupportFPOTraining`).

These adapters manage embodiment-specific observation/action spaces, normalization statistics, and internal architectural differences (e.g., Flow-Matching vs. Transformers) while providing a unified API to the `verl-vla` trainers.

## 1. PI0 and PI0.5 (Flow-Matching)

The PI0 adapter supports both the original PI0 and the improved PI0.5 flow-matching architectures. It utilizes a flow-based sampling process to generate actions and is the primary target for Decoupled Steering Reinforcement Learning (DSRL).

### Implementation Details
The `PI0TrainableModel` [src/verl_vla/models/pi0_torch/trainable_model.py:84-89]() wraps the `PI0Policy` [src/verl_vla/models/pi0_torch/trainable_model.py:90-100](). It handles complex input transformations including image resizing (224x224), prompt tokenization, and quantile-based normalization for PI0.5 [src/verl_vla/models/pi0_torch/trainable_model.py:142-150]().

**Key Capabilities:**
*   **Flow-SDE Sampling:** Supports stochastic action generation via Flow-SDE with configurable noise levels [src/verl_vla/models/pi0_torch/trainable_model.py:152-158]().
*   **Embodiment Handling:** Dynamically switches between `libero`, `arena`, and `lerobot` embodiments via the `embodiment` config field [src/verl_vla/models/pi0_torch/trainable_model.py:125-125]().
*   **Critic Backends:** Supports multiple critic architectures for SAC, including `cnn`, `cross_attn`, `mean_pool`, and `multi_cross_attn` [src/verl_vla/models/pi0_torch/trainable_model.py:53-58]().
*   **FPO Support:** Implements `SupportFPOTraining` using a `PI0FPOValueHead` to predict state values from the pooled transformer prefix [src/verl_vla/models/pi0_torch/trainable_model.py:134-139]().

### Configuration Reference
| Field | Type | Description |
| :--- | :--- | :--- |
| `pi05_enabled` | bool | Enables PI0.5 specific logic (e.g., quantile normalization) [src/verl_vla/models/pi0_torch/trainable_model.py:99](). |
| `flow_sde_enable` | bool | Enables Flow-SDE sampling during rollouts [src/verl_vla/models/pi0_torch/trainable_model.py:154](). |
| `norm_stats_path` | str | Path to `norm_stats.json` containing state/action statistics [src/verl_vla/models/pi0_torch/trainable_model.py:104-118](). |

**Sources:** [src/verl_vla/models/pi0_torch/trainable_model.py:84-160](), [src/verl_vla/models/pi0_torch/adapter_config.py:79-123](), [src/verl_vla/workflows/config/model/adapter/pi0.yaml:28-113]()

---

## 2. GR00T N1.6

The GR00T adapter provides a bridge to the official GR00T N1.6 policy. It is designed to be fully compatible with upstream Hugging Face artifacts while enabling distributed RL training via `verl-vla`.

### Architecture and Data Flow
The `Gr00tN1d6TrainableModel` [src/verl_vla/models/gr00t_n1d6/trainable_model.py:87-89]() manages the interface between the `Gr00tN1d6` policy and the RL environment. It includes specific patches for handling meta-initialized Beta distributions on CPU to ensure FSDP compatibility during initialization [src/verl_vla/models/gr00t_n1d6/trainable_model.py:52-79]().

### GR00T Entity Mapping
The following diagram illustrates how GR00T internal components are associated with the `verl-vla` adapter entities.

**GR00T Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["GR00T Policy Architecture"]
        B["Action Head"]
        C["Vision-Language Backbone"]
    end

    subgraph "Code Entity Space"
        A --- D["Gr00tN1d6TrainableModel"]
        D --- E["GR00TN16Adapter"]
        E --- F["Gr00tN1d6"]
        F --- G["action_head"]
        F --- H["backbone"]
    end
```

**Sources:** [src/verl_vla/models/gr00t_n1d6/trainable_model.py:87-149](), [src/verl_vla/models/gr00t_n1d6/adapter_config.py:1-40](), [src/verl_vla/models/gr00t_n1d6/gr00t_adapter.py:1-37]()

---

## 3. ACT (Action Chunking Transformer)

The ACT adapter wraps the LeRobot implementation of the Action Chunking Transformer. Unlike the flow-matching models, ACT is a deterministic (or VAE-based) transformer that predicts sequences of actions.

### Implementation Details
The `ACTTrainableModel` [src/verl_vla/models/act_torch/trainable_model.py:40-41]() handles the embedding of image and state prefixes into the transformer latent space.
*   **Prefix Embedding:** The `embed_prefix` function [src/verl_vla/models/act_torch/trainable_model.py:144-172]() projects camera features, robot state, and environment state into tokens that are consumed by the ACT encoder.
*   **Chunking:** It natively supports the action chunking execution pattern, allowing the user to configure a specific `action_chunk_size` for rollouts [src/verl_vla/models/act_torch/trainable_model.py:72-84]().
*   **SAC Support:** Can be extended with a critic for SAC updates, defaulting to the `mean_pool` backend [src/verl_vla/models/act_torch/trainable_model.py:57-68]().

**Sources:** [src/verl_vla/models/act_torch/trainable_model.py:40-68](), [src/verl_vla/models/act_torch/trainable_model.py:144-172](), [src/verl_vla/workflows/config/model/adapter/act.yaml:8-48]()

---

## 4. OpenVLA-OFT

The OpenVLA adapter integrates the Prismatic-based OpenVLA model with Orthogonal Fine-Tuning (OFT) capabilities. It is optimized for SFT on manipulation tasks like LIBERO.

### Data Flow and Normalization
The `OpenVLATrainableModel` [src/verl_vla/models/openvla_oft/trainable_model.py:98-100]() manages the interaction with the `OpenVLAForActionPrediction` policy.
*   **Action Statistics:** Loads dataset-specific action statistics to handle the un-normalization required for different environment boundaries (e.g., LIBERO) [src/verl_vla/models/openvla_oft/trainable_model.py:44-67]().
*   **Input Processing:** Uses a `PrismaticProcessor` to handle vision-language tokenization and image preprocessing [src/verl_vla/models/openvla_oft/trainable_model.py:136-174]().
*   **Checkpoint Export:** Integrates with `NativePolicyFSDPCheckpointManager` [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-67]() to ensure that saved models maintain the native Hugging Face format for downstream use.

**OpenVLA Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OpenVLA Model"]
        B["Action Predictor"]
        C["Vision Encoder"]
    end

    subgraph "Code Entity Space"
        A --- D["OpenVLATrainableModel"]
        D --- E["OpenVLAForActionPrediction"]
        E --- F["PrismaticProcessor"]
        E --- G["LlavaMetaForCausalLM"]
    end
```

**Sources:** [src/verl_vla/models/openvla_oft/trainable_model.py:98-126](), [src/verl_vla/workers/config/model.py:133-147](), [src/verl_vla/workflows/config/model/adapter/openvla.yaml:1-31]()

---

## 5. Gaussian Actor

The Gaussian Actor is a standalone single-step SAC policy adapter, primarily used for baselines or simpler manipulation tasks. It is based on LeRobot's `GaussianActorPolicy`.

### Architecture
*   **Critic Ensemble:** The adapter includes a `GaussianCriticEnsemble` which maintains multiple Q-heads for SAC training.
*   **Independent Encoders:** To prevent SAC updates from destabilizing pretrained features, the critic can own an independent encoder.

**Gaussian Actor Logic Flow**
```mermaid
graph LR
    subgraph "Observation Processing"
        OBS["DataProto Obs"] --> PRE["preprocessor"]
        PRE --> ENC["GaussianActorObservationEncoder"]
    end

    subgraph "Policy Execution"
        ENC --> ACTOR["GaussianActorPolicy"]
        ACTOR --> DIST["TanhMultivariateNormalDiag"]
        DIST --> SAMP["sac_sample_actions"]
    end

    subgraph "Training Updates"
        SAMP --> SFT["sft_loss (MSE)"]
        SAMP --> SAC["sac_forward_actor (Q-max)"]
    end
```

**Sources:** [src/verl_vla/models/builder.py:94-139](), [src/verl_vla/workflows/config/model/adapter/gaussian_actor.yaml:1-24]()

---

## 6. DSRL Steering (Decoupled Steering RL)

DSRL is a specialized adapter configuration that can be applied to flow-matching models (PI0 and GR00T). It freezes the base VLA and trains a lightweight "Noise Actor" to steer the initial noise $x_0$ of the flow-matching process.

### Noise Actor Architectures
DSRL supports three types of noise actors:
1.  **MLP:** A standard multi-layer perceptron over projected features.
2.  **Transformer:** Uses a transformer encoder to handle temporal dependencies in the noise chunk.
3.  **CNN:** A pixel-to-noise architecture that processes raw observations directly via `PI0CNNCriticBackend` style encoders [src/verl_vla/models/pi0_torch/critic/critic_cnn.py]().

### Steering Logic
The `DSRLSteering` module [src/verl_vla/models/dsrl/steering.py]() (referenced in [src/verl_vla/models/pi0_torch/trainable_model.py:34]()) intercepts the flow-matching loop. Instead of sampling $x_0 \sim \mathcal{N}(0, I)$, it uses a steered noise vector produced by the noise actor.

**Sources:** [src/verl_vla/models/pi0_torch/trainable_model.py:152-158](), [src/verl_vla/models/gr00t_n1d6/trainable_model.py:130-132](), [src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml:15-59]()

---

# Page: DSRL: Decoupled Steering Reinforcement Learning

# DSRL: Decoupled Steering Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/images/pi05-libero-spatial-task2-dsrl-eval.png](docs/_static/images/pi05-libero-spatial-task2-dsrl-eval.png)
- [docs/_static/images/pi05-libero-spatial-task9-dsrl-eval.png](docs/_static/images/pi05-libero-spatial-task9-dsrl-eval.png)
- [docs/reinforcement-learning/dsrl/pi05/index.md](docs/reinforcement-learning/dsrl/pi05/index.md)
- [docs/reinforcement-learning/dsrl/pi05/libero-spatial.md](docs/reinforcement-learning/dsrl/pi05/libero-spatial.md)
- [examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/dsrl.yaml](examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/dsrl.yaml)
- [examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task2.sh](examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task2.sh)
- [examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task9.sh](examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task9.sh)
- [src/verl_vla/models/dsrl/__init__.py](src/verl_vla/models/dsrl/__init__.py)
- [src/verl_vla/models/dsrl/actor/__init__.py](src/verl_vla/models/dsrl/actor/__init__.py)
- [src/verl_vla/models/dsrl/actor/cnn.py](src/verl_vla/models/dsrl/actor/cnn.py)
- [src/verl_vla/models/dsrl/actor/cnn_encoder.py](src/verl_vla/models/dsrl/actor/cnn_encoder.py)
- [src/verl_vla/models/dsrl/actor/mlp.py](src/verl_vla/models/dsrl/actor/mlp.py)
- [src/verl_vla/models/dsrl/actor/transformer.py](src/verl_vla/models/dsrl/actor/transformer.py)
- [src/verl_vla/models/dsrl/config.py](src/verl_vla/models/dsrl/config.py)
- [src/verl_vla/models/dsrl/steering.py](src/verl_vla/models/dsrl/steering.py)
- [src/verl_vla/models/gr00t_n1d6/trainable_model.py](src/verl_vla/models/gr00t_n1d6/trainable_model.py)
- [src/verl_vla/models/pi0_torch/adapter_config.py](src/verl_vla/models/pi0_torch/adapter_config.py)
- [src/verl_vla/models/pi0_torch/critic/__init__.py](src/verl_vla/models/pi0_torch/critic/__init__.py)
- [src/verl_vla/models/pi0_torch/critic/critic_cnn.py](src/verl_vla/models/pi0_torch/critic/critic_cnn.py)
- [src/verl_vla/models/pi0_torch/trainable_model.py](src/verl_vla/models/pi0_torch/trainable_model.py)
- [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml](src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml)
- [src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml](src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml)
- [src/verl_vla/workflows/config/model/adapter/pi0.yaml](src/verl_vla/workflows/config/model/adapter/pi0.yaml)
- [tests/models/pi0_torch/test_dsrl_cnn_critic.py](tests/models/pi0_torch/test_dsrl_cnn_critic.py)
- [tests/models/test_dsrl_noise_actor.py](tests/models/test_dsrl_noise_actor.py)

</details>



Decoupled Steering Reinforcement Learning (DSRL) is a specialized reinforcement learning method implemented in `verl-vla` for post-training flow-matching VLA models (such as PI0 and GR00T). Instead of fine-tuning the massive backbone of the VLA, DSRL freezes the base policy and trains a lightweight **Noise Actor** to steer the initial noise ($x_0$) used during the flow-matching inference process [src/verl_vla/models/dsrl/config.py:7-12]().

## Overview of the DSRL Method

In standard flow-matching or diffusion-based VLAs, actions are generated by iteratively de-noising a random sample $x_0 \sim \mathcal{N}(0, I)$. DSRL replaces this random sample with a learned distribution $\pi_{\phi}(x_0 | s)$, where $\phi$ represents the parameters of a small MLP, Transformer, or CNN. By steering the starting point of the flow-matching ODE/SDE, the agent can adapt the behavior of the frozen VLA to maximize external rewards without catastrophic forgetting or high computational overhead [src/verl_vla/models/dsrl/config.py:83-86]().

### DSRL Steering Pipeline
The steering process is managed by the `DSRLSteering` module [src/verl_vla/models/dsrl/steering.py:25-28](). It acts as a container for the noise actor and provides a unified interface for sampling latent noise during rollouts and selecting noise from replay buffers for training.

### Data Flow: Steering to Action
1.  **Observation Processing**: The VLA backbone (frozen) extracts features from images and states.
2.  **Noise Sampling**: The `DSRLNoiseActor` takes these features and outputs a latent noise vector $x_0$ [src/verl_vla/models/dsrl/actor/mlp.py:65-70]().
3.  **Flow-Matching**: The frozen VLA action head uses this steered $x_0$ as the starting point for its integration steps (e.g., Euler or Flow-SDE) [src/verl_vla/models/pi0_torch/trainable_model.py:168-175]().
4.  **Action Execution**: The resulting de-noised chunk is sent to the environment.

### Code-to-System Mapping: DSRL Components
The following diagram maps the logical DSRL components to their specific implementation classes in the codebase.

**Diagram: DSRL Code Entity Mapping**
```mermaid
graph TD
    subgraph "Steering Module"
        STEER["DSRLSteering (steering.py)"]
        CONFIG["DSRLSteeringConfig (config.py)"]
    end

    subgraph "Actor Architectures (actor/)"
        MLP["DSRLNoiseActor (mlp.py)"]
        TR["DSRLTransformerNoiseActor (transformer.py)"]
        CNN["DSRLCNNActor (cnn.py)"]
    end

    subgraph "Adapter Integration"
        PI0["PI0TrainableModel (pi0_torch/trainable_model.py)"]
        GR00T["Gr00tN1d6TrainableModel (gr00t_n1d6/trainable_model.py)"]
    end

    STEER --> MLP
    STEER --> TR
    STEER --> CNN
    PI0 --> STEER
    GR00T --> STEER
    CONFIG -.-> STEER
```
Sources: [src/verl_vla/models/dsrl/steering.py:18-25](), [src/verl_vla/models/dsrl/config.py:75-82](), [src/verl_vla/models/pi0_torch/trainable_model.py:158-160]()

## DSRL Noise Actor

The `DSRLNoiseActor` is a stochastic policy that outputs the initial noise $x_0$. It supports three primary architectures, selectable via `dsrl.actor_type` in the configuration [src/verl_vla/models/dsrl/config.py:91-92]().

| Architecture | Class | Use Case |
| :--- | :--- | :--- |
| **MLP** | `DSRLNoiseActor` | Standard DSRL; uses VLA-extracted features and proprioception [src/verl_vla/models/dsrl/actor/mlp.py:19-22](). |
| **Transformer** | `DSRLTransformerNoiseActor` | Complex temporal steering over the action horizon [src/verl_vla/models/dsrl/actor/transformer.py:18-20](). |
| **CNN** | `DSRLCNNActor` | Official-style DSRL; learns features directly from raw pixels [src/verl_vla/models/dsrl/actor/cnn.py:18-20](). |

### Key Parameters
- `noise_per_step`: If `False`, one noise vector is broadcast across the action chunk. If `True`, a unique noise vector is predicted for every step in the horizon [src/verl_vla/models/dsrl/config.py:93-95]().
- `noise_bound`: A `tanh` bound applied to the sampled noise (typically 1.0) to keep $x_0$ within the VLA's expected distribution [src/verl_vla/models/dsrl/config.py:96-97]().
- `rollout_noise_scale`: An optional multiplier for Gaussian exploration during online rollouts [src/verl_vla/models/dsrl/config.py:98-100]().

Sources: [src/verl_vla/models/dsrl/config.py:83-104](), [src/verl_vla/models/dsrl/steering.py:18-22]()

## Model Integration: PI0 and GR00T

Both `PI0TrainableModel` and `Gr00tN1d6TrainableModel` implement the `SupportSACTraining` contract to enable DSRL.

### PI0 Implementation
In `PI0TrainableModel`, DSRL is initialized if `config.dsrl.enabled` is true [src/verl_vla/models/pi0_torch/trainable_model.py:159-160](). The adapter captures the backbone features (2048-dim for PI0) and passes them to the `DSRLSteering` module. 

A critical constraint is that DSRL is **mutually exclusive** with Flow-SDE; the adapter will raise a `ValueError` if both are enabled [src/verl_vla/models/pi0_torch/trainable_model.py:160-162]().

### GR00T Implementation
`Gr00tN1d6TrainableModel` integrates DSRL by mapping the GR00T backbone embedding (2048-dim) and proprioception state to the steering module [src/verl_vla/models/gr00t_n1d6/trainable_model.py:112-132](). The critic in GR00T DSRL is configured to score the steering noise $x_0$ rather than the final action, matching the dimension of the noise actor's output [src/verl_vla/models/gr00t_n1d6/trainable_model.py:135-143]().

**Diagram: Data Flow in DSRL Integration**
```mermaid
sequenceDiagram
    participant Env as Environment
    participant VLA as VLA Backbone (Frozen)
    participant Actor as DSRLNoiseActor (Trainable)
    participant Head as VLA Action Head (Frozen)

    Env->>VLA: Observation (Images, State)
    VLA->>Actor: Latent Features (z)
    Actor->>Actor: sample x0 ~ pi(x0 | z, s)
    Actor->>Head: Steered Noise (x0)
    Head->>Head: Flow-Matching Integration
    Head->>Env: Action Chunk
```
Sources: [src/verl_vla/models/pi0_torch/trainable_model.py:168-175](), [src/verl_vla/models/dsrl/steering.py:51-65]()

## Critic Architectures for DSRL

DSRL typically uses a specialized critic to evaluate the quality of the steering noise. While standard VLA critics (Cross-Attention, Mean-Pool) can be used, the official DSRL pipeline often utilizes the **CNN Critic** (`PI0CNNCriticBackend`) [src/verl_vla/models/pi0_torch/trainable_model.py:52-57]().

- **Input**: The CNN critic encodes RGB observations using a small encoder (`DSRLCNNEncoder`) and concatenates the steering noise $x_0$ to predict Q-values [src/verl_vla/models/dsrl/actor/cnn_encoder.py:18-20]().
- **Ensemble**: It supports an ensemble of Q-heads (default 10) to improve value estimation stability [src/verl_vla/models/pi0_torch/adapter_config.py:23-29]().

Sources: [src/verl_vla/models/pi0_torch/trainable_model.py:52-57](), [src/verl_vla/models/pi0_torch/adapter_config.py:21-38]()

## Configuration Example

DSRL is configured via Hydra by composing the `dsrl` adapter settings. Below is a representative configuration snippet for a PI0-based DSRL run.

```yaml
# dsrl.yaml
model:
  adapter:
    dsrl:
      enabled: True
      actor_type: mlp
      noise_per_step: False
      noise_bound: 1.0
      mlp:
        hidden_dims: [256, 256, 256]
    critic:
      enabled: True
      type: cnn
      cnn:
        head_num: 10
        latent_dim: 50
```
Sources: [src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml:35-55](), [src/verl_vla/workflows/config/model/adapter/pi0.yaml:37-44]()

---

# Page: Critic Architectures

# Critic Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hf_models/recap_resnet18_value_critic/config.json](assets/hf_models/recap_resnet18_value_critic/config.json)
- [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py](src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py)
- [src/verl_vla/models/pi0_torch/critic/critic_mean_pool.py](src/verl_vla/models/pi0_torch/critic/critic_mean_pool.py)
- [src/verl_vla/models/pi0_torch/critic/critic_multi_cross_attn.py](src/verl_vla/models/pi0_torch/critic/critic_multi_cross_attn.py)
- [src/verl_vla/models/recap_resnet18_value_critic/__init__.py](src/verl_vla/models/recap_resnet18_value_critic/__init__.py)
- [src/verl_vla/models/recap_resnet18_value_critic/configuration_recap_resnet18_value_critic.py](src/verl_vla/models/recap_resnet18_value_critic/configuration_recap_resnet18_value_critic.py)
- [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py](src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py)
- [src/verl_vla/models/recap_value_critic/__init__.py](src/verl_vla/models/recap_value_critic/__init__.py)
- [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py](src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py)
- [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py](src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py)
- [src/verl_vla/utils/models/__init__.py](src/verl_vla/utils/models/__init__.py)
- [src/verl_vla/utils/models/value_head.py](src/verl_vla/utils/models/value_head.py)
- [src/verl_vla/workers/config/__init__.py](src/verl_vla/workers/config/__init__.py)
- [src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml](src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml)
- [src/verl_vla/workflows/config/model/override/recap_value_model.yaml](src/verl_vla/workflows/config/model/override/recap_value_model.yaml)
- [src/verl_vla/workflows/config/train/recap/train_value_model.yaml](src/verl_vla/workflows/config/train/recap/train_value_model.yaml)
- [src/verl_vla/workflows/train/recap/value_infer.py](src/verl_vla/workflows/train/recap/value_infer.py)

</details>



Critic models in `verl-vla` provide state-action value estimates ($Q(s, a)$) for Soft Actor-Critic (SAC) training and state-value estimates ($V(s)$) for RECAP post-training. The architecture varies based on the underlying VLA model, ranging from lightweight CNN-based encoders to large-scale transformer-based value models.

## SAC Critic Backends

In SAC training, the critic evaluates the quality of actions taken by the actor. These critics are typically integrated into the model wrapper (e.g., `PI0TrainableModel`) and share the vision/language backbone features with the actor to reduce computation.

### Cross-Attention Critic
The `CrossAttentionCriticGroup` is a sophisticated backend that uses a learned `state_token` to pool variable-length prefix embeddings (vision and language tokens) via cross-attention before concatenating them with proprioception and actions.

*   **Implementation**: `CrossAttentionCriticGroup` [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py:26-70]()
*   **Data Flow**:
    1.  A `critic_state_token` acts as the query for `nn.MultiheadAttention` [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py:92-105]().
    2.  The keys and values are the `prefix_embs` (backbone features).
    3.  The pooled output is concatenated with `states` (proprioception) and `flattened_actions` [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py:135-136]().
    4.  The result passes through multiple `MLP` heads to produce Q-values.

### Multi-Task Critic
For training on diverse datasets, the `MultiCrossAttentionCritic` allows routing different tasks to specific critic instances within a `nn.ModuleList`.

*   **Implementation**: `MultiCrossAttentionCritic` [src/verl_vla/models/pi0_torch/critic/critic_multi_cross_attn.py:26-51]()
*   **Routing**: The `_resolve_critic_ids` function maps `task_ids` to specific critic indices based on a `task_to_critic` configuration [src/verl_vla/models/pi0_torch/critic/critic_multi_cross_attn.py:53-70]().

### Mean-Pool Critic
A simpler alternative to cross-attention, the `MeanPoolCriticGroup` averages the prefix embeddings across the sequence dimension before passing them to the MLP heads.
*   **Implementation**: `MeanPoolCriticGroup` [src/verl_vla/models/pi0_torch/critic/critic_mean_pool.py:26-53]()
*   **Pooling Logic**: The `_mean_pool_prefix` function applies a mask to `prefix_embs` and calculates the mean across the sequence length [src/verl_vla/models/pi0_torch/critic/critic_mean_pool.py:69-72]().

### Code Entity Space: SAC Critic Integration
The following diagram illustrates how the SAC Training worker interacts with the Critic Backend within the model wrapper.

```mermaid
graph TD
    subgraph "SACTrainingWorker Space"
        TRAINER["SACTrainingWorker"]
    end

    subgraph "Model Entity Space"
        MODEL["PI0TrainableModel"]
        BACKEND["CrossAttentionCriticBackend"]
        GROUP["CrossAttentionCriticGroup"]
        HEADS["MLP Critic Heads"]
    end

    TRAINER -->|calls forward| BACKEND
    BACKEND -->|invokes| GROUP
    GROUP -->|pools features| HEADS
    HEADS -->|returns Q-values| TRAINER
```
**Sources**: [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py:162-173](), [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py:107-137]()

---

## RECAP Value Critics

RECAP (Iterative Post-Training) uses a value critic to compute advantages for policy updates. Unlike SAC critics, RECAP value models are often standalone architectures trained via SFT on return-labeled data.

### ReCapValueCritic (Transformer Variant)
This is a large-scale critic that uses a dual-stream transformer architecture. It processes a "prefix" (Gemma3 backbone) and a "suffix" (value expert) stream.

*   **Implementation**: `ReCapValueCriticTrainableModel` [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:246-276]()
*   **Dual Stream**: Uses `ReCapValueDualStreamLayer` to perform joint attention between the VLM prefix and value-specific suffix tokens [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:71-102]().
*   **Value Head**: Employs a `DistributionalValueHead` which discretizes the value range into bins (e.g., 201 bins between -1.0 and 0.0) [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:270-276]().

### ReCapResNet18ValueCritic (CNN Variant)
A more efficient variant for low-latency return computation, using a ResNet-18 vision backbone.

*   **Implementation**: `ReCapResNet18ValueCriticTrainableModel` [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:47-68]()
*   **Fusion Logic**: The `ReCapResNet18ValueFusion` layer merges features from multiple camera views (e.g., `image` and `wrist_image`) with robot state [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:34-44]().
*   **Data Flow**:
    1.  `_normalize_images` resizes and normalizes input frames [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:104-117]().
    2.  `value_model_forward_features` extracts ResNet pooler outputs and concatenates them with `observation.state` [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:119-136]().
    3.  `DistributionalValueHead` predicts the value [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:138-141]().

### Code Entity Space: RECAP Value Logic
This diagram shows the relationship between the configuration, the builder, and the training logic for the ResNet-based value critic.

```mermaid
graph TD
    subgraph "Config & Build Space"
        CFG["recap_resnet18_value_model.yaml"]
        BUILDER["build_vla_model"]
        MODEL_CFG["VLAModelConfig"]
    end

    subgraph "Implementation Space"
        CRITIC["ReCapResNet18ValueCriticTrainableModel"]
        FUSION["ReCapResNet18ValueFusion"]
        VHEAD["DistributionalValueHead"]
    end

    CFG -->|overrides| MODEL_CFG
    MODEL_CFG -->|native_architecture: recap_resnet18_value_critic| BUILDER
    BUILDER -->|instantiates| CRITIC
    CRITIC -->|contains| FUSION
    CRITIC -->|contains| VHEAD
```
**Sources**: [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:51-64](), [src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml:1-54]()

---

## Configuration and Training

### Model Selection
The system automatically detects the critic architecture from the `config.json` in the model path.
*   **Detection**: `VLAModelConfig` inspects `model_type` and `architectures` fields.
*   **Registry**: `build_vla_model` routes the detected architecture to the appropriate class (e.g., `recap_value_critic` to `ReCapValueCriticTrainableModel`) [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py:80]().

### Distributional Value Head
Most critics in `verl-vla` use a distributional head rather than a single scalar output. This improves stability by predicting a categorical distribution over possible value ranges.
*   **Parameters**:
    *   `num_bins`: Number of discrete bins (default 201) [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:60]().
    *   `v_min` / `v_max`: The range of the return (e.g., -1.0 to 0.0) [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:61-62]().
*   **Loss**: The `sft_loss` function uses the head's internal loss calculation against `target_values` [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:155-163]().

### Training Workflow
The RECAP value model is trained using a standard SFT workflow configured for value prediction.
*   **Config**: `train_value_model.yaml` defines the FSDP wrapping policy, specifying that `ReCapResNet18ValueFusion` layers should be wrapped [src/verl_vla/workflows/config/train/recap/train_value_model.yaml:85-92]().
*   **Epochs**: Typically trained for 20 passes over the return-labeled dataset [src/verl_vla/workflows/config/train/recap/train_value_model.yaml:105]().

**Sources**:
* [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py:47-68]()
* [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:246-276]()
* [src/verl_vla/models/pi0_torch/critic/critic_cross_attn.py:26-70]()
* [src/verl_vla/models/pi0_torch/critic/critic_mean_pool.py:26-53]()
* [src/verl_vla/workflows/config/train/recap/train_value_model.yaml:85-105]()
* [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py:51-81]()

---

# Page: Training Algorithms

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/entrypoints/train/recap.py](src/verl_vla/entrypoints/train/recap.py)
- [src/verl_vla/entrypoints/train/sft.py](src/verl_vla/entrypoints/train/sft.py)
- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/trainer/fpo/fpo_ray_trainer.py](src/verl_vla/trainer/fpo/fpo_ray_trainer.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/config.py](src/verl_vla/trainer/sft/config.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workflows/config/actor/profiler/default.yaml](src/verl_vla/workflows/config/actor/profiler/default.yaml)
- [src/verl_vla/workflows/config/base/sft.yaml](src/verl_vla/workflows/config/base/sft.yaml)
- [src/verl_vla/workflows/config/train/recap.yaml](src/verl_vla/workflows/config/train/recap.yaml)
- [src/verl_vla/workflows/config/train/recap/train_policy.yaml](src/verl_vla/workflows/config/train/recap/train_policy.yaml)
- [src/verl_vla/workflows/config/train/sft.yaml](src/verl_vla/workflows/config/train/sft.yaml)
- [src/verl_vla/workflows/config/trainer/sft_trainer.yaml](src/verl_vla/workflows/config/trainer/sft_trainer.yaml)
- [src/verl_vla/workflows/train/recap/workflow.py](src/verl_vla/workflows/train/recap/workflow.py)
- [src/verl_vla/workflows/train/sft.py](src/verl_vla/workflows/train/sft.py)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)
- [tests/workflows/test_configs.py](tests/workflows/test_configs.py)
- [tests/workflows/train/recap/test_workflow.py](tests/workflows/train/recap/test_workflow.py)

</details>



This page provides a high-level overview of the four primary training paradigms supported in `verl-vla`: **Supervised Fine-Tuning (SFT)**, **Soft Actor-Critic (SAC)** based Reinforcement Learning, **RECAP** (Iterative Post-Training), and **Flow-Matching Policy Optimization (FPO)**. These algorithms leverage the `TrainCluster` abstraction to scale across distributed resources while maintaining a consistent interface for model updates and data ingestion.

### Algorithm Overview

| Paradigm | Primary Trainer | Key Mechanism | Typical Use Case |
| :--- | :--- | :--- | :--- |
| **SFT** | `RobRaySFTTrainer` | Imitation Learning on offline datasets. | Base model fine-tuning, behavior cloning. |
| **SAC** | `RobRaySACTrainer` | Online/Offline RL with entropy autotuning. | Policy optimization, DSRL steering. |
| **RECAP** | Workflow-driven | Iterative value estimation and policy refinement. | Multi-stage post-training, ACP. |
| **FPO** | `FPORayTrainer` | On-policy Flow-Matching RL with GAE. | Optimizing flow-matching VLAs (PI0, GR00T). |

## Supervised Fine-Tuning (SFT)

The SFT paradigm is implemented via the `RobRaySFTTrainer`, which extends the base `RayPPOTrainer` from the `verl` core but simplifies it for actor-only updates [src/verl_vla/trainer/sft/sft_ray_trainer.py:38-58](). It uses a `LeRobot` compatible dataloader pipeline to stream robotic demonstration data into the `TrainCluster` [src/verl_vla/trainer/sft/sft_ray_trainer.py:54-58]().

Key features include:
*   **Asynchronous Updates**: The trainer submits updates to the `SFTTrainingWorker` and can prefetch the next batch while the current update is processing [src/verl_vla/trainer/sft/sft_ray_trainer.py:113-135]().
*   **Stateful Resumption**: It supports saving and restoring `StatefulDataLoader` progress, ensuring that training resumes exactly where it left off in the dataset [src/verl_vla/trainer/sft/sft_ray_trainer.py:61-76]().
*   **EMA Support**: The `SFTTrainingWorker` maintains an Exponential Moving Average (EMA) of the actor parameters to improve training stability [src/verl_vla/workers/engine/sft/training_worker.py:33-36]().

For details on the training loop and dataloader configuration, see **[Supervised Fine-Tuning (SFT)](#4.1)**.

**Sources:**
* `[src/verl_vla/trainer/sft/sft_ray_trainer.py:38-166]()`
* `[src/verl_vla/workers/engine/sft/training_worker.py:27-149]()`
* `[src/verl_vla/trainer/sft/config.py:23-39]()`

## Soft Actor-Critic (SAC) and TD3+BC

`RobRaySACTrainer` manages the lifecycle of Reinforcement Learning runs, supporting both online interaction and offline regularization (TD3+BC). The trainer coordinates between rollout workers and the `SACTrainingWorker`, which manages critic/actor updates and the `SACReplayPool` [src/verl_vla/workers/engine/sac/training_worker.py:37-74]().

### Data Flow for SAC Updates

The following diagram illustrates how raw environment transitions are processed into training-ready `DataProto` objects for the SAC workers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Step"]
        B["Episode Completion"]
        C["Transition Masking"]
    end

    subgraph "Code Entity Space"
        A --> E1["DataProto (next.terminated, next.reward)"]
        E1 --> E2["prepare_sac_actor_input"]
        E2 --> E3["_build_sac_transition_masks"]
        E3 --> E4["flatten_trajectories"]
        E4 --> E5["add_transition_prefixes"]
        E5 --> F["SACTrainingWorker._add_data_to_replay_pool"]
        F --> G["SACReplayPool.add_batch"]
    end

    style E2 stroke-dasharray: 5 5
    style E5 stroke-dasharray: 5 5
```
*Sources: [src/verl_vla/trainer/sac/sac_ray_trainer.py:42-72](), [src/verl_vla/utils/data.py:37-59](), [src/verl_vla/workers/engine/sac/training_worker.py:114-123]()*

Key features include:
*   **RLPD Prefilling**: Supports Reinforcement Learning from Prior Data (RLPD) by pre-loading replay pools with offline demonstrations via `iter_rlpd_replay_prefill_batches` [src/verl_vla/trainer/sac/sac_ray_trainer.py:114-131]().
*   **Regularization**: Implements Conservative Q-Learning (CQL) and TD3+BC to handle distribution shift during offline or mixed training [src/verl_vla/workers/engine/sac/training_worker.py:104-110]().
*   **Actor-Critic Interface**: Models must implement the `SupportSACTraining` contract, providing methods like `sac_forward_actor` and `sac_forward_critic` [src/verl_vla/models/base.py:32-157]().

For details on the critic architectures and replay pool management, see **[Soft Actor-Critic (SAC) and TD3+BC](#4.2)**.

**Sources:**
* `[src/verl_vla/trainer/sac/sac_ray_trainer.py:75-173]()`
* `[src/verl_vla/workers/engine/sac/training_worker.py:37-158]()`
* `[src/verl_vla/models/base.py:32-157]()`

## RECAP: Iterative Post-Training

RECAP is a multi-stage workflow that iteratively improves a VLA policy by estimating the value of states and conditioning the policy on high-advantage outcomes using Advantage-Conditioned Prompting (ACP) [src/verl_vla/workflows/config/train/recap/train_policy.yaml:77-81]().

### RECAP Iteration Cycle

The RECAP workflow orchestrates several distinct stages, alternating between data collection, value model training, and policy refinement.

```mermaid
sequenceDiagram
    participant W as Workflow Manager
    participant C as TrainCluster (Env)
    participant S as RobRaySFTTrainer
    
    rect rgb(240, 240, 240)
    Note over W, S: Iteration N
    W->>C: eval_recap_policy (Stage 1)
    W->>C: collect_recap_env_data (Stage 2)
    W->>W: compute_return (Stage 3)
    W->>S: train_recap_value_model (Stage 4)
    W->>C: infer_recap_values (Stage 5)
    W->>S: train_recap_policy (Stage 6)
    end
```
*Sources: [src/verl_vla/workflows/config/train/recap/train_policy.yaml:15-106](), [src/verl_vla/workers/engine/sft/training_worker.py:77-95]()*

Key features include:
*   **ACP Conditioning**: The `SFTTrainingWorker` applies prompt tags (e.g., "Advantage: positive") to the task description based on the advantage indicator in the dataset [src/verl_vla/workers/engine/sft/training_worker.py:77-95]().
*   **Configurable Stages**: The workflow uses Hydra composition to define settings for each stage, such as `train_policy.yaml` [src/verl_vla/workflows/config/train/recap/train_policy.yaml:1-106]().

For details on the ACP prompt tagging and the value critic architecture, see **[RECAP: Iterative Post-Training](#4.3)**.

**Sources:**
* `[src/verl_vla/workflows/config/train/recap/train_policy.yaml:1-106]()`
* `[src/verl_vla/workers/engine/sft/training_worker.py:77-95]()`

## Flow-Matching Policy Optimization (FPO)

FPO is a specialized RL algorithm for Flow-Matching policies. It uses the `FPORayTrainer` to implement an on-policy loop that applies a PPO-style surrogate objective to Conditional Flow Matching (CFM) losses.

Key features include:
*   **GAE for Flow-Matching**: Computes Generalized Advantage Estimation specifically for flow-matching policies, often using a Semi-Markov GAE approach.
*   **Value Head Optimization**: Optimizes a state-value head using the `FPOValueConfig` settings [src/verl_vla/workers/config/actor.py:177-183]().
*   **Model Contract**: Requires the model to implement `SupportFPOTraining`, including `fpo_cfm_loss` and `fpo_forward_value` [src/verl_vla/models/base.py:159-181]().

For details on the FPO training loop and KV-cache prefix reuse, see **[Flow-Matching Policy Optimization (FPO)](#4.5)**.

**Sources:**
* `[src/verl_vla/models/base.py:159-181]()`
* `[src/verl_vla/workers/config/actor.py:177-193]()`

## Data Infrastructure

All algorithms rely on a shared data infrastructure for environment-to-training transitions.

*   **DataProto**: The primary data contract for exchanging tensors and non-tensors between workers [src/verl_vla/utils/data.py:114-133]().
*   **Trajectory Counting**: `update_progress_trajectory_counts` tracks rising edges of `done` signals to count completed episodes across distributed environment lanes [src/verl_vla/utils/data.py:62-113]().
*   **Transition Pipeline**: Functions like `flatten_trajectories` and `add_transition_prefixes` ensure that temporal data is correctly formatted for sequence-based VLA models [src/verl_vla/trainer/sac/sac_ray_trainer.py:72]().

For details on the dual-pool sampling and dataset persistence, see **[Data Infrastructure: Replay Pools and Dataloaders](#4.4)**.

**Sources:**
* `[src/verl_vla/utils/data.py:62-151]()`
* `[src/verl_vla/trainer/sac/sac_ray_trainer.py:42-72]()`

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/images/pi05-libero-spatial-sft-loss.png](docs/_static/images/pi05-libero-spatial-sft-loss.png)
- [docs/_static/images/pi05-libero-spatial-sft-success-rate.png](docs/_static/images/pi05-libero-spatial-sft-success-rate.png)
- [docs/_static/results/pi05-libero-spatial-eval.json](docs/_static/results/pi05-libero-spatial-eval.json)
- [docs/fine-tuning/index.md](docs/fine-tuning/index.md)
- [docs/fine-tuning/openvla/index.md](docs/fine-tuning/openvla/index.md)
- [docs/fine-tuning/openvla/libero-spatial.md](docs/fine-tuning/openvla/libero-spatial.md)
- [docs/fine-tuning/pi05/libero-spatial.md](docs/fine-tuning/pi05/libero-spatial.md)
- [examples/fine_tuning/pi05/run_eval.sh](examples/fine_tuning/pi05/run_eval.sh)
- [examples/fine_tuning/pi05/run_train.sh](examples/fine_tuning/pi05/run_train.sh)
- [src/verl_vla/entrypoints/train/sft.py](src/verl_vla/entrypoints/train/sft.py)
- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/config.py](src/verl_vla/trainer/sft/config.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workflows/config/actor/profiler/default.yaml](src/verl_vla/workflows/config/actor/profiler/default.yaml)
- [src/verl_vla/workflows/config/base/sft.yaml](src/verl_vla/workflows/config/base/sft.yaml)
- [src/verl_vla/workflows/config/train/sft.yaml](src/verl_vla/workflows/config/train/sft.yaml)
- [src/verl_vla/workflows/config/trainer/sft_trainer.yaml](src/verl_vla/workflows/config/trainer/sft_trainer.yaml)
- [src/verl_vla/workflows/train/sft.py](src/verl_vla/workflows/train/sft.py)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



Supervised Fine-Tuning (SFT) in `verl-vla` provides a high-performance training pipeline for Vision-Language-Action (VLA) models. It leverages the `RobRaySFTTrainer` to manage a distributed training loop that supports asynchronous weight updates, stateful dataloading with resumption, and deep integration with the `TrainCluster` for resource management.

## Trainer Architecture: RobRaySFTTrainer

The `RobRaySFTTrainer` [src/verl_vla/trainer/sft/sft_ray_trainer.py:38-38]() inherits from `RayPPOTrainer` and specializes the lifecycle for supervised robot learning. It coordinates between the `TrainCluster` (which manages the model engine) and the `LeRobot` data pipeline.

### Training Loop and Async Updates
The trainer implements a non-blocking update mechanism to maximize GPU utilization. It uses a "prefetch" strategy where the next update is submitted to the Ray cluster while the current one is being processed [src/verl_vla/trainer/sft/sft_ray_trainer.py:109-135]().

1.  **Submission**: `_submit_sft_update` [src/verl_vla/trainer/sft/sft_ray_trainer.py:204-204]() pulls a batch from the dataloader, converts it to a `DataProto` using `dataloader_batch_to_dataproto` [src/verl_vla/trainer/sft/sft_ray_trainer.py:31-31](), and calls `self.cluster.train_task` [src/verl_vla/trainer/sft/sft_ray_trainer.py:204]().
2.  **Execution**: The `TrainCluster` executes the forward and backward passes across the distributed engine. The `SFTTrainingWorker` handles the actual loss computation by calling `self.engine.module.sft_loss` [src/verl_vla/workers/engine/sft/training_worker.py:134-141]().
3.  **Synchronization**: The trainer calls `.get()` on the Ray future [src/verl_vla/trainer/sft/sft_ray_trainer.py:138-138]() only when necessary, allowing data loading and cluster communication to overlap.

### Diagram: SFT Data and Control Flow
This diagram maps the natural language training phases to specific code entities.

```mermaid
graph TD
    subgraph "Data Preparation Space"
        LRD["LeRobotDataset"] -- "Samples" --> SDL["StatefulDataLoader"]
        SDL -- "Raw Batch" --> DPC["dataloader_batch_to_dataproto"]
        DPC -- "DataProto" --> RRSFT["RobRaySFTTrainer"]
    end

    subgraph "Execution Space (Code Entity Space)"
        RRSFT -- "_submit_sft_update()" --> TC["TrainCluster"]
        TC -- "train_task()" --> SW["SFTTrainingWorker"]
        SW -- "sft_loss()" --> VLA["TrainableVLAModelBase"]
    end

    subgraph "Checkpointing & State"
        RRSFT -- "save_dataloader_state()" --> SDL
        TC -- "save_checkpoint()" --> MGR["NativePolicyFSDPCheckpointManager"]
    end

    style RRSFT stroke-width:4px
    style TC stroke-width:4px
```
**Sources:** [src/verl_vla/trainer/sft/sft_ray_trainer.py:38-204](), [src/verl_vla/workers/engine/sft/training_worker.py:27-141](), [src/verl_vla/train_cluster.py:30-30]()

---

## Configuration: SFTTrainerConfig

Training behavior is governed by `SFTTrainerConfig` [src/verl_vla/trainer/sft/config.py:23-36](). Key parameters include:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `total_epochs` | `int` | `30` | Total passes over the dataset [src/verl_vla/trainer/sft/config.py:31-31](). |
| `save_freq` | `int` | `-1` | Step frequency for checkpointing; `-1` disables periodic saves [src/verl_vla/trainer/sft/config.py:32-32](). |
| `resume_dataloader_state` | `bool` | `True` | Whether to restore the dataloader's shuffle state/index on resume [src/verl_vla/trainer/sft/config.py:35-35](). |
| `logger` | `list[str]` | `["console"]` | Backends for metric tracking (e.g., `tensorboard`, `wandb`) [src/verl_vla/trainer/sft/config.py:30-30](). |

**Sources:** [src/verl_vla/trainer/sft/config.py:23-39]()

---

## Data Pipeline: LeRobot Integration

The SFT pipeline uses `LeRobotDataset` for efficient storage and access to robot demonstrations.

### Stateful Dataloader
The trainer builds a dataloader using `build_lerobot_sft_dataloader` [src/verl_vla/trainer/sft/sft_ray_trainer.py:54-57](). This is critical for large-scale training where a job might be interrupted; it ensures that the model does not re-process the same data after a restart by persisting the dataloader's state to `data.pt` [src/verl_vla/trainer/sft/sft_ray_trainer.py:64-65]().

### ACP Prompt Tagging
The `SFTTrainingWorker` supports Advantage-Conditioned Prompting (ACP) during fine-tuning [src/verl_vla/workers/engine/sft/training_worker.py:77-95](). If enabled via `ACPConfig`, it appends tags like "Advantage: positive" to the task description based on an indicator value in the batch [src/verl_vla/workers/engine/sft/training_worker.py:92-93]().

**Sources:** [src/verl_vla/trainer/sft/sft_ray_trainer.py:54-65](), [src/verl_vla/workers/engine/sft/training_worker.py:77-95](), [src/verl_vla/workers/config/actor.py:163-175]()

---

## Implementation Details

### Dataloader Resumption
During checkpointing, the trainer saves the dataloader's internal state to a `data.pt` file [src/verl_vla/trainer/sft/sft_ray_trainer.py:61-67](). Upon resumption, `load_dataloader_state` [src/verl_vla/trainer/sft/sft_ray_trainer.py:75-76]() restores this state, ensuring deterministic data order across preemptions.

### Profiling Integration
The trainer integrates with the `TrainCluster` profiling system. It uses `marked_timer` [src/verl_vla/trainer/sft/sft_ray_trainer.py:108-157]() to track durations for data loading, actor updates, and checkpointing. It can trigger `cluster.start_profiling` [src/verl_vla/trainer/sft/sft_ray_trainer.py:112-112]() at specific steps defined in the `profiler_config`.

### Diagram: Trainer Lifecycle
This diagram illustrates the internal method calls during a single training step.

```mermaid
sequenceDiagram
    participant T as RobRaySFTTrainer
    participant SDL as StatefulDataLoader
    participant TC as TrainCluster
    participant M as MetricTracker

    T->>SDL: iter(dataloader)
    Note over T, SDL: Fetch batch
    T->>T: _submit_sft_update()
    T->>TC: train_task(DataProto)
    activate TC
    Note right of TC: SFTTrainingWorker Forward/Backward
    TC-->>T: actor_output_future
    deactivate TC
    
    T->>T: _get_step_control_flags()
    
    rect rgb(240, 240, 240)
    Note over T: If can_prefetch_next
    T->>T: _submit_sft_update() (Async)
    end
    
    T->>T: actor_output_future.get()
    T->>M: reduce_metrics(actor_output)
    
    rect rgb(240, 240, 240)
    Note over T: If should_save
    T->>T: _save_checkpoint()
    T->>SDL: state_dict()
    T->>TC: save_checkpoint(global_steps)
    end
```
**Sources:** [src/verl_vla/trainer/sft/sft_ray_trainer.py:78-184](), [src/verl_vla/workers/engine/sft/training_worker.py:97-146]()

---

## Example Fine-Tuning Runs

The codebase provides optimized configurations for various VLA architectures.

### PI0.5 on LIBERO Spatial
PI0.5 is fine-tuned using a flow-matching objective. The example uses a global batch size of 256 and an action horizon of 10 [docs/fine-tuning/pi05/libero-spatial.md:82-85]().
*   **Command**: `bash examples/fine_tuning/pi05/run_train.sh` [docs/fine-tuning/pi05/libero-spatial.md:34-34]()
*   **LoRA Support**: Can be enabled by appending `cluster.actor_rollout_ref.model.lora.rank=32` to the launcher [docs/fine-tuning/pi05/libero-spatial.md:43-46]().

### GR00T N1.6
Fine-tuning GR00T involves managing embodiments and normalization statistics. The training loop utilizes the same `RobRaySFTTrainer` infrastructure but with GR00T-specific adapter configs [docs/fine-tuning/index.md:8-8]().

### Gaussian Actor
Gaussian Actor fine-tuning utilizes the SFT pipeline to optimize the policy for multi-modal action distributions, often used as a baseline or starting point for RL [docs/fine-tuning/index.md:7-7]().

**Sources:** [docs/fine-tuning/pi05/libero-spatial.md:1-183](), [src/verl_vla/trainer/sft/sft_ray_trainer.py:38-59]()

---

# Page: Soft Actor-Critic (SAC) and TD3+BC

# Soft Actor-Critic (SAC) and TD3+BC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rl/sac/act/act_sac.yaml](examples/rl/sac/act/act_sac.yaml)
- [examples/rl/sac/act/run_act_libero_sac.sh](examples/rl/sac/act/run_act_libero_sac.sh)
- [src/verl_vla/entrypoints/train/sac.py](src/verl_vla/entrypoints/train/sac.py)
- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/trainer/sac/config.py](src/verl_vla/trainer/sac/config.py)
- [src/verl_vla/trainer/sac/episode_buffer.py](src/verl_vla/trainer/sac/episode_buffer.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workflows/config/train/sac.yaml](src/verl_vla/workflows/config/train/sac.yaml)
- [src/verl_vla/workflows/config/trainer/sac_trainer.yaml](src/verl_vla/workflows/config/trainer/sac_trainer.yaml)
- [tests/trainer/test_prepare_actor_input.py](tests/trainer/test_prepare_actor_input.py)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



This section details the implementation of Reinforcement Learning (RL) algorithms within `verl-vla`, specifically focusing on **Soft Actor-Critic (SAC)** and its offline-regularized variant **TD3+BC**. The system leverages a distributed architecture to handle the high computational demands of VLA training, utilizing asynchronous rollout collection and replay-based optimization.

## RobRaySACTrainer: The Training Lifecycle

The `RobRaySACTrainer` class manages the high-level RL loop, coordinating between the `TrainCluster` (which handles Ray workers) and the local data processing logic [src/verl_vla/trainer/sac/sac_ray_trainer.py:75-81]().

### Data Flow and Coordination
The trainer follows a standard RL lifecycle but is adapted for the `verl` `DataProto` format:
1.  **Checkpoint Loading**: Resumes training state and global steps [src/verl_vla/trainer/sac/sac_ray_trainer.py:147-150]().
2.  **RLPD Prefilling**: If enabled, the replay pool is pre-populated with offline demonstrations via `_prefill_replay_pool_from_rlpd` [src/verl_vla/trainer/sac/sac_ray_trainer.py:114-120](). This uses `iter_rlpd_replay_prefill_batches` to stream data into the offline pool [src/verl_vla/trainer/sac/sac_ray_trainer.py:119-120]().
3.  **Rollout Collection**: Triggers `cluster.rollout()` to gather interaction data from environment workers [src/verl_vla/trainer/sac/sac_ray_trainer.py:202-205]().
4.  **Transition Pipeline**: Raw episodes are ingested into the `EpisodeBuffer` [src/verl_vla/trainer/sac/sac_ray_trainer.py:92](), converted into SAC transitions via `prepare_sac_actor_input` [src/verl_vla/trainer/sac/sac_ray_trainer.py:97-101](), and padded for distributed training [src/verl_vla/trainer/sac/sac_ray_trainer.py:108-112]().
5.  **Distributed Update**: The processed transitions are sent to the `actor_worker_group` for policy and critic updates via `update_actor` [src/verl_vla/trainer/sac/sac_ray_trainer.py:214-222]().

### Transition Processing Logic
The function `prepare_sac_actor_input` transforms raw environment chunks into a format suitable for off-policy RL [src/verl_vla/trainer/sac/sac_ray_trainer.py:42-47](). It calculates step-wise rewards, termination flags, and applies masks to ensure only valid transitions (within episode boundaries) are used [src/verl_vla/trainer/sac/sac_ray_trainer.py:54-72](). It specifically handles `next.terminated`, `next.truncated`, and `next.reward` fields from the simulator [src/verl_vla/trainer/sac/sac_ray_trainer.py:49-51]().

**Sources:** [src/verl_vla/trainer/sac/sac_ray_trainer.py:42-222](), [src/verl_vla/trainer/sac/episode_buffer.py:1-40]()

## Transition Pipeline Internals

The transition pipeline ensures that temporal continuity is maintained across rollout chunks and formats data for off-policy sampling.

### Key Utilities
*   **`add_transition_prefixes`**: Prepends `t0.` and `t1.` to observation and action keys to represent $(s_t, a_t)$ and $s_{t+1}$ pairs [src/verl_vla/utils/data.py:30-31]().
*   **`flatten_trajectories`**: Collapses the batch and time dimensions into a single transition dimension for the replay buffer [src/verl_vla/utils/data.py:31-32]().
*   **`_build_sac_transition_masks`**: Generates `valid_mask` and `success_mask` for rows that may contain multiple completed episodes by iterating through `done_indices` [src/verl_vla/utils/data.py:37-59]().

### Episode Tracking
`update_progress_trajectory_counts` tracks rising edges of `done` signals across environment lanes to accurately count completed and successful trajectories, even when simulators keep the `done` signal high after termination [src/verl_vla/utils/data.py:62-108](). It uses a `progress_lane_state` to carry success flags until the trajectory completes [src/verl_vla/utils/data.py:80-89]().

**Sources:** [src/verl_vla/utils/data.py:30-108](), [tests/utils/test_progress_counts.py:33-97]()

## SACTrainingWorker: Distributed Updates

The `SACTrainingWorker` is the Ray worker responsible for executing the actual gradient steps on the VLA model. It manages the replay pools, optimizers, and EMA target networks [src/verl_vla/workers/engine/sac/training_worker.py:37-55]().

### Initialization and Resource Management
During `_ensure_sac_initialized`, the worker sets up two `SACReplayPool` instances: `replay_pool` (online) and `offline_replay_pool` [src/verl_vla/workers/engine/sac/training_worker.py:65-73](). It also initializes the entropy autotuning parameters if `auto_entropy` is enabled, supporting `exp` and `softplus` alpha types [src/verl_vla/workers/engine/sac/training_worker.py:83-98]().

### Training Logic Space to Code Entity Space
The following diagram maps RL concepts to the specific methods and variables in `SACTrainingWorker`.

**RL Training Logic Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Experience Replay"]
        B["Soft Actor-Critic"]
        C["Regularization"]
        D["Target Networks"]
    end

    subgraph "Code Entity Space (SACTrainingWorker)"
        A1["SACReplayPool (replay_pool)"]
        A2["_sample_rlpd_batch()"]
        B1["_update_sac_critic()"]
        B2["_update_sac_actor()"]
        B3["raw_alpha / alpha_optimizer"]
        C1["cql_alpha / cql_enabled"]
        C2["td3_bc_alpha / td3_enabled"]
        D1["actor_ema_shadow"]
        D2["_update_actor_ema()"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
**Sources:** [src/verl_vla/workers/engine/sac/training_worker.py:37-112](), [src/verl_vla/workers/config/actor.py:40-158]()

### Update Pipeline
The core update loop performs the following steps (typically within `_update_sac_policy`):
1.  **Sampling**: Draws a mixed batch of online and offline data using `_sample_rlpd_batch` [src/verl_vla/workers/engine/sac/training_worker.py:131-155]().
2.  **Critic Update**: Calculates the Bellman error using `sac_forward_critic`. If `cql_enabled`, it adds a Conservative Q-Learning penalty to regularize Q-values against OOD actions [src/verl_vla/workers/engine/sac/training_worker.py:106-110]().
3.  **Actor Update**: Updates the policy via `sac_forward_actor` to maximize the Q-value while maintaining entropy. If `td3_enabled`, it adds a BC loss term [src/verl_vla/workers/engine/sac/training_worker.py:104-105]().
4.  **EMA Sync**: Updates the target networks (shadow parameters) using an Exponential Moving Average via `_update_actor_ema` [src/verl_vla/workers/engine/sac/training_worker.py:100-103]().

## Configuration and Regularization

SAC and TD3+BC behavior is controlled via the `SACConfig`, `SACTD3Config`, and `SACCQLConfig` dataclasses [src/verl_vla/workers/config/actor.py:42-89]().

### Regularization Mechanisms
| Feature | Parameter | Description |
| :--- | :--- | :--- |
| **TD3+BC** | `bc_alpha` | Weight for the behavior cloning loss during actor updates [src/verl_vla/workers/config/actor.py:65](). |
| **CQL** | `alpha` | Weight for the Q-value conservative penalty [src/verl_vla/workers/config/actor.py:77](). |
| **Auto Entropy** | `target_entropy` | The target entropy for $\alpha$ tuning [src/verl_vla/workers/config/actor.py:49](). |
| **EMA** | `ema_decay` | Decay rate for target network updates [src/verl_vla/workers/engine/sac/training_worker.py:101](). |

### Model-Entity Interaction
The diagram below illustrates how the `SACTrainingWorker` interacts with the underlying `VLAFSDPEngine` and the environment workers.

**Distributed SAC Architecture**
```mermaid
sequenceDiagram
    participant T as "RobRaySACTrainer"
    participant W as "SACTrainingWorker"
    participant E as "VLAFSDPEngine"
    participant R as "SACReplayPool"

    T->>T: "_prepare_actor_input()"
    T->>W: "update_actor(DataProto)"
    W->>R: "add_batch(DataProto)"
    W->>R: "sample_batch(RLPD_ratio)"
    R-->>W: "Micro-batch (DataProto)"
    W->>E: "sac_forward_critic(obs, actions)"
    E-->>W: "Q-values / Loss"
    W->>W: "_update_actor_ema()"
    W-->>T: "Training Metrics"
```
**Sources:** [src/verl_vla/workers/engine/sac/training_worker.py:37-112](), [src/verl_vla/workers/engine/engine_workers.py:136-151](), [src/verl_vla/trainer/sac/sac_ray_trainer.py:214-222]()

## TD3+BC Regularization Details

In the `verl-vla` implementation, TD3+BC is used to stabilize online RL by grounding the policy in offline demonstrations. This is particularly critical for large VLAs where pure exploration is inefficient.

*   **Actor Loss**: When `td3.enabled` is True, the actor loss combines the Q-maximization objective with a mean-squared error (or cross-entropy) against the offline actions [src/verl_vla/workers/engine/sac/training_worker.py:104-105]().
*   **Sample Ratios**: The `SACReplayConfig` allows independent control over the `positive_sample_ratio` (offline data) for both the actor and critic updates, enabling "RLPD-style" training [src/verl_vla/workers/config/actor.py:126-127]().

**Sources:** [src/verl_vla/workers/config/actor.py:61-70](), [src/verl_vla/workers/engine/sac/training_worker.py:131-155]()

---

# Page: RECAP: Iterative Post-Training

# RECAP: Iterative Post-Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hf_models/recap_resnet18_value_critic/config.json](assets/hf_models/recap_resnet18_value_critic/config.json)
- [src/verl_vla/entrypoints/train/recap.py](src/verl_vla/entrypoints/train/recap.py)
- [src/verl_vla/models/recap_resnet18_value_critic/__init__.py](src/verl_vla/models/recap_resnet18_value_critic/__init__.py)
- [src/verl_vla/models/recap_resnet18_value_critic/configuration_recap_resnet18_value_critic.py](src/verl_vla/models/recap_resnet18_value_critic/configuration_recap_resnet18_value_critic.py)
- [src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py](src/verl_vla/models/recap_resnet18_value_critic/modeling_recap_resnet18_value_critic.py)
- [src/verl_vla/models/recap_value_critic/__init__.py](src/verl_vla/models/recap_value_critic/__init__.py)
- [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py](src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py)
- [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py](src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py)
- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/utils/models/__init__.py](src/verl_vla/utils/models/__init__.py)
- [src/verl_vla/utils/models/value_head.py](src/verl_vla/utils/models/value_head.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml](src/verl_vla/workflows/config/model/override/recap_resnet18_value_model.yaml)
- [src/verl_vla/workflows/config/model/override/recap_value_model.yaml](src/verl_vla/workflows/config/model/override/recap_value_model.yaml)
- [src/verl_vla/workflows/config/train/recap.yaml](src/verl_vla/workflows/config/train/recap.yaml)
- [src/verl_vla/workflows/config/train/recap/train_policy.yaml](src/verl_vla/workflows/config/train/recap/train_policy.yaml)
- [src/verl_vla/workflows/config/train/recap/train_value_model.yaml](src/verl_vla/workflows/config/train/recap/train_value_model.yaml)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)
- [src/verl_vla/workflows/train/recap/value_infer.py](src/verl_vla/workflows/train/recap/value_infer.py)
- [src/verl_vla/workflows/train/recap/workflow.py](src/verl_vla/workflows/train/recap/workflow.py)
- [tests/workflows/test_configs.py](tests/workflows/test_configs.py)
- [tests/workflows/train/recap/test_workflow.py](tests/workflows/train/recap/test_workflow.py)

</details>



RECAP is an iterative reinforcement learning workflow designed for Vision-Language-Action (VLA) models. It alternates between policy rollout, return estimation, value-model training, advantage labeling, and advantage-conditioned policy fine-tuning [src/verl_vla/workflows/train/recap/workflow.py:52-142](). Unlike standard RL pipelines that introduce a separate training stack, RECAP reuses the existing `TrainCluster`, evaluation, and SFT components of `verl-vla` [src/verl_vla/workflows/train/recap/workflow.py:109-142]().

### The Six-Stage Workflow

The RECAP process is structured into six discrete stages executed within a loop for a configurable number of iterations [src/verl_vla/workflows/train/recap/workflow.py:52-53]().

| Stage | Name | Description |
| :--- | :--- | :--- |
| 1 | `policy_eval` | Evaluates the current policy on environment benchmarks [src/verl_vla/workflows/train/recap/workflow.py:59](). |
| 2 | `collect_data` | Collects autonomous rollout data into a LeRobot dataset [src/verl_vla/workflows/train/recap/workflow.py:71](). |
| 3 | `compute_return` | Adds return fields to the collected dataset and merges with existing data [src/verl_vla/workflows/train/recap/workflow.py:83-93](). |
| 4 | `train_value_model` | Trains a value critic (e.g., ResNet-18 or Gemma-based) using the SFT trainer [src/verl_vla/workflows/train/recap/workflow.py:98-109](). |
| 5 | `value_infer` | Predicts values for all frames and labels samples as positive/negative [src/verl_vla/workflows/train/recap/workflow.py:115-129](). |
| 6 | `train_policy` | Fine-tunes the VLA policy using Advantage-Conditioned Prompting (ACP) [src/verl_vla/workflows/train/recap/workflow.py:132-142](). |

#### Data Flow and Entity Space
The following diagram illustrates how high-level RECAP stages map to specific code entities and data transitions.

**RECAP Data & Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Collect Rollouts"]
        B["Compute Returns"]
        C["Train Critic"]
        D["Label Advantages"]
        E["Fine-tune VLA"]
    end

    subgraph "Code Entity Space"
        A --> |"collect_recap_env_data"| W1["VLAActorRolloutRefWorker"]
        W1 --> |"LeRobot Dataset"| D1[".parquet files"]
        
        D1 --> |"ensure_recap_fields"| B
        B --> |"recap.return"| D1
        
        D1 --> |"RobRaySFTTrainer"| C
        C --> |"ReCapValueCriticTrainableModel"| M1["Critic Checkpoint"]
        
        M1 --> |"infer_recap_values"| D
        D --> |"recap.indicator"| D1
        
        D1 --> |"RobRaySFTTrainer"| E
        E --> |"acp.enable=true"| M2["VLA Policy"]
    end

    style D1 stroke-dasharray: 5 5
```
**Sources:** [src/verl_vla/workflows/train/recap/workflow.py:18-28](), [src/verl_vla/workflows/train/recap/value_infer.py:38-43](), [src/verl_vla/workflows/config/train/recap/train_policy.yaml:78-81](), [src/verl_vla/workflows/train/recap/collect_data.py:43-62]()

---

### Advantage-Conditioned Prompting (ACP)

RECAP utilizes **Advantage-Conditioned Prompting (ACP)** to steer the VLA policy toward high-advantage actions. During the `train_policy` stage, the trainer identifies "positive" samples based on the `recap.indicator` field [src/verl_vla/workflows/config/train/recap/train_policy.yaml:63]().

*   **Indicator Labeling:** The `value_infer` stage calculates a smoothed advantage and labels the top `positive_ratio` (e.g., 0.3) of frames as positive [src/verl_vla/workflows/train/recap/value_infer.py:85-87]().
*   **Prompt Tagging:** The `HFRollout` worker uses these indicators to append specific tags to the prompt, allowing the model to distinguish between successful and unsuccessful behaviors observed during rollouts [src/verl_vla/workflows/config/train/recap/train_policy.yaml:78-81]().
*   **Indicator Strategies:** The system supports multiple labeling strategies, including `raw_advantage` and `future_smoothed_advantage` [src/verl_vla/workflows/train/recap/value_infer.py:87-89]().

**Sources:** [src/verl_vla/workflows/train/recap/value_infer.py:112-121](), [src/verl_vla/workflows/config/train/recap/train_policy.yaml:57-81](), [src/verl_vla/workflows/train/recap/value_infer.py:85-90]()

---

### RECAP Value Critic

The value critic is a dedicated model used to estimate the expected return from a given state. The codebase supports both ResNet-18 and advanced dual-stream Transformer architectures [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:71-78]().

*   **Architecture (Dual Stream):** The `ReCapValueCriticTrainableModel` uses a dual-stream Transformer layer (`ReCapValueDualStreamLayer`) to process visual and state inputs [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:71-78]().
*   **Expert Variants:** Supported variants include `gemma_1m` up to `gemma_2b`, allowing for scalable critic capacity [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py:33-48]().
*   **Value Head:** The critic uses a `DistributionalValueHead` to predict return distributions over a set number of bins (default 201) [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py:99-101](), [src/verl_vla/utils/models/value_head.py:1-20]().
*   **Training:** It is trained as an "actor-only" SFT task where the target is the `recap.return` field [src/verl_vla/workflows/train/recap/workflow.py:109]().

**Sources:** [src/verl_vla/models/recap_value_critic/modeling_recap_value_critic.py:71-151](), [src/verl_vla/models/recap_value_critic/configuration_recap_value_critic.py:33-51](), [src/verl_vla/workflows/train/recap/workflow.py:109]()

---

### Configuration and Multi-Iteration Runs

RECAP is configured via a hierarchical Hydra structure centered at `verl_vla.workflows.config.train.recap` [src/verl_vla/workflows/config/train/recap.yaml:45]().

#### Key Configuration Parameters
*   `num_iterations`: Total number of RECAP loops to execute [src/verl_vla/workflows/config/train/recap.yaml:51]().
*   `resume_iteration` & `resume_step`: Allows resuming a failed or stopped run from a specific iteration and stage [src/verl_vla/workflows/config/train/recap.yaml:54-59]().
*   `sft_dataset_path`: A cumulative dataset root. If null, RECAP uses only the freshly collected data for the current iteration [src/verl_vla/workflows/config/train/recap.yaml:61-63]().

#### Resumption Logic
The workflow uses iteration-specific naming for experiment tracking. The `_configure_iteration_sft_stage` function appends `iter_XXXX` to the experiment name to ensure distinct logging and checkpointing for each loop [src/verl_vla/workflows/train/recap/workflow.py:31-44]().

**Workflow Execution Logic**
```mermaid
graph LR
    subgraph "Main Loop"
        Start[("Iteration Start")] --> S1["Stage 1: Eval"]
        S1 --> S2["Stage 2: Collect"]
        S2 --> S3["Stage 3: Return"]
        S3 --> S4["Stage 4: Train Critic"]
        S4 --> S5["Stage 5: Infer"]
        S5 --> S6["Stage 6: Train Policy"]
        S6 --> End{{"Next Iteration?"}}
        End -- Yes --> Start
    end

    subgraph "Resumption Controls"
        R1["resume_iteration"] -.-> Start
        R2["resume_step"] -.-> S1
    end
```
**Sources:** [src/verl_vla/workflows/train/recap/workflow.py:52-142](), [src/verl_vla/workflows/config/train/recap.yaml:45-63](), [src/verl_vla/workflows/train/recap/workflow.py:31-44]()

### Execution Entrypoint
RECAP runs are launched via the `vvla-train-recap` entrypoint, which invokes the `run_recap` workflow function [src/verl_vla/entrypoints/train/recap.py:1-25]().

```bash
# Example: Launching RECAP
vvla-train-recap \
  recap.num_iterations=3 \
  recap.value_infer.num_gpus=1 \
  recap.train_policy.trainer.total_epochs=5
```
**Sources:** [src/verl_vla/entrypoints/train/recap.py:1-25](), [src/verl_vla/workflows/train/recap/workflow.py:47-142]()

---

# Page: Data Infrastructure: Replay Pools and Dataloaders

# Data Infrastructure: Replay Pools and Dataloaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/utils/dataloader/__init__.py](src/verl_vla/utils/dataloader/__init__.py)
- [src/verl_vla/utils/dataloader/config.py](src/verl_vla/utils/dataloader/config.py)
- [src/verl_vla/utils/dataloader/lerobot.py](src/verl_vla/utils/dataloader/lerobot.py)
- [src/verl_vla/utils/replay_pool.py](src/verl_vla/utils/replay_pool.py)
- [src/verl_vla/utils/rlpd.py](src/verl_vla/utils/rlpd.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workflows/config/data/lerobot_dataloader.yaml](src/verl_vla/workflows/config/data/lerobot_dataloader.yaml)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



This section covers the specialized data structures and pipelines used in `verl-vla` for both Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL). The infrastructure is designed to handle multi-modal VLA data (images, states, actions) while supporting distributed training and complex RL requirements like dual-pool sampling and RLPD prefilling.

## SACReplayPool and Dual-Pool Sampling

The `SACReplayPool` is a task-aware replay buffer used during Reinforcement Learning. It implements a **Dual Pool** strategy, maintaining separate storage for "positive" (successful) and "negative" (unsuccessful) transitions [src/verl_vla/utils/replay_pool.py:31-40]().

### Key Features
*   **Task-Awareness**: Transitions are grouped by `task_id`. This allows the trainer to maintain balanced representation across different manipulation tasks even if success rates vary wildly between them [src/verl_vla/utils/replay_pool.py:54-60]().
*   **Success-Biased Sampling**: When sampling a batch, the pool attempts to satisfy a `positive_sample_ratio`. If the requested ratio cannot be met (e.g., not enough successful trajectories yet), it fills the remainder with negative samples [src/verl_vla/utils/replay_pool.py:116-157]().
*   **Data Contract**: The pool consumes and produces `DataProto` objects, ensuring compatibility with the rest of the `verl` ecosystem [src/verl_vla/utils/replay_pool.py:61-61]().
*   **Worker Integration**: `SACTrainingWorker` initializes two pools: an `online` pool for rollout data and an `offline_replay_pool` for pre-loaded demonstrations [src/verl_vla/workers/engine/sac/training_worker.py:65-73]().

### Replay Pool Data Flow
The following diagram illustrates how raw rollouts are partitioned and stored within the `SACReplayPool`.

**Diagram: SACReplayPool Internal Partitioning**
```mermaid
graph TD
    subgraph "Input Space (DataProto)"
        DP["DataProto Batch"]
    end

    subgraph "SACReplayPool Logic"
        DP --> VALID["Filter info.valids"]
        VALID --> SPLIT{"Split by Task & Success"}
        SPLIT -- "Task A + Success" --> PA["Task A Positive Pool"]
        SPLIT -- "Task A + Failure" --> NA["Task A Negative Pool"]
        SPLIT -- "Task B + Success" --> PB["Task B Positive Pool"]
        SPLIT -- "Task B + Failure" --> NB["Task B Negative Pool"]
    end

    subgraph "Sampling Space"
        PA & NA & PB & NB --> SAMPLER["Weighted Sampler"]
        SAMPLER --> OUT["Sampled DataProto"]
    end
```
**Sources:** [src/verl_vla/utils/replay_pool.py:61-114](), [src/verl_vla/utils/replay_pool.py:116-173](), [src/verl_vla/workers/engine/sac/training_worker.py:65-73]()

## RLPD Prefilling

Reinforcement Learning from Prior Data (RLPD) is supported by pre-loading the replay pool with offline demonstrations or previous training data.

*   **iter_rlpd_replay_prefill_batches**: This generator iterates through an offline dataset, converts the records into SAC transitions, and yields them as `DataProto` batches for the training workers [src/verl_vla/utils/rlpd.py:74-128]().
*   **RLPDTransitionDataset**: A specialized PyTorch `Dataset` that wraps `LeRobotDataset` to provide $(s_t, a_t, r_t, s_{t+1}, terminal)$ tuples from stored trajectories [src/verl_vla/utils/dataloader/lerobot.py:133-178]().
*   **Transition Chunking**: The prefiller supports `action_chunk_steps`, allowing the critic to be trained on multi-step action sequences common in VLA architectures. It uses `read_lerobot_action_chunks` to extract sequential actions from the HDF5/Zarr backend [src/verl_vla/utils/rlpd.py:136-141]().
*   **Worker Submission**: Prefill batches are marked with `add_to_offline_replay_only=True` to ensure they are routed to the correct pool on the `SACTrainingWorker` [src/verl_vla/trainer/sac/sac_ray_trainer.py:130-131]().

**Sources:** [src/verl_vla/utils/rlpd.py:74-128](), [src/verl_vla/utils/rlpd.py:136-141](), [src/verl_vla/trainer/sac/sac_ray_trainer.py:114-131](), [src/verl_vla/utils/dataloader/lerobot.py:133-178]()

## LeRobot SFT Dataloader

For Supervised Fine-Tuning, `verl-vla` leverages the `LeRobot` dataset format. The `build_lerobot_sft_dataloader` function constructs a `StatefulDataLoader` that handles multi-modal data loading with specific optimizations for distributed VLA training.

### Implementation Details
*   **Stateful Loading**: Uses `torchdata.stateful_dataloader.StatefulDataLoader` to ensure that training can be resumed exactly from the last seen sample, preserving the random shuffle state [src/verl_vla/utils/dataloader/lerobot.py:165-181]().
*   **Memory Caching**: `_MemoryCachedLeRobotDataset` decodes video features once and shares frames with dataloader workers using `share_memory_()`, significantly reducing CPU and I/O overhead during training [src/verl_vla/utils/dataloader/lerobot.py:28-61]().
*   **Multiprocessing Safety**: In Ray-based clusters, standard `fork` workers can hang. The dataloader automatically switches to the `forkserver` context if Ray is detected [src/verl_vla/utils/dataloader/lerobot.py:78-95]().
*   **Distributed Dispatch**: Ensures `batch_size` is divisible by the trainer's `world_size` to facilitate `DataProto` slicing across GPUs [src/verl_vla/utils/dataloader/lerobot.py:134-145]().

**Sources:** [src/verl_vla/utils/dataloader/lerobot.py:28-61](), [src/verl_vla/utils/dataloader/lerobot.py:78-95](), [src/verl_vla/utils/dataloader/lerobot.py:126-181]()

## Data Contracts and Processing

All data in the infrastructure flows via the `DataProto` contract. Key utility functions handle the transformation between raw environment steps and RL-ready transitions.

| Function | Role | Source |
| :--- | :--- | :--- |
| `prepare_sac_actor_input` | Converts a complete episode into flattened SAC transitions. | [src/verl_vla/trainer/sac/sac_ray_trainer.py:42-73]() |
| `_build_sac_transition_masks` | Identifies valid transitions in rows containing multiple/partial episodes. | [src/verl_vla/utils/data.py:37-59]() |
| `update_progress_trajectory_counts` | Tracks success/failure counts across rolling environment windows. | [src/verl_vla/utils/data.py:62-107]() |
| `pad_dataproto_to_divisor_with_valid_mask` | Pads batches for FSDP while maintaining a `valid` mask for loss calculation. | [src/verl_vla/utils/rlpd.py:56-71]() |
| `dataloader_batch_to_dataproto` | Converts standard PyTorch dataloader dictionaries to `DataProto`. | [src/verl_vla/utils/data.py:114-133]() |

### Transition Preparation Logic
The `EpisodeBuffer` class is critical for RL. It buffers raw rollout steps per-lane and only emits them as training data once a `done` signal (termination or truncation) is received [src/verl_vla/trainer/sac/episode_buffer.py:24-68]().

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Collect Episodes"]
        B["Handle Offline Data"]
        C["Sample Training Batch"]
        D["Apply Prompt Tags"]
    end

    subgraph "Code Entity Space"
        A --> EB["EpisodeBuffer.ingest()"]
        EB --> PSAI["prepare_sac_actor_input()"]
        B --> RLPD["iter_rlpd_replay_prefill_batches()"]
        RLPD --> RTD["RLPDTransitionDataset"]
        C --> SRP["SACReplayPool.sample_batch()"]
        D --> ACP["SFTTrainingWorker._apply_acp_prompt_tags()"]
    end
```
**Sources:** [src/verl_vla/trainer/sac/episode_buffer.py:38-68](), [src/verl_vla/trainer/sac/sac_ray_trainer.py:42-73](), [src/verl_vla/utils/rlpd.py:74-128](), [src/verl_vla/utils/replay_pool.py:116-173](), [src/verl_vla/workers/engine/sft/training_worker.py:77-95]()

**Sources:**
* `src/verl_vla/trainer/sac/sac_ray_trainer.py`
* `src/verl_vla/trainer/sac/episode_buffer.py`
* `src/verl_vla/utils/replay_pool.py`
* `src/verl_vla/utils/rlpd.py`
* `src/verl_vla/utils/dataloader/lerobot.py`
* `src/verl_vla/utils/data.py`
* `src/verl_vla/workers/engine/sac/training_worker.py`
* `src/verl_vla/workers/engine/sft/training_worker.py`

---

# Page: Flow-Matching Policy Optimization (FPO)

# Flow-Matching Policy Optimization (FPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/entrypoints/train/fpo.py](src/verl_vla/entrypoints/train/fpo.py)
- [src/verl_vla/models/pi0_torch/__init__.py](src/verl_vla/models/pi0_torch/__init__.py)
- [src/verl_vla/models/pi0_torch/embodiments/base.py](src/verl_vla/models/pi0_torch/embodiments/base.py)
- [src/verl_vla/models/pi0_torch/value_head.py](src/verl_vla/models/pi0_torch/value_head.py)
- [src/verl_vla/trainer/fpo/__init__.py](src/verl_vla/trainer/fpo/__init__.py)
- [src/verl_vla/trainer/fpo/config.py](src/verl_vla/trainer/fpo/config.py)
- [src/verl_vla/trainer/fpo/fpo_ray_trainer.py](src/verl_vla/trainer/fpo/fpo_ray_trainer.py)
- [src/verl_vla/workers/engine/__init__.py](src/verl_vla/workers/engine/__init__.py)
- [src/verl_vla/workers/engine/fpo/__init__.py](src/verl_vla/workers/engine/fpo/__init__.py)
- [src/verl_vla/workers/engine/fpo/training_worker.py](src/verl_vla/workers/engine/fpo/training_worker.py)
- [src/verl_vla/workflows/config/train/fpo.yaml](src/verl_vla/workflows/config/train/fpo.yaml)
- [src/verl_vla/workflows/config/trainer/fpo_trainer.yaml](src/verl_vla/workflows/config/trainer/fpo_trainer.yaml)
- [src/verl_vla/workflows/train/fpo.py](src/verl_vla/workflows/train/fpo.py)
- [tests/trainer/test_fpo.py](tests/trainer/test_fpo.py)

</details>



Flow-Matching Policy Optimization (FPO) is an on-policy reinforcement learning algorithm implemented in `verl-vla` to fine-tune flow-matching based VLA models (such as PI0). It adapts the PPO surrogate objective to the Conditional Flow Matching (CFM) loss space, allowing stable RL post-training for diffusion-like policies.

### Overview

The FPO implementation provides a complete on-policy training loop where the model collects experience in a simulator, computes advantages using Generalized Advantage Estimation (GAE) over semi-Markov transitions, and updates the policy using a clipped surrogate objective based on CFM loss ratios. Key features include:
*   **Semi-Markov GAE**: Handles action chunking by treating each multi-step chunk as a single transition with discounted cumulative rewards.
*   **Clipped CFM Surrogate**: Applies PPO-style clipping to the difference between "new" and "old" CFM losses.
*   **KV-Cache Prefix Reuse**: Optimizes rollout performance by caching invariant observation features.
*   **Value Head Warmup**: Supports training a standalone value head on frozen features before policy updates begin.

---

### System Architecture and Data Flow

The FPO workflow is orchestrated by `FPORayTrainer`, which manages the interaction between the `TrainCluster` (environment workers and actor/rollout workers) and the `FPOTrainingWorker`.

#### Data Flow: Environment to Training
The following diagram illustrates how raw environment steps are transformed into FPO-compatible transitions.

"Environment to FPO Data Transformation"
```mermaid
graph TD
    subgraph EnvLoop ["EnvLoop (TrainCluster)"]
        [Rollout_DataProto] --> |"Contains S steps"| [prepare_fpo_actor_input]
        [rollout_end_obs] --> |"Final Observation"| [prepare_fpo_actor_input]
    end

    subgraph Transformation ["verl_vla.trainer.fpo.fpo_ray_trainer.prepare_fpo_actor_input"]
        A["Align obs[t] with next_obs[t+1]"]
        B["Sum substep rewards with gamma discount"]
        C["Compute executed_steps for semi-Markov discount"]
        D["Generate info.action_valids for CFM masking"]
    end

    [prepare_fpo_actor_input] --> A
    A --> B
    B --> C
    C --> D
    D --> [FPOTrainingWorker.update_actor]
```
**Sources:** `src/verl_vla/trainer/fpo/fpo_ray_trainer.py:26-145`(), `src/verl_vla/trainer/fpo/fpo_ray_trainer.py:148-156`()

---

### Core Components

#### 1. FPORayTrainer
The `FPORayTrainer` is the top-level orchestrator. It executes the training loop by calling `cluster.rollout()` to collect data and `cluster.update_actor()` to perform the optimization steps. It utilizes `prepare_fpo_actor_input` to convert environment feedback (which occurs at the low-level control frequency) into semi-MDP transitions corresponding to policy action chunks.

**Sources:** `src/verl_vla/trainer/fpo/fpo_ray_trainer.py:148-156`(), `src/verl_vla/trainer/fpo/fpo_ray_trainer.py:26-40`()

#### 2. FPOTrainingWorker
The `FPOTrainingWorker` inherits from `verl.TrainingWorker` and implements the FPO-specific optimization logic. It manages:
*   **Value Optimizer**: A separate Adam optimizer for the state-value head `PI0FPOValueHead`.
*   **GAE Computation**: The `compute_gae` function calculates advantages over rollout chunks, ensuring recursion does not cross terminal boundaries.
*   **Clipped Loss**: The `clipped_policy_loss` function implements the surrogate objective where the "log ratio" is derived from the difference in CFM losses between the current policy and the reference (old) policy.

**Sources:** `src/verl_vla/workers/engine/fpo/training_worker.py:89-117`(), `src/verl_vla/workers/engine/fpo/training_worker.py:26-42`(), `src/verl_vla/workers/engine/fpo/training_worker.py:45-60`()

#### 3. PI0FPOValueHead
For models like PI0, a lightweight MLP value head is attached to the frozen observation features. It pools prefix embeddings and concatenates them with robot state features to predict the scalar state value $V(s)$.

**Sources:** `src/verl_vla/models/pi0_torch/value_head.py:23-45`()

---

### Implementation Details

#### Semi-Markov GAE
Because VLA models often predict action chunks (e.g., 50 steps), the trainer treats each chunk as a single step in a semi-Markov Decision Process. The discount factor for a chunk is $\gamma^k$, where $k$ is the number of steps executed before the episode ended or the chunk finished.

| Parameter | Function | Logic |
| :--- | :--- | :--- |
| `rewards` | `prepare_fpo_actor_input` | $\sum_{i=0}^{k-1} \gamma^i \cdot r_i$ |
| `discounts` | `prepare_fpo_actor_input` | $\gamma^k \cdot (1 - done)$ |
| `gae_discounts` | `prepare_fpo_actor_input` | $(\gamma \lambda)^k \cdot (1 - done)$ |

**Sources:** `src/verl_vla/trainer/fpo/fpo_ray_trainer.py:101-116`(), `src/verl_vla/workers/engine/fpo/training_worker.py:35-42`()

#### Clipped CFM Objective
FPO uses a PPO-style clipping mechanism applied to the CFM loss. The "ratio" is defined as $\exp(\mathcal{L}_{CFM}^{old} - \mathcal{L}_{CFM}^{new})$.
The loss is calculated as:
$$\text{Loss} = \mathbb{E} [ \max( -A \cdot ratio, -A \cdot \text{clip}(ratio, 1-\epsilon, 1+\epsilon) ) ]$$

**Sources:** `src/verl_vla/workers/engine/fpo/training_worker.py:51-56`()

---

### Configuration and Entrypoint

The FPO workflow is configured via Hydra and executed using the `vvla-train-fpo` entrypoint.

#### FPOTrainerConfig
Key configuration parameters defined in `FPOTrainerConfig`:
*   `total_training_steps`: Total iterations of rollout and update.
*   `gamma`: Per-environment-step discount factor (default: 0.995).
*   `gae_lambda`: GAE trace decay (default: 0.99).
*   `step_penalty`: A constant penalty subtracted from each action chunk to encourage efficiency.
*   `val_before_train`: Boolean to trigger an initial evaluation.

**Sources:** `src/verl_vla/trainer/fpo/config.py:12-41`(), `src/verl_vla/workflows/config/trainer/fpo_trainer.yaml:5-47`()

#### CLI Usage
The entrypoint `vvla-train-fpo` invokes `run_fpo` with the composed Hydra configuration.
```bash
vvla-train-fpo trainer.experiment_name=my-fpo-run trainer.total_training_steps=500
```
**Sources:** `src/verl_vla/entrypoints/train/fpo.py:7-15`(), `src/verl_vla/workflows/config/train/fpo.yaml:4-19`()

---

### Training Architecture Diagram

This diagram maps the logical training phases to the specific code entities responsible for them.

"FPO Logic to Code Entity Mapping"
```mermaid
graph LR
    subgraph Cluster ["Distributed Cluster"]
        A["VLAActorRolloutRefWorker"]
    end

    subgraph Trainer ["FPORayTrainer"]
        B["rollout()"]
        C["prepare_fpo_actor_input()"]
        D["update_actor()"]
    end

    subgraph Worker ["FPOTrainingWorker"]
        E["compute_gae()"]
        F["clipped_policy_loss()"]
        G["value_optimizer.step()"]
    end

    A -->|"DataProto"| B
    B --> C
    C --> D
    D -->|"Dispatch"| E
    E --> F
    F --> G
```
**Sources:** `src/verl_vla/trainer/fpo/fpo_ray_trainer.py:148-156`(), `src/verl_vla/workers/engine/fpo/training_worker.py:89-97`(), `src/verl_vla/workers/engine/__init__.py:15-18`()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/envs/action_executor.py](src/verl_vla/envs/action_executor.py)
- [src/verl_vla/envs/base.py](src/verl_vla/envs/base.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/env/config.py](src/verl_vla/workers/env/config.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workflows/config/env/env.yaml](src/verl_vla/workflows/config/env/env.yaml)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [tests/envs/test_action_executor.py](tests/envs/test_action_executor.py)
- [tests/envs/test_base_env_teleop_recording.py](tests/envs/test_base_env_teleop_recording.py)
- [tests/envs/test_recorder_mode.py](tests/envs/test_recorder_mode.py)

</details>



The Environment System in `verl-vla` provides a unified abstraction layer for interacting with robot simulators and physical hardware. It treats backends as interchangeable components, ensuring that higher-level training and data collection workflows (like SAC, SFT, or Teleop) remain decoupled from the specific physics engine or robot API being used.

### System Overview

The system is built on a hierarchical architecture where `BaseEnv` serves as the primary integration boundary. It wraps simulator-specific logic to provide standardized features such as action chunking, teleoperation intervention, and demonstration recording.

#### Key Components
*   **BaseEnv**: An abstract interface extending `gym.Env` that manages the lifecycle of environment steps, including action chunking and recording logic [src/verl_vla/envs/base.py:39-69]().
*   **ActionExecutor**: Manages the temporal execution of action chunks, supporting both `SerialActionExecutor` for blocking execution and `AsyncActionExecutor` for continuous background execution with replanning [src/verl_vla/envs/action_executor.py:125-220]().
*   **EnvWorker**: A Ray-managed worker class that encapsulates environment instances and handles distributed communication via `DataProto` [src/verl_vla/workers/env/env_worker.py:114-118]().
*   **EnvManager**: A process isolation layer that runs the simulator in a separate subprocess to prevent memory leaks or crashes from affecting the main training process [src/verl_vla/workers/env/env_manager.py:151-170]().
*   **Simulator Backends**: Specialized implementations for LIBERO, Isaac Lab Arena, and real-world robots (Piper) [src/verl_vla/workers/env/config.py:34-52]().

### Environment Architecture

The following diagram illustrates how natural language concepts for robot interaction map to specific code entities within the environment system.

**Entity Mapping: Interaction Space to Code Space**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Robot Task"]
        B["Human Intervention"]
        C["Action Chunking"]
        D["Demo Recording"]
        E["Temporal Upsampling"]
    end

    subgraph "Code Entity Space"
        A1["BaseEnv.env_step"]
        B1["TeleopController"]
        C1["BaseEnv.step(action_chunk)"]
        D1["MultiRecorder"]
        E1["ActionInterpolationConfig"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|"Publishes"| B1
    C1 -->|"Delegates to"| C2["ActionExecutor"]
    C2 -->|"Iterates"| A1
    A1 -->|"Triggers"| D1
```
*Sources: [src/verl_vla/envs/base.py:39-69](), [src/verl_vla/envs/base.py:98-115](), [src/verl_vla/envs/action_executor.py:31-40]()*

### Execution Flow

The `BaseEnv` handles the complexity of mapping high-level policy outputs (often predicted in chunks) to low-level simulator steps. It utilizes an `ActionExecutor` to handle the timing and interpolation of these chunks.

**Component Interaction Diagram**
```mermaid
sequenceDiagram
    participant W as EnvWorker
    participant M as EnvManager
    participant B as BaseEnv (Subclass)
    participant AE as ActionExecutor
    participant R as MultiRecorder

    W->>M: start_simulator()
    M->>B: env_init()
    W->>M: step(action_chunk)
    M->>B: step(action_chunk)
    B->>AE: exchange(action_chunk)
    loop for step in chunk
        AE->>B: _execute_action_step(action)
        B->>B: mask_step(action)
        B->>B: apply_teleop_action()
        B->>B: env_step()
        B->>R: record_once()
    end
    AE->>B: return execution_slice
    B->>M: return step_results
    M->>W: DataProto(obs, rewards, ...)
```
*Sources: [src/verl_vla/workers/env/env_manager.py:177-205](), [src/verl_vla/envs/base.py:98-115](), [src/verl_vla/envs/action_executor.py:143-168](), [src/verl_vla/workers/env/env_worker.py:76-111]()*

### Core Modules

| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `BaseEnv` | Abstract interface for all robot/sim backends. | `step`, `reset`, `env_step`, `env_reset` |
| `ActionExecutor` | Logic for consuming action chunks over time. | `exchange`, `reset`, `_prepare` |
| `EnvWorker` | Ray worker for distributed rollouts. | `init_worker`, `reset_env`, `env_interact_step` |
| `EnvManager` | Subprocess management and NUMA affinity. | `start_simulator`, `set_process_numa_affinity` |
| `MultiRecorder` | Multiplexes data to various storage backends. | `record_once`, `save_episode` |

*Sources: [src/verl_vla/envs/base.py:39-69](), [src/verl_vla/envs/action_executor.py:102-124](), [src/verl_vla/workers/env/env_worker.py:114-118](), [src/verl_vla/workers/env/env_manager.py:151-170]()*

### Performance and Pacing
For real-time teleoperation or consistent simulation, the system includes a `pace_calls` decorator. This ensures that the `mask_step` function maintains a stable frequency (e.g., 30Hz) as defined by the `target_step_hz` configuration [src/verl_vla/envs/base.py:81](). If the simulator cannot maintain this rate, the system logs performance warnings via the `rate_limiter` utility [src/verl_vla/utils/envs/rate_limiter.py:95-106]().

---

### Child Pages

For detailed information on specific subsystems, refer to the following pages:

*   **[BaseEnv and Environment Workers](#5.1)**: Details the abstract interface, action chunking (Serial vs. Async), subprocess isolation via `EnvManager`, and NUMA affinity management for high-performance rollouts.
*   **[Simulator Backends](#5.2)**: Comprehensive guide to the supported backends: **LIBERO** (MuJoCo manipulation), **Isaac Lab Arena** (Humanoid/G1), and **Piper** (Real-world ROS 2 robot).
*   **[Recording System](#5.3)**: Overview of the recording infrastructure, including `LeRobotDatasetRecorder` for training data and `VideoRecorder` for visualization.

*Sources: [src/verl_vla/envs/base.py:1-69](), [src/verl_vla/workers/env/env_worker.py:1-118](), [src/verl_vla/workers/env/env_manager.py:1-170](), [src/verl_vla/envs/action_executor.py:1-73]()*

---

# Page: BaseEnv and Environment Workers

# BaseEnv and Environment Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/envs/action_executor.py](src/verl_vla/envs/action_executor.py)
- [src/verl_vla/envs/base.py](src/verl_vla/envs/base.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/env/config.py](src/verl_vla/workers/env/config.py)
- [src/verl_vla/workers/env/env_manager.py](src/verl_vla/workers/env/env_manager.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workflows/config/env/env.yaml](src/verl_vla/workflows/config/env/env.yaml)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [tests/envs/test_action_executor.py](tests/envs/test_action_executor.py)
- [tests/envs/test_base_env_teleop_recording.py](tests/envs/test_base_env_teleop_recording.py)
- [tests/envs/test_recorder_mode.py](tests/envs/test_recorder_mode.py)

</details>



This section details the environment abstraction layer in `verl-vla`. It covers the core `BaseEnv` interface, the mechanisms for distributed execution via `EnvWorker` and `EnvManager`, action chunking and interpolation, and the low-level management of simulator subprocesses and hardware affinity.

## BaseEnv Interface

`BaseEnv` serves as the primary abstract interface for all simulator backends in `verl-vla` [src/verl_vla/envs/base.py:39-69](). It wraps a vector of environments and provides standard Gymnasium-style methods (`step`, `reset`, `close`) while handling complex logic for action chunking, teleoperation interventions, and data recording.

### Key Lifecycle Methods
Subclasses must implement specific hooks to integrate different simulators:
*   `env_init()`: Initializes simulator-specific resources [src/verl_vla/envs/base.py:59-59]().
*   `env_reset(env_ids, reset_eval)`: Resets specific environments and returns initial observations [src/verl_vla/envs/base.py:60-61]().
*   `env_step(action, env_ids)`: Executes a single-step action of shape `[B, D]` [src/verl_vla/envs/base.py:62-64]().
*   `env_close()`: Cleans up simulator resources [src/verl_vla/envs/base.py:65-65]().

### Action Execution and Scheduling
The `step` method in `BaseEnv` accepts action chunks of shape `[B, T, D]` [src/verl_vla/envs/base.py:98-115](). Unlike standard Gym environments, it delegates execution to an `ActionExecutor` created during initialization [src/verl_vla/envs/base.py:94-94]().

`verl-vla` supports two primary execution modes configured via `ActionExecutionConfig` [src/verl_vla/envs/action_executor.py:58-66]():
1.  **SerialActionExecutor**: Synchronously executes the provided chunk or a smoothed plan prefix [src/verl_vla/envs/action_executor.py:125-169](). It can perform linear interpolation [src/verl_vla/envs/action_executor.py:31-35]() and temporal smoothing between consecutive plans [src/verl_vla/envs/action_executor.py:43-48]().
2.  **AsyncActionExecutor**: Executes actions continuously in a background thread [src/verl_vla/envs/action_executor.py:178-195](). This allows the simulator to keep running while the next model inference is in flight. It supports "re-planning" at tick boundaries and can blend overlapping action tails [src/verl_vla/envs/action_executor.py:193-194]().

### Teleop and Recording Loop
For data collection and DAgger workflows, `BaseEnv` provides a `record()` loop [src/verl_vla/envs/base.py:148-185](). This loop:
1.  Polls actions from a `TeleopController` [src/verl_vla/envs/base.py:157-157]().
2.  Applies actions to the simulator via `mask_step()` [src/verl_vla/envs/base.py:163-176]().
3.  Handles manual resets and reward signals triggered by the teleop interface [src/verl_vla/envs/base.py:158-160]().

### Data Flow: Natural Language to Code Entities
The following diagram illustrates how high-level environment concepts map to specific code entities within the `BaseEnv` hierarchy.

**Environment Abstraction Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Action Chunking"]
        B["Teleoperation"]
        C["Simulator Backend"]
        D["Rate Limiting"]
    end

    subgraph "Code Entity Space"
        A1["BaseEnv.step()"]
        A2["ActionExecutor.exchange()"]
        B1["TeleopController"]
        B2["BaseEnv.record()"]
        C1["env_step() Hook"]
        C2["LiberoEnv / ArenaEnv"]
        D1["pace_calls()"]
        D2["target_step_hz"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
**Sources:** [src/verl_vla/envs/base.py:39-185](), [src/verl_vla/envs/action_executor.py:102-123](), [src/verl_vla/utils/envs/rate_limiter.py:36-36]()

---

## Environment Workers and Ray Integration

The `EnvWorker` class integrates the environment into the Ray-based distributed cluster [src/verl_vla/workers/env/env_worker.py:114-114](). It acts as a bridge between the `TrainCluster` (specifically the `EnvLoop`) and the underlying `EnvManager`.

### Distributed Communication
`EnvWorker` utilizes `DataProto` for efficient data transfer between the actor/rollout mesh and the environment mesh [src/verl_vla/workers/env/env_worker.py:76-111]().
*   **Dispatch**: Uses `dispatch_lazy_compute_data_proto` to receive actions from the actor [src/verl_vla/workers/env/env_worker.py:53-53]().
*   **Collection**: Uses `collect_lazy_compute_data_proto` to return observations, rewards, and termination signals [src/verl_vla/workers/env/env_worker.py:64-64]().

### EnvWorker Lifecycle
1.  **Initialization**: Sets up the device mesh (GPU or CPU) and initializes the `DistProfiler` [src/verl_vla/workers/env/env_worker.py:131-153]().
2.  **Simulator Creation**: Spawns `EnvManager` instances for the requested modes (train/eval) [src/verl_vla/workers/env/env_worker.py:182-205]().
3.  **Interaction**: Executes the `step` method which delegates to the `EnvManager` subprocess [src/verl_vla/workers/env/env_worker.py:255-274]().

**Worker Interaction Diagram**
```mermaid
graph LR
    subgraph "Ray Actor Mesh"
        EL["EnvLoop"]
        RL["HFRollout"]
    end

    subgraph "Ray Env Mesh"
        EW["EnvWorker"]
        EM["EnvManager (Main Process)"]
        SW["_simulator_worker (Subprocess)"]
    end

    EL -- "generate_sequences" --> RL
    RL -- "DataProto (Actions)" --> EW
    EW -- "command_queue" --> EM
    EM -- "mp.Process" --> SW
    SW -- "result_queue" --> EM
    EM -- "DataProto (Obs/Rew)" --> EW
    EW -- "DataProto" --> EL
```
**Sources:** [src/verl_vla/workers/env/env_worker.py:114-274](), [src/verl_vla/train_cluster/env_loop.py:37-106](), [src/verl_vla/workers/env/env_manager.py:151-205]()

---

## EnvManager and Subprocess Isolation

To prevent simulator crashes or memory leaks from affecting the main Ray worker, `verl-vla` uses `EnvManager` to isolate simulators in separate Python processes using `spawn` context [src/verl_vla/workers/env/env_manager.py:183-183]().

### Subprocess Communication
Communication between the `EnvWorker` and the simulator subprocess (`_simulator_worker`) occurs via two `multiprocessing.Queue` objects:
1.  **command_queue**: Sends tasks like `reset`, `step`, or `close` [src/verl_vla/workers/env/env_manager.py:185-185]().
2.  **result_queue**: Receives the output dictionaries from the simulator [src/verl_vla/workers/env/env_manager.py:186-186]().

### NUMA Affinity Management
For high-performance execution, `EnvManager` implements NUMA (Non-Uniform Memory Access) affinity management. This ensures that the simulator process runs on the CPU cores physically closest to the assigned GPU [src/verl_vla/workers/env/env_manager.py:39-136]().
*   `get_gpu_numa_node(gpu_id)`: Identifies the NUMA node for a given GPU via `pynvml` or `nvidia-smi` [src/verl_vla/workers/env/env_manager.py:39-89]().
*   `set_process_numa_affinity(gpu_id)`: Binds the process to the specific CPU list of that NUMA node using `os.sched_setaffinity` [src/verl_vla/workers/env/env_manager.py:115-136]().

**Sources:** [src/verl_vla/workers/env/env_manager.py:39-136](), [src/verl_vla/workers/env/env_manager.py:183-205]()

---

## Configuration

The environment system is configured via Hydra using the `EnvWorkerConfig` dataclass [src/verl_vla/workers/env/config.py:54-96]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `auto_reset` | `bool` | Whether to reset envs automatically in `BaseEnv.step` [src/verl_vla/workers/env/config.py:57-57]() |
| `target_step_hz` | `float` | Target frequency for the interaction loop; enables pacing [src/verl_vla/workers/env/config.py:60-60]() |
| `num_envs` | `int` | Number of parallel envs hosted by each worker [src/verl_vla/workers/env/config.py:63-63]() |
| `action_execution.mode`| `str` | `serial` or `async` scheduling [src/verl_vla/workflows/config/env/env.yaml:78-78]() |
| `modes` | `list` | List of modes to initialize (e.g., `["train", "eval"]`) [src/verl_vla/workers/env/config.py:62-62]() |

**Sources:** [src/verl_vla/workers/env/config.py:34-96](), [src/verl_vla/workflows/config/env/env.yaml:51-124]()

---

# Page: Simulator Backends

# Simulator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_collection/piper/README.md](examples/data_collection/piper/README.md)
- [examples/data_collection/piper/capture_initial_pose.py](examples/data_collection/piper/capture_initial_pose.py)
- [examples/data_collection/piper/capture_initial_pose.sh](examples/data_collection/piper/capture_initial_pose.sh)
- [examples/data_collection/piper/run.sh](examples/data_collection/piper/run.sh)
- [examples/data_collection/piper/setup.sh](examples/data_collection/piper/setup.sh)
- [requirements-piper.txt](requirements-piper.txt)
- [src/verl_vla/entrypoints/replay.py](src/verl_vla/entrypoints/replay.py)
- [src/verl_vla/envs/arena/arena_env.py](src/verl_vla/envs/arena/arena_env.py)
- [src/verl_vla/envs/arena/config.py](src/verl_vla/envs/arena/config.py)
- [src/verl_vla/envs/isaac/isaac_env.py](src/verl_vla/envs/isaac/isaac_env.py)
- [src/verl_vla/envs/libero/libero_env.py](src/verl_vla/envs/libero/libero_env.py)
- [src/verl_vla/envs/piper/backend.py](src/verl_vla/envs/piper/backend.py)
- [src/verl_vla/envs/piper/config.py](src/verl_vla/envs/piper/config.py)
- [src/verl_vla/envs/piper/ik.py](src/verl_vla/envs/piper/ik.py)
- [src/verl_vla/envs/piper/piper_env.py](src/verl_vla/envs/piper/piper_env.py)
- [src/verl_vla/recorder/dataset.py](src/verl_vla/recorder/dataset.py)
- [src/verl_vla/teleop/strategies/keyboard_piper.py](src/verl_vla/teleop/strategies/keyboard_piper.py)
- [src/verl_vla/teleop/strategies/pico_xr_piper.py](src/verl_vla/teleop/strategies/pico_xr_piper.py)
- [src/verl_vla/workflows/config/env/simulator/arena.yaml](src/verl_vla/workflows/config/env/simulator/arena.yaml)
- [src/verl_vla/workflows/config/env/simulator/arena/g1.yaml](src/verl_vla/workflows/config/env/simulator/arena/g1.yaml)
- [src/verl_vla/workflows/config/env/simulator/arena/gr1.yaml](src/verl_vla/workflows/config/env/simulator/arena/gr1.yaml)
- [src/verl_vla/workflows/config/env/simulator/arena/libero.yaml](src/verl_vla/workflows/config/env/simulator/arena/libero.yaml)
- [src/verl_vla/workflows/config/env/simulator/piper.yaml](src/verl_vla/workflows/config/env/simulator/piper.yaml)
- [tests/envs/piper/test_backend.py](tests/envs/piper/test_backend.py)

</details>



The `verl-vla` framework supports three primary simulator backends, each catering to different stages of robot learning: **LIBERO** for desktop manipulation benchmarks, **Isaac Lab Arena** for high-fidelity humanoid simulation and RL post-training, and **Piper** for real-world deployment and data collection. These backends are abstracted behind the `BaseEnv` interface, allowing the same training and teleoperation logic to operate across simulation and reality.

### Code-to-System Mapping

The following diagram bridges the high-level simulator concepts to their specific implementation classes and configuration files within the codebase.

**Simulator Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LBR["LIBERO (MuJoCo)"]
        ILA["Isaac Lab Arena"]
        PPR["Piper (Real Robot)"]
    end

    subgraph "Code Entity Space"
        LE["LiberoEnv"]
        AE["IsaacLabArenaEnv"]
        PE["PiperEnv"]
        
        AC["ArenaSimulatorConfig"]
        PC["PiperConfig"]
        
        AB["ArenaEmbodiment"]
        PB["PiperBackend"]
        PIK["PiperIKSolver"]
    end

    LBR --- LE
    ILA --- AE
    PPR --- PE

    AE --> AC
    AE --> AB
    PE --> PC
    PE --> PB
    PB --> PIK

    style LE stroke-dasharray: 5 5
    style AE stroke-dasharray: 5 5
    style PE stroke-dasharray: 5 5
```
**Sources:** [src/verl_vla/envs/libero/libero_env.py:27-27](), [src/verl_vla/envs/arena/arena_env.py:80-98](), [src/verl_vla/envs/piper/piper_env.py:27-30](), [src/verl_vla/envs/arena/config.py:34-34](), [src/verl_vla/envs/piper/config.py:77-80](), [src/verl_vla/envs/piper/backend.py:48-49](), [src/verl_vla/envs/piper/ik.py:1-20]()

---

## Isaac Lab Arena

The Arena backend is built on NVIDIA Isaac Lab and provides high-fidelity simulation for humanoid robots (Unitree G1, Fourier GR1) and Franka arms. It is the primary environment for **DSRL** (Decoupled Steering RL) and **RECAP** workflows.

### Implementation Details
`IsaacLabArenaEnv` handles the lifecycle of the Omniverse application and Isaac stage. Because Isaac Sim resource initialization (USD composition, GPU context) is heavy, the backend uses a file-based lock `_serialize_arena_startup` to prevent concurrent startup spikes when multiple Ray `EnvWorkers` initialize on the same node [src/verl_vla/envs/arena/arena_env.py:42-60]().

The environment is embodiment-agnostic, delegating robot-specific logic (joint maps, action scaling, observation extraction) to an `ArenaEmbodiment` adapter [src/verl_vla/envs/arena/arena_env.py:130-135]().

### Configuration and Space
- **Observation Space**: Typically includes `robot_head_cam_rgb` (480x640) and proprioceptive state [src/verl_vla/envs/arena/config.py:35-36]().
- **Action Space**: Varies by embodiment (e.g., 50-dim for G1 WBC) [src/verl_vla/envs/arena/config.py:27]().
- **Profiles**: Supports multiple profiles via Hydra defaults: `g1`, `gr1`, and `libero` [src/verl_vla/workflows/config/env/simulator/arena.yaml:18-30]().

**Sources:** [src/verl_vla/envs/arena/arena_env.py:80-149](), [src/verl_vla/envs/arena/config.py:23-90](), [src/verl_vla/workflows/config/env/simulator/arena.yaml:1-79]()

---

## Piper (Real Robot via pyAgxArm)

`PiperEnv` provides an interface for real AgileX Piper robot arms. Unlike previous versions using ROS 2, the current implementation uses `PiperBackend` which leverages `pyAgxArm` for direct CAN communication and `Pinocchio` for Inverse Kinematics (IK).

### System Data Flow
The Piper backend bridges the Python `BaseEnv` API to the physical hardware using a dedicated runtime for each arm.

**Piper Hardware Data Flow**
```mermaid
sequenceDiagram
    participant EV as EnvWorker
    participant PE as PiperEnv
    participant PB as PiperBackend
    participant IK as PiperIKSolver
    participant DRV as pyAgxArm Driver
    participant HW as Piper Hardware (CAN)

    EV->>PE: env_step(action)
    PE->>PB: apply_action(action)
    PB->>IK: clip_to_limits(joints)
    PB->>DRV: move_j(joint_angles)
    DRV->>HW: SocketCAN Frame
    HW-->>DRV: get_joint_angles()
    PB-->>PE: read_state()
    PE-->>EV: observation.state
```
**Sources:** [src/verl_vla/envs/piper/piper_env.py:85-97](), [src/verl_vla/envs/piper/backend.py:162-185](), [src/verl_vla/envs/piper/backend.py:98-100]()

### Key Features
- **Inverse Kinematics**: Uses `PiperIKSolver` (based on Pinocchio and CasADi) to convert Cartesian TCP deltas from teleoperation into absolute joint positions [src/verl_vla/envs/piper/backend.py:120-160]().
- **Dual-Arm Support**: Configurable for single or dual-arm operation via `PiperConfig.arms` [src/verl_vla/envs/piper/config.py:81-86]().
- **Camera Integration**: Directly manages V4L2 cameras using `OpenCVCamera` from the LeRobot library [src/verl_vla/envs/piper/backend.py:56-69]().
- **Safety**: Implements `clip_to_limits` within the IK solver and hardware-level reset trajectories [src/verl_vla/envs/piper/backend.py:171-171](), [src/verl_vla/envs/piper/config.py:109-112]().
- **Initial Pose Capture**: Provides a utility script `capture_initial_pose.py` to read current hardware joint angles and format them as Hydra configuration values [examples/data_collection/piper/capture_initial_pose.py:16-79]().

**Sources:** [src/verl_vla/envs/piper/piper_env.py:27-102](), [src/verl_vla/envs/piper/backend.py:48-200](), [src/verl_vla/envs/piper/config.py:77-165](), [src/verl_vla/workflows/config/env/simulator/piper.yaml:1-179]()

---

## LIBERO

The LIBERO backend uses MuJoCo to simulate desktop manipulation tasks. It is the primary environment for SFT benchmarking and initial VLA evaluation.

### Implementation and Setup
- **Class**: `LiberoEnv` [src/verl_vla/envs/libero/libero_env.py:27]()
- **Observation**: Typically includes a `wrist` camera and a `front` camera.
- **Action Space**: 7-dim (Delta XYZ + Delta RPY + Gripper).
- **Environment Worker**: Can run multiple instances in parallel on CPU or GPU using EGL/OSMesa rendering.

**Sources:** [src/verl_vla/envs/libero/libero_env.py:27-27]()

---

## Comparison of Backend Configurations

| Feature | LIBERO | Isaac Lab Arena | Piper (Real) |
| :--- | :--- | :--- | :--- |
| **Simulator** | MuJoCo | Isaac Sim / Omniverse | Physical Hardware |
| **Communication** | Python Bindings | Python Bindings | pyAgxArm / SocketCAN |
| **Typical Embodiment** | Franka Panda | Unitree G1 / Fourier GR1 | AgileX Piper (X/H/L) |
| **Action Space** | Task Space (EEF) | Joint Space / WBC | Joint Space (Absolute) |
| **Parallelism** | High (Subprocess) | Medium (Vectorized) | None (1 Worker/Robot) |
| **Primary Use** | SFT / Benchmark | RL Post-Training | Data Collection / Eval |

**Sources:** [src/verl_vla/envs/piper/piper_env.py:43-46](), [src/verl_vla/envs/arena/arena_env.py:130-138](), [src/verl_vla/envs/arena/config.py:27-34](), [src/verl_vla/envs/piper/config.py:134-135]()

---

# Page: Recording System

# Recording System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/upload_lerobot_dataset.py](scripts/upload_lerobot_dataset.py)
- [src/verl_vla/recorder/__init__.py](src/verl_vla/recorder/__init__.py)
- [src/verl_vla/recorder/async_recorder.py](src/verl_vla/recorder/async_recorder.py)
- [src/verl_vla/recorder/base.py](src/verl_vla/recorder/base.py)
- [src/verl_vla/recorder/config.py](src/verl_vla/recorder/config.py)
- [src/verl_vla/recorder/impl/__init__.py](src/verl_vla/recorder/impl/__init__.py)
- [src/verl_vla/recorder/impl/lerobot.py](src/verl_vla/recorder/impl/lerobot.py)
- [src/verl_vla/recorder/impl/video.py](src/verl_vla/recorder/impl/video.py)
- [src/verl_vla/recorder/recorder.py](src/verl_vla/recorder/recorder.py)
- [src/verl_vla/recorder/strategies/__init__.py](src/verl_vla/recorder/strategies/__init__.py)
- [src/verl_vla/recorder/strategies/arena.py](src/verl_vla/recorder/strategies/arena.py)
- [src/verl_vla/recorder/strategies/base.py](src/verl_vla/recorder/strategies/base.py)
- [src/verl_vla/recorder/strategies/libero.py](src/verl_vla/recorder/strategies/libero.py)
- [src/verl_vla/recorder/strategies/piper.py](src/verl_vla/recorder/strategies/piper.py)
- [src/verl_vla/recorder/strategies/registry.py](src/verl_vla/recorder/strategies/registry.py)

</details>



The recording system in `verl-vla` provides a unified infrastructure for capturing robot rollout data, including observations, actions, rewards, and metadata. It supports multiple backends, such as the **LeRobot** dataset format for training and **MP4 video** for visualization. The system is designed to handle multi-environment parallel rollouts and can operate asynchronously to minimize the impact on simulation throughput.

## Core Abstractions

The system is built around a common interface that allows different recording implementations to be composed and swapped.

### BaseRecorder
The `BaseRecorder` [src/verl_vla/recorder/base.py:24-68]() is an abstract base class defining the lifecycle of a recording session:
*   `record_once`: Captures a single timestep of environment data [src/verl_vla/recorder/base.py:28-43]().
*   `save_episode`: Flushes buffered frames to persistent storage (e.g., disk) [src/verl_vla/recorder/base.py:46-48]().
*   `clear_episode`: Discards the current in-memory buffer [src/verl_vla/recorder/base.py:50-52]().
*   `pop_completed`: Returns the path to a finalized artifact (like a LeRobot dataset root) [src/verl_vla/recorder/base.py:53-55]().

### MultiRecorder
The `MultiRecorder` [src/verl_vla/recorder/recorder.py:31-142]() acts as a composite wrapper. It fans out all recorder calls to a list of enabled concrete recorders (e.g., both LeRobot and Video) [src/verl_vla/recorder/recorder.py:99-112](). It is typically instantiated via `MultiRecorder.from_cfg` [src/verl_vla/recorder/recorder.py:41-81]().

### AsyncRecorder
To prevent recording overhead from slowing down environment workers, the `AsyncRecorder` [src/verl_vla/recorder/async_recorder.py:38-150]() wraps another recorder and executes all operations on a background thread [src/verl_vla/recorder/async_recorder.py:52-53](). 
*   Non-blocking calls like `record_once` and `save_episode` are enqueued via `_RecorderCommand` [src/verl_vla/recorder/async_recorder.py:71-92]().
*   Synchronization points like `pop_completed` and `finalize` wait for the background thread to finish all pending tasks before returning [src/verl_vla/recorder/async_recorder.py:99-111]().
*   It performs shallow copies of input data (like `numpy` arrays) to avoid race conditions if the caller modifies the data before the background thread processes it [src/verl_vla/recorder/async_recorder.py:152-161]().

**Sources:**
* `src/verl_vla/recorder/base.py`
* `src/verl_vla/recorder/recorder.py`
* `src/verl_vla/recorder/async_recorder.py`

## Data Flow and Lifecycle

The following diagram illustrates the relationship between the high-level `MultiRecorder` and the underlying implementations during a typical rollout.

### Recorder Entity Relationship
```mermaid
graph TD
    subgraph "Logic Layer"
        MR["MultiRecorder"]
        AR["AsyncRecorder (Optional)"]
    end

    subgraph "Implementation Layer"
        LR["LeRobotDatasetRecorder"]
        VR["VideoRecorder"]
    end

    subgraph "Strategy Layer"
        LRS["BaseLeRobotStrategy"]
        LIB["LiberoLeRobotStrategy"]
        ARE["ArenaLeRobotStrategy"]
        PIP["PiperLeRobotStrategy"]
    end

    MR -->|Wraps| AR
    AR -->|Offloads to| LR
    AR -->|Offloads to| VR
    
    LR -->|Uses| LRS
    VR -->|Uses| LRS
    
    LRS <|-- LIB
    LRS <|-- ARE
    LRS <|-- PIP
```
**Sources:** [src/verl_vla/recorder/recorder.py:31-81](), [src/verl_vla/recorder/strategies/registry.py:28-32]()

### Buffering Lifecycle
1.  **`record_once`**: Data is normalized using a strategy and appended to an in-memory `_pending_frames` list [src/verl_vla/recorder/impl/lerobot.py:101-112]().
2.  **`save_episode`**: The `_pending_frames` are committed to the underlying dataset (e.g., `lerobot.add_frame`) and the buffer is cleared [src/verl_vla/recorder/impl/lerobot.py:115-125]().
3.  **`pop_completed`**: The recorder finalizes the disk artifact (writing metadata, closing video streams) and returns the `Path` to the completed dataset [src/verl_vla/recorder/impl/lerobot.py:141-152]().

## Recording Strategies

Because different environments (LIBERO, Arena, Piper) have different observation keys and action dimensions, the system uses a **Strategy Pattern**. Each strategy implements `BaseLeRobotStrategy` [src/verl_vla/recorder/strategies/base.py:23-53]() to define:
*   **`features()`**: The LeRobot schema (shapes, dtypes, and names) [src/verl_vla/recorder/strategies/base.py:37-38]().
*   **`make_frame()`**: Logic to map raw environment dictionaries to the schema [src/verl_vla/recorder/strategies/base.py:41-53]().

### Supported Strategies
| Strategy | Env Type | Key Features |
| :--- | :--- | :--- |
| `LiberoLeRobotStrategy` | `libero` | Supports `image` and `wrist_image`, 8D state, 7D action [src/verl_vla/recorder/strategies/libero.py:55-84](). |
| `ArenaLeRobotStrategy` | `arena` | Configurable camera names, flexible state/action dimensions for humanoids [src/verl_vla/recorder/strategies/arena.py:58-86](). |
| `PiperLeRobotStrategy` | `piper` | Extends Arena strategy, allows per-camera image shapes for real robot setups [src/verl_vla/recorder/strategies/piper.py:26-53](). |

**Sources:**
* `src/verl_vla/recorder/strategies/base.py`
* `src/verl_vla/recorder/strategies/libero.py`
* `src/verl_vla/recorder/strategies/arena.py`
* `src/verl_vla/recorder/strategies/piper.py`
* `src/verl_vla/recorder/strategies/registry.py`

## Implementation Details

### LeRobotDatasetRecorder
The `LeRobotDatasetRecorder` [src/verl_vla/recorder/impl/lerobot.py:31-180]() manages a temporary LeRobot dataset on disk. It uses `get_lerobot_dataset_cls()` to instantiate the official `LeRobotDataset` [src/verl_vla/recorder/impl/lerobot.py:170-180](). 
*   **Video Encoding**: It supports hardware-accelerated encoding and configurable chunk settings like `video_files_size_in_mb` [src/verl_vla/recorder/impl/lerobot.py:177-179]().
*   **Persistence**: It creates a unique `repo_id` per rank and stage to avoid collisions in distributed settings [src/verl_vla/recorder/recorder.py:60]().

### VideoRecorder
The `VideoRecorder` [src/verl_vla/recorder/impl/video.py:32-187]() generates human-readable MP4 files.
*   **Frame Composition**: It tiles multiple camera views horizontally using `tile_images` [src/verl_vla/recorder/impl/video.py:98]().
*   **Text Overlay**: It appends a text panel at the bottom of each frame containing telemetry like `critic_value`, `action`, `reward`, and environment metadata [src/verl_vla/recorder/impl/video.py:99-108]().
*   **Implementation**: It uses `PIL.ImageDraw` to render text and `save_rollout_video` for final encoding [src/verl_vla/recorder/impl/video.py:117, 162]().

### Sequence Diagram: Recording a Step
```mermaid
sequenceDiagram
    participant E as EnvWorker
    participant M as MultiRecorder
    participant A as AsyncRecorder
    participant L as LeRobotDatasetRecorder
    participant S as LiberoLeRobotStrategy

    E->>M: record_once(obs, action, task)
    M->>A: record_once(...)
    Note over A: Enqueue Command
    A-->>M: Return Immediately
    
    loop Background Thread
        A->>L: record_once(...)
        L->>S: make_frame(obs, action)
        S-->>L: Normalized Frame Dict
        L->>L: Append to _pending_frames[env_id]
    end

    E->>M: save_episode(env_id)
    M->>A: save_episode(env_id)
    A->>L: save_episode(env_id)
    L->>L: dataset.add_frame(pending)
    L->>L: dataset.save_episode()
```
**Sources:** [src/verl_vla/recorder/async_recorder.py:131-146](), [src/verl_vla/recorder/impl/lerobot.py:82-125]()

## Dataset Persistence and Upload
Recorded LeRobot datasets are stored locally in a structured directory format. Users can merge these fragments or upload them to the Hugging Face Hub.

*   **Merging**: `merge_lerobot_datasets` allows combining multiple recorded shards into a single training-ready dataset [src/verl_vla/recorder/lerobot.py:29]().
*   **Uploading**: The script `scripts/upload_lerobot_dataset.py` provides a CLI to push local recordings to Hugging Face, automatically generating the required `README.md` and metadata tags [scripts/upload_lerobot_dataset.py:15-115](). It requires a valid `HF_TOKEN` and uses the `LeRobotDataset.push_to_hub()` API [scripts/upload_lerobot_dataset.py:101-114]().

**Sources:**
* `src/verl_vla/recorder/lerobot.py`
* `scripts/upload_lerobot_dataset.py`

---

# Page: Teleoperation System

# Teleoperation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/teleop/__init__.py](src/verl_vla/teleop/__init__.py)
- [src/verl_vla/teleop/config.py](src/verl_vla/teleop/config.py)
- [src/verl_vla/teleop/devices/__init__.py](src/verl_vla/teleop/devices/__init__.py)
- [src/verl_vla/teleop/obs_server/html/index.html](src/verl_vla/teleop/obs_server/html/index.html)
- [src/verl_vla/teleop/obs_server/html/xr_renderer.js](src/verl_vla/teleop/obs_server/html/xr_renderer.js)
- [src/verl_vla/teleop/obs_server/server.py](src/verl_vla/teleop/obs_server/server.py)
- [src/verl_vla/teleop/obs_server/teleop_server.py](src/verl_vla/teleop/obs_server/teleop_server.py)
- [src/verl_vla/teleop/strategies/__init__.py](src/verl_vla/teleop/strategies/__init__.py)
- [src/verl_vla/teleop/strategies/registry.py](src/verl_vla/teleop/strategies/registry.py)
- [src/verl_vla/teleop/strategies/xr_controller_arena.py](src/verl_vla/teleop/strategies/xr_controller_arena.py)
- [src/verl_vla/teleop/teleop_controller.py](src/verl_vla/teleop/teleop_controller.py)

</details>



The `verl-vla` teleoperation system provides a real-time, browser-based interface for controlling robots (simulated or real) and recording expert demonstrations. It is designed to support a variety of input devices—including keyboards, gamepads, and XR controllers—and allows for human intervention during autonomous rollouts (DAgger).

## System Architecture

The teleoperation infrastructure is built around three primary components: the `TeleopController` (which manages logic and device mapping), the `TeleopServer` (a FastAPI-based observation and input relay), and a browser-based frontend for visualization and input capture.

### Component Relationship

The following diagram illustrates how the core classes and processes interact to bridge the gap between environment observations and user inputs.

```mermaid
graph TD
    subgraph "Environment Process (Python)"
        A["TeleopController"] -- "manages" --> B["TeleopServer"]
        A -- "wraps" --> C["InterventionStrategyBase"]
        A -- "polls" --> D["DeviceBase"]
    end

    subgraph "TeleopServer Internals"
        B -- "holds" --> E["ObsStore"]
        B -- "runs" --> F["TeleopObsServer (FastAPI)"]
    end

    subgraph "Browser (Frontend)"
        G["index.html"] -- "WS: /ws/obs" --> E
        G -- "WS: /ws/input" --> F
        H["Keyboard/Gamepad/XR JS"] -- "sends events" --> G
    end

    subgraph "Data Flow"
        I["Env Observations"] --> A
        A -- "publish_obs()" --> B
        B -- "JPEG Encode" --> E
        F -- "Event Queue" --> D
    end
```

**Sources:**
- `TeleopController` definition: [src/verl_vla/teleop/teleop_controller.py:33-44]()
- `TeleopServer` initialization: [src/verl_vla/teleop/obs_server/teleop_server.py:149-165]()
- `TeleopObsServer` (FastAPI) creation: [src/verl_vla/teleop/obs_server/server.py:112-118]()

---

## TeleopController

The `TeleopController` acts as the primary API for environments to interact with the teleoperation system. It is responsible for:
1.  **Observation Publishing**: Encoding and sending environment images and states to the `TeleopServer` via `publish_obs()` [src/verl_vla/teleop/teleop_controller.py:93-109]().
2.  **Intervention Detection**: Determining if a human user has taken control via `is_intervening()`, which checks all active input devices [src/verl_vla/teleop/teleop_controller.py:111-115]().
3.  **Action Overriding**: Replacing or modifying autonomous model actions with human inputs using environment-specific `strategies` [src/verl_vla/teleop/teleop_controller.py:117-124]().
4.  **Record Control**: Handling meta-commands like "restart episode", "stop recording", or "manual reward" triggered by device buttons through `_pop_record_control()` [src/verl_vla/teleop/teleop_controller.py:149-158]().

For implementation details on observation stores and clock calibration, see **[TeleopController and Observation Server](#6.1)**.

---

## TeleopServer and Browser Dashboard

The `TeleopServer` hosts a FastAPI web application that serves the teleoperation dashboard. 

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Observation Stream** | `/ws/obs` | WebSocket that streams JPEG-encoded frames from the `ObsStore` [src/verl_vla/teleop/obs_server/server.py:169-185](). |
| **Input Stream** | `/ws/input` | WebSocket that receives JSON events from the browser and updates `DeviceBase` states [src/verl_vla/teleop/obs_server/server.py:227-241](). |
| **Console** | `/ws/console` | Bidirectional text stream for logging and interactive prompts managed by `WebConsoleSession` [src/verl_vla/teleop/obs_server/server.py:45-53](). |
| **Frontend** | `index.html` | A responsive dashboard featuring a multi-camera grid, state viewer, and XR entry button [src/verl_vla/teleop/obs_server/html/index.html:16-69](). |

### Input to Action Mapping

The system maps browser events to environment-specific actions through a registry of strategies.

```mermaid
graph LR
    subgraph "Browser Space"
        JS_EV["JS KeyboardEvent/XRFrame"]
    end

    subgraph "Code Entity Space"
        SRV["TeleopObsServer (FastAPI)"]
        DEV["KeyboardDevice / XRControllerDevice"]
        REG["InterventionStrategyRegistry"]
        STRAT["LiberoKeyboardStrategy / ArenaXRControllerStrategy"]
    end

    JS_EV -- "JSON via WebSocket" --> SRV
    SRV -- "update_state()" --> DEV
    DEV -- "passed to" --> STRAT
    REG -- "get_strategy()" --> STRAT
    STRAT -- "apply_action()" --> ACT["Final Environment Action"]
```

**Sources:**
- Strategy Registry: [src/verl_vla/teleop/strategies/registry.py:27-41]()
- Input handling loop: [src/verl_vla/teleop/obs_server/server.py:227-241]()
- Action override logic: [src/verl_vla/teleop/teleop_controller.py:117-124]()

---

## Input Devices and Intervention

The system supports multiple embodiment-specific teleoperation strategies. Each strategy defines how raw device inputs (e.g., thumbstick axes, key presses) translate into robot actions (e.g., end-effector deltas, joint velocities).

### Supported Devices
- **Keyboard**: Standard WASD/Arrow key mapping for spatial control [src/verl_vla/teleop/devices/keyboard.py]().
- **Gamepad**: Standard controller support via the browser Gamepad API [src/verl_vla/teleop/devices/gamepad.py]().
- **XR Controller**: 6-DOF tracking using WebXR (e.g., Meta Quest) for intuitive 3D manipulation [src/verl_vla/teleop/devices/xr_controller.py]().
- **LeRobot**: Support for specialized hardware like the SO-101 leader arm via browser-side `TeleopLerobotDevice` [src/verl_vla/teleop/obs_server/html/index.html:95-98]().

### Intervention Strategies
Strategies are registered in `InterventionStrategyRegistry` based on the `env_type` and `device_type` [src/verl_vla/teleop/strategies/registry.py:44-51](). For example:
- `LiberoKeyboardStrategy`: Maps keys to 7D actions for LIBERO tasks.
- `ArenaXRControllerStrategy`: Uses relative controller motion and IK to control humanoid robots in Isaac Lab Arena, returning a 50D joint action [src/verl_vla/teleop/strategies/xr_controller_arena.py:31-38]().

For a full list of mappings and instructions on adding new devices, see **[Input Devices and Intervention Strategies](#6.2)**.

---

## Configuration

Teleoperation is configured via the `TeleopConfig` dataclass, which includes settings for the server, device sensitivities, and SSL requirements for XR [src/verl_vla/teleop/config.py:93-101]().

**Key Configuration Parameters:**
- `enable`: Global toggle for teleop infrastructure [src/verl_vla/teleop/config.py:94]().
- `server.base_port`: The starting port for the web server; actual port is calculated in `TeleopServer.port()` based on rank, stage, and env_id [src/verl_vla/teleop/obs_server/teleop_server.py:195-198]().
- `server.ssl_certfile`: Required for WebXR (HTTPS) [src/verl_vla/teleop/config.py:110-111]().
- `devices`: A tuple of enabled device types (e.g., `("keyboard", "xr_controller")`) [src/verl_vla/teleop/config.py:96]().

**Sources:**
- Teleop Configuration: [src/verl_vla/teleop/config.py:1-112]()
- Teleop Controller Setup: [src/verl_vla/teleop/teleop_controller.py:34-67]()

---

# Page: TeleopController and Observation Server

# TeleopController and Observation Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/teleop/__init__.py](src/verl_vla/teleop/__init__.py)
- [src/verl_vla/teleop/config.py](src/verl_vla/teleop/config.py)
- [src/verl_vla/teleop/devices/__init__.py](src/verl_vla/teleop/devices/__init__.py)
- [src/verl_vla/teleop/obs_server/__init__.py](src/verl_vla/teleop/obs_server/__init__.py)
- [src/verl_vla/teleop/obs_server/html/index.html](src/verl_vla/teleop/obs_server/html/index.html)
- [src/verl_vla/teleop/obs_server/html/xr_renderer.js](src/verl_vla/teleop/obs_server/html/xr_renderer.js)
- [src/verl_vla/teleop/obs_server/server.py](src/verl_vla/teleop/obs_server/server.py)
- [src/verl_vla/teleop/obs_server/teleop_server.py](src/verl_vla/teleop/obs_server/teleop_server.py)
- [src/verl_vla/teleop/strategies/__init__.py](src/verl_vla/teleop/strategies/__init__.py)
- [src/verl_vla/teleop/strategies/registry.py](src/verl_vla/teleop/strategies/registry.py)
- [src/verl_vla/teleop/strategies/xr_controller_arena.py](src/verl_vla/teleop/strategies/xr_controller_arena.py)
- [src/verl_vla/teleop/teleop_controller.py](src/verl_vla/teleop/teleop_controller.py)

</details>



The teleop and observation system provides a real-time bridge between the robot environment (simulated or physical) and a browser-based human interface. It enables low-latency visual feedback, multi-device input handling (keyboard, gamepad, XR, and LeRobot hardware), and structured intervention strategies for both demonstration recording and DAgger-style policy correction.

## System Architecture

The teleoperation infrastructure is built around a distributed producer-consumer model. The `TeleopController` resides within the environment process, while the `TeleopServer` manages a dedicated FastAPI web server and WebSocket streams for each environment instance.

### Data Flow Overview

The following diagram illustrates the interaction between the environment worker, the teleoperation controller, and the browser frontend.

**Teleop System Data Flow**
```mermaid
graph TD
    subgraph "Environment Process (EnvWorker)"
        [BaseEnv] -- "images, state" --> TC["TeleopController"]
        TC -- "publish_obs()" --> TS["TeleopServer"]
        TS -- "ObsStore.update()" --> STORE["ObsStore"]
        TC -- "apply_action()" --> STRAT["InterventionStrategy"]
        STRAT -- "get_action() / snapshot()" --> DEV["DeviceBase"]
    end

    subgraph "Observation Server (FastAPI)"
        STORE -- "binary frames" --> WS_OBS["/ws/obs (WebSocket)"]
        WS_INPUT["/ws/input (WebSocket)"] -- "JSON events" --> DEV
        WS_CONSOLE["/ws/console (WebSocket)"] <--> WCS["WebConsoleSession"]
    end

    subgraph "Browser Frontend (index.html)"
        DASH["Dashboard UI"] <--> WS_OBS
        DASH <--> WS_INPUT
        DASH <--> WS_CONSOLE
        XR["XR Renderer"] -- "poses" --> WS_INPUT
    end

    [BaseEnv] -- "is_intervening?" --> TC
    TC -- "overridden action" --> [BaseEnv]
```
**Sources:** [src/verl_vla/teleop/teleop_controller.py:33-67](), [src/verl_vla/teleop/obs_server/teleop_server.py:149-172](), [src/verl_vla/teleop/obs_server/server.py:112-120]()

---

## TeleopController

The `TeleopController` is the primary interface used by environment workers to integrate human input into the simulation loop. It manages the lifecycle of input devices and intervention strategies.

### Key Responsibilities
- **Device Management**: Initializes input devices (Keyboard, Gamepad, XR, LeRobot) based on `TeleopConfig` [src/verl_vla/teleop/teleop_controller.py:56-59]().
- **Observation Dispatch**: Receives observation dictionaries from the environment and passes them to the `TeleopServer` for JPEG encoding and streaming [src/verl_vla/teleop/teleop_controller.py:93-109]().
- **Action Intervention**: In `apply_action`, it checks if any device is currently "intervening" (e.g., a trigger is held) via `is_intervening()` [src/verl_vla/teleop/teleop_controller.py:111-115]() and allows the `InterventionStrategy` to override the autonomous policy's action [src/verl_vla/teleop/teleop_controller.py:117-124]().
- **Recording Control**: Monitors specialized device signals via `_pop_record_control()` for starting, stopping, or restarting recording episodes [src/verl_vla/teleop/teleop_controller.py:149-158]().

**Sources:** [src/verl_vla/teleop/teleop_controller.py:33-183]()

---

## TeleopServer and ObsStore

The `TeleopServer` encapsulates a FastAPI application (`TeleopObsServer`) that runs in a background thread to avoid blocking the environment's simulation steps.

### ObsStore and JPEG Encoding
The `ObsStore` maintains the latest observation state and manages WebSocket subscribers [src/verl_vla/teleop/obs_server/teleop_server.py:90-97](). When `update()` is called:
1. Images are converted from RGB to BGR and encoded as JPEG using `cv2.imencode` to reduce bandwidth [src/verl_vla/teleop/obs_server/teleop_server.py:52-67]().
2. The encoded images and metadata (step, timestamp, task description, state) are packed into a binary frame using a custom header format consisting of a 4-byte length prefix followed by JSON metadata and raw JPEG bytes [src/verl_vla/teleop/obs_server/teleop_server.py:70-76](), [src/verl_vla/teleop/obs_server/teleop_server.py:108-119]().
3. The frame is placed into a `queue.Queue` for each active WebSocket subscriber [src/verl_vla/teleop/obs_server/teleop_server.py:120-124]().

### Network Configuration
Servers are assigned ports dynamically based on a base port and the worker's rank/stage/env ID to prevent collisions in distributed settings:
`port = base_port + (rank * rank_stride) + (stage_id * stage_stride) + env_id` [src/verl_vla/teleop/obs_server/teleop_server.py:195-198]().

**Sources:** [src/verl_vla/teleop/obs_server/teleop_server.py:90-138](), [src/verl_vla/teleop/obs_server/teleop_server.py:149-223]()

---

## FastAPI WebSocket Endpoints

The server exposes three primary WebSocket endpoints to handle the high-frequency bidirectional data required for teleoperation.

| Endpoint | Protocol | Data Direction | Description |
| :--- | :--- | :--- | :--- |
| `/ws/obs` | Binary | Server -> Client | Streams packed JPEG observation frames and metadata [src/verl_vla/teleop/obs_server/server.py:169-185](). |
| `/ws/input` | JSON | Client -> Server | Receives device state snapshots and event streams from the browser [src/verl_vla/teleop/obs_server/server.py:218-243](). |
| `/ws/console` | JSON | Bidirectional | Streams logs to the browser and receives text input via `WebConsoleSession` [src/verl_vla/teleop/obs_server/server.py:196-216](). |

### Clock Calibration
To accurately measure end-to-end latency, the system performs clock calibration via `/ws/ping`. The browser sends a JSON payload, the server echoes it, and the browser calculates the round-trip time (RTT) [src/verl_vla/teleop/obs_server/server.py:186-195]().

**Sources:** [src/verl_vla/teleop/obs_server/server.py:169-243]()

---

## Browser Frontend

The frontend is a single-page application (`index.html`) that provides a dashboard for monitoring and controlling the robot.

### Components
- **Image Grid**: Dynamically renders multiple camera views streamed via `/ws/obs` [src/verl_vla/teleop/obs_server/html/index.html:63]().
- **XR Renderer**: Utilizes the WebXR Device API to capture 6-DOF poses from VR/AR headsets. Poses are processed in `xr_renderer.js` and rendered into the headset display [src/verl_vla/teleop/obs_server/html/xr_renderer.js:55-79]().
- **Input Routers**: JavaScript classes like `TeleopKeyboardDevice` [src/verl_vla/teleop/obs_server/html/index.html:93](), `TeleopGamepadDevice` [src/verl_vla/teleop/obs_server/html/index.html:94](), and `TeleopLerobotDevice` [src/verl_vla/teleop/obs_server/html/index.html:95]() capture local hardware events and synchronize them with the backend.
- **Web Console**: A terminal-like interface for viewing backend logs and providing manual rewards or episode control signals [src/verl_vla/teleop/obs_server/html/index.html:53-56]().

### Code-to-System Mapping
The following diagram maps internal Python classes and FastAPI routes to their corresponding frontend handlers.

**Frontend-Backend Mapping**
```mermaid
graph LR
    subgraph "Python Backend"
        TC["TeleopController"]
        TS["TeleopServer"]
        WCS["WebConsoleSession"]
        KBD_PY["KeyboardDevice"]
        XR_PY["XRControllerDevice"]
    end

    subgraph "FastAPI Routes"
        R_OBS["/ws/obs"]
        R_IN["/ws/input"]
        R_CON["/ws/console"]
    end

    subgraph "JavaScript Frontend"
        UI["index.html UI"]
        KBD_JS["TeleopKeyboardDevice"]
        XR_JS["TeleopXRRenderer"]
        CON_JS["consoleSocket"]
    end

    TS --> R_OBS --> UI
    KBD_JS --> R_IN --> KBD_PY
    XR_JS --> R_IN --> XR_PY
    WCS <--> R_CON <--> CON_JS
```
**Sources:** [src/verl_vla/teleop/obs_server/server.py:112-243](), [src/verl_vla/teleop/obs_server/html/index.html:76-115]()

---

## Configuration

Teleoperation is configured via `TeleopConfig`, allowing specific devices and server settings to be toggled per workflow.

### TeleopConfig and Sub-configs
The configuration defines which devices are active and the stride for network ports in multi-GPU/multi-node setups.

| Config Class | Key Parameters |
| :--- | :--- |
| `TeleopServerConfig` | `host`, `base_port`, `rank_stride`, `jpeg_quality`, `ssl_certfile` [src/verl_vla/teleop/config.py:19-29]() |
| `KeyboardTeleopConfig` | `pos_sensitivity`, `rot_sensitivity` [src/verl_vla/teleop/config.py:36-39]() |
| `XRControllerTeleopConfig`| `hand`, `intervention_button`, `gripper_button` [src/verl_vla/teleop/config.py:42-49]() |
| `LerobotTeleopConfig` | `teleop_type`, `port_name`, `baud_rate`, `urdf_path` [src/verl_vla/teleop/config.py:71-90]() |

**Sources:** [src/verl_vla/teleop/config.py:18-112](), [src/verl_vla/teleop/teleop_controller.py:45-67]()

---

# Page: Input Devices and Intervention Strategies

# Input Devices and Intervention Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/entrypoints/__init__.py](src/verl_vla/entrypoints/__init__.py)
- [src/verl_vla/teleop/__init__.py](src/verl_vla/teleop/__init__.py)
- [src/verl_vla/teleop/config.py](src/verl_vla/teleop/config.py)
- [src/verl_vla/teleop/devices/__init__.py](src/verl_vla/teleop/devices/__init__.py)
- [src/verl_vla/teleop/devices/device_base.py](src/verl_vla/teleop/devices/device_base.py)
- [src/verl_vla/teleop/devices/gamepad.py](src/verl_vla/teleop/devices/gamepad.py)
- [src/verl_vla/teleop/devices/keyboard.py](src/verl_vla/teleop/devices/keyboard.py)
- [src/verl_vla/teleop/devices/lerobot.py](src/verl_vla/teleop/devices/lerobot.py)
- [src/verl_vla/teleop/devices/xr_controller.py](src/verl_vla/teleop/devices/xr_controller.py)
- [src/verl_vla/teleop/obs_server/html/gamepad_device.js](src/verl_vla/teleop/obs_server/html/gamepad_device.js)
- [src/verl_vla/teleop/obs_server/html/index.html](src/verl_vla/teleop/obs_server/html/index.html)
- [src/verl_vla/teleop/obs_server/html/keyboard_device.js](src/verl_vla/teleop/obs_server/html/keyboard_device.js)
- [src/verl_vla/teleop/obs_server/html/lerobot_device.js](src/verl_vla/teleop/obs_server/html/lerobot_device.js)
- [src/verl_vla/teleop/obs_server/html/teleop.css](src/verl_vla/teleop/obs_server/html/teleop.css)
- [src/verl_vla/teleop/obs_server/html/xr_renderer.js](src/verl_vla/teleop/obs_server/html/xr_renderer.js)
- [src/verl_vla/teleop/obs_server/server.py](src/verl_vla/teleop/obs_server/server.py)
- [src/verl_vla/teleop/obs_server/teleop_server.py](src/verl_vla/teleop/obs_server/teleop_server.py)
- [src/verl_vla/teleop/strategies/__init__.py](src/verl_vla/teleop/strategies/__init__.py)
- [src/verl_vla/teleop/strategies/base.py](src/verl_vla/teleop/strategies/base.py)
- [src/verl_vla/teleop/strategies/gamepad_libero.py](src/verl_vla/teleop/strategies/gamepad_libero.py)
- [src/verl_vla/teleop/strategies/keyboard_libero.py](src/verl_vla/teleop/strategies/keyboard_libero.py)
- [src/verl_vla/teleop/strategies/lerobot_libero.py](src/verl_vla/teleop/strategies/lerobot_libero.py)
- [src/verl_vla/teleop/strategies/registry.py](src/verl_vla/teleop/strategies/registry.py)
- [src/verl_vla/teleop/strategies/xr_controller_arena.py](src/verl_vla/teleop/strategies/xr_controller_arena.py)
- [src/verl_vla/teleop/strategies/xr_controller_libero.py](src/verl_vla/teleop/strategies/xr_controller_libero.py)
- [src/verl_vla/teleop/teleop_controller.py](src/verl_vla/teleop/teleop_controller.py)

</details>



This section details the teleoperation input infrastructure of `verl-vla`. The system supports a diverse range of hardware devices, from standard keyboards to XR controllers, enabling both pure teleoperation and human-in-the-loop intervention (DAgger). The architecture separates physical device handling (browser-side and Python-side) from environment-specific control logic (Intervention Strategies).

## Input Device Architecture

The system utilizes a client-server model where the browser frontend captures hardware events via standard Web APIs (Keyboard, Gamepad, WebXR) and streams them to the `TeleopController` via WebSockets [src/verl_vla/teleop/obs_server/html/index.html:82-83](). On the Python side, each device type is represented by a class inheriting from `DeviceBase` [src/verl_vla/teleop/devices/device_base.py:22]().

### Supported Devices

| Device | Code Entity | Capabilities |
| :--- | :--- | :--- |
| **Keyboard** | `KeyboardDevice` [src/verl_vla/teleop/devices/keyboard.py:22]() | Discrete 6-DOF control, gripper toggles, recording controls. |
| **Gamepad** | `GamepadDevice` [src/verl_vla/teleop/devices/gamepad.py:28]() | Analog stick 6-DOF, trigger-based gripper, recording controls. |
| **XR Controller** | `XRControllerDevice` [src/verl_vla/teleop/devices/xr_controller.py:29]() | Full 6-DOF spatial tracking (Quest/Pico), analog gripper. |
| **LeRobot Device** | `LeRobotDevice` [src/verl_vla/teleop/devices/lerobot.py:29]() | Specialized support for LeRobot-compatible leader-follower hardware (e.g., SO-101). |

### Data Flow: Browser to Strategy
The following diagram illustrates how a physical input (e.g., an XR controller move) is transformed into a robot action.

**Teleoperation Input Pipeline**
```mermaid
graph TD
    subgraph "Browser (JavaScript)"
        A["WebXR / Gamepad API"] --> B["xr_renderer.js / gamepad_device.js"]
        B --> C["WebSocket /ws/input"]
    end

    subgraph "Teleop Server (Python)"
        C --> D["TeleopObsServer.handle_input_message"]
        D --> E["XRControllerDevice.handle_event"]
    end

    subgraph "Intervention Logic"
        E --> F["TeleopController.apply_action"]
        F --> G["LiberoXRControllerStrategy / ArenaXRControllerStrategy"]
        G --> H["BaseEnv.env_step"]
    end
```
**Sources:** [src/verl_vla/teleop/teleop_controller.py:117-124](), [src/verl_vla/teleop/obs_server/server.py:236-242](), [src/verl_vla/teleop/devices/xr_controller.py:49-57](), [src/verl_vla/teleop/devices/gamepad.py:52-86](), [src/verl_vla/teleop/strategies/xr_controller_libero.py:116-118]()

## Intervention Strategies

Intervention strategies bridge the gap between generic device inputs and specific environment requirements. All strategies are registered in a central `InterventionStrategyRegistry` [src/verl_vla/teleop/strategies/registry.py:27]() and inherit from `InterventionStrategyBase` [src/verl_vla/teleop/strategies/base.py:22]().

### Core Abstractions
*   `is_intervening(device)`: Determines if the human is currently providing input (e.g., holding a trigger or pressing a key) [src/verl_vla/teleop/strategies/base.py:44]().
*   `get_action(device)`: Converts the raw device state (coordinates, button booleans) into the environment's action space [src/verl_vla/teleop/strategies/base.py:45]().
*   `apply_action(action, device)`: If intervening, returns the human's action; otherwise, returns the policy's action [src/verl_vla/teleop/teleop_controller.py:121-122]().

### Environment-Specific Strategies

#### LIBERO (Simulator)
Strategies for LIBERO focus on mapping 6-DOF inputs to the `[dx, dy, dz, dr, dp, dy, gripper]` format.
*   **XR Strategy**: Uses relative motion. When the `intervention_button` (e.g., right grip) is pressed, the system captures a reference pose and calculates deltas from that point [src/verl_vla/teleop/strategies/xr_controller_libero.py:62-64]().
*   **Keyboard Strategy**: Maps keys like `WASD` to translation and `QE/ZX` to rotation [src/verl_vla/teleop/strategies/keyboard_libero.py:151-163]().

#### Arena (XR/IK)
The `ArenaXRControllerStrategy` is designed for humanoid robots (like G1) in the Isaac Lab Arena environment [src/verl_vla/teleop/strategies/xr_controller_arena.py:31]().
*   **IK Integration**: It uses relative controller motion to update left/right wrist targets and runs an internal `_ArenaG1EEToJointAdapter` to produce 50D joint actions [src/verl_vla/teleop/strategies/xr_controller_arena.py:34-38]().
*   **Locomotion**: Left/Right thumbsticks are mapped to base movement (forward/backward, strafe, yaw) and base height adjustment [src/verl_vla/teleop/strategies/xr_controller_arena.py:66-69]().

#### Piper (Real Robot)
The Piper strategies are designed for the AgileX Piper arm via ROS 2.
*   **Keyboard Mapping**: Specifically maps keys to switch between active arms in dual-arm setups [src/verl_vla/teleop/strategies/keyboard_piper.py:106-110]().
*   **Pico XR**: Supports specialized Pico XR controller mappings for real-world teleoperation [src/verl_vla/teleop/strategies/pico_xr_piper.py:22]().

## Strategy Registry and Data Handling

The system automatically selects the correct strategy based on the `env_type` and `device_type` attributes defined in the strategy classes.

**Strategy to Code Mapping**
```mermaid
classDiagram
    class InterventionStrategyBase {
        <<abstract>>
        +is_intervening(device)
        +get_action(device)
        +apply_action(action, device)
    }
    class LiberoXRControllerStrategy {
        +env_type: "libero"
        +device_type: "xr_controller"
        -_consume_command_from_frame()
    }
    class ArenaXRControllerStrategy {
        +env_type: "arena"
        +device_type: "xr_controller"
        -_apply_active_action()
    }
    class LiberoKeyboardStrategy {
        +env_type: "libero"
        +device_type: "keyboard"
        -_command_from_device()
    }
    InterventionStrategyBase <|-- LiberoXRControllerStrategy
    InterventionStrategyBase <|-- ArenaXRControllerStrategy
    InterventionStrategyBase <|-- LiberoKeyboardStrategy
```
**Sources:** [src/verl_vla/teleop/strategies/xr_controller_libero.py:26-28](), [src/verl_vla/teleop/strategies/xr_controller_arena.py:40-41](), [src/verl_vla/teleop/strategies/keyboard_libero.py:27-28](), [src/verl_vla/teleop/strategies/registry.py:31-33]()

### Recording Control
Input devices also handle metadata for the recording system. For example, `XRControllerDevice` maps specific hardware buttons to recording lifecycle events via `pop_record_control()` [src/verl_vla/teleop/teleop_controller.py:154]().
*   **A/X or Enter**: Stop recording episode [src/verl_vla/teleop/devices/xr_controller.py:74]().
*   **B/Y or Backspace**: Restart recording (discard current buffer) [src/verl_vla/teleop/devices/xr_controller.py:75]().
*   **R**: Manually trigger a reward signal [src/verl_vla/teleop/devices/xr_controller.py:76]().

### Browser-Side Counterparts
The browser dashboard [src/verl_vla/teleop/obs_server/html/index.html]() includes dedicated JavaScript classes for each device to handle the frontend event loop:
*   `TeleopKeyboardDevice` [src/verl_vla/teleop/obs_server/html/keyboard_device.js]()
*   `TeleopGamepadDevice` [src/verl_vla/teleop/obs_server/html/gamepad_device.js]()
*   `TeleopLerobotDevice` [src/verl_vla/teleop/obs_server/html/lerobot_device.js]()
*   `TeleopXRRenderer` [src/verl_vla/teleop/obs_server/html/xr_renderer.js]()

**Sources:**
*   `src/verl_vla/teleop/teleop_controller.py:33-158`
*   `src/verl_vla/teleop/devices/xr_controller.py:29-78`
*   `src/verl_vla/teleop/devices/gamepad.py:28-111`
*   `src/verl_vla/teleop/strategies/xr_controller_libero.py:26-141`
*   `src/verl_vla/teleop/strategies/xr_controller_arena.py:31-154`
*   `src/verl_vla/teleop/strategies/registry.py:27-56`
*   `src/verl_vla/teleop/config.py:35-101`

---

# Page: Data Collection Workflows

# Data Collection Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data-collection/index.md](docs/data-collection/index.md)
- [docs/data-collection/libero/index.md](docs/data-collection/libero/index.md)
- [docs/data-collection/libero/installation.md](docs/data-collection/libero/installation.md)
- [docs/framework-overview/environment-integration.md](docs/framework-overview/environment-integration.md)
- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)

</details>



Practical guide to collecting robot demonstrations using the `verl-vla` framework. This page provides a high-level overview of the workflows for teleoperation, recording, replay validation, and DAgger (human intervention during autonomous rollouts). It covers the general architecture for data collection across supported environments like LIBERO, Isaac Lab Arena, and physical Piper robot arms.

## Overview of Data Collection

The `verl-vla` framework treats simulators and physical robots as interchangeable backends through the `BaseEnv` contract [src/verl_vla/envs/base.py:1-25](). This abstraction allows the same data collection workflows—teleoperation, recording, and DAgger—to function identically whether the robot is a MuJoCo simulation or a real ROS 2-controlled arm [docs/framework-overview/environment-integration.md:3-10]().

### Data Collection Modes

| Workflow | CLI Command | Purpose |
| :--- | :--- | :--- |
| **Teleoperation** | `vvla-teleop` | Interactive control of the robot via browser dashboard to test setup/latency. |
| **Recording** | `vvla-record` | Capturing human demonstrations into LeRobot-format datasets for SFT training. |
| **Replay** | `vvla-replay` | Validating recorded datasets by replaying actions back into the environment. |
| **DAgger** | `vvla-dagger` | Policy-in-the-loop collection where a human intervenes during autonomous execution. |

### System Data Flow: Teleop to Dataset
The following diagram illustrates how user input from the browser dashboard flows through the system to generate training-ready datasets.

**Teleoperation and Recording Architecture**
```mermaid
graph LR
    subgraph "Browser (Natural Language Space)"
        "Dashboard[index.html]" -- "Websocket Actions" --> "TeleopServer"
        "TeleopServer" -- "JPEG Frames" --> "Dashboard[index.html]"
    end

    subgraph "Code Entity Space (Ray Workers)"
        "TeleopServer[verl_vla.teleop.server.TeleopServer]" -- "Input Buffer" --> "TeleopController"
        "TeleopController[verl_vla.teleop.controller.TeleopController]" -- "apply_action()" --> "BaseEnv"
        "BaseEnv[verl_vla.envs.base.BaseEnv]" -- "record_once()" --> "MultiRecorder"
        "MultiRecorder[verl_vla.recorder.MultiRecorder]" -- "save_episode()" --> "LeRobotDataset[lerobot.common.datasets.LeRobotDataset]"
    end
    
    "BaseEnv" -- "env_step()" --> "Simulator/Robot"
```
**Sources:** [docs/framework-overview/environment-integration.md:12-32](), [src/verl_vla/envs/base.py:1-25](), [src/verl_vla/train_cluster/cluster.py:82-100]()

## Core Workflows

### 1. Teleoperation and Recording
The recording workflow (`vvla-record`) initializes an environment-only `TrainCluster` [src/verl_vla/train_cluster/cluster.py:106-107]() and starts a `TeleopServer`. By default, it captures observations and accepts human inputs to generate expert demonstrations.

*   **Supported Devices:** Keyboard, Gamepad, XR Controller (WebXR), and LeRobot leader-arms [docs/data-collection/libero/index.md:12-16]().
*   **Output:** Demonstrations are saved as LeRobot datasets using `LeRobotDatasetRecorder` [docs/framework-overview/environment-integration.md:170-180]().

### 2. Replay Validation
The `vvla-replay` command is used to verify the integrity of recorded data. It loads an existing LeRobot dataset and feeds the recorded actions back into the environment [src/verl_vla/train_cluster/cluster.py:94](). This ensures that the recorded actions actually lead to the expected states and successes in the simulator or real world.

**Replay Logic**
```mermaid
graph TD
    "CLI[vvla-replay]" --> "load_lerobot_episode()"
    "load_lerobot_episode()[verl_vla.workflows.replay.load_lerobot_episode]" -- "Read Parquet" --> "ReplayEpisode"
    "ReplayEpisode" --> "cluster.replay(payload)"
    "cluster.replay(payload)[verl_vla.train_cluster.TrainCluster.replay]" --> "EnvWorker"
    "EnvWorker[verl_vla.workers.env.env_worker.EnvWorker]" -- "Step Env with Recorded Actions" --> "TeleopDashboard"
```
**Sources:** [src/verl_vla/train_cluster/cluster.py:82-100](), [src/verl_vla/workers/env/env_worker.py:1-20]()

### 3. DAgger (Dataset Aggregation)
DAgger workflows (`vvla-dagger`) load a pre-trained VLA model and run it autonomously using `run_dagger` [src/verl_vla/workflows/dagger.py:36-40](). A human operator monitors the rollout via the teleop dashboard. When the human provides input, the `TeleopController` flags an intervention, and the human's actions override the model's actions [src/verl_vla/envs/base.py:29-32](). These intervened transitions are recorded to create a corrective dataset using `collect_lerobot_rollout_dataset` [src/verl_vla/workflows/common/collection.py:30-38]().

## Supported Environments

### LIBERO Simulator
LIBERO is the primary simulation environment for manipulation tasks. It supports all input devices and provides a streamlined installation for MuJoCo assets [docs/data-collection/libero/installation.md:70-81]().
*   **Key Features:** Task-suite support (spatial, object, goal), EGL/OSMesa rendering options [docs/data-collection/libero/installation.md:109-129]().
*   **For details, see [LIBERO Data Collection](#7.1)**.

### Isaac Lab Arena and Piper Robot
This workflow covers high-fidelity humanoid simulation (Isaac Lab) and real-world robot arms (Piper).
*   **Isaac Lab Arena:** Humanoid (G1/GR1) control using XR controllers for full-body motion capture [docs/data-collection/index.md:16]().
*   **Piper:** Real-world AgileX Piper arm control via ROS 2, including initial pose capture and hardware recording [docs/data-collection/index.md:17]().
*   **For details, see [Isaac Lab Arena and Piper Data Collection](#7.2)**.

## Usage Example: LIBERO XR Recording
To start recording 10 episodes on LIBERO using an XR controller:
```bash
vvla-record \
  num_episodes=10 \
  cluster.env.env_worker.simulator.libero.task_suite_name=libero_spatial \
  cluster.env.env_worker.teleop.devices='[xr_controller]' \
  cluster.env.env_worker.recorder.lerobot.repo_id=local/my_dataset
```
**Sources:** [docs/data-collection/libero/index.md:12-16](), [src/verl_vla/workflows/dagger.py:41-54]()

---
**Sources:**
- [src/verl_vla/train_cluster/cluster.py:82-100]()
- [src/verl_vla/workflows/dagger.py:36-89]()
- [src/verl_vla/workflows/common/collection.py:30-89]()
- [docs/data-collection/index.md:1-26]()
- [docs/data-collection/libero/index.md:1-35]()
- [docs/data-collection/libero/installation.md:1-137]()
- [docs/framework-overview/environment-integration.md:1-189]()

---

# Page: LIBERO Data Collection

# LIBERO Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/images/teleop-dashboard.png](docs/_static/images/teleop-dashboard.png)
- [docs/data-collection/index.md](docs/data-collection/index.md)
- [docs/data-collection/libero/index.md](docs/data-collection/libero/index.md)
- [docs/data-collection/libero/installation.md](docs/data-collection/libero/installation.md)
- [docs/framework-overview/environment-integration.md](docs/framework-overview/environment-integration.md)
- [examples/data_collection/libero/gamepad/run_dagger.sh](examples/data_collection/libero/gamepad/run_dagger.sh)
- [examples/data_collection/libero/gamepad/run_record.sh](examples/data_collection/libero/gamepad/run_record.sh)
- [examples/data_collection/libero/gamepad/run_teleop.sh](examples/data_collection/libero/gamepad/run_teleop.sh)
- [examples/data_collection/libero/keyboard/run_dagger.sh](examples/data_collection/libero/keyboard/run_dagger.sh)
- [examples/data_collection/libero/keyboard/run_record.sh](examples/data_collection/libero/keyboard/run_record.sh)
- [examples/data_collection/libero/keyboard/run_teleop.sh](examples/data_collection/libero/keyboard/run_teleop.sh)
- [examples/data_collection/libero/xr_controller/run_dagger.sh](examples/data_collection/libero/xr_controller/run_dagger.sh)
- [examples/data_collection/libero/xr_controller/run_record.sh](examples/data_collection/libero/xr_controller/run_record.sh)
- [examples/data_collection/libero/xr_controller/run_teleop.sh](examples/data_collection/libero/xr_controller/run_teleop.sh)
- [scripts/install_libero_assets.py](scripts/install_libero_assets.py)
- [src/verl_vla/workflows/config/dagger.yaml](src/verl_vla/workflows/config/dagger.yaml)
- [src/verl_vla/workflows/config/env/teleop/teleop.yaml](src/verl_vla/workflows/config/env/teleop/teleop.yaml)
- [src/verl_vla/workflows/config/record.yaml](src/verl_vla/workflows/config/record.yaml)
- [src/verl_vla/workflows/config/teleop.yaml](src/verl_vla/workflows/config/teleop.yaml)
- [src/verl_vla/workflows/replay.py](src/verl_vla/workflows/replay.py)

</details>



This page provides a comprehensive technical guide for collecting robot manipulation demonstrations within the LIBERO simulator. The `verl-vla` framework supports teleoperation, demonstration recording, and human intervention (DAgger) using browser-based inputs including Keyboard, Gamepad, and XR Controllers.

## Overview and Installation

The LIBERO data collection pipeline integrates the MuJoCo-based simulator with a browser-based teleoperation dashboard. The system captures observations and actions into the LeRobot dataset format, which is directly compatible with the framework's SFT (Supervised Fine-Tuning) and RL (Reinforcement Learning) trainers.

### Prerequisites
- **Ubuntu 22.04** with Python 3.10+.
- **NVIDIA GPU** (recommended for responsive EGL rendering).
- **OSMesa** (optional for CPU-based headless rendering).

### Installation Steps
The installation process ensures that all simulator assets and recording dependencies are correctly pinned to verified versions.

```bash
# Install system dependencies
sudo apt-get update && sudo apt-get install -y build-essential cmake ffmpeg git libgl1 libglib2.0-0 libosmesa6 python3-dev python3-venv

# Set up virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install LeRobot and verl-vla with LIBERO support
python -m pip install --requirement requirements-lerobot.txt
python -m pip install --no-deps lerobot==0.4.4
python -m pip install --editable ".[libero]"

# Download simulator assets and verify
python scripts/install_libero_assets.py
python scripts/install_checks/check_libero.py
```

**Sources:** [docs/data-collection/libero/installation.md:1-93](), [scripts/install_libero_assets.py:1-78]()

---

## Data Collection Architecture

The data collection flow bridges the "Natural Language Space" (instructions like "pick up the object") to the "Code Entity Space" through a layered architecture involving `BaseEnv`, `TeleopController`, and `MultiRecorder`.

### System Entity Mapping
The following diagram illustrates how high-level data collection concepts map to specific classes and functions within the codebase.

**Data Flow: From Input to Dataset**
```mermaid
graph TD
    subgraph "Browser / Frontend"
        A["Keyboard/Gamepad/XR Input"] -- "WebSocket (/ws/input)" --> B["TeleopServer"]
    end

    subgraph "Environment Worker (Ray)"
        B -- "poll_input()" --> C["TeleopController"]
        C -- "apply_action()" --> D["LiberoEnv (BaseEnv)"]
        D -- "env_step()" --> E["MuJoCo/LIBERO Backend"]
        E -- "Observation" --> D["BaseEnv"]
        D -- "record_once()" --> F["MultiRecorder"]
    end

    subgraph "Storage"
        F -- "save_episode()" --> G["LeRobotDatasetRecorder"]
        G -- "write" --> H[".parquet / .mp4 files"]
    end
```
**Sources:** [docs/framework-overview/environment-integration.md:12-36](), [docs/framework-overview/environment-integration.md:169-185](), [src/verl_vla/workflows/config/env/teleop/teleop.yaml:43-64]()

---

## Teleoperation and Recording

Teleoperation allows a human to control the LIBERO robot (Franka Panda) through a browser dashboard hosted at `http://localhost:18000`.

### Configuration and Devices
The teleoperation system is configured via Hydra, specifying host, port, and enabled devices.

| Device | Best For | Selection Key | Requirement |
| :--- | :--- | :--- | :--- |
| **Keyboard** | Accessibility | `keyboard` | Standard keyboard |
| **Gamepad** | Fluidity | `gamepad` | WebHID compatible controller |
| **XR Controller** | Precision | `xr_controller` | VR Headset/Controllers (HTTPS required) |

**Sources:** [src/verl_vla/workflows/config/env/teleop/teleop.yaml:18-30](), [src/verl_vla/workflows/config/env/teleop/teleop.yaml:48-75](), [docs/data-collection/libero/index.md:10-25]()

### Recording Demonstrations
To record demonstrations, use the `vvla-record` CLI. This command initializes a `LiberoEnv` and attaches a `LeRobotDatasetRecorder` to save transitions.

```bash
vvla-record \
  num_episodes=10 \
  cluster.env.env_worker.simulator.libero.task_suite_name=libero_spatial \
  cluster.env.env_worker.simulator.libero.task_ids='[0]' \
  cluster.env.env_worker.teleop.devices='[keyboard]' \
  cluster.env.env_worker.recorder.lerobot.root="./outputs/record/lerobot" \
  cluster.env.env_worker.recorder.lerobot.repo_id=local/libero_spatial \
  resume=false
```

**Episode Lifecycle:**
1. **Start:** The dashboard console prompts to press `Enter` to begin recording (controlled by `confirm_before_record`).
2. **Execution:** The user performs the task. `BaseEnv` captures observations and human actions at every step.
3. **Completion:** When the task succeeds (or the user presses `Enter`), `MultiRecorder.save_episode()` is called to persist the trajectory.
4. **Discard:** Pressing `Backspace` discards the current buffer and restarts the episode.

**Sources:** [src/verl_vla/workflows/config/record.yaml:35-94](), [docs/framework-overview/environment-integration.md:22-32](), [docs/framework-overview/environment-integration.md:181-185]()

---

## Replay Validation

Before using data for training, it is critical to validate that the recorded actions correctly reproduce the state transitions in the simulator. The `run_replay` function in `verl_vla.workflows.replay` handles this by loading the dataset and re-executing actions in the environment.

```bash
vvla-replay \
  speed=1.0 \
  root="./outputs/record/lerobot/local/libero_spatial" \
  episode_indices='[0]'
```
The `vvla-replay` command loads the recorded reset state and applies the stored actions sequentially.

**Replay Logic Flow**
```mermaid
graph LR
    A["load_lerobot_episode"] --> B["_episode_payload"]
    B --> C["TrainCluster.replay(payload)"]
    C --> D["EnvWorker execution"]
    D --> E["Visual Verification in Dashboard"]
```
**Sources:** [src/verl_vla/workflows/replay.py:74-101](), [src/verl_vla/workflows/replay.py:114-157]()

---

## DAgger (Intervention Collection)

DAgger (Dataset Aggregation) allows a human to intervene during a policy's autonomous rollout. This is used to correct model mistakes and collect "recovery" data.

### Implementation Logic
The `BaseEnv` class manages the transition between policy-generated actions and human-intervened actions via the `TeleopController`.

**Intervention State Machine**
```mermaid
stateDiagram-v2
    [*] --> PolicyControl: Policy predicts Action_P
    PolicyControl --> PolicyControl: step(Action_P)
    PolicyControl --> HumanIntervention: Human moves Input Device (is_intervening=True)
    HumanIntervention --> HumanIntervention: step(Action_H)
    HumanIntervention --> PolicyControl: Human releases Control
    HumanIntervention --> [*]: Episode Terminated
```

### Execution
To start a DAgger session, you must provide a path to a trained model checkpoint. The `vvla-dagger` entrypoint orchestrates the policy rollout while keeping the teleoperation server active for potential overrides.

```bash
vvla-dagger \
  model/adapter@cluster.actor_rollout_ref.model.adapter=act \
  cluster.actor_rollout_ref.model.path="./outputs/train/act-sft/libero-spatial/checkpoints/global_step_500/actor/huggingface" \
  cluster.env.env_worker.simulator.libero.task_suite_name=libero_spatial \
  cluster.env.env_worker.simulator.libero.task_ids='[0]' \
  cluster.env.env_worker.teleop.devices='[keyboard]' \
  cluster.env.env_worker.recorder.lerobot.repo_id=local/libero_dagger
```

In the dashboard, the policy will attempt to solve the task. If it deviates, the user provides input (e.g., pressing `W/A/S/D`). The `BaseEnv` detects this intervention, overrides the policy action with the human action, and flags the transition as an intervention in the LeRobot dataset.

**Sources:** [examples/data_collection/libero/keyboard/run_dagger.sh:1-28](), [docs/framework-overview/environment-integration.md:29-32](), [src/verl_vla/workflows/config/dagger.yaml:1-28]()

---

# Page: Isaac Lab Arena and Piper Data Collection

# Isaac Lab Arena and Piper Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.isaaclab_arena](docker/Dockerfile.isaaclab_arena)
- [docs/_static/images/gr00t-libero-spatial-dsrl-grid.gif](docs/_static/images/gr00t-libero-spatial-dsrl-grid.gif)
- [docs/data-collection/isaac-lab-arena/index.md](docs/data-collection/isaac-lab-arena/index.md)
- [docs/data-collection/isaac-lab-arena/xr-controller.md](docs/data-collection/isaac-lab-arena/xr-controller.md)
- [docs/data-collection/libero/gamepad.md](docs/data-collection/libero/gamepad.md)
- [docs/data-collection/libero/keyboard.md](docs/data-collection/libero/keyboard.md)
- [docs/data-collection/libero/xr-controller.md](docs/data-collection/libero/xr-controller.md)
- [docs/data-collection/piper/index.md](docs/data-collection/piper/index.md)
- [docs/data-collection/piper/keyboard.md](docs/data-collection/piper/keyboard.md)
- [docs/reinforcement-learning/dsrl/gr00t/arena-libero-spatial.md](docs/reinforcement-learning/dsrl/gr00t/arena-libero-spatial.md)
- [docs/reinforcement-learning/dsrl/gr00t/index.md](docs/reinforcement-learning/dsrl/gr00t/index.md)
- [docs/reinforcement-learning/dsrl/index.md](docs/reinforcement-learning/dsrl/index.md)
- [examples/data_collection/piper/README.md](examples/data_collection/piper/README.md)
- [examples/data_collection/piper/capture_initial_pose.py](examples/data_collection/piper/capture_initial_pose.py)
- [examples/data_collection/piper/capture_initial_pose.sh](examples/data_collection/piper/capture_initial_pose.sh)
- [examples/data_collection/piper/run.sh](examples/data_collection/piper/run.sh)
- [examples/data_collection/piper/setup.sh](examples/data_collection/piper/setup.sh)
- [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/README.md](examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/README.md)
- [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml](examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml)
- [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh](examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh)
- [examples/rl/sac/gr00t/README.md](examples/rl/sac/gr00t/README.md)
- [requirements-piper.txt](requirements-piper.txt)
- [src/verl_vla/envs/piper/backend.py](src/verl_vla/envs/piper/backend.py)
- [src/verl_vla/envs/piper/config.py](src/verl_vla/envs/piper/config.py)
- [src/verl_vla/envs/piper/ik.py](src/verl_vla/envs/piper/ik.py)
- [src/verl_vla/envs/piper/piper_env.py](src/verl_vla/envs/piper/piper_env.py)
- [src/verl_vla/teleop/strategies/keyboard_piper.py](src/verl_vla/teleop/strategies/keyboard_piper.py)
- [src/verl_vla/teleop/strategies/pico_xr_piper.py](src/verl_vla/teleop/strategies/pico_xr_piper.py)
- [src/verl_vla/workflows/config/env/simulator/piper.yaml](src/verl_vla/workflows/config/env/simulator/piper.yaml)
- [tests/envs/piper/test_backend.py](tests/envs/piper/test_backend.py)

</details>



This page details the implementation and workflows for collecting robotic demonstration data in two distinct environments: the **Isaac Lab Arena** (high-fidelity humanoid simulation) and the **Piper** (real-world AgileX robot arm). Both environments integrate with the `verl-vla` teleoperation and recording infrastructure to produce datasets in the LeRobot format.

## Isaac Lab Arena

Isaac Lab Arena provides a simulation environment for humanoid robots like the GR1 and G1, as well as Franka arms in the LIBERO suite. It is built on NVIDIA Isaac Sim and Isaac Lab.

### Docker Environment Setup
Due to complex dependencies (Isaac Sim, Isaac Lab, and GR00T), a specialized Dockerfile is provided: [docker/Dockerfile.isaaclab_arena:1-152](). 

Key characteristics of the Arena container:
*   **Base Image**: Built on `nvcr.io/nvidia/isaac-sim:6.0.0-dev2` [docker/Dockerfile.isaaclab_arena:1-2]().
*   **Submodules**: Clones and installs `IsaacLab-Arena`, `IsaacLab`, and `Isaac-GR00T` as editable packages [docker/Dockerfile.isaaclab_arena:41-53]().
*   **Constraint Management**: Preserves the base image's Torch (2.10) and NumPy (2.0) versions while installing `verl-vla` dependencies to avoid binary conflicts [docker/Dockerfile.isaaclab_arena:70-126]().
*   **Ray Integration**: The Ray entrypoint is patched to use Isaac's Python wrapper, ensuring training workers see the prebundled simulation modules [docker/Dockerfile.isaaclab_arena:130-130]().

### Data Collection Workflow
Data collection in Arena typically involves the XR controller for high-DOF humanoid control (e.g., GR1).
1.  **Embodiments**: Supports `gr1` (humanoid) and `libero` (Franka Abs-IK) [examples/rl/sac/gr00t/README.md:7-12]().
2.  **Hardware**: Requires at least 2 GPUs: one for the Isaac Sim environment worker and one for the model/rollout worker [examples/rl/sac/gr00t/README.md:18-22]().

Sources: [docker/Dockerfile.isaaclab_arena:1-152](), [examples/rl/sac/gr00t/README.md:7-22]().

## Piper Real-Robot Environment

The Piper environment supports real-world data collection using AgileX Piper robot arms. Unlike previous versions using ROS 2, the current implementation communicates directly with hardware via `pyAgxArm` and SocketCAN.

### System Architecture
The `PiperEnv` class manages the lifecycle of the physical hardware by wrapping a `PiperBackend` [src/verl_vla/envs/piper/piper_env.py:27-52]().

#### Code Entity Mapping: Piper Environment
The following diagram illustrates how the `PiperEnv` links the simulation-style `BaseEnv` interface to the hardware backend.

```mermaid
graph TD
    subgraph "Environment Layer"
        PE["PiperEnv (piper_env.py)"]
        BC["BaseEnv"]
    end

    subgraph "Backend Layer"
        PB["PiperBackend (backend.py)"]
        IK["PiperIKSolver (ik.py)"]
        IPC["capture_initial_pose.py"]
    end

    subgraph "Hardware Interface"
        PAA["pyAgxArm Driver"]
        SCAN["SocketCAN (can_left/can_right)"]
        V4L2["OpenCVCamera (LeRobot)"]
    end

    PE -- "inherits" --> BC
    PE -- "owns" --> PB
    PB -- "uses" --> IK
    PB -- "commands" --> PAA
    PAA -- "controls" --> SCAN
    PB -- "reads" --> V4L2
    IPC -- "connects to" --> PAA
```
Sources: [src/verl_vla/envs/piper/piper_env.py:27-52](), [src/verl_vla/envs/piper/backend.py:48-69](), [examples/data_collection/piper/capture_initial_pose.py:48-61](), [src/verl_vla/workflows/config/env/simulator/piper.yaml:13-37]().

### Configuration
The Piper environment is configured via Hydra YAML. Key parameters include:
*   **Arms**: Mapping logical hands (left/right) to SocketCAN channels, URDF models (e.g., `piper_x`), and firmware versions [src/verl_vla/workflows/config/env/simulator/piper.yaml:13-45]().
*   **Cameras**: List of V4L2 devices with specific resolutions, frame rates, and pixel formats (e.g., `YUYV`) [src/verl_vla/workflows/config/env/simulator/piper.yaml:48-111]().
*   **IK Objectives**: Tuning weights for position, orientation, and smoothing in the Pinocchio-based IK solver [src/verl_vla/workflows/config/env/simulator/piper.yaml:136-153]().

### Teleoperation Strategies
Piper supports two primary input methods:
1.  **Keyboard**: Implemented in `PiperKeyboardStrategy`. It maps keys (W/S/A/D/Q/E for translation, Z/X/T/G/C/V for rotation) to delta commands for the active arm [src/verl_vla/teleop/strategies/keyboard_piper.py:27-40]().
2.  **XR Controller**: Implemented in `PiperPicoXRStrategy`. It maps WebXR poses to robot end-effector deltas using `task_delta_to_action` [src/verl_vla/teleop/strategies/pico_xr_piper.py:64-92]().

### Recording Pipeline
Demonstrations are recorded into the LeRobot format.
*   **Strategy**: `PiperEnv` provides recorder metadata via `get_recorder_strategy_kwargs`, including camera names and image shapes [src/verl_vla/envs/piper/piper_env.py:114-124]().
*   **Action Space**: Actions are 7-DOF per arm (6-DOF joints + 1-DOF gripper width) [src/verl_vla/envs/piper/config.py:134-135]().

### Operational Utilities

#### Initial Pose Capture
Before starting a recording, the robot must be at a known "reset" pose. The `capture_initial_pose.py` script connects to the arms via `pyAgxArm`, waits for feedback, and prints the current joint angles and gripper status in a format suitable for the `initial_action` configuration field [examples/data_collection/piper/capture_initial_pose.py:40-79]().

#### Execution Scripts
*   `setup.sh`: Installs the required hardware drivers and `verl-vla-piper` environment.
*   `run.sh`: Entrypoint for both teleoperation and recording. It applies resource overrides (e.g., setting `env.device=cpu`) and invokes the relevant entrypoint [examples/data_collection/piper/run.sh:26-52]().

### Implementation Details: Backend and Teleop
The `PiperBackend` performs the heavy lifting of converting Cartesian deltas to joint actions.

```mermaid
graph LR
    subgraph "Input Device"
        DEV["Keyboard / XR"]
    end

    subgraph "Strategy"
        STRAT["PiperKeyboardStrategy / PiperPicoXRStrategy"]
    end

    subgraph "Backend Processing"
        PB["PiperBackend.task_delta_to_action"]
        IK["PiperIKSolver.solve"]
        AA["PiperBackend.apply_action"]
    end

    DEV -- "input" --> STRAT
    STRAT -- "task delta" --> PB
    PB -- "target pose" --> IK
    IK -- "joint angles" --> PB
    PB -- "joint action" --> AA
    AA -- "CAN command" --> ROBOT["Physical Piper"]
```
Sources: [src/verl_vla/teleop/strategies/keyboard_piper.py:88-92](), [src/verl_vla/envs/piper/backend.py:120-160](), [src/verl_vla/envs/piper/backend.py:162-180]().

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `PiperEnv` | Gym interface for physical Piper hardware | [src/verl_vla/envs/piper/piper_env.py]() |
| `PiperBackend` | Manages hardware drivers, cameras, and IK flow | [src/verl_vla/envs/piper/backend.py]() |
| `PiperConfig` | Validates arm, camera, and IK settings | [src/verl_vla/envs/piper/config.py]() |
| `PiperKeyboardStrategy` | Maps key presses to Cartesian deltas | [src/verl_vla/teleop/strategies/keyboard_piper.py]() |
| `PiperPicoXRStrategy` | Maps XR controller poses to Cartesian deltas | [src/verl_vla/teleop/strategies/pico_xr_piper.py]() |
| `InitialPoseCapture` | Utility to capture current hardware state for config | [examples/data_collection/piper/capture_initial_pose.py]() |

Sources: [src/verl_vla/envs/piper/piper_env.py:27-146](), [src/verl_vla/envs/piper/backend.py:48-180](), [src/verl_vla/envs/piper/config.py:77-165](), [src/verl_vla/teleop/strategies/keyboard_piper.py:43-147](), [src/verl_vla/teleop/strategies/pico_xr_piper.py:64-160]().

---

# Page: Reinforcement Learning Workflows

# Reinforcement Learning Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)

</details>



This page provides a high-level overview of the Reinforcement Learning (RL) post-training workflows supported by `verl-vla`. The framework facilitates improving pre-trained Vision-Language-Action (VLA) models through online interaction and reward-guided optimization.

The RL subsystem is built upon the `RobRaySACTrainer` [src/verl_vla/trainer/sac/sac_trainer.py:42-50]() and `FPORayTrainer` [src/verl_vla/trainer/fpo/fpo_trainer.py:38-45](), coordinated by the `TrainCluster` abstraction to allow for distributed rollout and training across multiple GPUs and nodes [README.md:32-35]().

### RL Subsystems Overview

The RL workflows in `verl-vla` bridge the gap between high-level policy definitions and low-level distributed execution.

#### Natural Language to Code Entity Space: RL Infrastructure
The following diagram maps RL concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RL Trainer"]
        B["Experience Storage"]
        C["Optimization Target"]
        D["Algorithm Logic"]
    end

    subgraph "Code Entity Space"
        A1["RobRaySACTrainer"]
        A2["FPORayTrainer"]
        B1["EpisodeBuffer"]
        B2["SACReplayPool"]
        C1["SACTrainingWorker"]
        D1["dsrl.yaml"]
        D2["fpo.yaml"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    D --- D1
    D --- D2

    A1 -->|manages| C1
    A2 -->|uses| B1
    C1 -->|updates| B1
    B1 -->|persists to| B2
```
**Sources:** [src/verl_vla/trainer/sac/sac_trainer.py:42-100](), [src/verl_vla/trainer/fpo/fpo_trainer.py:38-60](), [src/verl_vla/trainer/sac/episode_buffer.py:1-20](), [src/verl_vla/trainer/sac/sac_training_worker.py:1-50]()

---

### DSRL: Decoupled Steering Reinforcement Learning
DSRL is a method for efficient RL fine-tuning of large VLA models. Instead of updating the massive base policy, DSRL freezes the base VLA (e.g., PI0.5 or GR00T) and trains a compact **Steering Actor** that modifies the initial noise $x_0$ of the flow-matching process [docs/reinforcement-learning/dsrl/index.md:3-6]().

*   **Key Components:**
    *   **Steering Actor:** Small MLP, CNN, or Transformer that outputs noise adjustments [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:15-30]().
    *   **Flow-SDE:** The mechanism that integrates steering noise into the VLA's action generation [src/verl_vla/workflows/config/model/adapter/pi0.yaml:88-101]().
*   **Configurations:** Managed via `dsrl.yaml` files which define the noise scale, critic architecture, and warmup schedules [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml]().

For detailed runnable examples and tuning guides, see **[DSRL RL Examples](#8.1)**.

---

### TD3+BC and SAC
For models that support direct weight updates or utilize Gaussian action heads (like the Gaussian Actor or ACT), `verl-vla` provides standard Off-Policy RL workflows.

*   **TD3+BC:** Combines the Twin Delayed DDPG algorithm with a Behavior Cloning (BC) regularization term to keep the RL policy close to the demonstration data distribution [docs/reinforcement-learning/td3-bc/index.md:3-5]().
*   **SAC (Soft Actor-Critic):** Utilized for stochastic policies to maximize both reward and entropy, preventing premature convergence [docs/reinforcement-learning/td3-bc/index.md:3-5]().
*   **Replay Infrastructure:** Uses `EpisodeBuffer` to handle raw rollout steps and `SACReplayPool` for task-aware sampling [examples/rl/dsrl/gr00t/README.md:165-172]().

For configuration details and LIBERO/Arena results, see **[TD3+BC and SAC RL Examples](#8.2)**.

---

### RECAP: Iterative Post-Training
RECAP is an iterative workflow that alternates between policy rollout and advantage-conditioned fine-tuning. Unlike SAC, which uses a continuous training loop, RECAP follows a multi-stage execution pattern [docs/reinforcement-learning/recap/index.md:3-6]().

#### Natural Language to Code Entity Space: RECAP Workflow
```mermaid
graph LR
    subgraph "RECAP Stages"
        S1["Eval/Rollout"]
        S2["Return Estimation"]
        S3["Value Training"]
        S4["Policy Tuning"]
    end

    subgraph "Code Entities"
        E1["vvla-eval"]
        E2["compute_returns.py"]
        E3["ReCapValueCriticTrainableModel"]
        E4["RobRaySFTTrainer"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    S4 --- E4
```
**Sources:** [docs/reinforcement-learning/recap/index.md:3-6](), [src/verl_vla/trainer/recap/value_critic.py]()

RECAP utilizes **Advantage-Conditioned Prompting (ACP)** to steer the policy toward high-reward behaviors during the SFT phase.

For multi-iteration setup and stage resumption guides, see **[RECAP RL Examples](#8.3)**.

---

### FPO: Flow-Matching Policy Optimization
FPO applies a PPO-style clipped objective directly to flow-matching policies like PI0.5 [docs/reinforcement-learning/fpo/index.md:3-7](). It avoids the need for exact action likelihoods by using conditional flow-matching (CFM) loss ratios.

*   **Monte Carlo Sampling:** Evaluates CFM losses across multiple sampled flow times and noise tensors (controlled by `n_action_samples`) [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:47]().
*   **Value Head:** Uses a separate MLP value head trained with Semi-Markov GAE to handle the temporal structure of action chunks [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:90-93]().
*   **Efficiency:** Employs KV-cache prefix reuse to avoid redundant computation for image/language tokens during the multi-sample CFM evaluation [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:120-123]().

For configuration details and results on LIBERO Spatial Task 2, see **[FPO RL Examples](#8.4)**.

---

### Summary of RL Configurations

| Algorithm | Model Support | Typical Environment | Primary Config |
| :--- | :--- | :--- | :--- |
| **DSRL** | PI0.5, GR00T | LIBERO, Arena | `dsrl.yaml` |
| **TD3+BC** | Gaussian Actor, PI0.5 | LIBERO | `td3_bc.yaml` |
| **SAC** | ACT, GR00T | Arena | `act_sac.yaml` |
| **RECAP** | GR00T, PI0.5 | Arena, LIBERO | `arena_gr1.yaml` |
| **FPO** | PI0.5 | LIBERO | `fpo.yaml` |

**Sources:** [examples/rl/dsrl/gr00t/run_train.sh:51-53](), [examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/run_train.sh:20](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/run_train.sh:48-50](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:6-8]()

---

# Page: DSRL RL Examples

# DSRL RL Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.isaaclab_arena](docker/Dockerfile.isaaclab_arena)
- [docs/_static/images/gr00t-libero-spatial-dsrl-grid.gif](docs/_static/images/gr00t-libero-spatial-dsrl-grid.gif)
- [docs/_static/images/pi05-libero-spatial-task2-dsrl-eval.png](docs/_static/images/pi05-libero-spatial-task2-dsrl-eval.png)
- [docs/_static/images/pi05-libero-spatial-task9-dsrl-eval.png](docs/_static/images/pi05-libero-spatial-task9-dsrl-eval.png)
- [docs/reinforcement-learning/dsrl/gr00t/arena-libero-spatial.md](docs/reinforcement-learning/dsrl/gr00t/arena-libero-spatial.md)
- [docs/reinforcement-learning/dsrl/gr00t/index.md](docs/reinforcement-learning/dsrl/gr00t/index.md)
- [docs/reinforcement-learning/dsrl/index.md](docs/reinforcement-learning/dsrl/index.md)
- [docs/reinforcement-learning/dsrl/pi05/index.md](docs/reinforcement-learning/dsrl/pi05/index.md)
- [docs/reinforcement-learning/dsrl/pi05/libero-spatial.md](docs/reinforcement-learning/dsrl/pi05/libero-spatial.md)
- [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/README.md](examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/README.md)
- [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml](examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml)
- [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh](examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh)
- [examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/dsrl.yaml](examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/dsrl.yaml)
- [examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task2.sh](examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task2.sh)
- [examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task9.sh](examples/rl/dsrl/pi05/libero_spatial_online_from_sft_step100/run_train_task9.sh)
- [examples/rl/sac/gr00t/README.md](examples/rl/sac/gr00t/README.md)
- [src/verl_vla/models/dsrl/__init__.py](src/verl_vla/models/dsrl/__init__.py)
- [src/verl_vla/models/dsrl/actor/__init__.py](src/verl_vla/models/dsrl/actor/__init__.py)
- [src/verl_vla/models/dsrl/actor/cnn.py](src/verl_vla/models/dsrl/actor/cnn.py)
- [src/verl_vla/models/dsrl/actor/cnn_encoder.py](src/verl_vla/models/dsrl/actor/cnn_encoder.py)
- [src/verl_vla/models/dsrl/actor/mlp.py](src/verl_vla/models/dsrl/actor/mlp.py)
- [src/verl_vla/models/dsrl/actor/transformer.py](src/verl_vla/models/dsrl/actor/transformer.py)
- [src/verl_vla/models/dsrl/config.py](src/verl_vla/models/dsrl/config.py)
- [src/verl_vla/models/dsrl/steering.py](src/verl_vla/models/dsrl/steering.py)
- [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml](src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml)

</details>



Decoupled Steering Reinforcement Learning (DSRL) is a method for post-training Vision-Language-Action (VLA) models by freezing the base policy and training a compact steering module. This approach allows for efficient RL fine-tuning of large models like PI0.5 and GR00T N1.6 by optimizing only a small fraction of the parameters [docs/reinforcement-learning/dsrl/index.md:3-6]().

## DSRL Mechanism and Steering Module

In DSRL, the native VLA policy weights are kept frozen. A trainable `DSRLSteering` module samples flow-matching initial noise ($x_0$) conditioned on the policy features and robot state, and SAC updates the steering module from online replay [docs/reinforcement-learning/dsrl/index.md:3-6](). The steering noise acts as the SAC action, which seeds the frozen flow head to decode environment actions via a deterministic Euler ODE [docs/reinforcement-learning/dsrl/gr00t/index.md:3-7]().

### Steering Architecture

The `DSRLSteering` class manages the trainable noise actor [src/verl_vla/models/dsrl/steering.py:25-27](). It supports three architectures via the `adapter.dsrl.actor_type` configuration [src/verl_vla/models/dsrl/steering.py:18-22](), [src/verl_vla/models/dsrl/steering.py:39-49]():
*   **CNN**: Uses a `DSRLCNNActor` with a CNN observation encoder [src/verl_vla/models/dsrl/steering.py:19]().
*   **MLP**: A simple multi-layer perceptron via `DSRLNoiseActor` [src/verl_vla/models/dsrl/steering.py:20]().
*   **Transformer**: A `DSRLTransformerNoiseActor` for sequence-aware steering [src/verl_vla/models/dsrl/steering.py:21]().

### Noise Selection Diagram

The following diagram illustrates how `DSRLSteering` interfaces with the SAC action contract to extract the steering noise.

**DSRL Noise Selection Flow**
```mermaid
graph TD
    subgraph "SAC Action Contract"
        A["actions: dict[str, torch.Tensor]"]
    end

    subgraph "verl_vla.models.dsrl.steering.DSRLSteering.select_critic_noise"
        B{"'steering_noise' in actions?"}
        C["Use 'steering_noise'"]
        D["Fallback to 'action'"]
        E{"noise.dim() == 3 & !noise_per_step?"}
        F["Slice noise[:, :1, :]"]
        G["Return {'action': noise}"]
    end

    A --> B
    B -- "Yes" --> C
    B -- "No" --> D
    C --> E
    D --> E
    E -- "Yes" --> F
    E -- "No" --> G
    F --> G
```
Sources: [src/verl_vla/models/dsrl/steering.py:74-82]()

---

## PI0.5 on LIBERO Spatial

The PI0.5 DSRL recipes utilize the LIBERO simulator harness. The configuration leverages a `cross_attn` critic by default, which can be swapped for a `cnn` backend when `dsrl.enabled=true` [src/verl_vla/workflows/config/model/adapter/pi0.yaml:37-44]().

### Key Configuration: `dsrl.yaml`
The PI0 adapter configuration includes specific Flow-SDE settings for noise scale tuning during rollout and training [src/verl_vla/workflows/config/model/adapter/pi0.yaml:88-101]():

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `flow_sde_enable` | `False` | Toggle for Flow-SDE steering |
| `flow_sde_noise_level` | `0.08` | Base noise level |
| `flow_sde_rollout_noise_scale` | `1.0` | Scaling factor during environment interaction |
| `flow_sde_train_noise_scale` | `1.0` | Scaling factor during gradient updates |

### CNN Actor/Critic Setup
When using the official-style DSRL CNN architecture, the following parameters define the encoder and MLP heads [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:17-30](), [src/verl_vla/workflows/config/model/adapter/pi0.yaml:68-86]():
*   **Image Size**: 64x64 RGB observations [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:21]().
*   **CNN Features**: 4 layers with 32 channels each [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:24]().
*   **Latent Dim**: 50-dimensional observation embedding [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:30]().
*   **Critic Ensemble**: 10 Q-value heads, each with `[128, 128, 128]` hidden layers [src/verl_vla/workflows/config/model/adapter/pi0.yaml:81-86]().

Sources: [src/verl_vla/workflows/config/model/adapter/pi0.yaml:18-101](), [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:1-30]()

---

## GR00T N1.6 on Arena LIBERO

The GR00T DSRL pipeline runs on the **Isaac Lab Arena** simulator [docs/reinforcement-learning/dsrl/gr00t/index.md:3-6](). It uses a `Transformer` noise actor to steer the flow-matching head of the GR00T N1.6 policy [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml:47-50]().

### Resource Topology
A typical DSRL run for GR00T requires an 8-GPU node to accommodate disjoint Ray pools for simulation and model inference [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:23-27]():
*   **4 Env GPUs**: Running Isaac Sim workers (e.g., 64 environments per worker) [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:60-62]().
*   **4 Model GPUs**: Running FSDP-wrapped actor and rollout workers [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:63-64]().

### Training Schedule and Warmup
The `dsrl.yaml` for GR00T configures a specific warmup and update schedule for the SAC components [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml:76-100]():
*   **Critic Warmup**: 100 steps where only the critic is updated before actor updates begin [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml:79]().
*   **Target Entropy**: Set to `0.0`, which anneals the SAC alpha to zero by construction [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml:74]().
*   **Rollout Interval**: 160 training steps between environment interaction phases [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml:97]().

### Data Flow Diagram

**GR00T DSRL Training Data Flow**
```mermaid
graph LR
    subgraph "EnvCluster (Ray)"
        ENV["IsaacLab-Arena"]
        WORKER["verl_vla.env.EnvWorker"]
    end

    subgraph "ModelCluster (FSDP)"
        ACTOR["verl_vla.workers.actor_rollout.VLAActorRolloutRefWorker"]
        CRITIC["verl_vla.workers.sac_training.SACTrainingWorker"]
        BUFFER["verl_vla.data.replay.EpisodeBuffer"]
    end

    ENV -- "Obs/Reward" --> WORKER
    WORKER -- "Transitions" --> BUFFER
    BUFFER -- "Sample Batch" --> CRITIC
    ACTOR -- "Sample Steering Noise" --> WORKER
    CRITIC -- "Update Weights" --> ACTOR
    ACTOR -- "Weight Sync" --> CRITIC
```
Sources: [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:51-73](), [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml:13-102]()

---

## Execution Guide

### Launching GR00T DSRL
To run the LIBERO Spatial task (e.g., Task 7) inside the Arena container [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:8-21]():

```bash
TASK_ID=7 bash examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh
```

### Key Launcher Variables
The `run_train.sh` script manages environment variables for the distributed Ray cluster [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:19-35]():
*   `TASK_ID`: Zero-based LIBERO Spatial task index [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:19]().
*   `MODEL_PATH`: Path to the starting GR00T SFT checkpoint (e.g., `checkpoint-10000`) [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:21]().
*   `LIBERO_ASSETS_DATA_DIR`: Path to the USD scene/object assets [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:33]().
*   `LIBERO_ASSEMBLED_DATASET_DIR`: Path to demo HDF5 files used for state resets [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:34]().

Sources: [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/run_train.sh:1-73](), [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/README.md:99-116]()

---

# Page: TD3+BC and SAC RL Examples

# TD3+BC and SAC RL Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/images/gaussian-actor-libero-spatial-task0-td3bc-eval.png](docs/_static/images/gaussian-actor-libero-spatial-task0-td3bc-eval.png)
- [docs/_static/images/gaussian-actor-libero-spatial-task0-td3bc-loss.png](docs/_static/images/gaussian-actor-libero-spatial-task0-td3bc-loss.png)
- [docs/_static/images/pi05-libero-spatial-task2-td3bc-eval.png](docs/_static/images/pi05-libero-spatial-task2-td3bc-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-td3bc-loss.png](docs/_static/images/pi05-libero-spatial-task2-td3bc-loss.png)
- [docs/reinforcement-learning/td3-bc/gaussian-actor/index.md](docs/reinforcement-learning/td3-bc/gaussian-actor/index.md)
- [docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md](docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md)
- [docs/reinforcement-learning/td3-bc/index.md](docs/reinforcement-learning/td3-bc/index.md)
- [docs/reinforcement-learning/td3-bc/pi05/index.md](docs/reinforcement-learning/td3-bc/pi05/index.md)
- [docs/reinforcement-learning/td3-bc/pi05/libero-spatial.md](docs/reinforcement-learning/td3-bc/pi05/libero-spatial.md)
- [examples/rl/sac/act/act_sac.yaml](examples/rl/sac/act/act_sac.yaml)
- [examples/rl/sac/act/run_act_libero_sac.sh](examples/rl/sac/act/run_act_libero_sac.sh)
- [examples/rl/sac/gr00t/run_docker.sh](examples/rl/sac/gr00t/run_docker.sh)
- [examples/rl/sac/gr00t/run_gr00t_arena_eval.sh](examples/rl/sac/gr00t/run_gr00t_arena_eval.sh)
- [examples/rl/sac/gr00t/run_gr00t_arena_sac.sh](examples/rl/sac/gr00t/run_gr00t_arena_sac.sh)
- [examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/run_train.sh](examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/run_train.sh)
- [examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml](examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml)
- [examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml](examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml)
- [src/verl_vla/entrypoints/train/sac.py](src/verl_vla/entrypoints/train/sac.py)
- [src/verl_vla/models/gr00t_n1d6/policy/arena_policy.py](src/verl_vla/models/gr00t_n1d6/policy/arena_policy.py)
- [src/verl_vla/trainer/sac/config.py](src/verl_vla/trainer/sac/config.py)
- [src/verl_vla/workflows/config/train/sac.yaml](src/verl_vla/workflows/config/train/sac.yaml)
- [src/verl_vla/workflows/config/trainer/sac_trainer.yaml](src/verl_vla/workflows/config/trainer/sac_trainer.yaml)
- [tests/models/gr00t_n1d6/test_gr00t_arena_policy.py](tests/models/gr00t_n1d6/test_gr00t_arena_policy.py)

</details>



This section provides runnable examples and technical implementation details for Reinforcement Learning (RL) post-training using **Soft Actor-Critic (SAC)** and **TD3+BC**. These workflows are designed for fine-tuning Vision-Language-Action (VLA) models—specifically ACT, PI0.5, and Gaussian Actors—on simulated environments like LIBERO and Isaac Lab Arena.

## Overview of SAC and TD3+BC Workflows

The `verl-vla` repository implements a unified RL pipeline via the `RobRaySACTrainer`. This trainer supports both online RL (SAC) and offline-regularized RL (TD3+BC, CQL) by combining Q-value maximization with Behavior Cloning (BC) losses and conservative Q-learning penalties `[docs/reinforcement-learning/td3-bc/index.md:1-6]()`.

### Key Capabilities
*   **TD3+BC Regularization**: Combines value-guided policy updates with behavior cloning to keep the policy stable during online fine-tuning `[docs/reinforcement-learning/td3-bc/index.md:3-5]()`.
*   **Dual Replay Pools**: Uses `SACReplayPool` to manage both online rollout data and offline demonstration data via the `rlpd` (Reinforcement Learning from Prior Data) configuration `[src/verl_vla/trainer/sac/config.py:49-49]()`.
*   **Adaptive Schedules**: Supports initial "warm" rollout steps to fill the replay buffer before gradient updates begin `[src/verl_vla/trainer/sac/config.py:36-36]()`.

---

## 1. TD3+BC with PI0.5 (LIBERO Spatial)

This example demonstrates running TD3+BC on a PI0.5 model (a flow-matching based VLA) for LIBERO spatial tasks. It utilizes `flow_sde` for noise-based steering and applies a `bc_alpha` of 0.5 to regularize the policy updates.

### Configuration: `td3_bc.yaml`
The configuration overrides the base SAC trainer to enable TD3 and CQL features for the PI0.5 adapter:

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `trainer.total_training_steps` | 1000 | Total gradient steps `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:92-92]()` |
| `actor.td3.enabled` | `true` | Enables TD3-style actor updates `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:53-53]()` |
| `actor.td3.bc_alpha` | 0.5 | Weight for the BC loss term relative to the Q-loss `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:54-54]()` |
| `actor.cql.alpha` | 0.5 | Conservative Q-Learning penalty weight `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:57-57]()` |
| `actor.replay.actor_positive_sample_ratio` | 0.9 | Samples 90% successful trajectories for actor updates `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:68-68]()` |

### Execution
The training is launched via the `vvla-train-sac` entrypoint, specifying the task ID (e.g., Task 2 in LIBERO Spatial) and the starting SFT checkpoint `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:23-23]()`.

**Sources:** `[examples/rl/td3_bc/pi05/libero_spatial_task2_online_from_sft_step100/td3_bc.yaml:1-99]()`, `[src/verl_vla/trainer/sac/config.py:24-59]()`.

---

## 2. SAC with ACT (LIBERO)

The SAC workflow for ACT (Action Chunking Transformer) models focuses on maximizing returns using the standard SAC objective. This setup typically uses a twin-Q critic ensemble and entropy autotuning.

### Training Loop Dynamics
The trainer alternates between environment interaction (rollouts) and gradient updates. In the ACT example, rollouts occur every 20 training steps `[src/verl_vla/workflows/config/trainer/sac_trainer.yaml:44-44]()`.

**System to Code Mapping: SAC Data Flow**
```mermaid
graph TD
    subgraph "Environment Mesh"
        Env["EnvWorker (Ray)"]
    end

    subgraph "Storage Entities"
        RB["SACReplayPool"]
        RLPD["RLPDConfig"]
    end

    subgraph "Training Mesh"
        Trainer["SACTrainerConfig"]
        Worker["SACTrainingWorker"]
    end

    Env -- "collect_rollouts" --> RB
    RLPD -- "prefill_offline_data" --> RB
    RB -- "sample_batch" --> Worker
    Worker -- "update_actor_critic" --> Trainer
    Trainer -- "sync_weights" --> Env
```
**Sources:** `[src/verl_vla/trainer/sac/config.py:15-49]()`, `[examples/rl/sac/act/run_act_libero_sac.sh:8-24]()`, `[src/verl_vla/workflows/config/trainer/sac_trainer.yaml:28-80]()`.

---

## 3. Gaussian Actor RL Implementation

The Gaussian Actor recipe applies entropy-regularized TD3+BC directly to the native Gaussian policy `[docs/reinforcement-learning/td3-bc/gaussian-actor/index.md:3-4]()`. This is particularly effective for LIBERO Spatial tasks, improving a baseline policy from 4% success to 96% success `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:8-9]()`.

### Implementation Details
*   **Critic Architecture**: Uses a `mean_pool` critic with hidden dimensions `[512, 256, 128]` `[examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml:37-39]()`.
*   **Entropy Autotuning**: Enabled with a target entropy of `-3.5` and an initial alpha of `0.01` `[examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml:53-55]()`.
*   **Target Resampling**: The critic resamples target actions during updates to stabilize the value function `[examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml:71-71]()`.

**Code Entity Mapping: Gaussian Actor RL Components**
```mermaid
graph LR
    subgraph "GaussianActorAdapter"
        Policy["GaussianActorPolicy"]
        StdScale["sac_std_scale: 0.1"]
    end

    subgraph "CriticSystem"
        C1["Critic Head 1 (MLP)"]
        C2["Critic Head 2 (MLP)"]
        Pool["MeanPoolEncoder"]
    end

    subgraph "Objectives"
        BC["BC Loss (alpha=0.5)"]
        CQL["CQL Loss (alpha=0.5)"]
        Q["Q-Maximization"]
    end

    Policy --> BC
    Pool --> C1 & C2
    C1 & C2 --> Q
    C1 & C2 --> CQL
```
**Sources:** `[examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml:32-81]()`, `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:67-100]()`.

---

## 4. Evaluation and Results

Evaluation is performed periodically as defined by `trainer.test_freq` `[src/verl_vla/trainer/sac/config.py:59]()`. The trainer tracks `val/trajectory_success_rate` across a fixed number of evaluation episodes `[src/verl_vla/trainer/sac/config.py:44-44]()`.

### Gaussian Actor LIBERO Results (Task 0)
The following table summarizes the performance improvement using the provided TD3+BC recipe:

| Training Step | Success Rate | Description |
| :--- | :--- | :--- |
| 0 | 4% | Initial SFT Baseline `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:105-105]()` |
| 400 | 6% | End of Critic Warmup `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:106-106]()` |
| 500 | 82% | Online Learning Phase `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:108-108]()` |
| 800 | **96%** | Final Policy Performance `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:114-114]()` |

### Key Training Metrics
*   **Critic Warmup**: The critic is updated for the first 400 steps while the actor is frozen to ensure a stable value baseline `[examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml:72-72]()`.
*   **Actor Update Interval**: After warmup, the actor is updated every 2 critic steps `[examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/td3_bc.yaml:47-47]()`.

**Sources:** `[docs/reinforcement-learning/td3-bc/gaussian-actor/libero-spatial.md:101-115]()`, `[src/verl_vla/trainer/sac/config.py:30-47]()`.

---

# Page: RECAP RL Examples

# RECAP RL Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docs/_static/images/gr00t-arena-gr1-recap-eval.png](docs/_static/images/gr00t-arena-gr1-recap-eval.png)
- [docs/_static/images/gr00t-arena-gr1-recap-training.png](docs/_static/images/gr00t-arena-gr1-recap-training.png)
- [docs/_static/images/gr00t-arena-gr1-success.gif](docs/_static/images/gr00t-arena-gr1-success.gif)
- [docs/_static/images/pi05-libero10-task8-recap-eval.png](docs/_static/images/pi05-libero10-task8-recap-eval.png)
- [docs/_static/images/pi05-libero10-task8-recap-success.gif](docs/_static/images/pi05-libero10-task8-recap-success.gif)
- [docs/_static/images/pi05-libero10-task8-recap-training.png](docs/_static/images/pi05-libero10-task8-recap-training.png)
- [docs/reinforcement-learning/recap/gr00t/arena-gr1.md](docs/reinforcement-learning/recap/gr00t/arena-gr1.md)
- [docs/reinforcement-learning/recap/gr00t/index.md](docs/reinforcement-learning/recap/gr00t/index.md)
- [docs/reinforcement-learning/recap/index.md](docs/reinforcement-learning/recap/index.md)
- [docs/reinforcement-learning/recap/pi05/index.md](docs/reinforcement-learning/recap/pi05/index.md)
- [docs/reinforcement-learning/recap/pi05/libero10-task8.md](docs/reinforcement-learning/recap/pi05/libero10-task8.md)
- [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml](examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml)
- [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/run_train.sh](examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/run_train.sh)
- [examples/rl/recap/pi05/libero10_task8_from_sft_10demos/libero10_task8.yaml](examples/rl/recap/pi05/libero10_task8_from_sft_10demos/libero10_task8.yaml)
- [examples/rl/recap/pi05/libero10_task8_from_sft_10demos/run_train.sh](examples/rl/recap/pi05/libero10_task8_from_sft_10demos/run_train.sh)
- [src/verl_vla/workflows/train/recap/policy_eval.py](src/verl_vla/workflows/train/recap/policy_eval.py)

</details>



RECAP (Reinforcement Learning with Advantage-Conditioned Policies) is an iterative post-training workflow that alternates between policy rollout, return estimation, value-model training, advantage labeling, and advantage-conditioned policy fine-tuning [docs/reinforcement-learning/recap/index.md:3-6](). Unlike standard RL stacks, RECAP in `verl-vla` leverages existing components like the SFT trainer and evaluation recording infrastructure [docs/reinforcement-learning/recap/index.md:4-6]().

## GR00T N1.6 on Arena GR1

This example demonstrates a single RECAP iteration for the GR00T N1.6 policy on the Isaac Lab Arena "Fourier GR1 fridge" task [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:3-5](). The goal is to place a sauce bottle on the top shelf and close the fridge door [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:4-5]().

### Configuration and Setup
The workflow uses `examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml`, which composes the shared six-stage RECAP workflow [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:106-108]().

| Setting | Value | Source |
| :--- | :--- | :--- |
| **Starting Policy** | Native GR00T N1.6 `checkpoint-10000` | [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:168]() |
| **Collection** | 32 autonomous trajectories (15,656 frames) | [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:171]() |
| **Value Model** | ImageNet-pretrained ResNet-18 | [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:175]() |
| **Advantage Horizon** | 50 frames (Smoothing decay: 0.95) | [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:179-180]() |
| **Target Positive Ratio** | 30% | [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:181]() |
| **Policy GPUs** | 8 GPUs (FSDP2 strategy) | [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:183]() |

### Workflow Execution
The workflow is launched via `run_train.sh`, which configures the Ray runtime environment and resource labels [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/run_train.sh:1-73]().

**RECAP Workflow Stages for GR00T:**
1.  **Evaluate**: Test the unconditioned starting policy (50 episodes) [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:121]().
2.  **Collect**: Gather 32 autonomous trajectories in Arena [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:122]().
3.  **Compute Returns**: Normalize returns to `[-1, 0]` [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:123]().
4.  **Train Value Model**: 10 epochs of ResNet-18 training [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:124]().
5.  **Infer Values**: Label top 30% of future-smoothed advantages as positive [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:125]().
6.  **Train Policy**: Fine-tune GR00T using Advantage-Conditioned Prompting (ACP) [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:126]().

**Sources:** [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:1-190](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:1-199](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/run_train.sh:1-73]()

---

## PI0.5 on LIBERO-10 Task 8

This example reproduces a three-iteration RECAP experiment on LIBERO-10 task 8: "put both moka pots on the stove" [docs/reinforcement-learning/recap/pi05/libero10-task8.md:3-4](). It starts from a weak PI0.5 policy trained on only 10 demonstrations [docs/reinforcement-learning/recap/pi05/libero10-task8.md:5-6]().

### Configuration and Setup
The configuration is defined in `libero10_task8.yaml`, which specifies 3 iterations and an empty initial `RUN_ROOT` to allow dataset appending [docs/reinforcement-learning/recap/pi05/libero10-task8.md:55-56, 81-84]().

| Setting | Value | Source |
| :--- | :--- | :--- |
| **Task** | LIBERO-10 Task 8 | [docs/reinforcement-learning/recap/pi05/libero10-task8.md:146]() |
| **Iterations** | 3 | [docs/reinforcement-learning/recap/pi05/libero10-task8.md:148]() |
| **Environment Parallelism** | 8 CPU workers, 2 envs each (OSMesa) | [docs/reinforcement-learning/recap/pi05/libero10-task8.md:153]() |
| **Target Positive Ratio** | 5% (plus all initial demonstrations) | [docs/reinforcement-learning/recap/pi05/libero10-task8.md:160, 175-177]() |
| **Resume Mode** | `auto` (restores latest checkpoint per stage) | [docs/reinforcement-learning/recap/pi05/libero10-task8.md:169-170]() |

### Data Flow and Result Persistence
The workflow appends each 32-trajectory rollout round to a local LeRobot dataset [docs/reinforcement-learning/recap/pi05/libero10-task8.md:55-56]().

**PI0.5 RECAP Data Pipeline:**
1.  **Initial Dataset**: Download 10 demonstrations (4,033 frames) labeled as `is_intervention=true` [docs/reinforcement-learning/recap/pi05/libero10-task8.md:45-51]().
2.  **Rollout**: Policy generates autonomous trajectories; no human intervention [docs/reinforcement-learning/recap/pi05/libero10-task8.md:103-106]().
3.  **Labeling**: Workflow adds `recap.*` columns to the dataset during return computation [docs/reinforcement-learning/recap/pi05/libero10-task8.md:52-53]().
4.  **Policy Training**: 3 epochs per iteration using ACP labels [docs/reinforcement-learning/recap/pi05/libero10-task8.md:161]().

**Sources:** [docs/reinforcement-learning/recap/pi05/libero10-task8.md:1-181]()

---

## RECAP System Architecture

The RECAP workflow bridges high-level post-training logic with distributed execution via Ray and Hydra.

### Natural Language to Code Entity Mapping: Workflow Orchestration

The following diagram maps the logical RECAP stages to the specific code entities and configuration keys that govern them.

**Diagram: RECAP Stage Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Logic"
        Eval["Policy Evaluation"]
        Collect["Data Collection"]
        ValueTrain["Value Model Training"]
        Label["Advantage Labeling"]
        PolicyTrain["Policy Fine-tuning"]
    end

    subgraph "Code Entity Space"
        EvalFunc["verl_vla.workflows.eval.run_eval"]
        RecapEntry["verl_vla.entrypoints.train.recap"]
        ValueTrainer["verl_vla.workflows.train.recap.train_value_model"]
        PolicyTrainer["verl_vla.workflows.train.recap.train_policy"]
    end

    subgraph "Configuration Space (YAML)"
        EvalCfg["recap.policy_eval"]
        CollectCfg["recap.collect_data"]
        ValueCfg["recap.train_value_model"]
        InferCfg["recap.value_infer"]
        TrainCfg["recap.train_policy"]
    end

    RecapEntry --> EvalFunc
    RecapEntry --> ValueTrainer
    RecapEntry --> PolicyTrainer

    EvalCfg -.-> EvalFunc
    CollectCfg -.-> RecapEntry
    ValueCfg -.-> ValueTrainer
    InferCfg -.-> Label
    TrainCfg -.-> PolicyTrainer
```
**Sources:** [src/verl_vla/workflows/train/recap/policy_eval.py:19-22](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:20-154]()

### Natural Language to Code Entity Mapping: Data Labeling

RECAP relies on specific data contracts within the LeRobot dataset format to steer policy updates.

**Diagram: Advantage-Conditioned Labeling Flow**
```mermaid
graph LR
    subgraph "Natural Language Data"
        Returns["Raw Returns"]
        Adv["Smoothed Advantages"]
        Labels["Positive/Negative Labels"]
    end

    subgraph "Code Entities (DataProto/LeRobot)"
        IsIntervention["info.is_intervention"]
        RecapCols["recap.* columns"]
        ACP["Advantage-Conditioned Prompting"]
    end

    Returns --> Adv
    Adv --> Labels
    Labels --> ACP
    
    IsIntervention -.-> "Initial Demos (Always Positive)"
    RecapCols -.-> "Rollout Data Labels"
```
**Sources:** [docs/reinforcement-learning/recap/pi05/libero10-task8.md:50-53](), [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:125-126](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:150-152]()

---

## Multi-Iteration Resumption

RECAP supports resuming at specific iterations or stages to handle cluster interruptions or long-running experiments.

### Configuration Keys for Resumption
*   `recap.num_iterations`: Total iterations to run [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:21]().
*   `recap.resume_iteration`: The iteration index to start from [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:22]().
*   `cluster.checkpoint.resume_mode: auto`: Automatically restores the latest checkpoint from the specified directory for both policy and value models [docs/reinforcement-learning/recap/pi05/libero10-task8.md:169-170](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:120, 163]().

### Checkpoint Management
Evaluation results are saved as JSON files in `eval_results/` following the pattern `eval_0001.json`, `eval_0002.json`, etc. [src/verl_vla/workflows/train/recap/policy_eval.py:43-49](). These files serve as the authoritative evidence for policy selection, as training loss may be non-monotonic [docs/reinforcement-learning/recap/gr00t/arena-gr1.md:159-161]().

**Sources:** [src/verl_vla/workflows/train/recap/policy_eval.py:43-71](), [docs/reinforcement-learning/recap/pi05/libero10-task8.md:168-170](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/arena_gr1.yaml:21-23]()

---

# Page: FPO RL Examples

# FPO RL Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [src/verl_vla/workflows/config/actor/fpo_actor.yaml](src/verl_vla/workflows/config/actor/fpo_actor.yaml)
- [src/verl_vla/workflows/config/train/fpo.yaml](src/verl_vla/workflows/config/train/fpo.yaml)
- [src/verl_vla/workflows/config/trainer/fpo_trainer.yaml](src/verl_vla/workflows/config/trainer/fpo_trainer.yaml)

</details>



Flow-Matching Policy Optimization (FPO) provides a path for reinforcement learning on flow-matching models like PI0.5 without requiring an exact action likelihood [docs/reinforcement-learning/fpo/index.md:3-7](). This page details the implementation and execution of FPO for fine-tuning a PI0.5 model on LIBERO Spatial tasks.

## Overview

The FPO implementation in `verl-vla` applies a PPO-style clipped objective to the conditional flow-matching (CFM) loss [docs/reinforcement-learning/fpo/index.md:3-7](). For every collected action chunk, the system samples multiple fixed flow times and noise tensors to estimate the log ratio between the current policy and the rollout policy [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:84-89]().

### Key Features
*   **Value Head Warmup**: Configurable `value_only_updates` to train the value head before updating the actor [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:49]().
*   **Monte Carlo Sampling**: Uses `n_action_samples` to estimate chunk ratios [src/verl_vla/workflows/config/actor/fpo_actor.yaml:31]().
*   **Semi-Markov GAE**: Generalized Advantage Estimation where discount exponents reflect the environment steps executed by each action chunk [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:90-94]().
*   **Efficiency**: KV-cache prefix reuse avoids repeating image/language forward passes for multiple CFM samples [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:120-124]().

## System Architecture and Data Flow

The FPO workflow utilizes the `env_actor_rollout_cluster` topology, coordinating distributed environment workers and actor-rollout workers [src/verl_vla/workflows/config/train/fpo.yaml:9]().

### Data Flow Entity Mapping
The following diagram maps the high-level FPO concepts to the specific code entities and configurations used in the workflow.

```mermaid
graph TD
    subgraph "Configuration Space"
        FPOTrainerConfig["FPOTrainerConfig (trainer/fpo_trainer.yaml)"]
        FPOActorConfig["FPOActorConfig (actor/fpo_actor.yaml)"]
        AdapterConfig["PI0 Adapter (model/adapter/pi0.yaml)"]
    end

    subgraph "Execution Space"
        FPORayTrainer["FPORayTrainer (Trainer Class)"]
        EnvWorker["EnvWorker (BaseEnv integration)"]
        ActorWorker["VLAActorRolloutRefWorker (FPO Updates)"]
    end

    FPOTrainerConfig -->|"Orchestrates"| FPORayTrainer
    FPOActorConfig -->|"Configures"| ActorWorker
    AdapterConfig -->|"Enables fpo: true"| ActorWorker
    
    FPORayTrainer -->|"Rollout Request"| EnvWorker
    EnvWorker -->|"Trajectories"| ActorWorker
    ActorWorker -->|"CFM Gradient"| ActorWorker
    ActorWorker -->|"Value Gradient"| ActorWorker
```
Sources: [src/verl_vla/workflows/config/train/fpo.yaml:1-18](), [src/verl_vla/workflows/config/actor/fpo_actor.yaml:1-61](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:1-91]()

## Implementation Details

### The FPO Objective
The trainer evaluates conditional flow-matching losses under the rollout policy ($\pi_{old}$) and the current policy ($\pi_{\theta}$). The difference between these losses serves as the log ratio in the clipped surrogate objective:
$$L^{CLIP} = \mathbb{E}[\min(r_t(\theta)\hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)]$$
where $r_t(\theta)$ is derived from the CFM loss difference [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:84-89]().

### Value Head and GAE
A separate MLP value head is trained to predict the state value. The dimensions are defined in the model adapter:
*   `value_input_dim`: 2080 (for PI0.5) [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:37]().
*   `value_hidden_dims`: [512, 256] [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:38]().

The Semi-Markov GAE implementation accounts for the `action_chunk_size` (default 10) when discounting rewards across chunks [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:90-94]().

### Configuration: `fpo.yaml`
The training behavior is controlled via a composed Hydra configuration.

| Category | Parameter | Reference Value |
| :--- | :--- | :--- |
| **Rollout** | `pipeline_stage_num` | 2 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:15]() |
| | `max_interactions` | 20 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:16]() |
| **Actor** | `n_action_samples` | 4 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:47]() |
| | `clip_coef` | 0.01 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:48]() |
| | `update_epochs` | 2 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:46]() |
| **Optimization** | `actor.optim.lr` | 1e-5 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:52]() |
| | `value.lr` | 1e-4 [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:58]() |

Sources: [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:12-67]()

## Example: PI0.5 on LIBERO Spatial Task 2

This example reproduces a reference experiment on the task "pick up the black bowl from table center and place it on the plate" [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:3-7]().

### Running the Experiment
1.  **Environment Setup**: Ensure the PI0.5 dependencies and LIBERO assets are installed [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:15-19]().
2.  **Launch Training**:
    ```bash
    bash examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh
    ```
    The script uses the `vvla-train-fpo` entrypoint and initializes a local Ray runtime [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:11-24]().

### Results and Performance
The reference run demonstrates a significant improvement in success rate and efficiency.

```mermaid
sequenceDiagram
    participant SFT as SFT Checkpoint (Step 100)
    participant FPO as FPO Training (50 Updates)
    participant Eval as Fixed Evaluation (50 Trajs)

    SFT->>Eval: 58% Success (110.2 steps)
    FPO->>FPO: Update 10: 92% Success
    FPO->>FPO: Update 25: 98% Success
    FPO->>Eval: Update 50: 100% Success (82.7 steps)
```
Sources: [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:145-168]()

### Training Metrics
*   **Success Rate**: Fixed 50-trajectory success improved from 58% to 100% [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:9-11]().
*   **Trajectory Length**: Mean successful trajectory length decreased from 110.21 to 82.74 steps, indicating more efficient policies [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:161-166]().
*   **Explained Variance**: Value head explained variance rose from 0.009 to 0.783, showing improved value prediction [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:129-134]().
*   **Training Speed**: Actor updates took ~81 seconds using KV-cache reuse and deferred FSDP synchronization, compared to ~197 seconds in prior implementations [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:120-124]().

Sources: [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:1-168]()

---

# Page: Distributed Execution and Workers

# Distributed Execution and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



The `verl-vla` framework utilizes a distributed worker architecture to scale VLA (Vision-Language-Action) model training and inference. By leveraging Ray for orchestration and PyTorch FSDP for model sharding, the system separates concerns between model updates (Training Workers) and environment interaction (Rollout Workers).

The core of this architecture is the **two-mesh design**, which allows the system to efficiently handle large-scale models by either colocating Actor and Rollout resources or deploying them on separate device meshes to optimize throughput.

### System Architecture Overview

The following diagram illustrates how high-level system components map to specific code entities within the distributed worker infrastructure.

**Worker Entity Mapping**
```mermaid
graph TD
    subgraph "Distributed Worker Space"
        A["Actor/Rollout Worker"] --> VARW["VLAActorRolloutRefWorker"]
        T["Training Logic"] --> STW["SACTrainingWorker"]
        T --> SFTW["SFTTrainingWorker"]
        R["Inference Logic"] --> HFR["HFRollout"]
    end

    subgraph "Code Entities"
        VARW -- "inherits" --> ARRW["ActorRolloutRefWorker (verl)"]
        STW -- "manages" --> SRP["SACReplayPool"]
        HFR -- "uses" --> VFE["VLAFSDPEngine"]
    end

    subgraph "File Locations"
        VARW_F["engine_workers.py"]
        STW_F["sac/training_worker.py"]
        SFTW_F["sft/training_worker.py"]
        HFR_F["hf_rollout.py"]
    end

    VARW --- VARW_F
    STW --- STW_F
    SFTW --- SFTW_F
    HFR --- HFR_F
```
**Sources:** [src/verl_vla/workers/engine/engine_workers.py:55-66](), [src/verl_vla/workers/engine/sac/training_worker.py:37-54](), [src/verl_vla/workers/engine/sft/training_worker.py:27-36](), [src/verl_vla/workers/rollout/hf_rollout.py:34-56]().

---

### Actor and Rollout Workers

The `VLAActorRolloutRefWorker` is the primary entry point for distributed model execution [src/verl_vla/workers/engine/engine_workers.py:55-56](). It acts as a container that can assume multiple roles—`actor`, `rollout`, or both—depending on the `TrainCluster` topology [src/verl_vla/workers/engine/engine_workers.py:75-78]().

*   **Actor Role:** Responsible for parameter updates using `SACTrainingWorker`, `SFTTrainingWorker`, or `FPOTrainingWorker` [src/verl_vla/workers/engine/engine_workers.py:48-52]().
*   **Rollout Role:** Responsible for generating actions and interacting with environment workers via `HFRollout` [src/verl_vla/workers/engine/engine_workers.py:153-157]().
*   **Two-Mesh Design:** The system supports switching the FSDP engine between training and rollout modes via `switch_to_rollout` and `switch_to_train` [src/verl_vla/workers/engine/engine_workers.py:105-112](). This allows for memory-efficient colocation where the same GPU resources are reused for both phases.

For a deep dive into the internal state transitions and the interaction between FSDP and HFRollout, see **[Actor and Rollout Workers](#9.1)**.

**Sources:** [src/verl_vla/workers/engine/engine_workers.py:115-170](), [src/verl_vla/train_cluster/env_loop.py:80-93]().

---

### Training Workers (SAC and SFT)

Training is partitioned into algorithm-specific workers that manage the optimization loop and data buffering.

| Worker Class | Algorithm | Key Responsibilities |
| :--- | :--- | :--- |
| `SACTrainingWorker` | Soft Actor-Critic | Manages `SACReplayPool`, critic/actor optimizers, auto-entropy tuning, and CQL/TD3+BC regularization [src/verl_vla/workers/engine/sac/training_worker.py:65-112](). |
| `SFTTrainingWorker` | Supervised Fine-Tuning | Handles standard SFT loss, EMA (Exponential Moving Average) weight tracking, and ACP prompt tagging [src/verl_vla/workers/engine/sft/training_worker.py:27-76](). |

These workers are registered in the `ACTOR_WORKER_REGISTRY` and instantiated by the `VLAActorRolloutRefWorker` during the `init_model` phase [src/verl_vla/workers/engine/engine_workers.py:48-52]().

**Sources:** [src/verl_vla/workers/engine/sac/training_worker.py:37-112](), [src/verl_vla/workers/engine/sft/training_worker.py:97-146]().

---

### Weight Synchronization and Checkpointing

In distributed settings, especially when Rollout and Actor meshes are separate, weights must be synchronized periodically. The system uses a `CheckpointEngine` to facilitate async weight streaming.

**Weight Update Workflow**
```mermaid
sequenceDiagram
    participant A as Actor Worker
    participant CE as CheckpointEngine
    participant R as Rollout Worker (HFRollout)

    A->>A: Perform Training Step
    A->>CE: save_checkpoint()
    CE-->>R: update_weights(weights_generator)
    Note over R: HFRollout.update_weights()
    R->>R: target_tensor.copy_(param)
```
**Sources:** [src/verl_vla/workers/rollout/hf_rollout.py:124-163](), [src/verl_vla/workers/engine/engine_workers.py:64]().

The `update_weights` method in `HFRollout` iterates through an async generator of parameters, stripping FSDP prefixes (e.g., `_fsdp_wrapped_module.`) to correctly map updated weights to the rollout model's `state_dict` [src/verl_vla/workers/rollout/hf_rollout.py:136-158]().

For details on the `NativePolicyFSDPCheckpointManager`, LoRA export, and ESI-aware saving, see **[Weight Synchronization and Checkpointing](#9.2)**.

---

### Configuration and Resource Management

Workers are configured via Hydra-based dataclasses. The `ActorConfig` and `RolloutConfig` define the hardware requirements (nodes, GPUs per node) and algorithmic hyperparameters.

*   **ActorConfig:** Defines `mini_batch_size`, `ema_decay`, and algorithm-specific configs like `SACConfig` or `SFTActorConfig` [src/verl_vla/workers/config/actor.py:35-38]().
*   **RolloutConfig:** Defines sampling parameters (`temperature`, `top_k`), `gpu_memory_utilization`, and whether to output critic values [src/verl_vla/workers/config/rollout.py:33-63]().

**Sources:** [src/verl_vla/workers/config/actor.py:42-133](), [src/verl_vla/workers/config/rollout.py:33-63]().

---

# Page: Actor and Rollout Workers

# Actor and Rollout Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workers/rollout/vla_replica.py](src/verl_vla/workers/rollout/vla_replica.py)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



The actor and rollout workers form the core of the distributed execution layer in `verl-vla`. They manage the lifecycle of VLA models, handling the transition between training (gradient updates) and rollout (inference/data collection) phases. This architecture supports both colocated deployment (where the same GPUs are used for training and inference) and separate deployment meshes.

## VLAActorRolloutRefWorker

The `VLAActorRolloutRefWorker` is the primary worker class that orchestrates model initialization and execution across different roles (actor, rollout, or ref) [src/verl_vla/workers/engine/engine_workers.py:53-64](). It inherits from the base `verl` `ActorRolloutRefWorker` but overrides key methods to support VLA-specific logic like action sampling and environment interactions.

### Role Management
A worker's behavior is determined by its `role` attribute, which can be `actor`, `rollout`, `ref`, or combinations thereof (e.g., `actor_rollout`) [src/verl_vla/workers/engine/engine_workers.py:73-77]().

*   **Actor Role**: Responsible for training updates. It initializes either a `SACTrainingWorker`, `SFTTrainingWorker`, or `FPOTrainingWorker` based on the configuration [src/verl_vla/workers/engine/engine_workers.py:48-52](), [src/verl_vla/workers/engine/engine_workers.py:118-149]().
*   **Rollout Role**: Responsible for generating sequences (actions) from the model. It typically initializes an `HFRollout` engine [src/verl_vla/workers/rollout/hf_rollout.py:34-49]().

### Implementation Mapping
The following diagram bridges the logical system roles to their specific code entities and data structures.

**Entity Mapping: Actor and Rollout Workers**
```mermaid
graph TD
    subgraph "Logic Space"
        Trainer["Trainer (Ray)"]
        Mesh["Device Mesh"]
    end

    subgraph "Code Entity Space"
        Worker["VLAActorRolloutRefWorker"]
        Actor["SACTrainingWorker / SFTTrainingWorker / FPOTrainingWorker"]
        Rollout["HFRollout"]
        Engine["VLAFSDPEngine"]
    end

    Trainer -- "invokes" --> Worker
    Worker -- "manages" --> Actor
    Worker -- "manages" --> Rollout
    Actor -- "wraps" --> Engine
    Rollout -- "shares/wraps" --> Engine
    
    Worker -- "role: actor" --> Actor
    Worker -- "role: rollout" --> Rollout
    
    [src/verl_vla/workers/engine/engine_workers.py:53-170]
```
**Sources:** [src/verl_vla/workers/engine/engine_workers.py:48-170](), [src/verl_vla/workers/rollout/hf_rollout.py:34-49]()

### Key Functions
*   `init_model()`: Configures the `HFModelConfig`, `ActorDataKeysConfig`, and initializes the training worker and rollout engine based on the assigned role [src/verl_vla/workers/engine/engine_workers.py:113-170]().
*   `update_actor()`: Dispatches the training data to the internal actor worker for gradient updates [src/verl_vla/workers/engine/engine_workers.py:202-205]().
*   `generate_sequences()`: Calls the rollout engine to sample actions from the model given observation prompts [src/verl_vla/workers/engine/engine_workers.py:192-195]().
*   `switch_to_rollout()` / `switch_to_train()`: These methods interact with the `VLAFSDPEngine` to toggle the model between evaluation mode (for rollouts) and training mode (for updates), ensuring proper FSDP parameter handling [src/verl_vla/workers/engine/engine_workers.py:105-112](), [src/verl_vla/workers/engine/engine_workers.py:172-190]().

**Sources:** [src/verl_vla/workers/engine/engine_workers.py:105-205]()

---

## HFRollout Engine

`HFRollout` is the VLA-specific implementation of the `BaseRollout` interface. It is designed to work efficiently with the `VLAFSDPEngine` by either sharing the existing actor module or loading a standalone model for inference [src/verl_vla/workers/rollout/hf_rollout.py:34-58]().

### Implementation Details
*   **FSDP Forward Registration**: To support distributed inference, it registers `sac_sample_actions` and `sac_get_critic_value` as FSDP forward methods [src/verl_vla/workers/rollout/hf_rollout.py:76-80]().
*   **ACP Prompt Tagging**: During `generate_sequences`, it can automatically append advantage tags (e.g., "Advantage: positive") to text prompts if Advantage-Conditioned Prompting is enabled [src/verl_vla/workers/rollout/hf_rollout.py:82-105]().
*   **Critic Value Output**: If `output_critic_value` is enabled in `RolloutConfig`, the worker will compute and return the Q-value for the sampled action using the SAC critic [src/verl_vla/workers/rollout/hf_rollout.py:55-56](), [src/verl_vla/workers/rollout/hf_rollout.py:118-122]().

**Sources:** [src/verl_vla/workers/rollout/hf_rollout.py:34-122](), [src/verl_vla/workers/config/rollout.py:33-63]()

---

## Two-Mesh Architecture

The system supports a flexible deployment architecture where the actor (training) and rollout (inference) components can be colocated on the same GPUs or separated into distinct meshes.

### Colocated Deployment
In this mode, the worker role is set to `actor_rollout`. The `HFRollout` engine shares the same `module` and `engine` instance with the `SACTrainingWorker` [src/verl_vla/workers/engine/engine_workers.py:165-170](). This minimizes memory overhead as only one copy of the model parameters exists in GPU memory. The `EnvLoop` uses `switch_to_rollout()` and `switch_to_train()` to manage state transitions during the rollout phase [src/verl_vla/train_cluster/env_loop.py:80-87]().

### Separate Deployment
When training and rollout are on different nodes/GPUs, the rollout worker loads its own copy of the model [src/verl_vla/workers/rollout/hf_rollout.py:58-75](). Weight synchronization is handled asynchronously via the `update_weights` method, which streams new parameters from the actor's checkpoint engine to the rollout worker's local state dict [src/verl_vla/workers/rollout/hf_rollout.py:124-163]().

**Data Flow: Rollout Generation and Weight Sync**
```mermaid
sequenceDiagram
    participant T as RobRaySACTrainer
    participant W as VLAActorRolloutRefWorker
    participant R as HFRollout
    participant E as VLAFSDPEngine

    T->>W: generate_sequences(DataProto)
    W->>R: generate_sequences(DataProto)
    R->>R: _apply_acp_prompt_tag()
    R->>E: sac_sample_actions()
    E-->>R: Actions
    R-->>W: DataProto (Actions + Critic Values)
    W-->>T: DataProto

    Note over T, E: After training update
    T->>W: update_weights(AsyncGenerator)
    W->>R: update_weights(weights)
    R->>R: state_dict.copy_(param)
```
**Sources:** [src/verl_vla/workers/engine/engine_workers.py:192-201](), [src/verl_vla/workers/rollout/hf_rollout.py:107-163](), [src/verl_vla/train_cluster/env_loop.py:80-87]()

---

## Training Worker Internals

The `VLAActorRolloutRefWorker` delegates the actual training logic to algorithm-specific workers.

### SACTrainingWorker
Manages the Soft Actor-Critic update loop.
*   **Initialization**: Initializes the `SACReplayPool` (online and offline), critic optimizers, and entropy autotuning parameters (`alpha`) [src/verl_vla/workers/engine/sac/training_worker.py:60-112]().
*   **Data Handling**: Adds rollout data to the replay pool using `_add_data_to_replay_pool`, specifically tracking task IDs for task-aware sampling [src/verl_vla/workers/engine/sac/training_worker.py:114-123]().
*   **EMA Updates**: Maintains a shadow copy of actor parameters for Exponential Moving Average (EMA) updates if `actor_ema_enabled` is set [src/verl_vla/workers/engine/sac/training_worker.py:100-103]().

### SFTTrainingWorker
Manages Supervised Fine-Tuning.
*   **Loss Computation**: Iterates through micro-batches and calls `engine.module.sft_loss()` to compute gradients [src/verl_vla/workers/engine/sft/training_worker.py:116-146]().
*   **ACP Integration**: Applies prompt tags during the training forward pass, including optional `indicator_dropout_prob` to ensure the model learns to associate specific tokens with high-reward trajectories [src/verl_vla/workers/engine/sft/training_worker.py:77-95]().
*   **EMA Support**: Similarly supports EMA updates for the policy parameters to improve stability [src/verl_vla/workers/engine/sft/training_worker.py:33-75]().

**Sources:** [src/verl_vla/workers/engine/sac/training_worker.py:37-112](), [src/verl_vla/workers/engine/sft/training_worker.py:27-146]()

---

# Page: Weight Synchronization and Checkpointing

# Weight Synchronization and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml](examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml)
- [examples/fine_tuning/openvla/libero_spatial/run_train.sh](examples/fine_tuning/openvla/libero_spatial/run_train.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/compile_tracked_python.py](scripts/compile_tracked_python.py)
- [src/verl_vla/models/__init__.py](src/verl_vla/models/__init__.py)
- [src/verl_vla/models/builder.py](src/verl_vla/models/builder.py)
- [src/verl_vla/models/openvla_oft/adapter_config.py](src/verl_vla/models/openvla_oft/adapter_config.py)
- [src/verl_vla/models/openvla_oft/trainable_model.py](src/verl_vla/models/openvla_oft/trainable_model.py)
- [src/verl_vla/workers/config/model.py](src/verl_vla/workers/config/model.py)
- [src/verl_vla/workers/engine/fsdp/fsdp_utils.py](src/verl_vla/workers/engine/fsdp/fsdp_utils.py)
- [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py](src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py)
- [src/verl_vla/workers/engine/fsdp/vla_impl.py](src/verl_vla/workers/engine/fsdp/vla_impl.py)
- [src/verl_vla/workflows/config/model/adapter/openvla.yaml](src/verl_vla/workflows/config/model/adapter/openvla.yaml)
- [src/verl_vla/workflows/config/model/hf_model.yaml](src/verl_vla/workflows/config/model/hf_model.yaml)
- [tests/models/openvla_oft/test_sft_adapter.py](tests/models/openvla_oft/test_sft_adapter.py)
- [tests/models/test_lora.py](tests/models/test_lora.py)
- [tests/special_sanity/check_wheel.py](tests/special_sanity/check_wheel.py)
- [tests/special_sanity/test_config_docs.py](tests/special_sanity/test_config_docs.py)
- [tests/workers/rollout/test_weight_sync.py](tests/workers/rollout/test_weight_sync.py)
- [tests/workflows/test_sft_entrypoint.py](tests/workflows/test_sft_entrypoint.py)

</details>



This section details the mechanisms for managing model parameters and state across distributed workers. It covers the `update_weights` protocol for synchronizing actor and rollout meshes, the FSDP-aware checkpointing system, and specialized export routines for LoRA and native policy formats.

## Weight Synchronization

Weight synchronization in `verl-vla` is designed to handle the "two-mesh" architecture where training (Actor) and inference (Rollout) may occur on different resource groups or physical nodes. The system uses an asynchronous streaming mechanism to update rollout workers with the latest parameters from the training engine.

### The update_weights Mechanism

The synchronization process is driven by the `update_weights` method within the rollout workers. It accepts an asynchronous iterator of weights, allowing for memory-efficient streaming of parameters.

| Component | Role |
| :--- | :--- |
| `VLAFSDPEngine` | Extracts parameters from the FSDP2 mesh, handling LoRA merging and DTensor materialization [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-53, 158-160](). |
| `VLAActorRolloutRefWorker` | Orchestrates the synchronization by calling `update_actor` which triggers weight transfers between meshes [src/verl_vla/workers/workers.py:20-25](). |
| `CheckpointEngine` | Orchestrates the collection of state dicts across the distributed cluster. |

### FSDP Key Handling and Layered Summon

When using FSDP2, weights are stored as `DTensor` shards. The `VLAFSDPEngine` implements `get_per_tensor_param` to provide a unified view of these weights to rollout workers [src/verl_vla/workers/engine/fsdp/vla_impl.py:158-160]().

To prevent naming collisions and ensure correct mapping, the system uses a specific key prefixing strategy:
1.  **Prefixing**: Training-side keys are often wrapped (e.g., `_fsdp_wrapped_module.`).
2.  **Matching**: The rollout worker's `update_weights` implementation matches these incoming keys against the local `state_dict`, stripping FSDP prefixes to find the target parameter in the inference module [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:38-39]().

**Weight Synchronization Flow**

```mermaid
sequenceDiagram
    participant Trainer as "Actor/Trainer (FSDP Mesh)"
    participant Engine as "VLAFSDPEngine"
    participant Rollout as "Rollout Worker (Inference)"

    Trainer->>Engine: "get_per_tensor_param()"
    Note over Engine: "Materialize DTensors"
    Note over Engine: "Merge LoRA (if enabled)"
    Engine-->>Trainer: "Async Weight Iterator"
    Trainer->>Rollout: "update_weights(iter_weights)"
    loop "For each (name, param)"
        Rollout->>Rollout: "Match name (strip FSDP prefix)"
        Rollout->>Rollout: "copy_() to local module"
    end
```

**Sources:**
*   [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-160]()
*   [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:38-39]()

---

## Checkpointing Architecture

Checkpointing in `verl-vla` is managed by the `NativePolicyFSDPCheckpointManager`. Unlike standard LLM checkpointing, VLA models often involve auxiliary modules (encoders, projectors) and specific architectural requirements for downstream deployment.

### FSDP2 Wrapping Strategy

The system employs a specialized wrapping strategy in `apply_fsdp2` to avoid issues with native VLA policies [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:25-39]().

*   **Problem**: Standard `verl` implementations wrap every `nn.Embedding`, which assumes parameters are accessed via `forward()`. Native policies (like LeRobot ACT) often access embeddings directly via `.weight`, which fails if the embedding is a sharded `DTensor` [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:27-33]().
*   **Solution**: The wrapping logic excludes generic embeddings and instead wraps only configured transformer layers. The root FSDP group retains ownership of embeddings, ensuring they are materialized together during the policy's forward pass [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:18-22, 35-39]().

### Checkpoint Export Formats

The `NativePolicyFSDPCheckpointManager` overrides `save_checkpoint` to handle VLA-specific exports [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-67]().

1.  **Native Policy Export**: The manager delegates `hf_model` export to the VLA adapter's `export_policy` or `save_pretrained` method [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:114-124](). This extracts the core policy state and saves it in the model's native format (e.g., SafeTensors for OpenVLA or ACT) [src/verl_vla/models/openvla_oft/trainable_model.py:98-113]().
2.  **LoRA Export**: If LoRA is detected via `_contains_peft_model`, the manager saves a separate `lora_adapter` directory using PEFT's standard API [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:95-104]().
3.  **LoRA Merging**: For deployment, the manager uses `merged_lora_context` to produce a full-parameter checkpoint where LoRA weights are fused into the base model [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:107-110]().

**Checkpoint Management Logic**

```mermaid
graph TD
    subgraph "Training Mesh (FSDP2)"
        A["VLAFSDPEngine"] --> B["NativePolicyFSDPCheckpointManager"]
        B --> C["apply_fsdp2 (Custom Wrap)"]
    end

    subgraph "Storage/Export"
        B --> D["Training Checkpoint (Full State)"]
        B --> E["Native Policy Export (SafeTensors)"]
        B --> F["LoRA Adapter Export"]
    end

    C -->|"Excludes"| G["nn.Embedding / lm_head"]
    C -->|"Includes"| H["Transformer Layers"]
    
    style G stroke-dasharray: 5 5
```

**Sources:**
*   [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:18-58]()
*   [src/verl_vla/workers/engine/fsdp/vla_impl.py:88-156]()
*   [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]()
*   [src/verl_vla/models/openvla_oft/trainable_model.py:98-113]()

---

## Technical Implementation Details

### VLAFSDPEngine Lifecycle

The `VLAFSDPEngine` overrides the standard `to()` method to optimize performance. In distributed VLA training, standard Python garbage collection triggered during every engine mode switch can stall the pipeline. `VLAFSDPEngine` bypasses this if no state movement (model, optimizer, or grad) is required [src/verl_vla/workers/engine/fsdp/vla_impl.py:59-67]().

### Implementation Summary Table

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **FSDP Strategy** | Strictly `fsdp2` (PyTorch >= 2.4) | [src/verl_vla/workers/engine/fsdp/vla_impl.py:89-91]() |
| **Mixed Precision** | `param_dtype=bf16`, `reduce_dtype=fp32` | [src/verl_vla/workers/engine/fsdp/vla_impl.py:94-101]() |
| **LoRA Application** | `module.apply_lora` with target parameter filtering | [src/verl_vla/workers/engine/fsdp/vla_impl.py:145-152]() |
| **Model Building** | `build_vla_model` via `verl_vla.models.builder` | [src/verl_vla/workers/engine/fsdp/vla_impl.py:78-84]() |
| **Native Architecture Detection** | Metadata-based parsing in `VLAModelConfig` | [src/verl_vla/workers/config/model.py:99-128]() |

**Sources:**
*   [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-160]()
*   [src/verl_vla/workers/engine/fsdp/fsdp_utils.py:1-58]()
*   [src/verl_vla/workers/config/model.py:99-128]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/issue/SKILL.md](.agents/skills/issue/SKILL.md)
- [.agents/skills/issue/agents/openai.yaml](.agents/skills/issue/agents/openai.yaml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/compile_tracked_python.py](scripts/compile_tracked_python.py)
- [tests/special_sanity/check_wheel.py](tests/special_sanity/check_wheel.py)
- [tests/special_sanity/test_config_docs.py](tests/special_sanity/test_config_docs.py)
- [tests/workers/rollout/test_weight_sync.py](tests/workers/rollout/test_weight_sync.py)

</details>



This page provides a high-level overview of the testing infrastructure, continuous integration (CI) workflows, and contribution guidelines for the `verl-vla` codebase. The project emphasizes a robust sanity-checking layer to ensure that distributed components, configuration hierarchies, and model adapters remain compatible as the framework evolves.

For detailed implementation details and troubleshooting guides, see the following child pages:
- **[Test Infrastructure](#10.1)**: Deep dive into the test suite organization, specific sanity check scripts, and local execution instructions.
- **[Troubleshooting](#10.2)**: Solutions for common environment, rendering, and Ray-related execution issues.

## Test Suite Overview

The `verl-vla` test suite is organized to validate both the core logic and the integrity of the packaged distribution. Tests are primarily located in the `tests/` directory [pyproject.toml:112-115]().

### Sanity Checks
A critical component of the development workflow is the `special_sanity` suite. These tests validate project-wide invariants that standard unit tests might miss:
- **Wheel Integrity**: `check_wheel.py` ensures that all necessary YAML configurations and entry points are correctly packaged in the distribution [tests/special_sanity/check_wheel.py:20-41]().
- **Configuration Documentation**: `test_config_docs.py` validates the format of Hydra YAML files, ensuring every key has a preceding comment and appropriate spacing [tests/special_sanity/test_config_docs.py:21-46]().
- **Structure Validation**: `validate_structure.py` ensures the alignment between source code and test files [.pre-commit-config.yaml:33-37]().
- **License Compliance**: `check_license.py` verifies that the Apache-2.0 headers are present in all source files [.pre-commit-config.yaml:27-31]().

### Component Testing
Beyond sanity checks, the suite covers functional aspects of the system:
- **Worker Logic**: Tests for weight synchronization and worker lifecycle. For example, `test_weight_sync.py` validates that `HFRollout` correctly loads matching tensors while skipping unmatched ones during async weight updates [tests/workers/rollout/test_weight_sync.py:30-49]().
- **Environment Wrappers**: Validation of simulator interfaces and observation/action spaces.

**Sources:** [pyproject.toml:112-115](), [tests/special_sanity/check_wheel.py:20-41](), [.pre-commit-config.yaml:27-44](), [tests/workers/rollout/test_weight_sync.py:30-49](), [tests/special_sanity/test_config_docs.py:21-46]().

## CI/CD Workflows

The project utilizes GitHub Actions to automate validation for every push and pull request to the `main` branch [.github/workflows/sanity.yml:3-9]().

### Workflow Pipeline
The primary `sanity` workflow performs the following steps:
1.  **Environment Setup**: Installs Python 3.10 and core dependencies [.github/workflows/sanity.yml:33-42]().
2.  **Sanity Suite**: Executes `pytest` on the `tests/special_sanity` directory [.github/workflows/sanity.yml:44-45]().
3.  **Distribution Check**: Builds the source and wheel distributions, verifying them with `twine` [.github/workflows/sanity.yml:47-50]().
4.  **Install Smoke Test**: Installs the generated wheel in a clean environment and runs `check_wheel.py` to ensure runtime readiness [.github/workflows/sanity.yml:52-58]().

### Pre-commit Hooks
Developers are required to use `pre-commit` to catch issues locally. The project configures `ruff` for linting and formatting, `mypy` for type checking, and custom scripts for commit message validation and Python compilation [.pre-commit-config.yaml:6-50]().

### Code-to-CI Relationship
The following diagram illustrates how local development entities trigger specific CI validation steps.

**CI Validation Mapping**
```mermaid
graph TD
    subgraph "Local Development"
        A["src/verl_vla/**/*.py"] -- "lint/format" --> B["ruff"]
        C["src/verl_vla/workflows/config/*.yaml"] -- "doc check" --> D["test_config_docs.py"]
        E["Commit Message"] -- "regex check" --> F["check_commit_message.py"]
        G["py_compile"] -- "syntax check" --> H["compile_tracked_python.py"]
    end

    subgraph "GitHub Actions (sanity.yml)"
        I["pyproject.toml"] -- "build" --> J["python -m build"]
        J -- "validate" --> K["check_wheel.py"]
        A -- "test" --> L["pytest tests/special_sanity"]
    end

    B & D & F & H --> M["Pre-commit Success"]
    K & L --> N["CI Pass"]
```
**Sources:** [.github/workflows/sanity.yml:1-58](), [.pre-commit-config.yaml:1-50](), [scripts/compile_tracked_python.py:20-29]().

## Contribution Guidelines

Contributions are managed through Pull Requests with strict naming and formatting conventions to maintain a clean project history.

### Commit Message Convention
Commit titles must follow the `[module] type: description` format [CONTRIBUTING.md:5-11]().
- **Modules**: `trainer`, `rollout`, `worker`, `env`, `model`, `data`, `teleop`, `recorder`, `entrypoints`, `cfg`, etc. [CONTRIBUTING.md:31-34]().
- **Types**: `feat`, `fix`, `refactor`, `chore`, `test` [CONTRIBUTING.md:21-28]().
- **Breaking Changes**: Must be prefixed with `[BREAKING]` [CONTRIBUTING.md:43-43]().

### Development Workflow
1.  **Issue First**: Search for existing issues or file a new bug report/feature request before starting work. Bug reports should include environment details and reproduction steps [CONTRIBUTING.md:56-67]().
2.  **Local Validation**: Run `pre-commit run --all-files` and add relevant tests [CONTRIBUTING.md:91-92]().
3.  **PR Template**: Complete all sections of the PR template, documenting any user-visible changes to the CLI or Hydra configurations [CONTRIBUTING.md:87-96]().

**Sources:** [CONTRIBUTING.md:5-96](), [.github/ISSUE_TEMPLATE/bug-report.yml:10-65]().

## Tooling and Environment

The project uses `setuptools` with a `src/` layout [pyproject.toml:120-135]().

### CLI Entrypoints
The framework exposes several CLI commands defined in `pyproject.toml` that serve as the primary interface for developers:

| Command | Module Path |
| :--- | :--- |
| `vvla-teleop` | `verl_vla.entrypoints.teleop:main` [pyproject.toml:35]() |
| `vvla-record` | `verl_vla.entrypoints.record:main` [pyproject.toml:33]() |
| `vvla-train-sft` | `verl_vla.entrypoints.train.sft:main` [pyproject.toml:39]() |
| `vvla-train-sac` | `verl_vla.entrypoints.train.sac:main` [pyproject.toml:38]() |
| `vvla-train-fpo` | `verl_vla.entrypoints.train.fpo:main` [pyproject.toml:37]() |
| `vvla-train-recap` | `verl_vla.entrypoints.train.recap:main` [pyproject.toml:36]() |

**Entrypoint Execution Flow**
```mermaid
graph LR
    subgraph "User Space"
        CLI["vvla-train-fpo"]
    end

    subgraph "Code Entity Space"
        Entry["verl_vla.entrypoints.train.fpo:main"]
        Config["verl_vla.workflows.config.train.fpo.yaml"]
        Trainer["verl_vla.trainers.fpo_trainer:FPORayTrainer"]
    end

    CLI --> Entry
    Entry -- "loads" --> Config
    Entry -- "instantiates" --> Trainer
```

**Sources:** [pyproject.toml:30-41](), [tests/special_sanity/check_wheel.py:32-41]().

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/commit/SKILL.md](.agents/skills/commit/SKILL.md)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [LICENSE](LICENSE)
- [docs/Makefile](docs/Makefile)
- [docs/_static/custom.css](docs/_static/custom.css)
- [docs/conf.py](docs/conf.py)
- [pyproject.toml](pyproject.toml)
- [requirements-docs.txt](requirements-docs.txt)
- [requirements-test.txt](requirements-test.txt)
- [scripts/check_commit_message.py](scripts/check_commit_message.py)
- [scripts/compile_tracked_python.py](scripts/compile_tracked_python.py)
- [src/verl_vla/__init__.py](src/verl_vla/__init__.py)
- [src/verl_vla/version.py](src/verl_vla/version.py)
- [tests/README.md](tests/README.md)
- [tests/special_sanity/check_wheel.py](tests/special_sanity/check_wheel.py)
- [tests/special_sanity/test_check_commit_message.py](tests/special_sanity/test_check_commit_message.py)
- [tests/special_sanity/test_config_docs.py](tests/special_sanity/test_config_docs.py)
- [tests/workers/rollout/test_weight_sync.py](tests/workers/rollout/test_weight_sync.py)

</details>



The `verl-vla` test infrastructure provides a multi-layered validation suite designed to ensure the integrity of distributed training workflows, model adapters, and environment interactions. It encompasses static analysis, sanity checks for package distribution, and functional tests for core workers and entrypoints.

## Test Suite Organization

The test suite is located in the `tests/` directory and is structured by functional area:

*   **`special_sanity/`**: Contains standalone scripts for verifying repository health, license compliance, and build artifacts.
*   **`envs/`**: Validates environment workers and simulator backends (e.g., LIBERO, Isaac Lab Arena).
*   **`models/`**: Tests model adapters, FSDP wrapping, and policy-specific logic.
*   **`workers/`**: Focuses on distributed components like `VLAActorRolloutRefWorker` and `HFRollout`, specifically testing weight synchronization and rollout logic.
*   **`workflows/`**: End-to-end validation of Hydra configuration composition and entrypoint execution.

### Sources:
* `tests/special_sanity/check_wheel.py` [1-41]()
* `tests/workers/rollout/test_weight_sync.py` [1-21]()
* `pyproject.toml` [112-114]()

---

## Sanity Checks

Sanity checks are specialized tests that run quickly to ensure the codebase follows structural and legal requirements.

### 1. Wheel and Entrypoint Validation
The `check_wheel.py` script verifies that the built distribution contains all necessary Hydra configuration files and that all `vvla-*` CLI commands are correctly registered as entrypoints.

| Check Type | Target Entity | Description |
| :--- | :--- | :--- |
| **Config Files** | `workflows/config/*.yaml` | Ensures SFT, SAC, RECAP, and Teleop configs are packaged [tests/special_sanity/check_wheel.py:47-49](). |
| **DSRL Components** | `model/adapter/dsrl/actor/*.yaml` | Validates inclusion of CNN, MLP, and Transformer actor configs [tests/special_sanity/check_wheel.py:50-52](). |
| **Entrypoints** | `project.scripts` | Matches registered scripts against `EXPECTED_ENTRY_POINTS` [tests/special_sanity/check_wheel.py:32-41](). |
| **Hydra Compose** | `SELF_CONTAINED_CONFIGS` | Attempts to initialize Hydra and compose every major workflow config [tests/special_sanity/check_wheel.py:57-60](). |

### 2. Configuration Documentation
`test_config_docs.py` ensures that all YAML files in `src/verl_vla/workflows/config/` follow the project's documentation standards, verifying that parameters are documented and formatted correctly for the `pre-commit` hook [.pre-commit-config.yaml:39-45]().

### 3. Structural Integrity
The `validate_structure.py` script enforces a 1:1 mapping between implementation files in `src/verl_vla` and their corresponding test files in `tests/` to maintain high coverage and discoverability [.pre-commit-config.yaml:33-38]().

### 4. Commit Message Standards
The `scripts/check_commit_message.py` utility enforces a strict format for commit titles: `[module] type: description`. It validates that the `type` is one of `ALLOWED_TYPES` (feat, fix, refactor, chore, test) and the `module` belongs to the `ALLOWED_MODULES` set (e.g., `cfg`, `ci`, `model`, `worker`) [scripts/check_commit_message.py:21-40]().

### Sources:
* `tests/special_sanity/check_wheel.py` [20-60]()
* `.pre-commit-config.yaml` [27-51]()
* `pyproject.toml` [30-41]()
* `scripts/check_commit_message.py` [21-100]()

---

## CI Workflows

The repository uses GitHub Actions to automate validation across different stages of the development lifecycle.

### Workflow: Sanity CI
The `sanity.yml` workflow runs on every push and pull request targeting the `main` branch. It performs the following steps:
1.  **Environment Setup**: Installs `pytest`, `build`, and `twine` [.github/workflows/sanity.yml:38-42]().
2.  **Sanity Execution**: Runs all tests in `tests/special_sanity` using `pytest` [.github/workflows/sanity.yml:44-45]().
3.  **Distribution Check**: Builds the wheel and runs `twine check` [.github/workflows/sanity.yml:47-50]().
4.  **Smoke Test**: Installs the generated wheel in a clean virtual environment and executes `check_wheel.py` [.github/workflows/sanity.yml:52-58]().

### Workflow: Pre-commit
Managed via `.pre-commit-config.yaml`, this workflow enforces:
*   **Linting**: Using `ruff` for code style and `mypy` for type checking [.pre-commit-config.yaml:6-18]().
*   **Commit Messages**: Validated by `scripts/check_commit_message.py` during the `commit-msg` stage [.pre-commit-config.yaml:21-26]().
*   **License Check**: Ensures every file contains the Apache-2.0 license header [.pre-commit-config.yaml:27-31]().
*   **Compilation**: Ensures all tracked Python files are syntactically valid via `scripts/compile_tracked_python.py` [.pre-commit-config.yaml:46-50]().

### Sources:
* `.github/workflows/sanity.yml` [1-59]()
* `.pre-commit-config.yaml` [1-51]()
* `pyproject.toml` [59-107]()

---

## Technical Implementation: Data Flow and Logic

### Commit Validation Flow
The commit validation logic ensures that developers maintain a clean and searchable history by restricting the scope and type of changes.

**Commit Message Validation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Dev["Developer writes '[sac] feat: add replay sampling'"]
    end

    subgraph "Code Entity Space"
        Script["scripts/check_commit_message.py"]
        Pattern["_TITLE_PATTERN"]
        ModSet["ALLOWED_MODULES"]
        TypeSet["ALLOWED_TYPES"]
        Hook[".pre-commit-config.yaml: check-commit-message"]
    end

    Dev -- "git commit" --> Hook
    Hook -- "executes" --> Script
    Script -- "regex match" --> Pattern
    Pattern -- "extract 'sac'" --> ModSet
    Pattern -- "extract 'feat'" --> TypeSet
    ModSet -- "reject (not in list)" --> Error["Validation Error"]
    TypeSet -- "accept" --> Logic["Check casing/length"]
```
### Sources:
* `scripts/check_commit_message.py` [21-46]()
* `tests/special_sanity/test_check_commit_message.py` [84-102]()

### Weight Synchronization Testing
Functional tests for the rollout worker, such as `test_weight_sync.py`, verify that `HFRollout.update_weights` correctly maps FSDP-wrapped parameter names to local model parameters while ignoring irrelevant tensors.

**Weight Update Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Source["SimpleModel (Source)"]
        Target["SimpleModel (Target)"]
        HFRollout["verl_vla.workers.rollout.hf_rollout.HFRollout"]
        IterWeights["iter_weights() generator"]
        UpdateFunc["HFRollout.update_weights"]
    end

    Source -- "state_dict()" --> IterWeights
    IterWeights -- "Yields '_fsdp_wrapped_module.linear1.weight'" --> UpdateFunc
    UpdateFunc -- "Map to target.linear1.weight" --> Target
    Target -- "torch.testing.assert_close" --> FinalCheck["Verified Sync"]
```
### Sources:
* `tests/workers/rollout/test_weight_sync.py` [23-50]()

---

## Running Tests Locally

To execute the test suite locally, ensure you have installed the package in editable mode with test dependencies.

### Installation
```bash
pip install -e ".[libero,pi0]"
pip install pytest build twine
```

### Running Specific Suites
*   **Run Sanity Tests**:
    ```bash
    pytest tests/special_sanity
    ```
*   **Run Worker Tests**:
    ```bash
    pytest tests/workers
    ```
*   **Validate a Commit Message Manually**:
    ```bash
    python3 scripts/check_commit_message.py --title "[model] feat: add new adapter"
    ```

### Manual Wheel Verification
You can manually trigger the distribution smoke test used in CI:
```bash
python -m build
python tests/special_sanity/check_wheel.py
```

### Sources:
* `.github/workflows/sanity.yml` [38-59]()
* `pyproject.toml` [40-55]()
* `scripts/check_commit_message.py` [103-123]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/troubleshooting/distributed-execution/index.md](docs/troubleshooting/distributed-execution/index.md)
- [docs/troubleshooting/distributed-execution/ray-over-ssh.md](docs/troubleshooting/distributed-execution/ray-over-ssh.md)
- [docs/troubleshooting/index.md](docs/troubleshooting/index.md)
- [docs/troubleshooting/simulators/index.md](docs/troubleshooting/simulators/index.md)
- [docs/troubleshooting/simulators/libero/index.md](docs/troubleshooting/simulators/libero/index.md)
- [docs/troubleshooting/teleoperation-devices/index.md](docs/troubleshooting/teleoperation-devices/index.md)
- [scripts/patch_robosuite_egl.py](scripts/patch_robosuite_egl.py)

</details>



This page provides technical solutions for common issues encountered when deploying `verl-vla` in distributed environments, using specific simulator backends, or managing teleoperation devices. It covers simulator rendering misalignments, complex Ray cluster connectivity over SSH, and environment-specific patches.

## Simulator Rendering Issues

### LIBERO: EGL Device Misalignment
On multi-GPU systems, the LIBERO simulator (which uses `robosuite` and MuJoCo) may initialize its EGL rendering context on a physical GPU that does not match the one specified by `CUDA_VISIBLE_DEVICES` [docs/troubleshooting/simulators/libero/index.md:7-12](). This can cause simulator workers to overlap with model workers even when Ray places them in separate GPU resource pools [docs/troubleshooting/simulators/libero/index.md:10-12]().

#### Cause
`robosuite 1.4.0` treats the integer in `CUDA_VISIBLE_DEVICES` as a direct index into the list returned by `eglQueryDevicesEXT()`. However, CUDA and EGL maintain independent device enumerations, meaning index `2` in CUDA might refer to a different physical card than index `2` in EGL [docs/troubleshooting/simulators/libero/index.md:16-20]().

#### Solution: `patch_robosuite_egl.py`
The codebase provides a patching utility, `scripts/patch_robosuite_egl.py`, which modifies `robosuite` to query `EGL_CUDA_DEVICE_NV` (0x323A) to ensure the EGL device matches the process-local CUDA ordinal [scripts/patch_robosuite_egl.py:71-85]().

**Implementation Detail:**
The patch replaces the original `create_initialized_egl_device_display` function [scripts/patch_robosuite_egl.py:31-61]() with a version that uses `_egl_query_device_attrib` to map CUDA IDs to EGL devices [scripts/patch_robosuite_egl.py:79-114]().

**Applying the Patch:**
```bash
# Apply the patch
python scripts/patch_robosuite_egl.py

# Verify the patch is active
python scripts/patch_robosuite_egl.py --check
```
[docs/troubleshooting/simulators/libero/index.md:25-38]()

**Sources:**
- [docs/troubleshooting/simulators/libero/index.md:1-77]()
- [scripts/patch_robosuite_egl.py:1-190]()

---

## Distributed Execution Issues

### Ray over SSH
In scenarios where a cloud machine (GPU head) only exposes SSH and must connect to a local robot machine (environment worker), standard Ray networking may fail due to dynamic port assignments [docs/troubleshooting/distributed-execution/ray-over-ssh.md:3-6]().

#### Connectivity Architecture
The system uses a single SSH connection managed by `autossh` with multiple `-L` (local forward) and `-R` (remote forward) channels to tunnel Ray traffic without requiring a VPN or TAP device [docs/troubleshooting/distributed-execution/ray-over-ssh.md:3-8]().

**Port Mapping Strategy:**
| Node | Ray Service Ports | Worker Port Range |
| :--- | :--- | :--- |
| **Cloud (Head)** | `26379`, `28076-28082` | `28100-28163` |
| **Local (Worker)** | `29076-29081` | `29100-29115` |
[docs/troubleshooting/distributed-execution/ray-over-ssh.md:31-34]()

#### Ray-over-SSH Data Flow
The diagram below illustrates how `ray start` arguments and SSH forwards are synchronized to allow bidirectional communication between the Cloud Head and the Local Robot Worker.

**Ray SSH Tunneling Topology**
```mermaid
graph TD
    subgraph "Cloud_Machine_(127.77.0.1)"
        A["Ray_Head_(GCS_26379)"]
        B["Cloud_Workers_(28100-28163)"]
        C["SSHD_(GatewayPorts)"]
    end

    subgraph "Local_Robot_Machine_(127.0.0.2)"
        D["Ray_Worker_(Resource:_'piper')"]
        E["SSH_Client_(-L_&_-R)"]
    end

    E -- "SSH_Tunnel_(Port_22)" --> C
    D -- "Connects_to_127.77.0.1:26379" --> E
    E -- "Forwards_to_Cloud_GCS" --> A
    A -- "Connects_to_127.0.0.2:29100" --> C
    C -- "Reverse_Forwards_to_Local" --> D
```
**Sources:**
- [docs/troubleshooting/distributed-execution/ray-over-ssh.md:15-55]()

#### Troubleshooting Checklist
1.  **GatewayPorts:** Ensure the cloud SSH server has `GatewayPorts clientspecified` enabled in `sshd_config` to allow reverse forwards to bind to `127.0.0.2` [docs/troubleshooting/distributed-execution/ray-over-ssh.md:66-67]().
2.  **Version Parity:** Python and Ray versions must be identical on both nodes [docs/troubleshooting/distributed-execution/ray-over-ssh.md:68-69]().
3.  **Driver Advertisement:** When launching the workflow from the cloud, the driver must advertise the tunneled address using `+ray_kwargs.ray_init._node_ip_address=127.77.0.1` [docs/troubleshooting/distributed-execution/ray-over-ssh.md:161-165]().

**Sources:**
- [docs/troubleshooting/distributed-execution/ray-over-ssh.md:61-184]()

---

## Placement Group Failures

If workers remain in `PENDING` state despite nodes being visible in `ray status`, it is typically a resource mismatch between the `TrainCluster` configuration and the physical hardware.

### Common Placement Mismatches
1.  **Resource Labels:** If a workflow specifies `cluster.resource.env.resource_label=piper`, but no node was started with `--resources='{"piper":1}'`, the EnvWorker will never schedule [docs/troubleshooting/distributed-execution/ray-over-ssh.md:127-128]().
2.  **GPU Availability:** Ensure the `num_gpus` requested in `ray start` matches the `cluster.resource.model.n_gpus` in the Hydra configuration [docs/troubleshooting/distributed-execution/ray-over-ssh.md:175-176]().

### Code-to-System Mapping
The following diagram maps the Hydra configuration keys to the Ray runtime entities they control.

**Config to Ray Resource Mapping**
```mermaid
graph LR
    subgraph "Hydra_Config_(cluster.resource)"
        CONF_MODEL["model.resource_label"]
        CONF_ENV["env.resource_label"]
        CONF_CONTROLLER["controller_label"]
    end

    subgraph "Ray_Runtime_(ray_start)"
        RAY_GPU_NODE["Node_--resources='{cloud:1}'"]
        RAY_ENV_NODE["Node_--resources='{piper:1}'"]
    end

    CONF_MODEL -.->|"Places_Model_Workers"| RAY_GPU_NODE
    CONF_CONTROLLER -.->|"Places_Driver/Trainer"| RAY_GPU_NODE
    CONF_ENV -.->|"Places_EnvWorkers"| RAY_ENV_NODE
```
**Sources:**
- [docs/troubleshooting/distributed-execution/ray-over-ssh.md:93-94]()
- [docs/troubleshooting/distributed-execution/ray-over-ssh.md:127-128]()
- [docs/troubleshooting/distributed-execution/ray-over-ssh.md:162-165]()

---

## Teleoperation Device Issues

### USB XR for High-Latency Networks
When Wi-Fi latency makes WebXR control intermittent, Android Debug Bridge (ADB) can tunnel the WebXR connection over USB [docs/troubleshooting/teleoperation-devices/index.md:5-7]().

**Setup Steps:**
1.  **Enable Debugging:** Enable USB debugging on the headset and connect via USB [docs/troubleshooting/teleoperation-devices/index.md:20-21]().
2.  **Reverse Forwarding:** Use `adb reverse` to map the headset's localhost port to the computer's teleop server port [docs/troubleshooting/teleoperation-devices/index.md:32]().
3.  **Verification:** Confirm the mapping with `adb reverse --list` [docs/troubleshooting/teleoperation-devices/index.md:39]().

**Sources:**
- [docs/troubleshooting/teleoperation-devices/index.md:1-56]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [src/verl_vla/envs/action_executor.py](src/verl_vla/envs/action_executor.py)
- [src/verl_vla/envs/base.py](src/verl_vla/envs/base.py)
- [src/verl_vla/models/__init__.py](src/verl_vla/models/__init__.py)
- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/models/gr00t_n1d6/trainable_model.py](src/verl_vla/models/gr00t_n1d6/trainable_model.py)
- [src/verl_vla/models/pi0_torch/adapter_config.py](src/verl_vla/models/pi0_torch/adapter_config.py)
- [src/verl_vla/models/pi0_torch/critic/__init__.py](src/verl_vla/models/pi0_torch/critic/__init__.py)
- [src/verl_vla/models/pi0_torch/critic/critic_cnn.py](src/verl_vla/models/pi0_torch/critic/critic_cnn.py)
- [src/verl_vla/models/pi0_torch/trainable_model.py](src/verl_vla/models/pi0_torch/trainable_model.py)
- [src/verl_vla/teleop/__init__.py](src/verl_vla/teleop/__init__.py)
- [src/verl_vla/teleop/config.py](src/verl_vla/teleop/config.py)
- [src/verl_vla/teleop/devices/__init__.py](src/verl_vla/teleop/devices/__init__.py)
- [src/verl_vla/teleop/obs_server/html/index.html](src/verl_vla/teleop/obs_server/html/index.html)
- [src/verl_vla/teleop/obs_server/html/xr_renderer.js](src/verl_vla/teleop/obs_server/html/xr_renderer.js)
- [src/verl_vla/teleop/obs_server/server.py](src/verl_vla/teleop/obs_server/server.py)
- [src/verl_vla/teleop/obs_server/teleop_server.py](src/verl_vla/teleop/obs_server/teleop_server.py)
- [src/verl_vla/teleop/strategies/__init__.py](src/verl_vla/teleop/strategies/__init__.py)
- [src/verl_vla/teleop/strategies/registry.py](src/verl_vla/teleop/strategies/registry.py)
- [src/verl_vla/teleop/strategies/xr_controller_arena.py](src/verl_vla/teleop/strategies/xr_controller_arena.py)
- [src/verl_vla/teleop/teleop_controller.py](src/verl_vla/teleop/teleop_controller.py)
- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/trainer/fpo/fpo_ray_trainer.py](src/verl_vla/trainer/fpo/fpo_ray_trainer.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/fsdp/fsdp_utils.py](src/verl_vla/workers/engine/fsdp/fsdp_utils.py)
- [src/verl_vla/workers/engine/fsdp/vla_impl.py](src/verl_vla/workers/engine/fsdp/vla_impl.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workers/env/config.py](src/verl_vla/workers/env/config.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/config/env/env.yaml](src/verl_vla/workflows/config/env/env.yaml)
- [src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml](src/verl_vla/workflows/config/model/adapter/dsrl/default.yaml)
- [src/verl_vla/workflows/config/model/adapter/pi0.yaml](src/verl_vla/workflows/config/model/adapter/pi0.yaml)
- [src/verl_vla/workflows/config/model/hf_model.yaml](src/verl_vla/workflows/config/model/hf_model.yaml)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)
- [tests/envs/test_action_executor.py](tests/envs/test_action_executor.py)
- [tests/envs/test_base_env_teleop_recording.py](tests/envs/test_base_env_teleop_recording.py)
- [tests/envs/test_recorder_mode.py](tests/envs/test_recorder_mode.py)
- [tests/models/pi0_torch/test_dsrl_cnn_critic.py](tests/models/pi0_torch/test_dsrl_cnn_critic.py)
- [tests/models/test_dsrl_noise_actor.py](tests/models/test_dsrl_noise_actor.py)
- [tests/models/test_lora.py](tests/models/test_lora.py)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific concepts used within the `verl-vla` codebase. It serves as a bridge between high-level robotics/RL terminology and the specific implementations in the source code.

## Core System Entities

### TrainCluster
The central abstraction for managing distributed resources. It organizes workers into functional groups (actor, rollout, environment) regardless of their physical location.
*   **Implementation**: Manages the lifecycle of Ray-based worker groups and provides a unified API for training workflows to interact with distributed components.
*   **Key Methods**: `rollout()`, `train()`, `update_weights()`, `save_checkpoint()`.
*   **Sources**: [src/verl_vla/trainer/sac/sac_ray_trainer.py:27-27](), [README.md:37-44]()

### Workflow
A high-level script or class that defines the sequence of operations for a specific post-training task (e.g., SFT, SAC, RECAP). Workflows orchestrate data movement between the `TrainCluster` and `Trainer`.
*   **Sources**: [README.md:30-35]()

### DataProto
The primary data container used for communication between workers. It encapsulates tensors, non-tensor data (like text strings), and metadata (like global steps).
*   **Implementation**: A specialized data structure for VLA-specific fields such as `obs.image` and `info.success_mask`.
*   **Key Functions**: `dataloader_batch_to_dataproto`, `get_dataproto_from_prefix`, `slice_dataproto_batch`.
*   **Sources**: [src/verl_vla/utils/data.py:17-17](), [src/verl_vla/utils/data.py:114-133](), [src/verl_vla/utils/data.py:136-151]()

## Training & Reinforcement Learning

### ACP (Advantage-Conditioned Prompting)
A technique used in the RECAP workflow where task descriptions are augmented with advantage tags (e.g., "Advantage: positive") to condition the policy on high-reward outcomes during SFT.
*   **Implementation**: Managed by `SFTTrainingWorker._apply_acp_prompt_tags`.
*   **Sources**: [src/verl_vla/workers/engine/sft/training_worker.py:77-95](), [src/verl_vla/workers/config/actor.py:163-175]()

### DSRL (Decoupled Steering Reinforcement Learning)
A method for fine-tuning large VLA models by freezing the base policy and training a lightweight "steering" actor that modifies the initial noise or latent representations.
*   **Implementation**: Defined in `DSRLSteering` and integrated into model adapters like `PI0TrainableModel`.
*   **Sources**: [src/verl_vla/models/pi0_torch/trainable_model.py:34-34](), [src/verl_vla/models/pi0_torch/trainable_model.py:152-159]()

### RLPD (Reinforcement Learning from Prior Data)
A strategy to accelerate RL training by pre-filling the replay buffer with offline demonstration data and sampling a balanced ratio of online and offline transitions.
*   **Implementation**: Handled by `iter_rlpd_replay_prefill_batches` and `SACTrainingWorker._sample_rlpd_batch`.
*   **Sources**: [src/verl_vla/trainer/sac/sac_ray_trainer.py:33-36](), [src/verl_vla/workers/engine/sac/training_worker.py:131-155]()

### SACReplayPool
A task-aware replay buffer that stores transitions for off-policy RL. It maintains separate pools for "positive" (successful) and "negative" (failed) trajectories.
*   **Implementation**: `SACReplayPool` supports per-task sampling and persistence to disk.
*   **Sources**: [src/verl_vla/workers/engine/sac/training_worker.py:30-30](), [src/verl_vla/workers/engine/sac/training_worker.py:65-73]()

### FPO (Flow-Matching Policy Optimization)
A reinforcement learning algorithm for flow-matching policies that applies a clipped PPO-style surrogate objective to the conditional flow matching (CFM) loss.
*   **Implementation**: Managed by `FPOTrainingWorker`.
*   **Sources**: [src/verl_vla/workers/engine/engine_workers.py:35-37](), [src/verl_vla/workers/config/actor.py:177-192]()

## Environment & Interaction

### Action Chunking
The practice of predicting and executing a sequence of $T$ future actions instead of a single step. This is crucial for temporal consistency in VLA models.
*   **Implementation**: `BaseEnv.step` accepts actions of shape `[B, T, D]` and executes them via an `ActionExecutor`.
*   **Sources**: [src/verl_vla/envs/base.py:98-115](), [src/verl_vla/envs/base.py:28-33]()

### TeleopController
Manages the real-time interaction between human input devices and the environment. It handles intervention logic, allowing a human to override policy actions.
*   **Implementation**: Uses `InterventionStrategyBase` to decide when and how to apply human control.
*   **Sources**: [src/verl_vla/teleop/teleop_controller.py:33-67](), [src/verl_vla/teleop/teleop_controller.py:117-124]()

### ActionExecutor
A utility class that manages the execution of action chunks within the environment, supporting both serial and asynchronous execution.
*   **Implementation**: `SerialActionExecutor` and `AsyncActionExecutor`.
*   **Sources**: [src/verl_vla/envs/action_executor.py:28-33](), [src/verl_vla/envs/base.py:94-94]()

## Mapping: Natural Language to Code Entities

### RL Training Pipeline
The following diagram maps RL concepts to the specific classes and functions that implement them in `verl-vla`.

Natural Language Space to Code Entity Space: RL Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Experience Replay"]
        B["Off-policy Update"]
        C["Demonstration Loading"]
        D["Advantage Tagging"]
    end

    subgraph "Code Entity Space"
        A --> E["SACReplayPool"]
        B --> F["SACTrainingWorker.update_sac_critic"]
        C --> G["iter_rlpd_replay_prefill_batches"]
        D --> H["SFTTrainingWorker._apply_acp_prompt_tags"]
    end

    E["SACReplayPool"] --- F
    G --- E
```
**Sources**: [src/verl_vla/workers/engine/sac/training_worker.py:30-30](), [src/verl_vla/trainer/sac/sac_ray_trainer.py:33-36](), [src/verl_vla/workers/engine/sft/training_worker.py:77-95]()

### Environment Loop
The following diagram maps interaction concepts to the specific entities in the environment system.

Natural Language Space to Code Entity Space: Interaction Loop
```mermaid
graph LR
    subgraph "Natural Language Space"
        I["Human Intervention"]
        J["Action Sequence"]
        K["Observation Publishing"]
    end

    subgraph "Code Entity Space"
        I --> L["TeleopController.is_intervening"]
        J --> M["BaseEnv.step (action [B, T, D])"]
        K --> N["TeleopServer.publish_obs"]
    end

    L --- M
    N --- L
```
**Sources**: [src/verl_vla/teleop/teleop_controller.py:111-115](), [src/verl_vla/envs/base.py:98-106](), [src/verl_vla/teleop/teleop_controller.py:93-109]()

## Technical Abbreviations

| Abbreviation | Full Term | Context in verl-vla |
| :--- | :--- | :--- |
| **VLA** | Vision-Language-Action | The class of models handled by the framework (e.g., PI0, ACT, GR00T). |
| **SFT** | Supervised Fine-Tuning | Implemented via `RobRaySFTTrainer` and `SFTTrainingWorker`. |
| **SAC** | Soft Actor-Critic | The primary RL algorithm, implemented in `SACTrainingWorker`. |
| **FSDP** | Fully Sharded Data Parallel | The engine used for distributed model training via `VLAFSDPEngine`. |
| **ESI** | Every Step Interaction | Checkpointing logic that considers interaction steps. |
| **DSRL** | Decoupled Steering RL | Specific steering mechanism for diffusion-based VLAs. |
| **FPO** | Flow-Matching Policy Optimization | RL algorithm for flow-matching models. |

**Sources**: [src/verl_vla/trainer/sac/sac_ray_trainer.py:75-75](), [src/verl_vla/workers/engine/sft/training_worker.py:27-27](), [src/verl_vla/workers/engine/engine_workers.py:40-40](), [src/verl_vla/models/pi0_torch/trainable_model.py:34-34]()