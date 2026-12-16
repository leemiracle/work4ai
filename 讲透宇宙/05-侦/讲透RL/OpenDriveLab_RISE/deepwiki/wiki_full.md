# Page: RISE: Overview and Architecture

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

# Page: Getting Started: Installation and Data Preparation

# Getting Started: Installation and Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/packages/openpi-client/pyproject.toml](deploy/packages/openpi-client/pyproject.toml)
- [deploy/requirements.txt](deploy/requirements.txt)
- [docs/data_preparation.md](docs/data_preparation.md)
- [docs/dynamics_model.md](docs/dynamics_model.md)
- [docs/installation.md](docs/installation.md)
- [dynamics/dynamics_model/__init__.py](dynamics/dynamics_model/__init__.py)
- [dynamics/dynamics_model/requirements.txt](dynamics/dynamics_model/requirements.txt)
- [dynamics/dynamics_model/setup.py](dynamics/dynamics_model/setup.py)
- [dynamics/setup.py](dynamics/setup.py)
- [policy_and_value/policy_offline_and_value/mini_lerobot/pyproject.toml](policy_and_value/policy_offline_and_value/mini_lerobot/pyproject.toml)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/pyproject.toml](policy_and_value/policy_offline_and_value/packages/openpi-client/pyproject.toml)
- [policy_and_value/policy_offline_and_value/pyproject.toml](policy_and_value/policy_offline_and_value/pyproject.toml)
- [policy_and_value/policy_offline_and_value/scripts/docker/compose.yml](policy_and_value/policy_offline_and_value/scripts/docker/compose.yml)
- [policy_and_value/policy_offline_and_value/scripts/docker/install_docker_ubuntu22.sh](policy_and_value/policy_offline_and_value/scripts/docker/install_docker_ubuntu22.sh)
- [policy_and_value/policy_offline_and_value/scripts/docker/install_nvidia_container_toolkit.sh](policy_and_value/policy_offline_and_value/scripts/docker/install_nvidia_container_toolkit.sh)
- [policy_and_value/policy_offline_and_value/scripts/docker/serve_policy.Dockerfile](policy_and_value/policy_offline_and_value/scripts/docker/serve_policy.Dockerfile)

</details>



This page provides a comprehensive guide for setting up the RISE (Robotic Intelligence with Self-Evolved World Models) environment, installing the necessary software dependencies for policy and dynamics training, and preparing robotic datasets in the required LeRobot format.

## Environment Setup

The RISE framework utilizes a split environment strategy to manage different hardware requirements for training and real-time deployment. Training typically requires a JAX/PyTorch environment with high-performance GPU support, while deployment interfaces with hardware-specific SDKs.

### Training Environment Installation
The core training environment is managed via Conda and utilizes `uv` for fast dependency resolution in specific sub-modules.

1. **Create Conda Environment**:
   Initialize a dedicated environment with Python 3.11 [docs/installation.md:8-9]().
   ```bash
   conda create -n rise_training python=3.11.14 -y
   conda activate rise_training
   ```

2. **Run Installation Script**:
   Execute the top-level installation script to configure core dependencies [docs/installation.md:11-12]().
   ```bash
   cd /path/to/RISE
   bash install.sh
   ```

### Dependency Management
RISE is divided into several sub-packages with specific requirements:
*   **Policy & Value Learning**: Uses `pyproject.toml` with dependencies like `jax`, `flax`, `lerobot`, and `openpi-client` [policy_and_value/policy_offline_and_value/pyproject.toml:6-38]().
*   **Dynamics Model**: Requires `diffusers`, `accelerate`, and `deepspeed` for flow-matching video generation [dynamics/dynamics_model/requirements.txt:26-35]().
*   **Deployment**: Depends on `piper-sdk`, `rospkg`, and `websockets` for robot I/O [deploy/requirements.txt:57-95]().

### Visualizing Installation Space
The following diagram maps the installation requirements to the code entities and modules they support.

**System Installation to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Policy_Training_Env"]
        B["Dynamics_Model_Env"]
        C["Robot_Deployment_Env"]
    end

    subgraph "Code_Entity_Space"
        A --> D["policy_offline_and_value/pyproject.toml"]
        B --> E["dynamics/dynamics_model/requirements.txt"]
        C --> F["deploy/requirements.txt"]
        
        D --> D1["jax/flax"]
        D --> D2["lerobot"]
        
        E --> E1["diffusers"]
        E --> E2["deepspeed"]
        
        F --> F1["piper-sdk"]
        F --> F2["websockets"]
    end
```
Sources: [policy_and_value/policy_offline_and_value/pyproject.toml:6-38](), [dynamics/dynamics_model/requirements.txt:1-39](), [deploy/requirements.txt:1-97]()

---

## Data Preparation: LeRobot Format

RISE standardizes all robotic data into the **LeRobot format**. This format organizes episodes into Parquet files for telemetry (actions, states) and MP4 files for visual observations.

### Expected Dataset Layout
The training pipeline expects the following directory structure [docs/data_preparation.md:7-16]():
```text
<dataset_name>/
├── data/
│   └── chunk-000/
│       ├── episode_000000.parquet
│       └── ...
├── meta/
│   ├── info.json              # Dataset metadata
│   ├── episodes.jsonl         # Index of episodes
│   ├── episodes_stats.jsonl   # Normalization statistics
│   └── tasks.jsonl            # Language instructions
└── videos/
    └── chunk-000/
        └── episode_000000_video.mp4
```

### Converting Raw HDF5 Data
For data collected using the Piper robot (typically stored as HDF5), RISE provides a conversion utility [docs/installation.md:31-42]().

**Execution Command**:
```bash
cd policy_and_value/policy_offline_and_value
python examples/aloha_real/convert_to_lerobot.py \
  --data-dir /path/to/raw_dataset \
  --repo-ids aloha_mobile_dummy \
  --prompt "Pick up the block" \
  --save-dir /path/to/lerobot_output_root \
  --save_repoid my_dataset
```

### Video Preprocessing for Dynamics
The dynamics model (world model) requires specific video resolutions (typically `256x192`) for optimal performance [docs/dynamics_model:23]().

The `preprocess.sh` script automates this using `ffmpeg`, creating a `videos_small` directory while preserving the LeRobot structure [docs/dynamics_model:55-62]().

**Usage**:
```bash
cd dynamics/dynamics_model
./preprocess.sh <dataset_name>
```

---

## Model Checkpoints and Assets

Before training or inference, specific pre-trained backbones must be acquired.

### Dynamics Model Assets
The dynamics model is built upon the LTX-Video architecture. Required components include the Text Encoder, Tokenizer, and VAE [docs/dynamics_model:80-86]().

*   **Download Script**: `dynamics/dynamics_model/download.sh`
*   **Components**:
    1.  **Text Encoder**: For processing language prompts.
    2.  **Tokenizer**: T5-based tokenizer.
    3.  **VAE**: For encoding/decoding video latents.
    4.  **Pre-trained Dynamics**: Weights trained on Galaxea and AgiBot datasets [docs/dynamics_model:94]().

### Action Normalization
For fine-tuning on new tasks, you must compute action normalization statistics to ensure the model's action head operates within a standard range [docs/dynamics_model:132-136]().

```bash
python norm.py --datasets <your_dataset> --save-config data/utils/action_norm.json
```

---

## Data Flow Architecture

The following diagram illustrates the data flow from raw robot collection to the processed format consumed by the training scripts.

**Data Preparation Pipeline**
```mermaid
graph LR
    subgraph "Raw_Data_Collection"
        HDF5["HDF5_Logs"]
        RAW_VID["Raw_MP4"]
    end

    subgraph "Conversion_Logic"
        CONV["convert_to_lerobot.py"]
        PRE["preprocess.sh"]
    end

    subgraph "LeRobot_Standard"
        PARQ["episode_*.parquet"]
        VID_S["videos_small/"]
        META["meta/info.json"]
    end

    subgraph "Training_Entrypoints"
        POL["train_pytorch.py"]
        DYN["train_task_centric.sh"]
    end

    HDF5 --> CONV
    RAW_VID --> CONV
    CONV --> PARQ
    CONV --> META
    CONV --> RAW_VID
    RAW_VID --> PRE
    PRE --> VID_S
    
    PARQ --> POL
    VID_S --> DYN
    META --> POL
    META --> DYN
```

Sources: [docs/installation.md:23-32](), [docs/dynamics_model:53-73](), [docs/data_preparation.md:18-26](), [policy_and_value/policy_offline_and_value/examples/aloha_real/convert_to_lerobot.py:1-42]()

---

# Page: Repository Structure and Key Concepts

# Repository Structure and Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/rlinf/config.py](policy_and_value/policy_online/rlinf/config.py)
- [policy_and_value/policy_online/rlinf/envs/__init__.py](policy_and_value/policy_online/rlinf/envs/__init__.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/__init__.py](policy_and_value/policy_online/rlinf/hybrid_engines/__init__.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/__init__.py](policy_and_value/policy_online/rlinf/hybrid_engines/megatron/__init__.py)
- [policy_and_value/policy_online/rlinf/runners/__init__.py](policy_and_value/policy_online/rlinf/runners/__init__.py)
- [policy_and_value/policy_online/rlinf/utils/__init__.py](policy_and_value/policy_online/rlinf/utils/__init__.py)
- [policy_and_value/policy_online/rlinf/workers/__init__.py](policy_and_value/policy_online/rlinf/workers/__init__.py)
- [policy_and_value/policy_online/toolkits/__init__.py](policy_and_value/policy_online/toolkits/__init__.py)

</details>



This page provides a technical map of the RISE repository and explains the core architectural concepts that enable large-scale Reinforcement Learning (RL) for embodied AI. The framework is designed to bridge high-level Vision-Language-Action (VLA) models with real-world robotic execution and world-model-based simulation.

## Repository Map

The RISE codebase is organized into three primary functional domains: policy learning, dynamics modeling, and physical deployment.

| Directory | Description | Key Components |
| :--- | :--- | :--- |
| `policy_and_value/` | Contains logic for both offline imitation learning and online RL training. | `openpi` (VLA architecture), `rlinf` (RL framework), `train.py`. |
| `dynamics/` | Implements the world model used for synthetic rollouts and reward calculation. | `LTXVideoTransformer3DModel`, `flow_matching` training, `Action Expert`. |
| `deploy/` | Hardware-specific implementation for the Agilex Piper robot. | `piper_deploy.py`, `RosOperator`, `HDF5` recording utilities. |

### Core Subsystems and Data Flow

The following diagram illustrates how these directories interact during the online RL training loop, specifically showing the transition from "Natural Language/Vision Space" to "Action Space."

**RISE System Data Flow**
```mermaid
graph TD
    subgraph "Observation Space"
        A["Image/Video Input"]
        B["Natural Language Instruction"]
    end

    subgraph "policy_and_value/rlinf"
        C["Actor Worker (Megatron/FSDP)"]
        D["Rollout Worker (vLLM/SGLang)"]
    end

    subgraph "dynamics/"
        E["LTXVideoTransformer3DModel"]
        F["RewardModel"]
    end

    subgraph "deploy/"
        G["RosOperator"]
        H["ActionChunkBroker"]
    end

    A & B --> D
    D -->|"Sample Trajectories"| C
    D -->|"State Transitions"| E
    E -->|"Predicted Frames"| F
    F -->|"Rewards"| C
    C -->|"Policy Update"| D
    D -->|"Action Chunks"| H
    H --> G
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:38-43](), [policy_and_value/policy_online/rlinf/config.py:151-192]()

---

## Key Concepts

### 1. Vision-Language-Action (VLA) Models
RISE utilizes VLA models (specifically the `openpi` architecture) which treat robotic control as a sequence modeling task. These models take vision and language as a "prefix" and generate actions as a "suffix."
*   **Backbone:** Uses `PaliGemma` or `Gemma` transformers with `SigLIP` vision encoders.
*   **Action Head:** Implements diffusion-based or MLP-based action generation.
*   **Implementation:** The system supports multiple training backends including `megatron` and `fsdp` [policy_and_value/policy_online/rlinf/config.py:43]().

### 2. Action Chunking and Brokering
To ensure smooth robot motion and handle inference latency, RISE employs **Action Chunking**. Instead of predicting a single next step, the model predicts a sequence (chunk) of future actions.
*   **ActionChunkBroker:** Manages the temporal smoothing and overlapping of action chunks during deployment.
*   **StreamActionBuffer:** A utility in `deploy/` that ensures the robot receives a continuous stream of commands even if the VLA inference takes longer than a single control cycle.

### 3. World Models (Dynamics)
The `dynamics` directory contains a world model based on the `LTX-Video` architecture. This model serves two purposes:
*   **Synthetic Rollouts:** Generating future video frames based on current observations and proposed actions.
*   **Reward Computation:** The `RewardModel` analyzes predicted frames to determine if a task (defined in language) is being successfully executed [policy_and_value/policy_online/rlinf/config.py:186-190]().

### 4. Online RL Training Loop (RLinf)
The `rlinf` (RL Inference & Training) framework is the engine for online improvement. It separates the workload into specialized workers:
*   **Actor Workers:** Responsible for policy updates using algorithms like PPO or GRPO. They handle the heavy gradient computation using `Megatron` or `FSDP` [policy_and_value/policy_online/rlinf/config.py:43]().
*   **Rollout Workers:** Optimized for high-throughput inference using backends like `vLLM` or `SGLang` [policy_and_value/policy_online/rlinf/config.py:41](). They interact with the `RoborlEnv` to collect experience.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        direction TB
        L1["Policy Optimization"]
        L2["Environment Simulation"]
        L3["Action Generation"]
        L4["Hardware I/O"]
    end

    subgraph "Code Entity Space (rlinf & deploy)"
        direction TB
        E1["Actor (rlinf.workers)"]
        E2["RoborlEnv (rlinf.envs)"]
        E3["Rollout (vllm/sglang)"]
        E4["RosOperator (deploy)"]
    end

    L1 -.-> E1
    L2 -.-> E2
    L3 -.-> E3
    L4 -.-> E4
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:38-43](), [policy_and_value/policy_online/rlinf/config.py:151-172]()

---

## Configuration and Placement
The system uses a centralized configuration system in `rlinf/config.py` to manage distributed resources.

*   **ModelParallelComponentPlacement:** Defines how model shards are distributed across the cluster using `PlacementMode` [policy_and_value/policy_online/rlinf/config.py:29-30]().
*   **Activation Functions:** Supports a variety of specialized activations like `swiglu`, `geglu`, and `fast-swiglu` optimized for transformer performance [policy_and_value/policy_online/rlinf/config.py:115-148]().
*   **Precision:** Supports `bf16`, `fp16`, and `fp32` training/inference [policy_and_value/policy_online/rlinf/config.py:47-59]().

**Sources:**
* `policy_and_value/policy_online/rlinf/config.py`
* `policy_and_value/policy_online/rlinf/workers/__init__.py`
* `policy_and_value/policy_online/rlinf/envs/__init__.py`

---

# Page: Policy Models

# Policy Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/data/utils/utils.py](dynamics/dynamics_model/data/utils/utils.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py](policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py)

</details>



This section provides a high-level overview of the policy model architectures used within the RISE framework. RISE primarily leverages Vision-Language-Action (VLA) models to map multimodal robotic observations (images, joint states, and natural language) to continuous or discrete action sequences.

The core of the policy architecture is the **Pi0** family, which utilizes a pre-trained transformer backbone and a specialized "Action Expert" to handle high-frequency robotic control.

## Architecture Overview

The policy models in RISE are designed to bridge the gap between high-level semantic understanding (Natural Language Space) and precise motor control (Action Space). This is achieved through a multi-stage transformer architecture that processes visual tokens from a vision encoder and language tokens from a prompt.

### Model Components and Code Entities
The following diagram illustrates how conceptual system components map to specific classes and modules within the codebase.

**Diagram: Policy Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Vision Space"
        PROMPT["Language Prompt"] --> TOK["PaligemmaTokenizer"]
        IMG["Camera RGB"] --> SIGLIP["SiglipVisionEmbeddings"]
    end

    subgraph "Core VLA Backbone [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py]"
        TOK --> PG["PaliGemma (Gemma Module)"]
        SIGLIP --> PG
        PG --> AE["Action Expert (Gemma Module)"]
    end

    subgraph "Action Space [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py]"
        STATE["Robot State"] --> SPROJ["state_proj (Linear)"]
        AE --> OUT["action_out_proj (Linear)"]
        OUT --> ACT["Action Chunk"]
    end

    SPROJ --> AE
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-104](), [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-162]()

---

## Pi0 and Pi0.5 Models

RISE supports two primary variants of the Pi0 architecture:

1.  **Pi0**: A VLA model where the robot state and action tokens are processed by a dedicated "Action Expert" transformer that runs in parallel with or as a suffix to the main PaliGemma backbone [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-72]().
2.  **Pi0.5**: An evolution of Pi0 that integrates robot state directly into the language prompt as discretized tokens [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:26-40]().

These models support **Flow Matching** or **Diffusion** for action generation, allowing the model to represent complex, multi-modal action distributions [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:85-100]().

For a deep dive into these architectures, including JAX vs. PyTorch implementations, see **[Pi0 / Pi0.5 Vision-Language-Action Model](#2.1)**.

---

## Transformer Backbone

The policy models are built upon the **PaliGemma** architecture, which combines a **SigLIP** vision encoder with a **Gemma** language model [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:73-94]().

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Vision Encoder** | `_siglip.Module` | Encodes 224x224 RGB images into visual tokens. |
| **Language Model** | `_gemma.Module` | Processes text prompts and visual tokens via self-attention. |
| **Expert Model** | `PaliGemmaWithExpertModel` | A PyTorch implementation that manages dual-transformer blocks. |

For technical details on the backbone layers and custom implementations, see **[Gemma and SigLIP Backbone](#2.2)**.

---

## Data Preprocessing Pipeline

Before observations reach the model, they must be transformed into a structured `Observation` object. This involves:
*   **Image Normalization**: Converting `uint8` images to `float32` in the range `[-1, 1]` [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:149-160]().
*   **Tokenization**: Converting text strings into token IDs using `PaligemmaTokenizer` [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:13-22]().
*   **Temporal Stacking**: Reordering images from multiple cameras and timesteps (e.g., `base_0_rgb`, `wrist_0_rgb`) [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:158-168]().

**Diagram: Data Flow to Model**
```mermaid
graph LR
    RAW["Raw Data (LeRobot)"] --> PRE["preprocess_observation_pytorch"]
    PRE --> OBS["Observation Class"]
    OBS --> MODEL["Pi0 / PI0Pytorch"]

    subgraph "Transform Logic [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py]"
        PRE
    end
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py:18-30](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:79-141]()

For details on how raw data is prepared for inference and training, see **[Data Transforms and Preprocessing Pipeline](#2.3)**.

---

# Page: Pi0 / Pi0.5 Vision-Language-Action Model

# Pi0 / Pi0.5 Vision-Language-Action Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_offline_and_value/src/openpi_value/models/lora.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/lora.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/lora_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/lora_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/model_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/model_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/explore_noise_net.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/explore_noise_net.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/utils.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/utils.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/value_head.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/value_head.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py](policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py)

</details>



The Pi0 and Pi0.5 models are Vision-Language-Action (VLA) architectures designed for robotic manipulation. They leverage a pre-trained PaliGemma/Gemma transformer backbone and a SigLIP vision encoder to process multi-modal observations and generate robot actions. The framework supports both deterministic action prediction and diffusion-based action generation using Flow Matching.

## Model Architectures

The RISE framework implements two primary VLA variants: **Pi0** and **Pi0.5**. Both models share a common structure consisting of a multi-modal "Prefix" (observations and instructions) and an action-generating "Suffix" (Action Expert).

### Pi0 Architecture
Pi0 treats the robot state as a continuous input. The state is projected and combined with the action time embedding before being fed into the Action Expert suffix [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:100-102]().

### Pi0.5 Architecture
Pi0.5 discretizes the robot state into language tokens, making it part of the discrete language prefix rather than a continuous suffix input [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py:29-32](). Additionally, the Pi0.5 Action Expert utilizes `adaRMSNorm` to inject the flow-matching timestep directly into the transformer layers [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py:31-32]().

### Technical Specification Table

| Feature | Pi0 | Pi0.5 |
| :--- | :--- | :--- |
| **State Input** | Continuous (Suffix) | Discrete Tokens (Prefix) [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py:29-32]() |
| **Timestep Injection** | MLP-based projection [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:101-102]() | adaRMSNorm [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:80-83]() |
| **Backbone** | PaliGemma (Gemma 2B) | PaliGemma (Gemma 2B) |
| **Action Expert** | Gemma 300M | Gemma 300M |
| **Action Generation** | Flow Matching (Diffusion) | Flow Matching (Diffusion) |

**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py:19-47](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-103]()

---

## Prefix/Suffix Structure and Data Flow

The model processes inputs in two stages: embedding the multi-modal prefix and generating the action suffix.

### 1. Prefix Embedding
The `embed_prefix` function constructs the input sequence by concatenating:
- **Vision Tokens**: RGB images (base and wrist cameras) encoded via `SigLIP` [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:168-170]().
- **Prompt Tokens**: Natural language task instructions tokenized using the `PaligemmaTokenizer` [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:13-21]().
- **State Tokens (Pi0.5 only)**: Discretized robot proprioception [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:35-40]().

### 2. Suffix (Action Expert)
The Action Expert generates a sequence of actions (action horizon). In training, a noise level is sampled, and the model learns to predict the velocity field (Flow Matching) to denoise random noise into clean actions [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:255-275]().

### VLA Data Flow Diagram

The following diagram illustrates the transformation from raw observations and language prompts to the internal code representations and model components.

```mermaid
graph TD
    subgraph "Natural Language & Observation Space"
        Prompt["'Pick up the red cube'"]
        Images["Base/Wrist RGB Images"]
        RobotState["Joint Angles / End-Effector Pose"]
    end

    subgraph "Code Entity Space (Data Processing)"
        Tokenizer["PaligemmaTokenizer.tokenize()"]
        SigLIP["_siglip.Module"]
        Preprocessor["_preprocessing.preprocess_image"]
    end

    subgraph "Model Architecture (Pi0/Pi0.5)"
        PG["PaliGemma (Gemma 2B)"]
        AE["Action Expert (Gemma 300M)"]
        VH["ValueHead (Optional)"]
    end

    Prompt --> Tokenizer
    Images --> Preprocessor
    Preprocessor --> SigLIP
    RobotState --> Tokenizer

    Tokenizer -->|tokenized_prompt| PG
    SigLIP -->|image_tokens| PG
    
    PG --> AE
    AE -->|action_out_proj| Actions["Predicted Actions (Action Horizon)"]
    AE --> VH
    VH -->|value_head| ScalarValue["State-Action Value (Q)"]
```

**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:140-190](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:22-60](), [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-191]()

---

## Implementations: JAX vs. PyTorch

The codebase provides dual implementations to support different stages of the lifecycle:
- **JAX/Flax**: Used for high-performance offline imitation learning and value training. It utilizes `flax.nnx` for model definition [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-75]().
- **PyTorch**: Used for online Reinforcement Learning (RL) via the `rlinf` library. The `PI0Pytorch` class provides a compatible implementation for distributed RL training [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py:150-177]().

### PyTorch RL Extension: `OpenPi0ForRLActionPrediction`
The `OpenPi0ForRLActionPrediction` class extends the base PyTorch model to include components necessary for RL [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-126]():
- **Value Head**: An MLP that predicts the value of the current state-action pair [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:184-191]().
- **ExploreNoiseNet**: Generates learnable exploration noise for Flow-SDE or Flow-Noise methods [policy_and_value/policy_online/rlinf/models/embodiment/modules/explore_noise_net.py:36-55]().

**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-136](), [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py:150-185](), [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-195]()

---

## Diffusion-Based Action Generation

Action generation is modeled as a flow matching problem. During inference, the model iteratively denoises a sequence of actions.

### Inference Loop
1. **Initialize**: Sample Gaussian noise $x_T \sim \mathcal{N}(0, I)$ of shape `(batch, action_horizon, action_dim)`.
2. **Iterate**: For $t$ from 1 to `num_steps`:
    - Predict velocity $v = \text{ActionExpert}(x_t, \text{prefix}, t)$.
    - Update $x_{t-1} = x_t - \frac{1}{\text{num\_steps}} v$.
3. **Output**: The final $x_0$ represents the predicted action sequence.

### Noise Injection in RL
For RL exploration, the model supports multiple noise methods configured via `OpenPi0Config.noise_method` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:85]():
- `flow_sde`: Stochastic Differential Equation based noise.
- `flow_noise`: Learnable noise variance via `ExploreNoiseNet`.
- `flow_cps`: Conditional Policy Sampling.

```mermaid
graph LR
    subgraph "Action Generation Loop"
        InputNoise["Gaussian Noise (x_T)"]
        Model["Action Expert (Suffix)"]
        Step["Time Step (t)"]
        Update["Euler Integration Step"]
        Result["Final Actions (x_0)"]
    end

    InputNoise --> Model
    Step --> Model
    Model -->|velocity_prediction| Update
    Update -->|iterative_denoising| Model
    Update --> Result
```

**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:255-275](), [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:85-101](), [policy_and_value/policy_online/rlinf/models/embodiment/modules/explore_noise_net.py:76-84]()

---

## LoRA Support

To enable efficient fine-tuning, the framework includes a custom LoRA (Low-Rank Adaptation) implementation for JAX/Flax. It provides `Einsum` and `FeedForward` modules that can be injected into the Gemma backbone [policy_and_value/policy_offline_and_value/src/openpi_value/models/lora.py:33-41]().

- **Rank Stabilization**: Supports `rslora` for improved training stability [policy_and_value/policy_offline_and_value/src/openpi_value/models/lora.py:21-22]().
- **Selective Freezing**: The `get_freeze_filter` function in `Pi0Config` allows freezing the backbone while training only LoRA adapters or the Action Expert [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py:80-109]().

**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/models/lora.py:11-31](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_config.py:80-109]()

---

# Page: Gemma and SigLIP Backbone

# Gemma and SigLIP Backbone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/siglip.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/siglip.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/vit.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/vit.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/configuration_gemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/configuration_gemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/siglip/modeling_siglip.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/siglip/modeling_siglip.py)

</details>



This page details the implementation of the transformer-based language backbone (Gemma) and the vision encoder (SigLIP) used within the RISE framework, specifically for the Pi0 and Pi0.5 Vision-Language-Action (VLA) models. The repository includes both JAX/Flax implementations for high-performance training and custom PyTorch replacements for flexible inference and fine-tuning.

## 1. Gemma Transformer Backbone

The language component of the VLA model is based on the Gemma architecture. RISE supports multiple variants, including 300M and 2B parameter versions, with support for LoRA (Low-Rank Adaptation) and Adaptive RMSNorm (AdaRMS).

### Architecture and Implementation
The Gemma implementation is provided in both JAX [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py:15-26]() and a specialized PyTorch version [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py:49-112](). 

Key architectural features include:
*   **RMSNorm & AdaRMS**: Uses Root Mean Square Layer Normalization. The PyTorch implementation includes a custom `GemmaRMSNorm` that supports adaptive normalization when a condition vector is provided [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py:49-110]().
*   **Rotary Positional Embeddings (RoPE)**: Implemented via `GemmaRotaryEmbedding` to handle long-sequence dependencies [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py:129-158]().
*   **GeGLU Activation**: The MLP blocks use gated linear units with GELU activation [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py:113-127]().

### Gemma Variants
The framework defines specific configurations for different model scales:

| Variant | Width | Depth | MLP Dim | Heads | KV Heads |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gemma_300m` | 1024 | 18 | 4096 | 8 | 1 |
| `gemma_2b` | 2048 | 18 | 16384 | 8 | 1 |

Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py:58-109](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma_fast.py:35-73]()

### Data Flow: Language Processing
The diagram below illustrates how tokens are processed through the Gemma backbone.

**Gemma Backbone Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        A["input_ids"] --> B["Embedder.encode()"]
        B --> C["Scale by sqrt(embed_dim)"]
    end

    subgraph "Transformer Layer"
        C --> D["GemmaRMSNorm"]
        D --> E["Attention (with RoPE)"]
        E --> F["Residual Add"]
        F --> G["GemmaRMSNorm"]
        G --> H["GemmaMLP (GeGLU)"]
        H --> I["Residual Add"]
    end

    subgraph "Output"
        I --> J["Final RMSNorm"]
        J --> K["Embedder.decode() / Logits"]
    end
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py:113-205](), [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py:49-127]()

