# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the `rl_rvo_nav` repository, which implements a reinforcement learning system for distributed multi-robot navigation using Reciprocal Velocity Obstacle (RVO) shaped rewards. The system trains neural network policies through a two-stage PPO (Proximal Policy Optimization) approach to enable multiple robots to navigate to their goals while avoiding collisions in shared environments.

The repository serves as the implementation for the paper "Reinforcement Learned Distributed Multi-Robot Navigation with Reciprocal Velocity Obstacle Shaped Rewards" published in IEEE Robotics and Automation Letters. For detailed training procedures, see [Training System](#3). For policy architecture specifics, see [Policy Architecture](#4). For environment configuration and testing, see [Environment System](#5) and [Policy Testing and Evaluation](#6).

## System Architecture

The system consists of five interconnected subsystems that handle training, evaluation, environment simulation, policy execution, and configuration management:

```mermaid
graph TB
    subgraph "Training Subsystem"
        train_process_s1["train_process_s1.py"]
        train_process["train_process.py"]
        multi_ppo["multi_ppo"]
    end
    
    subgraph "Policy Subsystem"
        rnn_ac["rnn_ac"]
        rnn_Reader["rnn_Reader"]
        GaussianActor["GaussianActor"]
        Critic["Critic"]
    end
    
    subgraph "Environment Subsystem"
        mrnav["mrnav"]
        ir_gym["ir_gym"]
        rvo_inter["rvo_inter"]
        reciprocal_vel_obs["reciprocal_vel_obs"]
    end
    
    subgraph "Evaluation Subsystem"
        policy_test["policy_test.py"]
        policy_test_pre_train["policy_test_pre_train.py"]
        post_train["post_train"]
    end
    
    subgraph "Configuration Subsystem"
        train_world_yaml["train_world.yaml"]
        test_world_configs["test_world*.yaml"]
        model_save["model_save/"]
    end
    
    train_process_s1 --> multi_ppo
    train_process --> multi_ppo
    multi_ppo --> rnn_ac
    multi_ppo --> mrnav
    
    rnn_ac --> rnn_Reader
    rnn_ac --> GaussianActor
    rnn_ac --> Critic
    
    mrnav --> ir_gym
    ir_gym --> rvo_inter
    rvo_inter --> reciprocal_vel_obs
    
    policy_test --> post_train
    policy_test_pre_train --> post_train
    post_train --> mrnav
    post_train --> rnn_ac
    
    train_world_yaml --> mrnav
    test_world_configs --> mrnav
    multi_ppo --> model_save
    model_save --> post_train
```

Sources: [README.md:1-111](), [train_process.py](), [train_process_s1.py](), [policy_test.py](), [policy_test_pre_train.py]()

## Core Components

### Training System
The training system implements a two-stage progressive learning approach where robots first learn basic navigation in simpler 4-robot scenarios, then advance to more complex 10-robot environments. The `multi_ppo` class handles distributed PPO training with experience replay and policy optimization.

### Policy Architecture
The system uses an RNN-based actor-critic architecture implemented in the `rnn_ac` class. The `rnn_Reader` processes sequential observations from multiple robots, while `GaussianActor` and `Critic` networks generate actions and estimate state values respectively.

### Environment System
Multi-robot navigation is simulated through the `mrnav` Gym environment wrapper, which integrates with `ir_gym` for core simulation and `rvo_inter` for collision avoidance. The `reciprocal_vel_obs` module implements the RVO algorithm for reward shaping.

### Evaluation System
Policy testing is handled by `policy_test.py` for custom models and `policy_test_pre_train.py` for provided pre-trained models. The `post_train` module manages test execution and result collection.

Sources: [README.md:42-85]()

## Training and Evaluation Pipeline

The system follows a structured pipeline from configuration through training to evaluation:

```mermaid
graph LR
    subgraph "Stage 1 Training"
        s1_config["train_world.yaml<br/>4 robots, circle"]
        s1_train["train_process_s1.py"]
        s1_output["model_save/<br/>stage1_checkpoints"]
    end
    
    subgraph "Stage 2 Training"
        s2_config["train_world.yaml<br/>10 robots, circle"]
        s2_train["train_process.py<br/>--con_train"]
        s2_output["model_save/<br/>final_checkpoints"]
    end
    
    subgraph "Evaluation"
        test_configs["test_world.yaml<br/>test_world_lines.yaml<br/>test_world_dyna_obs.yaml"]
        custom_test["policy_test.py"]
        pretrain_test["policy_test_pre_train.py"]
        results["Results & Metrics"]
    end
    
    s1_config --> s1_train
    s1_train --> s1_output
    s1_output --> s2_train
    s2_config --> s2_train
    s2_train --> s2_output
    
    s2_output --> custom_test
    test_configs --> custom_test
    test_configs --> pretrain_test
    custom_test --> results
    pretrain_test --> results
```

The training pipeline supports curriculum learning through progressive complexity increase. Stage 1 uses 4 robots in circle scenarios, while Stage 2 continues training with 10 robots. The `--con_train` flag enables model loading for continued training between stages.

Sources: [README.md:42-67]()

## Technology Stack and Dependencies

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Deep Learning | PyTorch | >= 1.6.0 | Neural network training and inference |
| Environment | OpenAI Gym | - | Standardized RL environment interface |
| Simulation | intelligent-robot-simulator | v2.5 | Physics simulation and rendering |
| Language | Python | >= 3.8 | Core implementation language |
| Algorithm | PPO | Custom | Reinforcement learning algorithm |
| Architecture | RNN Actor-Critic | Custom | Policy network architecture |

The system requires the specific v2.5 branch of the `intelligent-robot-simulator` for compatibility. Installation is automated through the `setup.sh` script, which handles dependency management and environment configuration.

The codebase supports both Ubuntu (18.04, 20.04) and Windows (10, 11) platforms, with GPU acceleration available through the `--use_gpu` training flag.

Sources: [README.md:17-40](), [setup.sh]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [setup.sh](setup.sh)

</details>



This document provides step-by-step instructions for installing, configuring, and running the rl_rvo_nav reinforcement learning system for multi-robot navigation. It covers system prerequisites, installation procedures, directory structure overview, and basic usage examples to help you begin training and testing policies.

For detailed information about the training pipeline, see [Training System](#3). For policy architecture details, see [Policy Architecture](#4). For environment configuration, see [Environment System](#5).

## System Requirements

The rl_rvo_nav system requires specific dependencies and external packages to function properly. The system is built on Python 3.x and uses PyTorch for deep learning operations.

### Hardware Prerequisites

| Component | Requirement | Recommended |
|-----------|------------|-------------|
| CPU | Multi-core processor | 8+ cores for parallel training |
| RAM | 8GB minimum | 16GB+ for complex scenarios |
| Storage | 2GB free space | 10GB+ for model storage and logs |
| GPU | Optional | CUDA-compatible for faster training |

### Software Dependencies

The core dependencies are defined in the package setup configuration:

| Package | Version | Purpose |
|---------|---------|---------|
| `matplotlib` | Latest | Visualization and plotting |
| `numpy` | Latest | Numerical computations |
| `scipy` | Latest | Scientific computing |
| `transforms3d` | Latest | 3D transformations |
| `gym` | 0.20.0 | OpenAI Gym environment interface |
| `Pathlib` | Latest | Path handling utilities |
| `mpi4py` | Latest | Message Passing Interface for distributed training |

Sources: [setup.py:8-16]()

## Installation Process

### Installation Overview

```mermaid
graph TD
    CLONE["Clone Repository<br/>git clone"] --> DEPS["Install Dependencies<br/>setup.sh"]
    DEPS --> MAIN_PKG["Install Main Package<br/>pip install -e ."]
    MAIN_PKG --> GYM_PKG["Install Gym Environment<br/>pip install -e ./gym_env"]
    GYM_PKG --> EXT_SIM["Install External Simulator<br/>intelligent-robot-simulator"]
    EXT_SIM --> VERIFY["Verify Installation<br/>Import Tests"]
    
    VERIFY --> READY["System Ready<br/>for Training/Testing"]
```

Sources: [setup.sh:1-4]()

### Step 1: Repository Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/hanruihua/rl_rvo_nav.git
cd rl_rvo_nav
```

### Step 2: Automated Installation

The system provides an automated installation script that handles package dependencies:

```bash
chmod +x setup.sh
./setup.sh
```

This script performs two critical installation steps:
1. Installs the main `rl_rvo_nav` package in development mode
2. Installs the `gym_env` package containing the multi-robot navigation environment

Sources: [setup.sh:2-3]()

### Step 3: Manual Installation (Alternative)

If you prefer manual installation or need to troubleshoot, you can install packages individually:

```bash
# Install main package
pip install -e .

# Install gym environment package
pip install -e ./gym_env
```

### Step 4: External Simulator Installation

The system depends on the `intelligent-robot-simulator` package (version 2.5) for physics simulation and rendering. Install it according to its documentation:

```bash
# Follow intelligent-robot-simulator installation guide
# This is required for the environment to function properly
```

## Package Structure Overview

### Core Package Architecture

```mermaid
graph TB
    subgraph "rl_rvo_nav Package"
        SETUP["setup.py<br/>Package Configuration"]
        MAIN_PKG["rl_rvo_nav<br/>Main Package Module"]
    end
    
    subgraph "gym_env Package"
        GYM_SETUP["gym_env/setup.py<br/>Environment Package Config"]
        MRNAV["gym_env/mrnav<br/>Multi-robot Navigation Environment"]
        IR_GYM["gym_env/ir_gym<br/>Core Simulation Engine"]
        RVO_SYSTEM["gym_env/reciprocal_vel_obs<br/>RVO Collision Avoidance"]
    end
    
    subgraph "Training Components"
        TRAIN_S1["train_process_s1.py<br/>Stage 1 Training Script"]
        TRAIN_S2["train_process.py<br/>Stage 2 Training Script"]
        MULTI_PPO["multi_ppo<br/>PPO Algorithm Implementation"]
        RNN_AC["rnn_ac<br/>Actor-Critic Policy"]
    end
    
    subgraph "Testing Components"
        POLICY_TEST["policy_test.py<br/>Policy Testing Script"]
        POST_TRAIN["post_train<br/>Evaluation Engine"]
        PRETRAINED["model_save/<br/>Pre-trained Models"]
    end
    
    SETUP --> MAIN_PKG
    GYM_SETUP --> MRNAV
    MRNAV --> IR_GYM
    IR_GYM --> RVO_SYSTEM
    
    TRAIN_S1 --> MULTI_PPO
    TRAIN_S2 --> MULTI_PPO
    MULTI_PPO --> RNN_AC
    MULTI_PPO --> MRNAV
    
    POLICY_TEST --> POST_TRAIN
    POST_TRAIN --> MRNAV
    PRETRAINED --> POST_TRAIN
```

Sources: [setup.py:4-6]()

## Directory Structure

After successful installation, your directory structure should include:

| Directory/File | Purpose |
|----------------|---------|
| `train_process_s1.py` | Stage 1 training script (4 robots) |
| `train_process.py` | Stage 2 training script (10 robots) |
| `policy_test.py` | Policy testing and evaluation |
| `multi_ppo/` | PPO algorithm implementation |
| `rnn_ac/` | RNN-based actor-critic policy |
| `gym_env/` | Gym environment package |
| `model_save/` | Trained model storage |
| `world_config/` | Environment configuration files |
| `setup.py` | Main package configuration |
| `setup.sh` | Installation script |

## Verification

### Import Test

Verify the installation by testing core imports in a Python session:

```python
# Test main package import
import rl_rvo_nav

# Test gym environment registration
import gym
env = gym.make('mrnav-v1')

# Test core components
from multi_ppo import multi_ppo
from rnn_ac import rnn_ac
```

### Environment Test

Test the multi-robot navigation environment:

```python
import gym
import gym_env.mrnav

# Create environment instance
env = gym.make('mrnav-v1')

# Test basic environment operations
observation = env.reset()
action = env.action_space.sample()
next_obs, reward, done, info = env.step(action)

print(f"Observation shape: {observation.shape}")
print(f"Action shape: {action.shape}")
print(f"Environment test successful")
```

## Quick Start Examples

### Running Pre-trained Models

Test the system with provided pre-trained models:

```bash
# Test pre-trained policy
python policy_test.py
```

### Basic Training

Start training with default configurations:

```bash
# Stage 1 training (4 robots)
python train_process_s1.py

# Stage 2 training (10 robots, continued from Stage 1)
python train_process.py
```

## Configuration Files

The system uses YAML configuration files for environment and training setup:

| Configuration File | Purpose |
|-------------------|---------|
| `world_config/train_world.yaml` | Training environment configuration |
| `world_config/test_world.yaml` | Basic testing environment |
| `world_config/test_world_lines.yaml` | Testing with line obstacles |
| `world_config/test_world_dyna_obs.yaml` | Testing with dynamic obstacles |

## Next Steps

After successful installation and verification:

1. **Training**: Begin with the two-stage training process described in [Two-Stage Training Process](#3.1)
2. **Policy Architecture**: Understand the RNN-based policy design in [Policy Architecture](#4)
3. **Environment Configuration**: Customize scenarios using [Environment Configuration](#5.3)
4. **Testing**: Evaluate policies using [Policy Testing and Evaluation](#6)

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| `gym==0.20.0` version conflict | Ensure exact version match in virtual environment |
| `mpi4py` installation fails | Install system MPI libraries first |
| `intelligent-robot-simulator` not found | Follow external simulator installation guide |
| Import errors after installation | Verify both packages installed with `-e` flag |

### Environment Issues

| Issue | Solution |
|-------|----------|
| `mrnav-v1` environment not registered | Ensure `gym_env` package properly installed |
| Simulation rendering errors | Check `intelligent-robot-simulator` installation |
| Configuration file not found | Verify `world_config/` directory exists |

Sources: [setup.py:1-19](), [setup.sh:1-4]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_train/multi_ppo.py](rl_rvo_nav/policy_train/multi_ppo.py)
- [rl_rvo_nav/policy_train/train_process.py](rl_rvo_nav/policy_train/train_process.py)

</details>



The Training System provides the core reinforcement learning infrastructure for training multi-robot navigation policies using Proximal Policy Optimization (PPO). This system implements a progressive two-stage training approach, starting with simpler 4-robot scenarios and advancing to more complex 10-robot environments. The system manages policy networks, experience collection, and model persistence throughout the training process.

For information about the specific policy architecture being trained, see [Policy Architecture](#4). For details about the simulation environment used during training, see [Environment System](#5). For testing trained policies, see [Policy Testing and Evaluation](#6).

## Core Training Architecture

The training system centers around the `multi_ppo` class which orchestrates the entire training process, managing multiple robot experience buffers, policy updates, and model checkpointing.

```mermaid
graph TB
    subgraph "Training Entry Points"
        TP[train_process.py<br/>"Main Training Script"]
        TP_S1[train_process_s1.py<br/>"Stage 1 Training"]
    end
    
    subgraph "Core Training Engine"
        MULTI_PPO[multi_ppo<br/>"Main Training Class"]
        TRAIN_LOOP[training_loop<br/>"Experience Collection"]
        UPDATE[update<br/>"Policy Updates"]
    end
    
    subgraph "Experience Management"
        PPO_BUF[multi_PPObuf<br/>"Per-robot Buffer"]
        STORE[store<br/>"Experience Storage"]
        FINISH_PATH[finish_path<br/>"GAE Computation"]
        GET[get<br/>"Batch Preparation"]
    end
    
    subgraph "Model Persistence"
        SAVE_MODEL[save_model<br/>"Checkpoint Saving"]
        LOAD_STATE[load_state_dict<br/>"Model Loading"]
        MODEL_SAVE[model_save/<br/>"Storage Directory"]
    end
    
    TP --> MULTI_PPO
    TP_S1 --> MULTI_PPO
    MULTI_PPO --> TRAIN_LOOP
    TRAIN_LOOP --> PPO_BUF
    PPO_BUF --> STORE
    PPO_BUF --> FINISH_PATH
    PPO_BUF --> GET
    MULTI_PPO --> UPDATE
    MULTI_PPO --> SAVE_MODEL
    SAVE_MODEL --> MODEL_SAVE
    LOAD_STATE --> MODEL_SAVE
```

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:96-158](), [rl_rvo_nav/policy_train/train_process.py:1-125]()

## Training Data Flow

The training system follows a structured data flow from environment interaction through experience processing to policy updates.

```mermaid
graph LR
    subgraph "Environment Interaction"
        ENV_RESET[env.reset<br/>"Episode Initialization"]
        AC_STEP[ac.step<br/>"Action Generation"]
        ENV_STEP[env.step_ir<br/>"Environment Step"]
    end
    
    subgraph "Experience Collection"
        BUF_STORE[buf_list[i].store<br/>"Store Transition"]
        FINISH_PATH[buf_list[i].finish_path<br/>"Episode Completion"]
        BUF_GET[buf_list[i].get<br/>"Batch Retrieval"]
    end
    
    subgraph "Policy Updates"
        COMPUTE_LOSS_PI[compute_loss_pi<br/>"Policy Loss"]
        COMPUTE_LOSS_V[compute_loss_v<br/>"Value Loss"]
        PI_OPTIMIZER[pi_optimizer.step<br/>"Policy Update"]
        VF_OPTIMIZER[vf_optimizer.step<br/>"Value Update"]
    end
    
    ENV_RESET --> AC_STEP
    AC_STEP --> ENV_STEP
    ENV_STEP --> BUF_STORE
    BUF_STORE --> FINISH_PATH
    FINISH_PATH --> BUF_GET
    BUF_GET --> COMPUTE_LOSS_PI
    BUF_GET --> COMPUTE_LOSS_V
    COMPUTE_LOSS_PI --> PI_OPTIMIZER
    COMPUTE_LOSS_V --> VF_OPTIMIZER
    PI_OPTIMIZER --> AC_STEP
    VF_OPTIMIZER --> AC_STEP
```

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:159-284](), [rl_rvo_nav/policy_train/multi_ppo.py:285-318]()

## Multi-Robot Buffer Management

The system maintains separate experience buffers for each robot, implementing Generalized Advantage Estimation (GAE) for advantage computation.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `multi_PPObuf` | Per-robot experience storage | `store()`, `finish_path()`, `get()` |
| `discount_cumsum()` | Discounted reward computation | Utility function for GAE |
| GAE Calculation | Advantage estimation | Implemented in `finish_path()` |

The buffer system uses the following key data structures:

- `obs_buf`: Stores observations for each timestep
- `act_buf`: Stores actions taken
- `rew_buf`: Stores rewards received  
- `val_buf`: Stores value function estimates
- `logp_buf`: Stores action log probabilities
- `adv_buf`: Stores computed advantages
- `ret_buf`: Stores returns (targets for value function)

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:36-95](), [rl_rvo_nav/policy_train/multi_ppo.py:18-33]()

## Training Configuration System

The training system uses extensive command-line argument parsing to configure all aspects of the training process:

```mermaid
graph TB
    subgraph "Configuration Categories"
        PAR_ENV[par_env<br/>"Environment Parameters"]
        PAR_POLICY[par_policy<br/>"Policy Architecture"]
        PAR_TRAIN[par_train<br/>"Training Hyperparameters"]
    end
    
    subgraph "Environment Config"
        ENV_NAME[env_name<br/>"mrnav-v1"]
        ROBOT_NUM[robot_number<br/>"4 or 10 robots"]
        NEIGHBORS[neighbors_num<br/>"Local observation"]
        REWARD_PARAM[reward_parameter<br/>"Reward shaping"]
    end
    
    subgraph "Policy Config"
        RNN_DIM[rnn_hidden_dim<br/>"256"]
        HIDDEN_SIZES[hidden_sizes_ac<br/>"(256, 256)"]
        RNN_MODE[rnn_mode<br/>"biGRU"]
    end
    
    subgraph "Training Config"
        PI_LR[pi_lr<br/>"4e-6"]
        EPOCHS[train_epoch<br/>"250"]
        STEPS[steps_per_epoch<br/>"500"]
        CLIP_RATIO[clip_ratio<br/>"0.2"]
    end
    
    PAR_ENV --> ENV_NAME
    PAR_ENV --> ROBOT_NUM  
    PAR_ENV --> NEIGHBORS
    PAR_ENV --> REWARD_PARAM
    
    PAR_POLICY --> RNN_DIM
    PAR_POLICY --> HIDDEN_SIZES
    PAR_POLICY --> RNN_MODE
    
    PAR_TRAIN --> PI_LR
    PAR_TRAIN --> EPOCHS
    PAR_TRAIN --> STEPS
    PAR_TRAIN --> CLIP_RATIO
```

Sources: [rl_rvo_nav/policy_train/train_process.py:23-84]()

## Model Persistence and Continuity

The training system implements comprehensive model saving and loading for training continuity:

- **Checkpoint Format**: Uses PyTorch state dictionaries with optimizer states
- **Model Files**: Saves both complete models (`*.pt`) and checkpoints (`*_check_point_*.pt`)
- **Continued Training**: Supports loading previous models via `con_train` flag
- **Automatic Naming**: Generates unique model directories to prevent overwrites

The `save_model()` method creates two types of files:
1. Complete model file: `{save_name}_{epoch}.pt`
2. Checkpoint file: `{save_name}_check_point_{epoch}.pt` (includes optimizer states)

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:349-364](), [rl_rvo_nav/policy_train/multi_ppo.py:116-121](), [rl_rvo_nav/policy_train/train_process.py:87-96]()

## Distributed Training Support

The system includes optional MPI support for distributed training across multiple processes:

- **MPI Integration**: Uses `mpi4py` for process coordination
- **Model Synchronization**: Broadcasts model state across ranks in each epoch
- **Data Gathering**: Collects experience data from all processes for centralized updates
- **Rank-based Execution**: Only rank 0 performs model updates and logging

The distributed training flow synchronizes model parameters at the start of each epoch and gathers experience data for centralized policy updates.

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:153-158](), [rl_rvo_nav/policy_train/multi_ppo.py:168-272]()

---

# Page: Two-Stage Training Process

# Two-Stage Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_train/train_process_s1.py](rl_rvo_nav/policy_train/train_process_s1.py)
- [rl_rvo_nav/policy_train/train_process_s2.py](rl_rvo_nav/policy_train/train_process_s2.py)

</details>



This document covers the progressive two-stage training methodology implemented in the rl_rvo_nav system, where models are first trained on simpler 4-robot scenarios and then advanced to more complex 10-robot environments. For details about the underlying PPO algorithm implementation, see [PPO Algorithm Implementation](#3.2). For information about training world configurations, see [Training Configuration](#3.3).

## Overview

The two-stage training process implements a curriculum learning approach where reinforcement learning agents are progressively exposed to increasing complexity. The system first trains policies on manageable 4-robot scenarios, then transfers the learned knowledge to handle more challenging 10-robot environments.

```mermaid
graph TB
    subgraph "Stage 1 Training"
        S1_FILE["train_process_s1.py"]
        S1_CONFIG["4 robots<br/>250 epochs<br/>Fresh start"]
        S1_MODEL["r4_0_check_point_250.pt"]
    end
    
    subgraph "Stage 2 Training"  
        S2_FILE["train_process_s2.py"]
        S2_CONFIG["10 robots<br/>2000 epochs<br/>Continued training"]
        S2_MODEL["r10_0_check_point_2000.pt"]
    end
    
    subgraph "Shared Components"
        PPO["multi_ppo"]
        POLICY["rnn_ac"]
        ENV["mrnav-v1"]
    end
    
    S1_FILE --> S1_CONFIG
    S1_CONFIG --> PPO
    PPO --> POLICY
    PPO --> ENV
    PPO --> S1_MODEL
    
    S1_MODEL --> S2_FILE
    S2_FILE --> S2_CONFIG  
    S2_CONFIG --> PPO
    S2_MODEL
```

**Two-Stage Training Flow**

Sources: [rl_rvo_nav/policy_train/train_process_s1.py:1-125](), [rl_rvo_nav/policy_train/train_process_s2.py:1-125]()

## Stage 1 Training Implementation

Stage 1 training is implemented in `train_process_s1.py` and focuses on establishing fundamental navigation behaviors with a reduced number of robots. The key parameters are configured for initial learning with manageable complexity.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `robot_number` | 4 | Simplified multi-agent scenario |
| `train_epoch` | 250 | Initial training duration |
| `con_train` | False | Fresh training start |
| `load_name` | Default checkpoint | No pre-trained model loading |

The argument parsing for Stage 1 uses minimal overrides: `['--train_epoch', '250', '--use_gpu']` [rl_rvo_nav/policy_train/train_process_s1.py:85]().

```mermaid
graph LR
    subgraph "Stage 1 Components"
        ARGS_S1["args.parse_args()<br/>250 epochs, 4 robots"]
        ENV_S1["gym.make('mrnav-v1')<br/>robot_number=4"]
        POLICY_S1["rnn_ac()<br/>Fresh policy"]
        PPO_S1["multi_ppo()<br/>con_train=False"]
        SAVE_S1["model_save/r4_0/"]
    end
    
    ARGS_S1 --> ENV_S1
    ARGS_S1 --> POLICY_S1
    ENV_S1 --> PPO_S1
    POLICY_S1 --> PPO_S1
    PPO_S1 --> SAVE_S1
```

**Stage 1 Training Components and Data Flow**

The model saving logic creates incrementally named directories to avoid conflicts [rl_rvo_nav/policy_train/train_process_s1.py:87-94]():

```python
model_path_check = args.save_path + args.save_name + str(args.robot_number) + '_{}'
model_name_check = args.save_name + str(args.robot_number) +  '_{}'
while os.path.isdir(model_path_check.format(counter)):
    counter+=1
```

Sources: [rl_rvo_nav/policy_train/train_process_s1.py:25-85](), [rl_rvo_nav/policy_train/train_process_s1.py:87-94]()

## Stage 2 Training Implementation

Stage 2 training in `train_process_s2.py` implements continued training with increased complexity. The system loads the Stage 1 checkpoint and adapts to a 10-robot environment with extended training duration.

| Parameter | Stage 1 Value | Stage 2 Value | Change |
|-----------|---------------|---------------|--------|
| `robot_number` | 4 | 10 | +150% complexity |
| `train_epoch` | 250 | 2000 | +700% training time |
| `con_train` | False | True | Continued learning |
| `load_name` | N/A | `r4_0/r4_0_check_point_250.pt` | Stage 1 checkpoint |

The Stage 2 argument parsing explicitly configures the transition: `['--train_epoch', '2000', '--robot_number', '10', '--load_name', 'r4_0/r4_0_check_point_250.pt', '--con_train', '--use_gpu']` [rl_rvo_nav/policy_train/train_process_s2.py:85]().

```mermaid
graph LR
    subgraph "Stage 2 Components"
        CHECKPOINT["r4_0_check_point_250.pt"]
        ARGS_S2["args.parse_args()<br/>2000 epochs, 10 robots<br/>con_train=True"]
        ENV_S2["gym.make('mrnav-v1')<br/>robot_number=10"]
        POLICY_S2["rnn_ac()<br/>Loaded from checkpoint"]
        PPO_S2["multi_ppo()<br/>con_train=True"]
        SAVE_S2["model_save/r10_0/"]
    end
    
    CHECKPOINT --> POLICY_S2
    ARGS_S2 --> ENV_S2
    ARGS_S2 --> POLICY_S2
    ENV_S2 --> PPO_S2
    POLICY_S2 --> PPO_S2
    PPO_S2 --> SAVE_S2
```

**Stage 2 Training Components with Checkpoint Loading**

Sources: [rl_rvo_nav/policy_train/train_process_s2.py:85](), [rl_rvo_nav/policy_train/train_process_s2.py:96]()

## Model Continuity and Configuration Management

Both training stages utilize identical infrastructure with parameter variations. The `multi_ppo` class handles checkpoint loading through the `load_fname` parameter, while the `con_train` flag enables continued training mode.

```mermaid
graph TB
    subgraph "Configuration Persistence"
        ARGS_PICKLE["args object<br/>pickle format"]
        ARGS_TXT["args object<br/>text format"]  
        WORLD_YAML["train_world.yaml<br/>copied to model directory"]
    end
    
    subgraph "Model Persistence"
        CHECKPOINT["*.pt checkpoint files"]
        MODEL_DIR["model_save/r{N}_{counter}/"]
    end
    
    subgraph "Training Process"
        TRAIN_LOOP["ppo.training_loop()"]
    end
    
    ARGS_PICKLE --> MODEL_DIR
    ARGS_TXT --> MODEL_DIR
    WORLD_YAML --> MODEL_DIR
    CHECKPOINT --> MODEL_DIR
    MODEL_DIR --> TRAIN_LOOP
```

**Configuration and Model Persistence Architecture**

The system preserves complete training context through multiple mechanisms:

1. **Parameter Serialization**: Arguments are saved in both pickle and text formats [rl_rvo_nav/policy_train/train_process_s1.py:112-118]()
2. **World Configuration**: The training world YAML is copied to the model directory [rl_rvo_nav/policy_train/train_process_s1.py:120]()
3. **Incremental Naming**: Models use counter-based naming to prevent overwrites [rl_rvo_nav/policy_train/train_process_s1.py:88-94]()

The checkpoint loading mechanism in Stage 2 uses the `load_fname` variable: `load_fname = args.load_path + args.load_name` [rl_rvo_nav/policy_train/train_process_s2.py:96](), which resolves to the Stage 1 checkpoint path.

Sources: [rl_rvo_nav/policy_train/train_process_s1.py:108-121](), [rl_rvo_nav/policy_train/train_process_s2.py:96](), [rl_rvo_nav/policy_train/train_process_s1.py:88-94]()

## Training Pipeline Execution

Both training stages follow identical execution patterns but with different parameterization. The core training loop is handled by the `multi_ppo.training_loop()` method [rl_rvo_nav/policy_train/train_process_s1.py:123]().

```mermaid
graph TD
    subgraph "Shared Training Infrastructure"
        ENV_CREATION["gym.make() with parameters"]
        TEST_ENV["Separate test environment"]
        POLICY_INIT["rnn_ac policy initialization"]
        PPO_INIT["multi_ppo algorithm setup"]
        CONFIG_SAVE["Configuration persistence"]
        TRAINING_LOOP["ppo.training_loop()"]
    end
    
    subgraph "Stage-Specific Parameters"
        S1_PARAMS["Stage 1:<br/>4 robots, 250 epochs<br/>Fresh start"]
        S2_PARAMS["Stage 2:<br/>10 robots, 2000 epochs<br/>Checkpoint loading"]
    end
    
    S1_PARAMS --> ENV_CREATION
    S2_PARAMS --> ENV_CREATION
    ENV_CREATION --> TEST_ENV
    ENV_CREATION --> POLICY_INIT
    POLICY_INIT --> PPO_INIT
    PPO_INIT --> CONFIG_SAVE
    CONFIG_SAVE --> TRAINING_LOOP
```

**Unified Training Pipeline with Stage-Specific Configuration**

The environment creation uses identical calls to `gym.make()` with the `mrnav-v1` environment [rl_rvo_nav/policy_train/train_process_s1.py:98](), but the `robot_number` parameter differentiates the complexity level between stages.

Sources: [rl_rvo_nav/policy_train/train_process_s1.py:98-106](), [rl_rvo_nav/policy_train/train_process_s1.py:123](), [rl_rvo_nav/policy_train/train_process_s2.py:98-106]()

---

# Page: PPO Algorithm Implementation

# PPO Algorithm Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_train/multi_ppo.py](rl_rvo_nav/policy_train/multi_ppo.py)

</details>



This document provides a detailed technical overview of the Proximal Policy Optimization (PPO) algorithm implementation in the rl_rvo_nav system. The implementation supports multi-agent training scenarios with distributed computing capabilities and specialized buffer management for multi-robot navigation tasks.

For information about the overall training pipeline and two-stage approach, see [Two-Stage Training Process](#3.1). For details about policy architecture used with this PPO implementation, see [Policy Architecture](#4).

## PPO Implementation Architecture

The PPO algorithm is implemented through two primary classes that handle experience collection and policy optimization for multi-agent scenarios.

```mermaid
graph TB
    subgraph "PPO Core Classes"
        multi_ppo["multi_ppo<br/>Main Training Algorithm"]
        multi_PPObuf["multi_PPObuf<br/>Experience Buffer"]
    end
    
    subgraph "Training Components"
        training_loop["training_loop()<br/>Main Training Loop"]
        update["update()<br/>Policy Updates"]
        compute_loss_pi["compute_loss_pi()<br/>Policy Loss"]
        compute_loss_v["compute_loss_v()<br/>Value Loss"]
    end
    
    subgraph "Support Functions"
        discount_cumsum["discount_cumsum()<br/>GAE Computation"]
        combined_shape["combined_shape()<br/>Buffer Dimensions"]
        save_model["save_model()<br/>Checkpoint Saving"]
    end
    
    subgraph "External Dependencies"
        Adam["torch.optim.Adam<br/>Optimizers"]
        post_train["post_train<br/>Policy Testing"]
        MPI["mpi4py.MPI<br/>Distributed Training"]
    end
    
    multi_ppo --> training_loop
    multi_ppo --> update
    multi_ppo --> multi_PPObuf
    training_loop --> multi_PPObuf
    update --> compute_loss_pi
    update --> compute_loss_v
    multi_PPObuf --> discount_cumsum
    multi_PPObuf --> combined_shape
    multi_ppo --> save_model
    multi_ppo --> Adam
    multi_ppo --> post_train
    multi_ppo --> MPI
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:1-370]()

## Experience Buffer System

The `multi_PPObuf` class implements a specialized experience replay buffer designed for multi-agent PPO training with Generalized Advantage Estimation (GAE).

### Buffer Structure and Storage

```mermaid
graph LR
    subgraph "Buffer Components"
        obs_buf["obs_buf<br/>Observation Buffer"]
        act_buf["act_buf<br/>Action Buffer"]
        rew_buf["rew_buf<br/>Reward Buffer"]
        val_buf["val_buf<br/>Value Buffer"]
        logp_buf["logp_buf<br/>Log Probability Buffer"]
        adv_buf["adv_buf<br/>Advantage Buffer"]
        ret_buf["ret_buf<br/>Return Buffer"]
    end
    
    subgraph "Buffer Operations"
        store["store()<br/>Add Experience"]
        finish_path["finish_path()<br/>Compute GAE"]
        get["get()<br/>Retrieve Batch"]
        complete["complete()<br/>Reset Buffer"]
    end
    
    store --> obs_buf
    store --> act_buf
    store --> rew_buf
    store --> val_buf
    store --> logp_buf
    
    finish_path --> adv_buf
    finish_path --> ret_buf
    finish_path --> discount_cumsum
    
    get --> obs_buf
    get --> act_buf
    get --> adv_buf
    get --> ret_buf
    get --> logp_buf
```

The buffer maintains separate storage for each component of the agent-environment interaction:

| Buffer Component | Data Type | Purpose |
|------------------|-----------|---------|
| `obs_buf` | List | Stores observations for each timestep |
| `act_buf` | numpy.ndarray | Stores actions taken by the agent |
| `rew_buf` | numpy.ndarray | Stores immediate rewards received |
| `val_buf` | numpy.ndarray | Stores value function estimates |
| `logp_buf` | numpy.ndarray | Stores log probabilities of actions |
| `adv_buf` | numpy.ndarray | Stores computed advantage values |
| `ret_buf` | numpy.ndarray | Stores discounted returns |

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:36-95]()

