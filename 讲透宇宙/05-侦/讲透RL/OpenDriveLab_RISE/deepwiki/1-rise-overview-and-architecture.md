<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 1 RISE: Overview and Architecture · fetched 2026-11-13 -->

# RISE: Overview and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_preparation.md](docs/data_preparation.md)
- [docs/dynamics_model.md](docs/dynamics_model.md)
- [docs/installation.md](docs/installation.md)
- [docs/online_training.md](docs/online_training.md)
- [policy_and_value/policy_online/rlinf/config.py](policy_and_value/policy_online/rlinf/config.py)
- [policy_and_value/policy_online/rlinf/runners/__init__.py](policy_and_value/policy_online/rlinf/runners/__init__.py)

</details>



RISE is a comprehensive framework for robotic intelligence, integrating Vision-Language-Action (VLA) models with world models and reinforcement learning. The system is designed to handle the full lifecycle of robotic development: from data collection and offline imitation learning to online reinforcement learning in a world model and real-time deployment on hardware like the Agilex Piper robot.

## System Architecture

The RISE framework is composed of three primary subsystems that interact to create a closed-loop learning and execution pipeline:

1.  **Policy and Value Learning**: Handles offline training using imitation learning and value estimation. It leverages a VLA backbone (Pi0/Pi0.5) based on Gemma and SigLIP.
2.  **Dynamics Model (World Model)**: A spatio-temporal predictive model based on LTX-Video that simulates environment transitions, allowing for "imagined" rollouts during RL.
3.  **Online RL (RLinf)**: A distributed reinforcement learning infrastructure that fine-tunes policies using the world model as a simulator.

### High-Level Data Flow

The following diagram illustrates how the major code components interact across the Natural Language (Task), Vision (Observation), and Action spaces.

**Diagram: RISE System Component Interaction**
```mermaid
graph TD
    subgraph "Observation & Task Space"
        [TaskPrompt] --> [VLA_Policy]
        [CameraInput] --> [VLA_Policy]
    end

    subgraph "Policy & Value Subsystem"
        [VLA_Policy] -- "action_chunk" --> [ActionChunkBroker]
        [VLA_Policy] -- "features" --> [ValueModel]
    end

    subgraph "Online RL (RLinf) Subsystem"
        [ActorWorker] -- "updates" --> [VLA_Policy]
        [RolloutWorker] -- "queries" --> [DynamicsModel]
        [DynamicsModel] -- "next_obs" --> [RolloutWorker]
    end

    subgraph "Hardware Deployment"
        [ActionChunkBroker] -- "commands" --> [RosOperator]
        [RosOperator] -- "feedback" --> [CameraInput]
    end

    [VLA_Policy]:::code
    [ValueModel]:::code
    [ActorWorker]:::code
    [RolloutWorker]:::code
    [DynamicsModel]:::code
    [ActionChunkBroker]:::code
    [RosOperator]:::code

    classDef code font-family:monospace, stroke-width:2px;
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:38-43](), [docs/dynamics_model.md:153-154](), [docs/online_training.md:18-29]()

---

## Major Subsystems

### 1. Policy Models (Pi0 / VLA)
RISE utilizes the Pi0 and Pi0.5 architectures, which are Vision-Language-Action models. These models take image observations and natural language instructions as input to generate a sequence of actions (action chunking). The backbone typically consists of a SigLIP vision encoder and a Gemma-based transformer.

For details, see [Policy Models](#2).

**Sources:** [policy_and_value/policy_online/rlinf/config.py:195-208](), [docs/online_training.md:82-86]()

### 2. Dynamics and World Modeling
The dynamics model acts as a "learned simulator." Based on the LTX-Video architecture, it predicts future video frames conditioned on current observations and proposed actions. This allows the agent to train via reinforcement learning without needing a physical simulator or constant real-world interaction.

For details, see [Dynamics Model (World Model)](#5).

**Sources:** [docs/dynamics_model.md:80-96](), [docs/dynamics_model.md:153-167]()

### 3. Distributed RL Infrastructure (RLinf)
RISE uses the **RLinf** (Reinforcement Learning Infrastructure) to manage distributed training. It coordinates `ActorWorker` nodes for gradient updates and `RolloutWorker` nodes for generating trajectories. It supports various placement strategies (Partial Sharing, Complete Sharing, Complete Separation) to optimize GPU utilization.

For details, see [Online RL Training](#4).

**Sources:** [policy_and_value/policy_online/rlinf/config.py:30-43](), [docs/online_training.md:16-52]()

### 4. Hardware Deployment
The deployment module bridges the gap between the high-level policy and the low-level robot controllers. It uses a `RosOperator` to communicate with the robot's hardware and an `ActionChunkBroker` to manage the temporal execution of predicted action sequences.

For details, see [Deployment on Piper Robot](#6).

**Sources:** [docs/installation.md:26-32](), [docs/online_training.md:101-114]()

---

## Code Entity Map

The following table maps conceptual system roles to their primary implementations in the codebase.

| System Role | Code Entity / Path | Purpose |
| :--- | :--- | :--- |
| **Distributed Scheduler** | `rlinf.scheduler.cluster.Cluster` | Manages GPU allocation and worker placement. |
| **Model Configurator** | `rlinf.config.build_config` | Validates and builds configurations for training/rollout. |
| **Vision Backbone** | `SigLIP` / `PaliGemma` | Processes visual observations into latent tokens. |
| **Data Format** | `LeRobot` | Standardized format for robotic trajectories and videos. |
| **Action Handling** | `ActionChunkBroker` | Handles the buffering and execution of action sequences. |

**Sources:** [policy_and_value/policy_online/rlinf/config.py:29-44](), [docs/data_preparation.md:1-16]()

---

## Child Pages

For more detailed information on specific parts of the RISE framework, please refer to the following pages:

*   **[Getting Started: Installation and Data Preparation](#1.1)**: Step-by-step guide for setting up the environment, installing dependencies, and preparing LeRobot-format datasets for training.
*   **[Repository Structure and Key Concepts](#1.2)**: Map of the top-level directories (`policy_and_value`, `dynamics`, `deploy`), explanation of core concepts like action chunking, VLA, world models, and the RL training loop.

---