---

## 2. SigLIP Vision Encoder

The vision encoder is based on the SigLIP (Sigmoid Language-Image Pre-training) ViT architecture. It transforms raw image observations into a sequence of visual tokens that the Gemma backbone can ingest.

### ViT Implementation
The Vision Transformer (ViT) implementation follows the standard design of patching, positional embedding, and a series of transformer blocks.

*   **Patching**: Images are split into patches (e.g., 16x16) using a convolution layer [policy_and_value/policy_offline_and_value/src/openpi_value/models/siglip.py:192-205]().
*   **Positional Embeddings**: Supports both learned embeddings and `sincos2d` embeddings [policy_and_value/policy_offline_and_value/src/openpi_value/models/siglip.py:27-51]().
*   **Attention Pooling**: Includes a `MAPHead` (Multihead Attention Pooling) for generating a fixed-size representation from the patch sequence [policy_and_value/policy_offline_and_value/src/openpi_value/models/siglip.py:164-185]().

### PyTorch Custom Implementation
The repository contains a custom PyTorch port of SigLIP to ensure compatibility with the VLA pipeline without external dependencies. This includes specialized initialization functions like `lecun_normal_` and `variance_scaling_` to match JAX/Flax behavior [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/siglip/modeling_siglip.py:103-134]().

**Vision Space to Code Entity Space**
```mermaid
graph LR
    subgraph "Visual Input"
        IMG["Raw Image Tensor"]
    end

    subgraph "SigLIP Encoder Entities"
        PATCH["SiglipVisionEmbeddings"]
        ENC["SiglipEncoder"]
        BLOCK["SiglipEncoderLayer"]
        ATTN["SiglipAttention"]
    end

    subgraph "VLA Integration"
        PROJ["PaliGemmaMultiModalProjector"]
    end

    IMG --> PATCH
    PATCH --> ENC
    ENC --> BLOCK
    BLOCK --> ATTN
    ENC --> PROJ
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/siglip/modeling_siglip.py:612-840](), [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py:91-100]()

---

## 3. PaliGemma Integration

The `PaliGemmaModel` acts as the wrapper that bridges the SigLIP vision tower and the Gemma language model.

### Multi-Modal Projection
Visual features from SigLIP are projected into the same embedding space as the language tokens using the `PaliGemmaMultiModalProjector`, which consists of a linear layer [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py:91-100]().

### Causal Masking
The model implements a custom `_update_causal_mask` to handle the multi-modal sequence, ensuring that language tokens can attend to visual tokens but maintaining the causal structure for autoregressive generation [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py:164-180]().

**Multi-Modal Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        PIX["pixel_values"]
        TOK["input_ids"]
    end

    subgraph "Model Components"
        VT["vision_tower (SiglipVisionModel)"]
        MMP["multi_modal_projector (PaliGemmaMultiModalProjector)"]
        LM["language_model (GemmaForCausalLM)"]
    end

    PIX --> VT
    VT --> MMP
    MMP --> LM
    TOK --> LM
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py:133-149]()

---

## 4. Summary of Key Classes

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `GemmaModel` | `modeling_gemma.py` | Core transformer implementation for language processing. |
| `SiglipVisionModel` | `modeling_siglip.py` | Vision encoder producing patch embeddings from images. |
| `PaliGemmaModel` | `modeling_paligemma.py` | Orchestrates vision and language components for VLA tasks. |
| `GemmaRMSNorm` | `modeling_gemma.py` | Custom normalization with optional adaptive conditioning. |
| `Encoder` | `vit.py` / `siglip.py` | Transformer encoder stack for the ViT backbone. |

Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py:49](), [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/siglip/modeling_siglip.py:843](), [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/paligemma/modeling_paligemma.py:133](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/vit.py:160](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/siglip.py:111]()

---

# Page: Data Transforms and Preprocessing Pipeline

# Data Transforms and Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/packages/openpi-client/src/openpi_client/image_tools.py](deploy/packages/openpi-client/src/openpi_client/image_tools.py)
- [dynamics/dynamics_model/data/utils/utils.py](dynamics/dynamics_model/data/utils/utils.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/gemma_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/configuration_gemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/configuration_gemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/transformers_replace/models/gemma/modeling_gemma.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/download.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/download.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/download_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/download_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py](policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py)

</details>



The Data Transforms and Preprocessing Pipeline in RISE is responsible for converting raw robotic observations (images, joint states, and language prompts) into structured tensors suitable for model training and inference. This system ensures consistency between offline training on LeRobot datasets and online deployment on physical robots.

## DataTransformFn Protocol

The core of the preprocessing pipeline is the `DataTransformFn` protocol. It defines a standard interface for any operation that modifies a `DataDict` (a nested dictionary of NumPy or JAX arrays) [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:137-149]().

Key components include:
*   **`DataDict`**: A `PyTree` containing unbatched data elements [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:25-25]().
*   **`CompositeTransform`**: A class that allows chaining multiple `DataTransformFn` objects into a single execution sequence [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:176-185]().
*   **`Group`**: A container that separates transforms into `inputs` (applied to model inputs) and `outputs` (applied to model predictions, such as action de-normalization) [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:152-161]().

### Preprocessing Data Flow

The following diagram illustrates how raw robot data moves through the transformation layers to become a structured `Observation` object.

**Logic to Code Mapping: Observation Preprocessing**
```mermaid
graph TD
    subgraph Raw_Data ["Raw DataDict (LeRobot Format)"]
        A["'image' (dict)"]
        B["'state' (vector)"]
        C["'prompt' (string)"]
    end

    subgraph Transforms ["DataTransformFn Pipeline"]
        D["ResizeImagesOptimized"]
        E["NormalizeTransform"]
        F["TokenizeTransform"]
    end

    subgraph Internal_Entities ["Code Entities"]
        G["Observation.from_dict()"]
        H["Observation Object"]
    end

    A --> D
    D --> E
    E --> G
    C --> F
    F --> G
    B --> E
    G --> H
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:137-149](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:143-181](), [policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py:24-33]()

## Image Processing

Images are processed to meet the input requirements of the SigLIP vision backbone, typically `224x224` resolution [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:43-43]().

### Resizing and Padding
The system provides several implementations of resizing with padding to maintain aspect ratios:
1.  **JAX Implementation**: `resize_with_pad` uses `jax.image.resize` and `jax.vmap` for high-performance batch processing [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py:14-53]().
2.  **PyTorch Implementation**: `resize_with_pad_torch` utilizes `torchvision.transforms.functional` and `torch.nn.functional.pad` [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py:132-188]().
3.  **PIL Implementation**: Used primarily in the client-side `openpi-client` for network efficiency before sending data to the server [deploy/packages/openpi-client/src/openpi_client/image_tools.py:15-35]().

### Normalization
The `Observation.from_dict` method handles the final conversion of pixel values. If images are `uint8`, they are scaled from `[0, 255]` to the `[-1, 1]` float32 range required by the VLA models [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:157-160]().

## Action Space and State Normalization

Robotic actions and states are normalized using statistics computed across the training dataset.

### NormStats and Running Statistics
The `NormStats` dataclass stores `mean`, `std`, and quantiles (`q01`, `q99`) for a specific data key [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:9-14](). These statistics are calculated using `RunningStats`, which updates the mean and variance incrementally to handle large datasets without loading them entirely into memory [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:17-30]().

### Transformation Logic
*   **Inputs**: Observations (like robot joint positions) are normalized before being passed to the transformer.
*   **Outputs**: The model predicts normalized actions. The `Group.outputs` sequence applies the inverse transform to convert these back into physical units (e.g., radians or millimeters) for the robot controller [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:159-161]().

## Tokenization

Language prompts are converted into discrete tokens using the `_tokenizer` module, which is compatible with the Gemma backbone.

**Logic to Code Mapping: Language to Model Input**
```mermaid
graph LR
    subgraph Input ["Natural Language"]
        Prompt["'pick up the red block'"]
    end

    subgraph Code ["Code Entity: TokenizeTransform"]
        T["tokenizer.encode()"]
        M["Mask Generation"]
    end

    subgraph Output ["Model Inputs"]
        ID["tokenized_prompt"]
        MSK["tokenized_prompt_mask"]
    end

    Prompt --> T
    T --> ID
    T --> M
    M --> MSK
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:97-99](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:145-147]()

## Structured Inputs: The Observation Class

After all transforms are applied, the data is encapsulated in the `Observation` dataclass. This class serves as the single source of truth for model inputs across JAX and PyTorch implementations [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:78-131]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `images` | `dict[str, Array]` | Normalized images in `[C, H, W]` or `[H, W, C]` format. |
| `state` | `Array` | Normalized low-dimensional robot state. |
| `tokenized_prompt` | `Array` | Integer sequence of language tokens. |
| `tokenized_prompt_mask` | `Array` | Boolean mask for the prompt sequence. |
| `noise` | `Array` | Optional noise tensor for diffusion-based action generation. |

Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:78-131](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:169-180]()

---

# Page: Offline Training and Value Learning

# Offline Training and Value Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/norm.py](dynamics/dynamics_model/norm.py)
- [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py](policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py)
- [policy_and_value/policy_offline_and_value/scripts/serve_policy.py](policy_and_value/policy_offline_and_value/scripts/serve_policy.py)
- [policy_and_value/policy_offline_and_value/scripts/train.py](policy_and_value/policy_offline_and_value/scripts/train.py)
- [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py](policy_and_value/policy_offline_and_value/scripts/train_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py)
- [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py](policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py)

</details>



This section provides an overview of the offline training pipeline within the RISE framework. The pipeline supports both standard imitation learning (behavior cloning) and the training of value models used for reinforcement learning. The system is designed to be framework-agnostic, providing both JAX/Flax and PyTorch entry points for training Vision-Language-Action (VLA) models.

### Pipeline Overview

The offline pipeline bridges the gap between raw robotic datasets and deployable policies. It encompasses dataset normalization, model optimization, and the serving of trained checkpoints for real-time inference.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["LeRobot Datasets"] --> B["compute_norm_stats_fast.py"]
        B --> C["Normalization Stats (JSON)"]
    end

    subgraph "Training Engines"
        C --> D["train.py (JAX/Flax)"]
        C --> E["train_pytorch.py (PyTorch)"]
        F["TrainConfig"] --> D
        F --> E
    end

    subgraph "Model Output & Serving"
        D --> G["Checkpoints (Safetensors/PT)"]
        E --> G
        G --> H["serve_policy.py"]
        H --> I["WebsocketPolicyServer"]
    end

    I -- "Inference Requests" --> J["Robot Deployment"]
```
Sources: [policy_and_value/policy_offline_and_value/scripts/train.py:1-30](), [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:1-48](), [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:1-18]()

---

### Training Scripts and Configuration

The repository provides two primary training entry points. `train.py` leverages JAX and Flax NNX for high-performance training with FSDP sharding [policy_and_value/policy_offline_and_value/scripts/train.py:86-134](). `train_pytorch.py` provides a DDP-enabled PyTorch alternative that uses the `PI0Pytorch` model implementation [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:1-24]().

Both trainers are driven by a unified `TrainConfig` which defines:
*   **Model Architecture**: Configurations for Pi0 or Pi0.5 backbones.
*   **Optimizer Settings**: AdamW or SGD configurations including weight decay masks [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:66-102]().
*   **Learning Rate Schedules**: Support for `CosineDecaySchedule` and `RsqrtDecaySchedule` [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:16-53]().

For details, see [Offline Training Scripts and Configuration](#3.1).

### Dataset Loading and Normalization

RISE utilizes the **LeRobot** format for dataset management. Before training, normalization statistics (mean/std or min/max) must be computed for robot states and actions to ensure stable convergence.

*   **Normalization**: `compute_norm_stats_fast.py` processes datasets to generate `RunningStats` [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:189-200]().
*   **Data Transforms**: The `CustomAgilexInputs` class handles the mapping of camera streams (e.g., `top_head`, `hand_left`) and proprioceptive states into the model's input space [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:13-55]().
*   **Filtering**: The pipeline includes logic to filter out unnormalized or extreme state/action values (e.g., values outside $[-\pi, \pi]$) [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:104-117]().

For details, see [Dataset Loading: LeRobot Format](#3.2).

### Policy Serving

Once trained, policies are served via a WebSocket interface using `serve_policy.py`. This allows remote robot hardware or simulators to query the model for actions without requiring local GPU resources.

*   **Server**: `WebsocketPolicyServer` handles incoming observation batches and returns action chunks [policy_and_value/policy_offline_and_value/scripts/serve_policy.py:111-116]().
*   **Checkpoint Loading**: The script supports loading specific experiment directories or using environment-specific defaults (e.g., `pi0_aloha_sim`) [policy_and_value/policy_offline_and_value/scripts/serve_policy.py:59-76]().

For details, see [Policy Serving and Client Interface](#3.3).

---

### System Entity Mapping

The following diagram maps the high-level training concepts to the specific code entities and data structures used in the implementation.

**Training Logic to Code Mapping**
```mermaid
classDiagram
    class TrainState {
        +step: int
        +params: nnx.State
        +opt_state: optax.OptState
        +ema_params: nnx.State
    }
    class TrainConfig {
        +model: BaseModelConfig
        +optimizer: OptimizerConfig
        +lr_schedule: LRScheduleConfig
        +checkpoint_dir: Path
    }
    class DataTransformFn {
        +__call__(data: dict) dict
    }
    
    TrainConfig --> TrainState : "initializes"
    TrainState --> train_step : "updated by"
    DataTransformFn <|-- CustomAgilexInputs : "implements"
    CustomAgilexInputs --> create_data_loader : "used in"
```
Sources: [policy_and_value/policy_offline_and_value/scripts/train.py:107-115](), [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:10-12](), [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:13-20]()

**Data Flow and Normalization Mapping**
```mermaid
graph LR
    subgraph "Raw Data"
        PQ["Parquet Files"]
    end

    subgraph "Normalization Logic"
        OS["OnlineStatistics (Welford's)"]
        CN["compute_norm_stats_fast.py"]
    end

    subgraph "Runtime Transform"
        CAI["CustomAgilexInputs"]
        PTD["pad_to_dim"]
    end

    PQ --> CN
    CN --> OS
    OS --> JSON["norm_stats.json"]
    JSON --> CAI
    CAI --> PTD
```
Sources: [dynamics/dynamics_model/norm.py:13-42](), [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:189-196](), [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py:70-73]()

---

# Page: Offline Training Scripts and Configuration

# Offline Training Scripts and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/norm.py](dynamics/dynamics_model/norm.py)
- [dynamics/dynamics_model/scripts/train.sh](dynamics/dynamics_model/scripts/train.sh)
- [dynamics/dynamics_model/scripts/train_multiple.sh](dynamics/dynamics_model/scripts/train_multiple.sh)
- [dynamics/dynamics_model/utils/model_utils.py](dynamics/dynamics_model/utils/model_utils.py)
- [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py](policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py)
- [policy_and_value/policy_offline_and_value/scripts/serve_policy.py](policy_and_value/policy_offline_and_value/scripts/serve_policy.py)
- [policy_and_value/policy_offline_and_value/scripts/train.py](policy_and_value/policy_offline_and_value/scripts/train.py)
- [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py](policy_and_value/policy_offline_and_value/scripts/train_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/checkpoints.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/checkpoints.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/weight_loaders.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/weight_loaders.py)
- [policy_and_value/policy_offline_and_value/train.sh](policy_and_value/policy_offline_and_value/train.sh)
- [policy_and_value/policy_online/rlinf/runners/embodied_runner.py](policy_and_value/policy_online/rlinf/runners/embodied_runner.py)
- [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py](policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py)

</details>



This page details the offline training pipeline for policy and value models within the RISE framework. The system supports two primary training backends: a JAX/Flax implementation for high-performance distributed training and a PyTorch implementation for DDP-based environments.

## Overview and Entrypoints

The offline training pipeline is designed to ingest robotic datasets (typically in LeRobot format), apply complex data transformations, and optimize the weights of VLA (Vision-Language-Action) models like Pi0 and Pi0.5.

### Primary Scripts
*   **`train.py` (JAX/Flax):** The main high-performance trainer. It utilizes `flax.nnx` for model definition, `optax` for optimization, and JAX's native sharding for FSDP (Fully Sharded Data Parallel) training [policy_and_value/policy_offline_and_value/scripts/train.py:1-29]().
*   **`train_pytorch.py` (PyTorch):** A mirror of the JAX trainer designed for PyTorch environments. It supports multi-GPU and multi-node training via Distributed Data Parallel (DDP) [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:1-24]().
*   **`compute_norm_stats_fast.py`:** A utility script to pre-calculate mean and standard deviation for robot states and actions, which are required for the normalization layer of the models [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:1-18]().

### Data Flow Diagram: Training Pipeline
This diagram maps the high-level data flow from raw datasets to model updates, associating conceptual stages with specific code entities.

```mermaid
graph TD
    subgraph "Data Preparation Space"
        A["LeRobot Dataset"] --> B["create_data_loader"]
        B --> C["DataConfig"]
        C --> D["RepackTransform"]
        D --> E["DataTransformFn"]
    end

    subgraph "Training Logic Space (train.py / train_pytorch.py)"
        E --> F["TrainConfig"]
        F --> G["TrainState / PI0Pytorch"]
        G --> H["train_step / loss_fn"]
        H --> I["Optimizer (AdamW/SGD)"]
        I --> J["CheckpointManager"]
    end

    subgraph "Code Entity Mapping"
        B -- "Defined in" --> DL["data_loader.py"]
        E -- "Protocol in" --> TF["transforms.py"]
        G -- "Managed by" --> UT["utils.py"]
    end
```
Sources: [policy_and_value/policy_offline_and_value/scripts/train.py:22-27](), [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:43-48](), [policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py:70-105]()

---

## Configuration System

Training is driven by a structured configuration system centered around the `TrainConfig` class.

### TrainConfig
The `TrainConfig` encapsulates all parameters for a training run, including:
*   **Model:** Architecture selection (Pi0, Pi0.5, Pi0-FAST) [policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py:120-166]().
*   **Data:** `DataConfig` specifying the `repo_id`, `norm_stats`, and transformation groups [policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py:70-94]().
*   **Optimization:** Learning rate schedules (`CosineDecaySchedule`, `RsqrtDecaySchedule`) and optimizer settings (`AdamW`, `SGD`) [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:15-102]().

### Assets and Normalization
Normalization is critical for VLA performance. The `AssetsConfig` determines where precomputed stats are stored [policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py:43-67]().
The script `compute_norm_stats_fast.py` computes these by iterating through the dataset using a `RunningStats` accumulator [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:189-196]().

| Entity | Role | File |
| :--- | :--- | :--- |
| `DataConfig` | Defines dataset source and transforms | `config.py` |
| `ModelTransformFactory` | Generates model-specific image/text transforms | `config.py` |
| `RunningStats` | Online calculation of mean/std | `normalize.py` |
| `OnlineStatistics` | Welford's algorithm for action stats | `dynamics_model/norm.py` |

Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/training/config.py:42-166](), [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py:188-200](), [dynamics/dynamics_model/norm.py:13-57]()

---

## Optimization and Weight Loading

### Optimizer Setup
The framework uses `optax` in JAX and standard `torch.optim` in PyTorch. The `create_optimizer` function builds a gradient transformation chain, typically including global norm clipping and AdamW [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:66-86]().

### Weight Initialization
The `WeightLoader` protocol allows for flexible initialization:
1.  **`CheckpointWeightLoader`:** Loads full model states from existing RISE checkpoints [policy_and_value/policy_offline_and_value/src/openpi_value/training/weight_loaders.py:38-57]().
2.  **`PaliGemmaWeightLoader`:** Specialized loader for official Google PaliGemma weights, mapping them into the RISE model structure [policy_and_value/policy_offline_and_value/src/openpi_value/training/weight_loaders.py:60-78]().
3.  **Lenient Merging:** `_merge_params_lenient` handles shape mismatches and allows for partial weight loading (e.g., loading backbone weights while initializing new LoRA layers) [policy_and_value/policy_offline_and_value/src/openpi_value/training/weight_loaders.py:80-120]().

### Code Entity Association: Optimization Logic
```mermaid
graph LR
    subgraph "Optimizer Components"
        A["create_optimizer"] -- "uses" --> B["LRScheduleConfig"]
        A -- "uses" --> C["OptimizerConfig"]
        B -- "impl" --> D["CosineDecaySchedule"]
        C -- "impl" --> E["AdamW"]
    end

    subgraph "Weight Loading"
        F["WeightLoader"] -- "protocol" --> G["CheckpointWeightLoader"]
        F -- "protocol" --> H["PaliGemmaWeightLoader"]
        G -- "calls" --> I["_merge_params_lenient"]
    end
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/training/optimizer.py:105-110](), [policy_and_value/policy_offline_and_value/src/openpi_value/training/weight_loaders.py:17-82]()

---

## Checkpointing and Persistence

RISE implements robust checkpointing to handle long-running offline training.

### JAX Checkpointing (Orbax)
In `train.py`, `orbax.checkpoint` is used to manage `TrainState`.
*   **Structure:** Checkpoints are split into `assets` (normalization stats), `train_state` (optimizer state, step count), and `params` (inference-ready weights) [policy_and_value/policy_offline_and_value/src/openpi_value/training/checkpoints.py:68-89]().
*   **Async Saving:** Uses `CallbackHandler` to save assets asynchronously without blocking the training loop [policy_and_value/policy_offline_and_value/src/openpi_value/training/checkpoints.py:124-132]().

### PyTorch Checkpointing
In `train_pytorch.py`, `safetensors` is used for model weights to ensure cross-framework compatibility, while `.pt` files store metadata and optimizer states [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:162-195]().

### Resuming Training
Both trainers support a `--resume` flag.
*   **JAX:** `initialize_checkpoint_dir` checks for existing steps and returns a `resuming` boolean to trigger state restoration [policy_and_value/policy_offline_and_value/src/openpi_value/training/checkpoints.py:20-65]().
*   **PyTorch:** Loads metadata from `metadata.pt` to recover the global step and experiment configuration [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:203-228]().

Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/training/checkpoints.py:1-163](), [policy_and_value/policy_offline_and_value/scripts/train_pytorch.py:162-230]()

---

# Page: Dataset Loading: LeRobot Format

# Dataset Loading: LeRobot Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/dataset.py](policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/dataset.py)
- [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py](policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/download.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/download.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/download_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/download_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/data_loader.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/data_loader.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/episode_base_data_loader.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/episode_base_data_loader.py)

</details>



This page describes how robotic datasets in the LeRobot format are loaded and processed within the RISE framework. The system supports high-performance data loading, temporal windowing, and custom data filtering to prepare raw robotic observations for offline imitation learning and value model training.

## Overview

The RISE data loading pipeline is built around the [LeRobot](https://github.com/huggingface/lerobot) format, which uses Parquet for tabular data (states, actions) and MP4/AV1 for video observations. The framework provides a custom implementation, `CustomLeRobotDataset`, to handle advanced requirements such as multi-dataset mixing, suboptimal progress labeling, and flexible temporal windowing.

### Key Components

*   **`CustomLeRobotDataset`**: A specialized dataset class that extends standard loading capabilities with data quality filtering and progress-based reward labeling [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:330-335]().
*   **`mini_lerobot`**: A lightweight, standalone implementation of the LeRobot metadata and dataset logic used for efficient access without heavy dependencies [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py:161-165]().
*   **`SequentialEpisodeSampler`**: A specialized sampler for RL-style training that ensures batches consist of sequential steps from independent episodes [policy_and_value/policy_offline_and_value/src/openpi_value/training/episode_base_data_loader.py:27-38]().

## Data Flow and Code Entity Mapping

The following diagram illustrates the transition from high-level data concepts to specific code entities responsible for loading and transforming the data.

### Data Loading Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Repository"]
        B["Temporal Window"]
        C["Batch Sampling"]
        D["Normalization"]
    end

    subgraph "Code Entity Space"
        A1["CustomLeRobotDataset"]
        B1["delta_timestamps"]
        C1["SequentialEpisodeSampler"]
        D1["RunningStats"]
        E1["DataTransformFn"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    
    A1 --"uses"--> B1
    C1 --"wraps"--> A1
    A1 --"pipes to"--> E1
    E1 --"uses"--> D1
```
**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:330-340](), [policy_and_value/policy_offline_and_value/src/openpi_value/training/episode_base_data_loader.py:27-45](), [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:17-25]().

## Implementation Details

### CustomLeRobotDataset
The `CustomLeRobotDataset` class is the primary entry point for loading data. It handles the mapping of episode indices to frame indices and supports "skipping" ratios to filter out uninformative start/end segments of a trajectory [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:380-400]().

Key features include:
*   **Temporal Windowing**: Configured via `delta_timestamps`, allowing the model to see a history of observations or a future horizon of actions [policy_and_value/policy_offline_and_value/src/openpi_value/training/data_loader.py:171-174]().
*   **Progress Labeling**: For value model training, it can compute a `progress` signal (0.0 to 1.0) based on the current frame's position within the episode [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:530-545]().
*   **Suboptimal Filtering**: Supports filtering episodes based on quality metadata (e.g., success/failure labels) [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:345-360]().

### Metadata and Mini-LeRobot
For lightweight operations, `mini_lerobot` provides a simplified metadata parser that reads `info.json`, `episodes.jsonl`, and `stats.jsonl` [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py:169-174]().

| File | Purpose | Code Entity |
| :--- | :--- | :--- |
| `meta/info.json` | Global dataset configuration (FPS, features) | `LeRobotDatasetInfo` |
| `meta/episodes.jsonl` | Episode lengths and task strings | `LeRobotDatasetEpisodeInfo` |
| `meta/stats.jsonl` | Normalization statistics (min, max, mean, std) | `LeRobotDatasetFeatureStat` |

**Sources:** [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py:92-152]().

## Sequential Episode Loading

For online RL and certain value learning objectives, data must be loaded sequentially. The `SequentialEpisodeSampler` maintains independent pointers for each element in a batch, ensuring that as the training progresses, each batch slot follows a continuous trajectory [policy_and_value/policy_offline_and_value/src/openpi_value/training/episode_base_data_loader.py:109-119]().

### Sequential Sampling Logic
```mermaid
sequenceDiagram
    participant S as SequentialEpisodeSampler
    participant D as CustomLeRobotDataset
    participant B as Batch

    Note over S: Initialize batch_size states
    S->>D: Get frame indices for episode X
    loop Every Training Step
        S->>B: Yield frame[t] for episode X, frame[t] for episode Y
        Note over S: Increment current_step for each state
        alt Episode Finished
            S->>S: Pick new random episode
            S->>S: Reset current_step to 0
        end
    end
```
**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/training/episode_base_data_loader.py:210-235]().