### GAE Computation

The buffer implements Generalized Advantage Estimation through the `finish_path()` method, which computes advantages and returns at the end of each episode or trajectory segment:

```mermaid
graph TD
    finish_path["finish_path(last_val)"]
    path_slice["Extract Path Slice<br/>path_start_idx:ptr"]
    rewards["Append last_val to rewards"]
    values["Append last_val to values"]
    deltas["Compute TD Errors<br/>δt = rt + γVt+1 - Vt"]
    gae["Compute GAE<br/>discount_cumsum(deltas, γλ)"]
    returns["Compute Returns<br/>discount_cumsum(rewards, γ)"]
    
    finish_path --> path_slice
    path_slice --> rewards
    path_slice --> values
    rewards --> deltas
    values --> deltas
    deltas --> gae
    rewards --> returns
    gae --> adv_buf
    returns --> ret_buf
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:64-76](), [rl_rvo_nav/policy_train/multi_ppo.py:18-33]()

## Training Loop Implementation

The main training loop in `multi_ppo.training_loop()` orchestrates the entire PPO training process for multiple robots simultaneously.

### Training Loop Flow

```mermaid
graph TD
    start["Initialize: obs_list, ep_ret_list, ep_len_list"]
    epoch_loop["For epoch in range(train_epoch)"]
    mpi_sync["MPI State Synchronization<br/>(if mpi=True)"]
    step_loop["For step in range(steps_per_epoch)"]
    
    subgraph "Step Execution"
        render["Environment Rendering<br/>(if render=True)"]
        policy_step["Policy Forward Pass<br/>ac.step() for each robot"]
        env_step["Environment Step<br/>env.step_ir(actions)"]
        buffer_store["Store Experience<br/>buf_list[i].store()"]
    end
    
    subgraph "Episode Management"
        check_terminal["Check Terminal Conditions<br/>epoch_ended | arrive_all | terminal"]
        reset_env["Environment Reset<br/>env.reset() or env.reset_one()"]
        finish_path["Complete Episode<br/>buf_list[i].finish_path()"]
    end
    
    subgraph "Policy Update"
        get_data["Collect Buffer Data<br/>buf.get() for each robot"]
        mpi_gather["MPI Data Gathering<br/>(if mpi=True)"]
        update_policy["Policy Update<br/>update(data_list)"]
    end
    
    save_checkpoint["Save Model Checkpoint<br/>(if epoch % save_freq == 0)"]
    
    start --> epoch_loop
    epoch_loop --> mpi_sync
    mpi_sync --> step_loop
    step_loop --> render
    render --> policy_step
    policy_step --> env_step
    env_step --> buffer_store
    buffer_store --> check_terminal
    check_terminal --> reset_env
    reset_env --> finish_path
    finish_path --> step_loop
    step_loop --> get_data
    get_data --> mpi_gather
    mpi_gather --> update_policy
    update_policy --> save_checkpoint
    save_checkpoint --> epoch_loop
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:159-283]()

