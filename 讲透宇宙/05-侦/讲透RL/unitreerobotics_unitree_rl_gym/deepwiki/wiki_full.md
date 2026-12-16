# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc/setup_en.md](doc/setup_en.md)
- [doc/setup_zh.md](doc/setup_zh.md)
- [setup.py](setup.py)

</details>



The Unitree RL Gym is a comprehensive framework for training, evaluating, and deploying reinforcement learning policies for Unitree robots. It provides a complete pipeline from simulation-based training to deployment on physical hardware, supporting various Unitree models including Go2, G1, H1, and H1_2 [README.md:8-10]().

This page provides a high-level overview of the system's components, architecture, and workflow. For detailed installation instructions, see [Installation & Setup](#1.1). For an explanation of the directory organization, see [Project Structure](#1.2).

Sources: [README.md:8-10](), [setup.py:4-11]()

## Core Components

The Unitree RL Gym consists of four primary components that form a complete reinforcement learning pipeline. It bridges high-level reinforcement learning logic with low-level hardware interfaces and physics engines.

### Natural Language to Code Entity Mapping (Architecture)

The following diagram maps the conceptual components of the RL pipeline to their specific implementations and dependencies in the codebase.

```mermaid
flowchart TD
    subgraph "Core Components (Python Scripts)"
        TR["Training
        'train.py'"]
        PL["Play/Evaluation
        'play.py'"]
        STS["Sim2Sim
        'deploy_mujoco.py'"]
        STR["Sim2Real
        'deploy_real.py'"]
    end
    
    subgraph "External Libraries (Code Entities)"
        RSL["'rsl_rl'
        (PPO Implementation)"]
        ISAAC["'isaacgym'
        (Parallel Physics)"]
        MUJOCO["'mujoco'
        (Validation Sim)"]
        SDK["'unitree_sdk2py'
        (Robot Communication)"]
    end
    
    TR --> PL
    PL --> STS
    PL --> STR
    
    TR --> RSL
    TR --> ISAAC
    PL --> ISAAC
    STS --> MUJOCO
    STR --> SDK
```

*   **Training System**: Utilizes `isaacgym` for parallel physics simulation and `rsl_rl` for implementing PPO (Proximal Policy Optimization) [README.md:147-148]().
*   **Play/Evaluation System**: Visualizes results and exports the Actor network as `.pt` files [README.md:81-83]().
*   **Sim2Sim System**: Transfers policies to the MuJoCo simulator to ensure they are not overfit to Isaac Gym characteristics [README.md:34]().
*   **Sim2Real System**: Deploys policies to physical hardware via the `unitree_sdk2_python` interface [README.md:150]().

Sources: [README.md:32-35](), [README.md:144-150](), [setup.py:11]()

## Supported Robots

The system supports a variety of Unitree models, ranging from quadrupeds to humanoids [README.md:9-10]().

| Robot Model | Type | Training Task Identifier |
|-------------|------|--------------------------|
| **Go2**     | Quadruped | `go2` |
| **G1**      | Humanoid | `g1` |
| **H1**      | Humanoid | `h1` |
| **H1_2**    | Humanoid | `h1_2` |

Each robot model has specific configuration files and URDF descriptions, but they all share a unified workflow [README.md:48]().

Sources: [README.md:9-10](), [README.md:48]()

## Workflow Overview

The complete workflow for training and deploying reinforcement learning policies consists of four main stages.

### Workflow Code Mapping

The following diagram illustrates the data flow and file interactions between the main execution scripts.

```mermaid
sequenceDiagram
    participant TR as "legged_gym/scripts/train.py"
    participant PL as "legged_gym/scripts/play.py"
    participant S2S as "deploy/deploy_mujoco/deploy_mujoco.py"
    participant S2R as "deploy/deploy_real/deploy_real.py"
    
    Note over TR: Isaac Gym Training
    TR->>TR: PPO optimization loop
    TR->>PL: Saves 'model_XXX.pt' in 'logs/'
    
    Note over PL: Policy Evaluation & Export
    PL->>PL: Visual verification
    PL->>S2S: Exports 'policy_1.pt' (MLP) or 'policy_lstm_1.pt' (RNN)
    PL->>S2R: Exports 'policy_1.pt' (MLP) or 'policy_lstm_1.pt' (RNN)
    
    Note over S2S: MuJoCo Validation
    S2S->>S2S: Run with 'g1.yaml' or similar config
    
    Note over S2R: Physical Deployment
    S2R->>S2R: Real-time control via SDK2
```

1.  **Training**: Run via `train.py` using the `--task` argument. It saves models to the `logs/` directory [README.md:44-61]().
2.  **Evaluation (Play)**: Run via `play.py`. This script is responsible for exporting the policy into a format compatible with deployment scripts (MLP or RNN) [README.md:70-83]().
3.  **Sim2Sim**: Uses `deploy_mujoco.py` to run the exported policy in MuJoCo, typically configured via YAML files in `deploy/deploy_mujoco/configs/` [README.md:98-102]().
4.  **Sim2Real**: The final stage involves `deploy_real.py` for Python-based deployment or `deploy/deploy_real/cpp_g1` for high-performance C++ deployment [README.md:128-148]().

Sources: [README.md:26-35](), [README.md:44-61](), [README.md:70-83](), [README.md:98-102](), [README.md:128-148]()

## System Architecture

The Unitree RL Gym is built using a modular architecture that separates environment logic, robot configurations, and deployment interfaces.

### Task Registry and Base Classes

The system uses a central registration pattern to manage different robot tasks.

*   **Task Registry**: Manages the mapping between task names (e.g., `go2`, `g1`) and their respective environment classes and configurations.
*   **LeggedRobot**: The base environment class that provides common functionality like observation computation and reward processing.
*   **Robot Configurations**: Inheritance-based configuration classes (e.g., `LeggedRobotCfg`) define simulation parameters, asset paths, and reward weights.

### Deployment Architecture

For deployment, the system provides both Python and C++ implementations.
*   **Python Deployment**: Flexible and easy to iterate on, using `deploy_real.py` [README.md:128]().
*   **C++ Deployment**: Located in `deploy/deploy_real/cpp_g1`, this implementation uses **LibTorch** for high-performance inference on the robot's onboard computer [README.md:145-162]().

Sources: [README.md:128](), [README.md:145-162]()

## Dependencies

The system relies on several core external projects:

| Dependency | Purpose |
|------------|---------|
| **Isaac Gym** | High-performance parallel GPU physics simulation [doc/setup_en.md:59-61]() |
| **rsl_rl** | Implementation of the PPO algorithm [doc/setup_en.md:87-89]() |
| **MuJoCo** | Secondary physics engine for Sim2Sim validation [setup.py:11]() |
| **unitree_sdk2py** | Communication library for physical Unitree hardware [doc/setup_en.md:133-135]() |
| **PyTorch** | Neural network training and inference framework [doc/setup_en.md:51-53]() |

Sources: [doc/setup_en.md:51-151](), [setup.py:11]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc/setup_en.md](doc/setup_en.md)
- [doc/setup_zh.md](doc/setup_zh.md)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing and configuring the Unitree RL Gym environment. It covers all necessary dependencies required to train reinforcement learning policies for Unitree robots and deploy them in simulation or on physical robots.

## System Requirements

- **Operating System**: Ubuntu 18.04 or later (recommended) [doc/setup_en.md:5-5]()
- **GPU**: NVIDIA GPU [doc/setup_en.md:6-6]()
- **GPU Driver**: Version 525 or later (recommended) [doc/setup_en.md:7-7]()
- **Python**: Version 3.8 (recommended) [doc/setup_en.md:38-38]()

## Dependency Overview

The following diagram illustrates the main dependencies for the Unitree RL Gym system:

```mermaid
graph TD
    subgraph "unitree_rl_gym"
        main["unitree_rl_gym"]
    end
    
    subgraph "Required Dependencies"
        isaacgym["isaacgym"]
        rsl_rl["rsl_rl"]
        pytorch["PyTorch"]
        mujoco["mujoco==3.2.3"]
        numpy["numpy==1.20"]
        tb["tensorboard"]
        mpl["matplotlib"]
        yaml["pyyaml"]
    end
    
    subgraph "Optional Dependencies"
        sdk["unitree_sdk2_python"]
    end
    
    main --> isaacgym
    main --> rsl_rl
    main --> pytorch
    main --> mujoco
    main --> numpy
    main --> tb
    main --> mpl
    main --> yaml
    main -.-> sdk
    
    classDef optional stroke-dasharray: 5 5;
    class sdk optional;
```

Sources: [setup.py:11-11](), [doc/setup_en.md:133-135]()

## Installation Process

The installation follows this sequence:

```mermaid
flowchart LR
    A["Create Virtual Environment"] --> B["Install PyTorch"]
    B --> C["Install Isaac Gym"]
    C --> D["Install rsl_rl"]
    D --> E["Install unitree_rl_gym"]
    E --> F["Install unitree_sdk2py\n(optional - for real robots)"]
```

Sources: [doc/setup_en.md:11-153]()

## 1. Creating a Virtual Environment

It is recommended to use a virtual environment to isolate dependencies. [doc/setup_en.md:11-13]()

### 1.1 Install Miniconda (if not already installed)

```bash
mkdir -p ~/miniconda3
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O ~/miniconda3/miniconda.sh
bash ~/miniconda3/miniconda.sh -b -u -p ~/miniconda3
rm ~/miniconda3/miniconda.sh
```
[doc/setup_en.md:19-24]()

After installation, initialize Conda:

```bash
~/miniconda3/bin/conda init --all
source ~/.bashrc
```
[doc/setup_en.md:28-31]()

### 1.2 Create a New Environment

```bash
conda create -n unitree-rl python=3.8
```
[doc/setup_en.md:38-38]()

### 1.3 Activate the Environment

```bash
conda activate unitree-rl
```
[doc/setup_en.md:44-44]()

Sources: [doc/setup_en.md:11-45]()

## 2. Installing Core Dependencies

### 2.1 Install PyTorch

```bash
conda install pytorch==2.3.1 torchvision==0.18.1 torchaudio==2.3.1 pytorch-cuda=12.1 -c pytorch -c nvidia
```
[doc/setup_en.md:56-56]()

### 2.2 Install Isaac Gym

Isaac Gym is the physics simulation engine used for training reinforcement learning policies. [doc/setup_en.md:61-61]()