## Normalization and Statistics

RISE computes and applies normalization using `RunningStats`. This class implements Welford's algorithm (or similar) to update mean and variance incrementally across large datasets [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:17-30]().

*   **`update(batch)`**: Updates running mean, mean of squares, min, and max [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:30-40]().
*   **`get_statistics()`**: Returns a `NormStats` object containing the final mean, std, and quantiles (q01, q99) [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:73-86]().
*   **Serialization**: Stats are saved to `norm_stats.json` for consistent use during both training and real-time inference [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:134-140]().

**Sources:** [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:10-15](), [policy_and_value/policy_offline_and_value/src/openpi_value/shared/normalize.py:124-131]().

---

# Page: Policy Serving and Client Interface

# Policy Serving and Client Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/packages/openpi-client/src/openpi_client/action_chunk_broker.py](deploy/packages/openpi-client/src/openpi_client/action_chunk_broker.py)
- [deploy/packages/openpi-client/src/openpi_client/base_policy.py](deploy/packages/openpi-client/src/openpi_client/base_policy.py)
- [deploy/packages/openpi-client/src/openpi_client/runtime/agent.py](deploy/packages/openpi-client/src/openpi_client/runtime/agent.py)
- [deploy/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py](deploy/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py)
- [deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py](deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py)
- [deploy/packages/openpi-client/src/openpi_client/runtime/subscriber.py](deploy/packages/openpi-client/src/openpi_client/runtime/subscriber.py)
- [deploy/packages/openpi-client/src/openpi_client/websocket_client_policy.py](deploy/packages/openpi-client/src/openpi_client/websocket_client_policy.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/action_chunk_broker.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/action_chunk_broker.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/base_policy.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/base_policy.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/agent.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/agent.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/runtime.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/runtime.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/subscriber.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/subscriber.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/websocket_client_policy.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/websocket_client_policy.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py](policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py)

</details>



This section details the infrastructure for serving trained Vision-Language-Action (VLA) policies and the client-side abstractions used to interact with them in real-time. The system utilizes a WebSocket-based architecture to decouple heavy model inference (often requiring JAX/PyTorch on GPUs) from robot control loops.

## Core Abstractions: Agent and Policy

The `openpi-client` provides a hierarchical abstraction for decision-making.

*   **Agent**: An abstract entity that receives observations and returns actions. The `PolicyAgent` implementation wraps a `BasePolicy` to bridge the gap between model inference and autonomous agency `[deploy/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py:7-19]()`.
*   **BasePolicy**: A protocol defining the `infer` and `reset` methods. It serves as the standard interface for both local model wrappers and remote WebSocket clients `[deploy/packages/openpi-client/src/openpi_client/base_policy.py:5-13]()`.
*   **Policy**: The primary implementation of `BasePolicy` for local inference. it handles input/output transformations, JAX/PyTorch model dispatching, and random number generator (RNG) state management `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy.py:25-174]()`.

### Implementation Hierarchy
| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `Agent` | High-level decision maker | `get_action(observation)` |
| `PolicyAgent` | Adapts a `BasePolicy` to the `Agent` interface | `get_action`, `reset` |
| `BasePolicy` | Abstract interface for inference | `infer(obs)` |
| `Policy` | Concrete implementation for local JAX/Torch models | `infer`, `_sample_actions` |
| `WebsocketClientPolicy` | Client-side proxy for remote inference | `infer`, `_wait_for_server` |

**Sources:**
- `[deploy/packages/openpi-client/src/openpi_client/runtime/agent.py:4-18]()`
- `[deploy/packages/openpi-client/src/openpi_client/base_policy.py:5-13]()`
- `[deploy/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py:7-19]()`
- `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy.py:25-174]()`

## WebSocket Policy Serving

To support real-time robot deployment, RISE serves policies over WebSockets using `msgpack` for efficient serialization of NumPy arrays.

### WebsocketPolicyServer
The `WebsocketPolicyServer` wraps a `BasePolicy` and listens for incoming connections.
1.  **Handshake**: Upon connection, the server sends model metadata to the client `[policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py:52-52]()`.
2.  **Inference Loop**: It enters a loop, receiving serialized observations, calling `policy.infer(obs)`, and returning the resulting action chunk along with timing metadata `[policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py:55-78]()`.
3.  **Health Checks**: Provides a `/healthz` endpoint for monitoring `[policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py:88-92]()`.

### WebsocketClientPolicy
The client implementation of `BasePolicy` transparently forwards inference requests to the server. It handles the low-level WebSocket connection, automatic reconnection, and `msgpack-numpy` packing/unpacking `[policy_and_value/policy_offline_and_value/packages/openpi_client/src/openpi_client/websocket_client_policy.py:12-55]()`.

### Data Flow: Client to Server
The following diagram illustrates the flow from a robot observation to a remote policy and back.

**Sequence: Remote Policy Inference**
```mermaid
sequenceDiagram
    participant R as Robot Runtime
    participant C as WebsocketClientPolicy
    participant S as WebsocketPolicyServer
    participant P as Policy (JAX/Torch)

    R->>C: infer(observation)
    C->>C: msgpack.pack(observation)
    C->>S: WebSocket Send (Binary)
    S->>S: msgpack.unpack(data)
    S->>P: infer(obs)
    P->>P: Apply Input Transforms
    P->>P: Model Forward Pass
    P->>P: Apply Output Transforms
    P->>S: return action_chunk
    S->>S: msgpack.pack(action_chunk)
    S->>C: WebSocket Send (Binary)
    C->>R: return action_chunk
```
**Sources:**
- `[policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py:15-86]()`
- `[policy_and_value/policy_offline_and_value/packages/openpi_client/src/openpi_client/websocket_client_policy.py:12-55]()`
- `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy.py:87-168]()`

## Policy Configuration and Initialization

The `create_trained_policy` function is the primary entry point for instantiating a policy from a checkpoint `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py:16-126]()`.

It performs the following critical steps:
1.  **Model Detection**: Checks for `.safetensors` or `.pt` files to distinguish between JAX and PyTorch weights `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py:60-70]()`.
2.  **Normalization Loading**: Retrieves `norm_stats` from the checkpoint directory to ensure inference uses the same statistics as training `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py:78-93]()`.
3.  **Transform Pipeline**: Composes a sequence of transforms, including `RepackTransform` for observation alignment, `InjectDefaultPrompt` for VLA instructions, and `Normalize`/`Unnormalize` for action scaling `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py:104-118]()`.

**Sources:**
- `[policy_and_value/policy_offline_and_value/src/openpi_value/policies/policy_config.py:16-126]()`

## Runtime Orchestration

The `Runtime` class manages the interaction between an `Environment`, an `Agent`, and multiple `Subscribers` `[deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py:10-31]()`.

It executes a control loop at a specified frequency (`max_hz`):
1.  **Observe**: Fetches the current state from `environment.get_observation()` `[deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py:82-82]()`.
2.  **Act**: Queries the agent via `agent.get_action(observation)` `[deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py:83-83]()`.
3.  **Step**: Applies the action via `environment.apply_action(action)` `[deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py:84-84]()`.
4.  **Notify**: Triggers `on_step` for all registered `Subscribers` (e.g., for logging or visualization) `[deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py:86-87]()`.

### Code Entity Mapping: Runtime Interaction
This diagram maps the high-level runtime concepts to specific classes and methods in the codebase.

**Runtime Architecture**
```mermaid
graph TD
    subgraph "openpi_client.runtime"
        RT["Runtime"]
        AG["PolicyAgent"]
        ENV["Environment (Abstract)"]
        SUB["Subscriber (Abstract)"]
    end

    subgraph "Policy Interface"
        CP["WebsocketClientPolicy"]
        BP["BasePolicy (Interface)"]
    end

    RT -- "calls" --> ENV_GO["get_observation()"]
    RT -- "calls" --> AG_GA["get_action(obs)"]
    AG -- "wraps" --> BP
    BP <|-- CP
    CP -- "network" --> WSS["WebsocketPolicyServer"]
    RT -- "calls" --> ENV_AA["apply_action(act)"]
    RT -- "notifies" --> SUB_OS["on_step(obs, act)"]

    style BP stroke-dasharray: 5 5
    style ENV stroke-dasharray: 5 5
    style SUB stroke-dasharray: 5 5
```

**Sources:**
- `[deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py:10-93]()`
- `[deploy/packages/openpi-client/src/openpi_client/runtime/agents/policy_agent.py:7-19]()`
- `[deploy/packages/openpi-client/src/openpi_client/base_policy.py:5-13]()`
- `[policy_and_value/policy_offline_and_value/src/openpi_value/serving/websocket_policy_server.py:15-28]()`

---

# Page: Online RL Training

# Online RL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/online_training.md](docs/online_training.md)
- [policy_and_value/policy_online/rlinf/config.py](policy_and_value/policy_online/rlinf/config.py)
- [policy_and_value/policy_online/rlinf/runners/__init__.py](policy_and_value/policy_online/rlinf/runners/__init__.py)

</details>



The Online RL Training pipeline in RISE is built upon **RLinf**, a high-performance distributed reinforcement learning framework designed for large-scale Vision-Language-Action (VLA) models. This system enables training embodied agents through interaction with either physical environments or high-fidelity world models. The architecture decouples training, rollout, and environment simulation into distinct worker groups to maximize GPU utilization and throughput.

### System Architecture

The pipeline consists of three primary logical components that can be distributed across a cluster using various placement strategies:
1.  **Actor Workers**: Handle the optimization of the policy (e.g., PPO/GRPO) and compute log-probabilities for importance sampling.
2.  **Rollout Workers**: Manage high-throughput trajectory generation using optimized inference backends like vLLM or SGLang.
3.  **Environment (RoborlEnv)**: Simulates the world or interfaces with datasets, often integrating a Dynamics Model (World Model) and Reward Model to provide feedback.

#### Component Interaction and Data Flow
The following diagram illustrates how these entities interact through the RLinf scheduler and collective communication.

**RISE Online RL Pipeline**
```mermaid
graph TD
    subgraph "Cluster Management (RLinf Scheduler)"
        SCHED["Scheduler [rlinf/scheduler/cluster.py]"]
    end

    subgraph "Actor Workers [Megatron/FSDP]"
        ACT["ActorWorker [rlinf/worker/actor_worker.py]"]
        OPT["Optimizer Step"]
        ACT --> OPT
    end

    subgraph "Rollout Workers [vLLM/SGLang]"
        ROLL["RolloutWorker [rlinf/worker/rollout_worker.py]"]
        INFER["Inference Engine"]
        ROLL --> INFER
    end

    subgraph "Environment Subsystem"
        ENV["RoborlEnv [rlinf/env/roborl_env.py]"]
        WM["Dynamics Model (World Model)"]
        RM["Reward Model"]
        ENV --> WM
        ENV --> RM
    end

    SCHED -- "Resource Allocation" --> ACT
    SCHED -- "Resource Allocation" --> ROLL
    ROLL -- "Trajectories" --> ACT
    ACT -- "Updated Weights" --> ROLL
    ROLL -- "Actions" --> ENV
    ENV -- "Observations/Rewards" --> ROLL
```
**Sources:** [policy_and_value/policy_online/rlinf/scheduler/cluster.py:29-30](), [docs/online_training.md:18-28]()

---

### Core Subsystems

#### [Actor Workers: Training and Inference](#4.1)
The Actor is responsible for the heavy lifting of model updates. It supports multiple training backends including **Megatron-LM** (for 3D parallelism) and **PyTorch FSDP**. Beyond training, the Actor often performs "inference-for-training" tasks, such as re-computing log-probabilities of sampled actions to ensure mathematical consistency during the PPO update phase.
*   **Backends**: Megatron, FSDP [policy_and_value/policy_online/rlinf/config.py:43]().
*   **Features**: Weight resharding, memory offloading, and support for `torch.compile` [docs/online_training.md:14-14]().