### Multi-Robot Action Processing

The training loop processes actions for each robot individually, converting incremental velocity commands to absolute velocities:

```mermaid
graph LR
    subgraph "Per-Robot Processing"
        obs_i["obs_list[i]<br/>Robot i Observation"]
        policy_forward["ac.step(obs)<br/>Policy Forward Pass"]
        action_inc["a_inc<br/>Incremental Action"]
        current_vel["robot_list[i].vel_omni<br/>Current Velocity"]
        absolute_action["abs_action<br/>= acceler * a_inc + cur_vel"]
    end
    
    obs_i --> policy_forward
    policy_forward --> action_inc
    action_inc --> absolute_action
    current_vel --> absolute_action
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:180-196]()

## Policy and Value Function Updates

The PPO algorithm updates both policy and value function networks through separate optimization procedures with early stopping based on KL divergence.

### Update Process Architecture

```mermaid
graph TD
    update_start["update(data_list)"]
    robot_shuffle["Shuffle Robot Order<br/>np.random.shuffle(randn)"]
    robot_loop["For each robot r in randn"]
    max_check["Check max_update_num limit"]
    
    subgraph "Policy Update"
        pi_loop["For i in range(train_pi_iters)"]
        pi_zero_grad["pi_optimizer.zero_grad()"]
        compute_pi_loss["compute_loss_pi(data)"]
        kl_check["Check KL divergence<br/>kl > target_kl"]
        pi_backward["loss_pi.backward()"]
        pi_step["pi_optimizer.step()"]
    end
    
    subgraph "Value Function Update"
        v_loop["For i in range(train_v_iters)"]
        v_zero_grad["vf_optimizer.zero_grad()"]
        compute_v_loss["compute_loss_v(data)"]
        v_backward["loss_v.backward()"]
        v_step["vf_optimizer.step()"]
    end
    
    update_start --> robot_shuffle
    robot_shuffle --> robot_loop
    robot_loop --> max_check
    max_check --> pi_loop
    pi_loop --> pi_zero_grad
    pi_zero_grad --> compute_pi_loss
    compute_pi_loss --> kl_check
    kl_check --> pi_backward
    pi_backward --> pi_step
    pi_step --> pi_loop
    pi_loop --> v_loop
    v_loop --> v_zero_grad
    v_zero_grad --> compute_v_loss
    compute_v_loss --> v_backward
    v_backward --> v_step
    v_step --> v_loop
    v_loop --> robot_loop
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:285-318]()

### Loss Computation

The PPO implementation uses clipped surrogate objective for policy updates and mean squared error for value function updates:

#### Policy Loss (PPO Clipped Objective)

The policy loss implements the clipped surrogate objective with entropy regularization:

```python
# Key components from compute_loss_pi()
ratio = torch.exp(logp - logp_old)
clip_adv = torch.clamp(ratio, 1-clip_ratio, 1+clip_ratio) * adv
loss_pi = -(torch.min(ratio * adv, clip_adv)).mean()
```

#### Value Function Loss

The value function uses standard mean squared error between predicted and target values:

```python
# From compute_loss_v()
return ((self.ac.v(obs) - ret)**2).mean()
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:320-347]()

## Multi-Agent and Distributed Training

The implementation supports both multi-agent training within a single process and distributed training across multiple MPI processes.

### Multi-Agent Buffer Management

Each robot maintains its own experience buffer, allowing for independent trajectory collection while sharing the same policy network:

```mermaid
graph TB
    subgraph "Buffer Management"
        buf_list["buf_list<br/>List of multi_PPObuf"]
        buf_0["buf_list[0]<br/>Robot 0 Buffer"]
        buf_1["buf_list[1]<br/>Robot 1 Buffer"]
        buf_n["buf_list[n]<br/>Robot n Buffer"]
    end
    
    subgraph "Data Collection"
        robot_0["Robot 0<br/>Experience"]
        robot_1["Robot 1<br/>Experience"]
        robot_n["Robot n<br/>Experience"]
    end
    
    subgraph "Policy Updates"
        data_list["data_list<br/>Combined Experience"]
        update_func["update()<br/>Policy Optimization"]
    end
    
    robot_0 --> buf_0
    robot_1 --> buf_1
    robot_n --> buf_n
    buf_0 --> data_list
    buf_1 --> data_list
    buf_n --> data_list
    data_list --> update_func
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:127](), [rl_rvo_nav/policy_train/multi_ppo.py:264-272]()

### MPI Distributed Training

The system supports distributed training using MPI for parallel data collection across multiple processes:

```mermaid
graph LR
    subgraph "MPI Process 0 (Root)"
        root_ac["Actor-Critic Model"]
        root_update["Model Updates"]
        root_broadcast["Broadcast Updated Model"]
    end
    
    subgraph "MPI Process 1"
        p1_ac["Actor-Critic Copy"]
        p1_data["Local Data Collection"]
        p1_gather["Send Data to Root"]
    end
    
    subgraph "MPI Process N"
        pn_ac["Actor-Critic Copy"]
        pn_data["Local Data Collection"]
        pn_gather["Send Data to Root"]
    end
    
    root_broadcast --> p1_ac
    root_broadcast --> pn_ac
    p1_gather --> root_update
    pn_gather --> root_update
    root_update --> root_broadcast
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:155-158](), [rl_rvo_nav/policy_train/multi_ppo.py:168-170](), [rl_rvo_nav/policy_train/multi_ppo.py:265-271]()

## Model Checkpointing and Evaluation

The PPO implementation includes comprehensive model saving and optional concurrent policy evaluation during training.

### Checkpoint Structure

The `save_model()` method saves both the complete model and training state:

| Checkpoint Component | Content | Purpose |
|---------------------|---------|---------|
| Model File (.pt) | Complete `ac` model | Direct loading for inference |
| Checkpoint File | `model_state`, `pi_optimizer`, `vf_optimizer` | Resume training from exact state |

### Concurrent Evaluation

The system supports concurrent policy evaluation using threading to test model performance without interrupting training:

```mermaid
graph LR
    training_loop["Training Loop"]
    save_freq_check["epoch % save_freq == 0"]
    save_model_call["save_model(epoch)"]
    thread_create["threading.Thread(target=pt.policy_test)"]
    thread_start["thread.start()"]
    continue_training["Continue Training"]
    
    training_loop --> save_freq_check
    save_freq_check --> save_model_call
    save_model_call --> thread_create
    thread_create --> thread_start
    thread_start --> continue_training
    continue_training --> training_loop
```

**Sources:** [rl_rvo_nav/policy_train/multi_ppo.py:349-363](), [rl_rvo_nav/policy_train/multi_ppo.py:244-254]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_train/train_world.yaml](rl_rvo_nav/policy_train/train_world.yaml)

</details>



This document covers the training world configuration system that defines simulation parameters, robot properties, and scenario setup for the reinforcement learning training process. The configuration is primarily defined in YAML files that specify world dimensions, robot characteristics, and environmental constraints used during both stages of the training pipeline.

For information about environment configurations used specifically during testing and evaluation, see [Test Environment Configurations](#6.3). For details about the two-stage training process that uses these configurations, see [Two-Stage Training Process](#3.1).

## Configuration File Structure

The training configuration is centralized in the `train_world.yaml` file, which defines all parameters needed to initialize the training environment. This configuration serves as the primary input for both Stage 1 and Stage 2 training processes.

### Configuration Components Structure

```mermaid
graph TB
    TrainWorldYAML["train_world.yaml<br/>Main Configuration File"]
    
    WorldSection["world:<br/>Environment Dimensions"]
    RobotSection["robots:<br/>Agent Properties"]
    ObstacleSection["obs_lines:<br/>Static Obstacles (Optional)"]
    
    WorldHeight["world_height: 10"]
    WorldWidth["world_width: 10"] 
    StepTime["step_time: 0.1"]
    
    RobotMode["robot_mode: 'diff'"]
    RadiusList["radius_list: [0.2, 0.2]"]
    VelMax["vel_max: [1.5, 1.5]"]
    Square["square: [0, 0, 10, 10]"]
    Circular["circular: [5, 5, 4]"]
    
    TrainWorldYAML --> WorldSection
    TrainWorldYAML --> RobotSection
    TrainWorldYAML --> ObstacleSection
    
    WorldSection --> WorldHeight
    WorldSection --> WorldWidth
    WorldSection --> StepTime
    
    RobotSection --> RobotMode
    RobotSection --> RadiusList
    RobotSection --> VelMax
    RobotSection --> Square
    RobotSection --> Circular