#### 2.2.1 Download Isaac Gym
Download [Isaac Gym](https://developer.nvidia.com/isaac-gym) from NVIDIA's official website. [doc/setup_en.md:65-65]()

#### 2.2.2 Install Isaac Gym
After downloading and extracting, navigate to the `isaacgym/python` folder and install:

```bash
cd isaacgym/python
pip install -e .
```
[doc/setup_en.md:72-73]()

#### 2.2.3 Verify Installation
Run the example to verify installation:

```bash
cd examples
python 1080_balls_of_solitude.py
```
[doc/setup_en.md:81-82]()

Sources: [doc/setup_en.md:59-85]()

### 2.3 Install rsl_rl

`rsl_rl` is the reinforcement learning algorithm library used by Unitree RL Gym. [doc/setup_en.md:89-89]()

```bash
git clone https://github.com/leggedrobotics/rsl_rl.git
cd rsl_rl
git checkout v1.0.2
pip install -e .
```
[doc/setup_en.md:96-111]()

Sources: [doc/setup_en.md:87-112]()

## 3. Installing Unitree RL Gym

### 3.1 Clone the Repository

```bash
git clone https://github.com/unitreerobotics/unitree_rl_gym.git
```
[doc/setup_en.md:121-121]()

### 3.2 Install the Package

```bash
cd unitree_rl_gym
pip install -e .
```
[doc/setup_en.md:129-130]()

This command installs `unitree_rl_gym` along with dependencies defined in `setup.py`, such as `mujoco==3.2.3` and `numpy==1.20`. [setup.py:11-11]()

Sources: [doc/setup_en.md:114-131](), [setup.py:1-11]()

## 4. Installing unitree_sdk2py (Optional)

This library is required for Sim2Real deployment on physical Unitree robots. [doc/setup_en.md:133-135]()

```bash
git clone https://github.com/unitreerobotics/unitree_sdk2_python.git
cd unitree_sdk2_python
pip install -e .
```
[doc/setup_en.md:142-151]()

Sources: [doc/setup_en.md:133-152]()

## Code Structure and Dependencies Mapping

The following diagram associates the installed components with the code entities they support:

```mermaid
graph TD
    subgraph "External Components"
        isaacgym["isaacgym (NVIDIA Simulation)"]
        rsl_rl["rsl_rl (PPO Implementation)"]
        mujoco["mujoco (Sim2Sim Physics)"]
        sdk2py["unitree_sdk2py (Robot Communication)"]
    end
    
    subgraph "unitree_rl_gym Entity Space"
        train_script["legged_gym/scripts/train.py"]
        play_script["legged_gym/scripts/play.py"]
        mujoco_deploy["deploy/deploy_mujoco/deploy_mujoco.py"]
        real_deploy["deploy/deploy_real/deploy_real.py"]
        cpp_g1["deploy/deploy_real/cpp_g1/"]
    end
    
    isaacgym --> train_script
    isaacgym --> play_script
    rsl_rl --> train_script
    mujoco --> mujoco_deploy
    sdk2py --> real_deploy
    libtorch["LibTorch (C++ Deployment)"] --> cpp_g1
```

Sources: [README.md:44-44](), [README.md:70-70](), [README.md:98-98](), [README.md:128-128](), [README.md:148-148]()

## Dependency Version Reference

| Dependency | Version | Purpose | Required for |
|------------|---------|---------|-------------|
| Python | 3.8 | Environment base | All |
| PyTorch | 2.3.1 | Neural network framework | Train/Play/Deploy |
| isaacgym | Latest | Rigid body simulation | Train/Play |
| rsl_rl | v1.0.2 | RL algorithm (PPO) | Train |
| mujoco | 3.2.3 | Simulation validation | Sim2Sim |
| numpy | 1.20 | Numerical math | All |
| unitree_sdk2py | Latest | Physical robot API | Sim2Real |

Sources: [setup.py:11-11](), [doc/setup_en.md:56-151]()

## Verifying the Installation

Verify the setup by running a pre-trained model visualization:

```bash
python legged_gym/scripts/play.py --task=g1
```
[README.md:70-70]()

If a window opens showing the G1 robot executing motion, the installation is correct. [README.md:85-89]()

## Troubleshooting

- **Isaac Gym Issues**: Refer to `isaacgym/docs/index.html`. [doc/setup_en.md:85-85]()
- **Module Not Found**: Ensure you are in the `unitree-rl` conda environment and all packages were installed with `pip install -e .`. [doc/setup_en.md:44-44](), [doc/setup_en.md:130-130]()
- **GPU Errors**: Verify NVIDIA driver version is 525+ and `pytorch-cuda=12.1` is correctly installed. [doc/setup_en.md:7-7](), [doc/setup_en.md:56-56]()

Sources: [doc/setup_en.md:156-158]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [legged_gym/LICENSE](legged_gym/LICENSE)
- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/base/base_config.py](legged_gym/envs/base/base_config.py)
- [legged_gym/envs/base/base_task.py](legged_gym/envs/base/base_task.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



This document provides a detailed overview of the Unitree RL Gym repository organization, highlighting key directories and their contents. The project follows a modular architecture designed to support multiple robot platforms through a unified interface.

## Repository Organization

The repository is structured to separate environment logic, training algorithms, and deployment utilities.

```mermaid
graph TD
    subgraph "Root Repository"
        ROOT["unitree_rl_gym"]
        LEGGED["legged_gym/"]
        DEPLOY["deploy/"]
        LOGS["logs/"]
        DOC["doc/"]
    end

    ROOT --> LEGGED
    ROOT --> DEPLOY
    ROOT --> LOGS
    ROOT --> DOC

    subgraph "Core Training & Simulation"
        LEGGED --> SCRIPTS["scripts/"]
        SCRIPTS --> TRAIN["train.py"]
        SCRIPTS --> PLAY["play.py"]
        
        LEGGED --> ENVS["envs/"]
        LEGGED --> UTILS["utils/"]
        LEGGED --> TASK_REG["utils/task_registry.py"]
    end

    subgraph "Deployment"
        DEPLOY --> MUJOCO["deploy_mujoco/"]
        DEPLOY --> REAL["deploy_real/"]
        DEPLOY --> PRETRAIN["pre_train/"]
        
        MUJOCO --> MUJ_SCRIPT["deploy_mujoco.py"]
        MUJOCO --> MUJ_CONFIG["configs/"]
        
        REAL --> REAL_SCRIPT["deploy_real.py"]
        REAL --> REAL_CONFIG["configs/"]
        REAL --> CPP_G1["cpp_g1/"]
        
        PRETRAIN --> ROBOT_MODEL["{robot}/motion.pt"]
    end

    subgraph "Training Results"
        LOGS --> EXP["{experiment_name}/"]
        EXP --> RUN["{date_time}_{run_name}/"]
        EXP --> EXPORTED["exported/policies/"]
        
        RUN --> MODEL["model_{iteration}.pt"]
        EXPORTED --> MLP["policy_1.pt"]
        EXPORTED --> RNN["policy_lstm_1.pt"]
    end
```

Sources: [README.md:22-149](), [legged_gym/scripts/train.py:1-18](), [legged_gym/scripts/play.py:1-51]()

## Key Directories and Files

### legged_gym/

The `legged_gym/` directory contains the core training logic and environment definitions. It serves as the primary workspace for RL research and model development.

```mermaid
graph TD
    LEGGED["legged_gym/"] --> SCRIPTS["scripts/"]
    LEGGED --> ENVS["envs/"]
    LEGGED --> UTILS["utils/"]

    SCRIPTS --> TRAIN["train.py: Main training script"]
    SCRIPTS --> PLAY["play.py: Visualization script"]

    ENVS --> BASE["base/"]
    ENVS --> GO2["go2/"]
    ENVS --> G1["g1/"]
    ENVS --> H1["h1/"]
    ENVS --> H1_2["h1_2/"]
    ENVS --> INIT_ENVS["__init__.py: Task Registration"]

    BASE --> BASE_ENV["legged_robot.py: Base environment class"]
    BASE --> BASE_CFG["legged_robot_config.py: Base configuration"]
    BASE --> BASE_TASK["base_task.py: Isaac Gym interface"]

    UTILS --> TASK_REG["task_registry.py: TaskRegistry class"]
    UTILS --> HELPERS["helpers.py: Argument parsing & config helpers"]
```

Sources: [legged_gym/envs/__init__.py:1-17](), [legged_gym/utils/task_registry.py:15-129](), [legged_gym/envs/base/base_task.py:9-115]()

#### Key Files in legged_gym/

- **scripts/train.py**: Orchestrates the training process by calling `task_registry.make_env` and `task_registry.make_alg_runner` [legged_gym/scripts/train.py:11-14]().
- **scripts/play.py**: Loads a trained policy for visualization and can export the model as a JIT module using `export_policy_as_jit` [legged_gym/scripts/play.py:36-40]().
- **utils/task_registry.py**: Defines the `TaskRegistry` class which manages the mapping between task names (e.g., "g1", "h1_2") and their corresponding environment classes and configurations [legged_gym/utils/task_registry.py:15-24]().
- **envs/base/base_task.py**: Provides the `BaseTask` class that handles low-level Isaac Gym interactions, including buffer allocation for observations and rewards [legged_gym/envs/base/base_task.py:41-52]().

### deploy/

The `deploy/` directory contains tools for Sim2Sim and Sim2Real transition.

- **deploy_mujoco/**: Contains `deploy_mujoco.py` and robot-specific YAML configurations (e.g., `g1.yaml`) to run trained policies in the MuJoCo simulator [README.md:94-108]().
- **deploy_real/**: Contains `deploy_real.py` for physical robot deployment and a C++ implementation for the G1 robot in `cpp_g1/` [README.md:124-149]().
- **pre_train/**: Stores validated motion policies for Unitree robots, typically named `motion.pt` [README.md:112]().

### logs/

The `logs/` directory is the default destination for all training artifacts [README.md:61]().
- **Checkpoints**: Saved as `model_{iteration}.pt` within run-specific folders [legged_gym/utils/task_registry.py:110-111]().
- **Exported Policies**: When `play.py` is run with `EXPORT_POLICY = True`, it saves `policy_1.pt` (MLP) or `policy_lstm_1.pt` (RNN) in the `exported/policies/` subdirectory [legged_gym/scripts/play.py:37-40](), [README.md:81-84]().

## Data Flow and Code Entity Interaction

The following diagram illustrates the interaction between high-level commands and the underlying code entities during the training and deployment lifecycle.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        TRAIN_CMD["'python train.py --task=g1'"]
        PLAY_CMD["'python play.py --task=g1'"]
        DEPLOY_CMD["'python deploy_real.py ...'"]
    end

    subgraph "Code Entity Space (Training)"
        TR["task_registry.py: task_registry"]
        T_SCRIPT["train.py: train()"]
        ENV_CLASS["g1_env.py: G1Robot"]
        CFG_CLASS["g1_config.py: G1RoughCfg"]
        RUNNER["rsl_rl: OnPolicyRunner"]
        
        TRAIN_CMD --> T_SCRIPT
        T_SCRIPT --> TR
        TR -- "make_env" --> ENV_CLASS
        TR -- "get_cfgs" --> CFG_CLASS
        T_SCRIPT -- "learn" --> RUNNER
    end

    subgraph "Data Artifacts"
        PT_FILE["model_xxx.pt"]
        JIT_FILE["policy_lstm_1.pt"]
        
        RUNNER -- "save" --> PT_FILE
        PT_FILE -- "load" --> JIT_FILE
    end

    subgraph "Code Entity Space (Deployment)"
        D_SCRIPT["deploy_real.py"]
        SDK["unitree_sdk2_python"]
        
        PLAY_CMD -- "export_policy_as_jit" --> JIT_FILE
        DEPLOY_CMD --> D_SCRIPT
        JIT_FILE --> D_SCRIPT
        D_SCRIPT --> SDK
    end
```

Sources: [legged_gym/scripts/train.py:11-14](), [legged_gym/scripts/play.py:31-40](), [legged_gym/utils/task_registry.py:36-126](), [README.md:28-35]()

## Robot Configuration Structure

Each supported robot follows a standardized configuration pattern using inheritance from `LeggedRobotCfg` and `LeggedRobotCfgPPO` [legged_gym/envs/g1/g1_config.py:1-3]().

| Component | Code Entity Example (G1) | Purpose |
| :--- | :--- | :--- |
| **Environment Cfg** | `G1RoughCfg` | Defines URDF path, joint stiffness/damping, and observation dimensions [legged_gym/envs/g1/g1_config.py:3-67](). |
| **PPO/Runner Cfg** | `G1RoughCfgPPO` | Defines hidden layer sizes, learning rate, and experiment names [legged_gym/envs/g1/g1_config.py:91-108](). |
| **Robot Class** | `G1Robot` | Implements robot-specific logic (if any) on top of `LeggedRobot` [legged_gym/envs/__init__.py:9-10](). |
| **Registration** | `task_registry.register` | Maps the string "g1" to the class and config instances [legged_gym/envs/__init__.py:17](). |

Sources: [legged_gym/envs/g1/g1_config.py:1-108](), [legged_gym/envs/__init__.py:1-17](), [legged_gym/envs/h1_2/h1_2_config.py:4-130]()

## External Dependencies

The project integrates several key libraries to bridge simulation and reality:

| Dependency | Purpose |
| :--- | :--- |
| **Isaac Gym** | High-performance GPU-based physics simulation for massive parallelization [legged_gym/envs/base/base_task.py:3-12](). |
| **rsl_rl** | Implementation of the PPO (Proximal Policy Optimization) algorithm and `OnPolicyRunner` [legged_gym/utils/task_registry.py:8-9](). |
| **LibTorch** | C++ interface for PyTorch, required for high-performance C++ deployment on robots like G1 [README.md:157-162](). |
| **unitree_sdk2** | Communication layer for interacting with physical Unitree hardware [README.md:128-134](). |

Sources: [legged_gym/utils/task_registry.py:8-12](), [README.md:143-162]()

---

# Page: Core Workflow

# Core Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc/setup_en.md](doc/setup_en.md)
- [doc/setup_zh.md](doc/setup_zh.md)

</details>



## Purpose and Scope

This document details the four-stage workflow that forms the core of the Unitree RL Gym system: **Train**, **Play**, **Sim2Sim**, and **Sim2Real**. It provides a high-level overview of the pipeline used to develop reinforcement learning policies, from initial simulation training to physical robot deployment.

The following child pages provide in-depth technical details for each stage:
- [Training](#2.1) — Detailed training process and configuration.
- [Evaluation](#2.2) — Visualization, evaluation, and policy export.
- [Sim2Sim Deployment](#2.3) — Deployment to the MuJoCo simulator.
- [Sim2Real Deployment](#2.4) — Deployment to physical Unitree hardware.

## End-to-End Workflow Overview

The Unitree RL Gym workflow follows a progressive path from Isaac Gym simulation to real-world application:

```mermaid
flowchart LR
    subgraph "Stage 1: Train"
        train["train.py
        Isaac Gym Simulation"]
        checkpoint["model_&lt;iteration&gt;.pt
        Checkpoints"]
    end
    
    subgraph "Stage 2: Play"
        play["play.py
        Evaluation & Visualization"]
        export["Exported Policies:
        policy_1.pt (MLP)
        policy_lstm_1.pt (RNN)"]
    end
    
    subgraph "Stage 3: Sim2Sim"
        mujoco["deploy_mujoco.py
        MuJoCo Simulation"]
    end
    
    subgraph "Stage 4: Sim2Real"
        real["deploy_real.py
        Physical Robot"]
    end
    
    train --> checkpoint
    checkpoint --> play
    play --> export
    export --> mujoco
    export --> real
```

Sources: [README.md:26-35]()

## Workflow Stages

### Stage 1: Train
The training phase utilizes the Isaac Gym simulator to allow the robot to interact with its environment. The goal is to find a policy that maximizes the rewards defined in the task configuration. For details, see [Training](#2.1).

*   **Entry Point**: `legged_gym/scripts/train.py` [README.md:44-45]()
*   **Key Parameters**: `--task` (e.g., `go2`, `g1`), `--num_envs`, and `--max_iterations`. [README.md:48-59]()
*   **Output**: Model checkpoints saved as `model_<iteration>.pt`. [README.md:61-61]()

### Stage 2: Play
The Play stage is used to visualize training results and verify policy performance. Critically, this stage handles the export of the Actor network for deployment. For details, see [Evaluation](#2.2).

*   **Entry Point**: `legged_gym/scripts/play.py` [README.md:70-71]()
*   **Export Behavior**: Standard MLP networks are saved as `policy_1.pt`, while RNN/LSTM networks are saved as `policy_lstm_1.pt`. [README.md:81-84]()
*   **Export Path**: `logs/{experiment_name}/exported/policies`. [README.md:81-81]()

### Stage 3: Sim2Sim (MuJoCo)
Before moving to hardware, policies are often tested in MuJoCo. This ensures the policy generalizes beyond Isaac Gym's specific simulation characteristics. For details, see [Sim2Sim Deployment](#2.3).

*   **Entry Point**: `deploy/deploy_mujoco/deploy_mujoco.py` [README.md:98-99]()
*   **Configuration**: Uses YAML files (e.g., `g1.yaml`) located in `deploy/deploy_mujoco/configs/`. [README.md:102-108]()
*   **Model Loading**: Defaults to `deploy/pre_train/{robot}/motion.pt` unless `policy_path` is updated in the YAML. [README.md:112-112]()

### Stage 4: Sim2Real (Physical Robot)
The final stage involves deploying the policy to physical hardware using the Unitree SDK. For details, see [Sim2Real Deployment](#2.4).

*   **Entry Point**: `deploy/deploy_real/deploy_real.py` [README.md:128-129]()
*   **Hardware Interface**: Requires a network interface (e.g., `enp3s0`) to communicate with the robot. [README.md:133-133]()
*   **Alternative Deployment**: A C++ implementation for G1 is also available in `deploy/deploy_real/cpp_g1`. [README.md:144-148]()

## Data Flow and Code Entities

The following diagram maps high-level workflow stages to specific scripts and configuration entities within the codebase.

```mermaid
flowchart TD
    subgraph "Isaac Gym Environment"
        train_script["legged_gym/scripts/train.py"]
        play_script["legged_gym/scripts/play.py"]
        task_cfg["LeggedRobotCfg"]
        ppo_cfg["LeggedRobotCfgPPO"]
    end
    
    subgraph "Deployment Environment"
        mujoco_script["deploy/deploy_mujoco/deploy_mujoco.py"]
        real_script["deploy/deploy_real/deploy_real.py"]
        yaml_cfg["deploy/&lt;env&gt;/configs/&lt;robot&gt;.yaml"]
    end

    subgraph "Artifacts"
        ckpt["logs/&lt;exp&gt;/model_&lt;N&gt;.pt"]
        exported["logs/&lt;exp&gt;/exported/policy_lstm_1.pt"]
    end

    train_script --> ckpt
    ckpt --> play_script
    play_script --> exported
    exported --> yaml_cfg
    yaml_cfg --> mujoco_script
    yaml_cfg --> real_script
```

Sources: [README.md:26-140]()

## Configuration and Artifact Management

The system manages different robot models and training runs through a structured directory and configuration hierarchy.

### Checkpoint and Export Structure
Checkpoints are generated during training, while deployment-ready policies are generated during the "Play" phase.

| Artifact Type | File Pattern | Source Directory |
| :--- | :--- | :--- |
| **Training Checkpoint** | `model_<iteration>.pt` | `logs/<experiment_name>/<run_name>/` |
| **Exported MLP Policy** | `policy_1.pt` | `logs/<experiment_name>/exported/policies/` |
| **Exported LSTM Policy** | `policy_lstm_1.pt` | `logs/<experiment_name>/exported/policies/` |
| **Pre-trained Model** | `motion.pt` | `deploy/pre_train/<robot>/` |

Sources: [README.md:61-61](), [README.md:81-84](), [README.md:112-112]()

### Deployment Configuration Mapping
Deployment scripts (`deploy_mujoco.py` and `deploy_real.py`) rely on YAML configurations that bridge the gap between the RL policy and the target environment's specific parameters.

```mermaid
graph TD
    subgraph "Code Entity: deploy/&lt;stage&gt;/configs/"
        G1_YAML["g1.yaml"]
        H1_YAML["h1.yaml"]
        H1_2_YAML["h1_2.yaml"]
    end

    subgraph "System Targets"
        MUJOCO["MuJoCo Simulator"]
        REAL["Physical Robot (SDK2)"]
    end

    G1_YAML --> MUJOCO
    H1_YAML --> MUJOCO
    G1_YAML --> REAL
    H1_YAML --> REAL
```

Sources: [README.md:102-108](), [README.md:133-134]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/isaacgym_utils.py](legged_gym/utils/isaacgym_utils.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



## Purpose and Scope

This document describes the training process in the Unitree RL Gym system, which is the first stage in the four-stage workflow: Train → Play → Sim2Sim → Sim2Real. The training process uses Isaac Gym to create a high-performance simulation environment where the robot learns to optimize a policy through reinforcement learning.

For information about evaluating trained policies, see **2.2 Evaluation**. For information about deploying trained policies, see **2.3 Sim2Sim Deployment** and **2.4 Sim2Real Deployment**.

## Training Workflow Overview

Training in Unitree RL Gym involves using the PPO (Proximal Policy Optimization) algorithm to learn control policies for Unitree robots. The system supports multiple robot models, including G1, H1, and H1_2, through a unified configuration-based approach defined in `LeggedRobotCfg` [legged_gym/envs/base/legged_robot_config.py:3]().

### Training Process Diagram

```mermaid
flowchart TD
    CLI["CLI: train.py"]
    ARGS["get_args()
    (Parses Task/Device/Seed)"]
    TR_ENV["task_registry.make_env()"]
    TR_ALG["task_registry.make_alg_runner()"]
    ENV_INIT["LeggedRobot.__init__()
    (create_sim, _init_buffers)"]
    RUNNER["OnPolicyRunner
    (rsl_rl implementation)"]
    LEARN["ppo_runner.learn()
    (Max Iterations Loop)"]
    SAVE["runner.save()
    (model_xxx.pt)"]
    
    CLI --> ARGS
    ARGS --> TR_ENV
    ARGS --> TR_ALG
    TR_ENV --> ENV_INIT
    TR_ALG --> RUNNER
    ENV_INIT --> RUNNER
    RUNNER --> LEARN
    LEARN --> SAVE
```
Sources: [legged_gym/scripts/train.py:11-18](), [legged_gym/utils/task_registry.py:36-126](), [legged_gym/envs/base/legged_robot.py:21-47]()

## Running Training

Training is initiated through the command line using the `train.py` script:

```bash
python legged_gym/scripts/train.py --task=h1_2
```

### Command Line Parameters

The training script accepts numerous parameters to customize the training process via `get_args()` [legged_gym/scripts/train.py:17]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--task` | **Required**. Robot model to train (e.g., `g1`, `h1`, `h1_2`) | None |
| `--headless` | Run without graphical interface for higher performance | False |
| `--resume` | Resume training from a checkpoint | False |
| `--experiment_name` | Name of the experiment to run/load | From config |
| `--run_name` | Name of the run to execute/load | From config |
| `--load_run` | Name of the specific run folder to load | Latest run |
| `--checkpoint` | Checkpoint iteration number to load | Latest |
| `--num_envs` | Number of parallel environments | From config |
| `--sim_device` | Device for simulation (e.g., `cuda:0`) | `cuda:0` |
| `--rl_device` | Device for RL computation | `cuda:0` |

Sources: [legged_gym/scripts/train.py:11-18](), [legged_gym/utils/task_registry.py:75-126]()

### Code Flow in Training

When the training script executes:
1. `task_registry.make_env()`: Instantiates the environment class (typically `LeggedRobot` or a subclass) and initializes the Isaac Gym simulation [legged_gym/utils/task_registry.py:36-73]().
2. `task_registry.make_alg_runner()`: Creates an `OnPolicyRunner` from the `rsl_rl` library, handling the policy network and PPO algorithm setup [legged_gym/utils/task_registry.py:75-126]().
3. `ppo_runner.learn()`: The main training loop. It triggers the `learn` method which iterates for `max_iterations` [legged_gym/scripts/train.py:14]().

Sources: [legged_gym/scripts/train.py:11-14](), [legged_gym/utils/task_registry.py:126]()

## Task Registry System

The `TaskRegistry` is the central factory class for managing environment classes and their corresponding configurations [legged_gym/utils/task_registry.py:15-19]().

### Task Registry Architecture

```mermaid
classDiagram
    class TaskRegistry {
        +task_classes: dict[str, VecEnv]
        +env_cfgs: dict[str, LeggedRobotCfg]
        +train_cfgs: dict[str, LeggedRobotCfgPPO]
        +register(name, task_class, env_cfg, train_cfg)
        +make_env(name, args) Tuple
        +make_alg_runner(env, name, args) Tuple
    }
    
    class LeggedRobot {
        +step(actions)
        +post_physics_step()
        +compute_reward()
    }
    
    class OnPolicyRunner {
        +learn()
        +save(path)
        +load(path)
    }
    
    TaskRegistry --> LeggedRobot : Instantiates
    TaskRegistry --> OnPolicyRunner : Instantiates
```
Sources: [legged_gym/utils/task_registry.py:15-129](), [legged_gym/envs/base/legged_robot.py:21-49]()

## Configuration System

The repository uses a hierarchical configuration system. Every robot environment inherits from `LeggedRobotCfg` [legged_gym/envs/base/legged_robot_config.py:3](), while PPO training parameters inherit from `LeggedRobotCfgPPO` [legged_gym/envs/base/legged_robot_config.py:173]().

### Core Configuration Parameters

| Category | Parameter | Description |
|-----------|-----------|-------------|
| **Env** | `num_envs` | Number of parallel robot instances [legged_gym/envs/base/legged_robot_config.py:5]() |
| **Control** | `decimation` | Number of sim steps per policy step [legged_gym/envs/base/legged_robot_config.py:68]() |
| **Domain Rand** | `push_robots` | Periodically apply forces to the robot base [legged_gym/envs/base/legged_robot_config.py:97]() |
| **Rewards** | `scales` | Dictionary of reward components (e.g., `tracking_lin_vel`) [legged_gym/envs/base/legged_robot_config.py:102]() |
| **Runner** | `max_iterations` | Total training iterations [legged_gym/scripts/train.py:14]() |

Sources: [legged_gym/envs/base/legged_robot_config.py:3-173]()

## The Training Loop (LeggedRobot.step)

The interaction between the `OnPolicyRunner` and the environment occurs in the `step()` function.

```mermaid
sequenceDiagram
    participant R as OnPolicyRunner (rsl_rl)
    participant E as LeggedRobot (Env)
    participant G as Isaac Gym (PhysX)

    R->>E: step(actions)
    E->>E: clip_actions [legged_robot.py:56]
    loop decimation
        E->>E: _compute_torques(actions)
        E->>G: set_dof_actuation_force_tensor()
        E->>G: simulate()
        E->>G: refresh_dof_state_tensor()
    end
    E->>E: post_physics_step()
    E->>E: check_termination()
    E->>E: compute_reward()
    E->>E: compute_observations()
    E->>R: obs, rewards, dones, extras
```
Sources: [legged_gym/envs/base/legged_robot.py:49-117]()

## Training Output and Checkpoints

Training results are saved automatically. The `TaskRegistry` determines the path using the experiment and run names:

- **Root Directory**: `logs/<experiment_name>/` [legged_gym/utils/task_registry.py:110]()
- **Run Directory**: `<date_time>_<run_name>/` [legged_gym/utils/task_registry.py:111]()
- **Checkpoints**: `model_<iteration>.pt` are saved within the run directory by the `OnPolicyRunner`.

When `resume=True` is passed via command line or config, the `TaskRegistry` uses `get_load_path` to find the specified checkpoint and calls `runner.load()` before starting the training loop [legged_gym/utils/task_registry.py:120-125]().

Sources: [legged_gym/utils/task_registry.py:109-126]()

## Performance Considerations

- **GPU Acceleration**: Both simulation (`--sim_device`) and RL (`--rl_device`) should typically be set to `cuda:0` for maximum throughput [legged_gym/utils/task_registry.py:71-118]().
- **Headless Mode**: Use `--headless` to disable the Isaac Gym viewer, significantly reducing CPU/GPU overhead during long training runs [legged_gym/utils/task_registry.py:72]().
- **Decimation**: The `control.decimation` parameter determines the policy frequency. A decimation of 4 with a sim DT of 0.005s results in a 50Hz policy [legged_gym/envs/base/legged_robot_config.py:68, 155]().

Sources: [legged_gym/envs/base/legged_robot_config.py:68-155](), [legged_gym/utils/task_registry.py:71-72]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/pre_train/g1/motion.pt](deploy/pre_train/g1/motion.pt)
- [deploy/pre_train/h1/motion.pt](deploy/pre_train/h1/motion.pt)
- [deploy/pre_train/h1_2/motion.pt](deploy/pre_train/h1_2/motion.pt)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



This document explains how to visualize and evaluate trained policies in the Unitree RL Gym framework using `play.py`, as well as how to export policies for subsequent deployment. For information about the training process, see [Training](2.1), and for deployment options, see [Sim2Sim Deployment](2.3) and [Sim2Real Deployment](2.4).

## Overview of the Evaluation Process

Evaluation serves as a critical bridge between training and deployment in the reinforcement learning workflow. After training a policy, it's essential to verify its performance in a controlled environment before deploying it to simulators or physical robots.

```mermaid
flowchart LR
    subgraph "Unitree RL Workflow"
        direction LR
        train["Train (train.py)"]
        play["Evaluate (play.py)"]
        sim2sim["MuJoCo (deploy_mujoco.py)"]
        sim2real["Real Robot (deploy_real.py)"]
        
        train -->|"model_<iteration>.pt"| play
        play -->|"policy_1.pt/\npolicy_lstm_1.pt"| sim2sim
        play -->|"policy_1.pt/\npolicy_lstm_1.pt"| sim2real
    end
```

The evaluation step allows you to:
1. Visually confirm the policy's behavior using the Isaac Gym viewer.
2. Verify the policy meets performance expectations without training noise.
3. Export the trained policy as a TorchScript (JIT) module for C++ or Python deployment.

Sources: [legged_gym/scripts/play.py:1-52](), [legged_gym/scripts/train.py:11-14]()

## Running Policy Evaluation

### Command-Line Usage

To evaluate a trained policy, use the following command:

```bash
python legged_gym/scripts/play.py --task=<robot_type>
```

Where `<robot_type>` is one of the registered tasks (e.g., `g1`, `h1`, or `h1_2`).

### Key Command-Line Parameters

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `--task` | Required parameter specifying the robot type/task name | [legged_gym/scripts/play.py:16]() |
| `--headless` | Run without visualization | [legged_gym/utils/task_registry.py:72]() |
| `--resume` | Resume from a checkpoint in logs | [legged_gym/scripts/play.py:32]() |
| `--load_run` | Specific run folder name to load from | [legged_gym/utils/task_registry.py:123]() |
| `--checkpoint` | Specific checkpoint iteration number to load | [legged_gym/utils/task_registry.py:123]() |

By default, `play.py` loads the latest model from the most recent run in the experiment folder by setting `train_cfg.runner.resume = True` [legged_gym/scripts/play.py:32]().

Sources: [legged_gym/scripts/play.py:15-51](), [legged_gym/utils/task_registry.py:120-126]()

## How Policy Evaluation Works

The evaluation script `play.py` initializes the environment and the RL runner in a specific "test" configuration to ensure deterministic and clear visualization.

### Logic Flow and Entity Association

The following diagram maps the high-level evaluation steps to the specific classes and functions in the codebase.

```mermaid
flowchart TD
    subgraph "Logic Flow"
        A["Load Configs"] --> B["Override for Test"]
        B --> C["Create Env"]
        C --> D["Load Runner & Policy"]
        D --> E["JIT Export"]
        E --> F["Simulation Loop"]
    end

    subgraph "Code Entities"
        direction TB
        B1["LeggedRobotCfg"]
        C1["task_registry.make_env()"]
        D1["OnPolicyRunner.load()"]
        E1["export_policy_as_jit()"]
        F1["policy(obs)"]
    end

    A -.-> B1
    C -.-> C1
    D -.-> D1
    E -.-> E1
    F -.-> F1
```

When you run `play.py`, the following sequence occurs:

1. **Config Retrieval**: The script calls `task_registry.get_cfgs(name=args.task)` to fetch the registered `LeggedRobotCfg` and `LeggedRobotCfgPPO` [legged_gym/scripts/play.py:16]().
2. **Environment Overrides**: To simplify visualization, the script overrides several parameters [legged_gym/scripts/play.py:18-26]():
   - `env_cfg.env.num_envs`: Capped at 100.
   - `env_cfg.terrain.curriculum`: Set to `False`.
   - `env_cfg.noise.add_noise`: Set to `False`.
   - `env_cfg.domain_rand.push_robots`: Set to `False`.
3. **Initialization**: `task_registry.make_env` instantiates the task class (e.g., `G1`, `H1`) [legged_gym/utils/task_registry.py:68-72]().
4. **Policy Loading**: `task_registry.make_alg_runner` creates an `OnPolicyRunner` [legged_gym/utils/task_registry.py:118](). Because `resume` is `True`, it calls `runner.load(resume_path)` to restore the weights [legged_gym/utils/task_registry.py:125]().
5. **Inference Policy**: The script extracts the inference-optimized policy using `ppo_runner.get_inference_policy()` [legged_gym/scripts/play.py:34]().

Sources: [legged_gym/scripts/play.py:15-34](), [legged_gym/utils/task_registry.py:15-126]()

## Exporting Policies for Deployment

A primary function of `play.py` is to convert the PyTorch model into a standalone JIT (TorchScript) module. This is necessary for deployment in environments where the full `legged_gym` training code is not available (e.g., C++ control loops or optimized Python inference).

### The Export Function

The export is handled by `export_policy_as_jit`, which takes the `actor_critic` module from the algorithm [legged_gym/scripts/play.py:39]().

```mermaid
graph TD
    subgraph "Model Transformation"
        AC["ActorCritic Module"] -- "export_policy_as_jit()" --> TS["TorchScript Module"]
        TS -- "save()" --> PT["policy_1.pt / policy_lstm_1.pt"]
    end
    
    subgraph "Usage"
        PT -- "Load in C++" --> RealRobot["Unitree SDK / Sim2Real"]
        PT -- "Load in Python" --> MuJoCo["Sim2Sim Deployment"]
    end
```

### Export Locations
When `EXPORT_POLICY` is set to `True` [legged_gym/scripts/play.py:47](), policies are saved to:
`logs/<experiment_name>/exported/policies/` [legged_gym/scripts/play.py:38]().

The repository also includes pre-trained motion policies for reference:
- `deploy/pre_train/g1/motion.pt` [deploy/pre_train/g1/motion.pt:1]()
- `deploy/pre_train/h1/motion.pt` [deploy/pre_train/h1/motion.pt:1]()
- `deploy/pre_train/h1_2/motion.pt` [deploy/pre_train/h1_2/motion.pt:1]()

Sources: [legged_gym/scripts/play.py:36-41](), [deploy/pre_train/g1/motion.pt:1](), [deploy/pre_train/h1/motion.pt:1](), [deploy/pre_train/h1_2/motion.pt:1]()

## Execution Loop

The final stage of evaluation is the simulation loop, which runs for a duration based on the `max_episode_length` [legged_gym/scripts/play.py:42]().

```python
for i in range(10*int(env.max_episode_length)):
    actions = policy(obs.detach())
    obs, _, rews, dones, infos = env.step(actions.detach())
```

In this loop:
1. **Observation**: `obs` is detached from the computation graph for efficiency [legged_gym/scripts/play.py:43]().
2. **Inference**: The `policy` (the actor network) computes `actions` [legged_gym/scripts/play.py:43]().
3. **Step**: `env.step(actions)` applies the actions in Isaac Gym and returns the next state [legged_gym/scripts/play.py:44]().

Sources: [legged_gym/scripts/play.py:42-44]()

---

# Page: Sim2Sim Deployment

# Sim2Sim Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/deploy_mujoco/configs/g1.yaml](deploy/deploy_mujoco/configs/g1.yaml)
- [deploy/deploy_mujoco/configs/h1.yaml](deploy/deploy_mujoco/configs/h1.yaml)
- [deploy/deploy_mujoco/configs/h1_2.yaml](deploy/deploy_mujoco/configs/h1_2.yaml)
- [deploy/deploy_mujoco/deploy_mujoco.py](deploy/deploy_mujoco/deploy_mujoco.py)

</details>



## Overview

Sim2Sim deployment represents the third step in the Unitree RL Gym workflow (`Train → Play → Sim2Sim → Sim2Real`). This process involves taking policies trained in Isaac Gym and deploying them to the MuJoCo simulator. The purpose of Sim2Sim deployment is to verify that trained policies are robust and not overly dependent on specific characteristics of the Isaac Gym environment before attempting deployment on physical robots.

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:31-131]()

## Deployment Architecture

The Sim2Sim deployment system uses MuJoCo for physics simulation and evaluates the trained neural network policy within this environment. Below is the high-level architecture of the deployment process:

```mermaid
flowchart TD
    subgraph "Deployment Process"
        direction LR
        CONFIG["Configuration File
        (.yaml)"] --> LOADER["yaml.load"]
        LOADER --> DEPLOY["deploy_mujoco.py"]
        MODEL["Pre-trained Policy Model
        (torch.jit.load)"] --> DEPLOY
        XML["Robot XML Model
        (mujoco.MjModel.from_xml_path)"] --> DEPLOY
    end

    subgraph "Simulation Loop"
        DEPLOY --> OBS["Observation Construction"]
        OBS --> POLICY["policy(obs_tensor)"]
        POLICY --> ACTION["Action Processing"]
        ACTION --> CONTROL["pd_control()"]
        CONTROL --> PHYSICS["mujoco.mj_step"]
        PHYSICS --> |"Every control_decimation steps"| OBS
    end

    DEPLOY --> VIEWER["mujoco.viewer.launch_passive"]
    PHYSICS --> VIEWER
```

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:39-42](), [deploy/deploy_mujoco/deploy_mujoco.py:72-79](), [deploy/deploy_mujoco/deploy_mujoco.py:118-120]()

## Running Sim2Sim Deployment

### Command Line Usage

To deploy a trained policy to MuJoCo, use the following command:

```bash
python deploy/deploy_mujoco/deploy_mujoco.py {config_name}
```

Where `{config_name}` is the name of a configuration file located in the `deploy/deploy_mujoco/configs/` directory.

### Example

For deploying to a G1 robot:

```bash
python deploy/deploy_mujoco/deploy_mujoco.py g1.yaml
```

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:35-39]()

## Configuration Files

Each robot model has a corresponding YAML configuration file in `deploy/deploy_mujoco/configs/`. These files define all necessary parameters for deployment.

### Key Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `policy_path` | Path to the trained TorchScript policy model file |
| `xml_path` | Path to the MuJoCo XML model file |
| `simulation_duration` | Total simulation time in seconds |
| `simulation_dt` | Simulation time step in seconds |
| `control_decimation` | Number of simulation steps between control updates |
| `kps` | PD controller position gain values for each joint |
| `kds` | PD controller derivative gain values for each joint |
| `default_angles` | Default joint angles in radians |
| `ang_vel_scale` | Scaling factor for angular velocity in observation |
| `dof_pos_scale` | Scaling factor for joint positions in observation |
| `dof_vel_scale` | Scaling factor for joint velocities in observation |
| `action_scale` | Scaling factor for converting policy actions to joint targets |
| `cmd_scale` | Scaling factors for velocity commands [x, y, yaw] |
| `num_actions` | Dimension of the action space |
| `num_obs` | Dimension of the observation space |
| `cmd_init` | Initial command values [forward_velocity, lateral_velocity, yaw_rate] |

Below is an example of a configuration file for the G1 robot:

```yaml
policy_path: "{LEGGED_GYM_ROOT_DIR}/deploy/pre_train/g1/motion.pt"
xml_path: "{LEGGED_GYM_ROOT_DIR}/resources/robots/g1_description/scene.xml"

# Total simulation time
simulation_duration: 60.0
# Simulation time step
simulation_dt: 0.002
# Controller update frequency (meets the requirement of simulation_dt * controll_decimation=0.02; 50Hz)
control_decimation: 10

kps: [100, 100, 100, 150, 40, 40, 100, 100, 100, 150, 40, 40]
kds: [2, 2, 2, 4, 2, 2, 2, 2, 2, 4, 2, 2]

default_angles: [-0.1, 0.0, 0.0, 0.3, -0.2, 0.0, -0.1, 0.0, 0.0, 0.3, -0.2, 0.0]

ang_vel_scale: 0.25
dof_pos_scale: 1.0
dof_vel_scale: 0.05
action_scale: 0.25
cmd_scale: [2.0, 2.0, 0.25]
num_actions: 12
num_obs: 47

cmd_init: [0.5, 0, 0]
```

Sources: [deploy/deploy_mujoco/configs/g1.yaml:1-26](), [deploy/deploy_mujoco/configs/h1.yaml:1-26](), [deploy/deploy_mujoco/configs/h1_2.yaml:1-26]()

## Deployment Process

The Sim2Sim deployment process follows a fixed sequence of operations. The diagram below illustrates the complete workflow:

```mermaid
sequenceDiagram
    participant User
    participant Loader as "deploy_mujoco.py (Main)"
    participant Policy as "torch.jit.load(policy_path)"
    participant Simulation as "mujoco.mj_step"
    participant Controller as "pd_control()"
    
    User->>Loader: Run script with config arg
    Loader->>Loader: Parse YAML configuration
    Loader->>Policy: Load policy_path
    Loader->>Simulation: Init mujoco.MjModel/MjData
    
    loop For simulation_duration seconds
        Loader->>Simulation: mujoco.mj_step(m, d)
        
        alt Every control_decimation steps
            Loader->>Loader: Construct obs array
            Loader->>Policy: policy(obs_tensor)
            Policy->>Loader: Return action
            Loader->>Loader: Update target_dof_pos
        end
        
        Loader->>Controller: pd_control(target_dof_pos, d.qpos[7:], ...)
        Controller->>Loader: Return tau
        Loader->>Simulation: d.ctrl[:] = tau
        Loader->>User: viewer.sync()
    end
```

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:65-131]()

## Code Structure and Components

### Main Components of the Deployment System

```mermaid
classDiagram
    class "deploy_mujoco.py" {
        +main()
        +pd_control(target_q, q, kp, target_dq, dq, kd)
        +get_gravity_orientation(quaternion)
    }
    
    class "MjModel" {
        +opt.timestep
    }
    
    class "MjData" {
        +qpos
        +qvel
        +ctrl
    }
    
    class "Policy" {
        +forward(obs_tensor)
    }
    
    "deploy_mujoco.py" --> "MjModel" : mujoco.MjModel.from_xml_path
    "deploy_mujoco.py" --> "MjData" : mujoco.MjData(m)
    "deploy_mujoco.py" --> "Policy" : torch.jit.load
    "deploy_mujoco.py" --> "deploy_mujoco.py" : calls pd_control
```

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:11-29](), [deploy/deploy_mujoco/deploy_mujoco.py:72-77](), [deploy/deploy_mujoco/deploy_mujoco.py:84]()

### Observation Construction

The observation vector `obs` is constructed using sensor data from MuJoCo, scaled by parameters defined in the YAML config:

| Order | Content | Source | Scale |
|-------|---------|--------|-------|
| `obs[:3]` | Angular Velocity | `d.qvel[3:6]` | `ang_vel_scale` |
| `obs[3:6]` | Gravity Orientation | `get_gravity_orientation(d.qpos[3:7])` | N/A |
| `obs[6:9]` | Commands | `cmd` | `cmd_scale` |
| `obs[9 : 9+num_actions]` | Joint Positions | `d.qpos[7:] - default_angles` | `dof_pos_scale` |
| `obs[9+num_actions : ...]` | Joint Velocities | `d.qvel[6:]` | `dof_vel_scale` |
| `obs[... : ...]` | Previous Actions | `action` | N/A |
| `obs[-2:]` | Phase Info | `sin(phase)`, `cos(phase)` | N/A |

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:94-117]()

### Control Flow

The control loop follows this sequence:

1. For each simulation time step (`simulation_dt`):
   - Apply PD control via `pd_control` to generate joint torques `tau` from `target_dof_pos` [deploy/deploy_mujoco/deploy_mujoco.py:84-85]().
   - Step the MuJoCo physics simulation via `mujoco.mj_step` [deploy/deploy_mujoco/deploy_mujoco.py:88]().
   - Update the passive viewer via `viewer.sync()` [deploy/deploy_mujoco/deploy_mujoco.py:125]().

2. Every `control_decimation` steps (matching policy frequency):
   - Construct the observation vector from current `MjData` [deploy/deploy_mujoco/deploy_mujoco.py:94-117]().
   - Run the policy network `policy(obs_tensor)` to get a new `action` [deploy/deploy_mujoco/deploy_mujoco.py:120]().
   - Convert the action to `target_dof_pos` using `action_scale` and `default_angles` [deploy/deploy_mujoco/deploy_mujoco.py:122]().

The policy is queried at a lower frequency (typically 50Hz, calculated as `1 / (simulation_dt * control_decimation)`) than the physics simulation (typically 500Hz).

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:79-131](), [deploy/deploy_mujoco/configs/g1.yaml:7-10]()

## PD Control Implementation

The deployment uses a Proportional-Derivative (PD) controller to generate joint torques based on target positions provided by the policy:

```python
def pd_control(target_q, q, kp, target_dq, dq, kd):
    """Calculates torques from position commands"""
    return (target_q - q) * kp + (target_dq - dq) * kd
```

The script extracts current joint positions from `d.qpos[7:]` and velocities from `d.qvel[6:]` to compute the control signal applied to `d.ctrl[:]`.

Sources: [deploy/deploy_mujoco/deploy_mujoco.py:26-28](), [deploy/deploy_mujoco/deploy_mujoco.py:84-85]()

---

# Page: Sim2Real Deployment

# Sim2Real Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/deploy_real/README.md](deploy/deploy_real/README.md)
- [deploy/deploy_real/README.zh.md](deploy/deploy_real/README.zh.md)
- [deploy/deploy_real/config.py](deploy/deploy_real/config.py)
- [deploy/deploy_real/deploy_real.py](deploy/deploy_real/deploy_real.py)

</details>



This page documents the process of deploying trained reinforcement learning policies to physical Unitree robots. It covers the final stage in the Unitree RL Gym workflow, where policies trained in simulation are transferred to real hardware for actual robot locomotion.

## 1. Overview

Sim2Real deployment represents the culmination of the reinforcement learning pipeline, allowing trained policies to control physical robots. The deployment system provides a structured approach to safely transfer policies from simulation to real-world Unitree robots.

```mermaid
flowchart LR
    subgraph "Natural Language Workflow"
        direction LR
        train_nl["1. Train Policy"] --> play_nl["2. Evaluate/Play"] 
        play_nl --> sim2sim_nl["3. Sim2Sim Test"]
        sim2sim_nl --> sim2real_nl["4. Physical Deployment"]
    end
    
    subgraph "Code Entity Space"
        direction LR
        train_py["train.py"] --> play_py["play.py"]
        play_py --> sim2sim_py["deploy_mujoco.py"]
        sim2sim_py --> sim2real_py["deploy_real.py"]
    end

    sim2real_nl -.-> sim2real_py
    class sim2real_py primary
    classDef primary stroke-width:3px
```

Sources: [deploy/deploy_real/README.md:1-3](), [deploy/deploy_real/deploy_real.py:1-20]()

## 2. Supported Robot Models

The deployment system currently supports the following Unitree robot models:

| Robot Model | Configuration File | Message Type (`msg_type`) |
|-------------|-------------------|---------------------------|
| G1          | `g1.yaml`         | "hg"                      |
| H1          | `h1.yaml`         | "go"                      |
| H1_2        | `h1_2.yaml`       | "hg"                      |

Each robot model has specific configuration parameters including motor indices, PID gains, and default joint positions defined in their respective YAML files.

Sources: [deploy/deploy_real/README.md:3-7](), [deploy/deploy_real/deploy_real.py:39-64]()

## 3. Deployment Architecture

The deployment system consists of several key components that work together to transfer control from simulation to physical robots. It relies heavily on `unitree_sdk2py` for low-level communication.

```mermaid
graph TD
    subgraph "Deployment System [deploy_real.py]"
        config_class["Config Class"] --> controller_class["Controller Class"]
        policy_jit["Policy Network (torch.jit.load)"] --> controller_class
        controller_class --> sdk_init["ChannelFactoryInitialize"]
        remote_class["RemoteController"] --> controller_class
    end
    
    subgraph "Communication Layer [unitree_sdk2py]"
        pub["ChannelPublisher"] --> lowcmd_msg["LowCmd (HG/Go)"]
        lowstate_msg["LowState (HG/Go)"] --> sub["ChannelSubscriber"]
    end
    
    controller_class --> pub
    sub --> controller_class
    lowcmd_msg <--> robot["Physical Unitree Robot"]
```

Sources: [deploy/deploy_real/deploy_real.py:23-64](), [deploy/deploy_real/config.py:6-44]()

### 3.1 Communication Flow

The control loop and state transitions are managed by the `Controller` class in `deploy_real.py`.

```mermaid
sequenceDiagram
    participant User
    participant Controller as Controller (deploy_real.py)
    participant SDK as unitree_sdk2py
    participant Robot as Physical Robot
    
    User->>Controller: python deploy_real.py {interface} {config}
    activate Controller
    Controller->>SDK: ChannelFactoryInitialize({interface})
    Controller->>Robot: wait_for_low_state()
    
    Note over Controller, Robot: Phase 1: Zero Torque
    Controller->>Robot: zero_torque_state()
    User->>Controller: Press START (KeyMap.start)
    
    Note over Controller, Robot: Phase 2: Default Pose
    Controller->>Robot: move_to_default_pos()
    Controller->>Robot: default_pos_state()
    User->>Controller: Press A (KeyMap.A)
    
    Note over Controller, Robot: Phase 3: Motion Control
    loop 1/control_dt Hz
        Robot->>Controller: LowState (IMU, q, dq)
        Controller->>Controller: run() loop
        Controller->>Controller: policy(obs)
        Controller->>Robot: send_cmd(LowCmd)
    end
    
    User->>Controller: Press SELECT (KeyMap.select)
    Controller->>Robot: create_damping_cmd()
    deactivate Controller
```

Sources: [deploy/deploy_real/deploy_real.py:67-151](), [deploy/deploy_real/deploy_real.py:242-265]()

## 4. Hardware Setup Requirements

1.  **Robot Preparation**: Start the robot in the hoisting state and wait for it to enter `zero torque mode` [deploy/deploy_real/README.md:21-23]().
2.  **Debugging Mode**: Press `L2+R2` on the remote control to enter debugging mode (damping state) [deploy/deploy_real/README.md:25-27]().
3.  **Network Configuration**: Connect via Ethernet. Configure the host IP to `192.168.123.x` (e.g., `192.168.123.162`) to communicate with the robot's internal network [deploy/deploy_real/README.md:30-34]().
4.  **Interface Identification**: Use `ifconfig` to find the interface name (e.g., `enp3s0`) [deploy/deploy_real/README.md:36-38]().

Sources: [deploy/deploy_real/README.md:21-38]()

## 5. Deployment Process

### 5.1 Running the Deployment Script

The entry point for deployment is `deploy_real.py`:

```bash
python deploy_real.py {net_interface} {config_name}
```

- `net_interface`: e.g., `enp3s0`.
- `config_name`: e.g., `g1.yaml`.

Sources: [deploy/deploy_real/README.md:12-17](), [deploy/deploy_real/deploy_real.py:228-241]()

### 5.2 Configuration Logic

The `Config` class in `deploy/deploy_real/config.py` parses YAML files to populate system parameters.

| Parameter | Description |
|-----------|-------------|
| `control_dt` | Control loop period (e.g., 0.02s) |
| `msg_type` | "hg" for G1/H1_2, "go" for H1 |
| `policy_path` | Path to the exported TorchScript (`.pt`) model |
| `kps` / `kds` | PD gains for the leg joints |
| `scales` | Scaling factors for observations (ang_vel, dof_pos, etc.) |

Sources: [deploy/deploy_real/config.py:11-44]()

## 6. Operational States

### 6.1 Zero Torque State
Initial state where `create_zero_cmd` is sent. It waits for the `KeyMap.start` button signal [deploy/deploy_real/deploy_real.py:93-100]().

### 6.2 Default Position State
Transitions the robot from its current pose to the `default_angles` over a fixed `total_time` of 2 seconds using linear interpolation [deploy/deploy_real/deploy_real.py:101-130](). Once reached, it maintains the pose until `KeyMap.A` is pressed [deploy/deploy_real/deploy_real.py:132-151]().

### 6.3 Motion Control State
The main loop (`run()` function) executes at the frequency defined by `1/control_dt`.

1.  **Observation Processing**: Collects IMU data via `transform_imu_data` and joint states `q` and `dq` [deploy/deploy_real/deploy_real.py:156-180]().
2.  **Command Mapping**: Remote joystick inputs are scaled by `cmd_scale` and `max_cmd` [deploy/deploy_real/deploy_real.py:184-186]().
3.  **Inference**: The `policy` (TorchScript) processes the `obs` tensor [deploy/deploy_real/deploy_real.py:199-200]().
4.  **Actuation**: Policy outputs are scaled by `action_scale`, added to `default_angles`, and sent as motor position targets [deploy/deploy_real/deploy_real.py:202-212]().

Sources: [deploy/deploy_real/deploy_real.py:153-225]()

## 7. Remote Controller Interface

The `RemoteController` class processes `wireless_remote` data from the `LowState` message.

| Input | Action |
|-------|--------|
| `L2+R2` | Enter robot debugging mode (Hardware level) |
| `Start` | Exit Zero Torque -> Move to Default Pose |
| `A` | Start RL Policy Execution |
| `Select` | Emergency Stop (Enter Damping Mode) |
| `Left Stick` | X/Y Velocity Commands |
| `Right Stick` | Yaw Velocity Command |

Sources: [deploy/deploy_real/README.md:27-69](), [deploy/deploy_real/deploy_real.py:184-186]()

## 8. Technical Implementation Details

### 8.1 Policy Execution
The policy is loaded via `torch.jit.load(config.policy_path)` [deploy/deploy_real/deploy_real.py:29](). During the `run()` loop, the observation is converted to a tensor and passed through the model:
```python
obs_tensor = torch.from_numpy(self.obs).unsqueeze(0)
self.action = self.policy(obs_tensor).detach().numpy().squeeze()
```
Sources: [deploy/deploy_real/deploy_real.py:199-200]()

### 8.2 Low-Level Messaging
The script dynamically switches between `unitree_hg` and `unitree_go` IDL definitions based on the `msg_type` in the config [deploy/deploy_real/deploy_real.py:39-64]().
- **HG (Humanoid Generation)**: Used for G1 and H1_2 [deploy/deploy_real/deploy_real.py:40-42]().
- **Go**: Used for H1 [deploy/deploy_real/deploy_real.py:53-55]().

Sources: [deploy/deploy_real/deploy_real.py:39-64]()

## 9. Troubleshooting & Safety

- **Hoisting**: Always keep the robot hoisted during the initial `Zero Torque` and `Default Position` transitions to prevent falls [deploy/deploy_real/README.md:23-56]().
- **Damping Exit**: If the robot behaves erratically, press `Select` to trigger `create_damping_cmd`, which safely shuts down motor torques [deploy/deploy_real/README.md:67-69]().
- **CRC Check**: Every command sent to the robot must pass a CRC check via `CRC().Crc(cmd)` [deploy/deploy_real/deploy_real.py:85]().

Sources: [deploy/deploy_real/README.md:70-73](), [deploy/deploy_real/deploy_real.py:84-86]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



This document provides a comprehensive overview of the Unitree RL Gym system architecture. It explains the high-level organization, core components, and how they interact to form a complete reinforcement learning pipeline for training and deploying control policies on Unitree robots.

For specific details about the Task Registry, see [Task Registry](#3.1). For information about the LeggedRobot base class, see [Legged Robot Base Class](#3.2). For details about robot configurations, see [Robot Configurations](#3.3).

## Core System Components

The Unitree RL Gym system architecture consists of several interconnected components organized around a modular design. The architecture enables a complete workflow from policy training in simulation to deploying on physical robots.

### System Entity Relationship
The following diagram maps high-level system components to their respective code entities.

```mermaid
graph TD
    subgraph "Core Architecture"
        TR["task_registry (TaskRegistry)"]
        LG["legged_gym (Package)"]
        TRAIN["train.py (Script)"]
        PLAY["play.py (Script)"]
        DEPLOY_MJ["deploy_mujoco.py (Script)"]
        DEPLOY_REAL["deploy_real.py (Script)"]
        RSL["rsl_rl (Library)"]
        ISAAC["isaacgym (Library)"]
        
        LG --- TR
        TR --> TRAIN
        TR --> PLAY
        LG --> DEPLOY_MJ
        LG --> DEPLOY_REAL
        
        TRAIN --> RSL
        TRAIN --> ISAAC
        PLAY --> ISAAC
    end
    
    subgraph "Robot Environments"
        GO2["Go2 (Registered Task)"]
        G1["G1 (Registered Task)"]
        H1["H1 (Registered Task)"]
        H1_2["H1_2 (Registered Task)"]
        BASE["LeggedRobot (Base Class)"]
        
        BASE --> GO2
        BASE --> G1
        BASE --> H1
        BASE --> H1_2
        
        TR -.-> BASE
    end
    
    subgraph "Configuration System"
        BASE_CFG["LeggedRobotCfg (Base Class)"]
        PPO_CFG["LeggedRobotCfgPPO (Base Class)"]
        ROBOT_CFG["Robot-specific Configs (Inherited)"]
        
        BASE_CFG --> ROBOT_CFG
        PPO_CFG --> ROBOT_CFG
    end
```

Sources:
- [legged_gym/utils/task_registry.py:15-127]()
- [legged_gym/scripts/train.py:11-14]()
- [legged_gym/scripts/play.py:15-45]()
- [legged_gym/envs/base/legged_robot.py:21-47]()

## Training to Deployment Workflow

The system implements a complete workflow from training to deployment, consisting of four main stages:

```mermaid
flowchart LR
    subgraph "Training Stage"
        train["train.py
        Isaac Gym Simulation"]
        checkpoint["model_&lt;iteration&gt;.pt
        Checkpoint"]
    end
    
    subgraph "Evaluation Stage"
        play["play.py
        Visualization"]
        export["Exported Policies:
        policy_1.pt (MLP)
        policy_lstm_1.pt (RNN)"]
    end
    
    subgraph "Deployment Stage"
        sim2sim["deploy_mujoco.py
        MuJoCo Simulation"]
        sim2real["deploy_real.py
        Physical Robot"]
    end
    
    train --> checkpoint
    checkpoint --> play
    play --> export
    export --> sim2sim
    export --> sim2real
```

### 1. Training

The training process uses `train.py` to train policies in Isaac Gym's parallelized simulation environment [legged_gym/scripts/train.py:11-14](). The workflow leverages the `task_registry` to create environments and algorithm runners.

```python
# Training workflow in train.py
env, env_cfg = task_registry.make_env(name=args.task, args=args)
ppo_runner, train_cfg = task_registry.make_alg_runner(env=env, name=args.task, args=args)
ppo_runner.learn(num_learning_iterations=train_cfg.runner.max_iterations, init_at_random_ep_len=True)
```

Sources:
- [legged_gym/scripts/train.py:11-14]()
- [legged_gym/utils/task_registry.py:36-73]()

### 2. Evaluation

The `play.py` script is used to visualize and evaluate trained policies in the Isaac Gym simulator [legged_gym/scripts/play.py:15-45](). It also allows exporting policies as JIT modules for deployment.

```python
# Evaluation and Export workflow in play.py
env, _ = task_registry.make_env(name=args.task, args=args, env_cfg=env_cfg)
ppo_runner, train_cfg = task_registry.make_alg_runner(env=env, name=args.task, args=args, train_cfg=train_cfg)
policy = ppo_runner.get_inference_policy(device=env.device)
# Export policy as a jit module
export_policy_as_jit(ppo_runner.alg.actor_critic, path)
```

Sources:
- [legged_gym/scripts/play.py:33-40]()
- [README.md:81-84]()

### 3. Deployment

The final stage involves deploying trained policies either to:
- MuJoCo simulation (sim2sim) using `deploy/deploy_mujoco/deploy_mujoco.py` [README.md:98-99]()
- Physical robots (sim2real) using `deploy/deploy_real/deploy_real.py` [README.md:128-129]()

## Task Registry System

The `TaskRegistry` is a central component that manages environment registration, creation, and configuration. It acts as a factory for creating environments and algorithm runners [legged_gym/utils/task_registry.py:15-127]().

```mermaid
classDiagram
    class TaskRegistry {
        +task_classes: dict
        +env_cfgs: dict
        +train_cfgs: dict
        +register(name, task_class, env_cfg, train_cfg)
        +get_task_class(name)
        +get_cfgs(name)
        +make_env(name, args, env_cfg)
        +make_alg_runner(env, name, args, train_cfg, log_root)
    }
    
    class VecEnv {
        +step(actions)
        +get_observations()
        +reset()
    }
    
    class OnPolicyRunner {
        +learn(num_learning_iterations)
        +get_inference_policy(device)
        +load(path)
    }
    
    TaskRegistry --> VecEnv : creates via make_env()
    TaskRegistry --> OnPolicyRunner : creates via make_alg_runner()
```

The Task Registry maintains mappings between task names and:
1. Environment classes (`task_classes`) [legged_gym/utils/task_registry.py:17]()
2. Environment configurations (`env_cfgs`) [legged_gym/utils/task_registry.py:18]()
3. Training configurations (`train_cfgs`) [legged_gym/utils/task_registry.py:19]()

Sources:
- [legged_gym/utils/task_registry.py:15-127]()

## Configuration System

The configuration system uses an inheritance-based approach to manage robot properties and simulation parameters. `LeggedRobotCfg` and `LeggedRobotCfgPPO` serve as the base structures [legged_gym/utils/task_registry.py:13]() which are then specialized for each robot (e.g., Go2, G1, H1).

Sources:
- [legged_gym/utils/task_registry.py:13-14]()
- [legged_gym/envs/base/legged_robot_config.py:19]()

## Environment Class Hierarchy

The environment system uses an inheritance-based approach. All legged robot environments inherit from `LeggedRobot`, which in turn inherits from `BaseTask` [legged_gym/envs/base/legged_robot.py:21]().

```mermaid
classDiagram
    class BaseTask {
        +step(actions)
        +reset()
    }

    class LeggedRobot {
        +step(actions)
        +post_physics_step()
        +check_termination()
        +compute_reward()
        +reset_idx(env_ids)
    }
    
    class Go2Environment {
        +robot-specific configurations
    }
    
    class G1Environment {
        +robot-specific configurations
    }
    
    BaseTask <|-- LeggedRobot
    LeggedRobot <|-- Go2Environment
    LeggedRobot <|-- G1Environment
```

Sources:
- [legged_gym/envs/base/legged_robot.py:15-21]()
- [legged_gym/envs/base/legged_robot.py:49-80]()

## Data Flow During Training

```mermaid
sequenceDiagram
    participant train_py as train.py
    participant task_registry as task_registry
    participant Environment as LeggedRobot Instance
    participant PPO_Runner as OnPolicyRunner
    
    train_py->>task_registry: make_env(name=args.task)
    task_registry->>Environment: __init__(cfg, sim_params, ...)
    Environment-->>train_py: env instance
    
    train_py->>task_registry: make_alg_runner(env, name=args.task)
    task_registry->>PPO_Runner: __init__(env, train_cfg_dict, ...)
    PPO_Runner-->>train_py: ppo_runner instance
    
    train_py->>PPO_Runner: learn(num_learning_iterations)
    
    loop Training Loop (Inside RSL_RL)
        PPO_Runner->>Environment: step(actions)
        Environment->>Environment: _compute_torques()
        Environment->>Environment: gym.simulate()
        Environment->>Environment: post_physics_step()
        Environment-->>PPO_Runner: obs_buf, rew_buf, etc.
    end
```

Sources:
- [legged_gym/scripts/train.py:11-14]()
- [legged_gym/envs/base/legged_robot.py:49-80]()
- [legged_gym/utils/task_registry.py:75-126]()

## System Components Table

| Component | Description | Responsibility |
|-----------|-------------|----------------|
| `legged_gym` | Main library | Provides base classes and utilities for RL with legged robots |
| `task_registry` | Registration system | Manages environment registration and creation [legged_gym/utils/task_registry.py:15]() |
| `train.py` | Training script | Handles the training process using PPO algorithm [legged_gym/scripts/train.py:11]() |
| `play.py` | Evaluation script | Visualizes trained policies and exports them [legged_gym/scripts/play.py:15]() |
| `deploy_mujoco.py` | MuJoCo deployment | Deploys trained policies to MuJoCo simulator [README.md:98]() |
| `deploy_real.py` | Real robot deployment | Deploys trained policies to physical robots [README.md:128]() |
| `LeggedRobot` | Base environment class | Provides common functionality for robot environments [legged_gym/envs/base/legged_robot.py:21]() |
| `LeggedRobotCfg` | Base configuration | Defines basic robot and simulation parameters [legged_gym/envs/base/legged_robot_config.py:19]() |

Sources:
- [legged_gym/utils/task_registry.py:15-127]()
- [legged_gym/scripts/train.py:1-18]()
- [legged_gym/scripts/play.py:1-51]()
- [legged_gym/envs/base/legged_robot.py:21-47]()

---

# Page: Task Registry

# Task Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [legged_gym/LICENSE](legged_gym/LICENSE)
- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/base/base_config.py](legged_gym/envs/base/base_config.py)
- [legged_gym/envs/base/base_task.py](legged_gym/envs/base/base_task.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



The Task Registry is a centralized system that manages the creation and configuration of simulation environments and training algorithms within the Unitree RL Gym framework. It serves as a bridge between task definitions and their implementation, enabling a streamlined workflow for both training and deployment.

## Purpose and Architecture

The Task Registry provides a single point of access for environment creation and algorithm configuration, abstracting away the complexity of environment initialization and parameter management. It maintains a dictionary-based registry of available tasks, their environment configurations, and training parameters.

### Registry Data Flow

The following diagram illustrates how the `TaskRegistry` class mediates between configuration files and the execution scripts.

**Task Registry System Architecture**
```mermaid
graph TD
    subgraph "Task Registry System"
        TR["TaskRegistry"]
        TR --> |"stores"| TC["self.task_classes: dict"]
        TR --> |"stores"| EC["self.env_cfgs: dict"]
        TR --> |"stores"| PC["self.train_cfgs: dict"]
        
        TR --> |"provides"| R["register()"]
        TR --> |"provides"| ME["make_env()"]
        TR --> |"provides"| MA["make_alg_runner()"]
        TR --> |"provides"| GC["get_cfgs()"]
    end

    subgraph "External Components"
        TS["train.py"]
        PS["play.py"]
    end
    
    TS --> |"calls"| ME
    TS --> |"calls"| MA
    PS --> |"calls"| GC
    PS --> |"calls"| ME
    PS --> |"calls"| MA
```
Sources: [legged_gym/utils/task_registry.py:15-127](), [legged_gym/scripts/train.py:11-14](), [legged_gym/scripts/play.py:15-33]()

## Task Registry Class Implementation

The core of the system is the `TaskRegistry` class defined in `legged_gym/utils/task_registry.py`. It uses three primary dictionaries to map task names (strings) to code entities.

**TaskRegistry Code Entity Mapping**
```mermaid
classDiagram
    class TaskRegistry {
        +dict task_classes
        +dict env_cfgs
        +dict train_cfgs
        +register(name, task_class, env_cfg, train_cfg)
        +get_task_class(name)
        +get_cfgs(name)
        +make_env(name, args, env_cfg)
        +make_alg_runner(env, name, args, train_cfg, log_root)
    }
```
Sources: [legged_gym/utils/task_registry.py:15-20]()

### Key Methods

The `TaskRegistry` class provides several methods that manage environment creation and algorithm configuration:

1. **`register(name, task_class, env_cfg, train_cfg)`**:
   - Registers a new task with the specified name, environment class, environment configuration, and training configuration [legged_gym/utils/task_registry.py:21-24]().
   - This is typically called in `legged_gym/envs/__init__.py` [legged_gym/envs/__init__.py:14-17]().

2. **`get_cfgs(name)`**:
   - Retrieves the environment and training configurations for a registered task [legged_gym/utils/task_registry.py:29-34]().
   - It ensures the `env_cfg.seed` matches the `train_cfg.seed` for consistency [legged_gym/utils/task_registry.py:33]().

3. **`make_env(name, args, env_cfg)`**:
   - Creates an environment instance (e.g., `H1Robot`, `G1Robot`) based on a registered name [legged_gym/utils/task_registry.py:36-73]().
   - It handles parameter overrides from command-line arguments via `update_cfg_from_args` [legged_gym/utils/task_registry.py:63]().
   - It parses simulation parameters and initializes the physics engine (Isaac Gym) [legged_gym/utils/task_registry.py:66-72]().

4. **`make_alg_runner(env, name, args, train_cfg, log_root)`**:
   - Creates an `OnPolicyRunner` from the `rsl_rl` library [legged_gym/utils/task_registry.py:75-126]().
   - Handles the setup of logging directories based on `experiment_name` and `run_name` [legged_gym/utils/task_registry.py:109-115]().
   - Manages model checkpoint loading if `train_cfg.runner.resume` is set to `True` [legged_gym/utils/task_registry.py:120-125]().

Sources: [legged_gym/utils/task_registry.py:21-126]()

## Task Registry in Training Workflow

In `train.py`, the registry is used to instantiate the environment and the PPO runner sequentially.

**Training Initialization Sequence**
```mermaid
sequenceDiagram
    participant TS as "train.py"
    participant TR as "task_registry"
    participant E as "Robot Environment (e.g. H1Robot)"
    participant AR as "OnPolicyRunner"
    
    TS->>TR: make_env(name=args.task, args=args)
    TR->>TR: get_task_class(name)
    TR->>TR: get_cfgs(name)
    TR->>TR: update_cfg_from_args()
    TR->>E: Instantiate (cfg, sim_params, etc.)
    TR-->>TS: return env, env_cfg
    
    TS->>TR: make_alg_runner(env, name=args.task, args=args)
    TR->>TR: get_cfgs(name)
    TR->>AR: Instantiate OnPolicyRunner(env, train_cfg_dict, log_dir)
    TR->>AR: runner.load(resume_path) if resume
    TR-->>TS: return runner, train_cfg
    
    TS->>AR: learn(num_learning_iterations)
```
Sources: [legged_gym/scripts/train.py:11-14](), [legged_gym/utils/task_registry.py:36-126]()

## Task Registry in Evaluation

During evaluation (`play.py`), the registry allows for manual overrides of the configuration (e.g., reducing the number of environments for visualization) before the environment is created.

**Evaluation Setup with Config Overrides**
```mermaid
sequenceDiagram
    participant PS as "play.py"
    participant TR as "task_registry"
    
    PS->>TR: get_cfgs(name=args.task)
    TR-->>PS: return env_cfg, train_cfg
    
    PS->>PS: env_cfg.env.num_envs = 100
    PS->>PS: env_cfg.terrain.curriculum = False
    
    PS->>TR: make_env(name=args.task, args=args, env_cfg=env_cfg)
    TR-->>PS: return env, env_cfg
```
Sources: [legged_gym/scripts/play.py:16-29](), [legged_gym/utils/task_registry.py:36-73]()

## Using the Task Registry

The Task Registry is instantiated as a global singleton at the end of the `task_registry.py` file and is imported by `legged_gym/envs/__init__.py` to register all supported robots.

```python
# make global task registry
task_registry = TaskRegistry()
```
Sources: [legged_gym/utils/task_registry.py:129](), [legged_gym/envs/__init__.py:12]()

### Current Registered Tasks

The system automatically registers the following robots upon importing `legged_gym.envs`:

| Task Name | Environment Class | Config Class | PPO Config Class |
| :--- | :--- | :--- | :--- |
| `go2` | `LeggedRobot` | `GO2RoughCfg` | `GO2RoughCfgPPO` |
| `h1` | `H1Robot` | `H1RoughCfg` | `H1RoughCfgPPO` |
| `h1_2` | `H1_2Robot` | `H1_2RoughCfg` | `H1_2RoughCfgPPO` |
| `g1` | `G1Robot` | `G1RoughCfg` | `G1RoughCfgPPO` |

Sources: [legged_gym/envs/__init__.py:14-17]()

### Registering a New Task

To register a new task, call the `register` method in the environment initialization file. This requires a task name, the environment class (inheriting from `VecEnv`), and instances of the environment and training configurations.

```python
from legged_gym.utils.task_registry import task_registry
from .my_robot_env import MyRobot
from .my_robot_config import MyRobotCfg, MyRobotCfgPPO

task_registry.register("my_robot", MyRobot, MyRobotCfg(), MyRobotCfgPPO())
```
Sources: [legged_gym/envs/__init__.py:14-17](), [legged_gym/utils/task_registry.py:21-24]()

## Best Practices

1. **Naming Consistency**: Use the same name for the task registration that you intend to use in the `--task` command line argument for `train.py` or `play.py`.
2. **Configuration Decoupling**: Ensure that `env_cfg` contains simulation and robot parameters, while `train_cfg` (PPO) contains only reinforcement learning hyperparameters.
3. **Singleton Usage**: Always use the imported `task_registry` instance rather than creating a new `TaskRegistry()` object to ensure all registered tasks are available globally.

Sources: [legged_gym/scripts/train.py:12](), [legged_gym/utils/task_registry.py:129](), [legged_gym/envs/h1_2/h1_2_config.py:4-130]()

---

# Page: Legged Robot Base Class

# Legged Robot Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [legged_gym/LICENSE](legged_gym/LICENSE)
- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/envs/base/base_config.py](legged_gym/envs/base/base_config.py)
- [legged_gym/envs/base/base_task.py](legged_gym/envs/base/base_task.py)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/utils/isaacgym_utils.py](legged_gym/utils/isaacgym_utils.py)

</details>



The `LeggedRobot` class serves as the foundational building block for all robot environments in the Unitree RL Gym. It implements the core simulation loop, robot control mechanics, reward computation, and observation generation that are shared across all robot models (H1_2, H1, G1, and Go2).

## Class Overview

`LeggedRobot` inherits from `BaseTask` and provides a comprehensive implementation for training legged robots in reinforcement learning environments. It handles the physics simulation through Isaac Gym, manages multiple parallel environments, and interfaces with reinforcement learning algorithms.

```mermaid
classDiagram
    direction TB
    BaseTask <|-- LeggedRobot : inherits
    LeggedRobotCfg -- LeggedRobot : configures

    class BaseTask {
        <<file: legged_gym/envs/base/base_task.py>>
        +__init__()
        +step()
        +reset()
        +create_sim()
    }
    
    class LeggedRobot {
        <<file: legged_gym/envs/base/legged_robot.py>>
        +__init__(cfg, sim_params, physics_engine, sim_device, headless)
        +step(actions)
        +post_physics_step()
        +check_termination()
        +reset_idx(env_ids)
        +compute_reward()
        +compute_observations()
        -_reward_*() methods
    }
    
    class LeggedRobotCfg {
        <<file: legged_gym/envs/base/legged_robot_config.py>>
        +env
        +terrain
        +commands
        +init_state
        +control
        +asset
        +rewards
        +normalization
        +noise
    }
```

Sources: [legged_gym/envs/base/legged_robot.py:21-41](), [legged_gym/envs/base/base_task.py:9-11](), [legged_gym/envs/base/legged_robot_config.py:3-172]()

## Initialization and Setup

When instantiated, the `LeggedRobot` class:

1. Parses the configuration using `_parse_cfg` [legged_gym/envs/base/legged_robot.py:40]().
2. Calls `super().__init__` which triggers `create_sim` to set up the Isaac Gym environment [legged_gym/envs/base/base_task.py:55]().
3. Initializes necessary PyTorch buffers for observations, actions, and states via `_init_buffers` [legged_gym/envs/base/legged_robot.py:45]().
4. Sets up the reward function components by mapping scale names to functions in `_prepare_reward_function` [legged_gym/envs/base/legged_robot.py:46]().
5. Configures camera views for the Isaac Gym viewer if not in headless mode [legged_gym/envs/base/legged_robot.py:43-44]().

Sources: [legged_gym/envs/base/legged_robot.py:22-47](), [legged_gym/envs/base/base_task.py:11-71]()

## Simulation Loop

The `step` method defines the core simulation loop, applying decimation to bridge the gap between policy frequency and simulation frequency.

```mermaid
sequenceDiagram
    participant Policy
    participant LeggedRobot as "LeggedRobot.step()"
    participant IsaacGym as "Isaac Gym (gymapi)"
    
    Policy->>LeggedRobot: actions (Tensor)
    activate LeggedRobot
    LeggedRobot->>LeggedRobot: clip_actions [line 57]
    loop Decimation [line 60]
        LeggedRobot->>LeggedRobot: _compute_torques [line 61]
        LeggedRobot->>IsaacGym: set_dof_actuation_force_tensor [line 62]
        LeggedRobot->>IsaacGym: simulate [line 63]
        LeggedRobot->>IsaacGym: refresh_dof_state_tensor [line 72]
    end
    LeggedRobot->>LeggedRobot: post_physics_step() [line 73]
    LeggedRobot->>LeggedRobot: check_termination() [line 104]
    LeggedRobot->>LeggedRobot: compute_reward() [line 105]
    LeggedRobot->>LeggedRobot: reset_idx() [line 107]
    LeggedRobot->>LeggedRobot: compute_observations() [line 112]
    LeggedRobot-->>Policy: obs_buf, privileged_obs_buf, rew_buf, reset_buf, extras
    deactivate LeggedRobot
```

Sources: [legged_gym/envs/base/legged_robot.py:49-80](), [legged_gym/envs/base/legged_robot.py:82-116]()

## Observation Space

The `compute_observations` method fills the `obs_buf` with normalized data. The default observation vector typically includes:

| Component | Code Reference | Size | Normalization |
|-----------|----------------|------|--------------|
| Base linear velocity | `self.base_lin_vel` | 3 | `obs_scales.lin_vel` |
| Base angular velocity | `self.base_ang_vel` | 3 | `obs_scales.ang_vel` |
| Projected gravity | `self.projected_gravity` | 3 | None |
| Commands | `self.commands[:, :3]` | 3 | Command scales |
| Joint positions | `(self.dof_pos - self.default_dof_pos)` | num_dof | `obs_scales.dof_pos` |
| Joint velocities | `self.dof_vel` | num_dof | `obs_scales.dof_vel` |
| Previous actions | `self.actions` | num_dof | None |

Sources: [legged_gym/envs/base/legged_robot.py:112-116](), [legged_gym/envs/base/legged_robot_config.py:127-136]()

## Control System

The `LeggedRobot` class supports multiple control modes via `_compute_torques` [legged_gym/envs/base/legged_robot.py:61](). The logic depends on `cfg.control.control_type`:

1. **Position Control ('P')**: Torques are computed as `p_gains * (target_pos - dof_pos) - d_gains * dof_vel`.
2. **Velocity Control ('V')**: Torques are computed based on velocity error.
3. **Torque Control ('T')**: Actions are applied directly as torques.

The target joint positions are derived using `action_scale * actions + default_dof_pos`.

Sources: [legged_gym/envs/base/legged_robot.py:56-62](), [legged_gym/envs/base/legged_robot_config.py:60-68]()

## Reward System

The reward system is modular. During initialization, `_prepare_reward_function` [legged_gym/envs/base/legged_robot.py:46]() identifies all methods starting with `_reward_` that have a non-zero scale in `cfg.rewards.scales`.

In `compute_reward` [legged_gym/envs/base/legged_robot.py:105](), the environment iterates through these functions, sums their weighted outputs into `rew_buf`, and maintains `episode_sums` for logging.

Common reward components defined in `LeggedRobotCfg`:
- `tracking_lin_vel`: Penalizes deviation from target XY linear velocity.
- `tracking_ang_vel`: Penalizes deviation from target yaw velocity.
- `feet_air_time`: Rewards keeping feet in the air to encourage stepping.
- `collision`: Penalizes contact on forbidden bodies (e.g., base, thighs).

Sources: [legged_gym/envs/base/legged_robot.py:163-180](), [legged_gym/envs/base/legged_robot_config.py:101-125]()

## Environment Reset Logic

The `reset_idx` method [legged_gym/envs/base/legged_robot.py:126]() is called for environments that meet termination criteria (e.g., falling, illegal contact, or timeout).

```mermaid
flowchart TD
    Start["reset_idx(env_ids)"] --> Dofs["_reset_dofs(env_ids)"]
    Dofs --> Root["_reset_root_states(env_ids)"]
    Root --> Commands["_resample_commands(env_ids)"]
    Commands --> Buffers["Reset Buffers<br>(actions, last_dof_vel, feet_air_time)"]
    Buffers --> Stats["Log Episode Stats to extras['episode']"]
    Stats --> End["Return"]
```

Sources: [legged_gym/envs/base/legged_robot.py:126-161](), [legged_gym/envs/base/legged_robot.py:118-125]()

## Domain Randomization

`LeggedRobot` implements several features to improve Sim2Real transfer:
- **Push Robots**: Periodically applies external forces to the robot base in `_push_robots` [legged_gym/envs/base/legged_robot.py:110]().
- **Friction Randomization**: Randomized friction properties for ground shapes [legged_gym/envs/base/legged_robot_config.py:93-94]().
- **Mass Randomization**: Adds random payloads to the robot base [legged_gym/envs/base/legged_robot_config.py:95-96]().
- **Observation Noise**: Adds Gaussian noise to the `obs_buf` based on `cfg.noise.noise_scales` [legged_gym/envs/base/legged_robot_config.py:137-147]().

Sources: [legged_gym/envs/base/legged_robot.py:109-111](), [legged_gym/envs/base/legged_robot_config.py:92-100]()

---

# Page: Robot Configurations

# Robot Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)
- [legged_gym/envs/h1/h1_config.py](legged_gym/envs/h1/h1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [legged_gym/utils/isaacgym_utils.py](legged_gym/utils/isaacgym_utils.py)
- [resources/robots/h1/urdf/h1.urdf](resources/robots/h1/urdf/h1.urdf)

</details>



This document describes the configuration system used in the Unitree RL Gym to define robot properties, simulation parameters, and training settings. The configuration system follows a hierarchical structure with base classes that provide common functionality and robot-specific classes that override or extend these defaults.

## Configuration Hierarchy

The configuration system uses a nested class approach to organize related settings. All robot configurations inherit from a base class that defines common parameters, with robot-specific configurations overriding these as needed.

```mermaid
classDiagram
    class "LeggedRobotCfg" {
        +init_state
        +env
        +control
        +domain_rand
        +asset
        +rewards
        +sim
    }
    
    class "LeggedRobotCfgPPO" {
        +policy
        +algorithm
        +runner
    }
    
    "LeggedRobotCfg" <|-- "GO2RoughCfg"
    "LeggedRobotCfg" <|-- "H1RoughCfg"
    "LeggedRobotCfg" <|-- "H1_2RoughCfg"
    "LeggedRobotCfg" <|-- "G1RoughCfg"
    
    "LeggedRobotCfgPPO" <|-- "GO2RoughCfgPPO"
    "LeggedRobotCfgPPO" <|-- "H1RoughCfgPPO"
    "LeggedRobotCfgPPO" <|-- "H1_2RoughCfgPPO"
    "LeggedRobotCfgPPO" <|-- "G1RoughCfgPPO"
```

Sources: [legged_gym/envs/__init__.py:3-10](), [legged_gym/envs/h1_2/h1_2_config.py:4-114](), [legged_gym/envs/h1/h1_config.py:3-102](), [legged_gym/envs/g1/g1_config.py:3-91](), [legged_gym/envs/base/legged_robot_config.py:3-173]()

## Base Configuration Classes

The system uses two primary base configurations defined in `legged_gym/envs/base/legged_robot_config.py`:

1. `LeggedRobotCfg`: Contains robot and environment parameters like physics, sensor noise, and reward scales [legged_gym/envs/base/legged_robot_config.py:3-171]().
2. `LeggedRobotCfgPPO`: Contains policy architecture and training algorithm parameters [legged_gym/envs/base/legged_robot_config.py:173-181]().

Each robot model has its own specific configuration that inherits from these base classes, allowing for customization while maintaining a consistent structure.

### Registration with Task Registry

The configuration objects are registered with the `task_registry` in `legged_gym/envs/__init__.py` to create environments for specific robots:

```mermaid
flowchart TD
    A["task_registry.register(...)"] --> B["task_name: str"]
    A --> C["robot_class: LeggedRobot"]
    A --> D["env_cfg: LeggedRobotCfg"]
    A --> E["train_cfg: LeggedRobotCfgPPO"]
    
    B --> F["'go2', 'h1', 'h1_2', 'g1'"]
    C --> G["LeggedRobot, H1Robot, H1_2Robot, G1Robot"]
    D --> H["GO2RoughCfg, H1RoughCfg, H1_2RoughCfg, G1RoughCfg"]
    E --> I["GO2RoughCfgPPO, H1RoughCfgPPO, H1_2RoughCfgPPO, G1RoughCfgPPO"]
```

Sources: [legged_gym/envs/__init__.py:12-17]()

## Configuration Components

The robot configuration is divided into several components, each handling a specific aspect of the robot and simulation:

### 1. Initial State Configuration

The `init_state` component defines the robot's initial position, orientation, and joint angles.

```python
class init_state:
    pos = [0.0, 0.0, 1.05]  # x,y,z [m]
    default_joint_angles = {  # = target angles [rad] when action = 0.0
        'left_hip_yaw_joint': 0,
        'left_hip_roll_joint': 0,
        'left_hip_pitch_joint': -0.16,
        # Other joints...
    }
```

This defines:
- Initial position in 3D space (e.g., `pos = [0.0, 0.0, 1.0]` for H1 [legged_gym/envs/h1/h1_config.py:5]()).
- Default joint angles that serve as the zero point for policy actions.

Sources: [legged_gym/envs/h1_2/h1_2_config.py:6-34](), [legged_gym/envs/h1/h1_config.py:4-26](), [legged_gym/envs/g1/g1_config.py:4-20](), [legged_gym/envs/base/legged_robot_config.py:51-58]()

### 2. Environment Configuration

The `env` component specifies observation and action dimensions:

| Robot | Observations | Privileged Obs | Actions | Source |
|-------|--------------|----------------|---------|--------|
| H1_2  | 47           | 50             | 12      | [legged_gym/envs/h1_2/h1_2_config.py:38-40]() |
| H1    | 41           | 44             | 10      | [legged_gym/envs/h1/h1_config.py:30-32]() |
| G1    | 47           | 50             | 12      | [legged_gym/envs/g1/g1_config.py:23-25]() |
| Base  | 48           | None           | 12      | [legged_gym/envs/base/legged_robot_config.py:6-8]() |

Sources: [legged_gym/envs/h1_2/h1_2_config.py:36-40](), [legged_gym/envs/h1/h1_config.py:28-32](), [legged_gym/envs/g1/g1_config.py:22-25]()

### 3. Control Configuration

The `control` component defines how joint actuators are controlled using PD gains:

```mermaid
flowchart TD
    A["control"] --> B["control_type: 'P'"]
    A --> C["stiffness: Dict[str, float]"]
    A --> D["damping: Dict[str, float]"]
    A --> E["action_scale: float"]
    A --> F["decimation: int"]
    
    C --> G["Joint-specific PD gains (e.g. 'knee': 300.0)"]
    D --> H["Joint-specific damping (e.g. 'knee': 4.0)"]
    E --> I["Scale factor for actions (default 0.25-0.5)"]
    F --> J["Control updates per policy step"]
```

Sources: [legged_gym/envs/h1_2/h1_2_config.py:43-66](), [legged_gym/envs/h1/h1_config.py:44-69](), [legged_gym/envs/g1/g1_config.py:38-57](), [legged_gym/envs/base/legged_robot_config.py:60-68]()

### 4. Domain Randomization Configuration

The `domain_rand` component controls simulation randomization for better sim-to-real transfer:

- `randomize_friction`: Toggles ground friction randomization [legged_gym/envs/base/legged_robot_config.py:93]().
- `randomize_base_mass`: Toggles robot mass randomization [legged_gym/envs/base/legged_robot_config.py:95]().
- `push_robots`: Toggles periodic external forces applied to the base [legged_gym/envs/base/legged_robot_config.py:97]().

Sources: [legged_gym/envs/h1_2/h1_2_config.py:71-78](), [legged_gym/envs/h1/h1_config.py:35-42](), [legged_gym/envs/g1/g1_config.py:28-35](), [legged_gym/envs/base/legged_robot_config.py:92-99]()

### 5. Asset Configuration

The `asset` component defines the robot's URDF file and related physical properties:

- `file`: Path to the URDF model (e.g., `{LEGGED_GYM_ROOT_DIR}/resources/robots/h1/urdf/h1.urdf` [legged_gym/envs/h1/h1_config.py:72]()).
- `foot_name`: Link name used for contact force indexing (e.g., "ankle_roll" [legged_gym/envs/h1_2/h1_2_config.py:83]()).
- `terminate_after_contacts_on`: Links that trigger episode failure if they touch the ground (e.g., "pelvis" [legged_gym/envs/h1/h1_config.py:76]()).
- `self_collisions`: Bitwise filter for enabling/disabling self-collisions [legged_gym/envs/base/legged_robot_config.py:80]().

Sources: [legged_gym/envs/h1_2/h1_2_config.py:80-88](), [legged_gym/envs/h1/h1_config.py:71-78](), [legged_gym/envs/g1/g1_config.py:59-66](), [legged_gym/envs/base/legged_robot_config.py:70-90]()

### 6. Reward Configuration

The `rewards` component defines the reward function terms and their weight `scales`:

- `tracking_lin_vel`: Reward for following XY velocity commands [legged_gym/envs/base/legged_robot_config.py:104]().
- `base_height`: Penalty for deviating from `base_height_target` [legged_gym/envs/h1_2/h1_2_config.py:100]().
- `action_rate`: Penalty for high-frequency action changes to encourage smoothness [legged_gym/envs/base/legged_robot_config.py:116]().

Sources: [legged_gym/envs/h1_2/h1_2_config.py:90-111](), [legged_gym/envs/h1/h1_config.py:80-100](), [legged_gym/envs/g1/g1_config.py:68-89](), [legged_gym/envs/base/legged_robot_config.py:101-125]()

## Robot-Specific Configurations

### H1_2 Robot
The H1_2 is a humanoid utilizing a simplified URDF where hand, wrist, and elbow roll joints are fixed [legged_gym/envs/h1_2/README.md:7-9]().
- **DOF**: 12 degrees of freedom [legged_gym/envs/h1_2/h1_2_config.py:81]().
- **Collisions**: Limited to foot roll links, knee links, and the base [legged_gym/envs/h1_2/README.md:11-13]().
- **Simulation DT**: 0.0025s [legged_gym/envs/h1_2/h1_2_config.py:69]().

### H1 Robot
- **DOF**: 10 degrees of freedom [legged_gym/envs/h1/h1_config.py:32]().
- **Stiffness**: 150-300 N*m/rad depending on the joint [legged_gym/envs/h1/h1_config.py:48-55]().
- **Target Height**: 1.05m [legged_gym/envs/h1/h1_config.py:82]().

### G1 Robot
- **DOF**: 12 degrees of freedom [legged_gym/envs/g1/g1_config.py:25]().
- **Target Height**: 0.78m [legged_gym/envs/g1/g1_config.py:70]().
- **Initial Pos**: 0.8m height [legged_gym/envs/g1/g1_config.py:5]().

## PPO Training Configurations

Each robot defines a `LeggedRobotCfgPPO` subclass to configure the RL algorithm:

```mermaid
classDiagram
    class "LeggedRobotCfgPPO" {
        +policy
        +algorithm
        +runner
    }
    
    class "policy" {
        +init_noise_std
        +actor_hidden_dims: list
        +critic_hidden_dims: list
        +activation: str
        +rnn_type: str
    }
    
    class "algorithm" {
        +entropy_coef: float
        +learning_rate: float
        +num_learning_epochs: int
    }
    
    class "runner" {
        +policy_class_name: str
        +max_iterations: int
        +experiment_name: str
    }
    
    "LeggedRobotCfgPPO" *-- "policy"
    "LeggedRobotCfgPPO" *-- "algorithm"
    "LeggedRobotCfgPPO" *-- "runner"
```

Key training parameters:
- **Policy Class**: Most robots use `ActorCriticRecurrent` [legged_gym/envs/h1_2/h1_2_config.py:127]().
- **Network**: Typically `[32, 32]` or similar hidden dimensions with `elu` activation [legged_gym/envs/h1_2/h1_2_config.py:117-119]().
- **RNN**: LSTM with 64 hidden units and 1 layer [legged_gym/envs/h1_2/h1_2_config.py:121-123]().

Sources: [legged_gym/envs/h1_2/h1_2_config.py:114-130](), [legged_gym/envs/h1/h1_config.py:102-118](), [legged_gym/envs/g1/g1_config.py:91-108](), [legged_gym/envs/base/legged_robot_config.py:173-181]()

---

# Page: Supported Robots

# Supported Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)
- [legged_gym/envs/h1/h1_config.py](legged_gym/envs/h1/h1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [resources/robots/h1/urdf/h1.urdf](resources/robots/h1/urdf/h1.urdf)

</details>



This page provides a technical overview of the robot models supported by the Unitree RL Gym framework. The framework currently supports four Unitree robot models: Go2, G1, H1, and H1_2 [README.md:9-10]().

## Robot Models Overview

The Unitree RL Gym supports various legged robots manufactured by Unitree Robotics. Each robot has different physical characteristics, degrees of freedom (DOF), and joint configurations, which are represented in the simulation environments and deployment interfaces.

```mermaid
graph TD
    subgraph "Robot Model Entities"
        direction TB
        B["LeggedRobot (Base Class)"]
        GO2["Go2 (Task Name)"]
        G1["G1Robot (Class)"]
        H1["H1Robot (Class)"]
        H1_2["H1_2Robot (Class)"]
    end
    
    B --> GO2
    B --> G1
    B --> H1
    B --> H1_2
    
    subgraph "Configuration Mapping"
        direction TB
        BC["LeggedRobotCfg"]
        GO2C["GO2RoughCfg"]
        G1C["G1RoughCfg"]
        H1C["H1RoughCfg"]
        H1_2C["H1_2RoughCfg"]
    end
    
    BC --> GO2C
    BC --> G1C
    BC --> H1C
    BC --> H1_2C
    
    GO2 -.-> GO2C
    G1 -.-> G1C
    H1 -.-> H1C
    H1_2 -.-> H1_2C
```

Sources: [legged_gym/envs/__init__.py:3-10](), [README.md:9-10]()

The following table summarizes the key characteristics of each supported robot as defined in their respective configuration files:

| Robot | Type | Active DOF | Observation Dim | Action Dim | Config Class |
|-------|------|------------|-----------------|------------|--------------|
| Go2   | Quadruped | 12 | (Inherited) | 12 | `GO2RoughCfg` |
| G1    | Humanoid | 12 (Legs) | 47 | 12 | `G1RoughCfg` |
| H1    | Humanoid | 10 (Legs) | 41 | 10 | `H1RoughCfg` |
| H1_2  | Humanoid | 12 (Legs) | 47 | 12 | `H1_2RoughCfg` |

Sources: [legged_gym/envs/go2/go2_config.py:3](), [legged_gym/envs/g1/g1_config.py:23-25](), [legged_gym/envs/h1/h1_config.py:30-32](), [legged_gym/envs/h1_2/h1_2_config.py:38-40]()

## Robot Registration System

The robot models are registered in the `task_registry` system [legged_gym/envs/__init__.py:12](), which allows for consistent access to robot-specific configurations and environments using a string identifier passed via the `--task` argument [README.md:44]().

```mermaid
flowchart LR
    subgraph "task_registry.register() [legged_gym/envs/__init__.py]"
        TR["Task Registry"]
        TR --> |"go2"| GO2_REG["LeggedRobot + GO2RoughCfg"]
        TR --> |"h1"| H1_REG["H1Robot + H1RoughCfg"]
        TR --> |"h1_2"| H12_REG["H1_2Robot + H1_2RoughCfg"]
        TR --> |"g1"| G1_REG["G1Robot + G1RoughCfg"]
    end
    
    subgraph "CLI Entry Points"
        TRAIN["train.py --task"]
        PLAY["play.py --task"]
        TRAIN --> TR
        PLAY --> TR
    end
```

Sources: [legged_gym/envs/__init__.py:14-17](), [README.md:44-48]()

## Supported Robot Details

### Go2 Robot
Go2 is a quadruped robot. In this framework, it uses the standard `LeggedRobot` base class for its environment implementation [legged_gym/envs/__init__.py:14](). Its configuration defines a 12-DOF system with 3 joints per leg (hip, thigh, calf) [legged_gym/envs/go2/go2_config.py:7-20]().

### G1 Robot
G1 is a humanoid robot. The environment uses the `G1Robot` class [legged_gym/envs/g1/g1_env.py](). The configuration defines 12 active degrees of freedom for locomotion, focusing on the legs (hip yaw/roll/pitch, knee, and ankle pitch/roll) [legged_gym/envs/g1/g1_config.py:7-18]().
For details, see [G1 Robot](#4.3).

### H1 Robot
H1 is a full-sized humanoid. It uses the `H1Robot` class [legged_gym/envs/h1/h1_env.py]() and its URDF is located at `resources/robots/h1/urdf/h1.urdf` [legged_gym/envs/h1/h1_config.py:72](). The locomotion task is configured for 10 degrees of freedom [legged_gym/envs/h1/h1_config.py:32]().
For details, see [H1 Robot](#4.2).

### H1_2 Robot
H1_2 is an updated version of the H1 humanoid. The framework uses a simplified URDF for this model to improve simulation stability, fixing joints in the hands, wrists, and elbows [legged_gym/envs/h1_2/README.md:3-9](). It utilizes 12 active degrees of freedom for locomotion [legged_gym/envs/h1_2/h1_2_config.py:40]().
For details, see [H1_2 Robot](#4.1).

## Robot Implementation Structure

Each robot is defined by three primary components:
1.  **URDF Asset**: Physical description (e.g., `h1_2_12dof.urdf`) [legged_gym/envs/h1_2/h1_2_config.py:81]().
2.  **Environment Class**: Logic for observations and rewards (e.g., `H1_2Robot`) [legged_gym/envs/h1_2/h1_2_env.py]().
3.  **Configuration**: Parameters for simulation, control, and PPO (e.g., `H1_2RoughCfg`) [legged_gym/envs/h1_2/h1_2_config.py:4]().

```mermaid
flowchart TD
    subgraph "Robot Implementation Logic"
        direction TB
        URDF["URDF (resources/robots/)"]
        CFG["Config (legged_gym/envs/robot_config.py)"]
        ENV["Env Class (legged_gym/envs/robot_env.py)"]
    end
    
    URDF --> |"asset.file path"| CFG
    CFG --> |"passed to"| REG["task_registry.register"]
    ENV --> |"passed to"| REG
    
    subgraph "Deployment Assets"
        YAML["deploy/deploy_mujoco/configs/*.yaml"]
        PT["deploy/pre_train/*/motion.pt"]
    end
    
    REG --> |"Generates Policy"| PT
    PT --> |"Referenced in"| YAML
```

Sources: [legged_gym/envs/h1_2/h1_2_config.py:80-82](), [legged_gym/envs/__init__.py:14-17](), [README.md:112]()

## Deployment Paths

Policies trained for these robots can be deployed across the full pipeline:
*   **Sim2Sim**: Using MuJoCo via `deploy/deploy_mujoco/deploy_mujoco.py` and robot-specific YAML configs [README.md:98-107]().
*   **Sim2Real**: Using `deploy/deploy_real/deploy_real.py` for physical hardware [README.md:128-134]().

Sources: [README.md:28-35]()

---

# Page: H1_2 Robot

# H1_2 Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [resources/robots/h1_2/README.md](resources/robots/h1_2/README.md)
- [resources/robots/h1_2/h1_2.urdf](resources/robots/h1_2/h1_2.urdf)
- [resources/robots/h1_2/h1_2.xml](resources/robots/h1_2/h1_2.xml)
- [resources/robots/h1_2/h1_2_simplified.urdf](resources/robots/h1_2/h1_2_simplified.urdf)

</details>



This page documents the H1_2 robot model implementation within the Unitree RL Gym framework. The H1_2 is a humanoid robot developed by Unitree Robotics, featuring 12 controllable degrees of freedom in its implementation within this codebase. This documentation focuses on the robot's physical properties, simplified model structure, configuration parameters, and integration within the reinforcement learning environment.

## Overview

The H1_2 robot is implemented as a simplified model for reinforcement learning tasks. The simplification involves fixing certain joints (like those in hands, wrists, and elbow roll joints) and selectively modeling collisions to improve simulation stability and computational efficiency.

Sources:
- [legged_gym/envs/h1_2/README.md:1-26]()
- [legged_gym/envs/h1_2/h1_2_config.py:1-34]()

## Physical Properties and Structure

The H1_2 robot is a bipedal humanoid with arms, legs, and a torso. Its physical structure is defined primarily in the URDF model, which specifies the following components:

- **Pelvis**: Acts as the base link of the robot [resources/robots/h1_2/h1_2_simplified.urdf:14-29]()
- **Legs**: Each leg has 6 joints (hip yaw, hip roll, hip pitch, knee, ankle pitch, ankle roll) [resources/robots/h1_2/h1_2_simplified.urdf:31-200]()
- **Torso**: Connected to the pelvis with a revolute joint [resources/robots/h1_2/h1_2_simplified.urdf:265-280]()
- **Arms**: Each arm includes shoulder (pitch, roll, yaw), elbow pitch joints [resources/robots/h1_2/h1_2_simplified.urdf:314-400]()
- **Hands**: Simplified with fixed joints [legged_gym/envs/h1_2/README.md:7-9]()

The height of the robot is approximately 1.05m in its default standing posture [legged_gym/envs/h1_2/h1_2_config.py:7-7]().

### Robot Joint Structure

```mermaid
graph TD
    subgraph "Robot Base"
        pelvis["pelvis"]
    end

    subgraph "Torso"
        torso_joint["torso_joint"]
        torso_link["torso_link"]
    end

    subgraph "Left Leg"
        left_hip_yaw["left_hip_yaw_joint"]
        left_hip_pitch["left_hip_pitch_joint"]
        left_hip_roll["left_hip_roll_joint"]
        left_knee["left_knee_joint"]
        left_ankle_pitch["left_ankle_pitch_joint"]
        left_ankle_roll["left_ankle_roll_joint"]
    end

    subgraph "Right Leg"
        right_hip_yaw["right_hip_yaw_joint"]
        right_hip_pitch["right_hip_pitch_joint"]
        right_hip_roll["right_hip_roll_joint"]
        right_knee["right_knee_joint"]
        right_ankle_pitch["right_ankle_pitch_joint"]
        right_ankle_roll["right_ankle_roll_joint"]
    end

    subgraph "Arms (Simplified)"
        left_shoulder_pitch["left_shoulder_pitch_joint"]
        left_shoulder_roll["left_shoulder_roll_joint"]
        left_shoulder_yaw["left_shoulder_yaw_joint"]
        left_elbow_pitch["left_elbow_pitch_joint"]
        
        right_shoulder_pitch["right_shoulder_pitch_joint"]
        right_shoulder_roll["right_shoulder_roll_joint"]
        right_shoulder_yaw["right_shoulder_yaw_joint"]
        right_elbow_pitch["right_elbow_pitch_joint"]
    end

    pelvis --> left_hip_yaw
    pelvis --> right_hip_yaw
    pelvis --> torso_joint
    
    torso_joint --> torso_link
    torso_link --> left_shoulder_pitch
    torso_link --> right_shoulder_pitch
    
    left_hip_yaw --> left_hip_pitch
    left_hip_pitch --> left_hip_roll
    left_hip_roll --> left_knee
    left_knee --> left_ankle_pitch
    left_ankle_pitch --> left_ankle_roll
    
    right_hip_yaw --> right_hip_pitch
    right_hip_pitch --> right_hip_roll
    right_hip_roll --> right_knee
    right_knee --> right_ankle_pitch
    right_ankle_pitch --> right_ankle_roll
    
    left_shoulder_pitch --> left_shoulder_roll
    left_shoulder_roll --> left_shoulder_yaw
    left_shoulder_yaw --> left_elbow_pitch
    
    right_shoulder_pitch --> right_shoulder_roll
    right_shoulder_roll --> right_shoulder_yaw
    right_shoulder_yaw --> right_elbow_pitch
```

Sources:
- [resources/robots/h1_2/h1_2_simplified.urdf:14-400]()
- [legged_gym/envs/h1_2/h1_2_config.py:6-34]()

## Joint Specifications

The following table lists the primary joints of the H1_2 robot with their movement ranges and effort limits:

| Joint Name | Type | Axis | Range (rad) | Effort Limit (Nm) |
|------------|------|------|------------|------------------|
| left_hip_yaw_joint | revolute | z | -0.43 to 0.43 | 200 |
| left_hip_pitch_joint | revolute | y | -3.14 to 2.5 | 200 |
| left_hip_roll_joint | revolute | x | -0.43 to 3.14 | 200 |
| left_knee_joint | revolute | y | -0.26 to 2.05 | 300 |
| left_ankle_pitch_joint | revolute | y | -0.897334 to 0.523598 | 60 |
| left_ankle_roll_joint | revolute | x | -0.261799 to 0.261799 | 40 |
| right_hip_yaw_joint | revolute | z | -0.43 to 0.43 | 200 |
| right_hip_pitch_joint | revolute | y | -3.14 to 2.5 | 200 |
| right_hip_roll_joint | revolute | x | -3.14 to 0.43 | 200 |
| right_knee_joint | revolute | y | -0.26 to 2.05 | 300 |
| right_ankle_pitch_joint | revolute | y | -0.897334 to 0.523598 | 60 |
| right_ankle_roll_joint | revolute | x | -0.261799 to 0.261799 | 40 |
| torso_joint | revolute | z | -2.35 to 2.35 | 200 |

Sources:
- [resources/robots/h1_2/h1_2_simplified.urdf:48-399]()

## Simplified URDF Model

The H1_2 robot model uses a simplified URDF version to optimize simulation performance:

### Fixed Joints
All joints in the hands, wrists, and elbow roll joints are fixed in the simplified model [legged_gym/envs/h1_2/README.md:7-9](). These joints have minimal impact on whole-body dynamics and are typically controlled by separate controllers in real-world applications.

### Collision Modeling
The simplified model selectively defines collision geometries, focusing on:
- Foot roll links [legged_gym/envs/h1_2/README.md:13-13]()
- Knee links [resources/robots/h1_2/h1_2_simplified.urdf:116-121]()
- Base (pelvis) [legged_gym/envs/h1_2/README.md:13-13]()

This selective collision modeling reduces computational overhead while maintaining important collision-related behaviors. Early termination of episodes is primarily determined by the angular position of the base [legged_gym/envs/h1_2/README.md:13-13]().

### Dynamics Considerations
The model notes that "free 'light' end effectors can lead to unstable simulation," cautioning users to be careful with control parameters for joints that may affect such end effectors [legged_gym/envs/h1_2/README.md:17-17]().

Sources:
- [legged_gym/envs/h1_2/README.md:3-17]()
- [resources/robots/h1_2/h1_2_simplified.urdf:116-146]()
- [resources/robots/h1_2/h1_2_simplified.urdf:286-292]()

## Configuration in Unitree RL Gym

```mermaid
classDiagram
    class LeggedRobotCfg {
        +init_state
        +env
        +control
        +domain_rand
        +asset
        +rewards
    }
    
    class H1_2RoughCfg {
        +init_state
        +env
        +control
        +domain_rand
        +asset
        +rewards
    }
    
    class LeggedRobotCfgPPO {
        +policy
        +algorithm
        +runner
    }
    
    class H1_2RoughCfgPPO {
        +policy
        +algorithm
        +runner
    }
    
    LeggedRobotCfg <|-- H1_2RoughCfg
    LeggedRobotCfgPPO <|-- H1_2RoughCfgPPO
```

The H1_2 robot is configured through two main classes defined in `legged_gym/envs/h1_2/h1_2_config.py`:

1. `H1_2RoughCfg` - extends the base `LeggedRobotCfg` class [legged_gym/envs/h1_2/h1_2_config.py:4-4]()
2. `H1_2RoughCfgPPO` - extends the base `LeggedRobotCfgPPO` class for PPO algorithm configuration [legged_gym/envs/h1_2/h1_2_config.py:114-114]()

These classes define the robot's initial state, environment parameters, control settings, domain randomization, asset paths, and reward structure.

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:1-130]()
- [legged_gym/envs/__init__.py:1-18]()

### Initial State Configuration

The robot's default initial state defines its starting position and default joint angles:

```
Initial position: [0.0, 0.0, 1.05] (x, y, z in meters)
```

Default joint angles (radians) specified in `H1_2RoughCfg.init_state.default_joint_angles` [legged_gym/envs/h1_2/h1_2_config.py:8-34]():
- Hip yaw joints: 0.0
- Hip roll joints: 0.0
- Hip pitch joints: -0.16
- Knee joints: 0.36
- Ankle pitch joints: -0.2
- Ankle roll joints: 0.0
- Torso joint: 0.0
- Shoulder pitch joints: 0.4
- Shoulder roll joints: 0.0
- Shoulder yaw joints: 0.0
- Elbow pitch joints: 0.3

These angles position the robot in a stable standing posture.

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:6-34]()

### Control Parameters

The H1_2 robot uses proportional control with the following stiffness and damping parameters in `H1_2RoughCfg.control` [legged_gym/envs/h1_2/h1_2_config.py:43-62]():

| Joint Type | Stiffness (N*m/rad) | Damping (N*m*s/rad) |
|------------|---------------------|---------------------|
| Hip yaw    | 200.0               | 2.5                 |
| Hip roll   | 200.0               | 2.5                 |
| Hip pitch  | 200.0               | 2.5                 |
| Knee       | 300.0               | 4.0                 |
| Ankle pitch| 40.0                | 2.0                 |
| Ankle roll | 40.0                | 2.0                 |

Additional control parameters:
- Control type: 'P' (Proportional) [legged_gym/envs/h1_2/h1_2_config.py:45-45]()
- Action scale: 0.25 (target angle = actionScale * action + defaultAngle) [legged_gym/envs/h1_2/h1_2_config.py:64-64]()
- Decimation: 8 (control action updates per policy timestep) [legged_gym/envs/h1_2/h1_2_config.py:66-66]()

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:43-66]()

### Domain Randomization

The robot's training environment incorporates domain randomization to improve policy robustness via `H1_2RoughCfg.domain_rand` [legged_gym/envs/h1_2/h1_2_config.py:71-79]():

- Friction randomization: Range [0.1, 1.25]
- Base mass randomization: Added mass range [-1.0, 3.0] kg
- External pushing: Enabled with maximum velocity 1.5 m/s at 5-second intervals

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:71-79]()

### Asset Configuration

Asset configuration parameters in `H1_2RoughCfg.asset` [legged_gym/envs/h1_2/h1_2_config.py:80-88]():
- URDF file path: `{LEGGED_GYM_ROOT_DIR}/resources/robots/h1_2/h1_2_12dof.urdf`
- Robot name: "h1_2"
- Foot name: "ankle_roll" (used for contact detection)
- Penalized contacts: "hip", "knee"
- Termination contacts: "pelvis"
- Self-collisions: Enabled (0)

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:80-88]()

### Reward Structure

The reward function includes the following components defined in `H1_2RoughCfg.rewards.scales` [legged_gym/envs/h1_2/h1_2_config.py:94-112]():

| Reward Component | Scale |
|------------------|-------|
| Tracking linear velocity | 1.0 |
| Tracking angular velocity | 0.5 |
| Linear velocity in z-axis | -2.0 |
| Angular velocity in xy-plane | -0.05 |
| Body orientation | -1.0 |
| Base height | -10.0 |
| Joint acceleration | -2.5e-7 |
| Joint velocity | -1e-3 |
| Action rate | -0.01 |
| Joint position limits | -5.0 |
| Alive bonus | 0.15 |
| Hip position | -1.0 |
| Contact without velocity | -0.2 |
| Feet swing height | -20.0 |
| Contact | 0.18 |

Target base height: 1.0 meters [legged_gym/envs/h1_2/h1_2_config.py:92-92]()

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:90-112]()

### Training Configuration (PPO)

The PPO algorithm configuration for training the H1_2 robot includes `H1_2RoughCfgPPO` parameters [legged_gym/envs/h1_2/h1_2_config.py:114-130]():

- Actor network: 1 hidden layer with 32 units [legged_gym/envs/h1_2/h1_2_config.py:117-117]()
- Critic network: 1 hidden layer with 32 units [legged_gym/envs/h1_2/h1_2_config.py:118-118]()
- Activation function: 'elu' [legged_gym/envs/h1_2/h1_2_config.py:119-119]()
- RNN type: 'lstm' [legged_gym/envs/h1_2/h1_2_config.py:121-121]()
- RNN hidden size: 64 [legged_gym/envs/h1_2/h1_2_config.py:122-122]()
- RNN layers: 1 [legged_gym/envs/h1_2/h1_2_config.py:123-123]()
- Initial noise standard deviation: 0.8 [legged_gym/envs/h1_2/h1_2_config.py:116-116]()
- Entropy coefficient: 0.01 [legged_gym/envs/h1_2/h1_2_config.py:125-125]()
- Maximum iterations: 10,000 [legged_gym/envs/h1_2/h1_2_config.py:128-128]()
- Experiment name: 'h1_2' [legged_gym/envs/h1_2/h1_2_config.py:130-130]()

Sources:
- [legged_gym/envs/h1_2/h1_2_config.py:114-130]()

## Integration with Task Registry

The H1_2 robot is registered in the Unitree RL Gym task registry system as follows:

```mermaid
flowchart LR
    task_registry["task_registry"]
    H1_2Robot["H1_2Robot class"]
    H1_2RoughCfg["H1_2RoughCfg()"]
    H1_2RoughCfgPPO["H1_2RoughCfgPPO()"]
    
    task_registry -->|"register('h1_2')"| H1_2Robot
    H1_2Robot --- H1_2RoughCfg
    H1_2Robot --- H1_2RoughCfgPPO
```

The registration in `legged_gym/envs/__init__.py` [legged_gym/envs/__init__.py:16-16]() allows the H1_2 robot to be used in training, evaluation, and deployment workflows through a consistent interface. When the robot is loaded through the task registry, it initializes with the configuration parameters described above.

Sources:
- [legged_gym/envs/__init__.py:1-18]()

## Current Development Status

The H1_2 robot implementation is currently in a preview stage. The reward functions are not yet fully tuned and may not produce satisfactory results [legged_gym/envs/h1_2/README.md:25-25](). Improvements to the reward functions are planned for future releases.

Sources:
- [legged_gym/envs/h1_2/README.md:23-26]()

---

# Page: H1 Robot

# H1 Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)
- [legged_gym/envs/h1/h1_config.py](legged_gym/envs/h1/h1_config.py)
- [resources/robots/h1/meshes/left_hip_yaw_link.STL](resources/robots/h1/meshes/left_hip_yaw_link.STL)
- [resources/robots/h1/meshes/left_knee_link.STL](resources/robots/h1/meshes/left_knee_link.STL)
- [resources/robots/h1/meshes/left_shoulder_pitch_link.STL](resources/robots/h1/meshes/left_shoulder_pitch_link.STL)
- [resources/robots/h1/urdf/h1.urdf](resources/robots/h1/urdf/h1.urdf)

</details>



This page provides a detailed technical specification of the Unitree H1 bipedal humanoid robot as implemented in the Unitree RL Gym. The H1 robot is a flagship bipedal model supported by the system, designed for high-performance reinforcement learning of humanoid locomotion.

## 1. Physical Specifications

The H1 is a bipedal humanoid robot with a sophisticated link structure. While the URDF defines a full body including arms and a torso, the reinforcement learning implementation focuses on the 10 degrees of freedom (DOF) in the legs for locomotion.

### 1.1 Dimensions and Mass Properties

The H1 robot's mass distribution is centered in the torso and pelvis to maintain a humanoid center of mass.

| Component | Mass (kg) | Notable Properties |
|-----------|-----------|-------------------|
| `pelvis` | 5.39 | Central base component, base link for simulation [resources/robots/h1/urdf/h1.urdf:22-36]() |
| `torso_link` | 17.789 | Largest mass component [resources/robots/h1/urdf/h1.urdf:642-656]() |
| `left_hip_pitch_link` | 4.152 | Major leg component [resources/robots/h1/urdf/h1.urdf:178-192]() |
| `left_knee_link` | 1.721 | Lower leg component [resources/robots/h1/urdf/h1.urdf:236-250]() |

The robot stands approximately 1.4m tall, with an initial simulation height set to 1.0m to account for the slightly crouched default stance [legged_gym/envs/h1/h1_config.py:5]().

Sources: [resources/robots/h1/urdf/h1.urdf:22-656](), [legged_gym/envs/h1/h1_config.py:4-5]()

### 1.2 Kinematic Tree

The H1 kinematic structure branches from the `pelvis` to the legs and the `torso`.

```mermaid
graph TD
    subgraph "H1 Kinematic Tree (Code Entities)"
        pelvis["link: pelvis"]
        
        subgraph "Left Leg"
            l_hip_yaw_j["joint: left_hip_yaw_joint"]
            l_hip_roll_j["joint: left_hip_roll_joint"]
            l_hip_pitch_j["joint: left_hip_pitch_joint"]
            l_knee_j["joint: left_knee_joint"]
            l_ankle_j["joint: left_ankle_joint"]
        end
        
        subgraph "Upper Body"
            torso_j["joint: torso_joint"]
            l_shoulder_p_j["joint: left_shoulder_pitch_joint"]
            l_elbow_j["joint: left_elbow_joint"]
        end
        
        pelvis --> l_hip_yaw_j
        l_hip_yaw_j --> l_hip_roll_j
        l_hip_roll_j --> l_hip_pitch_j
        l_hip_pitch_j --> l_knee_j
        l_knee_j --> l_ankle_j
        
        pelvis --> torso_j
        torso_j --> l_shoulder_p_j
        l_shoulder_p_j --> l_elbow_j
    end
```

Sources: [resources/robots/h1/urdf/h1.urdf:101-639]()

## 2. Joint Limits and Actuators

The H1 features high-torque actuators. The simulation enforces limits on position, effort, and velocity for the 10 active leg joints.

| Joint Type | Lower Limit (rad) | Upper Limit (rad) | Max Effort (N·m) | Max Velocity (rad/s) |
|------------|------------------|-------------------|-----------------|---------------------|
| `hip_yaw` | -0.43 | 0.43 | 200 | 23 |
| `hip_roll` | -0.43 | 0.43 | 200 | 23 |
| `hip_pitch` | -1.57 | 1.57 | 200 | 23 |
| `knee` | -0.26 | 2.05 | 300 | 14 |
| `ankle` | -0.87 | 0.52 | 40 | 9 |

Sources: [resources/robots/h1/urdf/h1.urdf:113-117](), [resources/robots/h1/urdf/h1.urdf:171-175](), [resources/robots/h1/urdf/h1.urdf:229-233](), [resources/robots/h1/urdf/h1.urdf:288-291](), [resources/robots/h1/urdf/h1.urdf:345-349]()

## 3. Configuration and Control

The H1 is configured via the `H1RoughCfg` class, which inherits from `LeggedRobotCfg`.

### 3.1 Default Joint Positions
The `default_joint_angles` dictionary in `init_state` defines the target pose when the policy output (`action`) is zero.

- **Hips**: Pitch set to -0.1 rad for a slight forward lean [legged_gym/envs/h1/h1_config.py:9]().
- **Knees**: Set to 0.3 rad to maintain a flexed, ready position [legged_gym/envs/h1/h1_config.py:10]().
- **Ankles**: Set to -0.2 rad to keep feet flat [legged_gym/envs/h1/h1_config.py:11]().

Sources: [legged_gym/envs/h1/h1_config.py:4-26]()

### 3.2 PD Control Gains
The `control` class specifies a `control_type = 'P'` and defines `stiffness` and `damping` for every joint group.

| Joint Group | Stiffness (Kp) | Damping (Kd) |
|-------------|----------------|--------------|
| `hip` (all) | 150 | 2 |
| `knee` | 200 | 4 |
| `ankle` | 40 | 2 |
| `torso` | 300 | 6 |
| `shoulder` | 150 | 2 |

The `action_scale` of 0.25 is applied to the policy output to determine the final joint target: $Target = (Action \times Scale) + DefaultAngle$ [legged_gym/envs/h1/h1_config.py:66-67]().

Sources: [legged_gym/envs/h1/h1_config.py:44-65]()

## 4. Environment and Training Parameters

The `H1RoughCfg` class defines the observation and action spaces specific to the humanoid model.

### 4.1 Observation Space
- `num_observations`: 41 [legged_gym/envs/h1/h1_config.py:30]()
- `num_privileged_obs`: 44 [legged_gym/envs/h1/h1_config.py:31]()
- `num_actions`: 10 (Leg joints only) [legged_gym/envs/h1/h1_config.py:32]()

### 4.2 Reward Scales
The reward structure emphasizes stability and velocity tracking.

- `tracking_lin_vel`: 1.0 [legged_gym/envs/h1/h1_config.py:84]()
- `base_height`: -10.0 (High penalty for deviating from `base_height_target = 1.05`) [legged_gym/envs/h1/h1_config.py:82-89]()
- `feet_swing_height`: -20.0 (Heavy penalty to encourage proper stepping) [legged_gym/envs/h1/h1_config.py:99]()

Sources: [legged_gym/envs/h1/h1_config.py:28-32](), [legged_gym/envs/h1/h1_config.py:80-100]()

## 5. System Integration

The H1 robot implementation bridges the gap between the URDF asset definition and the PPO training algorithm through the configuration classes.

```mermaid
flowchart LR
    subgraph "Asset Definition"
        URDF["h1.urdf"]
    end

    subgraph "Configuration Space (Code)"
        H1Cfg["class H1RoughCfg"]
        H1PPOCfg["class H1RoughCfgPPO"]
    end

    subgraph "Learning System"
        ACR["ActorCriticRecurrent"]
        Runner["Runner"]
    end

    URDF -- "file path" --> H1Cfg
    H1Cfg -- "asset properties" --> Runner
    H1PPOCfg -- "policy_class_name" --> ACR
    ACR -- "trains" --> Runner
```

Sources: [legged_gym/envs/h1/h1_config.py:72-73](), [legged_gym/envs/h1/h1_config.py:114-118]()

## 6. Training Configuration

The H1 uses a Recurrent Neural Network (RNN) to handle the complexity of humanoid balance.

- **Policy**: `ActorCriticRecurrent` [legged_gym/envs/h1/h1_config.py:115]()
- **RNN Type**: `lstm` with `rnn_hidden_size = 64` [legged_gym/envs/h1/h1_config.py:109-110]()
- **Architecture**: Small hidden layers `[32]` for high-frequency inference [legged_gym/envs/h1/h1_config.py:105-106]()
- **Domain Randomization**: Includes `randomize_base_mass` (range [-1, 3] kg) and `push_robots` (interval 5s) to ensure robustness against disturbances [legged_gym/envs/h1/h1_config.py:38-41]().

Sources: [legged_gym/envs/h1/h1_config.py:35-42](), [legged_gym/envs/h1/h1_config.py:102-118]()

---

# Page: G1 Robot

# G1 Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/deploy_real/cpp_g1/CMakeLists.txt](deploy/deploy_real/cpp_g1/CMakeLists.txt)
- [deploy/deploy_real/cpp_g1/Controller.cpp](deploy/deploy_real/cpp_g1/Controller.cpp)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)

</details>



This document provides a comprehensive technical reference for the G1 robot model within the Unitree RL Gym framework. It covers the physical properties, Isaac Gym environment configurations, and the C++ implementation for real-world deployment.

## 1. Overview

The G1 is a humanoid robot developed by Unitree Robotics. In the `unitree_rl_gym` framework, it is represented as a 12-DOF (degrees of freedom) system for locomotion tasks, while maintaining auxiliary joints for the upper body.

```mermaid
graph TD
    subgraph "G1 Code Entity Mapping"
        G1_ENV["G1Robot (Class)"]
        G1_CFG["G1RoughCfg (Class)"]
        G1_PPO["G1RoughCfgPPO (Class)"]
        G1_REG["task_registry.register"]
        G1_CPP["Controller (C++ Class)"]
    end

    subgraph "Filesystem"
        G1_ENV_FILE["legged_gym/envs/g1/g1_env.py"]
        G1_CFG_FILE["legged_gym/envs/g1/g1_config.py"]
        G1_INIT_FILE["legged_gym/envs/__init__.py"]
        G1_CPP_FILE["deploy/deploy_real/cpp_g1/Controller.cpp"]
    end

    G1_ENV --- G1_ENV_FILE
    G1_CFG --- G1_CFG_FILE
    G1_PPO --- G1_CFG_FILE
    G1_REG --- G1_INIT_FILE
    G1_CPP --- G1_CPP_FILE
    
    G1_REG --> G1_ENV
    G1_REG --> G1_CFG
    G1_REG --> G1_PPO
```

Sources: [legged_gym/envs/g1/g1_config.py:3-91](), [legged_gym/envs/__init__.py:8-17](), [deploy/deploy_real/cpp_g1/Controller.cpp:10-51]()

## 2. Simulation Configuration

The G1 robot's simulation parameters are defined in `G1RoughCfg`. It utilizes a simplified URDF model focusing on locomotion stability.

### 2.1 Physical Properties and Assets
The G1 environment uses a 12-DOF URDF located in the `g1_description` resource folder [legged_gym/envs/g1/g1_config.py:60]().

| Property | Value | Source |
| :--- | :--- | :--- |
| **URDF File** | `g1_12dof.urdf` | [legged_gym/envs/g1/g1_config.py:60]() |
| **Initial Position** | `[0.0, 0.0, 0.8]` (x, y, z) | [legged_gym/envs/g1/g1_config.py:5]() |
| **Foot Link Name** | `ankle_roll` | [legged_gym/envs/g1/g1_config.py:62]() |
| **Termination Link** | `pelvis` | [legged_gym/envs/g1/g1_config.py:64]() |
| **Base Height Target** | `0.78` m | [legged_gym/envs/g1/g1_config.py:70]() |

### 2.2 Joint Control and PD Gains
The G1 utilizes a Position control type (`control_type = 'P'`) [legged_gym/envs/g1/g1_config.py:40](). The stiffness and damping are specialized for the G1's humanoid structure:

| Joint Group | Stiffness (Kp) | Damping (Kd) |
| :--- | :--- | :--- |
| **Hip (Yaw/Roll/Pitch)** | 100 | 2 |
| **Knee** | 150 | 4 |
| **Ankle** | 40 | 2 |

Sources: [legged_gym/envs/g1/g1_config.py:42-53]()

## 3. Neural Network Interface

The G1 model is configured for Reinforcement Learning using the `ActorCriticRecurrent` policy class [legged_gym/envs/g1/g1_config.py:105]().

### 3.1 Observation and Action Space
- **Observations (`num_observations = 47`)**: Includes base orientation, angular velocity, joint positions/velocities, commands, and cyclic gait phase [legged_gym/envs/g1/g1_config.py:23](), [deploy/deploy_real/cpp_g1/Controller.cpp:143-169]().
- **Actions (`num_actions = 12`)**: Target joint positions for the 12 leg motors [legged_gym/envs/g1/g1_config.py:25]().
- **Privileged Observations (`num_privileged_obs = 50`)**: Used during training for the critic network [legged_gym/envs/g1/g1_config.py:24]().

### 3.2 Reward Structure
The reward function penalizes instability and rewards command tracking. Key scales include:
- `tracking_lin_vel`: 1.0
- `feet_swing_height`: -20.0
- `base_height`: -10.0
- `dof_pos_limits`: -5.0

Sources: [legged_gym/envs/g1/g1_config.py:72-89]()

## 4. Real-World Deployment (C++)

The `Controller` class in `deploy/deploy_real/cpp_g1/Controller.cpp` implements the runtime logic for the physical G1 robot using Unitree SDK2.

### 4.1 Data Flow and Control Loop
The deployment controller operates at a 20ms cycle time (50Hz) [deploy/deploy_real/cpp_g1/Controller.cpp:131](). It interfaces with the robot via DDS (Data Distribution Service).

```mermaid
sequenceDiagram
    participant Robot as G1 Hardware
    participant SDK as Unitree SDK2
    participant Ctrl as Controller::run()
    participant Torch as LibTorch (motion.pt)

    Robot->>SDK: LowState (IMU, Motor State)
    SDK->>Ctrl: low_state_message_handler()
    Ctrl->>Ctrl: Compute Observations (47 dims)
    Ctrl->>Torch: module.forward(obs)
    Torch->>Ctrl: act (12 dims)
    Ctrl->>Ctrl: Scale actions & add default_angles
    Ctrl->>SDK: LowCmd (Motor Commands)
    SDK->>Robot: PD Control (Kp, Kd, q, dq)
```

Sources: [deploy/deploy_real/cpp_g1/Controller.cpp:127-203]()

### 4.2 State Machine and Safety
The C++ controller implements several safety and initialization states:
1.  **`zero_torque_state()`**: Sets all motor gains and torques to zero [deploy/deploy_real/cpp_g1/Controller.cpp:53-77]().
2.  **`move_to_default_pos()`**: Interpolates from current joint positions to the `default_angles` over 100 steps [deploy/deploy_real/cpp_g1/Controller.cpp:79-125]().
3.  **`run()`**: Executes the neural network policy [deploy/deploy_real/cpp_g1/Controller.cpp:127]().
4.  **`damp()`**: Emergency state setting high damping (`Kd=8`) to safely stop the robot [deploy/deploy_real/cpp_g1/Controller.cpp:205-226]().

### 4.3 Observation Processing
In the C++ implementation, the observation vector is constructed as follows:
- **0-2**: Angular velocity (scaled) [deploy/deploy_real/cpp_g1/Controller.cpp:145]()
- **3-5**: Projected gravity vector [deploy/deploy_real/cpp_g1/Controller.cpp:146]()
- **6-8**: User commands (x, y, yaw) from joystick [deploy/deploy_real/cpp_g1/Controller.cpp:154-156]()
- **9-20**: Relative joint positions (current - default) [deploy/deploy_real/cpp_g1/Controller.cpp:160]()
- **21-32**: Joint velocities [deploy/deploy_real/cpp_g1/Controller.cpp:161]()
- **33-44**: Previous actions [deploy/deploy_real/cpp_g1/Controller.cpp:163]()
- **45-46**: Sin/Cos of the gait phase [deploy/deploy_real/cpp_g1/Controller.cpp:167-168]()

Sources: [deploy/deploy_real/cpp_g1/Controller.cpp:140-169]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/pre_train/g1/motion.pt](deploy/pre_train/g1/motion.pt)
- [deploy/pre_train/h1/motion.pt](deploy/pre_train/h1/motion.pt)
- [deploy/pre_train/h1_2/motion.pt](deploy/pre_train/h1_2/motion.pt)

</details>



This page documents the pre-trained reinforcement learning policy models included in the Unitree RL Gym repository. These models enable immediate deployment of learned locomotion behaviors to both MuJoCo simulation and physical Unitree robots without requiring further training.

For detailed information about configuring model deployment in MuJoCo, see [MuJoCo Deployment Configuration](#5.1). For information about the software architecture used in physical robot deployment, see [Real Robot Deployment Helpers](#5.2).

## Available Pre-trained Models

The repository provides verified pre-trained policies for the Go2, G1, H1, and H1_2 robot platforms. These are located in the `deploy/pre_train/` directory [README.md:112-112]().

| Robot Model | Pre-trained Policy Path | Architecture Type |
|-------------|-------------------------|-------------------|
| **Go2** | `deploy/pre_train/go2/motion.pt` | LSTM |
| **G1** | `deploy/pre_train/g1/motion.pt` | LSTM |
| **H1** | `deploy/pre_train/h1/motion.pt` | LSTM |
| **H1_2** | `deploy/pre_train/h1_2/motion.pt` | LSTM |

Sources: [README.md:87-89](), [README.md:112-112](), [deploy/pre_train/g1/motion.pt:1-2](), [deploy/pre_train/h1/motion.pt:1-2](), [deploy/pre_train/h1_2/motion.pt:1-2]()

## Model Formats and Exporting

Policies are typically trained in Isaac Gym and exported using the `play.py` script [README.md:79-84]().

1.  **Standard MLP Policies**: Exported as `policy_1.pt`. These are feed-forward Multi-Layer Perceptrons [README.md:82-82]().
2.  **RNN/LSTM Policies**: Exported as `policy_lstm_1.pt`. These recurrent networks are better suited for handling partially observable states by maintaining temporal information [README.md:83-83]().

### Policy Structure and Data Flow

The following diagram bridges the high-level policy concepts to the specific files and logic used during the `Play` and `Sim2Sim` stages.

```mermaid
flowchart TD
    subgraph "Training & Export (Code Entity Space)"
        A["legged_gym/scripts/train.py"] --> B["logs/<experiment_name>/model_<N>.pt"]
        B --> C["legged_gym/scripts/play.py"]
        C -- "Export Actor" --> D["logs/<experiment_name>/exported/policies/"]
        D -- "MLP" --> E["policy_1.pt"]
        D -- "LSTM" --> F["policy_lstm_1.pt"]
    end

    subgraph "Deployment (Natural Language Space)"
        F --> G["deploy/pre_train/{robot}/motion.pt"]
        G --> H["Sim2Sim (MuJoCo)"]
        G --> I["Sim2Real (Physical)"]
    end
```
Sources: [README.md:61-61](), [README.md:79-84](), [README.md:112-112]()

## Model Deployment Workflow

The workflow transitions from simulation-heavy training to lightweight deployment scripts that load the `.pt` files.

```mermaid
flowchart LR
    subgraph "Isaac Gym Environment"
        P["Policy Inference"]
    end

    subgraph "Deployment Environment"
        M["deploy/deploy_mujoco/deploy_mujoco.py"]
        R["deploy/deploy_real/deploy_real.py"]
    end

    P -- "Export" --> PT["motion.pt (TorchScript)"]
    PT -- "Load policy_path" --> M
    PT -- "Load via LibTorch" --> R
```
Sources: [README.md:98-99](), [README.md:112-112](), [README.md:128-129](), [README.md:144-149]()

### Using Pre-trained Models

#### 1. Sim2Sim (MuJoCo)
To use the pre-trained models in MuJoCo, run the deployment script with the corresponding configuration file [README.md:97-108]().
```bash
python deploy/deploy_mujoco/deploy_mujoco.py g1.yaml
```
To use a custom model instead of the pre-trained default, update the `policy_path` in the YAML configuration file located in `deploy/deploy_mujoco/configs/` [README.md:110-113]().

#### 2. Sim2Real (Physical Robot)
Physical deployment requires passing the network interface and the robot configuration [README.md:127-134]().
```bash
python deploy/deploy_real/deploy_real.py enp3s0 g1.yaml
```
For high-performance requirements, a C++ implementation is available for the G1 robot, utilizing **LibTorch** to load the pre-trained models [README.md:144-162]().

## Performance and Robustness
The pre-trained models are designed to be robust enough to bridge the "Sim-to-Real" gap. They incorporate:
*   **Domain Randomization**: Varied physical properties during training to ensure the policy is not overfit to specific simulator characteristics [README.md:34-34]().
*   **LSTM States**: Recurrent layers that help the robot adapt to external disturbances or varying terrain by remembering recent state history [README.md:83-83]().

For details on the MuJoCo configuration parameters, see [MuJoCo Deployment Configuration](#5.1).
For details on real robot helper modules, see [Real Robot Deployment Helpers](#5.2).

Sources: [README.md:28-35](), [README.md:83-83](), [README.md:112-113]()

---

# Page: MuJoCo Deployment Configuration

# MuJoCo Deployment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/deploy_mujoco/configs/g1.yaml](deploy/deploy_mujoco/configs/g1.yaml)
- [deploy/deploy_mujoco/configs/h1.yaml](deploy/deploy_mujoco/configs/h1.yaml)
- [deploy/deploy_mujoco/configs/h1_2.yaml](deploy/deploy_mujoco/configs/h1_2.yaml)
- [deploy/deploy_mujoco/deploy_mujoco.py](deploy/deploy_mujoco/deploy_mujoco.py)

</details>



## Purpose and Scope

This document details the configuration parameters used for deploying trained reinforcement learning policies to the MuJoCo physics simulator. The MuJoCo deployment represents the Sim2Sim phase of the workflow, allowing for testing policies in a high-fidelity simulation before transferring to real robots. The implementation logic for using these configurations is primarily contained within `deploy/deploy_mujoco/deploy_mujoco.py`.

## Configuration Overview

MuJoCo deployment uses YAML configuration files to specify simulation parameters, robot-specific settings, and policy paths. These configurations bridge the gap between trained policies and their execution in the MuJoCo environment.

```mermaid
graph TD
    subgraph "MuJoCo Deployment Configuration (YAML)"
        config["YAML Configuration File"]
        config --> paths["Path Specifications"]
        config --> sim_params["Simulation Parameters"]
        config --> robot_params["Robot-Specific Parameters"]
        config --> scale_factors["Scaling Factors"]
        config --> net_dims["Network Dimensions"]
        config --> cmd_init["Command Initialization"]
    end

    subgraph "Code Entity Space (deploy_mujoco.py)"
        paths --> policy_path["policy_path"]
        paths --> xml_path["xml_path"]
        
        sim_params --> duration["simulation_duration"]
        sim_params --> dt["simulation_dt"]
        sim_params --> decimation["control_decimation"]
        
        robot_params --> kps["kps (P-gains)"]
        robot_params --> kds["kds (D-gains)"]
        robot_params --> defaults["default_angles"]
        
        scale_factors --> ang_vel["ang_vel_scale"]
        scale_factors --> dof_pos["dof_pos_scale"]
        scale_factors --> dof_vel["dof_vel_scale"]
        scale_factors --> action["action_scale"]
        scale_factors --> cmd["cmd_scale"]
        
        net_dims --> actions["num_actions"]
        net_dims --> obs["num_obs"]
    end
```

Sources:
- [deploy/deploy_mujoco/configs/h1.yaml:1-26]()
- [deploy/deploy_mujoco/configs/g1.yaml:1-26]()
- [deploy/deploy_mujoco/configs/h1_2.yaml:1-26]()
- [deploy/deploy_mujoco/deploy_mujoco.py:39-62]()

## Path Specifications

Each configuration file specifies two essential paths:

1. **Policy Path** (`policy_path`): Location of the trained neural network policy file (`.pt`). This is loaded using `torch.jit.load` [deploy/deploy_mujoco/deploy_mujoco.py:77]().
2. **XML Path** (`xml_path`): Path to the MuJoCo XML scene file. This is loaded via `mujoco.MjModel.from_xml_path` [deploy/deploy_mujoco/deploy_mujoco.py:72]().

Both paths use a placeholder `{LEGGED_GYM_ROOT_DIR}` that is resolved at runtime using the `LEGGED_GYM_ROOT_DIR` variable imported from the main package [deploy/deploy_mujoco/deploy_mujoco.py:41-42]().

Sources:
- [deploy/deploy_mujoco/configs/h1.yaml:2-3]()
- [deploy/deploy_mujoco/configs/g1.yaml:2-3]()
- [deploy/deploy_mujoco/deploy_mujoco.py:41-42]()

## Simulation and Control Timing

The deployment script manages two distinct loops: the physics simulation loop and the policy control loop.

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `simulation_duration` | Total wall-clock duration for simulation [deploy/deploy_mujoco/deploy_mujoco.py:82]() | 60.0 |
| `simulation_dt` | Physics time step, assigned to `m.opt.timestep` [deploy/deploy_mujoco/deploy_mujoco.py:74]() | 0.002 |
| `control_decimation` | Frequency divider for policy inference [deploy/deploy_mujoco/deploy_mujoco.py:91]() | 10 |

The controller update frequency is determined by `simulation_dt * control_decimation`. For the standard configuration (0.002s * 10), this results in a 50Hz control loop (0.02s) [deploy/deploy_mujoco/configs/g1.yaml:9-10]().

Sources:
- [deploy/deploy_mujoco/configs/h1.yaml:5-10]()
- [deploy/deploy_mujoco/deploy_mujoco.py:44-46]()
- [deploy/deploy_mujoco/deploy_mujoco.py:91]()

## Robot-Specific Parameters

### PD Controller Gains
Joint torques are calculated using the `pd_control` function [deploy/deploy_mujoco/deploy_mujoco.py:26-28]():
`tau = (target_q - q) * kp + (target_dq - dq) * kd`

The `kps` and `kds` arrays must match the robot's Degrees of Freedom (DOF).

| Robot | P-gains (`kps`) | D-gains (`kds`) |
|-------|---------|---------|
| H1 | [150, 150, 150, 200, 40, 150, 150, 150, 200, 40] | [2, 2, 2, 4, 2, 2, 2, 2, 4, 2] |
| G1 | [100, 100, 100, 150, 40, 40, 100, 100, 100, 150, 40, 40] | [2, 2, 2, 4, 2, 2, 2, 2, 2, 4, 2, 2] |
| H1_2 | [200, 200, 200, 300, 40, 40, 200, 200, 200, 300, 40, 40] | [2.5, 2.5, 2.5, 4, 2, 2, 2.5, 2.5, 2.5, 4, 2, 2] |

### Default Joint Angles
The `default_angles` parameter serves two purposes:
1. It defines the initial `target_dof_pos` [deploy/deploy_mujoco/deploy_mujoco.py:66]().
2. It is used to center the joint position observations [deploy/deploy_mujoco/deploy_mujoco.py:100]().

Sources:
- [deploy/deploy_mujoco/configs/h1.yaml:12-16]()
- [deploy/deploy_mujoco/configs/g1.yaml:12-16]()
- [deploy/deploy_mujoco/deploy_mujoco.py:84]()

## Observation Construction and Scaling

The `deploy_mujoco.py` script constructs the observation vector `obs` by concatenating sensor data scaled by the configuration parameters.

```mermaid
graph LR
    subgraph "Input Data (MuJoCo Data 'd')"
        d_qpos["d.qpos (Joints/Quat)"]
        d_qvel["d.qvel (Vels/Omega)"]
    end

    subgraph "Processing Logic (deploy_mujoco.py)"
        quat_proc["get_gravity_orientation"]
        phase_proc["Sin/Cos Phase Calculation"]
        scale_op["Scaling & Normalization"]
    end

    subgraph "Observation Vector (obs)"
        obs_0_3["[0:3] Omega * ang_vel_scale"]
        obs_3_6["[3:6] Gravity Orientation"]
        obs_6_9["[6:9] Cmd * cmd_scale"]
        obs_9_N["[9:N] (qj - default) * dof_pos_scale"]
        obs_N_M["[N:M] dqj * dof_vel_scale"]
    end

    d_qpos --> quat_proc
    d_qvel --> scale_op
    quat_proc --> obs_3_6
    scale_op --> obs_0_3
    scale_op --> obs_9_N
```

### Observation Vector Mapping (Example for G1/H1_2)
1. **[0:3]**: Angular velocity (`omega`) * `ang_vel_scale` [deploy/deploy_mujoco/deploy_mujoco.py:111]().
2. **[3:6]**: Gravity orientation vector calculated from quaternions [deploy/deploy_mujoco/deploy_mujoco.py:112]().
3. **[6:9]**: Commands (`cmd`) * `cmd_scale` [deploy/deploy_mujoco/deploy_mujoco.py:113]().
4. **[9 : 9+actions]**: Joint positions (`qj`) offset by `default_angles` and scaled by `dof_pos_scale` [deploy/deploy_mujoco/deploy_mujoco.py:114]().
5. **[9+actions : 9+2*actions]**: Joint velocities (`dqj`) * `dof_vel_scale` [deploy/deploy_mujoco/deploy_mujoco.py:115]().
6. **[9+2*actions : 9+3*actions]**: Previous actions [deploy/deploy_mujoco/deploy_mujoco.py:116]().
7. **[9+3*actions : 9+3*actions+2]**: Sin/Cos phase information (derived from simulation time) [deploy/deploy_mujoco/deploy_mujoco.py:117]().

Sources:
- [deploy/deploy_mujoco/deploy_mujoco.py:94-118]()
- [deploy/deploy_mujoco/configs/g1.yaml:18-24]()

## Command Initialization

The `cmd_init` parameter sets the initial target velocity for the robot. 
- **Value**: `[0.5, 0, 0]` [deploy/deploy_mujoco/configs/h1.yaml:26]()
- **Usage**: Multiplied by `cmd_scale` (typically `[2.0, 2.0, 0.25]`) before being fed into the policy [deploy/deploy_mujoco/deploy_mujoco.py:113]().

This results in a normalized input to the network representing a forward velocity command.

Sources:
- [deploy/deploy_mujoco/configs/h1.yaml:22, 26]()
- [deploy/deploy_mujoco/deploy_mujoco.py:62, 113]()

## Robot Configuration Summary

| Parameter | H1 | G1 | H1_2 |
|-----------|----|----|------|
| `num_actions` | 10 | 12 | 12 |
| `num_obs` | 41 | 47 | 47 |
| `xml_path` | .../h1/scene.xml | .../g1_description/scene.xml | .../h1_2/scene.xml |
| `policy_path` | .../h1/motion.pt | .../g1/motion.pt | .../h1_2/motion.pt |

Sources:
- [deploy/deploy_mujoco/configs/h1.yaml:23-24]()
- [deploy/deploy_mujoco/configs/g1.yaml:23-24]()
- [deploy/deploy_mujoco/configs/h1_2.yaml:23-24]()

---

# Page: Real Robot Deployment Helpers

# Real Robot Deployment Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/deploy_real/common/command_helper.py](deploy/deploy_real/common/command_helper.py)
- [deploy/deploy_real/common/remote_controller.py](deploy/deploy_real/common/remote_controller.py)
- [deploy/deploy_real/common/rotation_helper.py](deploy/deploy_real/common/rotation_helper.py)
- [deploy/deploy_real/configs/g1.yaml](deploy/deploy_real/configs/g1.yaml)
- [deploy/deploy_real/configs/h1.yaml](deploy/deploy_real/configs/h1.yaml)
- [deploy/deploy_real/configs/h1_2.yaml](deploy/deploy_real/configs/h1_2.yaml)
- [deploy/deploy_real/cpp_g1/AtomicLock.h](deploy/deploy_real/cpp_g1/AtomicLock.h)
- [deploy/deploy_real/cpp_g1/Controller.h](deploy/deploy_real/cpp_g1/Controller.h)
- [deploy/deploy_real/cpp_g1/DataBuffer.h](deploy/deploy_real/cpp_g1/DataBuffer.h)
- [deploy/deploy_real/cpp_g1/joystick.h](deploy/deploy_real/cpp_g1/joystick.h)
- [deploy/deploy_real/cpp_g1/main.cpp](deploy/deploy_real/cpp_g1/main.cpp)
- [deploy/deploy_real/cpp_g1/utilities.cpp](deploy/deploy_real/cpp_g1/utilities.cpp)
- [deploy/deploy_real/cpp_g1/utilities.h](deploy/deploy_real/cpp_g1/utilities.h)

</details>



The Real Robot Deployment Helpers are a collection of utility modules that facilitate the deployment of trained policies to physical Unitree robots. These modules handle low-level communications, command formatting, sensor data processing, and thread-safe data buffering, abstracting away these complexities from the main deployment logic.

For information about the overall deployment process, see [Sim2Real Deployment](#2.4). For specific configuration parameters used in deployment, see [MuJoCo Deployment Configuration](#5.1).

## Command Helper

The Command Helper module provides utilities for creating and initializing various types of commands sent to Unitree robots. It handles the differences between robot models and offers a consistent interface for command initialization.

### Motor Modes and Command Types

```mermaid
graph TD
    subgraph "Motor Control Modes"
        PR["MotorMode.PR (0)
        Series Control for Pitch/Roll Joints"]
        AB["MotorMode.AB (1)
        Parallel Control for A/B Joints"]
    end
    
    subgraph "Command Creation Functions"
        CD["create_damping_cmd()
        Sets damping parameters"]
        CZ["create_zero_cmd()
        Sets all command values to zero"]
        ICH["init_cmd_hg()
        Initializes HG robot commands"]
        ICG["init_cmd_go()
        Initializes Go robot commands"]
    end
    
    subgraph "Command Types"
        LCMG["LowCmdGo
        Go Series Robot Commands"]
        LCMH["LowCmdHG
        HG Series Robot Commands"]
    end
    
    CD --> LCMG
    CD --> LCMH
    CZ --> LCMG
    CZ --> LCMH
    ICH --> LCMH
    ICG --> LCMG
```

Sources: [deploy/deploy_real/common/command_helper.py:1-62]()

### Key Functions

The Command Helper provides several important functions:

1. **`create_damping_cmd()`** - Sets all motors to damping mode with `kd=8`, allowing the robot to absorb external forces while maintaining minimal resistance [deploy/deploy_real/common/command_helper.py:11-19]().

2. **`create_zero_cmd()`** - Zeros out all motor command parameters, effectively disabling motor torques [deploy/deploy_real/common/command_helper.py:21-29]().

3. **`init_cmd_hg()`** - Initializes a command structure for H1 or G1 robots with specific machine and PR modes [deploy/deploy_real/common/command_helper.py:31-42]().

4. **`init_cmd_go()`** - Initializes a command structure for Go series robots, with special handling for "weak" motors that may require different mode settings [deploy/deploy_real/common/command_helper.py:44-62]().

The module also defines the `MotorMode` class with constants for different motor control modes:
- `PR = 0` - Series Control for Pitch/Roll Joints [deploy/deploy_real/common/command_helper.py:7-7]()
- `AB = 1` - Parallel Control for A/B Joints [deploy/deploy_real/common/command_helper.py:8-8]()

Sources: [deploy/deploy_real/common/command_helper.py:6-62]()

## Remote Controller

The Remote Controller module provides an interface for handling wireless controller input, which is useful for manual control during testing or for emergency intervention.

### Controller Layout and Button Mapping

```mermaid
graph TD
    subgraph "RemoteController Class"
        RC["RemoteController
        Processes wireless controller data"]
    end
    
    subgraph "Analog Inputs"
        LX["lx - Left stick X-axis"]
        LY["ly - Left stick Y-axis"]
        RX["rx - Right stick X-axis"]
        RY["ry - Right stick Y-axis"]
    end
    
    subgraph "Button Mappings (KeyMap)"
        F["Face Buttons:
        A(8), B(9), X(10), Y(11)"]
        
        S["Shoulder Buttons:
        L1(1), R1(0), L2(5), R2(4)"]
        
        M["Menu Buttons:
        start(2), select(3), F1(6), F2(7)"]
        
        D["D-Pad:
        up(12), right(13), down(14), left(15)"]
    end
    
    RC -->|contains| LX
    RC -->|contains| LY
    RC -->|contains| RX
    RC -->|contains| RY
    RC -->|processes| F
    RC -->|processes| S
    RC -->|processes| M
    RC -->|processes| D
```

Sources: [deploy/deploy_real/common/remote_controller.py:1-40]()

### Implementation Details

The `KeyMap` class defines constants for each button on the controller, mapping them to specific indices in the button array [deploy/deploy_real/common/remote_controller.py:4-21]().

The `RemoteController` class:
- Maintains the state of all buttons and analog sticks [deploy/deploy_real/common/remote_controller.py:24-29]().
- Provides the `set()` method which takes binary data and unpacks it using `struct.unpack` to extract:
  - Button states (16 buttons stored as a bitmask) [deploy/deploy_real/common/remote_controller.py:33-35]().
  - Analog stick positions (`lx`, `ly`, `rx`, `ry` as floating-point values) [deploy/deploy_real/common/remote_controller.py:36-39]().

Sources: [deploy/deploy_real/common/remote_controller.py:4-40]()

## C++ Deployment Helpers (G1)

For high-performance deployment on the G1 robot, a C++ implementation of the controller and supporting utilities is provided.

### Thread Safety and Synchronization

The C++ implementation uses atomic flags to implement a spinlock for thread-safe data access.

| Entity | Role | File |
| :--- | :--- | :--- |
| `AFLock` | Spinlock implementation using `std::atomic_flag` | [deploy/deploy_real/cpp_g1/AtomicLock.h:6-29]() |
| `ScopedLock` | RAII wrapper for `AFLock` | [deploy/deploy_real/cpp_g1/AtomicLock.h:31-48]() |
| `DataBuffer<T>` | Thread-safe container for shared robot state/commands | [deploy/deploy_real/cpp_g1/DataBuffer.h:8-76]() |

The `Controller` class utilizes these buffers to manage `LowCmd_` and `LowState_` messages between the communication threads and the control loop [deploy/deploy_real/cpp_g1/Controller.h:33-34]().

### C++ Controller Architecture

The `Controller` class serves as the central hub for the G1 real robot deployment.

```mermaid
graph TD
    subgraph "Controller Class"
        CON["Controller::run()
        Main control loop"]
        LS["Controller::low_state_message_handler()
        Subscribes to robot state"]
        LC["Controller::low_cmd_write_handler()
        Publishes commands to robot"]
    end

    subgraph "Data Entities"
        MOD["torch::jit::script::Module
        Loaded TorchScript policy"]
        BUF["DataBuffer
        Thread-safe msg storage"]
        JOY["xRockerBtnDataStruct
        Joystick input data"]
    end

    CON -->|Uses| MOD
    CON -->|Reads/Writes| BUF
    LS -->|Writes| BUF
    LC -->|Reads| BUF
    CON -->|Reads| JOY
```

Sources: [deploy/deploy_real/cpp_g1/Controller.h:18-64](), [deploy/deploy_real/cpp_g1/main.cpp:1-17]()

## Rotation Helper

The Rotation Helper module provides mathematical utilities for processing orientation and rotation data from the robot's IMU sensors.

### Function Descriptions

1. **`get_gravity_orientation(quaternion)`**:
   - Takes a quaternion in format `[w, x, y, z]` representing the robot's orientation.
   - Returns a 3D vector representing the direction of gravity in the robot's local frame [deploy/deploy_real/common/rotation_helper.py:5-17]().
   - Used for determining the robot's orientation relative to gravity.

2. **`transform_imu_data(waist_yaw, waist_yaw_omega, imu_quat, imu_omega)`**:
   - Transforms IMU data to account for the waist yaw rotation.
   - Takes the waist yaw angle, waist yaw angular velocity, IMU quaternion, and IMU angular velocity [deploy/deploy_real/common/rotation_helper.py:20-20]().
   - Returns transformed quaternion and angular velocity [deploy/deploy_real/common/rotation_helper.py:25-25]().
   - Essential for robots with articulated waists where IMU data needs adjustment based on waist movement.

Sources: [deploy/deploy_real/common/rotation_helper.py:5-26]()

## Deployment Configurations

Deployment behavior is driven by YAML configuration files that define robot-specific parameters, such as joint mappings, PD gains, and observation scales.

| Parameter | Description |
| :--- | :--- |
| `leg_joint2motor_idx` | Maps policy joint order to physical motor indices |
| `kps` / `kds` | Proportional and Derivative gains for the low-level motor controllers |
| `default_angles` | Nominal joint positions for the robot's stance |
| `num_obs` / `num_actions` | Dimensions of the policy input and output |
| `ang_vel_scale` / `dof_pos_scale` | Normalization factors for observations |

Sources: [deploy/deploy_real/configs/g1.yaml:12-42](), [deploy/deploy_real/configs/h1.yaml:14-44]()

## Integration in Deployment System

The following diagram illustrates how these helper modules integrate with the broader robot deployment system:

```mermaid
graph TD
    subgraph "Deployment Application"
        DR["deploy_real.py / main.cpp
        Main deployment entry point"]
    end
    
    subgraph "Helper Modules"
        CH["Command Helper
        command_helper.py"]
        
        RC["Remote Controller
        remote_controller.py / joystick.h"]
        
        RH["Rotation Helper
        rotation_helper.py"]
    end
    
    subgraph "External Components"
        SDK["unitree_sdk2
        Low-level communication"]
        
        P["TorchScript Policy
        Exported .pt file"]
        
        Robot["Physical Unitree Robot"]
    end
    
    DR -->|initializes commands with| CH
    DR -->|processes controller input with| RC
    DR -->|transforms orientation data with| RH
    
    CH -->|formats commands for| SDK
    RC -->|provides user input to| DR
    RH -->|provides processed IMU data to| DR
    
    DR -->|executes| P
    P -->|generates actions for| CH
    SDK -->|sends commands to| Robot
    Robot -->|sends sensor data to| SDK
    SDK -->|provides data to| DR
```

Sources: [deploy/deploy_real/common/command_helper.py](), [deploy/deploy_real/common/remote_controller.py](), [deploy/deploy_real/common/rotation_helper.py](), [deploy/deploy_real/cpp_g1/Controller.h]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/deploy_real/cpp_g1/CMakeLists.txt](deploy/deploy_real/cpp_g1/CMakeLists.txt)
- [deploy/deploy_real/cpp_g1/Controller.cpp](deploy/deploy_real/cpp_g1/Controller.cpp)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



This glossary defines technical terms, domain-specific jargon, and abbreviations used throughout the `unitree_rl_gym` codebase. It serves as a reference for onboarding engineers to understand the mapping between reinforcement learning (RL) concepts and their specific implementations in the system.

## Core Simulation & Training Terms

### Task
In this repository, a **Task** refers to a specific robot environment configuration (e.g., `go2`, `g1`, `h1`). Each task is registered within the `TaskRegistry` class, which manages the instantiation of the environment and its corresponding training algorithm [legged_gym/utils/task_registry.py:15-24]().

### Decimation
Decimation refers to the ratio between the simulation frequency and the policy control frequency. If the simulation `dt` is 0.0025s and `decimation` is 4, the policy will provide new actions every 0.01s (100Hz), while the simulator steps at 400Hz [legged_gym/envs/g1/g1_config.py:57-69]().

### Privileged Observations
Observations available only during training in simulation, typically containing ground-truth data that a real robot cannot sense directly (e.g., contact forces, friction coefficients). These are used by the Critic network in Asymmetric Actor-Critic setups [legged_gym/envs/h1_2/h1_2_config.py:39]().

### Domain Randomization
The process of varying physical parameters (friction, mass, motor strength) during training to improve the policy's robustness for Sim2Real transfer [legged_gym/envs/base/legged_robot.py:109-111](). Parameters like `friction_range` and `added_mass_range` are defined in the robot's configuration class [legged_gym/envs/g1/g1_config.py:28-35]().

---

## Code Entity Mapping

The following diagram bridges the gap between high-level RL concepts and the specific Python classes and methods that implement them.

**RL Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Loop"]
        B["Robot Physical Properties"]
        C["Neural Network Policy"]
        D["Training Logic"]
    end

    subgraph "Code Entity Space"
        A --> E["LeggedRobot.step()"]
        B --> F["LeggedRobotCfg.asset"]
        C --> G["ActorCriticRecurrent"]
        D --> H["OnPolicyRunner.learn()"]
    end

    E -- "located in" --> I["legged_gym/envs/base/legged_robot.py"]
    F -- "located in" --> J["legged_gym/envs/base/legged_robot_config.py"]
    G -- "located in" --> K["rsl_rl/modules/actor_critic_recurrent.py"]
    H -- "located in" --> L["rsl_rl/runners/on_policy_runner.py"]
```
Sources: [legged_gym/envs/base/legged_robot.py:49-80](), [legged_gym/utils/task_registry.py:118-126](), [legged_gym/envs/h1_2/h1_2_config.py:127-130]()

---

## Deployment & Hardware Terms

### Sim2Sim
The process of taking a policy trained in **Isaac Gym** (PhysX-based) and running it in **MuJoCo** to verify performance across different physics engines before hardware deployment [README.md:34]().

### Sim2Real
The final stage of the workflow where the trained policy is deployed to physical Unitree hardware. This requires the `unitree_sdk2` for DDS communication with the robot [README.md:35](), [deploy/deploy_real/cpp_g1/CMakeLists.txt:19]().

### LowCmd / LowState
Terms derived from the Unitree SDK. 
- **LowCmd**: Commands sent to the motor controllers (position, velocity, Kp, Kd, torque) [deploy/deploy_real/cpp_g1/Controller.cpp:63-70]().
- **LowState**: Feedback from the robot, including IMU data and motor states (q, dq, tau_est) [deploy/deploy_real/cpp_g1/Controller.cpp:140-162]().

### JIT (Just-In-Time) Export
The process of converting a PyTorch model into a serialized TorchScript format (`.pt`). This allows the policy to be loaded and executed in C++ environments without a full Python dependency [legged_gym/scripts/play.py:37-40](), [deploy/deploy_real/cpp_g1/Controller.cpp:34]().

---

## System Architecture Flow

The following diagram illustrates the data flow from simulation training to hardware deployment.

**Data Flow: From Training to Deployment**
```mermaid
sequenceDiagram
    participant T as train.py
    participant R as TaskRegistry
    participant P as play.py
    participant C as C++ Controller
    participant H as Robot Hardware

    T->>R: make_env(task_name)
    R-->>T: LeggedRobot Instance
    T->>T: ppo_runner.learn()
    T->>T: Save model.pt
    P->>P: export_policy_as_jit()
    P-->>C: policy.pt (TorchScript)
    C->>C: torch::jit::load()
    loop 50Hz - 200Hz
        H->>C: rt/lowstate (DDS)
        C->>C: obs.data() -> Forward Pass
        C->>H: rt/lowcmd (DDS)
    end
```
Sources: [legged_gym/scripts/train.py:11-14](), [legged_gym/scripts/play.py:37-40](), [deploy/deploy_real/cpp_g1/Controller.cpp:7-8](), [deploy/deploy_real/cpp_g1/Controller.cpp:34-42](), [deploy/deploy_real/cpp_g1/Controller.cpp:171-198]()

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DOF** | Degrees of Freedom; the joints of the robot. | [legged_gym/envs/base/legged_robot.py:72]() |
| **URDF** | Unified Robot Description Format; defines the robot's kinematics and dynamics. | [legged_gym/envs/h1_2/h1_2_config.py:81]() |
| **Actor-Critic** | The RL architecture where the 'Actor' predicts actions and the 'Critic' estimates value. | [legged_gym/envs/h1_2/h1_2_config.py:127]() |
| **PPO** | Proximal Policy Optimization; the default RL algorithm used for training. | [legged_gym/scripts/train.py:13]() |
| **Headless** | Running simulation without a GUI for increased training speed. | [legged_gym/scripts/train.py:49]() |
| **Action Scale** | Multiplier applied to the neural network output to map it to joint angles. | [legged_gym/envs/g1/g1_config.py:55]() |
| **Kp / Kd** | Proportional and Derivative gains for the PD motor controller. | [deploy/deploy_real/cpp_g1/Controller.cpp:15-20]() |

Sources: [README.md:49](), [legged_gym/envs/g1/g1_config.py:55](), [legged_gym/envs/h1_2/h1_2_config.py:81](), [deploy/deploy_real/cpp_g1/Controller.cpp:15-20]()