For details, see [Actor Workers: Training and Inference](#4.1).

#### [Rollout Workers and Environment](#4.2)
Rollout workers generate the experience data needed for RL. They wrap high-performance inference engines to generate action chunks from visual observations. The environment layer, `RoborlEnv`, abstracts the complexity of embodied tasks, handling observation normalization and interfacing with the **Dynamics Model** to simulate future states in a "Dreamer"-style training setup.
*   **Inference Backends**: `sglang`, `vllm` [policy_and_value/policy_online/rlinf/config.py:41]().
*   **Task Type**: Embodied [policy_and_value/policy_online/rlinf/config.py:42]().

For details, see [Rollout Workers and Environment](#4.2).

#### [Distributed Scheduler and Cluster Management](#4.3)
The RLinf scheduler manages the lifecycle of distributed workers across one or more nodes. It allows for flexible GPU allocation, supporting "Partial Sharing", "Complete Sharing", or "Complete Separation" of GPUs between the Actor, Rollout, and Env components.
*   **Placement Strategies**: Defined in the YAML configuration under the `cluster` key [docs/online_training.md:18-50]().
*   **Multi-Node**: Scales by adjusting `num_nodes` and using Ray-based unified launchers [docs/online_training.md:54-63]().

For details, see [Distributed Scheduler and Cluster Management](#4.3).

#### [RL Algorithms: PPO, Advantages, and Loss Functions](#4.4)
RISE implements standard and modified RL algorithms tailored for VLA models. This includes PPO (Proximal Policy Optimization) and GRPO. The framework uses a registry pattern to allow developers to swap loss functions and advantage estimation methods (like GAE) easily.
*   **Key Parameters**: `advantage_scale`, `rollout_ema_decay`, and `importance_sampling_fix` [docs/online_training.md:87-95](), [policy_and_value/policy_online/rlinf/config.py:186-188]().

For details, see [RL Algorithms: PPO, Advantages, and Loss Functions](#4.4).

---

### Configuration and Execution

Online training is driven by YAML configurations that specify everything from model architecture to hardware placement.

| Parameter | Code Reference | Description |
| :--- | :--- | :--- |
| `model_arch` | `config.py:38-40` | Architecture type (e.g., `openpi`). |
| `rollout_backend` | `config.py:182` | Engine for generation (`sglang` or `vllm`). |
| `training_backend` | `config.py:43` | Backend for Actor (`megatron` or `fsdp`). |
| `component_placement` | `docs/online_training.md:24` | GPU mapping for Env, Rollout, and Actor. |

**Example Execution:**
To start a training run, use the provided embodiment script:
```bash
bash policy_and_value/policy_online/examples/embodiment/run_embodiment.sh YOUR_CONFIG_NAME
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:38-43](), [docs/online_training.md:4-12]()

---

### Data Types and Precision
The pipeline supports various numerical precisions to balance performance and memory, including `bf16`, `fp16`, and `fp32`. The `torch_dtype_from_precision` utility maps configuration strings to PyTorch types.

**Precision Mapping Logic**
```mermaid
graph LR
    subgraph "Config String"
        BF["'bf16'"]
        FP16["'fp16'"]
        FP32["'fp32'"]
    end

    subgraph "Torch Dtype [rlinf/config.py]"
        TBF["torch.bfloat16"]
        T16["torch.float16"]
        T32["torch.float32"]
    end

    BF --> TBF
    FP16 --> T16
    FP32 --> T32
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:47-59]()

---

# Page: Actor Workers: Training and Inference

# Actor Workers: Training and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/rlinf/algorithms/advantages.py](policy_and_value/policy_online/rlinf/algorithms/advantages.py)
- [policy_and_value/policy_online/rlinf/algorithms/losses.py](policy_and_value/policy_online/rlinf/algorithms/losses.py)
- [policy_and_value/policy_online/rlinf/algorithms/registry.py](policy_and_value/policy_online/rlinf/algorithms/registry.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/checkpoint.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/checkpoint.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py](policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [policy_and_value/policy_online/rlinf/utils/distributed.py](policy_and_value/policy_online/rlinf/utils/distributed.py)
- [policy_and_value/policy_online/rlinf/utils/initialize.py](policy_and_value/policy_online/rlinf/utils/initialize.py)
- [policy_and_value/policy_online/rlinf/utils/metric_utils.py](policy_and_value/policy_online/rlinf/utils/metric_utils.py)
- [policy_and_value/policy_online/rlinf/utils/resharding/__init__.py](policy_and_value/policy_online/rlinf/utils/resharding/__init__.py)
- [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py](policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py)
- [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py)

</details>



The **Actor Worker** is the primary component responsible for managing the lifecycle of the Policy model during online Reinforcement Learning (RL). It handles the dual roles of **Inference** (computing log-probabilities for trajectories generated by rollout workers) and **Training** (performing gradient updates using RL algorithms like PPO or GRPO).

RISE supports two major distributed backends for the Actor: **Megatron-LM** (via Megatron Core) and **PyTorch FSDP** (versions 1 and 2).

## Architecture and Lifecycle

Actor workers operate within a distributed RL pipeline managed by the `rlinf` scheduler. They receive `RolloutResult` objects from rollout workers and produce updated model weights that are then resharded and sent back for the next iteration of data collection.

### Core Implementation Classes
- **`MegatronActor`**: Implementation for Megatron-LM backend, supporting Tensor Parallelism (TP), Pipeline Parallelism (PP), and Virtual Pipeline (VP) [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97-101]().
- **`FSDPActor`**: Implementation for PyTorch Fully Sharded Data Parallel backend, optimized for standard HuggingFace-style model definitions [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:63-64]().

### Actor Data Flow
The diagram below illustrates how the Actor interacts with the wider system during one RL iteration.

**Diagram: Actor Worker Iteration Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RL_Iteration["RL Training Iteration"]
        Weight_Update["Weight Update"]
    end

    subgraph "Code Entity Space"
        Channel_Get["Channel.get() [rlinf/scheduler]"]
        Get_Batch["Actor.get_batch()"]
        LogProb["Actor.compute_logprobs()"]
        Train_Step["Actor.train_step()"]
        Reshard["MegatronCoreWeightReshard"]
        Sync_Rollout["Actor.sync_model_to_rollout()"]
    end

    RL_Iteration --> Channel_Get
    Channel_Get --> Get_Batch
    Get_Batch --> LogProb
    LogProb --> Train_Step
    Train_Step --> Weight_Update
    Weight_Update --> Sync_Rollout
    Sync_Rollout --> Reshard
```
**Sources:** [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:100-200](), [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:173-193]()

---

## Training and Loss Computation

The Actor executes the RL optimization step using minibatches derived from rollout data.

### Algorithm Integration
The Actor uses a registry-based system to select loss functions and advantage estimation methods.
- **Advantage Calculation**: Calls `calculate_adv_and_returns` to compute GAE or other advantage metrics [policy_and_value/policy_online/rlinf/algorithms/registry.py]().
- **Policy Loss**: Implements standard PPO loss with clipping and KL penalties. The `compute_ppo_actor_loss` function handles the specific logic for `ratio`, `clipped_ratio`, and `approx_kl` [policy_and_value/policy_online/rlinf/algorithms/losses.py:24-37]().

### Loss Aggregation
Actors support multiple aggregation strategies via `loss_agg_func`:
- `token-mean`: Mean loss across all valid tokens.
- `seq-mean-token-sum`: Mean of (sum of tokens per sequence).
- `seq-mean-token-mean`: Mean of (mean of tokens per sequence).

**Sources:** [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:150-159](), [policy_and_value/policy_online/rlinf/algorithms/losses.py:73-117]()

---

## Distributed Backends

### Megatron-LM Backend
The `MegatronActor` utilizes `MegatronModelManager` to initialize the 3D parallelism environment [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py:107-112]().
- **Model Provider**: `model_provider_func` instantiates `MCoreGPTModel` or legacy `GPTModel` based on configuration [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py:151-188]().
- **Mixed Precision**: Supports FP16 and BF16 via Megatron's `Float16Module` [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py:48-60]().

### FSDP Backend
The `FSDPActor` supports both classic FSDP and the newer FSDP2 (fully_shard) API through a strategy pattern.
- **Strategy Selection**: `FSDPStrategyBase.create` determines whether to use `FSDPStrategy` or `FSDP2Strategy` [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py:47-74]().
- **Wrapping**: The `wrap_model` function applies sharding policies, mixed precision, and activation checkpointing [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py:44-95]().

---

## Memory Management and Offloading

To handle large VLA models, the Actor implements several memory optimization techniques.

### Weight and Optimizer Offloading
Both backends support offloading to CPU memory to free up GPU VRAM during phases where the model is idle (e.g., waiting for rollouts).
- **FSDP Offloading**: `offload_param_and_grad` and `offload_optimizer` move tensors to CPU using `non_blocking=True` [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py:116-148]().
- **Megatron Offloading**: Uses `cpu_weight_swap` to exchange weights between host and device [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:81]().

### Memory Clearing
The `clear_memory` utility is called frequently to trigger `gc.collect()` and `torch.cuda.empty_cache()` [policy_and_value/policy_online/rlinf/utils/utils.py:27]().

---

## Weight Resharding

Since Rollout workers often use different parallelism configurations (e.g., vLLM with TP=1) than Training workers (e.g., Megatron with TP=4, PP=2), the Actor must reshard weights before synchronization.

### Megatron Weight Resharding
The `MegatronCoreWeightReshard` class manages this complexity [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:22-25]().
1. **TP Subgroups**: Creates NCCL groups for ranks that need to merge/split tensor parallel chunks [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:43-56]().
2. **Consolidation**: `gather_and_reshard_model` accumulates virtual pipeline (VP) chunks and gathers across pipeline (PP) ranks [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:70-74]().
3. **Layer Renaming**: Handles the mapping of internal Megatron layer numbering to a flat sequence for the rollout engine [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:88-108]().

**Diagram: Weight Resharding and Sync**
```mermaid
graph LR
    subgraph "Actor (Training Layout)"
        W_TP4["Weights (TP=4, PP=2)"]
    end

    subgraph "Resharding Logic"
        MWR["MegatronCoreWeightReshard"]
        G_PP["Gather PP Ranks"]
        M_TP["Merge TP Chunks"]
    end

    subgraph "Rollout (Inference Layout)"
        W_TP1["Weights (TP=1, PP=1)"]
    end

    W_TP4 --> MWR
    MWR --> G_PP
    G_PP --> M_TP
    M_TP --> W_TP1
```
**Sources:** [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:110-148](), [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:70-71]()

---

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `setup_model_and_optimizer` | `megatron_model_manager.py` | Initializes the distributed model and Adam/DistributedAdam optimizer. |
| `sync_model_to_rollout` | `fsdp_actor_worker.py` | Collects the sharded state dict and sends it to rollout ranks. |
| `compute_logprobs` | `megatron_actor_worker.py` | Performs a forward pass to get log-probs for importance sampling. |
| `optimizer_step` | `megatron_model_manager.py` | Executes the weight update and steps the LR scheduler. |
| `calculate_adv_and_returns` | `registry.py` | Interface for computing RL advantages (GAE, etc.). |

**Sources:** [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py:141-150](), [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:136-164](), [policy_and_value/policy_online/rlinf/hybrid_engines/megatron/megatron_model_manager.py:190-197]()

---

# Page: Rollout Workers and Environment

# Rollout Workers and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/utils/memory_utils.py](dynamics/dynamics_model/utils/memory_utils.py)
- [policy_and_value/policy_online/rlinf/envs/env_manager.py](policy_and_value/policy_online/rlinf/envs/env_manager.py)
- [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py](policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py)
- [policy_and_value/policy_online/rlinf/envs/utils.py](policy_and_value/policy_online/rlinf/envs/utils.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/detokenizer_manager.py](policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/detokenizer_manager.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/sgl_engine.py](policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/sgl_engine.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/tokenizer_manager.py](policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/tokenizer_manager.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/vllm/vllm_0_8_5/executor.py](policy_and_value/policy_online/rlinf/hybrid_engines/vllm/vllm_0_8_5/executor.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/vllm/vllm_0_8_5/worker.py](policy_and_value/policy_online/rlinf/hybrid_engines/vllm/vllm_0_8_5/worker.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/mlp_policy.py](policy_and_value/policy_online/rlinf/models/embodiment/mlp_policy.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/model_utils.py](policy_and_value/policy_online/rlinf/models/embodiment/model_utils.py)
- [policy_and_value/policy_online/rlinf/utils/utils.py](policy_and_value/policy_online/rlinf/utils/utils.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py](policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/server/online_router_worker.py](policy_and_value/policy_online/rlinf/workers/rollout/server/online_router_worker.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/server/server_rollout_worker.py](policy_and_value/policy_online/rlinf/workers/rollout/server/server_rollout_worker.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/sglang/sglang_worker.py](policy_and_value/policy_online/rlinf/workers/rollout/sglang/sglang_worker.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/vllm/vllm_worker.py](policy_and_value/policy_online/rlinf/workers/rollout/vllm/vllm_worker.py)

</details>



The Rollout subsystem in RISE is responsible for generating trajectories by executing the current policy within an environment. This environment can be a physical simulator, a real-world robot interface, or a learned world model (Dynamics Model). Rollout workers act as the bridge between the high-throughput inference engines (vLLM, SGLang) and the RL training loop, managing data collection and formatting for the Actor.

## Rollout Workers Architecture

Rollout workers are implemented as distributed processes that wrap various inference backends. They handle model weight synchronization from the Actor, perform batched inference, and manage the lifecycle of environment interactions.

### Inference Backends
RISE supports three primary backends for rollout generation:
1.  **vLLM Backend**: Optimized for high-throughput LLM/VLA inference using PagedAttention and a customized executor to support weight resharding.
2.  **SGLang Backend**: Utilizes the SGLang Runtime (SRT) for efficient prefix caching and compressed KV cache management.
3.  **HuggingFace Backend**: A fallback and reference implementation, often used for multi-step rollouts and world model integration where specialized kernels are not yet available.

### Data Flow: Environment to Actor
The rollout process follows a cyclic data flow:
1.  **Observation**: The worker retrieves the current state/observation from `RoborlEnv`.
2.  **Inference**: The observation is sent to the inference engine (e.g., `VLLMWorker` or `SGLangWorker`) to predict actions.
3.  **Execution**: Predicted actions are sent back to `RoborlEnv`, which updates the state and returns rewards/terminations.
4.  **Buffering**: Trajectories (obs, actions, rewards, log-probs, values) are collected into a `RolloutResult` or `EmbodiedRolloutResult` object [policy_and_value/policy_online/rlinf/data/io_struct.py:21-32]().
5.  **Submission**: Collected data is pushed to a `Channel` for the Actor to consume during the training phase.

### Rollout System Overview
The following diagram illustrates the interaction between the Rollout Worker, the Inference Engine, and the Environment.

```mermaid
graph TD
    subgraph "Rollout Worker Process"
        RW["VLLMWorker / SGLangWorker"]
        SM["RunningStatusManager"]
    end

    subgraph "Inference Engine"
        VE["VLLMExecutor / SGLang Engine"]
        MW["Model Weights (GPU)"]
    end

    subgraph "Environment Space"
        RE["RoborlEnv (Gym)"]
        DL["LeRobot DataLoader"]
        WM["Dynamics Model (World Model)"]
    end

    RE -- "Observations" --> RW
    RW -- "Inference Request" --> VE
    VE -- "Forward Pass" --> MW
    MW -- "Action Tokens / Chunks" --> VE
    VE -- "Actions" --> RW
    RW -- "Step Action" --> RE
    RE -- "Reward / Next Obs" --> RW
    
    DL -- "Initial States" --> RE
    WM -- "Predicted Next Obs" --> RE
    
    RW -- "Trajectories" --> Actor["Actor (Training)"]

    style RW stroke-width:2px
    style RE stroke-width:2px
```
**Sources:** [policy_and_value/policy_online/rlinf/workers/rollout/vllm/vllm_worker.py:43-72](), [policy_and_value/policy_online/rlinf/workers/rollout/sglang/sglang_worker.py:46-65](), [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py:72-149]()

---

## RoborlEnv and Dataset Integration

`RoborlEnv` is the core environment class that interfaces with the RLinf pipeline. Unlike standard simulators, it is designed to work with robotic datasets in the LeRobot format and can transition between real data and world-model-generated states.

### Key Features of RoborlEnv
- **LeRobot Integration**: It uses `create_dataloader_with_sequential_episode` to fetch trajectories from offline datasets [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py:69]().
- **State Modes**: It tracks whether the current observation is `real_world` (from dataset) or `model_generated` (from the Dynamics Model) [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py:156-157]().
- **Action Chunking**: It handles `chunk_size` logic, allowing the policy to output a sequence of actions for a single observation [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py:122]().

### Data Structures
| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `RoborlEnv` | Main Gym-compatible environment wrapper for VLA tasks. | [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py:72]() |
| `EnvManager` | Manages environment processes and shared memory queues. | [policy_and_value/policy_online/rlinf/envs/env_manager.py:159]() |
| `RolloutRequest` | Input structure containing prompt IDs and sampling params. | [policy_and_value/policy_online/rlinf/data/io_struct.py:32]() |

**Sources:** [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py:105-149](), [policy_and_value/policy_online/rlinf/envs/env_manager.py:189-215]()

---

## Backend Implementation Details

### vLLM Integration
The `VLLMWorker` uses a customized `VLLMExecutor` to bypass vLLM's default multi-processing limitations. This allows the RLinf scheduler to manage worker placement and weight synchronization across the cluster.

- **Weight Synchronization**: The `VLLMWorker` (via `VLLMInnerWorker`) implements `sync_hf_weight` to receive updated model weights from the Actor's group [policy_and_value/policy_online/rlinf/hybrid_engines/vllm/vllm_0_8_5/worker.py:82-107]().
- **FlashInfer**: It optionally enables the FlashInfer sampler for faster token generation [policy_and_value/policy_online/rlinf/workers/rollout/vllm/vllm_worker.py:93-95]().

### SGLang Integration
The `SGLangWorker` leverages a patched version of the SGLang Engine to support RL-specific operations like aborting generations and manual weight loading.

- **Tokenizer Manager**: Patched to return `output_ids` and `text` simultaneously, which is critical for VLA models that use specific tokens for actions [policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/tokenizer_manager.py:35-72]().
- **Engine Control**: Supports `run_task_method` for executing arbitrary logic on the inference workers [policy_and_value/policy_online/rlinf/hybrid_engines/sglang/common/sgl_engine.py:64-68]().

### Code Entity Association
The following diagram maps high-level rollout concepts to specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        Traj["Trajectory Generation"]
        Weights["Weight Loading"]
        EnvInt["Env Interaction"]
    end

    subgraph "Code Entity Space"
        VWorker["VLLMWorker.generate()"]
        SWorker["SGLangWorker.async_generate()"]
        SyncW["VLLMWorker.sync_hf_weight()"]
        REnv["RoborlEnv.step()"]
        EMan["EnvManager.start_simulator()"]
    end

    Traj -.-> VWorker
    Traj -.-> SWorker
    Weights -.-> SyncW
    EnvInt -.-> REnv
    EnvInt -.-> EMan

    VWorker -- calls --> VExec["VLLMExecutor._init_executor()"]
    SWorker -- calls --> SEng["Engine.run_task_method()"]
    REnv -- uses --> LRD["create_dataloader_with_sequential_episode()"]
```
**Sources:** [policy_and_value/policy_online/rlinf/workers/rollout/vllm/vllm_worker.py:155-165](), [policy_and_value/policy_online/rlinf/hybrid_engines/vllm/vllm_0_8_5/executor.py:62-100](), [policy_and_value/policy_online/rlinf/envs/env_manager.py:189-215](), [policy_and_value/policy_online/rlinf/envs/roborl/roborl_env_lerobot.py:69]()

---

## Trajectory Generation and Multi-Step Rollouts

For embodied tasks, RISE supports multi-step rollouts where the policy interacts with a World Model. This is managed primarily in the `MultiStepRolloutWorker`.

1.  **State Initialization**: The worker resets the environment, often sampling from a `template_lerobot_data` to ensure the rollout starts from a valid distribution [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py:160]().
2.  **Hybrid Simulation**: The worker can toggle between real dataset steps and world model steps.
    - If `state_mode == 'real_world'`, the next state is taken from the dataset.
    - If `state_mode == 'model_generated'`, the next state is predicted by the Dynamics Model based on the policy's action [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py:156-158]().
3.  **Reward Calculation**: Rewards are either retrieved from the dataset or computed using a learned Reward Model during world model rollouts [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py:120-124]().

**Sources:** [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py:29-109](), [policy_and_value/policy_online/rlinf/workers/rollout/hf/huggingface_worker.py:151-170]()

---

# Page: Distributed Scheduler and Cluster Management

# Distributed Scheduler and Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/ray_utils/start_ray.sh](policy_and_value/policy_online/ray_utils/start_ray.sh)
- [policy_and_value/policy_online/ray_utils/start_ray_unified_multi_task.sh](policy_and_value/policy_online/ray_utils/start_ray_unified_multi_task.sh)
- [policy_and_value/policy_online/rlinf/scheduler/__init__.py](policy_and_value/policy_online/rlinf/scheduler/__init__.py)
- [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py](policy_and_value/policy_online/rlinf/scheduler/channel/channel.py)
- [policy_and_value/policy_online/rlinf/scheduler/channel/channel_worker.py](policy_and_value/policy_online/rlinf/scheduler/channel/channel_worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/cluster/cluster.py](policy_and_value/policy_online/rlinf/scheduler/cluster/cluster.py)
- [policy_and_value/policy_online/rlinf/scheduler/cluster/node.py](policy_and_value/policy_online/rlinf/scheduler/cluster/node.py)
- [policy_and_value/policy_online/rlinf/scheduler/collective/collective.py](policy_and_value/policy_online/rlinf/scheduler/collective/collective.py)
- [policy_and_value/policy_online/rlinf/scheduler/collective/collective_group.py](policy_and_value/policy_online/rlinf/scheduler/collective/collective_group.py)
- [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/__init__.py](policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/__init__.py)
- [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/scheduler_worker.py](policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/scheduler_worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/__init__.py](policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/__init__.py)
- [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/accelerator.py](policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/accelerator.py)
- [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/amd_gpu.py](policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/amd_gpu.py)
- [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/ascend_npu.py](policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/ascend_npu.py)
- [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/intel_gpu.py](policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/intel_gpu.py)
- [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/nvidia_gpu.py](policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/nvidia_gpu.py)
- [policy_and_value/policy_online/rlinf/scheduler/manager/coll_manager.py](policy_and_value/policy_online/rlinf/scheduler/manager/coll_manager.py)
- [policy_and_value/policy_online/rlinf/scheduler/placement/__init__.py](policy_and_value/policy_online/rlinf/scheduler/placement/__init__.py)
- [policy_and_value/policy_online/rlinf/scheduler/placement/flexible.py](policy_and_value/policy_online/rlinf/scheduler/placement/flexible.py)
- [policy_and_value/policy_online/rlinf/scheduler/placement/node.py](policy_and_value/policy_online/rlinf/scheduler/placement/node.py)
- [policy_and_value/policy_online/rlinf/scheduler/placement/packed.py](policy_and_value/policy_online/rlinf/scheduler/placement/packed.py)
- [policy_and_value/policy_online/rlinf/scheduler/placement/placement.py](policy_and_value/policy_online/rlinf/scheduler/placement/placement.py)
- [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py](policy_and_value/policy_online/rlinf/scheduler/worker/worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py](policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py)
- [policy_and_value/policy_online/rlinf/utils/placement.py](policy_and_value/policy_online/rlinf/utils/placement.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/utils.py](policy_and_value/policy_online/rlinf/workers/rollout/utils.py)

</details>



The RLinf scheduler is the core distributed orchestration layer of RISE, designed to manage large-scale reinforcement learning workloads across heterogeneous clusters. It abstracts physical hardware into logical resource pools, manages worker lifecycles via Ray, and provides high-performance collective communication primitives optimized for model-parallel components.

## Cluster Abstraction and Management

The system uses a singleton `Cluster` class to manage node discovery and resource allocation [policy_and_value/policy_online/rlinf/scheduler/cluster/cluster.py:63-103](). It interfaces with Ray to identify available CPUs and Accelerators across multiple nodes.

### Node and Resource Representation
Resources are organized into `NodeGroupInfo` objects, which categorize nodes by hardware type and labels [policy_and_value/policy_online/rlinf/scheduler/cluster/node.py:99-122](). This allows the scheduler to handle heterogeneous clusters (e.g., a mix of NVIDIA and AMD GPUs) by targeting specific groups for different RL components (Actor vs. Rollout).

- **`NodeInfo`**: Stores metadata for a single physical node, including IP, CPU count, and specific hardware resources [policy_and_value/policy_online/rlinf/scheduler/cluster/node.py:37-64]().
- **`HardwareResource`**: An abstraction for specialized compute, primarily used for Accelerators [policy_and_value/policy_online/rlinf/scheduler/cluster/node.py:64-65]().

### Hardware Abstraction Layer
RLinf supports multiple hardware backends through the `AcceleratorManager` registry [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/accelerator.py:31-44](). This allows the same RL code to run on different architectures by abstracting device enumeration and environment variable setup (e.g., `CUDA_VISIBLE_DEVICES` vs `ROCR_VISIBLE_DEVICES`).

| Accelerator Type | Manager Class | Backend | Environment Variable |
| :--- | :--- | :--- | :--- |
| `NV_GPU` | `NVIDIAGPUManager` | NCCL | `CUDA_VISIBLE_DEVICES` |
| `AMD_GPU` | `AMDGPUManager` | NCCL | `ROCR_VISIBLE_DEVICES` |
| `INTEL_GPU` | `IntelGPUManager` | CCL | `ONEAPI_DEVICE_SELECTOR` |
| `NPU` | `AscendNPUManager` | HCCL | `ASCEND_RT_VISIBLE_DEVICES` |

**Sources:** [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/accelerator.py:21-29](), [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/amd_gpu.py:25-61](), [policy_and_value/policy_online/rlinf/scheduler/hardware/accelerators/intel_gpu.py:25-61]().

## Worker and Group Lifecycle

Distributed logic is encapsulated in `Worker` classes. A `Worker` represents a remote process (Ray Actor) that automatically receives essential distributed environment variables like `MASTER_ADDR`, `RANK`, and `WORLD_SIZE` [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py:99-105]().

### Worker Group Execution
Workers are rarely managed individually; instead, they are launched as a `WorkerGroup` [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py:38-54](). This abstraction allows the driver to call a method on the group, which then executes on all (or a subset of) remote workers.

The `WorkerMeta` metaclass wraps worker methods to catch `SystemExit` and other failures, ensuring that a single worker crash does not silently hang the entire distributed job [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py:47-57]().

### Distributed System Architecture
The following diagram illustrates the relationship between the driver, the `Cluster` manager, and the remote `Worker` entities.

**Diagram: RLinf Distributed Entity Mapping**
```mermaid
graph TD
    subgraph "Driver Process (Natural Language Space)"
        A["Cluster Config (YAML/OmegaConf)"] --> B["Cluster Singleton"]
        B --> C["WorkerGroup.launch()"]
    end

    subgraph "Cluster Management (Code Entity Space)"
        B -- "manages" --> D["NodeGroupInfo"]
        D -- "contains" --> E["NodeInfo"]
        E -- "detects" --> F["HardwareResource"]
    end

    subgraph "Distributed Execution"
        C -- "spawns" --> G["Ray Actors (Worker)"]
        G -- "implements" --> H["_catch_failure_for_cls_func"]
        G -- "initialized via" --> I["WorkerAddress"]
    end

    F -- "abstracted by" --> J["AcceleratorManager"]
```
**Sources:** [policy_and_value/policy_online/rlinf/scheduler/cluster/cluster.py:63-116](), [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py:47-99](), [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py:82-132]().

## Placement Strategies

RLinf provides flexible strategies for mapping workers to physical hardware, which is critical for performance in hybrid training/inference workloads.

1.  **`PackedPlacementStrategy`**: Fills up nodes with workers before moving to the next node. It supports `num_hardware_per_process` (e.g., one worker owning 2 GPUs) and `stride` for non-contiguous allocation [policy_and_value/policy_online/rlinf/scheduler/placement/packed.py:22-107]().
2.  **`NodePlacementStrategy`**: Places workers on specific node ranks, typically used for CPU-bound tasks or specific environment workers [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py:124]().
3.  **Model Parallel Mapping**: The `RankMapper` utility translates between different parallelism configurations, such as mapping a 1D Actor rank to a 2D (DP, TP) Rollout rank during weight synchronization [policy_and_value/policy_online/rlinf/workers/rollout/utils.py:88-116]().

**Sources:** [policy_and_value/policy_online/rlinf/scheduler/placement/packed.py:92-140](), [policy_and_value/policy_online/rlinf/workers/rollout/utils.py:133-159]().

## Communication Infrastructure

RLinf provides two primary communication patterns: Collective Groups for synchronous tensor operations and Channels for asynchronous data passing.

### Collective Groups
The `CollectiveGroup` abstraction enables workers to perform `send` and `recv` operations that handle serializable objects, tensors, or dictionaries of tensors [policy_and_value/policy_online/rlinf/scheduler/collective/collective_group.py:117-156](). It manages internal `CollectiveWorkQueue` threads to ensure communication does not block the main execution thread unless requested [policy_and_value/policy_online/rlinf/scheduler/collective/collective_group.py:37-60]().

### Channels
`Channel` is a FIFO queue-like primitive for inter-worker communication, supporting both intra-node (local) and inter-node (distributed) data flow [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py:35-54](). 

- **Key-based Routing**: Data can be put/got using specific keys, allowing targeted communication between specific worker pairs [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py:50-51]().
- **Weight-based Batching**: Supports `get_batch(target_weight=X)` to retrieve multiple items based on priority or size [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py:52-53]().

**Diagram: Communication Data Flow**
```mermaid
sequenceDiagram
    participant W1 as "Worker (Producer)"
    participant CH as "Channel (Ray Actor)"
    participant W2 as "Worker (Consumer)"

    W1->>CH: "channel.put(data, weight=1)"
    Note over CH: "Queueing in ChannelWorker"
    W2->>CH: "channel.get(async_op=True)"
    CH-->>W2: "AsyncWork handle"
    W2->>W2: "async_work.wait()"
    CH->>W2: "Return data"
```
**Sources:** [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py:139-153](), [policy_and_value/policy_online/rlinf/scheduler/collective/collective_group.py:172-194]().

## Dynamic Resource Allocation

The scheduler supports dynamic adjustment of resources through the `CollectiveManager` and `WorkerGroup` interfaces. When a `WorkerGroup` is launched, it computes a global `master_addr` (usually the IP of Rank 0) and distributes it to all members to facilitate the initialization of `torch.distributed` process groups [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py:158-185]().

For RL workloads, this enables "Time-Division Multiplexing" (switching a GPU between training and rollout) or "Space-Division Multiplexing" (partitioning a node between Actor and Rollout workers) as defined in the auto-placement configurations [policy_and_value/policy_online/rlinf/scheduler/placement/packed.py:53-88]().

**Sources:** [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py:156-180](), [policy_and_value/policy_online/rlinf/scheduler/cluster/cluster.py:162-173]().

---

# Page: RL Algorithms: PPO, Advantages, and Loss Functions

# RL Algorithms: PPO, Advantages, and Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/rlinf/algorithms/advantages.py](policy_and_value/policy_online/rlinf/algorithms/advantages.py)
- [policy_and_value/policy_online/rlinf/algorithms/losses.py](policy_and_value/policy_online/rlinf/algorithms/losses.py)
- [policy_and_value/policy_online/rlinf/algorithms/registry.py](policy_and_value/policy_online/rlinf/algorithms/registry.py)
- [policy_and_value/policy_online/rlinf/utils/distributed.py](policy_and_value/policy_online/rlinf/utils/distributed.py)
- [policy_and_value/policy_online/rlinf/utils/initialize.py](policy_and_value/policy_online/rlinf/utils/initialize.py)
- [policy_and_value/policy_online/rlinf/utils/metric_utils.py](policy_and_value/policy_online/rlinf/utils/metric_utils.py)
- [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py)

</details>



This page details the implementation of reinforcement learning (RL) algorithms within the RISE framework, specifically focusing on the policy optimization logic, advantage estimation, and the modular registry system for loss functions. The system is designed to support high-dimensional Vision-Language-Action (VLA) models through distributed Proximal Policy Optimization (PPO) and Group Relative Policy Optimization (GRPO).

## RL Algorithm Registry Pattern

RISE utilizes a registry pattern to decouple the high-level training loop in the Actor workers from specific mathematical implementations of RL objectives. This allows for pluggable advantage estimators and loss functions.

*   **Advantage Registry**: Maps strings (e.g., `"gae"`, `"grpo"`, `"reinpp"`) to functions that compute advantages and returns [policy_and_value/policy_online/rlinf/algorithms/registry.py:30-41]().
*   **Loss Registry**: Maps strings (e.g., `"ppo"`) to functions that compute the surrogate objective and associated metrics [policy_and_value/policy_online/rlinf/algorithms/registry.py:56-68]().
*   **Unified Entry Points**: The functions `calculate_adv_and_returns` and `policy_loss` serve as the primary interfaces used by `MegatronActor` and `FSDPActor` [policy_and_value/policy_online/rlinf/algorithms/registry.py:77-118]().

### Registry Data Flow
The following diagram illustrates how the registry bridges configuration names to specific code implementations.

**Registry-to-Code Mapping**
```mermaid
graph TD
    subgraph "Registry Entry Points"
        ALGO_REG["rlinf.algorithms.registry"]
        CALC_ADV["calculate_adv_and_returns()"]
        POL_LOSS["policy_loss()"]
    end

    subgraph "Advantage Implementations"
        GAE["compute_gae_advantages_and_returns()"]
        GRPO["compute_grpo_advantages()"]
        REINPP["compute_reinpp_advantages()"]
    end

    subgraph "Loss Implementations"
        PPO_ACTOR["compute_ppo_actor_loss()"]
        PPO_CRITIC["compute_ppo_critic_loss()"]
    end

    ALGO_REG --> CALC_ADV
    ALGO_REG --> POL_LOSS

    CALC_ADV -- "adv_type='gae'" --> GAE
    CALC_ADV -- "adv_type='grpo'" --> GRPO
    CALC_ADV -- "adv_type='reinpp'" --> REINPP

    POL_LOSS -- "loss_type='ppo'" --> PPO_ACTOR
    POL_LOSS -- "loss_type='ppo'" --> PPO_CRITIC
```
Sources: [policy_and_value/policy_online/rlinf/algorithms/registry.py:1-118](), [policy_and_value/policy_online/rlinf/algorithms/advantages.py:24-187](), [policy_and_value/policy_online/rlinf/algorithms/losses.py:24-130]()

## Advantage Estimation

### Generalized Advantage Estimation (GAE)
The GAE implementation calculates advantages by iterating backward through trajectories. It supports both critic-based estimation and "critic-free" modes (where $\lambda=1, \gamma=1$) [policy_and_value/policy_online/rlinf/algorithms/advantages.py:61-65]().

The core recursion logic for $\delta_t$ and $GAE_t$:
1.  Compute temporal difference error: $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ [policy_and_value/policy_online/rlinf/algorithms/advantages.py:70-74]().
2.  Update GAE: $GAE_t = \delta_t + \gamma \lambda GAE_{t+1}$ [policy_and_value/policy_online/rlinf/algorithms/advantages.py:76]().
3.  Compute returns: $Returns_t = GAE_t + V(s_t)$ [policy_and_value/policy_online/rlinf/algorithms/advantages.py:77]().

### Group Relative Policy Optimization (GRPO)
For tasks utilizing group-based comparisons (common in reasoning or diverse action sampling), GRPO computes advantages by normalizing rewards within a group of samples generated from the same prompt [policy_and_value/policy_online/rlinf/algorithms/advantages.py:107-117]().

Sources: [policy_and_value/policy_online/rlinf/algorithms/advantages.py:25-121]()

## PPO Loss Functions

The PPO implementation is split into Actor (policy) and Critic (value) loss functions, both located in `rlinf.algorithms.losses`.

### Actor Loss (Policy Gradient)
The `compute_ppo_actor_loss` function implements the clipped surrogate objective:
*   **Probability Ratio**: $\exp(logprobs - old\_logprobs)$ [policy_and_value/policy_online/rlinf/algorithms/losses.py:75]().
*   **Clipping**: Supports asymmetric clipping via `clip_ratio_low` and `clip_ratio_high` [policy_and_value/policy_online/rlinf/algorithms/losses.py:78]().
*   **Dual Clipping**: An optional `clip_ratio_c` can be applied to further bound the loss when advantages are large [policy_and_value/policy_online/rlinf/algorithms/losses.py:85-89]().

### Critic Loss (Value Function)
The `compute_ppo_critic_loss` function ensures stable value updates:
*   **Value Clipping**: Clips the predicted value $V_{\theta}$ relative to the previous value $V_{old}$ to prevent drastic updates [policy_and_value/policy_online/rlinf/algorithms/losses.py:155-157]().
*   **Huber Loss**: Uses Huber loss instead of MSE for robustness against outliers in return targets [policy_and_value/policy_online/rlinf/algorithms/losses.py:159-164]().
*   **Explained Variance**: Calculates the fraction of return variance explained by the critic, a key diagnostic metric [policy_and_value/policy_online/rlinf/algorithms/losses.py:171-187]().

Sources: [policy_and_value/policy_online/rlinf/algorithms/losses.py:24-188]()

## Implementation in Actor Workers

The `MegatronActor` and `FSDPActor` classes orchestrate the execution of these algorithms during the training loop.

### Training Loop Integration
1.  **KL Penalty**: During the forward pass, a KL penalty (controlled by `kl_beta` and `kl_penalty_type`) is optionally added to the rewards to prevent the policy from drifting too far from a reference model [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:147-148]().
2.  **Entropy Bonus**: If `entropy_bonus > 0`, an entropy term is calculated to encourage exploration [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:129-131]().
3.  **Loss Aggregation**: Supports multiple aggregation strategies: `token-mean`, `seq-mean-token-sum`, or `seq-mean-token-mean` [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:150-155]().

### Distributed Metrics
Metrics are aggregated across Data Parallel (DP) groups using `compute_rollout_metrics`. This function performs `all_reduce` operations to synchronize advantages, rewards, and sequence lengths across the cluster [policy_and_value/policy_online/rlinf/utils/distributed.py:33-115]().

**Actor Algorithm Data Flow**
```mermaid
graph LR
    subgraph "Actor Worker (Megatron/FSDP)"
        direction TB
        FWD["Model Forward Pass"]
        ADV_CALL["calculate_adv_and_returns()"]
        LOSS_CALL["policy_loss()"]
    end

    subgraph "rlinf.algorithms"
        GAE_FN["compute_gae_advantages_and_returns"]
        PPO_FN["compute_ppo_actor_loss"]
    end

    subgraph "Metrics"
        DIST_METRIC["compute_rollout_metrics()"]
    end

    FWD --> ADV_CALL
    ADV_CALL --> GAE_FN
    GAE_FN --> LOSS_CALL
    LOSS_CALL --> PPO_FN
    PPO_FN --> DIST_METRIC
```
Sources: [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:120-160](), [policy_and_value/policy_online/rlinf/utils/distributed.py:33-115](), [policy_and_value/policy_online/rlinf/utils/metric_utils.py:45-100]()

## Summary Table of Hyperparameters

| Parameter | Code Reference | Description |
| :--- | :--- | :--- |
| `ratio_clip_eps` | [megatron_actor_worker.py:132]() | Standard PPO clipping epsilon. |
| `kl_beta` | [megatron_actor_worker.py:147]() | Weight of the KL divergence penalty. |
| `gae_lambda` | [advantages.py:49]() | Smoothing parameter for GAE. |
| `entropy_bonus` | [megatron_actor_worker.py:130]() | Coefficient for exploration incentive. |
| `clip_ratio_c` | [losses.py:31]() | Dual clipping coefficient for PPO. |
| `huber_delta` | [losses.py:125]() | Threshold for transition from quadratic to linear loss. |

Sources: [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:120-150](), [policy_and_value/policy_online/rlinf/algorithms/losses.py:24-140](), [policy_and_value/policy_online/rlinf/algorithms/advantages.py:25-55]()

---

# Page: Dynamics Model (World Model)

# Dynamics Model (World Model)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/configs/ltx_model/box_1.yaml](dynamics/dynamics_model/configs/ltx_model/box_1.yaml)
- [dynamics/dynamics_model/configs/ltx_model/finetune.yaml](dynamics/dynamics_model/configs/ltx_model/finetune.yaml)
- [dynamics/dynamics_model/configs/ltx_model/infer.yaml](dynamics/dynamics_model/configs/ltx_model/infer.yaml)
- [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml](dynamics/dynamics_model/configs/ltx_model/pretrain.yaml)
- [dynamics/dynamics_model/infer.py](dynamics/dynamics_model/infer.py)
- [dynamics/dynamics_model/main.py](dynamics/dynamics_model/main.py)
- [dynamics/dynamics_model/main_task.py](dynamics/dynamics_model/main_task.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py)

</details>



The Dynamics Model in RISE serves as a **World Model**, enabling the system to predict future visual states and robot actions based on current observations and proposed action sequences. Built upon the **LTX-Video** architecture, it leverages a 3D transformer backbone and Flow Matching to perform video-to-video rollouts. These rollouts are critical for online reinforcement learning, allowing the agent to "imagine" outcomes and compute rewards without constant real-world interaction.

### System Overview

The world model is centered around the `LTXVideoTransformer3DModel`, which processes spatio-temporal latents. It takes a history of frames (typically 4 frames) and an action chunk to predict a sequence of future frames (typically 25-50 frames) [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:135-137]().

The following diagram illustrates the high-level data flow from raw observations to predicted world states:

**World Model Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        OBS["observation.images (v, c, t, h, w)"]
        ACT["Action Tokens (ActionChunk)"]
        TXT["T5 Text Prompt"]
    end

    subgraph "Latent Encoding"
        VAE_ENC["AutoencoderKLLTXVideo (Encoder)"]
        T5_ENC["T5EncoderModel"]
    end

    subgraph "Dynamics Core"
        TRANS["LTXVideoTransformer3DModel"]
        FLOW["FlowMatchEulerDiscreteScheduler"]
    end

    subgraph "Output Space"
        VAE_DEC["AutoencoderKLLTXVideo (Decoder)"]
        PRED_VID["Predicted Video Frames"]
    end

    OBS --> VAE_ENC
    ACT --> TRANS
    TXT --> T5_ENC
    VAE_ENC --> TRANS
    T5_ENC --> TRANS
    TRANS --> FLOW
    FLOW --> VAE_DEC
    VAE_DEC --> PRED_VID
```
**Sources:** [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:21-32](), [dynamics/dynamics_model/infer.py:55-120]()

---

### Component Relationships

The world model is not a single model but a pipeline of integrated components managed by the `CustomPipeline` class [dynamics/dynamics_model/infer.py:116-118]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Backbone** | `LTXVideoTransformer3DModel` | 3D Transformer that predicts noise/velocity for flow matching [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:27](). |
| **Encoder/Decoder** | `AutoencoderKLLTXVideo` | Compresses video into spatio-temporal latents and decodes them back to pixels [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:25](). |
| **Action Expert** | `action_expert` config | An optional specialized branch within the transformer to process robot joint states or actions [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:121-124](). |
| **Scheduler** | `FlowMatchEulerDiscreteScheduler` | Manages the ODE solver for Flow Matching during inference [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:29](). |
| **Conditioning** | `T5EncoderModel` | Provides text-based semantic conditioning for the video generation [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:23](). |

---

### Core Subsystems

#### [Dynamics Model Architecture](#5.1)
The architecture utilizes spatio-temporal patching and Rotary Positional Embeddings (RoPE). It is designed to handle multi-view camera inputs (e.g., `head_rgb`, `left_wrist_rgb`, `right_wrist_rgb`) by stacking them into a single tensor for the transformer [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:135](). For details, see [Dynamics Model Architecture](#5.1).

#### [Dynamics Model Training](#5.2)
Training is split into pre-training on large-scale robotic datasets and fine-tuning on task-specific data. The process uses the `Trainer` class found in `runner/` scripts, utilizing **DeepSpeed Stage 2** and **BFloat16** precision for efficiency [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:170-180](). The objective is a Flow Matching loss on the video latents. For details, see [Dynamics Model Training](#5.2).

#### [Dynamics Model Inference and Integration](#5.3)
In production, the `DynamicsModel` class wraps the complex `CustomPipeline` to provide a simplified `infer()` interface for the RL actor [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:24-29](). It normalizes actions using pre-computed statistics (`NORM_SET`) before passing them to the diffusion core [dynamics/dynamics_model/infer.py:174-190](). For details, see [Dynamics Model Inference and Integration](#5.3).

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entrypoints"
        M["main.py / main_task.py"]
        INF["infer.py"]
    end

    subgraph "Core Classes"
        TR["Trainer (runner/finetune_trainer.py)"]
        DM["DynamicsModel (modules/dynamics_model.py)"]
        CP["CustomPipeline (models/pipeline/custom_pipeline.py)"]
    end

    subgraph "Configuration"
        CFG["finetune.yaml / pretrain.yaml"]
    end

    M --> TR
    INF --> CP
    DM --> CP
    CFG -.-> TR
    CFG -.-> CP
```
**Sources:** [dynamics/dynamics_model/main.py:27-38](), [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:129-135]()

---
**Sources:**
- [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:1-182]()
- [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:1-181]()
- [dynamics/dynamics_model/infer.py:1-200]()
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:1-186]()
- [dynamics/dynamics_model/main.py:1-45]()

---

# Page: Dynamics Model Architecture

# Dynamics Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/models/action_patches/patches.py](dynamics/dynamics_model/models/action_patches/patches.py)
- [dynamics/dynamics_model/models/ltx_models/action_encoder_control.py](dynamics/dynamics_model/models/ltx_models/action_encoder_control.py)
- [dynamics/dynamics_model/models/ltx_models/autoencoder_kl_ltx.py](dynamics/dynamics_model/models/ltx_models/autoencoder_kl_ltx.py)
- [dynamics/dynamics_model/models/ltx_models/ltx_attention_processor.py](dynamics/dynamics_model/models/ltx_models/ltx_attention_processor.py)
- [dynamics/dynamics_model/models/pipeline/custom_pipeline.py](dynamics/dynamics_model/models/pipeline/custom_pipeline.py)
- [dynamics/dynamics_model/utils/data_utils.py](dynamics/dynamics_model/utils/data_utils.py)

</details>



The RISE dynamics model is a high-fidelity world model designed to predict future video frames and robotic states based on current observations and sequences of actions. It is built upon the **LTX-Video** architecture, a 3D transformer-based diffusion model, which has been extended with a specialized **Action Expert** to handle robotic control signals.

## Core Architecture: LTXVideoTransformer3DModel

The central component of the dynamics system is the `LTXVideoTransformer3DModel`. It operates on spatio-temporal latents to generate video sequences through a flow-matching objective.

### Spatio-Temporal Patching
The model processes video data by converting it into patches across both space and time.
*   **Spatial Patching**: Images are divided into $32 \times 32$ or $16 \times 16$ patches.
*   **Temporal Patching**: Frames are grouped into temporal patches (e.g., `patch_size_t=1`), allowing the model to process sequences as 3D volumes.
*   **Packing**: Latents are flattened and packed into a sequence of tokens before being fed into the transformer blocks `[dynamics/dynamics_model/utils/data_utils.py:119-126]()`.

### VAE-based Latent Encoding
RISE utilizes a Causal 3D VAE (`AutoencoderKLLTXVideo`) to compress high-resolution video into a compact latent space.
*   **Causal Convolutions**: The encoder and decoder use `LTXVideoCausalConv3d`, ensuring that information from future frames does not leak into the encoding of past frames `[dynamics/dynamics_model/models/ltx_models/autoencoder_kl_ltx.py:33-81]()`.
*   **Normalization**: Latents are normalized using mean and standard deviation statistics before being processed by the transformer `[dynamics/dynamics_model/utils/data_utils.py:118-125]()`.

## Action Expert Integration

To condition video generation on robot actions, RISE introduces a parallel "Action Expert" pathway. This allows the model to understand the causal relationship between a specific action sequence and the resulting visual change.

### Implementation Detail
The `add_action_expert` function injects specialized transformer blocks into the LTX architecture `[dynamics/dynamics_model/models/action_patches/patches.py:174-194]()`.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Action Projection** | `action_proj_in` | Projects raw action vectors (e.g., 14-dim) to the transformer's inner dimension `[dynamics/dynamics_model/models/action_patches/patches.py:205-205]()`. |
| **Action RoPE** | `ActionRotaryPosEmbed` | Applies 1D Rotary Positional Embeddings to the action sequence to maintain temporal order `[dynamics/dynamics_model/models/action_patches/patches.py:13-60]()`. |
| **Action Transformer** | `ActionTransformerBlock` | A modified block that performs self-attention on actions and cross-attention with video latents `[dynamics/dynamics_model/models/action_patches/patches.py:66-101]()`. |
| **Conditioning** | `action_time_embed` | Uses `AdaLayerNormSingle` to condition action features on the diffusion timestep `[dynamics/dynamics_model/models/action_patches/patches.py:207-207]()`. |

### Action-Video Data Flow
The following diagram illustrates how actions and video latents are merged within the transformer blocks.

**Transformer Action-Video Fusion**
```mermaid
graph TD
    subgraph "Video Pathway"
        V_IN["Video Latents (B, N_v, D)"] --> V_NORM["RMSNorm"]
        V_NORM --> V_ATTN["Self-Attention (LTXVideoAttentionProcessor2_0)"]
    end

    subgraph "Action Pathway"
        A_IN["Action States (B, N_a, C)"] --> A_PROJ["action_proj_in (Linear)"]
        A_PROJ --> A_ROPE["ActionRotaryPosEmbed"]
        A_ROPE --> A_BLOCK["ActionTransformerBlock"]
    end

    V_ATTN --> CROSS["Cross-Attention"]
    A_BLOCK --> CROSS
    CROSS --> V_OUT["Predicted Latents"]

    Sources["Sources: dynamics/dynamics_model/models/action_patches/patches.py:127-170, dynamics/dynamics_model/models/ltx_models/action_encoder_control.py:196-215"]
```

## Inference Pipeline: CustomPipeline

The `CustomPipeline` class manages the denoising loop and the transition from latent space back to pixel space.

### Key Functions
*   **`__call__`**: The main entry point. It handles the generation of latents from noise using a `FlowMatchEulerDiscreteScheduler` `[dynamics/dynamics_model/models/pipeline/custom_pipeline.py:172-172]()`.
*   **`retrieve_timesteps`**: Sets up the noise schedule for the diffusion process `[dynamics/dynamics_model/models/pipeline/custom_pipeline.py:79-135]()`.
*   **`decode_latents`**: Uses the VAE decoder to convert denoised latents back into a sequence of RGB images `[dynamics/dynamics_model/utils/data_utils.py:132-158]()`.

### The Inference Loop
The inference loop iteratively refines a noise tensor into a coherent video sequence conditioned on an initial frame and an action sequence.

**Dynamics Inference Flow**
```mermaid
sequenceDiagram
    participant P as CustomPipeline
    participant T as LTXVideoTransformer3DModel
    participant S as FlowMatchEulerDiscreteScheduler
    participant V as AutoencoderKLLTXVideo

    P->>S: retrieve_timesteps(num_inference_steps)
    P->>P: gen_noise_from_condition_frame_latent()
    loop For each timestep t
        P->>T: forward(latents, action_states, t, prompt_embeds)
        T->>T: Apply ActionExpert blocks
        T-->>P: noise_pred
        P->>S: step(noise_pred, t, latents)
        S-->>P: prev_latents
    end
    P->>V: decode(latents)
    V-->>P: video_frames (B, C, F, H, W)

    Sources["Sources: dynamics/dynamics_model/models/pipeline/custom_pipeline.py:172-250, dynamics/dynamics_model/utils/data_utils.py:132-158"]
```

## Technical Specifications

### Positional Embeddings
The model uses two types of positional embeddings:
1.  **3D RoPE**: For video latents, capturing height, width, and time dimensions `[dynamics/dynamics_model/models/ltx_models/action_encoder_control.py:196-215]()`.
2.  **1D Sincos/RoPE**: For the action sequence and text prompts, ensuring temporal and semantic alignment `[dynamics/dynamics_model/models/ltx_models/action_encoder_control.py:58-76]()`.

### Conditioning Mechanism
The model is conditioned on:
*   **Text**: Encoded via a T5 or similar text encoder into `prompt_embeds` `[dynamics/dynamics_model/utils/data_utils.py:17-43]()`.
*   **Actions**: Processed through the `ActionExpert` transformer blocks.
*   **Initial Frame**: The first frame of the sequence is typically provided as a "clean" latent to anchor the generation `[dynamics/dynamics_model/utils/data_utils.py:36-36]()`.

Sources:
- `dynamics/dynamics_model/models/ltx_models/action_encoder_control.py`
- `dynamics/dynamics_model/models/ltx_models/autoencoder_kl_ltx.py`
- `dynamics/dynamics_model/models/action_patches/patches.py`
- `dynamics/dynamics_model/models/pipeline/custom_pipeline.py`
- `dynamics/dynamics_model/utils/data_utils.py`

---

# Page: Dynamics Model Training

# Dynamics Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/configs/ltx_model/box_1.yaml](dynamics/dynamics_model/configs/ltx_model/box_1.yaml)
- [dynamics/dynamics_model/configs/ltx_model/finetune.yaml](dynamics/dynamics_model/configs/ltx_model/finetune.yaml)
- [dynamics/dynamics_model/configs/ltx_model/infer.yaml](dynamics/dynamics_model/configs/ltx_model/infer.yaml)
- [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml](dynamics/dynamics_model/configs/ltx_model/pretrain.yaml)
- [dynamics/dynamics_model/data/data_finetune.py](dynamics/dynamics_model/data/data_finetune.py)
- [dynamics/dynamics_model/data/data_pretrain.py](dynamics/dynamics_model/data/data_pretrain.py)
- [dynamics/dynamics_model/runner/finetune_trainer.py](dynamics/dynamics_model/runner/finetune_trainer.py)
- [dynamics/dynamics_model/runner/pretrain_trainer.py](dynamics/dynamics_model/runner/pretrain_trainer.py)
- [dynamics/dynamics_model/task_finetune.sh](dynamics/dynamics_model/task_finetune.sh)
- [dynamics/dynamics_model/train_task_centric.sh](dynamics/dynamics_model/train_task_centric.sh)

</details>



The dynamics model in RISE is a world model based on the LTX-Video architecture, designed to predict future video frames and robot actions conditioned on current observations and past history. The training pipeline supports both large-scale pre-training on diverse datasets and task-specific fine-tuning. It utilizes a flow-matching objective and is integrated with the `Accelerate` and `DeepSpeed` libraries for distributed multi-GPU execution.

## Trainer Lifecycle and Initialization

The training process is managed by the `Trainer` class, implemented in both `pretrain_trainer.py` and `finetune_trainer.py`. The lifecycle follows a standard distributed training pattern:

1.  **Configuration Loading**: Loads hyperparameters from YAML files (e.g., `pretrain.yaml` or `finetune.yaml`) [dynamics/dynamics_model/runner/pretrain_trainer.py:152-158]().
2.  **Distributed Setup**: Initializes the `accelerate.Accelerator` with support for DeepSpeed ZeRO-2, mixed precision (bf16), and NCCL backends [dynamics/dynamics_model/runner/finetune_trainer.py:176-196]().
3.  **Model Instantiation**: Loads the VAE, text encoder (T5), and the core `LTXVideoTransformer3DModel` diffusion backbone [dynamics/dynamics_model/runner/pretrain_trainer.py:54]().
4.  **Optimizer & Scheduler**: Configures AdamW with weight decay and a `constant_with_warmup` learning rate schedule [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:73-91]().

### System Architecture: Trainer Entities

The following diagram maps the logical training components to their specific code implementations.

```mermaid
graph TD
    subgraph "Training Lifecycle (runner/)"
        A["Trainer Class"] --> B["_init_distributed()"]
        A --> C["_init_logging()"]
        A --> D["train() loop"]
        D --> E["forward_pass()"]
    end

    subgraph "Core Models (models/)"
        E --> F["LTXVideoTransformer3DModel"]
        E --> G["AutoencoderKLLTXVideo"]
        E --> H["T5EncoderModel"]
    end

    subgraph "Data Pipeline (data/)"
        D --> I["CustomLeRobotDataset"]
        I --> J["TwoTaskBatchSampler"]
    end

    subgraph "External Libraries"
        B --> K["accelerate.Accelerator"]
        B --> L["DeepSpeedPlugin"]
        E --> M["FlowMatchEulerDiscreteScheduler"]
    end
```
Sources: [dynamics/dynamics_model/runner/pretrain_trainer.py:115-174](), [dynamics/dynamics_model/runner/finetune_trainer.py:95-174](), [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:20-32]()

## Multi-Task Batch Sampling

For pre-training, RISE uses a specialized `TwoTaskBatchSampler` to ensure diverse task representation within a single training batch.

*   **Mechanism**: The sampler builds a mapping from task IDs to dataset indices [dynamics/dynamics_model/runner/pretrain_trainer.py:83]().
*   **Sampling Strategy**: In every iteration, it randomly selects two distinct tasks and draws an equal number of samples (`batch_size // 2`) from each task [dynamics/dynamics_model/runner/pretrain_trainer.py:88-94]().
*   **Goal**: This prevents the model from collapsing into a single task's distribution during large-scale pre-training across multiple robot domains.

Sources: [dynamics/dynamics_model/runner/pretrain_trainer.py:77-104]()

## Flow Matching Objective

The dynamics model is trained using a **Flow Matching** objective rather than standard DDPM diffusion. This approach regresses the velocity field that transforms noise into the target data distribution.

*   **Timestep Sampling**: Timesteps are sampled using a `logit_normal` weighting scheme to focus training on perceptually relevant noise levels [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:94-98]().
*   **Loss Calculation**: The model predicts the vector field (velocity), and the loss is computed as the Mean Squared Error (MSE) between the predicted flow and the ground truth flow [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:29]().
*   **Pixel-wise Timestep**: The configuration supports `pixel_wise_timestep`, allowing for finer-grained control over the diffusion process across different patches of the video [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:100]().

Sources: [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:94-100](), [dynamics/dynamics_model/runner/pretrain_trainer.py:34-40]()

## Video and Action Loss

The model is capable of multi-modal prediction, outputting both future video frames and the corresponding robot actions.

| Training Mode | Description | Key Config |
| :--- | :--- | :--- |
| **Video Only** | Focuses on predicting future latents for video frames. | `train_mode: 'video_only'` [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:37]() |
| **Joint Training** | Predicts both video and actions, weighted by `action_loss_scale`. | `action_loss_scale: 1.0` [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:38]() |
| **Action Chunking** | Predicts a sequence of future actions (e.g., 25-50 steps). | `action_chunk: 50` [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:136]() |

### Data Flow for Training Pass

```mermaid
sequenceDiagram
    participant D as CustomLeRobotDataset
    participant T as Trainer
    participant V as VAE (AutoencoderKLLTXVideo)
    participant M as LTXVideoTransformer3DModel

    D->>T: Batch (Images, Actions, States, Captions)
    T->>V: Encode target images to latents
    T->>T: Generate noise & blend with latents (Flow Matching)
    T->>M: Forward (Noisy Latents, Actions, Text Embeds)
    M-->>T: Predicted Velocity / Noise
    T->>T: Compute MSE Loss (Video + Action)
    T->>T: Backward Pass (Accelerate/DeepSpeed)
```
Sources: [dynamics/dynamics_model/runner/pretrain_trainer.py:54-55](), [dynamics/dynamics_model/data/data_finetune.py:61-123](), [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:13-38]()

## Distributed Training with Accelerate/DeepSpeed

The training pipeline is optimized for high-performance computing clusters using `accelerate`.

*   **DeepSpeed ZeRO-2**: Used to shard optimizer states and gradients across GPUs, significantly reducing VRAM consumption [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:172-174]().
*   **Mixed Precision**: Training is performed in `bf16` to maintain numerical stability while increasing throughput [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:47]().
*   **Gradient Checkpointing**: Enabled to allow for larger batch sizes or longer temporal windows by recomputing activations during the backward pass [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:67]().
*   **NCCL Timeout**: Configured to 600 seconds to prevent training hangs during heavy data loading or validation phases [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:51]().

### Execution Commands
Pre-training is typically launched via `train_task_centric.sh`, while fine-tuning uses `task_finetune.sh`. Both scripts wrap a call to `accelerate launch` [dynamics/dynamics_model/task_finetune.sh:1](), [dynamics/dynamics_model/train_task_centric.sh:1]().

Sources: [dynamics/dynamics_model/runner/finetune_trainer.py:186-196](), [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:170-182]()

---

# Page: Dynamics Model Inference and Integration

# Dynamics Model Inference and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/packages/openpi-client/src/openpi_client/image_tools.py](deploy/packages/openpi-client/src/openpi_client/image_tools.py)
- [dynamics/dynamics_model/infer.py](dynamics/dynamics_model/infer.py)
- [dynamics/dynamics_model/main.py](dynamics/dynamics_model/main.py)
- [dynamics/dynamics_model/main_task.py](dynamics/dynamics_model/main_task.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py](policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py)

</details>



The dynamics model (world model) in RISE is used to predict future visual observations and state transitions based on current observations and proposed actions. At inference time, it serves two primary purposes: standalone video prediction for validation and integration into the online RL loop as a `DynamicsModel` and `RewardModel` for rollout generation and evaluation.

## Inference Entrypoints and Standalone Execution

Standalone inference is primarily handled by `dynamics/dynamics_model/infer.py`. This script serves as a testbed for verifying the trained model's ability to generate coherent future video sequences.

### The Inference Pipeline
The inference process utilizes a `pipeline_class` (typically `CustomPipeline`) that orchestrates the interaction between the diffusion model, VAE, and condition models [dynamics/dynamics_model/infer.py:112-119]().

1.  **Model Loading**: The `prepare_model` function initializes the tokenizer, text encoder (e.g., SigLIP/Gemma), VAE, and the core 3D Transformer diffusion model [dynamics/dynamics_model/infer.py:53-120]().
2.  **Observation Preprocessing**: Input images are loaded, resized (typically to 256x192), and normalized to the $[-1, 1]$ range [dynamics/dynamics_model/infer.py:123-140]().
3.  **Action Token Conditioning**: Actions are normalized using predefined statistics (`NORM_SET`) and padded to a fixed sequence length (e.g., 30 tokens) before being passed as conditioning to the model [dynamics/dynamics_model/infer.py:174-193]().
4.  **Denoising Loop**: The `pipe.infer` method executes the flow-matching or diffusion denoising process to generate latent representations of future frames [dynamics/dynamics_model/infer.py:198-204]().

### Data Flow for Standalone Inference
The following diagram illustrates the flow from raw image files and action tokens to the generated video.

**Inference Data Flow**
```mermaid
graph TD
    subgraph Input_Space ["Input Space"]
        IMG["Image Root (PNGs)"]
        ACT["Action Tokens (.pt)"]
        PRM["Text Prompt"]
    end

    subgraph Preprocessing ["dynamics/dynamics_model/infer.py"]
        LOAD_IMG["load_images()"]
        NORM_ACT["Action Normalization"]
    end

    subgraph Model_Entities ["Model Entities"]
        VAE["VAE (Encoder/Decoder)"]
        DIFF["Diffusion Model (Transformer3D)"]
        SCHED["Diffusion Scheduler"]
        PIPE["CustomPipeline"]
    end

    IMG --> LOAD_IMG
    ACT --> NORM_ACT
    LOAD_IMG -- "v,c,t,h,w" --> PIPE
    NORM_ACT -- "Action Embeddings" --> PIPE
    PRM --> PIPE
    
    PIPE --> DIFF
    PIPE --> SCHED
    PIPE --> VAE
    
    PIPE -- "Decoded Latents" --> OUT["Predicted Video (MP4)"]
```
Sources: [dynamics/dynamics_model/infer.py:53-204](), [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:137-172]()

---

## Online RL Integration: DynamicsModel Module

For online reinforcement learning, the world model is wrapped in the `DynamicsModel` class. This module is used by rollout workers to simulate environment transitions without physical robot interaction.

### Key Implementation Details
- **Configuration**: The class loads architecture and weight paths from a YAML config file [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:51-65]().
- **Model Components**: It encapsulates the full suite of models needed for inference: `tokenizer`, `text_encoder`, `vae`, `diffusion_model`, and `scheduler` [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:71-135]().
- **Inference Method**: The `infer` method supports both raw observation tensors (for RL rollouts) and `image_root` paths (for debugging) [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:174-204]().

### Integration with Reward Modeling
The `RewardModel` class (defined in `reward_model.py`) often utilizes the outputs of the dynamics model or shares similar vision backbones to evaluate the quality of predicted future states [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py:20-31]().

**Dynamics Integration Architecture**
```mermaid
graph LR
    subgraph "RL Actor/Rollout Worker"
        POL["Policy (Pi0)"]
        DM["DynamicsModel"]
        RM["RewardModel"]
    end

    subgraph "DynamicsModel Internals"
        T3D["LTXVideoTransformer3DModel"]
        V_DEC["VAE Decoder"]
    end

    POL -- "Action Chunk" --> DM
    DM -- "Latent Projection" --> T3D
    T3D -- "Future Latents" --> V_DEC
    V_DEC -- "Predicted Obs" --> RM
    RM -- "Scalar Reward" --> POL
```
Sources: [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:24-49](), [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py:11-23]()

---

## Image Processing and Transforms

A critical component of inference integration is ensuring that image data is transformed consistently between the policy, the dynamics model, and the environment.

### Resize and Padding Logic
The framework provides several utilities to handle image resizing while maintaining aspect ratios through padding.
- **`resize_with_pad`**: A core utility implemented in JAX, PyTorch, and PIL. It resizes an image to fit within a target resolution and pads the remaining area with zeros (or -1.0 for float tensors) [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py:14-53]().
- **`resize_no_pad`**: Resizes images directly, potentially distorting them if the aspect ratio changes [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:80-132]().

### Optimized Batch Processing
To maintain high throughput during RL rollouts, the system uses optimized versions of these transforms:
- **`batch_resize`**: Uses `jax.vmap` to apply resizing across a batch of images in parallel [policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py:75-78]().
- **`resize_with_pad_torch`**: A pure PyTorch implementation that leverages `torch.nn.functional.interpolate` and `torch.nn.functional.pad` for GPU-accelerated preprocessing [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py:132-188]().

| Function | Library | Behavior | Use Case |
| :--- | :--- | :--- | :--- |
| `_resize_pil` | PIL | Resizes single image | Dataset preparation |
| `resize_with_pad` | JAX | Aspect-ratio preserving resize | Offline training (Pi0) |
| `resize_with_pad_torch` | PyTorch | Accelerated batch resize | Online RL inference |

Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:34-77](), [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py:56-127](), [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py:49-129]()

---

# Page: Deployment on Piper Robot

# Deployment on Piper Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch](deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch)
- [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py](deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py)
- [deploy/data_collection/collect_data.py](deploy/data_collection/collect_data.py)
- [deploy/data_collection/collect_inference_data.py](deploy/data_collection/collect_inference_data.py)
- [deploy/multi_camera.launch](deploy/multi_camera.launch)
- [deploy/piper_deploy.py](deploy/piper_deploy.py)
- [docs/deploy.md](docs/deploy.md)

</details>



This section provides an overview of deploying trained VLA policies on the Agilex Piper dual-arm robot. The deployment pipeline spans hardware-level ROS communication, real-time inference with temporal action smoothing, and standardized data collection for both teleoperation and autonomous execution.

### System Overview

The deployment architecture connects the physical robot (running ROS Noetic) to the RISE policy server via a high-speed WebSocket interface. The system is designed for low-latency control by decoupling the observation-inference loop from the hardware execution loop.

#### Hardware and Software Bridge
The system utilizes a master-slave configuration for the Piper arms. The `C_PiperRosNode` class in [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py:33-35]() manages the CAN-bus communication via the `piper_sdk` [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py:18-19]().

| Component | Entity / Script | Role |
| :--- | :--- | :--- |
| **Robot Node** | `C_PiperRosNode` | Interfaces with CAN ports (e.g., `can_left`, `can_right`) to publish joint states and receive commands [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch:6-18](). |
| **Sensors** | `multi_camera.launch` | Manages three RealSense cameras (High, Right Wrist, Left Wrist) [deploy/multi_camera.launch:2-8](). |
| **Inference Client** | `WebsocketClientPolicy` | Communicates with the remote policy server to receive action chunks [deploy/piper_deploy.py:17-17](). |
| **Buffer** | `StreamActionBuffer` | Handles temporal smoothing of overlapping action chunks [deploy/piper_deploy.py:126-132](). |

#### Deployment Logic Flow
The following diagram illustrates the relationship between the physical ROS entities and the deployment code:

**Deployment Entity Mapping**
```mermaid
graph TD
    subgraph "ROS Space"
        ROS_JS["/puppet/joint_states"]
        ROS_IMG["/camera_f/color/image_raw"]
        ROS_CMD["/control/end_pose_left"]
    end

    subgraph "Deployment Code (piper_deploy.py)"
        RO["RosOperator"]
        IFN["inference_fn_non_blocking_fast"]
        SAB["StreamActionBuffer"]
    end

    RO -- "Subscribes" --> ROS_JS
    RO -- "Subscribes" --> ROS_IMG
    IFN -- "Gets Obs" --> RO
    IFN -- "Pushes Chunks" --> SAB
    SAB -- "Publishes Actions" --> ROS_CMD
    
    style RO fill:none,stroke-dasharray: 5 5
    style SAB fill:none,stroke-dasharray: 5 5
```
Sources: [deploy/piper_deploy.py:46-52](), [deploy/piper_deploy.py:126-132](), [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch:10-13]()

---

### Real-Time Inference Deployment

The core deployment script, `piper_deploy.py`, implements a non-blocking inference loop that ensures the robot remains responsive even when the network-bound policy inference fluctuates in latency.

- **Non-Blocking Loop**: The `inference_fn_non_blocking_fast` function [deploy/piper_deploy.py:46-52]() continuously captures observations, sends them to the server, and integrates received actions into a buffer without blocking the main control thread.
- **Temporal Smoothing**: To prevent jerky movements between action chunks, the `StreamActionBuffer` [deploy/piper_deploy.py:126-132]() implements an `integrate_new_chunk` method [deploy/piper_deploy.py:154-165](). This performs exponential weighting or linear blending between the tail of the current execution sequence and the head of the newly arrived chunk.
- **Latency Compensation**: The system uses a latency trimming parameter (`max_k`) to drop stale frames from the front of new inference results [deploy/piper_deploy.py:168-171]().

For details, see [Real-Time Inference Deployment](#6.1).

---

### Data Collection and HDF5 Recording

RISE supports two primary modes of data collection to facilitate imitation learning and reinforcement learning.

#### Teleoperation Collection
Using `collect_data.py`, operators can record manual demonstrations. The `RosOperator` class [deploy/data_collection/collect_data.py:123-130]() synchronizes joint states from both master and slave arms while capturing multi-view video streams. Data is saved in HDF5 format with synchronized timestamps [deploy/data_collection/collect_data.py:64-68]().

#### Inference-Mode Collection
The `collect_inference_data.py` script allows recording the robot while it is under policy control. It uses the `InferenceDataCollector` class [deploy/data_collection/collect_inference_data.py:43-44]() to manage episode lifecycles.

**Data Collection Architecture**
```mermaid
graph LR
    subgraph "Hardware Interface"
        MS["Master Arm"]
        SL["Slave Arm"]
        CAM["RealSense Cameras"]
    end

    subgraph "Collection Logic (collect_data.py)"
        RO_COL["RosOperator"]
        SD["save_data"]
    end

    subgraph "Storage"
        HDF5["episode_X.hdf5"]
        VID["video/cam_high/"]
    end

    MS -- "JointState" --> RO_COL
    SL -- "JointState" --> RO_COL
    CAM -- "Image" --> RO_COL
    RO_COL -- "timesteps/actions" --> SD
    SD -- "H5PY" --> HDF5
    SD -- "PyAV" --> VID
```
Sources: [deploy/data_collection/collect_data.py:64-86](), [deploy/data_collection/collect_data.py:123-142](), [deploy/data_collection/collect_inference_data.py:43-56]()

- **Success/Failure Labeling**: During inference collection, the script prompts the user to classify the episode as a success or failure [deploy/data_collection/collect_inference_data.py:117-121](), which is critical for downstream RL value model training.
- **Format Conversion**: Collected HDF5 files include `qpos`, `qvel`, and `effort` for 14 degrees of freedom (dual 6-DOF arms + grippers) [deploy/data_collection/collect_data.py:91-93]().

For details, see [Data Collection and HDF5 Recording](#6.2).

---

# Page: Real-Time Inference Deployment

# Real-Time Inference Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/Piper_ros_private-ros-noetic/README.md](deploy/Piper_ros_private-ros-noetic/README.md)
- [deploy/Piper_ros_private-ros-noetic/can_config.sh](deploy/Piper_ros_private-ros-noetic/can_config.sh)
- [deploy/Piper_ros_private-ros-noetic/src/piper/CMakeLists.txt](deploy/Piper_ros_private-ros-noetic/src/piper/CMakeLists.txt)
- [deploy/Piper_ros_private-ros-noetic/src/piper/package.xml](deploy/Piper_ros_private-ros-noetic/src/piper/package.xml)
- [deploy/Piper_ros_private-ros-noetic/src/piper_msgs/CMakeLists.txt](deploy/Piper_ros_private-ros-noetic/src/piper_msgs/CMakeLists.txt)
- [deploy/Piper_ros_private-ros-noetic/src/piper_msgs/package.xml](deploy/Piper_ros_private-ros-noetic/src/piper_msgs/package.xml)
- [deploy/data_collection/collect_data.py](deploy/data_collection/collect_data.py)
- [deploy/data_collection/collect_inference_data.py](deploy/data_collection/collect_inference_data.py)
- [deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py](deploy/packages/openpi-client/src/openpi_client/runtime/runtime.py)
- [deploy/packages/openpi-client/src/openpi_client/runtime/subscriber.py](deploy/packages/openpi-client/src/openpi_client/runtime/subscriber.py)
- [deploy/piper_deploy.py](deploy/piper_deploy.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/runtime.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/runtime.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/subscriber.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/runtime/subscriber.py)

</details>



This page describes the implementation of real-time policy inference for the Agilex Piper robot. The deployment system uses a decoupled architecture where high-latency model inference runs in a non-blocking thread, while a high-frequency control loop manages hardware I/O and temporal action smoothing.

## System Architecture

The real-time deployment is centered around `piper_deploy.py`, which orchestrates the flow between ROS sensor inputs, a remote VLA policy server, and the robot actuators.

### Data Flow Overview

The system operates using three primary concurrent loops:
1.  **ROS Callback Loop**: Continuously updates the `observation_window` with the latest images and joint states from the robot [deploy/piper_deploy.py:120-170]().
2.  **Inference Loop**: Runs `inference_fn_non_blocking_fast`, which packs observations, calls the remote `WebsocketClientPolicy`, and integrates received action chunks into a buffer [deploy/piper_deploy.py:46-125]().
3.  **Control Loop**: Consumes actions from the `StreamActionBuffer` at a fixed frequency (e.g., 25Hz-50Hz) and publishes commands to the robot [deploy/piper_deploy.py:228-255]().

### Component Relationship Diagram

The following diagram illustrates how code entities interact to bridge the gap between sensor observations and physical movement.

**Inference Deployment Entity Map**
```mermaid
graph TD
    subgraph "Hardware Interface (ROS)"
        RO["RosOperator"]
        JS["JointState Subscriber"]
        IM["Image Subscriber"]
        PC["PosCmd Publisher"]
    end

    subgraph "Inference Logic"
        IFN["inference_fn_non_blocking_fast"]
        WCP["WebsocketClientPolicy"]
        SAB["StreamActionBuffer"]
    end

    IM -->|Callback| RO
    JS -->|Callback| RO
    RO -->|Latest Obs| IFN
    IFN -->|Request| WCP
    WCP -->|Action Chunk| IFN
    IFN -->|integrate_new_chunk| SAB
    SAB -->|pop_action| PC
    PC -->|/puppet/pos_cmd| Hardware["Piper Robot"]

    style RO stroke-dasharray: 5 5
    style SAB stroke-width:2px
```
Sources: [deploy/piper_deploy.py:46-52](), [deploy/piper_deploy.py:126-143](), [deploy/piper_deploy.py:120-129]()

## Key Components

### RosOperator
The `RosOperator` class serves as the hardware abstraction layer. It maintains deques for multiple camera streams (head, right wrist, left wrist) and joint states for dual Piper arms [deploy/piper_deploy.py:120-143](). It uses `CvBridge` to convert ROS image messages into NumPy arrays for model consumption [deploy/piper_deploy.py:127]().

### StreamActionBuffer
Because VLA models generate chunks of actions (e.g., 50 steps) at a lower frequency than the control loop, the `StreamActionBuffer` is used to maintain smooth motion.

*   **Temporal Smoothing**: When a new chunk arrives, it is integrated with the remaining actions in the current buffer. The overlap is smoothed using a linear interpolation: the first element is 100% old, and the last element of the overlap is 100% new [deploy/piper_deploy.py:154-180]().
*   **Latency Trimming**: The buffer uses a parameter `max_k` to trim the front of new chunks, compensating for the time elapsed during the inference network round-trip [deploy/piper_deploy.py:168-172]().

### WebsocketClientPolicy
The deployment script connects to a remote server (typically running the Pi0/VLA model) via `WebsocketClientPolicy` [deploy/piper_deploy.py:17](). This allows the heavy GPU computation to reside on a powerful workstation while the robot runs a lightweight ROS node.

## Inference Loop Implementation

The function `inference_fn_non_blocking_fast` implements a non-blocking loop that maximizes throughput.

**Inference Data Flow**
```mermaid
sequenceDiagram
    participant RO as RosOperator
    participant IFN as inference_fn
    participant WCP as WebsocketClientPolicy
    participant SAB as StreamActionBuffer

    loop Continuous
        IFN->>RO: get_latest_observation()
        RO-->>IFN: Image/Proprioception Data
        IFN->>IFN: resize_with_pad(224, 224)
        IFN->>WCP: policy.infer(payload)
        Note over WCP: Remote VLA Processing
        WCP-->>IFN: { "actions": np.ndarray }
        IFN->>SAB: integrate_new_chunk(actions)
    end
```
Sources: [deploy/piper_deploy.py:46-125](), [deploy/piper_deploy.py:154-180]()

### Observation Preprocessing
Before sending data to the server, the `inference_fn` performs the following steps:
1.  Retrieves the latest images from `cam_high`, `cam_right_wrist`, and `cam_left_wrist` [deploy/piper_deploy.py:67-71]().
2.  Converts images from BGR (ROS default) to RGB [deploy/piper_deploy.py:73]().
3.  Resizes and pads images to 224x224 using `image_tools.resize_with_pad` [deploy/piper_deploy.py:74]().
4.  Transposes image dimensions to Channel-Height-Width (CHW) format [deploy/piper_deploy.py:81-83]().

## Hardware Configuration and Launch

The deployment relies on a specific ROS environment setup for the Piper arms.

| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Control Frequency** | 25Hz - 50Hz | Rate at which actions are popped from the buffer and sent to hardware. |
| **Inference Rate** | ~4Hz - 10Hz | Rate at which the VLA model is queried. |
| **Action Dim** | 14 | 7 DoF per arm (6 joints + 1 gripper) for dual-arm setup. |
| **Image Input** | 224x224 | Standard input resolution for SigLIP/ViT backbones. |

### Execution Modes
The Piper ROS workspace supports two primary modes configured via `roslaunch`:
*   **Mode 0 (Teleop)**: Master arms control slave arms; used for data collection [deploy/Piper_ros_private-ros-noetic/README.md:78-83]().
*   **Mode 1 (Inference)**: Slave arms are controlled via ROS topics (e.g., `/puppet/pos_cmd`) published by `piper_deploy.py` [deploy/Piper_ros_private-ros-noetic/README.md:85-90]().

Sources: [deploy/piper_deploy.py:46-56](), [deploy/piper_deploy.py:133](), [deploy/Piper_ros_private-ros-noetic/README.md:78-90]()

---

# Page: Data Collection and HDF5 Recording

# Data Collection and HDF5 Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch](deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch)
- [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py](deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py)
- [deploy/data_collection/collect_data.py](deploy/data_collection/collect_data.py)
- [deploy/data_collection/collect_inference_data.py](deploy/data_collection/collect_inference_data.py)
- [deploy/multi_camera.launch](deploy/multi_camera.launch)
- [deploy/piper_deploy.py](deploy/piper_deploy.py)
- [docs/deploy.md](docs/deploy.md)

</details>



This page details the mechanisms for collecting robotic demonstration data and recording policy execution trajectories within the RISE framework. The system supports two primary collection modes: manual teleoperation for initial dataset bootstrapping and policy-driven inference recording for reinforcement learning and performance evaluation. All data is serialized into HDF5 format with accompanying video streams, facilitating conversion to LeRobot-compatible datasets.

## Data Collection Architecture

The data collection system bridges ROS-based hardware interfaces with high-level Python recording logic. It relies on a synchronized buffer system to align multi-modal sensor data (RGB images, joint states) with the actions applied to the robot.

### System Data Flow

The following diagram illustrates how raw sensor data from ROS topics is processed and stored by the collection scripts.

**Data Collection Pipeline**
```mermaid
graph TD
    subgraph "ROS Space"
        CAM["/camera_*/image_raw"]
        JOINT["/puppet/joint_*"]
        BASE["/odom"]
    end

    subgraph "Code Entity: RosOperator"
        RO["RosOperator Class"]
        D1["img_left_deque"]
        D2["puppet_arm_left_deque"]
        D3["robot_base_deque"]
    end

    subgraph "Storage"
        HDF5["HDF5 Serializer"]
        AV["PyAV Video Encoder"]
    end

    CAM --> RO
    JOINT --> RO
    BASE --> RO
    RO --> D1
    RO --> D2
    RO --> D3
    
    D1 & D2 & D3 -->|"get_observation()"| COLLECTOR["Collector Script"]
    COLLECTOR -->|"save_data()"| HDF5
    COLLECTOR -->|"create_video_from_images()"| AV
```
Sources: [deploy/data_collection/collect_data.py:123-143](), [deploy/data_collection/collect_data.py:64-119]()

## Manual Teleoperation Collection

Manual data collection is handled by `collect_data.py`. This script is designed for a master-slave setup where a human operator controls the master arms to provide expert demonstrations.

### Key Components
- **`RosOperator`**: Manages ROS subscribers for three cameras (`cam_high`, `cam_right_wrist`, `cam_left_wrist`), joint states, and base odometry [deploy/data_collection/collect_data.py:123-130](). It uses `collections.deque` to buffer incoming messages to ensure temporal alignment [deploy/data_collection/collect_data.py:131-142]().
- **`save_data`**: The core serialization function that takes accumulated `timesteps` and `actions` and writes them to an HDF5 file [deploy/data_collection/collect_data.py:64-97]().
- **Video Export**: Uses the `PyAV` library to encode raw RGB frames into H.264/MP4 videos [deploy/data_collection/collect_data.py:21-55]().

### Hardware Configuration
To collect teleoperation data, the Piper robot must be launched in `mode:=0` [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py:48-54](), which forwards joint states from the master arms to the ROS topics subscribed to by `RosOperator`.

Sources: [deploy/data_collection/collect_data.py:1-150](), [docs/deploy.md:113-137]()

## Inference and Policy-Driven Recording

The `collect_inference_data.py` script is used to record trajectories generated by a VLA policy (e.g., Pi0) running via a `WebsocketPolicyServer`. This is critical for collecting "online" data and labeling success/failure for RL advantage estimation.

### `InferenceDataCollector` Class
This class manages the lifecycle of an inference recording session:
- **`start_collection`**: Initializes buffers and creates the directory structure [deploy/data_collection/collect_inference_data.py:83-94]().
- **`add_frame`**: Appends a `dm_env.TimeStep` containing the current observation and the action generated by the policy to the internal list [deploy/data_collection/collect_inference_data.py:96-108]().
- **Classification**: Upon stopping, the script prompts the user to press `1` (Success) or `0` (Failure) [deploy/data_collection/collect_inference_data.py:116-146](). Data is then saved into `aloha_mobile_success` or `aloha_mobile_fail` subdirectories [deploy/data_collection/collect_inference_data.py:152-175]().

**Inference Collection Logic**
```mermaid
graph LR
    subgraph "Policy Loop"
        INF["policy.infer()"]
        BUF["StreamActionBuffer"]
    end

    subgraph "Recording Logic"
        IDC["InferenceDataCollector"]
        SAVE["save_current_episode()"]
    end

    INF -->|"Action Chunk"| BUF
    BUF -->|"Applied Action"| IDC
    IDC -->|"User Input (0/1)"| SAVE
    SAVE -->|"HDF5 + MP4"| Disk["./data/aloha_mobile/"]
```
Sources: [deploy/data_collection/collect_inference_data.py:43-185](), [deploy/piper_deploy.py:46-105]()

## HDF5 Serialization and Structure

Data is stored in a format compatible with the ALOHA/LeRobot ecosystem. The `save_data` function structures the HDF5 file as follows:

| Path | Shape | Description |
| :--- | :--- | :--- |
| `/observations/qpos` | `(N, 14)` | Joint positions (7 per arm) |
| `/observations/qvel` | `(N, 14)` | Joint velocities |
| `/observations/effort`| `(N, 14)` | Motor torque/effort |
| `/action` | `(N, 14)` | Actions applied (target qpos) |
| `/base_action` | `(N, 2)` | Linear and angular velocity for the base |

**Note on Video**: While raw images are collected, they are typically exported to external `.mp4` files via `create_video_from_images` to save space and improve HDF5 I/O performance [deploy/data_collection/collect_data.py:99-118]().

Sources: [deploy/data_collection/collect_data.py:88-96](), [docs/deploy.md:98-111]()

## Conversion to LeRobot Format

Once HDF5 files are collected, they are processed into the LeRobot format required by the training pipeline (Section 3.2).

1. **Structure Alignment**: The `dataset_dir` is organized by task name, with episodes numbered sequentially [docs/deploy.md:98-107]().
2. **Metadata Generation**: The system calculates normalization statistics (mean/std) for `qpos` and `actions` across the entire dataset.
3. **Temporal Windowing**: During loading via `CustomLeRobotDataset`, the continuous HDF5 streams are windowed into the observation/action sequences required by the VLA policy [deploy/data_collection/collect_inference_data.py:101-105]().

Sources: [deploy/data_collection/collect_data.py:108-112](), [docs/deploy.md:94-111]()

---

# Page: Toolkits and Utilities

# Toolkits and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py](policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py)
- [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py](policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py)

</details>



This section provides an overview of the supporting toolsets within the RISE framework. These utilities bridge the gap between different model formats, optimize resource allocation across distributed clusters, and manage the complex weight transformations required for large-scale RL training.

## Checkpoint Conversion Pipeline

The RISE framework utilizes a multi-stage checkpoint conversion system to ensure compatibility between standard HuggingFace (HF) models and the highly optimized Megatron-LM (MG) formats used during online training. At the core of this pipeline is an intermediate representation referred to as the `middle_file`.

*   **HF to Middle File**: Converts standard transformers into a format using Megatron-style naming and fused weights (e.g., fused QKV, fused GLU gates) [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:15-19]().
*   **MG to Middle File**: De-shards Megatron checkpoints from specific Tensor Parallel (TP) and Pipeline Parallel (PP) configurations into the unified `middle_file` format [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py:15-19]().
*   **Middle File to MG/HF**: Allows for re-sharding weights into new distributed topologies or exporting trained models back to the HuggingFace ecosystem [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:15-19]().

For details, see [Checkpoint Conversion Pipeline](#7.1).

### Checkpoint Data Flow
The following diagram illustrates how the `middle_file` acts as a hub for weight transformations.

**Diagram: Checkpoint Format Transformation Hub**
```mermaid
graph LR
    subgraph "External Space"
        HF["HuggingFace Checkpoint"]
    end

    subgraph "Intermediate Space"
        MF["middle_file (.safetensors)"]
    end

    subgraph "Distributed Training Space"
        MG["Megatron-LM Checkpoint"]
        TP["Tensor Parallel Shards"]
        PP["Pipeline Parallel Shards"]
    end

    HF -- "convert_hf_to_middle_file" --> MF
    MG -- "convert_mg_to_middle_file" --> MF
    MF -- "convert_middle_file_to_mg" --> MG
    MF -- "convert_middle_file_to_hf" --> HF
    
    MG --> TP
    MG --> PP
```
Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:15-30](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py:15-35](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:15-34]()

## Auto-Placement and Resource Scheduling

To maximize GPU utilization, RISE includes an auto-placement toolkit that determines the optimal allocation of hardware resources among Actor, Rollout, and Inference components. The `ResourcePlanner` evaluates the available GPU pool and generates valid `AllocationStates` based on model parallelism constraints [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:129-155]().

The scheduler manages these resources through:
*   **Space-Division Multiplexing**: Allocating distinct GPU sets to different workers.
*   **Dynamic DP Scaling**: Determining valid Data Parallel (DP) sizes based on batch size and group size constraints to ensure mathematical correctness during RL updates [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:26-50]().

For details, see [Auto-Placement and Resource Scheduling](#7.2).

### Resource Allocation Logic
This diagram maps the resource planning classes to their functional roles in GPU management.

**Diagram: Resource Allocation Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Layer"
        RP["ResourcePlanner"]
        AS["AllocationStates"]
    end

    subgraph "Physical Mapping"
        CPS["ComponentParallelState"]
    end

    RP -- "generates" --> AS
    AS -- "contains" --> CPS
    
    CPS -- "manages" --> TP_SIZE["tensor_model_parallel_size"]
    CPS -- "manages" --> PP_SIZE["pipeline_model_parallel_size"]
    CPS -- "calculates" --> DP_SIZE["data_parallel_size"]
```
Sources: [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:21-30](), [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:99-110](), [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:129-140]()

## Weight Resharding and Distributed Utilities

Beyond format conversion, RISE provides runtime utilities for weight resharding and distributed data management. The `MegatronCoreWeightReshard` system allows the framework to dynamically adjust the parallelism of a model—for instance, moving from a high-parallelism training configuration (Actor) to a lower-latency inference configuration (Rollout).

Key utilities include:
*   **Parallelism Handling**: Logic for splitting and merging tensors across TP, PP, and Expert Parallel (EP) ranks [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:119-149]().
*   **Precision Management**: Utilities for FP8 precision handling and conversion during the resharding process [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:96-106]().
*   **Heterogeneous Scheduling**: Support for complex pipeline schedules like `1f1b`, `vpp`, and `dualpipev` during weight distribution [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:55-107]().

For details, see [Weight Resharding and Distributed Utilities](#7.3).

### Utility Summary Table

| Utility Category | Primary Classes/Files | Purpose |
| :--- | :--- | :--- |
| **Ckpt Conversion** | `STLoaderLazy`, `CKPTSaver` | Lazy loading and structured saving of large checkpoints. |
| **Tensor Ops** | `SplitQKV`, `MergeGlu`, `SplitTpTpe` | Mathematical transformations for model fusion/defusion. |
| **Scheduling** | `ComponentManager`, `DynamicSchedulerState` | Tracking GPU availability and component health. |
| **Precision** | `fp8_utils.py` | Managing scaling factors and casts for FP8 training. |

Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:32-34](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:28-30](), [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:102-125]()

---

# Page: Checkpoint Conversion Pipeline

# Checkpoint Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_offline_and_value/label_value.sh](policy_and_value/policy_offline_and_value/label_value.sh)
- [policy_and_value/policy_offline_and_value/vis_value.sh](policy_and_value/policy_offline_and_value/vis_value.sh)
- [policy_and_value/policy_online/rlinf/workers/rollout/__init__.py](policy_and_value/policy_online/rlinf/workers/rollout/__init__.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/__init__.py](policy_and_value/policy_online/toolkits/ckpt_convertor/__init__.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_dcp_to_state_dict.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_dcp_to_state_dict.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_mg.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_mg.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_state_dict_to_safetensor.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_state_dict_to_safetensor.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/default_args.yaml](policy_and_value/policy_online/toolkits/ckpt_convertor/default_args.yaml)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py](policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/mg_loader.py](policy_and_value/policy_online/toolkits/ckpt_convertor/utils/mg_loader.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/mg_moe_groupgemm.py](policy_and_value/policy_online/toolkits/ckpt_convertor/utils/mg_moe_groupgemm.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/safetensors_loader.py](policy_and_value/policy_online/toolkits/ckpt_convertor/utils/safetensors_loader.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/tensor_operations.py](policy_and_value/policy_online/toolkits/ckpt_convertor/utils/tensor_operations.py)

</details>



The Checkpoint Conversion Pipeline provides a multi-stage framework for transforming model weights between HuggingFace (HF) format, Megatron-LM (MG) format, and an intermediate `middle_file` format. This pipeline is essential for moving models between high-throughput training environments (Megatron-LM) and standard evaluation or inference libraries (HuggingFace/Transformers).

## Overview and Data Flow

The conversion process is structured around an intermediate `middle_file` format to decouple the source and target architectures. This allows the system to handle complex tensor operations like fusing/splitting QKV matrices, Gated Linear Units (GLU), and Mixture of Experts (MoE) weights independently of the final distributed layout.

### Conversion Stages
1.  **HF to Middle File**: De-fuses standard HF layers into a unified naming convention [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:15-19]().
2.  **Middle File to MG**: Reshards tensors according to Tensor Parallel (TP), Pipeline Parallel (PP), and Expert Parallel (EP) configurations [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:138-142]().
3.  **MG to Middle File**: Merges distributed shards back into a single logical model representation [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py:15-19]().
4.  **Middle File to HF**: Re-fuses operations (e.g., QKV fusion) to match HuggingFace standard architectures [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:15-19]().

### Pipeline Architecture Diagram
The following diagram illustrates the relationship between conversion scripts and the data formats.

"Checkpoint Conversion Flow"
```mermaid
graph LR
    subgraph "External Formats"
        HF["HuggingFace (.safetensors)"]
        MG["Megatron-LM (mp_rank_XX)"]
    end

    subgraph "Intermediate Representation"
        MF["middle_file (.safetensors)"]
    end

    HF -- "convert_hf_to_middle_file.py" --> MF
    MF -- "convert_middle_file_to_hf.py" --> HF
    
    MG -- "convert_mg_to_middle_file.py" --> MF
    MF -- "convert_middle_file_to_mg.py" --> MG

    style MF stroke-dasharray: 5 5
```
Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:15-19](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:15-19](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py:15-19](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:15-19]()

## Implementation Details

### Core Entities and Operations
The pipeline uses a lazy loading strategy via `STLoaderLazy` to manage memory efficiently when processing large models [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/safetensors_loader.py:24-29](). Tensor transformations are encapsulated in `Operation` subclasses.

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `Operation` | Base class for all tensor transformations (Split, Merge, Copy). | [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/tensor_operations.py:22-31]() |
| `STLoaderLazy` | Loads safetensor files on demand using `safe_open`. | [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/safetensors_loader.py:24-29]() |
| `SplitTpTpe` | Splits tensors for Tensor Parallelism or Expert Parallelism. | [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/tensor_operations.py:100-111]() |
| `MergeTpTpe` | Merges distributed shards into a single tensor. | [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/tensor_operations.py:159-170]() |
| `DictSaver` | Manages the buffering and flushing of converted tensors to disk. | [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:64-70]() |

### Code Entity Interaction
This diagram shows how the conversion logic interacts with the file system and parallel processing.

"Conversion Logic Entity Map"
```mermaid
graph TD
    subgraph "Execution Layer"
        CNV["convert_hf_to_mg.py"]
        PPE["ProcessPoolExecutor"]
    end

    subgraph "Logic Layer"
        CC["ConvertorConfig"]
        CL["convert_layer_loadsave"]
        OP["Operation Classes"]
    end

    subgraph "IO Layer"
        SL["STLoaderLazy"]
        DS["DictSaver"]
    end

    CNV --> CC
    CNV -- "Parallelizes" --> PPE
    PPE -- "Runs" --> CL
    CL --> SL
    CL --> OP
    CL --> DS
    DS -- "Saves" --> OUT[".safetensors"]
```
Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_mg.py:104-109](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:84-93](), [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/safetensors_loader.py:24-29]()

## Parallelism and Resharding

The pipeline supports complex distributed configurations, including heterogeneous Pipeline Parallelism (PP) and Mixture of Experts (MoE).

### Pipeline Parallelism Handling
The function `get_hetero_pp_rank` determines which PP rank and local layer index a specific global layer belongs to, supporting `1f1b` and `dualpipev` schedulers [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:55-102]().
- **1f1b**: Standard pipeline scheduling.
- **dualpipev**: Specifically handles virtual pipeline stages (VPP) by mapping layers to `model0` and `model1` keys within the Megatron checkpoint [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:183-190]().

### Mixture of Experts (MoE) Operations
MoE conversion involves specialized grouping and ungrouping of expert weights:
- **Grouping**: Expert weights are stacked and transposed to match the `GroupedGEMM` format used in Megatron-Core [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/mg_moe_groupgemm.py:95-147]().
- **Expert Parallelism (EP)**: Weights are partitioned across `ep_size` and `tpe_size` (Tensor Parallelism for Experts) [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:120-148]().

## FP8 Precision Support

The pipeline includes a custom `fp8Tensor` class to handle FP8 precision conversion (specifically `e4m3fn`) [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py:89-92]().

- **Casting**: Tensors are cast to FP8 using per-block scaling (128x128 blocks) [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py:29-41]().
- **Scaling**: Scaling factors are stored alongside the tensors as `{name}_scale_inv` [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py:121-131]().
- **Inductor Optimization**: GPU-based FP8 casting is optimized via `torch._dynamo.optimize("inductor")` [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py:26-45]().

## Configuration and Model Support

The conversion logic is driven by `default_args.yaml`, which defines model-specific parameters like `num_layers`, `attn_type` (GQA vs MLA), and MoE configurations [policy_and_value/policy_online/toolkits/ckpt_convertor/default_args.yaml:1-80]().

Supported architectures include:
- **DeepSeek V2/V3**: Utilizes Multi-Head Latent Attention (MLA) and DeepSeek MoE with shared experts [policy_and_value/policy_online/toolkits/ckpt_convertor/default_args.yaml:82-86]().
- **Qwen 2/2.5/3**: Supports dense and MoE variants with Grouped Query Attention (GQA) [policy_and_value/policy_online/toolkits/ckpt_convertor/default_args.yaml:87-111]().

Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/default_args.yaml:1-111](), [policy_and_value/policy_online/toolkits/ckpt_convertor/utils/fp8_utils.py:29-131](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:55-102]()

---

# Page: Auto-Placement and Resource Scheduling

# Auto-Placement and Resource Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/norm.py](dynamics/dynamics_model/norm.py)
- [policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py](policy_and_value/policy_offline_and_value/scripts/compute_norm_stats_fast.py)
- [policy_and_value/policy_offline_and_value/scripts/serve_policy.py](policy_and_value/policy_offline_and_value/scripts/serve_policy.py)
- [policy_and_value/policy_offline_and_value/scripts/train.py](policy_and_value/policy_offline_and_value/scripts/train.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py](policy_and_value/policy_offline_and_value/src/openpi_value/policies/custom_agilex_policy.py)
- [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py](policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py)
- [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py](policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py)
- [policy_and_value/policy_online/rlinf/utils/flops.py](policy_and_value/policy_online/rlinf/utils/flops.py)
- [policy_and_value/policy_online/rlinf/utils/profiler.py](policy_and_value/policy_online/rlinf/utils/profiler.py)
- [policy_and_value/policy_online/rlinf/utils/readme_profiler.md](policy_and_value/policy_online/rlinf/utils/readme_profiler.md)
- [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py](policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py)
- [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py](policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py)

</details>



The Auto-Placement toolkit in RISE is a specialized scheduling system designed to optimize the allocation of GPU resources across the distributed components of the Reinforcement Learning (RL) pipeline. It determines the optimal configuration for **Actor**, **Rollout**, **Inference**, and **Environment** components by leveraging both Time-Division and Space-Division Multiplexing strategies.

## Architecture Overview

The scheduling logic is centered around the `ResourcePlanner` and `SchedulerTask` classes, which analyze the computational costs of different workflow stages and map them to available hardware resources.

### Key Concepts
*   **Time-Division Multiplexing (TDM):** Alternating the use of the same GPU resources between different components at different stages of the RL loop (e.g., swapping between Rollout and Training on the same nodes).
*   **Space-Division Multiplexing (SDM):** Partitioning the GPU cluster so that different components run concurrently on distinct sets of GPUs.
*   **Component Parallel State:** Tracks the tensor, pipeline, and data parallel configurations for a specific component [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:21-30]().

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Resource Allocation State** | `ComponentParallelState` | [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:21]() |
| **Workflow Manager** | `Workflow` | [policy_and_value/policy_online/toolkits/auto_placement/workflow.py]() |
| **Resource Planner** | `ResourcePlanner` | [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:129]() |
| **Task Scheduler** | `SchedulerTask` | [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py:26]() |
| **Dynamic Manager** | `ComponentManager` | [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py:41]() |

Sources: [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:21-129](), [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py:26-98]()

## Resource Allocation Logic

The `ResourcePlanner` generates all possible allocation states by recursively exploring valid Data Parallel (DP) sizes for each component [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:156-177]().

### Constraints and Validation
The toolkit ensures that allocations are mathematically valid based on the RL algorithm's hyperparameters:
*   **DP Size Pruning:** The `get_valid_dp_sizes` function ensures that the `trainer_iter_batch_size` (calculated as `(rollout_batch_size * group_size) // n_minibatches`) is divisible by the product of the component's DP size and the algorithm's group size [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:26-50]().
*   **Model Parallel Constraints:** The total GPUs allocated to a component must be a multiple of its Model Parallel size (Tensor Parallel $\times$ Pipeline Parallel) [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:45-48]().

### Workflow Execution Flow
The `SchedulerTask` orchestrates the optimization process by combining TDM and SDM:

1.  **Profiling:** Registering actual execution time per batch for each component node [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py:101-113]().
2.  **TDM Partitioning:** Partitioning the workflow graph into stages that can be multiplexed in time.
3.  **SDM Allocation:** For each TDM partition, finding the optimal GPU split (SDM) that minimizes total execution cost [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py:117-135]().

### Data Flow: Scheduling Decision to Config

```mermaid
graph TD
    subgraph "Optimization Phase"
        A["SchedulerTask::register_profile_data()"] --> B["time_division_multiplexing()"]
        B --> C["space_division_multiplexing()"]
        C --> D["AllocationStates::used_gpus()"]
    end

    subgraph "Deployment Phase"
        D --> E["parse_partition_allocation_to_cfg()"]
        E --> F["OmegaConf::to_yaml()"]
        F --> G["ModelParallelComponentPlacement"]
    end

    style A fill:none
    style G fill:none
```
Sources: [policy_and_value/policy_online/toolkits/auto_placement/scheduler_task.py:101-140](), [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:122-123]()

## Dynamic Resource Management

During runtime, the `ComponentManager` and its subclasses handle the actual migration and resource shifting based on the scheduler's plan.

### Component Lifecycle
The `ComponentManager` provides an interface for dynamic scaling:
*   `pre_process()`: Resets state for a new training iteration [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py:138-141]().
*   `release_or_allocate()`: Invoked at each training step to adjust GPU counts [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py:143-159]().
*   `update()`: Modifies the internal `current_gpu_num` and `current_instance_num` counters [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py:115-136]().

### Communication Infrastructure
Communication between the scheduler and workers is managed via asynchronous channels:
*   **Request Queue:** `dynamic_scheduler_request_queue` [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:58-60]().
*   **Response Queue:** `dynamic_scheduler_response_queue` [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:63-65]().
*   **Rollout Action Signals:** Enum values like `Migrate_In`, `Migrate_Out`, and `Wait_For_Finish` coordinate the movement of trajectories and weights [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:80-90]().

### Entity Relationship: Runtime Management

```mermaid
erDiagram
    "ComponentManager" ||--o{ "Channel" : "creates"
    "ComponentManager" ||--|| "ModelParallelComponentPlacement" : "references"
    "ComponentManager" {
        string component_role
        int current_gpu_num
        int model_parallel_size
    }
    "DynamicSchedulerState" ||--o{ "ComponentManager" : "tracks"
    "DynamicSchedulerState" {
        int total_gpus
        int available_gpu_num
    }
    "RolloutScheduleInfo" }o--|| "RolloutAction" : "contains"
```
Sources: [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/manager.py:51-107](), [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:102-146]()

## Profiling and Cost Estimation

To make accurate placement decisions, the toolkit relies on empirical data collected via the `PyTorchProfiler` and theoretical calculations.

### FLOPs Calculation
The `FLOPSCalculator` estimates the computational burden of transformer-based policies:
*   **Attention Block:** Calculated as $4 \cdot B \cdot S^2 \cdot H$ to account for GEMM and softmax [policy_and_value/policy_online/rlinf/utils/flops.py:90-92]().
*   **MLP Block (SwiGLU):** Estimated at $6 \cdot B \cdot S \cdot H \cdot I$ [policy_and_value/policy_online/rlinf/utils/flops.py:94-98]().
*   **Prefill vs. Decode:** The calculator distinguishes between the parallel processing of prompts and the sequential generation of tokens [policy_and_value/policy_online/rlinf/utils/flops.py:113-131]().

### Runtime Profiling
The `PyTorchProfiler` captures hardware activities (CPU/CUDA) and maps them to specific modules [policy_and_value/policy_online/rlinf/utils/profiler.py:48-63](). It uses a dynamic schedule (wait, warmup, active) to ensure measurements are taken during steady-state execution [policy_and_value/policy_online/rlinf/utils/profiler.py:157-170]().

Sources: [policy_and_value/policy_online/rlinf/utils/flops.py:45-131](), [policy_and_value/policy_online/rlinf/utils/profiler.py:48-170]()

---

# Page: Weight Resharding and Distributed Utilities

# Weight Resharding and Distributed Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/rlinf/models/embodiment/__init__.py](policy_and_value/policy_online/rlinf/models/embodiment/__init__.py)
- [policy_and_value/policy_online/rlinf/module2replace/optimization.py](policy_and_value/policy_online/rlinf/module2replace/optimization.py)
- [policy_and_value/policy_online/rlinf/utils/convertor/__init__.py](policy_and_value/policy_online/rlinf/utils/convertor/__init__.py)
- [policy_and_value/policy_online/rlinf/utils/convertor/utils.py](policy_and_value/policy_online/rlinf/utils/convertor/utils.py)
- [policy_and_value/policy_online/rlinf/utils/distributed.py](policy_and_value/policy_online/rlinf/utils/distributed.py)
- [policy_and_value/policy_online/rlinf/utils/initialize.py](policy_and_value/policy_online/rlinf/utils/initialize.py)
- [policy_and_value/policy_online/rlinf/utils/metric_utils.py](policy_and_value/policy_online/rlinf/utils/metric_utils.py)
- [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py](policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py)
- [policy_and_value/policy_online/rlinf/utils/resharding/utils.py](policy_and_value/policy_online/rlinf/utils/resharding/utils.py)
- [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py)

</details>



This page details the mechanisms for resharding model weights between different distributed configurations (training vs. rollout), balancing rollout data across data-parallel groups, and the utility systems for masked normalization and module replacement.

## MegatronCore Weight Resharding

The `MegatronCoreWeightReshard` class manages the transformation of model weights between the Actor (training) configuration and the Rollout (inference) configuration. This is critical because training often uses higher degrees of Tensor Parallelism (TP) or Pipeline Parallelism (PP) than rollout workers [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:118-120]().

### Implementation and Data Flow

The resharding process involves gathering shards from a source parallel state and re-partitioning them for a target state. The `MegatronCoreWeightReshard` class initializes communication subgroups based on a `merge_factor`, which is the ratio between the model's native TP size and the target reshard TP size [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:37-41]().

**Key Functions:**
- `_create_tp_subgroups`: Creates NCCL communication groups for ranks that need to share shards [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:43-56]().
- `gather_and_reshard_model`: The primary entry point that consolidates parameters across virtual pipeline chunks, gathers PP ranks if necessary, and applies TP resharding functions [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:70-126]().
- `tp_reshard_fn_qwen2_5`: A model-specific utility that identifies which parameters (e.g., `word_embeddings`, `linear_qkv`) require column or row parallel gathering [policy_and_value/policy_online/rlinf/utils/resharding/utils.py:66-105]().

### Weight Resharding Architecture
The following diagram illustrates how weights move from the distributed Actor ranks to the Rollout ranks through the resharding logic.

"Weight Resharding Flow"
```mermaid
graph TD
    subgraph "Actor Space (MegatronCore)"
        A1["Actor Rank 0 (TP0)"]
        A2["Actor Rank 1 (TP1)"]
        MM["MegatronModelManager"]
    end

    subgraph "Resharding Logic"
        MWR["MegatronCoreWeightReshard"]
        SUB["TP Subgroups (NCCL)"]
        RF["tp_reshard_fn_qwen2_5"]
    end

    subgraph "Rollout Space"
        R1["Rollout Rank 0"]
    end

    A1 --> MM
    A2 --> MM
    MM --> MWR
    MWR --> SUB
    SUB --> RF
    RF -->|"gather/split"| R1
```
Sources: [policy_and_value/policy_online/rlinf/utils/resharding/mcore_weight_reshard.py:22-70](), [policy_and_value/policy_online/rlinf/utils/resharding/utils.py:66-105](), [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:43-45]()

## Distributed Data Balancing

During RL training, rollout trajectories can have varying lengths, leading to computational imbalance across Data Parallel (DP) ranks. The `RolloutDataBalance` utility ensures that rollout data is redistributed to maintain balanced token counts per rank [policy_and_value/policy_online/rlinf/utils/distributed.py:118-123]().

### RolloutDataBalance Mechanism
1. **Token Counting**: Each rank calculates the number of valid tokens in its local batch using the `attention_mask` [policy_and_value/policy_online/rlinf/utils/distributed.py:170-181]().
2. **Global Gathering**: Ranks use `all_gather` to share their sample counts and token distributions [policy_and_value/policy_online/rlinf/utils/distributed.py:183-195]().
3. **Partitioning**: A partitioning tool (like `get_seqlen_balanced_partitions`) calculates a new assignment that minimizes the variance of tokens per rank [policy_and_value/policy_online/rlinf/utils/distributed.py:163-164]().
4. **Redistribution**: Tensors are moved across ranks to match the new balanced partitions.

Sources: [policy_and_value/policy_online/rlinf/utils/distributed.py:118-200](), [policy_and_value/policy_online/rlinf/utils/data_iter_utils.py:57-58]()

## Masked Normalization and Metrics

The framework provides specialized utilities for calculating RL metrics across distributed groups while accounting for sequence padding and masked values.

### Key Utilities
- **`masked_normalization`**: Normalizes values (like advantages) by calculating the mean and standard deviation only over non-masked tokens across the DP group [policy_and_value/policy_online/rlinf/utils/distributed.py:64-65]().
- **`compute_rollout_metrics`**: Aggregates rewards, sequence lengths, and advantages across the distributed data parallel group using `all_reduce` and `all_gather_object` [policy_and_value/policy_online/rlinf/utils/distributed.py:33-115]().
- **`compute_loss_mask`**: Generates a binary mask for action chunks based on the `dones` signal, ensuring that loss is not calculated for steps after an environment has terminated [policy_and_value/policy_online/rlinf/utils/metric_utils.py:110-131]().

### Distributed Metric Entity Map
This diagram maps the metric calculation functions to the distributed primitives they utilize.

"Distributed Utility Mapping"
```mermaid
graph LR
    subgraph "Code Entity Space"
        CRM["compute_rollout_metrics"]
        MN["masked_normalization"]
        CLM["compute_loss_mask"]
    end

    subgraph "Distributed Operations"
        AR["torch.distributed.all_reduce"]
        AGO["torch.distributed.all_gather_object"]
        DPG["Data Parallel Group"]
    end

    CRM --> AR
    CRM --> AGO
    MN --> AR
    AR --> DPG
    AGO --> DPG
```
Sources: [policy_and_value/policy_online/rlinf/utils/distributed.py:33-115](), [policy_and_value/policy_online/rlinf/utils/metric_utils.py:110-131]()

## Module Replacement System

The `module2replace` directory contains drop-in replacements for standard components to support advanced training features like layer-wise optimization and custom scheduling.

### Implementation Details
- **Optimization**: The `optimization.py` file provides schedulers compatible with RISE's distributed architecture, including `get_cosine_schedule_with_warmup` and `get_linear_schedule_with_warmup` [policy_and_value/policy_online/rlinf/module2replace/optimization.py:105-173]().
- **Layer-Wise Training**: Supports `LayerWiseDummyOptimizer` and `LayerWiseDummyScheduler` for memory-efficient training where gradients are processed per-layer [policy_and_value/policy_online/rlinf/module2replace/optimization.py:25-26]().

Sources: [policy_and_value/policy_online/rlinf/module2replace/optimization.py:1-173]()

## Checkpoint Conversion and Rules

The `BaseConvertor` and `ConvertorRule` classes provide a regex-based system for mapping weight names between different model formats (e.g., HuggingFace to Megatron).

| Rule Component | Description |
| :--- | :--- |
| `pattern` | A `re.Pattern` used to match parameter names in the state dict [policy_and_value/policy_online/rlinf/utils/convertor/utils.py:149-150](). |
| `transform` | A `TransformType` (e.g., `SPLIT_QKV`, `SPLIT_FC1`) defining how to slice the tensor [policy_and_value/policy_online/rlinf/utils/convertor/utils.py:22-28](). |
| `targets` | A list of output names for the resulting shards [policy_and_value/policy_online/rlinf/utils/convertor/utils.py:151-152](). |

Sources: [policy_and_value/policy_online/rlinf/utils/convertor/utils.py:148-181]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/data_collection/collect_data.py](deploy/data_collection/collect_data.py)
- [deploy/data_collection/collect_inference_data.py](deploy/data_collection/collect_inference_data.py)
- [deploy/packages/openpi-client/src/openpi_client/image_tools.py](deploy/packages/openpi-client/src/openpi_client/image_tools.py)
- [deploy/piper_deploy.py](deploy/piper_deploy.py)
- [dynamics/dynamics_model/models/action_patches/patches.py](dynamics/dynamics_model/models/action_patches/patches.py)
- [dynamics/dynamics_model/models/ltx_models/action_encoder_control.py](dynamics/dynamics_model/models/ltx_models/action_encoder_control.py)
- [dynamics/dynamics_model/models/pipeline/custom_pipeline.py](dynamics/dynamics_model/models/pipeline/custom_pipeline.py)
- [dynamics/dynamics_model/utils/data_utils.py](dynamics/dynamics_model/utils/data_utils.py)
- [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/dataset.py](policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/dataset.py)
- [policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py](policy_and_value/policy_offline_and_value/mini_lerobot/src/mini_lerobot/metadata.py)
- [policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py](policy_and_value/policy_offline_and_value/packages/openpi-client/src/openpi_client/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/debug.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py](policy_and_value/policy_offline_and_value/src/openpi_value/shared/image_tools.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py](policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py](policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py)
- [policy_and_value/policy_online/rlinf/algorithms/advantages.py](policy_and_value/policy_online/rlinf/algorithms/advantages.py)
- [policy_and_value/policy_online/rlinf/algorithms/registry.py](policy_and_value/policy_online/rlinf/algorithms/registry.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/base.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/checkpoint.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/checkpoint.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp.py)
- [policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py](policy_and_value/policy_online/rlinf/hybrid_engines/fsdp/strategy/fsdp2.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/reward_model.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py](policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py)
- [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py](policy_and_value/policy_online/rlinf/scheduler/channel/channel.py)
- [policy_and_value/policy_online/rlinf/scheduler/channel/channel_worker.py](policy_and_value/policy_online/rlinf/scheduler/channel/channel_worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py](policy_and_value/policy_online/rlinf/scheduler/worker/worker.py)
- [policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py](policy_and_value/policy_online/rlinf/scheduler/worker/worker_group.py)
- [policy_and_value/policy_online/rlinf/utils/distributed.py](policy_and_value/policy_online/rlinf/utils/distributed.py)
- [policy_and_value/policy_online/rlinf/utils/initialize.py](policy_and_value/policy_online/rlinf/utils/initialize.py)
- [policy_and_value/policy_online/rlinf/utils/metric_utils.py](policy_and_value/policy_online/rlinf/utils/metric_utils.py)
- [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py](policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py)
- [policy_and_value/policy_online/rlinf/workers/rollout/utils.py](policy_and_value/policy_online/rlinf/workers/rollout/utils.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py)

</details>



This page provides definitions and technical details for core terms, architectural components, and domain concepts within the RISE codebase. It serves as a reference for understanding how high-level robotic and reinforcement learning (RL) concepts are mapped to specific code entities.

## Core Domain Concepts

### Action Chunking
A technique where the policy predicts a sequence of future actions (a "chunk") instead of a single step. This improves temporal consistency and handles multi-modal action distributions.
*   **Implementation**: Controlled by `action_chunk` in `OpenPi0Config` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:97-97]().
*   **Management**: Handled during deployment by the `StreamActionBuffer` which integrates new chunks into a continuous execution stream [deploy/piper_deploy.py:126-132]().

### Vision-Language-Action (VLA) Model
A multimodal model that takes images (vision) and text prompts (language) to produce robot control signals (action).
*   **Primary Model**: `PI0Pytorch` [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py:28-28]().
*   **RL Variant**: `OpenPi0ForRLActionPrediction` extends the base model for reinforcement learning tasks [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-125]().

### Flow Matching / Flow-SDE
A generative modeling framework used for action prediction. It learns a vector field that "flows" noise into the desired action distribution.
*   **Methods**: Supports `flow_sde`, `flow_noise`, and `flow_cps` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:85-85]().
*   **Denoising**: The number of iterative steps is defined by `num_steps_get_action` [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:100-100]().

---

## Code Entity Mapping: Training & Inference

The following diagram illustrates the relationship between high-level system roles and the specific classes that implement them within the `rlinf` (Reinforcement Learning Infrastructure) and `openpi` frameworks.

### System Role to Code Entity Mapping
```mermaid
graph TD
    subgraph "Distributed Infrastructure"
        "Worker_Base"["Worker (Base Class)"] --> "Actor_Worker"["MegatronActor / FSDPActor"]
        "Worker_Base" --> "Rollout_Worker"["RolloutWorker"]
    end

    subgraph "Model Components"
        "Actor_Worker" -- "manages" --> "Action_Model"["OpenPi0ForRLActionPrediction"]
        "Action_Model" -- "contains" --> "Value_Head"["ValueHead"]
        "Action_Model" -- "contains" --> "Policy_Backbone"["PI0Pytorch"]
    end

    subgraph "Data & Communication"
        "Channel"["Channel (Queue-based IO)"] -- "transfers" --> "Rollout_Result"["RolloutResult"]
        "Rollout_Result" -- "converts to" --> "Actor_Batch"["Actor Batch (Tensor Dict)"]
    end

    style "Worker_Base" stroke-dasharray: 5 5
```
**Sources:**
*   `Worker` base class: [policy_and_value/policy_online/rlinf/scheduler/worker/worker.py:99-102]()
*   Actor implementations: [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97-97](), [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:63-63]()
*   Action model: [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-125]()
*   Data structures: [policy_and_value/policy_online/rlinf/data/io_struct.py]() (referenced in [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:175-183]())

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Actor** | A distributed worker responsible for model training (gradient steps) and computing log-probabilities. | `MegatronActor` [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97]() |
| **Rollout** | The process of running the current policy in an environment (simulated or real) to collect trajectories. | `RolloutResult` [policy_and_value/policy_online/rlinf/data/io_struct.py]() |
| **Middle File** | An intermediate checkpoint format used to convert weights between HuggingFace and Megatron. | `convert_middle_file_to_hf.py` [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:16-19]() |
| **DataTransformFn** | A protocol defining how raw observations are preprocessed into model-ready tensors. | `DataTransformFn` [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:137-138]() |
| **LeRobot Dataset** | A standardized dataset format for robotic trajectories, based on HuggingFace `datasets`. | `CustomLeRobotDataset` [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:82]() |
| **Action Expert** | The specific MLP/Transformer layers in Pi0 dedicated to processing action latents and noise. | `train_expert_only` flag [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:105-105]() |

---

## Data Flow: Deployment & Real-time Control

The deployment pipeline bridges the high-level policy inference with low-level robot hardware (Agilex Piper).

### Deployment Data Flow Diagram
```mermaid
graph LR
    subgraph "Robot Hardware (ROS)"
        "ROS_Obs"["JointState / Image Topics"]
        "ROS_Cmd"["PosCmd / Twist Topics"]
    end

    subgraph "piper_deploy.py"
        "Inference_Loop"["inference_fn_non_blocking_fast"]
        "Buffer"["StreamActionBuffer"]
        "Operator"["RosOperator"]
    end

    subgraph "Remote Server"
        "Policy_Server"["WebsocketPolicyServer"]
    end

    "ROS_Obs" --> "Operator"
    "Operator" --> "Inference_Loop"
    "Inference_Loop" -- "JSON Payload" --> "Policy_Server"
    "Policy_Server" -- "Action Chunk" --> "Inference_Loop"
    "Inference_Loop" --> "Buffer"
    "Buffer" -- "Smoothed Action" --> "Operator"
    "Operator" --> "ROS_Cmd"
```
**Sources:**
*   Inference loop: [deploy/piper_deploy.py:46-52]()
*   Action buffering: [deploy/piper_deploy.py:126-133]()
*   Websocket client: [deploy/piper_deploy.py:17-17]()
*   ROS message types: [deploy/piper_deploy.py:12-20]()

---

## Infrastructure & Parallelism

### Hybrid Engine
A system that allows switching or combining different distributed backends (Megatron-LM vs. FSDP) depending on hardware availability and model size.
*   **Megatron Backend**: Uses Tensor Parallelism (TP) and Pipeline Parallelism (PP) [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:118-120]().
*   **FSDP Backend**: Uses Fully Sharded Data Parallelism for memory efficiency [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:89-91]().

### Weight Resharding
The process of redistributing model weights across a different number of GPUs or parallelism strategies (e.g., from an Actor with TP=4 to a Rollout worker with TP=1).
*   **Implementation**: `MegatronCoreWeightReshard` [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:70-70]().
*   **Mechanism**: Handled during `sync_model_to_rollout` [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:136-143]().

### Channel
A communication abstraction used by the `rlinf` scheduler to pass data (like `RolloutResult`) between different distributed workers.
*   **Definition**: [policy_and_value/policy_online/rlinf/scheduler/channel/channel.py]()
*   **Usage**: `get_batch(channel)` in Actor workers [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:173-176]().

---
**Sources:**
*   `OpenPi0Config`: [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:78-121]()
*   `StreamActionBuffer`: [deploy/piper_deploy.py:126-153]()
*   `MegatronActor`: [policy_and_value/policy_online/rlinf/workers/actor/megatron_actor_worker.py:97-186]()
*   `FSDPActor`: [policy_and_value/policy_online/rlinf/workers/actor/fsdp_actor_worker.py:63-109]()
*   `LeRobotDatasetMetadata`: [policy_and_value/policy_offline_and_value/src/openpi_value/training/custom_lerobot_dataset.py:82-105]()
*   `DataTransformFn`: [policy_and_value/policy_offline_and_value/src/openpi_value/transforms.py:137-149]()
*   Checkpoint conversion: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:15-20]()