```

Sources: [rl_rvo_nav/policy_train/train_world.yaml:1-18]()

## World Parameters Configuration

The `world` section defines the simulation environment's spatial and temporal characteristics that remain constant throughout training.

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `world_height` | 10 | Defines vertical boundary of simulation space in meters |
| `world_width` | 10 | Defines horizontal boundary of simulation space in meters |
| `step_time` | 0.1 | Simulation timestep in seconds for discrete time updates |

The 10x10 meter workspace provides sufficient space for multi-robot navigation scenarios while maintaining computational efficiency. The 0.1 second timestep balances simulation fidelity with training performance.

Sources: [rl_rvo_nav/policy_train/train_world.yaml:1-4]()

## Robot Configuration Parameters

The `robots` section specifies agent characteristics and positioning constraints used during training initialization and throughout the learning process.

### Robot Physical Properties

| Parameter | Value | Description |
|-----------|--------|-------------|
| `robot_mode` | 'diff' | Specifies differential drive kinematics (vs 'omni' for omnidirectional) |
| `radius_list` | [0.2, 0.2] | Robot radius in meters; first value is default for initialization modes |
| `vel_max` | [1.5, 1.5] | Maximum linear and angular velocities in m/s and rad/s |
| `radius_exp` | 0.1 | Radius expansion factor for collision detection and RVO calculations |

### Robot Positioning Configuration

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `square` | [0, 0, 10, 10] | Rectangular boundary for robot initialization (x_min, y_min, x_max, y_max) |
| `circular` | [5, 5, 4] | Circular region definition (center_x, center_y, radius) for goal positioning |
| `interval` | 1 | Minimum spacing between robots during initialization |

Sources: [rl_rvo_nav/policy_train/train_world.yaml:6-13]()

## Training Scenario Configuration Flow

The configuration parameters flow through the training system to initialize simulation environments and define agent constraints.

### Configuration Usage in Training Pipeline

```mermaid
graph LR
    TrainWorldYAML["train_world.yaml"]
    
    TrainProcessS1["train_process_s1.py<br/>Stage 1 Training"]
    TrainProcess["train_process.py<br/>Stage 2 Training"]
    
    IrGymEnv["ir_gym<br/>Environment Loader"]
    MrnavEnv["mrnav-v1<br/>Gym Environment"]
    
    WorldParams["World Initialization<br/>Boundaries & Physics"]
    RobotParams["Robot Initialization<br/>Agent Properties"]
    
    TrainWorldYAML --> TrainProcessS1
    TrainWorldYAML --> TrainProcess
    
    TrainProcessS1 --> IrGymEnv
    TrainProcess --> IrGymEnv
    
    IrGymEnv --> MrnavEnv
    
    MrnavEnv --> WorldParams
    MrnavEnv --> RobotParams
    
    WorldParams --> SimulationSpace["10x10m Simulation Space<br/>0.1s Timesteps"]
    RobotParams --> DiffDriveAgents["Differential Drive Robots<br/>0.2m radius, 1.5 m/s max"]
```

Sources: [rl_rvo_nav/policy_train/train_world.yaml:1-18]()

## Obstacle Configuration

The configuration supports optional static obstacles through the `obs_lines` section, though this is commented out in the default training configuration.

```yaml
# obs_lines:
#   number: 2
```

When enabled, this section would define linear obstacles within the training environment. The commented state indicates that the default training scenarios focus on multi-robot navigation without static environmental obstacles, allowing the agents to learn fundamental collision avoidance and coordination behaviors.

Sources: [rl_rvo_nav/policy_train/train_world.yaml:15-17]()

## Configuration Parameter Impact on Training

The configuration parameters directly influence the training process characteristics:

- **World size (10x10m)**: Provides adequate space for 4-10 robots while maintaining observable interactions
- **Differential drive mode**: Constrains robot kinematics to realistic ground vehicle dynamics  
- **Robot radius (0.2m)**: Defines collision boundaries and influences RVO calculations
- **Maximum velocity (1.5 m/s)**: Sets action space bounds and affects exploration dynamics
- **Initialization bounds**: Ensure robots start within valid positions while maintaining separation

These parameters remain consistent across both training stages, providing stable learning conditions while the number of robots scales from 4 to 10.

Sources: [rl_rvo_nav/policy_train/train_world.yaml:1-18]()

---

# Page: Policy Architecture

# Policy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy/policy_rnn_ac.py](rl_rvo_nav/policy/policy_rnn_ac.py)

</details>



## Purpose and Scope

This document details the RNN-based actor-critic policy architecture used in the rl_rvo_nav system for multi-robot navigation. The policy handles variable-length sequential observations from neighboring robots and outputs continuous control actions. For training procedures that use this policy, see [Training System](#3). For environment integration details, see [Environment System](#5).

## Architecture Overview

The policy system implements an actor-critic architecture with RNN-based sequence processing to handle multi-agent observations. The core design enables processing of variable-length neighbor information while maintaining a fixed-size robot state representation.

### Core Policy Architecture

```mermaid
graph TB
    subgraph "rnn_ac Policy Class"
        RNNAC["rnn_ac<br/>Main Policy Controller"]
        ACTOR["GaussianActor<br/>π(a|s)"]
        CRITIC["Critic<br/>V(s)"]
        RNN_READER["rnn_Reader<br/>Sequence Processor"]
    end
    
    subgraph "Input Processing"
        ROBOT_STATE["Robot State<br/>[state_dim=5]"]
        MOVING_STATE["Moving State<br/>[variable length]"]
        OBS_INPUT["Combined Observation<br/>[robot_state + moving_state]"]
    end
    
    subgraph "RNN Components"
        RNN_NET["rnn_net<br/>(GRU/LSTM/biGRU)"]
        LAYER_NORM["LayerNorm<br/>Normalization"]
    end
    
    subgraph "Output Networks"
        MLP_ACTOR["Actor MLP<br/>[obs_dim → hidden → act_dim]"]
        MLP_CRITIC["Critic MLP<br/>[obs_dim → hidden → 1]"]
    end
    
    OBS_INPUT --> ROBOT_STATE
    OBS_INPUT --> MOVING_STATE
    
    ROBOT_STATE --> RNN_READER
    MOVING_STATE --> RNN_READER
    
    RNN_READER --> RNN_NET
    RNN_NET --> LAYER_NORM
    LAYER_NORM --> ACTOR
    LAYER_NORM --> CRITIC
    
    ACTOR --> MLP_ACTOR
    CRITIC --> MLP_CRITIC
    
    RNNAC --> ACTOR
    RNNAC --> CRITIC
    RNNAC --> RNN_READER
```

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:30-53]()

## Core Components

### Main Policy Class (`rnn_ac`)

The `rnn_ac` class serves as the primary interface for the policy architecture, coordinating between actor and critic networks through shared RNN processing.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `state_dim` | 5 | Fixed robot state dimension |
| `rnn_input_dim` | 4 | Moving neighbor state dimension |
| `rnn_hidden_dim` | 64 | RNN hidden layer size |
| `hidden_sizes_ac` | (256, 256) | Actor network layer sizes |
| `hidden_sizes_v` | (16, 16) | Critic network layer sizes |
| `rnn_mode` | 'GRU' | RNN type: GRU/LSTM/biGRU |

The class provides two main inference methods:
- `step()`: Returns action, value, and log probability for training
- `act()`: Returns only action for evaluation

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:30-71]()

### Sequence Processing (`rnn_Reader`)

The `rnn_Reader` class handles the core challenge of processing variable-length neighbor observations through RNN networks.

```mermaid
graph LR
    subgraph "Input Structure"
        RS["robot_state<br/>[state_dim]"]
        MS["moving_state<br/>[mov_len × input_dim]"]
    end
    
    subgraph "RNN Processing"
        RESHAPE["Reshape<br/>[1, mov_len, input_dim]"]
        RNN["RNN Network<br/>(GRU/LSTM/biGRU)"]
        SQUEEZE["Squeeze Hidden<br/>[hidden_dim]"]
    end
    
    subgraph "Output Formation"
        CONCAT["Concatenate<br/>[state_dim + hidden_dim]"]
        LN["LayerNorm<br/>Normalization"]
        OUTPUT["Processed Observation<br/>[obs_dim]"]
    end
    
    MS --> RESHAPE
    RESHAPE --> RNN
    RNN --> SQUEEZE
    
    RS --> CONCAT
    SQUEEZE --> CONCAT
    CONCAT --> LN
    LN --> OUTPUT
```

The `rnn_Reader` supports both single observation processing (`obs_rnn`) and batch processing (`obs_rnn_list`) with sequence packing for efficient computation.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:73-166]()

### Actor Network (`GaussianActor`)

The actor network implements a continuous action policy using a Gaussian distribution with learnable standard deviation.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Mean Network | `mlp` layers with tanh output | Action mean prediction |
| Log Standard Deviation | Learnable parameter | Action exploration control |
| Distribution | `Normal(mu, std)` | Gaussian action sampling |

The actor processes RNN output through MLP layers to produce action means, while maintaining separate learnable log standard deviations for exploration.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:189-227]()

### Critic Network (`Critic`)

The critic network estimates state values for the actor-critic algorithm, sharing the RNN processing with the actor but using separate MLP layers.

```mermaid
graph TB
    subgraph "Shared Processing"
        OBS["Observation Input"]
        RNN_PROC["rnn_reader.obs_rnn()"]
        PROCESSED["Processed Features<br/>[obs_dim]"]
    end
    
    subgraph "Value Network"
        MLP_V["Value MLP<br/>[obs_dim → hidden → 1]"]
        SQUEEZE["Squeeze Output<br/>Scalar Value"]
        VALUE["V(s)"]
    end
    
    OBS --> RNN_PROC
    RNN_PROC --> PROCESSED
    PROCESSED --> MLP_V
    MLP_V --> SQUEEZE
    SQUEEZE --> VALUE
```

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:230-250]()

## Neural Network Architecture Details

### RNN Layer Configuration

The system supports three RNN architectures:

| RNN Mode | Implementation | Hidden Processing |
|----------|---------------|------------------|
| `GRU` | `nn.GRU(input_dim, hidden_dim)` | Direct use of final hidden state |
| `LSTM` | `nn.LSTM(input_dim, hidden_dim)` | Uses hidden state, ignores cell state |
| `biGRU` | `nn.GRU(bidirectional=True)` | Sums forward and backward hidden states |

All RNN modes output to the same `hidden_dim` size, ensuring compatibility with downstream networks.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:80-122]()

### MLP Helper Functions

The architecture uses two MLP construction utilities:

- `mlp()`: Standard sequential layers with configurable activation functions
- `mlp3()`: Alternative with dropout layers for regularization (currently unused)

Both functions support flexible layer sizing and activation configuration.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:9-28]()

## Data Flow and Processing

### Single Observation Processing

```mermaid
graph TD
    subgraph "Input Observation"
        FULL_OBS["obs[state_dim + mov_len×input_dim]"]
        SPLIT["Split Observation"]
        ROBOT["robot_state[state_dim]"]
        MOVING["moving_state[mov_len×input_dim]"]
    end
    
    subgraph "RNN Processing"
        RESHAPE["reshape(1, mov_len, input_dim)"]
        RNN_FORWARD["RNN Forward Pass"]
        HIDDEN["Extract Hidden State"]
    end
    
    subgraph "Feature Combination"
        CONCAT["cat(robot_state, hidden)"]
        NORM["LayerNorm"]
        FEATURES["features[obs_dim]"]
    end
    
    subgraph "Policy Output"
        ACTOR_NET["Actor MLP"]
        CRITIC_NET["Critic MLP"]
        ACTION["Action Distribution"]
        VALUE["State Value"]
    end
    
    FULL_OBS --> SPLIT
    SPLIT --> ROBOT
    SPLIT --> MOVING
    
    MOVING --> RESHAPE
    RESHAPE --> RNN_FORWARD
    RNN_FORWARD --> HIDDEN
    
    ROBOT --> CONCAT
    HIDDEN --> CONCAT
    CONCAT --> NORM
    NORM --> FEATURES
    
    FEATURES --> ACTOR_NET
    FEATURES --> CRITIC_NET
    ACTOR_NET --> ACTION
    CRITIC_NET --> VALUE
```

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:100-126]()

### Batch Processing with Sequence Packing

For training efficiency, the system supports batch processing with variable-length sequences using PyTorch's sequence packing utilities:

1. **Padding**: Variable-length sequences are padded to uniform length
2. **Packing**: Sequences are packed to avoid computation on padding tokens  
3. **RNN Processing**: Packed sequences processed efficiently through RNN
4. **Unpacking**: Hidden states extracted and combined with robot states

This approach enables efficient training on batches with varying numbers of neighbors per robot.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:128-166]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_env/gym_env/envs/mrnav.py](gym_env/gym_env/envs/mrnav.py)
- [gym_env/readme.md](gym_env/readme.md)

</details>



## Purpose and Scope

The Environment System provides the multi-robot navigation simulation environment for reinforcement learning training and evaluation. It implements a Gym-compatible interface that wraps the intelligent-robot-simulator v2.5, integrating RVO-based collision avoidance rewards and supporting various world configurations for different training scenarios.

For detailed Gym implementation specifics, see [Gym Environment Implementation](#5.1). For RVO collision avoidance mechanics, see [RVO Collision Avoidance](#5.2). For world configuration options, see [Environment Configuration](#5.3).

## Architecture Overview

The Environment System follows a layered architecture where the `mrnav` class provides the standard Gym interface, while `ir_gym` handles the core simulation logic and RVO integration.

### Environment System Architecture

```mermaid
graph TB
    subgraph "Gym Interface Layer"
        mrnav["mrnav<br/>Gym.Env Wrapper"]
    end
    
    subgraph "Core Simulation Layer" 
        ir_gym["ir_gym<br/>Core Environment Engine"]
        rvo_inter["rvo_inter<br/>RVO Integration"]
        rvo_base["reciprocal_vel_obs<br/>RVO Algorithm"]
    end
    
    subgraph "External Dependencies"
        intelligent_robot_simulator["intelligent-robot-simulator<br/>Physics & Rendering"]
        gym["OpenAI Gym<br/>Standard Interface"]
    end
    
    subgraph "Configuration System"
        world_configs["World Configuration Files<br/>YAML-based Setup"]
    end
    
    mrnav --> ir_gym
    ir_gym --> rvo_inter
    rvo_inter --> rvo_base
    ir_gym --> intelligent_robot_simulator
    mrnav --> gym
    world_configs --> ir_gym
    
    mrnav --> |"Standard Gym API"| training_evaluation["Training & Evaluation Systems"]
```

Sources: [gym_env/gym_env/envs/mrnav.py:1-46](), [gym_env/readme.md:1-24]()

## Core Components

### mrnav Gym Wrapper

The `mrnav` class serves as the primary Gym environment interface, implementing the standard `gym.Env` methods while delegating simulation logic to the underlying `ir_gym` engine.

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__` | Initialize environment | `world_name`, `neighbors_region`, `neighbors_num` |
| `step_ir` | Execute environment step | `action`, `vel_type`, `stop` |
| `reset` | Reset environment state | `mode`, `circular`, `square`, `interval` |
| `render` | Visualize environment | `mode`, `save`, `path` |

The initialization process configures key environment parameters:

```python
def __init__(self, world_name=None, neighbors_region=5, neighbors_num=10, **kwargs):
    self.ir_gym = ir_gym(world_name, neighbors_region, neighbors_num, **kwargs)
    self.observation_space = self.ir_gym.observation_space
    self.action_space = self.ir_gym.action_space
```

Sources: [gym_env/gym_env/envs/mrnav.py:4-16]()

### ir_gym Integration

The `mrnav` wrapper delegates core simulation functionality to the `ir_gym` engine, which handles robot physics, obstacle dynamics, and environment state management. The integration maintains the Gym interface while providing access to RVO-specific features.

### RVO Reward System Integration

The environment integrates RVO-based collision avoidance through a dual reward system that combines movement rewards with RVO-shaped rewards:

```python
def step_ir(self, action, vel_type='omni', stop=True, **kwargs):
    rvo_reward_list = self.ir_gym.rvo_reward_list_cal(action)
    self.ir_gym.robot_step(action, vel_type=vel_type, stop=stop)
    self.ir_gym.obs_cirs_step()
    obs_list, mov_reward, done_list, info_list = self.ir_gym.obs_move_reward_list(action, **kwargs)
    
    reward_list = [x+y for x, y in zip(rvo_reward_list, mov_reward)]
    return obs_list, reward_list, done_list, info_list
```

Sources: [gym_env/gym_env/envs/mrnav.py:18-30]()

## Environment Features

### Multi-Robot State Management

The environment supports configurable numbers of robots with neighbor-based observation systems:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `neighbors_region` | 5 | Detection radius for neighboring robots |
| `neighbors_num` | 10 | Maximum number of neighbors to observe |
| `circular` | [5, 5, 4] | Circular initialization parameters |
| `square` | [0, 0, 10, 10] | Square boundary parameters |
| `interval` | 1 | Reset interval configuration |

### Rendering and Visualization

The environment provides comprehensive visualization capabilities through the `render` method:

