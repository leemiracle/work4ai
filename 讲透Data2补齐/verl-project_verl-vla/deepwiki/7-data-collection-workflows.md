<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 7 Data Collection Workflows · fetched 2026-11-22 -->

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