- Real-time visualization with configurable update rates
- Optional figure saving for result analysis  
- Integration with the intelligent-robot-simulator rendering engine

```python
def render(self, mode='human', save=False, path=None, i=0, **kwargs):
    self.ir_gym.render(0.01, **kwargs)
    if save:
        self.ir_gym.save_fig(path, i)
```

Sources: [gym_env/gym_env/envs/mrnav.py:32-36]()

### Reset Mechanisms

The environment supports flexible reset configurations for different training scenarios:

- Global environment reset with configurable initialization modes
- Individual robot reset capabilities for selective resets
- Support for circular and square initialization patterns

Sources: [gym_env/gym_env/envs/mrnav.py:38-44]()

## Environment Data Flow

### Step Execution Process

```mermaid
flowchart TD
    action_input["Action Input<br/>List of Robot Actions"]
    rvo_calculation["rvo_reward_list_cal()<br/>Calculate RVO Rewards"]
    robot_step["robot_step()<br/>Execute Robot Actions"]
    obs_step["obs_cirs_step()<br/>Update Dynamic Obstacles"]
    obs_reward["obs_move_reward_list()<br/>Calculate Movement Rewards"]
    combine_rewards["Combine Rewards<br/>RVO + Movement"]
    return_step["Return Step Results<br/>obs_list, reward_list, done_list, info_list"]
    
    action_input --> rvo_calculation
    action_input --> robot_step
    robot_step --> obs_step
    obs_step --> obs_reward
    rvo_calculation --> combine_rewards
    obs_reward --> combine_rewards
    combine_rewards --> return_step
```

Sources: [gym_env/gym_env/envs/mrnav.py:18-30]()

The Environment System provides a robust foundation for multi-robot navigation research, combining standard Gym interfaces with specialized RVO-based collision avoidance and comprehensive simulation capabilities through the intelligent-robot-simulator integration.

---

# Page: Gym Environment Implementation

# Gym Environment Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_env/gym_env/envs/mrnav.py](gym_env/gym_env/envs/mrnav.py)
- [gym_env/gym_env_test.py](gym_env/gym_env_test.py)
- [gym_env/gym_test_world.yaml](gym_env/gym_test_world.yaml)

</details>



This document covers the technical implementation of the `mrnav` Gym environment wrapper, which provides a standard OpenAI Gym interface for multi-robot navigation with RVO-based collision avoidance. The `mrnav` class serves as the primary interface between reinforcement learning training algorithms and the underlying `ir_gym` simulation engine.

For information about the RVO collision avoidance algorithms integrated into this environment, see [RVO Collision Avoidance](#5.2). For environment configuration details, see [Environment Configuration](#5.3).

## Environment Class Structure

The `mrnav` class inherits from `gym.Env` and wraps the `ir_gym` simulation engine to provide standard Gym API compliance while adding multi-robot specific functionality.

### Class Architecture

```mermaid
classDiagram
    class gym_Env {
        +observation_space
        +action_space
        +step()
        +reset() 
        +render()
    }
    
    class mrnav {
        +ir_gym: ir_gym
        +neighbors_region: int
        +circular: list
        +square: list
        +interval: int
        +step_ir(action, vel_type, stop)
        +reset(mode)
        +reset_one(id)
        +render(mode, save, path, i)
        +show()
    }
    
    class ir_gym {
        +observation_space
        +action_space
        +rvo_reward_list_cal(action)
        +robot_step(action, vel_type, stop)
        +obs_cirs_step()
        +obs_move_reward_list(action)
        +render()
        +env_reset()
        +components
    }
    
    gym_Env <|-- mrnav
    mrnav --> ir_gym : "wraps"
```

**Sources:** [gym_env/gym_env/envs/mrnav.py:1-46]()

## Environment Initialization

The `mrnav` environment is initialized with configuration parameters that define the simulation world, robot behavior, and neighbor detection settings.

### Initialization Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `world_name` | str | YAML configuration file name | None |
| `neighbors_region` | int | Detection radius for neighboring robots | 5 |
| `neighbors_num` | int | Maximum number of neighbors to track | 10 |
| `circle` | list | Circular initialization area [x, y, radius] | [5, 5, 4] |
| `square` | list | Square initialization area [x1, y1, x2, y2] | [0, 0, 10, 10] |
| `interval` | int | Spacing interval for robot placement | 1 |

The constructor delegates observation and action space definitions to the underlying `ir_gym` instance:

```python
self.observation_space = self.ir_gym.observation_space
self.action_space = self.ir_gym.action_space
```

**Sources:** [gym_env/gym_env/envs/mrnav.py:5-16]()

## Gym API Implementation

### Step Function

The `step_ir` method implements the core simulation step, combining RVO-based collision avoidance rewards with movement-based rewards.

```mermaid
flowchart TD
    A["step_ir(action, vel_type, stop)"] --> B["Convert single action to list"]
    B --> C["ir_gym.rvo_reward_list_cal(action)"]
    C --> D["ir_gym.robot_step(action, vel_type, stop)"]
    D --> E["ir_gym.obs_cirs_step()"]
    E --> F["ir_gym.obs_move_reward_list(action)"]
    F --> G["Combine RVO and movement rewards"]
    G --> H["Return obs_list, reward_list, done_list, info_list"]
```

The reward combination logic merges RVO collision avoidance rewards with movement progression rewards:

```python
reward_list = [x+y for x, y in zip(rvo_reward_list, mov_reward)]
```

**Sources:** [gym_env/gym_env/envs/mrnav.py:18-30]()

### Reset Functionality

The environment provides two reset mechanisms:

#### Full Environment Reset

The `reset` method reinitializes all robots using configured initialization areas:

```python
def reset(self, mode=0, **kwargs):
    return self.ir_gym.env_reset(mode, circular=self.circular, square=self.square, interval=self.interval, **kwargs)
```

#### Individual Robot Reset

The `reset_one` method allows resetting individual robots without affecting others, crucial for continuous multi-agent training:

```python
def reset_one(self, id):
    self.ir_gym.components['robots'].robot_reset(id)
```

**Sources:** [gym_env/gym_env/envs/mrnav.py:38-43]()

### Rendering System

The `render` method provides visualization capabilities with optional image saving:

```python
def render(self, mode='human', save=False, path=None, i=0, **kwargs):
    self.ir_gym.render(0.01, **kwargs)
    if save:
        self.ir_gym.save_fig(path, i)
```

**Sources:** [gym_env/gym_env/envs/mrnav.py:32-36]()

## Integration with ir_gym

The `mrnav` wrapper delegates core simulation functionality to the `ir_gym` engine while providing additional multi-robot navigation specific features.

### Data Flow Architecture

```mermaid
flowchart LR
    A["RL Agent"] --> B["mrnav.step_ir()"]
    B --> C["ir_gym.rvo_reward_list_cal()"]
    B --> D["ir_gym.robot_step()"]
    B --> E["ir_gym.obs_cirs_step()"]
    B --> F["ir_gym.obs_move_reward_list()"]
    
    C --> G["RVO Rewards"]
    F --> H["Movement Rewards + Observations"]
    
    G --> I["Combined Rewards"]
    H --> I
    H --> J["Observations"]
    
    I --> K["Return to RL Agent"]
    J --> K
    
    subgraph "ir_gym Engine"
        C
        D
        E
        F
    end
```

**Sources:** [gym_env/gym_env/envs/mrnav.py:23-30]()

## Usage Example

The environment is typically instantiated and used as follows:

```python
import gym
import gym_env

env = gym.make('mrnav-v1', 
               world_name='gym_test_world.yaml', 
               robot_number=10, 
               robot_init_mode=3, 
               random_bear=True)

env.reset()

for i in range(300):
    vel_list = env.ir_gym.cal_des_omni_list()
    obs_list, reward_list, done_list, info_list = env.step_ir(vel_list, vel_type='omni')
    
    # Reset individual robots that reached their goals
    id_list = [id for id, done in enumerate(done_list) if done == True]
    for id in id_list: 
        env.reset_one(id)
    
    env.render()
```

**Sources:** [gym_env/gym_env_test.py:1-22]()

## Key Features

### Multi-Robot Support
- Individual robot reset capability via `reset_one`
- Neighbor detection with configurable region and count limits
- Support for both omnidirectional and differential drive robots

### Reward Integration
- Combines RVO collision avoidance rewards with movement progression rewards
- Supports configurable reward weighting and scaling

### Flexible Initialization
- Multiple initialization modes (circular, square, random)
- Configurable robot spacing and placement strategies

### Simulation Integration
- Direct access to underlying `ir_gym` simulation engine
- Support for dynamic obstacle environments
- Real-time visualization and image capture capabilities

**Sources:** [gym_env/gym_env/envs/mrnav.py:1-46](), [gym_env/gym_env_test.py:1-25]()

---

# Page: RVO Collision Avoidance

# RVO Collision Avoidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_env/gym_env/envs/ir_gym.py](gym_env/gym_env/envs/ir_gym.py)
- [gym_env/gym_env/envs/reciprocal_vel_obs.py](gym_env/gym_env/envs/reciprocal_vel_obs.py)
- [gym_env/gym_env/envs/rvo_inter.py](gym_env/gym_env/envs/rvo_inter.py)

</details>



This document provides a technical overview of the Reciprocal Velocity Obstacles (RVO) collision avoidance system used in the multi-robot navigation environment. The RVO system serves dual purposes: generating collision-free velocity commands for robots and shaping rewards for reinforcement learning training.

For information about the broader environment system integration, see [Gym Environment Implementation](#5.1). For configuration of test scenarios and obstacles, see [Environment Configuration](#5.3).

## System Architecture

The RVO collision avoidance system consists of two main layers: the core RVO algorithm implementation and an RL integration layer that adapts RVO for reinforcement learning applications.

### RVO Core Architecture

```mermaid
graph TB
    subgraph "Core RVO System"
        RVO_BASE[reciprocal_vel_obs<br/>"Core RVO Algorithm"]
        CONFIG_VO[config_vo<br/>"VO Configuration"]
        VEL_CANDIDATE[vel_candidate<br/>"Velocity Sampling"]
        VEL_SELECT[vel_select<br/>"Velocity Selection"]
    end
    
    subgraph "Obstacle Processing"
        CONFIG_VO_CIRCLE[config_vo_circle<br/>"Circular Obstacles"]
        CONFIG_VO_LINE[config_vo_line<br/>"Line Obstacles"]
        PREPROCESS[preprocess<br/>"Neighbor Filtering"]
    end
    
    subgraph "Geometric Utilities"
        CAL_EXP_TIM[cal_exp_tim<br/>"Collision Time"]
        SEGMENT_IN_CIRCLE[segment_in_circle<br/>"Line-Circle Intersection"]
        BETWEEN_VECTOR[between_vector<br/>"Angular Containment"]
    end
    
    RVO_BASE --> CONFIG_VO
    CONFIG_VO --> CONFIG_VO_CIRCLE
    CONFIG_VO --> CONFIG_VO_LINE
    CONFIG_VO --> PREPROCESS
    
    RVO_BASE --> VEL_CANDIDATE
    RVO_BASE --> VEL_SELECT
    
    CONFIG_VO_CIRCLE --> CAL_EXP_TIM
    CONFIG_VO_LINE --> SEGMENT_IN_CIRCLE
    VEL_CANDIDATE --> BETWEEN_VECTOR
```

Sources: [gym_env/gym_env/envs/reciprocal_vel_obs.py:1-367]()

### RL Integration Layer

```mermaid
graph TB
    subgraph "RL Integration Layer"
        RVO_INTER[rvo_inter<br/>"RL-RVO Bridge"]
        CONFIG_VO_INF[config_vo_inf<br/>"Observation Generation"]
        CONFIG_VO_REWARD[config_vo_reward<br/>"Reward Calculation"]
        CONFIG_VO_OBSERVE[config_vo_observe<br/>"State Observation"]
    end
    
    subgraph "Enhanced VO Processing"
        CONFIG_VO_CIRCLE2[config_vo_circle2<br/>"Enhanced Circle VO"]
        CONFIG_VO_LINE2[config_vo_line2<br/>"Enhanced Line VO"]
        POINT2SEGMENT[point2segment<br/>"Distance to Line"]
    end
    
    subgraph "Environment Interface"
        IR_GYM[ir_gym<br/>"Gym Environment"]
        OBS_MOVE_REWARD[obs_move_reward_list<br/>"Batch Processing"]
        RVO_REWARD_CAL[rvo_reward_cal<br/>"Individual Reward"]
    end
    
    RVO_INTER --> CONFIG_VO_INF
    RVO_INTER --> CONFIG_VO_REWARD
    RVO_INTER --> CONFIG_VO_OBSERVE
    
    CONFIG_VO_INF --> CONFIG_VO_CIRCLE2
    CONFIG_VO_INF --> CONFIG_VO_LINE2
    CONFIG_VO_LINE2 --> POINT2SEGMENT
    
    IR_GYM --> RVO_INTER
    IR_GYM --> OBS_MOVE_REWARD
    OBS_MOVE_REWARD --> RVO_REWARD_CAL
```

Sources: [gym_env/gym_env/envs/rvo_inter.py:1-248](), [gym_env/gym_env/envs/ir_gym.py:1-200]()

## Core RVO Algorithm

The `reciprocal_vel_obs` class implements the fundamental RVO algorithm for collision avoidance between moving agents and static obstacles.

### Velocity Obstacle Construction

The system constructs velocity obstacles for three types of entities:

| Obstacle Type | Method | Description |
|---------------|--------|-------------|
| Moving Robots | `config_vo_circle` | Uses RVO, VO, or HRVO modes |
| Static Circles | `config_vo_circle` | Always uses VO mode |
| Line Segments | `config_vo_line` | Constructs cone-shaped VOs |

The velocity obstacle for circular entities is defined by an apex (velocity offset) and two tangent lines forming a cone. For line segments, the VO originates from the origin with tangent lines to the expanded line obstacle.

### Velocity Selection Process

```mermaid
graph LR
    subgraph "Velocity Selection Pipeline"
        CURRENT_VEL[current_velocity<br/>"Robot Current State"]
        VEL_RANGE[velocity_range<br/>"Acceleration Constraints"]
        CANDIDATE_GEN[vel_candidate<br/>"Grid Sampling"]
        
        subgraph "Velocity Classification"
            VO_OUTSIDE[vo_outside<br/>"Collision-Free Velocities"]
            VO_INSIDE[vo_inside<br/>"Violating Velocities"]
        end
        
        subgraph "Selection Strategy"
            MIN_DISTANCE[min_distance<br/>"Closest to Desired"]
            PENALTY_FUNC[penalty<br/>"Time-to-Collision Penalty"]
        end
        
        SELECTED_VEL[selected_velocity<br/>"Final Command"]
    end
    
    CURRENT_VEL --> VEL_RANGE
    VEL_RANGE --> CANDIDATE_GEN
    CANDIDATE_GEN --> VO_OUTSIDE
    CANDIDATE_GEN --> VO_INSIDE
    
    VO_OUTSIDE --> MIN_DISTANCE
    VO_INSIDE --> PENALTY_FUNC
    
    MIN_DISTANCE --> SELECTED_VEL
    PENALTY_FUNC --> SELECTED_VEL
```

Sources: [gym_env/gym_env/envs/reciprocal_vel_obs.py:121-211]()

The algorithm samples velocities within acceleration constraints and classifies them as either outside all velocity obstacles (safe) or inside at least one obstacle (unsafe). Safe velocities are selected based on proximity to the desired velocity, while unsafe velocities are penalized based on expected collision time.

## RL Integration and Reward Shaping

The `rvo_inter` class extends the base RVO implementation to provide structured observations and rewards for reinforcement learning.

### Observation Generation

The `config_vo_inf` method generates observations containing:

```python
# From config_vo_circle2 method
observation_vo = [vo[0], vo[1], cos(vo[2]), sin(vo[2]), cos(vo[3]), sin(vo[3]), min_dis, input_exp_time]
```

Each velocity obstacle is represented as an 8-dimensional vector containing:
- Apex velocity components (vx, vy)
- Left tangent direction (cos, sin)  
- Right tangent direction (cos, sin)
- Minimum distance to obstacle
- Inverse expected collision time

Sources: [gym_env/gym_env/envs/rvo_inter.py:149-151]()

### Reward Structure

The reward system combines multiple components to encourage safe navigation:

| Component | Formula | Purpose |
|-----------|---------|---------|
| Distance to Desired | `-dis_des / max_dis_des` | Encourage following desired velocity |
| Expected Time Penalty | `-0.2/(min_exp_time+0.2)` | Penalize close approaches |
| Collision Penalty | `p7` (typically -20) | Strong negative for collisions |
| Arrival Bonus | `p8` (typically +20) | Reward goal achievement |

The reward calculation in `rvo_reward_cal` uses different parameter weights based on whether the robot is currently violating velocity obstacles:

```python
if vo_flag:
    rvo_reward = p2 + p3 * dis_des_reward + p4 * exp_time_reward
else:
    rvo_reward = p5 + p6 * dis_des_reward
```

Sources: [gym_env/gym_env/envs/ir_gym.py:45-69]()

## Multi-Agent Integration

The system handles multiple robots through batch processing in the `ir_gym` environment:

### State Management

```mermaid
graph TB
    subgraph "Multi-Robot State Processing"
        TOTAL_STATES[total_states<br/>"Global State Collection"]
        
        subgraph "State Categories" 
            ROBOT_STATES[robot_state_list<br/>"Individual Robot States"]
            NEI_STATES[nei_state_list<br/>"Neighbor States"]
            OBS_CIR[obs_circular_list<br/>"Circular Obstacles"]
            OBS_LINE[obs_line_list<br/>"Line Obstacles"]
        end
        
        BATCH_PROCESS[obs_move_reward_list<br/>"Batch Processing"]
        
        subgraph "Per-Robot Processing"
            OBSERVATION[observation<br/>"Individual Observation"]
            REWARD[reward<br/>"Individual Reward"]  
            DONE[done<br/>"Terminal State"]
            INFO[info<br/>"Additional Info"]
        end
    end
    
    TOTAL_STATES --> ROBOT_STATES
    TOTAL_STATES --> NEI_STATES
    TOTAL_STATES --> OBS_CIR
    TOTAL_STATES --> OBS_LINE
    
    ROBOT_STATES --> BATCH_PROCESS
    NEI_STATES --> BATCH_PROCESS
    OBS_CIR --> BATCH_PROCESS
    OBS_LINE --> BATCH_PROCESS
    
    BATCH_PROCESS --> OBSERVATION
    BATCH_PROCESS --> REWARD
    BATCH_PROCESS --> DONE
    BATCH_PROCESS --> INFO
```

Sources: [gym_env/gym_env/envs/ir_gym.py:38-82]()

### Neighbor Management

The system limits computational complexity by constraining the number of neighbors considered per robot:

- **Neighbor Region**: `neighbor_region` parameter defines spatial scope for neighbor detection
- **Neighbor Limit**: `neighbor_num` parameter caps the maximum neighbors processed
- **Sorting**: Neighbors are prioritized by distance and expected collision time

Sources: [gym_env/gym_env/envs/rvo_inter.py:41-51]()

## Collision Detection and Safety

The RVO system provides multiple safety mechanisms:

### Training vs Testing Modes

The `env_train` parameter controls collision detection sensitivity:

- **Training Mode**: Collision detected when `distance <= r + mr` (robot radii sum)
- **Testing Mode**: Collision detected when `distance <= r - exp_radius + mr` (with safety margin)

This allows for more lenient training while maintaining strict safety during evaluation.

### Expected Collision Time

The `cal_exp_tim` method solves a quadratic equation to compute when two circular entities will collide given their current positions and velocities:

```
(vx² + vy²)t² + (2x*vx + 2*y*vy)t + x² + y² - (r+mr)² = 0
```

This enables proactive collision avoidance rather than reactive responses.

Sources: [gym_env/gym_env/envs/reciprocal_vel_obs.py:238-265](), [gym_env/gym_env/envs/rvo_inter.py:105-117]()

The RVO collision avoidance system provides a comprehensive framework for safe multi-robot navigation while generating the structured observations and rewards necessary for effective reinforcement learning training.

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_train/dynamic_obs_test.yaml](rl_rvo_nav/policy_train/dynamic_obs_test.yaml)
- [rl_rvo_nav/pre_trained_model/test_world.yaml](rl_rvo_nav/pre_trained_model/test_world.yaml)
- [rl_rvo_nav/pre_trained_model/test_world_dyna_obs.yaml](rl_rvo_nav/pre_trained_model/test_world_dyna_obs.yaml)
- [rl_rvo_nav/pre_trained_model/test_world_lines.yaml](rl_rvo_nav/pre_trained_model/test_world_lines.yaml)

</details>



This document covers the YAML-based configuration system for defining simulation environments in the rl_rvo_nav system. Environment configurations specify world dimensions, robot properties, and obstacle layouts used during both training and testing phases.

For information about the underlying environment implementation, see [Gym Environment Implementation](#5.1). For details about RVO collision avoidance algorithms, see [RVO Collision Avoidance](#5.2).

## Configuration Architecture

The environment configuration system uses YAML files to define simulation parameters that are loaded by the `ir_gym` simulation engine. These configurations support multiple scenario types including basic environments, line obstacle environments, and dynamic obstacle environments.

```mermaid
graph TB
    subgraph "Configuration Files"
        BASIC["test_world.yaml<br/>Basic Environment"]
        LINES["test_world_lines.yaml<br/>Line Obstacles"]
        DYNAMIC["test_world_dyna_obs.yaml<br/>Dynamic Obstacles"]
        TRAIN_DYN["dynamic_obs_test.yaml<br/>Training Dynamic"]
    end
    
    subgraph "Configuration Sections"
        WORLD["world<br/>Dimension & Physics"]
        ROBOTS["robots<br/>Robot Properties"]
        OBS_LINES["obs_lines<br/>Static Line Obstacles"]
        OBS_CIRS["obs_cirs<br/>Dynamic Circular Obstacles"]
    end
    
    subgraph "Environment System"
        IR_GYM["ir_gym<br/>Simulation Engine"]
        MRNAV["mrnav<br/>Gym Wrapper"]
    end
    
    BASIC --> WORLD
    BASIC --> ROBOTS
    LINES --> OBS_LINES
    DYNAMIC --> OBS_CIRS
    TRAIN_DYN --> OBS_CIRS
    
    WORLD --> IR_GYM
    ROBOTS --> IR_GYM
    OBS_LINES --> IR_GYM
    OBS_CIRS --> IR_GYM
    
    IR_GYM --> MRNAV
```

**Sources:** [rl_rvo_nav/pre_trained_model/test_world.yaml:1-16](), [rl_rvo_nav/pre_trained_model/test_world_lines.yaml:1-22](), [rl_rvo_nav/pre_trained_model/test_world_dyna_obs.yaml:1-29]()

## World Configuration Parameters

The `world` section defines the basic simulation environment parameters including dimensions and physics timestep.

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `world_height` | float | Environment height in meters | `10` |
| `world_width` | float | Environment width in meters | `10`, `7` |
| `step_time` | float | Physics simulation timestep | `0.1` |
| `offset_x` | float | World coordinate offset (optional) | `-1` |
| `offset_y` | float | World coordinate offset (optional) | `-1` |

```mermaid
graph LR
    subgraph "World Parameters"
        HEIGHT["world_height<br/>Vertical Dimension"]
        WIDTH["world_width<br/>Horizontal Dimension"]
        STEP["step_time<br/>Physics Timestep"]
        OFFSET_X["offset_x<br/>X Coordinate Offset"]
        OFFSET_Y["offset_y<br/>Y Coordinate Offset"]
    end
    
    subgraph "Environment Bounds"
        BOUNDS["Simulation Boundaries<br/>Used by ir_gym"]
    end
    
    HEIGHT --> BOUNDS
    WIDTH --> BOUNDS
    STEP --> BOUNDS
    OFFSET_X --> BOUNDS
    OFFSET_Y --> BOUNDS
```

**Sources:** [rl_rvo_nav/pre_trained_model/test_world.yaml:1-4](), [rl_rvo_nav/pre_trained_model/test_world_lines.yaml:1-6]()

## Robot Configuration Parameters

The `robots` section defines robot physical properties and spawn parameters used by the multi-agent system.

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `robot_mode` | string | Robot kinematics model | `'diff'` (differential), `'omni'` (omnidirectional) |
| `radius_list` | list | Robot radii for different types | `[0.2, 0.2]` |
| `vel_max` | list | Maximum velocities per robot type | `[1.5, 1.5]` |
| `radius_exp` | float | Expected/default robot radius | `0.2`, `0.1` |
| `interval` | int | Spawn interval parameter | `1` |
| `square` | list | Square spawn region `[x1, y1, x2, y2]` | `[0, 0, 9, 9]` |
| `circular` | list | Circular spawn region `[cx, cy, radius]` | `[5, 5, 4]` |

```mermaid
graph TB
    subgraph "Robot Properties"
        MODE["robot_mode<br/>Kinematic Model"]
        RADIUS["radius_list<br/>Physical Dimensions"]
        VEL["vel_max<br/>Speed Limits"]
    end
    
    subgraph "Spawn Configuration"
        SQUARE["square<br/>Rectangular Region"]
        CIRCULAR["circular<br/>Circular Region"]
        INTERVAL["interval<br/>Spawn Timing"]
    end
    
    subgraph "Robot Types"
        DIFF["diff<br/>Differential Drive"]
        OMNI["omni<br/>Omnidirectional"]
    end
    
    MODE --> DIFF
    MODE --> OMNI
    SQUARE --> "Robot Initialization"
    CIRCULAR --> "Robot Initialization"
    RADIUS --> "Collision Detection"
    VEL --> "Motion Constraints"
```

**Sources:** [rl_rvo_nav/pre_trained_model/test_world.yaml:6-13](), [rl_rvo_nav/pre_trained_model/test_world_lines.yaml:9-16]()

## Static Line Obstacle Configuration

The `obs_lines` section defines static line obstacles that create walls and barriers in the environment.

```yaml
obs_lines:
  obs_line_states: [[x1, y1, x2, y2], [x3, y3, x4, y4], ...]
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `obs_line_states` | list of lists | Line segments defined by start and end coordinates |

The line obstacles in [rl_rvo_nav/pre_trained_model/test_world_lines.yaml:21-22]() create a rectangular enclosure:
- `[0, 0, 0, 8]` - Left wall
- `[0, 8, 5, 8]` - Top wall  
- `[5, 8, 5, 0]` - Right wall
- `[5, 0, 0, 0]` - Bottom wall

**Sources:** [rl_rvo_nav/pre_trained_model/test_world_lines.yaml:21-22]()

## Dynamic Circular Obstacle Configuration

The `obs_cirs` section defines dynamic circular obstacles that move through the environment, adding complexity to navigation scenarios.

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `number` | int | Number of dynamic obstacles | `5` |
| `dist_mode` | int | Distribution mode for obstacle placement | `2` |
| `obs_model` | string | Obstacle behavior model | `'dynamic'`, `'static'` |
| `obs_step_mode` | string | Movement pattern | `'wander'`, `'default'` |
| `obs_state_list` | list | Initial obstacle positions `[x, y]` | `[[25, 34], [35, 26]]` |
| `obs_goal_list` | list | Target positions for obstacles | `[[45, 24], [15, 36]]` |
| `obs_radius_list` | list | Obstacle radii | `[0.1, 0.1]` |
| `obs_square` | list | Obstacle spawn region | `[2, 2, 8, 8]` |
| `obs_interval` | int | Obstacle update interval | `1` |
| `random_radius` | bool | Enable random radius variation | `False` |
| `vel_max` | list | Maximum obstacle velocities | `[0.3, 0.3]` |

```mermaid
graph TB
    subgraph "Dynamic Obstacle System"
        NUMBER["number<br/>Obstacle Count"]
        MODEL["obs_model<br/>Behavior Type"]
        STEP_MODE["obs_step_mode<br/>Movement Pattern"]
    end
    
    subgraph "Motion Parameters"
        STATES["obs_state_list<br/>Initial Positions"]
        GOALS["obs_goal_list<br/>Target Positions"]
        VEL_MAX["vel_max<br/>Speed Limits"]
    end
    
    subgraph "Physical Properties"
        RADIUS["obs_radius_list<br/>Obstacle Sizes"]
        SQUARE["obs_square<br/>Movement Bounds"]
        RANDOM["random_radius<br/>Size Variation"]
    end
    
    subgraph "Movement Modes"
        WANDER["wander<br/>Random Movement"]
        DEFAULT["default<br/>Goal-Directed"]
    end
    
    MODEL --> "Dynamic Obstacle Spawning"
    STEP_MODE --> WANDER
    STEP_MODE --> DEFAULT
    STATES --> "Initial Configuration"
    GOALS --> "Target Configuration"
    RADIUS --> "Collision Detection"
```

**Sources:** [rl_rvo_nav/pre_trained_model/test_world_dyna_obs.yaml:18-29](), [rl_rvo_nav/policy_train/dynamic_obs_test.yaml:17-28]()

## Configuration File Examples

The system provides several pre-configured environment types for different testing scenarios:

### Basic Environment Configuration
[rl_rvo_nav/pre_trained_model/test_world.yaml:1-16]() defines a simple 10×10 meter environment with differential drive robots but no obstacles, suitable for basic multi-robot navigation testing.

### Line Obstacle Environment  
[rl_rvo_nav/pre_trained_model/test_world_lines.yaml:1-22]() creates a 7×10 meter environment with static line obstacles forming walls, testing navigation around fixed barriers.

### Dynamic Obstacle Environment
[rl_rvo_nav/pre_trained_model/test_world_dyna_obs.yaml:1-29]() adds 5 dynamic circular obstacles with wandering behavior to a 10×10 meter environment, creating the most challenging navigation scenario.

```mermaid
graph LR
    subgraph "Configuration Types"
        BASIC["test_world.yaml<br/>Basic Multi-Robot"]
        LINES["test_world_lines.yaml<br/>Static Obstacles"]  
        DYNAMIC["test_world_dyna_obs.yaml<br/>Dynamic Obstacles"]
    end
    
    subgraph "Complexity Levels"
        LEVEL1["Level 1<br/>Robot-Robot Interaction"]
        LEVEL2["Level 2<br/>Static Obstacle Avoidance"]
        LEVEL3["Level 3<br/>Dynamic Obstacle Avoidance"]
    end
    
    BASIC --> LEVEL1
    LINES --> LEVEL2
    DYNAMIC --> LEVEL3
```

**Sources:** [rl_rvo_nav/pre_trained_model/test_world.yaml:1-16](), [rl_rvo_nav/pre_trained_model/test_world_lines.yaml:1-22](), [rl_rvo_nav/pre_trained_model/test_world_dyna_obs.yaml:1-29]()

---

# Page: Policy Testing and Evaluation

# Policy Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_test/policy_test.py](rl_rvo_nav/policy_test/policy_test.py)
- [rl_rvo_nav/policy_test/post_train.py](rl_rvo_nav/policy_test/post_train.py)

</details>



This document covers the policy testing and evaluation system in the rl_rvo_nav codebase. The system provides comprehensive tools for evaluating trained reinforcement learning policies in multi-robot navigation scenarios, measuring performance metrics, and generating visualizations.

For information about the training process that produces these policies, see [Training System](#3). For details about specific test environment configurations, see [Test Environment Configurations](#6.3).

## Testing Framework Architecture

The policy testing system is built around two main components: the command-line interface script and the core evaluation engine.

```mermaid
graph TB
    CLI["policy_test.py<br/>Command Line Interface"]
    PT["post_train<br/>Evaluation Engine"]
    ENV["mrnav Gym Environment<br/>Testing Environment"]
    POLICY["rnn_ac Policy<br/>Trained Model"]
    
    subgraph "Input Sources"
        ARGS["Command Line Arguments<br/>--model_path, --world_name, etc."]
        PICKLED["Pickled Training Args<br/>model_save/*/args"]
        MODEL["Model Files<br/>.pt checkpoints"]
        WORLD["World Config<br/>.yaml files"]
    end
    
    subgraph "Output Results"
        METRICS["Performance Metrics<br/>Success rate, Episode length"]
        VISUALS["Visualizations<br/>Trajectories, Animations"]
        LOGS["Result Files<br/>result.txt"]
    end
    
    CLI --> ARGS
    CLI --> PICKLED
    CLI --> PT
    PT --> ENV
    PT --> POLICY
    PT --> MODEL
    ENV --> WORLD
    PT --> METRICS
    PT --> VISUALS
    PT --> LOGS
    
    style CLI fill:#e3f2fd
    style PT fill:#e8f5e8
    style ENV fill:#fff3e0
    style POLICY fill:#f3e5f5
```

**Testing System Architecture**

The system follows a modular design where the command-line script handles argument parsing and setup, while the `post_train` class manages the actual evaluation process.

Sources: [rl_rvo_nav/policy_test/policy_test.py:1-52](), [rl_rvo_nav/policy_test/post_train.py:9-32]()

## Core Testing Components

### Command Line Interface

The main testing script `policy_test.py` provides extensive configuration options through command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--policy_type` | 'drl' | Type of policy to test |
| `--model_path` | 'policy_train/model_save' | Base path to saved models |
| `--model_name` | 'r4_0/r4_0_250.pt' | Specific model file to load |
| `--world_name` | 'policy_test_world.yaml' | Test environment configuration |
| `--robot_number` | 4 | Number of robots in test scenario |
| `--num_episodes` | 100 | Number of test episodes to run |
| `--dis_mode` | 3 | Robot distribution mode (3=circle, 2=random, 5=corridor) |

The script loads training arguments from pickled files to ensure consistent configuration between training and testing phases [rl_rvo_nav/policy_test/policy_test.py:38-40]().

### post_train Evaluation Engine

The `post_train` class serves as the core evaluation engine with the following key responsibilities:

```mermaid
graph LR
    subgraph "post_train Class Methods"
        INIT["__init__<br/>Initialize parameters"]
        POLICY_TEST["policy_test<br/>Main evaluation loop"]
        LOAD_POLICY["load_policy<br/>Model loading"]
    end
    
    subgraph "Evaluation Process"
        EPISODE["Episode Execution<br/>Environment interaction"]
        METRICS["Metric Collection<br/>Success rate, speed, length"]
        SAVE["Result Saving<br/>Files, visualizations"]
    end
    
    INIT --> POLICY_TEST
    POLICY_TEST --> LOAD_POLICY
    POLICY_TEST --> EPISODE
    EPISODE --> METRICS
    METRICS --> SAVE
    
    style INIT fill:#e3f2fd
    style POLICY_TEST fill:#e8f5e8
    style LOAD_POLICY fill:#fff3e0
```

**post_train Class Architecture**

The class handles policy loading, episode execution, and result collection in a unified interface.

Sources: [rl_rvo_nav/policy_test/post_train.py:9-32](), [rl_rvo_nav/policy_test/post_train.py:33-51]()

## Policy Loading and Execution

### Model Loading Process

The system supports two types of model loading based on the `policy_dict` parameter:

**Direct Model Loading** (policy_dict=False):
```python
model = torch.load(filename)
model.eval()
```

**Checkpoint Loading** (policy_dict=True):
```python
model = rnn_ac(...)  # Initialize architecture
check_point = torch.load(filename)
model.load_state_dict(check_point['model_state'], strict=True)
model.eval()
```

The loaded model is wrapped in a function that handles tensor conversion and applies the specified standard deviation factor for action noise [rl_rvo_nav/policy_test/post_train.py:122-142]().

### Action Generation Process

During testing, the system generates actions for each robot individually:

```mermaid
graph LR
    OBS["Robot Observation<br/>o[i]"]
    MODEL["Policy Model<br/>model_action"]
    ACTION_INC["Action Increment<br/>a_inc"]
    CUR_VEL["Current Velocity<br/>cur_vel"]
    ABS_ACTION["Absolute Action<br/>abs_action"]
    
    OBS --> MODEL
    MODEL --> ACTION_INC
    ACTION_INC --> ABS_ACTION
    CUR_VEL --> ABS_ACTION
    
    ABS_ACTION --> ENV["Environment<br/>Step Function"]
```

**Action Generation Flow**

The system converts incremental policy actions to absolute velocities using the current robot velocity and an acceleration factor.

Sources: [rl_rvo_nav/policy_test/post_train.py:54-68]()

## Performance Metrics and Evaluation

### Episode Execution Loop

The main evaluation loop tracks multiple performance indicators:

```mermaid
graph TB
    START["Episode Start<br/>env.reset()"]
    ACTION["Generate Actions<br/>For all robots"]
    STEP["Environment Step<br/>env.step_ir()"]
    COLLECT["Collect Metrics<br/>Speed, reward, done"]
    
    subgraph "Termination Conditions"
        SUCCESS["All robots reach goals<br/>np.min(info) == True"]
        FAILURE["Collision or timeout<br/>np.max(d) or ep_len == max_ep_len"]
    end
    
    subgraph "Metrics Tracked"
        EP_RET["Episode Return<br/>Cumulative reward"]
        EP_LEN["Episode Length<br/>Number of steps"]
        SPEED["Average Speed<br/>Robot velocities"]
        SUCCESS_RATE["Success Rate<br/>Successful episodes / total"]
    end
    
    START --> ACTION
    ACTION --> STEP
    STEP --> COLLECT
    COLLECT --> SUCCESS
    COLLECT --> FAILURE
    SUCCESS --> EP_RET
    SUCCESS --> EP_LEN
    SUCCESS --> SPEED
    FAILURE --> EP_RET
    
    style SUCCESS fill:#e8f5e8
    style FAILURE fill:#ffebee
```

**Episode Evaluation Flow**

Each episode runs until completion, collecting comprehensive performance metrics throughout the process.

Sources: [rl_rvo_nav/policy_test/post_train.py:44-94]()

### Performance Statistics

The system calculates and reports the following performance statistics:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| Success Rate | `successful_episodes / total_episodes` | Overall policy effectiveness |
| Average Episode Length | `mean(successful_episode_lengths)` | Navigation efficiency |
| Standard Deviation Length | `std(successful_episode_lengths)` | Consistency measure |
| Average Speed | `mean(robot_speeds_per_episode)` | Movement efficiency |
| Standard Deviation Speed | `std(robot_speeds_per_episode)` | Speed consistency |

Results are saved to both console output and text files for later analysis [rl_rvo_nav/policy_test/post_train.py:109-119]().

## Visualization and Output

### Rendering and Trajectory Visualization

The system supports multiple visualization modes:

- **Real-time rendering**: Visual display during episode execution
- **Trajectory saving**: Recording robot paths for analysis
- **Animation generation**: Creating GIF files of complete episodes
- **Figure saving**: Saving individual frames in various formats (PNG, EPS)

Visualization is controlled through command-line flags like `--render`, `--save`, and `--show_traj` [rl_rvo_nav/policy_test/post_train.py:51-52]().

### Result Output Format

Test results are saved in a structured text format containing:
- Policy name and configuration
- Success rate percentage
- Statistical measures (mean and standard deviation) for episode length and speed
- Timestamp and test parameters

This format enables easy comparison across different policies and configurations.

Sources: [rl_rvo_nav/policy_test/post_train.py:115-119](), [rl_rvo_nav/policy_test/policy_test.py:20-28]()

---

# Page: Custom Policy Testing

# Custom Policy Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_test/policy_test.py](rl_rvo_nav/policy_test/policy_test.py)

</details>



This document covers the custom policy testing system that allows users to evaluate their own trained reinforcement learning policies on multi-robot navigation scenarios. The system provides a command-line interface for loading saved models and running comprehensive evaluations with configurable parameters and visualization options.

For information about testing pre-trained models provided with the repository, see [Pre-trained Model Evaluation](#6.2). For details about the underlying testing engine and evaluation metrics, see [Policy Testing and Evaluation](#6).

## Purpose and Scope

The custom policy testing system enables users to:
- Load and evaluate their own trained RL policies
- Configure test environments with different scenarios and robot counts  
- Visualize policy performance through trajectories and animations
- Generate quantitative evaluation metrics and save results
- Test policies across various world configurations including obstacles

## Command-Line Interface

The policy testing system is accessed through the `policy_test.py` script, which provides extensive configuration options through command-line arguments.

### Core Testing Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--policy_type` | `'drl'` | Type of policy to test (currently supports DRL policies) |
| `--model_path` | `'policy_train/model_save'` | Base directory containing saved models |
| `--model_name` | `'r4_0/r4_0_250.pt'` | Specific model file to load |
| `--arg_name` | `'r4_0/r4_0'` | Path to saved training arguments pickle file |
| `--world_name` | `'policy_test_world.yaml'` | World configuration file to use |
| `--robot_number` | `4` | Number of robots in the test scenario |
| `--num_episodes` | `100` | Number of test episodes to run |

### Scenario and Visualization Arguments

| Argument | Default | Description |
|----------|---------|-------------|  
| `--dis_mode` | `3` | Robot distribution mode (3=circle, 2=random, 5=corridor) |
| `--render` | `False` | Enable real-time visualization during testing |
| `--save` | `False` | Save evaluation results and metrics |
| `--show_traj` | `False` | Display robot trajectories in results |
| `--full` | `False` | Use full observation space |
| `--policy_dict` | `False` | Load model from checkpoint dictionary format |
| `--once` | `False` | Run single episode for debugging |

Sources: [rl_rvo_nav/policy_test/policy_test.py:13-29]()

## Testing Workflow

The custom policy testing follows a structured workflow from argument parsing to result generation:

### Policy Testing Workflow
```mermaid
graph TD
    CLI["Command Line Arguments"] --> PARSE["Argument Parser"]
    PARSE --> LOAD_ARGS["Load Training Arguments<br/>from pickle file"]
    LOAD_ARGS --> CREATE_ENV["Create Gym Environment<br/>mrnav-v1"]
    CREATE_ENV --> LOAD_MODEL["Load Policy Model<br/>.pt file"]
    LOAD_MODEL --> POST_TRAIN["post_train Instance"]
    POST_TRAIN --> EXECUTE["Execute policy_test()"]
    EXECUTE --> RESULTS["Generate Results<br/>Metrics & Visualizations"]
    
    PARSE --> MODEL_PATH["model_base_path"]
    PARSE --> ARGS_PATH["args_path"] 
    PARSE --> WORLD_CONFIG["world_name"]
    
    MODEL_PATH --> LOAD_MODEL
    ARGS_PATH --> LOAD_ARGS
    WORLD_CONFIG --> CREATE_ENV
```

### Argument Loading and Model Configuration
```mermaid
graph LR
    subgraph "Model Loading"
        MODEL_PATH["model_base_path"] --> FNAME["fname_model<br/>.pt file path"]
        POLICY_TYPE["policy_type"] --> POLICY_NAME["policy_name<br/>drl_rvo"]
    end
    
    subgraph "Training Args"  
        ARGS_PATH["args_path"] --> PICKLE["pickle.load()"]
        PICKLE --> TRAIN_ARGS["Training Arguments<br/>neighbors_region<br/>neighbors_num<br/>reward_parameter"]
    end
    
    subgraph "Environment Config"
        TRAIN_ARGS --> GYM_ENV["gym.make('mrnav-v1')"]
        WORLD_NAME["world_name"] --> GYM_ENV
        ROBOT_NUM["robot_number"] --> GYM_ENV
        DIS_MODE["dis_mode"] --> GYM_ENV
    end
    
    FNAME --> POST_TRAIN_INIT["post_train.policy_test()"]
    POLICY_NAME --> POST_TRAIN_INIT
    GYM_ENV --> POST_TRAIN_INIT
```

Sources: [rl_rvo_nav/policy_test/policy_test.py:32-51]()

## Model and Configuration Loading

The testing system loads both the trained policy model and its associated training configuration to ensure consistent evaluation conditions.

### Training Arguments Recovery

The system loads training arguments from a pickle file to maintain consistency between training and testing environments:

```python
# Load training arguments
args_path = model_base_path + '/' + policy_args.arg_name  
r = open(args_path, 'rb')
args = pickle.load(r)
```

These arguments include critical parameters like `neighbors_region`, `neighbors_num`, `reward_parameter`, `random_bear`, and `random_radius` that must match the training configuration.

Sources: [rl_rvo_nav/policy_test/policy_test.py:36-40]()

### Environment Configuration

The gym environment is created with parameters that combine command-line arguments with loaded training arguments:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `world_name` | Command line | World configuration file |
| `robot_number` | Command line | Number of robots to test |
| `robot_init_mode` | Command line (`dis_mode`) | Robot distribution pattern |
| `neighbors_region` | Training args | Neighbor detection radius |
| `neighbors_num` | Training args | Maximum neighbors considered |
| `reward_parameter` | Training args | Reward function parameters |
| `env_train` | Fixed to `False` | Disables training-specific features |

Sources: [rl_rvo_nav/policy_test/policy_test.py:46]()

## Test Execution

The actual testing is delegated to the `post_train` class, which handles episode execution, metric collection, and result generation.

### post_train Integration

The testing script creates a `post_train` instance with comprehensive configuration:

- **Episode Management**: Controls number of episodes (`num_episodes`) and maximum episode length (300 steps)
- **Environment Settings**: Configures reset mode, acceleration velocity, and standard deviation factor
- **Visualization Options**: Enables rendering, trajectory display, and animation generation
- **Output Configuration**: Specifies result paths, figure formats, and save locations

The `policy_test()` method is called with the loaded model path, policy name, and output configuration to execute the complete evaluation.

Sources: [rl_rvo_nav/policy_test/policy_test.py:50-51]()

## Usage Examples

### Basic Policy Testing
```bash
python policy_test.py --model_name r4_0/r4_0_250.pt --render --save
```

### Testing with Different Scenarios
```bash
# Circle formation
python policy_test.py --dis_mode 3 --robot_number 4

# Random distribution  
python policy_test.py --dis_mode 2 --robot_number 10

# Corridor scenario
python policy_test.py --dis_mode 5 --world_name policy_test_world_lines.yaml
```

### Comprehensive Evaluation with Visualization
```bash
python policy_test.py \
  --model_name r10_0/r10_0_final.pt \
  --robot_number 10 \
  --num_episodes 200 \
  --render \
  --save \
  --show_traj \
  --full
```

The system generates results in the specified output directories including performance metrics, trajectory visualizations, and animated demonstrations of the policy's behavior.

Sources: [rl_rvo_nav/policy_test/policy_test.py:1-52]()

---

# Page: Pre-trained Model Evaluation

# Pre-trained Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py](rl_rvo_nav/pre_trained_model/policy_test_pre_train.py)

</details>



## Purpose and Scope

This document covers the evaluation system for pre-trained models provided with the rl_rvo_nav repository. The pre-trained model evaluation system allows users to test ready-to-use policies without requiring training from scratch. This system uses the same underlying evaluation framework as custom policy testing but is specifically configured for the provided model checkpoints.

For information about testing user-trained policies, see [Custom Policy Testing](#6.1). For details about the underlying evaluation framework components, see [Policy Testing and Evaluation](#6).

## Pre-trained Model Architecture

The pre-trained model evaluation system is built around a single entry point script that loads saved model checkpoints and their associated training parameters. The system maintains the original training configuration to ensure consistent evaluation conditions.

```mermaid
graph TB
    subgraph "Pre-trained Model Storage"
        MODEL_DIR["pre_trained/"]
        CHECKPOINT["pre_train_check_point_1000.pt"]
        ARGS_FILE["pre_train"]
        RESULTS["result.txt"]
    end
    
    subgraph "Evaluation Script"
        MAIN_SCRIPT["policy_test_pre_train.py"]
        ARG_PARSER["argparse configuration"]
        MODEL_LOADER["pickle.load for args"]
    end
    
    subgraph "Evaluation Engine"
        POST_TRAIN["post_train class"]
        GYM_ENV["mrnav-v1 environment"]
        POLICY_TEST["policy_test method"]
    end
    
    subgraph "Output Generation"
        FIGURE_DIR["figure/"]
        GIF_DIR["gif/"] 
        RESULT_FILE["result.txt"]
    end
    
    MAIN_SCRIPT --> ARG_PARSER
    ARG_PARSER --> MODEL_LOADER
    MODEL_LOADER --> ARGS_FILE
    MAIN_SCRIPT --> POST_TRAIN
    POST_TRAIN --> GYM_ENV
    POST_TRAIN --> POLICY_TEST
    POLICY_TEST --> CHECKPOINT
    POLICY_TEST --> FIGURE_DIR
    POLICY_TEST --> GIF_DIR
    POLICY_TEST --> RESULT_FILE
```

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:1-46]()

## Running Pre-trained Model Evaluation

The pre-trained model evaluation is executed through the `policy_test_pre_train.py` script, which provides extensive command-line configuration options for different testing scenarios.

### Basic Execution

```bash
python policy_test_pre_train.py
```

### Command Line Parameters

The evaluation script accepts the following key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--policy_type` | `'drl'` | Type of policy to evaluate |
| `--model_path` | `'pre_trained'` | Directory containing model files |
| `--model_name` | `'pre_train_check_point_1000.pt'` | Specific model checkpoint filename |
| `--arg_name` | `'pre_train'` | Training arguments pickle file name |
| `--world_name` | `'test_world.yaml'` | World configuration file |
| `--robot_number` | `6` | Number of robots in simulation |
| `--num_episodes` | `100` | Number of evaluation episodes |
| `--dis_mode` | `3` | Robot initialization distribution mode |

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:9-23]()

### Advanced Options

Additional parameters control visualization and output:

| Parameter | Type | Description |
|-----------|------|-------------|
| `--render` | flag | Enable real-time visualization |
| `--save` | flag | Save evaluation results |
| `--full` | flag | Enable full environment features |
| `--show_traj` | flag | Display trajectory visualization |
| `--once` | flag | Run single episode evaluation |

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:15-22]()

## Model Loading Process

The pre-trained model evaluation follows a specific loading sequence that reconstructs the original training environment configuration.

```mermaid
graph LR
    subgraph "File System"
        CUR_PATH["Path(__file__).parent"]
        MODEL_BASE["model_base_path"]
        ARGS_PATH["args_path"]
    end
    
    subgraph "Loading Sequence"
        PICKLE_LOAD["pickle.load(args)"]
        MODEL_FNAME["fname_model path construction"]
        ENV_CREATE["gym.make('mrnav-v1')"]
    end
    
    subgraph "Configuration Reconstruction"
        TRAIN_ARGS["args from training"]
        ENV_PARAMS["environment parameters"]
        POLICY_PARAMS["policy parameters"]
    end
    
    CUR_PATH --> MODEL_BASE
    MODEL_BASE --> ARGS_PATH
    ARGS_PATH --> PICKLE_LOAD
    PICKLE_LOAD --> TRAIN_ARGS
    TRAIN_ARGS --> ENV_PARAMS
    MODEL_BASE --> MODEL_FNAME
    ENV_PARAMS --> ENV_CREATE
```

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:26-39]()

The system loads training arguments from a pickled file to maintain consistency with the original training configuration. This ensures that environment parameters such as `neighbors_region`, `neighbors_num`, `random_bear`, `random_radius`, and `reward_parameter` match the training conditions.

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:31-32](), [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:39]()

## Evaluation Execution Flow

The evaluation process utilizes the `post_train` class to execute policy testing with the loaded pre-trained models.

```mermaid
graph TD
    subgraph "Initialization"
        ENV_SETUP["gym environment creation"]
        POLICY_NAME["policy_name construction"]
        POST_TRAIN_INIT["post_train instantiation"]
    end
    
    subgraph "post_train Configuration"
        NUM_EPISODES["num_episodes: 100"]
        RESET_MODE["reset_mode: dis_mode"]
        MAX_EP_LEN["max_ep_len: 300"]
        STD_FACTOR["std_factor: 0.00001"]
        ACCELER_VEL["acceler_vel: 1.0"]
    end
    
    subgraph "Policy Testing"
        POLICY_TEST_METHOD["pt.policy_test()"]
        MODEL_LOAD["fname_model loading"]
        RESULT_GENERATION["result and figure generation"]
    end
    
    ENV_SETUP --> POST_TRAIN_INIT
    POLICY_NAME --> POST_TRAIN_INIT
    POST_TRAIN_INIT --> NUM_EPISODES
    POST_TRAIN_INIT --> RESET_MODE
    POST_TRAIN_INIT --> MAX_EP_LEN
    POST_TRAIN_INIT --> STD_FACTOR
    POST_TRAIN_INIT --> ACCELER_VEL
    POST_TRAIN_INIT --> POLICY_TEST_METHOD
    POLICY_TEST_METHOD --> MODEL_LOAD
    POLICY_TEST_METHOD --> RESULT_GENERATION
```

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:43-45]()

The `post_train` object is configured with evaluation-specific parameters including episode limits, rendering options, and output paths. The `policy_test` method handles the actual model loading and evaluation execution.

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:43](), [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:45]()

## World Configuration Support

The pre-trained model evaluation supports multiple world configurations to test policy performance across different scenarios:

| Configuration File | Scenario Type |
|-------------------|---------------|
| `test_world.yaml` | Basic multi-robot navigation |
| `test_world_lines.yaml` | Navigation with line obstacles |
| `test_world_dyna_obs.yaml` | Navigation with dynamic obstacles |

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:14]()

For detailed information about these world configurations, see [Test Environment Configurations](#6.3).

## Output and Results

The evaluation system generates comprehensive output including numerical results, trajectory visualizations, and animated demonstrations. Results are saved to structured directories within the pre-trained model folder:

- `result.txt`: Numerical evaluation metrics
- `figure/`: Static trajectory and performance plots (EPS format)
- `gif/`: Animated trajectory demonstrations

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:43](), [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:45]()

The policy naming convention follows the format `rl_rvo_{robot_number}_dis{dis_mode}` to organize results by configuration parameters.

**Sources:** [rl_rvo_nav/pre_trained_model/policy_test_pre_train.py:41]()

---

# Page: Test Environment Configurations

# Test Environment Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_env/dynamic_obs_test.yaml](gym_env/dynamic_obs_test.yaml)
- [rl_rvo_nav/policy_test/policy_test_world.yaml](rl_rvo_nav/policy_test/policy_test_world.yaml)
- [rl_rvo_nav/policy_test/policy_test_world_lines.yaml](rl_rvo_nav/policy_test/policy_test_world_lines.yaml)

</details>



This document provides a comprehensive reference for the different test world configurations available in the rl_rvo_nav system. These configurations define the simulation environments used for policy evaluation and testing, including basic scenarios, environments with line obstacles, and dynamic obstacle scenarios. For information about policy testing procedures, see [Custom Policy Testing](#6.1) and [Pre-trained Model Evaluation](#6.2). For details about environment implementation, see [Environment System](#5).

## Configuration File Structure

Test environments are defined using YAML configuration files that specify world parameters, robot characteristics, and obstacle configurations. The system supports three primary test scenarios, each optimized for different evaluation purposes.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Test Configuration Files"
        basic[policy_test_world.yaml<br/>"Basic Environment"]
        lines[policy_test_world_lines.yaml<br/>"Line Obstacles Environment"]
        dynamic[dynamic_obs_test.yaml<br/>"Dynamic Obstacles Environment"]
    end
    
    subgraph "Configuration Sections"
        world["world:<br/>Simulation Parameters"]
        robots["robots:<br/>Agent Configuration"]
        obs_lines["obs_lines:<br/>Static Line Obstacles"]
        obs_cirs["obs_cirs:<br/>Dynamic Circular Obstacles"]
    end
    
    subgraph "Environment System"
        gym_env["mrnav Gym Environment"]
        ir_gym["ir_gym Simulation Engine"]
        rvo["RVO Collision Avoidance"]
    end
    
    basic --> world
    basic --> robots
    
    lines --> world
    lines --> robots
    lines --> obs_lines
    
    dynamic --> world
    dynamic --> robots
    dynamic --> obs_cirs
    
    world --> gym_env
    robots --> gym_env
    obs_lines --> gym_env
    obs_cirs --> gym_env
    
    gym_env --> ir_gym
    ir_gym --> rvo
```

Sources: [rl_rvo_nav/policy_test/policy_test_world.yaml:1-18](), [rl_rvo_nav/policy_test/policy_test_world_lines.yaml:1-22](), [gym_env/dynamic_obs_test.yaml:1-29]()

## Basic Test Environment

The basic test environment provides a minimal configuration for policy evaluation without obstacles. This configuration is defined in `policy_test_world.yaml` and serves as the foundation for understanding robot behavior in open space.

### Basic Environment Configuration

| Parameter | Value | Description |
|-----------|--------|-------------|
| World Dimensions | 10×10 | Square simulation area |
| Step Time | 0.1 | Simulation timestep |
| Robot Mode | `diff` | Differential drive robots |
| Robot Radius | 0.2 | Default robot size |
| Max Velocity | 1.5 | Maximum robot speed |
| Robot Square | [0, 0, 9, 9] | Spawn area bounds |
| Robot Circular | [5, 5, 4] | Alternative spawn configuration |

The basic environment uses a simple rectangular world without any obstacles, making it ideal for evaluating fundamental navigation policies and multi-robot coordination behaviors.

Sources: [rl_rvo_nav/policy_test/policy_test_world.yaml:1-18]()

## Line Obstacles Environment

The line obstacles environment introduces static barriers to test robot navigation around fixed obstacles. This configuration demonstrates the system's ability to handle path planning in constrained environments.

### Line Obstacles Configuration

```mermaid
graph TB
    subgraph "Line Obstacles Layout"
        world_bounds["World: 7×10<br/>Offset: (-1, -1)"]
        robot_area["Robot Square: [1, 1, 7, 7]"]
        
        line1["Line 1: [0, 0, 0, 8]<br/>Vertical Left Wall"]
        line2["Line 2: [0, 8, 5, 8]<br/>Horizontal Top Wall"]
        line3["Line 3: [5, 8, 5, 0]<br/>Vertical Right Wall"]
        line4["Line 4: [5, 0, 0, 0]<br/>Horizontal Bottom Wall"]
    end
    
    subgraph "Configuration Structure"
        obs_lines_config["obs_lines:<br/>obs_line_states"]
        line_coords["[[0,0,0,8], [0,8,5,8], [5,8,5,0], [5,0,0,0]]"]
    end
    
    world_bounds --> robot_area
    robot_area --> line1
    robot_area --> line2
    robot_area --> line3
    robot_area --> line4
    
    obs_lines_config --> line_coords
    line_coords --> line1
    line_coords --> line2
    line_coords --> line3
    line_coords --> line4
```

The line obstacles form a rectangular corridor that constrains robot movement, testing the policy's ability to navigate through narrow passages and avoid collisions with static boundaries.

| Parameter | Value | Description |
|-----------|--------|-------------|
| World Dimensions | 7×10 | Rectangular simulation area |
| World Offset | (-1, -1) | Coordinate system offset |
| Obstacle Lines | 4 lines | Rectangular corridor boundaries |
| Robot Square | [1, 1, 7, 7] | Constrained spawn area |

Sources: [rl_rvo_nav/policy_test/policy_test_world_lines.yaml:1-22]()

## Dynamic Obstacles Environment

The dynamic obstacles environment provides the most complex testing scenario, featuring moving circular obstacles that dynamically change the navigation landscape. This configuration tests advanced collision avoidance and adaptive path planning capabilities.

### Dynamic Obstacles Configuration

```mermaid
graph TB
    subgraph "Dynamic Obstacles System"
        obs_config["obs_cirs Configuration"]
        obstacle_behavior["Dynamic Obstacle Behavior"]
        
        obs_number["number: 5<br/>Total Dynamic Obstacles"]
        obs_model["obs_model: 'dynamic'<br/>Moving Obstacles"]
        obs_step_mode["obs_step_mode: 'wander'<br/>Random Movement Pattern"]
        
        obs_states["obs_state_list: [[25,34], [35,26]]<br/>Initial Positions"]
        obs_goals["obs_goal_list: [[45,24], [15,36]]<br/>Target Positions"]
        obs_radius["obs_radius_list: [0.1, 0.1]<br/>Obstacle Sizes"]
        obs_vel["vel_max: [0.3, 0.3]<br/>Obstacle Speeds"]
    end
    
    subgraph "Movement Parameters"
        dist_mode["dist_mode: 2<br/>Distribution Mode"]
        obs_square["obs_square: [2, 2, 8, 8]<br/>Movement Bounds"]
        obs_interval["obs_interval: 1<br/>Update Frequency"]
    end
    
    obs_config --> obs_number
    obs_config --> obs_model
    obs_config --> obs_step_mode
    
    obstacle_behavior --> obs_states
    obstacle_behavior --> obs_goals
    obstacle_behavior --> obs_radius
    obstacle_behavior --> obs_vel
    
    obs_model --> dist_mode
    obs_model --> obs_square
    obs_model --> obs_interval
```

The dynamic obstacles move within defined boundaries using a wandering behavior pattern, creating a continuously changing environment that challenges robot adaptation and real-time collision avoidance.

| Parameter | Value | Description |
|-----------|--------|-------------|
| Obstacle Count | 5 | Number of dynamic obstacles |
| Obstacle Model | `dynamic` | Moving obstacle type |
| Movement Mode | `wander` | Random movement pattern |
| Obstacle Radius | 0.1 | Size of circular obstacles |
| Obstacle Max Velocity | 0.3 | Maximum obstacle speed |
| Movement Bounds | [2, 2, 8, 8] | Obstacle movement area |

Sources: [gym_env/dynamic_obs_test.yaml:1-29]()

## Configuration Parameters Reference

### World Parameters

All test configurations share common world parameter structure:

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `world_height` | float | Simulation area height | 10 |
| `world_width` | float | Simulation area width | 7, 10 |
| `step_time` | float | Simulation timestep | 0.1 |
| `offset_x` | float | X-coordinate offset | -1, 0 |
| `offset_y` | float | Y-coordinate offset | -1, 0 |

### Robot Parameters

Robot configuration parameters define agent characteristics:

| Parameter | Type | Description | Values |
|-----------|------|-------------|---------|
| `robot_mode` | string | Drive type | `'diff'`, `'omni'` |
| `radius_list` | list | Robot radii | `[0.2, 0.2]` |
| `vel_max` | list | Maximum velocities | `[1.5, 1.5]` |
| `radius_exp` | float | Radius expansion factor | 0.1, 0.2 |
| `interval` | int | Update interval | 1 |
| `square` | list | Rectangular spawn area | `[x1, y1, x2, y2]` |
| `circular` | list | Circular spawn area | `[cx, cy, radius]` |

### Obstacle Parameters

#### Static Line Obstacles (`obs_lines`)

| Parameter | Type | Description |
|-----------|------|-------------|
| `obs_line_states` | list | Line definitions as `[x1, y1, x2, y2]` |

#### Dynamic Circular Obstacles (`obs_cirs`)

| Parameter | Type | Description |
|-----------|------|-------------|
| `number` | int | Total number of obstacles |
| `dist_mode` | int | Distribution mode |
| `obs_model` | string | `'static'` or `'dynamic'` |
| `obs_step_mode` | string | Movement pattern |
| `obs_state_list` | list | Initial positions |
| `obs_goal_list` | list | Target positions |
| `obs_radius_list` | list | Obstacle radii |
| `obs_square` | list | Movement boundary |
| `obs_interval` | int | Update frequency |
| `random_radius` | bool | Random radius generation |
| `vel_max` | list | Maximum obstacle velocities |

Sources: [rl_rvo_nav/policy_test/policy_test_world.yaml:1-18](), [rl_rvo_nav/policy_test/policy_test_world_lines.yaml:1-22](), [gym_env/dynamic_obs_test.yaml:1-29]()