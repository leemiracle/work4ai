# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the `pysc2-examples` repository, a StarCraft II reinforcement learning framework that demonstrates practical implementations of RL algorithms for RTS game environments. This page introduces the system's architecture, core components, and capabilities. For detailed installation and setup instructions, see [Getting Started](#2). For in-depth algorithm documentation, see [RL Algorithms](#4). For environment integration details, see [Environment Integration](#5).

## What is pysc2-examples

The `pysc2-examples` repository is a collection of reinforcement learning implementations designed to train agents in StarCraft II mini-game scenarios. Built as a layer above PySC2 (DeepMind's StarCraft II Learning Environment), it provides complete training pipelines for multiple RL algorithms including A2C (Advantage Actor-Critic) and Deep Q-Networks (DQN).

The framework demonstrates how to apply modern RL techniques to complex, real-time strategy game environments, with particular focus on the `CollectMineralShards` and `DefeatZerglingsAndBanelings` scenarios.

**Sources:** [README.md:1-8](), [setup.py:1-23]()

## Core System Architecture

The system is organized into several key subsystems that work together to provide a complete RL training and evaluation pipeline:

### High-Level Component Overview

```mermaid
graph TB
    subgraph TrainingLayer["Training Orchestration Layer"]
        TrainMineral["train_mineral_shards.py<br/>Primary Training Script"]
        TrainMain["main.py<br/>Alternative Entry Point"]
        TrainZergling["train_defeat_zerglings.py<br/>Specialized Training"]
    end
    
    subgraph AlgorithmLayer["RL Algorithm Layer"]
        A2CAlgo["a2c/a2c.py<br/>A2C Implementation"]
        DQNAlgo["deepq_mineral_shards.py<br/>DQN Implementation"]
        DQN4Way["deepq_mineral_4way.py<br/>Directional DQN"]
    end
    
    subgraph EnvironmentLayer["Environment Management Layer"]
        SC2Env["sc2_env.SC2Env<br/>Single Environment"]
        VecEnv["SubprocVecEnv<br/>Parallel Environment Manager"]
        CommonUtils["common/common.py<br/>Environment Utilities"]
    end
    
    subgraph NetworkLayer["Neural Network Layer"]
        CnnPolicy["a2c/policies.py<br/>CnnPolicy"]
        QNetworks["deepq/models.py<br/>cnn_to_mlp Networks"]
        ACKTRPol["acktr/policies.py<br/>ACKTR Policies"]
    end
    
    subgraph EvaluationLayer["Evaluation Layer"]
        EnjoyScript["enjoy_mineral_shards.py<br/>Agent Evaluation"]
        DemoAgents["demo/random_agent.py<br/>Demo Implementations"]
        TestFramework["tests/scripted_test.py<br/>Testing Suite"]
    end
    
    TrainMineral --> A2CAlgo
    TrainMineral --> DQNAlgo
    TrainMain --> A2CAlgo
    TrainZergling --> DQN4Way
    
    A2CAlgo --> CnnPolicy
    A2CAlgo --> VecEnv
    DQNAlgo --> QNetworks
    DQNAlgo --> SC2Env
    DQN4Way --> QNetworks
    
    VecEnv --> SC2Env
    SC2Env --> CommonUtils
    
    EnjoyScript --> DQNAlgo
    EnjoyScript --> SC2Env
    
    CnnPolicy --> NetworkLayer
    QNetworks --> NetworkLayer
```

**Sources:** [README.md:11-15](), [README.md:58-79]()

## Training Pipeline Flow

The system supports multiple training pathways depending on the chosen algorithm and scenario. The primary entry point handles algorithm selection and orchestrates the appropriate training pipeline:

### Algorithm Selection and Execution Flow

```mermaid
flowchart TD
    CLI["Command Line Interface<br/>--algorithm flag"] --> AlgoSelect{"Algorithm Selection"}
    
    AlgoSelect -->|"--algorithm=deepq"| DQNPath["DQN Training Path"]
    AlgoSelect -->|"--algorithm=deepq-4way"| DQN4WayPath["DQN 4-Way Path"]
    AlgoSelect -->|"--algorithm=a2c"| A2CPath["A2C Training Path"]
    
    DQNPath --> DQNEnv["SC2Env<br/>16x16 resolution<br/>Single agent"]
    DQN4WayPath --> DQN4Env["SC2Env<br/>32x32 resolution<br/>4 discrete actions"]
    A2CPath --> A2CEnv["SubprocVecEnv<br/>Parallel environments<br/>Multiple agents"]
    
    DQNEnv --> DQNModel["cnn_to_mlp<br/>Dual X/Y Q-networks"]
    DQN4Env --> DQN4Model["cnn_to_mlp<br/>4-action Q-network"]
    A2CEnv --> A2CModel["CnnPolicy<br/>Actor-Critic network"]
    
    DQNModel --> DQNLearn["deepq_mineral_shards.learn<br/>Experience replay training"]
    DQN4Model --> DQN4Learn["deepq_mineral_4way.learn<br/>Directional action training"]
    A2CModel --> A2CLearn["a2c.learn<br/>Policy gradient training"]
    
    DQNLearn --> ModelSave["Model Checkpointing<br/>.pkl persistence"]
    DQN4Learn --> ModelSave
    A2CLearn --> ModelSave
    
    ModelSave --> EvaluationPhase["enjoy_mineral_shards.py<br/>Agent evaluation"]
```

**Sources:** [README.md:58-61](), [README.md:68-79](), [README.md:82-95]()

## Supported Algorithms and Scenarios

The framework implements two primary RL algorithms with different variants and configurations:

| Algorithm | Implementation File | Key Features | Default Configuration |
|-----------|-------------------|--------------|---------------------|
| **A2C** | `a2c/a2c.py` | Parallel environments, Actor-Critic architecture | 4 agents, 2 scripted agents |
| **DQN** | `deepq_mineral_shards.py` | Experience replay, target networks | Single agent, coordinate output |
| **DQN-4Way** | `deepq_mineral_4way.py` | Directional actions, screen shifting | 4 discrete actions, 32x32 resolution |

### Supported Training Scenarios

| Scenario | Map | Primary Script | Algorithm Support |
|----------|-----|----------------|------------------|
| **Mineral Collection** | `CollectMineralShards` | `train_mineral_shards.py` | A2C, DQN |
| **Combat Training** | `DefeatZerglingsAndBanelings` | `train_defeat_zerglings.py` | DQN-4Way |

**Sources:** [README.md:82-95](), [README.md:11-15]()

## Key Dependencies and Integration

The framework is built on top of several key external libraries that form the foundation of its functionality:

- **PySC2**: DeepMind's StarCraft II Learning Environment for agent-environment interaction
- **OpenAI Baselines**: Core RL algorithm implementations and utilities  
- **s2client-proto**: Blizzard's StarCraft II client protocol for game communication
- **TensorFlow 1.3**: Neural network backend for model training and inference

The integration layer manages the communication between these components through environment wrappers, model serialization, and training orchestration scripts.

**Sources:** [README.md:3-7](), [setup.py:16-22]()

## Repository Structure and Navigation

The codebase is organized into focused modules that separate concerns between training orchestration, algorithm implementation, environment management, and evaluation:

- **Training Scripts**: Entry points for different training scenarios and algorithms
- **Algorithm Implementations**: Core RL algorithm logic with neural network architectures  
- **Environment Management**: PySC2 integration and parallel environment utilities
- **Evaluation Tools**: Agent testing, demonstration, and performance analysis
- **Supporting Infrastructure**: NSML integration, data analysis, and development tools

For detailed exploration of specific components, refer to the dedicated sections: [Core Training Pipeline](#3) covers the main training orchestration, [RL Algorithms](#4) provides algorithm-specific documentation, and [Environment Integration](#5) explains the StarCraft II interface layer.

**Sources:** [README.md:1-96](), [setup.py:1-23]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [demo.py](demo.py)
- [requirements.txt](requirements.txt)

</details>



This document provides step-by-step instructions for installing dependencies, configuring the environment, and running your first training session with the pysc2-examples reinforcement learning framework. It covers the essential setup required to train and evaluate RL agents in StarCraft II mini-game environments.

For detailed information about the training algorithms and their implementation, see [RL Algorithms](#4). For advanced environment configuration and parallel training setup, see [Environment Integration](#5).

## System Requirements and Dependencies

The pysc2-examples framework requires several core dependencies that must be installed in a specific order to ensure compatibility.

### Core Dependencies Overview

```mermaid
graph TD
    subgraph "External Dependencies"
        SC2["StarCraft II Game Engine"]
        MAPS["Game Maps<br/>• Mini Games<br/>• Ladder Maps"]
    end
    
    subgraph "Python Libraries"
        PYSC2["PySC2<br/>deepmind/pysc2"]
        BASELINES["OpenAI Baselines<br/>openai/baselines"]
        TF["TensorFlow 1.3+"]
        NUMPY["NumPy"]
        ABSL["absl-py"]
        CLOUD["cloudpickle"]
    end
    
    subgraph "Training Framework"
        TRAIN["train_mineral_shards.py"]
        ENJOY["enjoy_mineral_shards.py"]
        DEMO["demo.py"]
    end
    
    SC2 --> PYSC2
    MAPS --> PYSC2
    PYSC2 --> TRAIN
    BASELINES --> TRAIN
    TF --> BASELINES
    NUMPY --> BASELINES
    ABSL --> TRAIN
    CLOUD --> BASELINES
    
    TRAIN --> ENJOY
    PYSC2 --> DEMO
```

Sources: [README.md:1-96](), [requirements.txt:1-6](), [Dockerfile:1-53]()

## Installation Process

The installation follows a three-phase approach: Python dependencies, StarCraft II game installation, and map downloads.

### Phase 1: Python Dependencies

Install the required Python libraries using pip. The framework depends on specific versions to ensure compatibility.

```bash
# Install PySC2 from source
pip install git+https://github.com/deepmind/pysc2

# Install OpenAI Baselines from source  
pip install git+https://github.com/openai/baselines

# Install additional dependencies
pip install numpy tensorflow absl-py cloudpickle
```

The complete dependency list is maintained in [requirements.txt:1-6]().

### Phase 2: StarCraft II Installation

#### Windows and macOS
Purchase and install StarCraft II from Battle.net, or use the free Starter Edition:
- Download from: http://us.battle.net/sc2/en/legacy-of-the-void/

#### Linux
Download the Linux client and extract to the default location:

```bash
# Download StarCraft II Linux client
wget http://blzdistsc2-a.akamaihd.net/Linux/SC2.3.16.1.zip

# Extract to default location (~/StarCraftII/)
unzip -P iagreetotheeula SC2.3.16.1.zip
```

Sources: [README.md:34-49](), [Dockerfile:17-21]()

### Phase 3: Map Installation

Download and extract the required maps to the StarCraft II Maps directory:

```bash
# Download mini games (required for training)
wget https://github.com/deepmind/pysc2/releases/download/v1.2/mini_games.zip

# Download ladder maps (optional)
wget http://blzdistsc2-a.akamaihd.net/MapPacks/Melee.zip

# Extract to Maps directory
unzip mini_games.zip -d ~/StarCraftII/Maps/
unzip -P iagreetotheeula Melee.zip -d ~/StarCraftII/Maps/
```

Sources: [README.md:50-54](), [Dockerfile:23-35]()

## Quick Start Training

### Basic Training Setup

The framework provides immediate training capabilities through the main training script `train_mineral_shards.py`. This script supports multiple algorithms and configuration options.

```mermaid
flowchart TD
    START["python train_mineral_shards.py"] --> ALG{"Algorithm Selection"}
    
    ALG -->|"--algorithm=a2c"| A2C_SETUP["A2C Configuration<br/>• SubprocVecEnv<br/>• Multiple Agents<br/>• CnnPolicy"]
    ALG -->|"--algorithm=deepq"| DQN_SETUP["DQN Configuration<br/>• SC2Env Single Agent<br/>• Experience Replay<br/>• CNN-to-MLP Network"]
    
    A2C_SETUP --> A2C_TRAIN["A2C Training Loop<br/>a2c.learn()"]
    DQN_SETUP --> DQN_TRAIN["DQN Training Loop<br/>deepq_*.learn()"]
    
    A2C_TRAIN --> CHECKPOINT["Model Checkpointing<br/>Best Performance Saving"]
    DQN_TRAIN --> CHECKPOINT
    
    CHECKPOINT --> EVAL["Evaluation<br/>enjoy_mineral_shards.py"]
```

Sources: [README.md:56-79](), [train_mineral_shards.py]()

### Training Commands

#### A2C Algorithm Training
```bash
# Basic A2C training
python train_mineral_shards.py --algorithm=a2c

# A2C with custom configuration
python train_mineral_shards.py --algorithm=a2c --num_agents=2 --num_scripts=2 --timesteps=2000000
```

#### DQN Algorithm Training  
```bash
# Basic DQN training
python train_mineral_shards.py --algorithm=deepq

# DQN with advanced features
python train_mineral_shards.py --algorithm=deepq --prioritized=True --dueling=True --timesteps=2000000 --exploration_fraction=0.2
```

Sources: [README.md:58-79]()

## Configuration Parameters

The training system accepts numerous configuration parameters to customize the learning process:

| Parameter | Description | Default Value | Type |
|-----------|-------------|---------------|------|
| `map` | Gym Environment | `CollectMineralShards` | string |
| `log` | Logging type | `tensorboard` | string |
| `algorithm` | RL Algorithm | `a2c` | string |
| `timesteps` | Total training steps | `2000000` | int |
| `exploration_fraction` | Exploration fraction (DQN) | `0.5` | float |
| `prioritized` | Use prioritized replay (DQN) | `False` | boolean |
| `dueling` | Use dueling network (DQN) | `False` | boolean |
| `lr` | Learning rate | `0.0005` | float |
| `num_agents` | Number of agents (A2C) | `4` | int |
| `num_scripts` | Number of scripted agents (A2C) | `4` | int |
| `nsteps` | Steps per policy update | `20` | int |

Sources: [README.md:82-95]()

## Verification and Testing

### Basic Functionality Test

Run the demo script to verify installation:

```bash
python demo.py
```

This script uses `SubprocVecEnv` from [demo.py:58]() to create a simple environment and executes random actions using the `construct_action` function defined in [demo.py:25-35]().

### Training Verification

Start a short training session to verify the system:

```bash
# Quick A2C test (reduced timesteps)
python train_mineral_shards.py --algorithm=a2c --timesteps=10000

# Quick DQN test  
python train_mineral_shards.py --algorithm=deepq --timesteps=10000
```

### Model Evaluation

After training, evaluate the learned policy:

```bash
python enjoy_mineral_shards.py
```

This loads the saved model and runs evaluation episodes in the environment.

Sources: [README.md:62-66](), [demo.py:56-83]()

## Docker Installation (Alternative)

For containerized deployment, use the provided Dockerfile which automates the entire installation process:

```bash
# Build the Docker image
docker build -t pysc2-examples .

# Run training in container
docker run --gpus all -it pysc2-examples python train_mineral_shards.py --algorithm=a2c
```

The Dockerfile installs StarCraft II version 4.0.2 and all required maps automatically, as defined in [Dockerfile:17-35]().

Sources: [Dockerfile:1-53]()

## Next Steps

Once you have successfully completed the setup and run your first training session:

1. Explore different algorithms and their parameters - see [RL Algorithms](#4)
2. Understand the training pipeline architecture - see [Core Training Pipeline](#3)  
3. Learn about parallel environment configuration - see [Environment Integration](#5)
4. Set up evaluation and testing workflows - see [Evaluation and Testing](#7)

The framework is now ready for experimentation with reinforcement learning in StarCraft II environments.

---

# Page: Core Training Pipeline

# Core Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_mineral_shards.py](train_mineral_shards.py)

</details>



## Purpose and Scope

The core training pipeline serves as the primary orchestrator for training reinforcement learning agents in the StarCraft II environment. This system provides a unified command-line interface for executing different RL algorithms (A2C, DeepQ variants) while handling environment configuration, logging, and model persistence. The pipeline is implemented in `train_mineral_shards.py` and acts as the main entry point for most training workflows.

For alternative training approaches, see [Alternative Main Script](#6.1) and [Defeat Zerglings Training](#6.2). For detailed algorithm implementations, see [RL Algorithms](#4).

## Command Line Interface and Configuration

The training pipeline uses the `absl.flags` system to provide comprehensive configuration options. The system supports multiple algorithms and extensive hyperparameter tuning through command-line arguments.

### Core Configuration Flags

| Flag | Type | Default | Purpose |
|------|------|---------|---------|
| `map` | string | "CollectMineralShards" | StarCraft II map selection |
| `algorithm` | string | "a2c" | RL algorithm choice (a2c, deepq, deepq-4way) |
| `timesteps` | integer | 2000000 | Total training steps |
| `exploration_fraction` | float | 0.5 | DQN exploration schedule |
| `lr` | float | 0.0005 | Learning rate (randomized if 0) |
| `num_agents` | integer | 4 | Parallel agents for A2C |
| `nsteps` | integer | 20 | Batch steps for A2C |

### Training Pipeline Configuration Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> FLAGS["FLAGS(sys.argv)"]
    FLAGS --> PRINT["Print Configuration"]
    PRINT --> LR_CHECK{"lr == 0?"}
    LR_CHECK -->|Yes| RANDOM_LR["Generate Random LR"]
    LR_CHECK -->|No| LR_ROUND["Round LR to 8 decimals"]
    RANDOM_LR --> LR_ROUND
    LR_ROUND --> LOGDIR_SETUP["Setup Log Directory"]
    LOGDIR_SETUP --> LOGGER_CONFIG["Configure Logger"]
    LOGGER_CONFIG --> ALGO_BRANCH["Algorithm Branch Selection"]
```

Sources: [train_mineral_shards.py:25-91]()

## Algorithm Selection and Training Branches

The pipeline implements three distinct training paths based on the `algorithm` flag. Each path configures different environment parameters, neural network architectures, and learning procedures.

### Algorithm Branching Logic

```mermaid
flowchart TD
    MAIN["main()"] --> ALGO_CHECK{"FLAGS.algorithm"}
    
    ALGO_CHECK -->|"deepq"| DEEPQ_SETUP["DeepQ Setup"]
    ALGO_CHECK -->|"deepq-4way"| DEEPQ4_SETUP["DeepQ-4way Setup"]
    ALGO_CHECK -->|"a2c"| A2C_SETUP["A2C Setup"]
    
    DEEPQ_SETUP --> SC2_ENV_16["SC2Env(screen=16, minimap=16)"]
    DEEPQ4_SETUP --> SC2_ENV_32["SC2Env(screen=32, minimap=32)"]
    A2C_SETUP --> SUBPROC_VEC["SubprocVecEnv"]
    
    SC2_ENV_16 --> CNN_MODEL_16["cnn_to_mlp model"]
    SC2_ENV_32 --> CNN_MODEL_32["cnn_to_mlp model"]
    SUBPROC_VEC --> CNN_POLICY["CnnPolicy"]
    
    CNN_MODEL_16 --> DEEPQ_LEARN["deepq_mineral_shards.learn()"]
    CNN_MODEL_32 --> DEEPQ4_LEARN["deepq_mineral_4way.learn()"]
    CNN_POLICY --> A2C_LEARN["a2c.learn()"]
    
    DEEPQ_LEARN --> DEEPQ_SAVE["Save X/Y models"]
    DEEPQ4_LEARN --> DEEPQ4_SAVE["Save single model"]
    A2C_LEARN --> A2C_CALLBACK["A2C callback handling"]
```

Sources: [train_mineral_shards.py:92-180]()

## Environment Configuration by Algorithm

Each algorithm variant requires specific environment configurations optimized for its learning characteristics.

### DeepQ Standard Configuration
- **Resolution**: 16x16 screen and minimap
- **Interface**: Single agent format with Terran race
- **Visualization**: Enabled for monitoring
- **Actions**: Dual output (X/Y coordinates) with 16 actions each

[train_mineral_shards.py:94-125]()

### DeepQ-4way Configuration  
- **Resolution**: 32x32 screen and minimap (higher fidelity)
- **Interface**: Single agent format
- **Actions**: 4 discrete directional movements
- **Model**: Single output head for action selection

[train_mineral_shards.py:128-156]()

### A2C Configuration
- **Environment**: Vectorized parallel environments via `SubprocVecEnv`
- **Agents**: Configurable number of RL and scripted agents
- **Timesteps**: Fixed at 10M timesteps with 4x division
- **Policy**: Convolutional neural network policy

[train_mineral_shards.py:158-180]()

## Model Persistence and Performance Tracking

The training pipeline implements performance-based model saving through callback functions. Models are saved only when they achieve better performance than previous iterations.

### Model Persistence System

```mermaid
sequenceDiagram
    participant Train as "Training Loop"
    participant Callback as "Callback Function"
    participant FS as "File System"
    participant Global as "Global State"
    
    Train->>Callback: "Episode completion"
    Callback->>Callback: "Check mean_100ep_reward"
    
    alt "Performance Improved"
        Callback->>Global: "Update max_mean_reward"
        Callback->>FS: "Create models directory"
        
        alt "Previous model exists"
            Callback->>FS: "Delete last_filename"
        end
        
        Callback->>FS: "Save new best model"
        Callback->>Global: "Update last_filename"
    end
```

### Callback Function Implementations

The system includes three specialized callback functions:

**`deepq_callback`**: Manages dual model persistence for X/Y coordinate prediction
- Saves separate models for X and Y coordinate prediction
- File pattern: `models/deepq/mineral_{x,y}_{score}.pkl`

**`deepq_4way_callback`**: Handles single model persistence for directional actions  
- Saves unified action model
- File pattern: `models/deepq-4way/mineral_{score}.pkl`

**`a2c_callback`**: Manages actor-critic model persistence
- Saves complete policy model
- File pattern: `models/a2c/mineral_{score}.pkl`

Sources: [train_mineral_shards.py:182-289]()

## Logging and Monitoring Integration

The pipeline integrates with TensorBoard and stdout logging systems for comprehensive training monitoring.

### Logging Configuration Matrix

| Algorithm | Log Directory Pattern | Key Metrics |
|-----------|----------------------|-------------|
| deepq | `tensorboard/mineral/deepq/{timesteps}_{exploration}_{flags}/{timestamp}` | Q-values, loss, reward |
| deepq-4way | `tensorboard/mineral/deepq-4way/{timesteps}_{exploration}_{flags}/{timestamp}` | Q-values, loss, reward |
| a2c | `tensorboard/mineral/a2c/{timesteps}_n{agents}_s{scripts}_nsteps{nsteps}/lr{lr}/{timestamp}` | Policy loss, value loss, entropy |

The logging system supports two output formats:
- **TensorBoard**: Structured logging with visualization capabilities
- **Human**: Console output for debugging and development

Sources: [train_mineral_shards.py:64-91]()

## Integration Points

The core training pipeline integrates with several key system components:

### External Dependencies
- **PySC2**: StarCraft II environment interface via `sc2_env.SC2Env`
- **Baselines**: Neural network architectures via `cnn_to_mlp`
- **Custom Components**: Algorithm implementations (`a2c.a2c`, `deepq_mineral_shards`, `deepq_mineral_4way`)

### Internal Component Relationships

```mermaid
graph TD
    TRAIN["train_mineral_shards.py"] --> SC2_ENV["sc2_env.SC2Env"]
    TRAIN --> SUBPROC["SubprocVecEnv"]
    TRAIN --> A2C_LEARN["a2c.learn"]
    TRAIN --> DEEPQ_LEARN["deepq_mineral_shards.learn"]
    TRAIN --> DEEPQ4_LEARN["deepq_mineral_4way.learn"]
    
    TRAIN --> CNN_TO_MLP["cnn_to_mlp"]
    TRAIN --> CNN_POLICY["CnnPolicy"]
    
    TRAIN --> TENSORBOARD["TensorBoardOutputFormat"]
    TRAIN --> HUMAN_LOG["HumanOutputFormat"]
    
    A2C_LEARN --> SUBPROC
    DEEPQ_LEARN --> SC2_ENV
    DEEPQ4_LEARN --> SC2_ENV
    
    CNN_POLICY --> A2C_LEARN
    CNN_TO_MLP --> DEEPQ_LEARN
    CNN_TO_MLP --> DEEPQ4_LEARN
```

Sources: [train_mineral_shards.py:1-17]()

## Execution Flow Summary

The training pipeline follows a structured execution pattern:
1. Parse command-line arguments and validate configuration
2. Setup logging infrastructure (TensorBoard or console)
3. Branch to algorithm-specific setup and environment configuration  
4. Initialize neural network architecture appropriate for chosen algorithm
5. Execute training loop with performance monitoring
6. Save best-performing models through callback mechanism
7. Clean up and terminate training process

This centralized approach provides consistent training workflows while supporting multiple RL algorithms and experimental configurations.

Sources: [train_mineral_shards.py:46-292]()

---

# Page: RL Algorithms

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c/a2c.py](a2c/a2c.py)
- [a2c/policies.py](a2c/policies.py)
- [deepq_mineral_4way.py](deepq_mineral_4way.py)
- [deepq_mineral_shards.py](deepq_mineral_shards.py)

</details>



This document covers the reinforcement learning algorithms implemented in the pysc2-examples framework. The system provides two main algorithm families: Advantage Actor-Critic (A2C) and Deep Q-Networks (DQN), each tailored for StarCraft II environment integration through PySC2.

For information about the training pipeline that orchestrates these algorithms, see [Core Training Pipeline](#3). For environment setup and integration details, see [Environment Integration](#5).

## Algorithm Architecture Overview

The RL algorithms in this framework are designed with modular components that interface with StarCraft II through specialized action spaces and observation processing.

```mermaid
graph TB
    subgraph "A2C Algorithm"
        A2C_Model["Model Class<br/>a2c.py:30-252"]
        A2C_Runner["Runner Class<br/>a2c.py:254-627"]
        A2C_Policy["CnnPolicy Class<br/>policies.py:10-124"]
    end
    
    subgraph "DQN Algorithms"
        DQN_Shards["deepq_mineral_shards<br/>learn function"]
        DQN_4way["deepq_mineral_4way<br/>learn function"]
        ActWrapper["ActWrapper Class<br/>Model Persistence"]
    end
    
    subgraph "Neural Networks"
        CNN_Policy["CNN Architecture<br/>Conv + FC layers"]
        Q_Networks["Q-Network Models<br/>cnn_to_mlp"]
    end
    
    subgraph "Environment Interface"
        SC2_Actions["sc2_actions.FunctionCall<br/>Action Construction"]
        Observations["Feature Processing<br/>Screen/Minimap"]
    end
    
    A2C_Model --> A2C_Runner
    A2C_Model --> A2C_Policy
    A2C_Policy --> CNN_Policy
    
    DQN_Shards --> ActWrapper
    DQN_4way --> ActWrapper
    DQN_Shards --> Q_Networks
    DQN_4way --> Q_Networks
    
    A2C_Runner --> SC2_Actions
    ActWrapper --> SC2_Actions
    
    CNN_Policy --> Observations
    Q_Networks --> Observations
```

Sources: [a2c/a2c.py:30-252](), [a2c/a2c.py:254-627](), [a2c/policies.py:10-124](), [deepq_mineral_shards.py:97-414](), [deepq_mineral_4way.py:98-496]()

## A2C (Advantage Actor-Critic) Implementation

The A2C implementation consists of three main components that work together to provide policy gradient learning with value function baselines.

### Core Components

| Component | Class | Purpose | Key Features |
|-----------|-------|---------|--------------|
| Training Model | `Model` | Neural network management and training | Multi-head policy, value function, gradient computation |
| Environment Runner | `Runner` | Environment interaction and data collection | Parallel environments, scripted agent integration |
| Policy Network | `CnnPolicy` | CNN-based policy architecture | Spatial action selection, value estimation |

### Model Architecture

The `Model` class implements the core A2C training loop with specialized handling for StarCraft II action spaces:

```mermaid
graph LR
    subgraph "Model Class Structure"
        Init["__init__<br/>Network Setup"]
        Train["train function<br/>Parameter Updates"]
        SaveLoad["save/load<br/>Model Persistence"]
    end
    
    subgraph "Action Heads"
        BaseAction["Base Action<br/>3 discrete actions"]
        XY0["Coordinate XY0<br/>1024 positions"]
        XY1["Coordinate XY1<br/>1024 positions"]
    end
    
    subgraph "Loss Components"
        PolicyLoss["Policy Loss<br/>pg_loss"]
        ValueLoss["Value Loss<br/>vf_loss"]
        Entropy["Entropy Loss<br/>entropy"]
    end
    
    Init --> BaseAction
    Init --> XY0
    Init --> XY1
    
    Train --> PolicyLoss
    Train --> ValueLoss
    Train --> Entropy
```

Sources: [a2c/a2c.py:30-252]()

The model supports mixed training with both scripted agents and learning agents through a masking mechanism [a2c/a2c.py:77-89]().

### Runner Environment Management

The `Runner` class manages parallel environment execution and integrates scripted agent behavior:

```mermaid
graph TD
    subgraph "Runner Execution Flow"
        Reset["Environment Reset<br/>runner.env.reset()"]
        Step["Model Step<br/>model.step()"]
        ScriptLogic["Scripted Agent Logic<br/>common.solve_tsp()"]
        ActionConstruct["Action Construction<br/>construct_action()"]
        EnvStep["Environment Step<br/>env.step()"]
        DataCollection["Data Collection<br/>mb_obs, mb_actions"]
    end
    
    Reset --> Step
    Step --> ScriptLogic
    ScriptLogic --> ActionConstruct
    ActionConstruct --> EnvStep
    EnvStep --> DataCollection
    DataCollection --> Step
```

Sources: [a2c/a2c.py:438-627]()

Key features include:
- Parallel environment execution with `nenv` environments [a2c/a2c.py:268]()
- Integration of scripted agents for the first `nscripts` environments [a2c/a2c.py:465-467]()
- TSP-based path planning through `common.solve_tsp()` [a2c/a2c.py:477-483]()

### Policy Network Architecture

The `CnnPolicy` class defines a CNN-based architecture optimized for spatial decision making:

```mermaid
graph TB
    subgraph "CnnPolicy Architecture"
        Input["Input Tensor<br/>32x32x(3*nstack)"]
        Conv1["Conv Layer c1<br/>32 filters, 5x5"]
        Conv2["Conv Layer c2<br/>64 filters, 3x3"]
        
        subgraph "Policy Heads"
            PI1["Base Policy pi1<br/>3 actions"]
            XY0_Head["XY0 Head<br/>32x32 spatial"]
            XY1_Head["XY1 Head<br/>32x32 spatial"]
        end
        
        ValueHead["Value Head<br/>Single output"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> PI1
    Conv2 --> XY0_Head
    Conv2 --> XY1_Head
    Conv2 --> ValueHead
```

Sources: [a2c/policies.py:37-84]()

The network processes observations through shared convolutional layers [a2c/policies.py:40-56]() and outputs multiple action distributions for different action types.

## DQN (Deep Q-Network) Implementation

The framework provides two DQN variants, each optimized for different action representations in the mineral collection task.

### DQN Variants Comparison

| Variant | Action Space | Observation Size | Key Features |
|---------|--------------|------------------|--------------|
| `deepq_mineral_shards` | Continuous X,Y coordinates | 16x16 screen | Separate X/Y Q-networks, dual replay buffers |
| `deepq_mineral_4way` | 4 discrete directions | 32x32 screen | Single Q-network, screen centering logic |

### Coordinate-Based DQN

The `deepq_mineral_shards.py` implementation learns separate Q-functions for X and Y coordinates:

```mermaid
graph LR
    subgraph "Dual Q-Network Architecture"
        ObsInput["Screen Observation<br/>16x16 binary"]
        QNetX["Q-Network X<br/>deepq_x scope"]
        QNetY["Q-Network Y<br/>deepq_y scope"]
        
        subgraph "Training Components"
            BufferX["Replay Buffer X"]
            BufferY["Replay Buffer Y"]
            TargetX["Target Network X"]
            TargetY["Target Network Y"]
        end
    end
    
    ObsInput --> QNetX
    ObsInput --> QNetY
    
    QNetX --> BufferX
    QNetY --> BufferY
    QNetX --> TargetX
    QNetY --> TargetY
```

Sources: [deepq_mineral_shards.py:196-214]()

The implementation maintains separate replay buffers and target networks for each coordinate dimension [deepq_mineral_shards.py:224-241]().

### Directional DQN

The `deepq_mineral_4way.py` implementation uses discrete directional actions with screen centering:

```mermaid
graph TD
    subgraph "4-Way Action Processing"
        PlayerPos["Player Position<br/>player_x, player_y"]
        ScreenCenter["Screen Centering<br/>shift() function"]
        ActionSelect["Action Selection<br/>0=UP, 1=DOWN, 2=LEFT, 3=RIGHT"]
        CoordCalc["Coordinate Calculation<br/>8-unit movement"]
    end
    
    PlayerPos --> ScreenCenter
    ScreenCenter --> ActionSelect
    ActionSelect --> CoordCalc
```

Sources: [deepq_mineral_4way.py:270-279](), [deepq_mineral_4way.py:322-363]()

Key features include:
- Screen centering logic to keep player in view [deepq_mineral_4way.py:270-279]()
- 8-unit movement steps in cardinal directions [deepq_mineral_4way.py:322-363]()
- Single replay buffer for directional actions [deepq_mineral_4way.py:239]()

### ActWrapper Model Persistence

Both DQN implementations use the `ActWrapper` class for model serialization and loading:

```mermaid
graph LR
    subgraph "ActWrapper Functionality"
        SaveMethod["save() method<br/>Model serialization"]
        LoadMethod["load() method<br/>Model restoration"]
        CallMethod["__call__() method<br/>Action inference"]
    end
    
    subgraph "Persistence Format"
        TempDir["Temporary Directory"]
        ZipFile["ZIP Archive"]
        DillPickle["Dill Serialization"]
    end
    
    SaveMethod --> TempDir
    TempDir --> ZipFile
    ZipFile --> DillPickle
    LoadMethod --> DillPickle
```

Sources: [deepq_mineral_shards.py:36-76](), [deepq_mineral_4way.py:36-76]()

## Training Integration

The algorithms integrate with the training pipeline through standardized `learn` functions that handle hyperparameter configuration and training execution.

### Common Training Parameters

| Parameter | A2C Default | DQN Default | Purpose |
|-----------|-------------|-------------|---------|
| `lr` | 0.25 | 5e-4 | Learning rate |
| `gamma` | 0.99 | 1.0 | Discount factor |
| `nsteps` | 20 | N/A | Rollout length (A2C only) |
| `batch_size` | N/A | 32 | Replay batch size (DQN only) |
| `buffer_size` | N/A | 50000 | Replay buffer size (DQN only) |

### Algorithm Selection Flow

```mermaid
graph TD
    subgraph "Training Pipeline Integration"
        TrainStart["Training Start"]
        AlgoChoice{"Algorithm Choice"}
        
        A2CPath["A2C Path<br/>a2c.learn()"]
        DQNShards["DQN Shards<br/>deepq_mineral_shards.learn()"]
        DQN4Way["DQN 4-Way<br/>deepq_mineral_4way.learn()"]
        
        VecEnv["SubprocVecEnv<br/>Parallel Environments"]
        SingleEnv["SC2Env<br/>Single Environment"]
    end
    
    TrainStart --> AlgoChoice
    AlgoChoice --> A2CPath
    AlgoChoice --> DQNShards
    AlgoChoice --> DQN4Way
    
    A2CPath --> VecEnv
    DQNShards --> SingleEnv
    DQN4Way --> SingleEnv
```

Sources: [a2c/a2c.py:629-747](), [deepq_mineral_shards.py:97-414](), [deepq_mineral_4way.py:98-496]()

The A2C implementation supports parallel environments through `SubprocVecEnv`, while DQN variants operate on single environment instances with experience replay for sample efficiency.

---

# Page: A2C (Advantage Actor-Critic)

# A2C (Advantage Actor-Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c/a2c.py](a2c/a2c.py)
- [a2c/policies.py](a2c/policies.py)

</details>



## Purpose and Scope

This document covers the A2C (Advantage Actor-Critic) reinforcement learning algorithm implementation specifically designed for StarCraft II training through PySC2. The A2C system provides the primary RL algorithm for training agents in the mineral collection task, featuring a CNN-based policy network with specialized action outputs for StarCraft II's coordinate-based action space.

For information about Deep Q-Networks used in this framework, see [4.2](#4.2). For general training pipeline documentation, see [3](#3). For environment integration details, see [5](#5).

## A2C System Architecture

The A2C implementation consists of three main components that work together to train agents in parallel StarCraft II environments:

### A2C System Components

```mermaid
graph TD
    subgraph "a2c/a2c.py"
        MODEL["Model Class<br/>TensorFlow Session Management<br/>Loss Computation"]
        RUNNER["Runner Class<br/>Environment Interaction<br/>Experience Collection"]
        LEARN["learn() Function<br/>Training Loop Orchestration"]
    end
    
    subgraph "a2c/policies.py"
        CNNPOLICY["CnnPolicy Class<br/>Neural Network Architecture<br/>Action/Value Prediction"]
    end
    
    subgraph "Parallel Environment System"
        VECENV["SubprocVecEnv<br/>Multiple SC2 Instances"]
        SCRIPTED["Scripted Agents<br/>TSP-based Logic"]
        RLENV["RL Training Envs<br/>A2C Learning"]
    end
    
    LEARN --> MODEL
    LEARN --> RUNNER
    MODEL --> CNNPOLICY
    RUNNER --> VECENV
    VECENV --> SCRIPTED
    VECENV --> RLENV
    RUNNER --> SCRIPTED
    
    MODEL --> RUNNER
    RUNNER --> MODEL
```

Sources: [a2c/a2c.py:30-252](), [a2c/a2c.py:254-627](), [a2c/a2c.py:629-747](), [a2c/policies.py:10-124]()

## Neural Network Architecture

The A2C system uses a specialized CNN policy network designed for StarCraft II's spatial action space:

### CnnPolicy Network Structure

```mermaid
graph TD
    INPUT["Input: 32x32x12<br/>Stacked Observations"]
    
    subgraph "Feature Extraction"
        CONV1["conv('c1')<br/>32 filters, 5x5, stride=1<br/>Output: 32x32x32"]
        CONV2["conv('c2')<br/>64 filters, 3x3, stride=1<br/>Output: 32x32x64"]
    end
    
    subgraph "Action Heads"
        BASE["Base Action Head<br/>fc(256) → fc(3)<br/>Move/Attack/NoOp"]
        XY0["XY0 Coordinate Head<br/>conv(1x1) → flatten<br/>1024 spatial locations"]
        XY1["XY1 Coordinate Head<br/>conv(1x1) → flatten<br/>1024 spatial locations"]
    end
    
    subgraph "Value Function"
        VALUE["Value Head<br/>fc(256) → fc(1)<br/>State Value Estimate"]
    end
    
    INPUT --> CONV1
    CONV1 --> CONV2
    CONV2 --> BASE
    CONV2 --> XY0
    CONV2 --> XY1
    CONV2 --> VALUE
```

Sources: [a2c/policies.py:37-85]()

### Policy Network Implementation Details

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Input Shape | `(32, 32, 3 * nstack)` | Stacked observations with marine positions |
| Conv Layer 1 | 32 filters, 5x5 kernel, SAME padding | Initial feature extraction |
| Conv Layer 2 | 64 filters, 3x3 kernel, SAME padding | Higher-level features |
| Base Actions | 3 outputs (move marine 0/1, no-op) | High-level action selection |
| XY0/XY1 Heads | 1024 outputs each (32×32 grid) | Spatial coordinate selection |
| Value Function | Single scalar output | State value estimation |

Sources: [a2c/policies.py:20-66](), [a2c/policies.py:69-84]()

## Training Process and Experience Collection

The A2C training process combines parallel environment interaction with mixed scripted/RL agent training:

### Training Loop Flow

```mermaid
sequenceDiagram
    participant LEARN as "learn()"
    participant MODEL as "Model"
    participant RUNNER as "Runner"
    participant ENV as "SubprocVecEnv"
    participant SCRIPT as "Scripted Agents"
    
    LEARN->>MODEL: Initialize TensorFlow session
    LEARN->>RUNNER: Create runner with model
    
    loop Training Updates
        LEARN->>RUNNER: runner.run()
        RUNNER->>MODEL: model.step() for actions
        RUNNER->>ENV: Execute actions in parallel
        ENV->>SCRIPT: Update scripted agent actions
        ENV-->>RUNNER: Observations, rewards, dones
        RUNNER->>RUNNER: Collect experience batch
        RUNNER-->>LEARN: Return experience batch
        LEARN->>MODEL: model.train() with batch
        MODEL->>MODEL: Compute gradients and update
    end
```

Sources: [a2c/a2c.py:685-694](), [a2c/a2c.py:438-627]()

### Mixed Agent Training System

The A2C implementation uses a unique mixed training approach that combines scripted agents with RL agents:

```mermaid
graph LR
    subgraph "Environment Processes"
        SCRIPT_ENV["Scripted Agents<br/>Envs 0 to n_scripts-1<br/>TSP-based Logic"]
        RL_ENV["RL Agents<br/>Envs n_scripts to n_procs-1<br/>A2C Learning"]
    end
    
    subgraph "Action Masking"
        SCRIPT_MASK["script_mask<br/>Zeros for scripted envs<br/>Ones for RL envs"]
        WEIGHT["pac_weight<br/>Gradient weighting<br/>based on mask"]
    end
    
    subgraph "Loss Computation"
        PG_LOSS["Policy Gradient Loss<br/>Weighted by advantages"]
        VF_LOSS["Value Function Loss<br/>TD error minimization"]
        ENT_LOSS["Entropy Loss<br/>Exploration bonus"]
    end
    
    SCRIPT_ENV --> SCRIPT_MASK
    RL_ENV --> SCRIPT_MASK
    SCRIPT_MASK --> WEIGHT
    WEIGHT --> PG_LOSS
    PG_LOSS --> VF_LOSS
    VF_LOSS --> ENT_LOSS
```

Sources: [a2c/a2c.py:77-89](), [a2c/a2c.py:464-502](), [a2c/a2c.py:635-637]()

## Action Construction and StarCraft II Integration

The A2C system transforms neural network outputs into valid StarCraft II actions through a specialized action construction process:

### Action Construction Pipeline

```mermaid
graph TD
    subgraph "Neural Network Outputs"
        PI1["pi1: Base Action Logits<br/>Shape: (n_env, 3)"]
        PI_XY0["pi_xy0: XY0 Coordinate Logits<br/>Shape: (n_env, 1024)"]
        PI_XY1["pi_xy1: XY1 Coordinate Logits<br/>Shape: (n_env, 1024)"]
    end
    
    subgraph "Action Selection"
        BASE_ACT["base_actions = argmax(pi1 * mask)"]
        XY0_SEL["xy0 = argmax(pi_xy0)"]
        XY1_SEL["xy1 = argmax(pi_xy1)"]
    end
    
    subgraph "Coordinate Conversion"
        COORD_CONV["x0 = xy0 % 32<br/>y0 = xy0 // 32<br/>x1 = xy1 % 32<br/>y1 = xy1 // 32"]
    end
    
    subgraph "SC2 Action Construction"
        CONTROL_GROUP["Control Group Recall<br/>FunctionCall(4, [[0], [group_id]])"]
        MOVE_CMD["Move Command<br/>FunctionCall(331, [[0], [x, y]])"]
        NO_OP["No Operation<br/>FunctionCall(0, [])"]
    end
    
    PI1 --> BASE_ACT
    PI_XY0 --> XY0_SEL
    PI_XY1 --> XY1_SEL
    XY0_SEL --> COORD_CONV
    XY1_SEL --> COORD_CONV
    BASE_ACT --> CONTROL_GROUP
    COORD_CONV --> MOVE_CMD
    BASE_ACT --> NO_OP
```

Sources: [a2c/a2c.py:452-461](), [a2c/a2c.py:372-436](), [a2c/a2c.py:408-434]()

## Loss Function and Training Objectives

The A2C model optimizes multiple loss components simultaneously:

### Multi-Head Loss Computation

| Loss Component | Formula | Purpose |
|----------------|---------|---------|
| Policy Gradient | `ADV * neglogpac` | Learn better actions from advantages |
| XY0 Coordinate | `ADV * logpac_xy0 * xy0_mask` | Spatial action selection for marine 0 |
| XY1 Coordinate | `ADV * logpac_xy1 * xy1_mask` | Spatial action selection for marine 1 |
| Value Function | `mse(vf_masked, TD_TARGET)` | Accurate value estimation |
| Entropy Bonus | `cat_entropy(pi) * ent_coef` | Encourage exploration |

Sources: [a2c/a2c.py:126-148](), [a2c/a2c.py:92-124]()

### Gradient Masking for Mixed Training

The system uses sophisticated gradient masking to handle mixed scripted/RL training:

```mermaid
graph TD
    subgraph "Gradient Masking System"
        SCRIPT_MASK["script_mask<br/>Shape: (n_envs*n_steps, 1)<br/>0 for scripted, 1 for RL"]
        PAC_WEIGHT["pac_weight = script_mask * (softmax(pi) - 1.0) + 1.0"]
        MASKED_LOSS["neglogpac *= stop_gradient(pac_weight)"]
    end
    
    subgraph "Value Function Masking"
        VF_R["vf_r = script_mask_inverse * TD_TARGET"]
        VF_MASKED["vf_masked = vf * script_mask + vf_r"]
        VF_LOSS["vf_loss = mse(vf_masked, TD_TARGET)"]
    end
    
    SCRIPT_MASK --> PAC_WEIGHT
    PAC_WEIGHT --> MASKED_LOSS
    SCRIPT_MASK --> VF_R
    VF_R --> VF_MASKED
    VF_MASKED --> VF_LOSS
```

Sources: [a2c/a2c.py:77-89](), [a2c/a2c.py:132-142]()

## Model Configuration and Hyperparameters

The A2C model provides extensive configuration options for training customization:

### Training Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `nprocs` | 32 | Total parallel environments |
| `nscripts` | 16 | Number of scripted agent environments |
| `nsteps` | 20 | Steps per environment per update |
| `nstack` | 4 | Number of stacked observations |
| `lr` | 0.25 | Learning rate |
| `ent_coef` | 0.1 | Entropy coefficient |
| `vf_coef` | 0.5 | Value function coefficient |
| `max_grad_norm` | 0.001 | Gradient clipping threshold |
| `gamma` | 0.99 | Discount factor |

Sources: [a2c/a2c.py:31-49](), [a2c/a2c.py:629-647]()

### Optimizer Configuration

The system uses RMSProp optimizer with separate optimizers for different action heads:

```mermaid
graph TD
    subgraph "Optimizer Setup"
        MAIN_OPT["Main RMSProp<br/>lr=0.25, decay=0.99, epsilon=1e-5"]
        XY0_OPT["XY0 RMSProp<br/>Same parameters, separate state"]
        XY1_OPT["XY1 RMSProp<br/>Same parameters, separate state"]
    end
    
    subgraph "Parameter Groups"
        COMMON_PARAMS["params_common<br/>Shared conv layers"]
        XY0_PARAMS["params_xy0<br/>XY0 head + common"]
        XY1_PARAMS["params_xy1<br/>XY1 head + common"]
    end
    
    MAIN_OPT --> COMMON_PARAMS
    XY0_OPT --> XY0_PARAMS
    XY1_OPT --> XY1_PARAMS
    COMMON_PARAMS --> XY0_PARAMS
    COMMON_PARAMS --> XY1_PARAMS
```

Sources: [a2c/a2c.py:155-198](), [a2c/a2c.py:163-179]()

## Integration with Parallel Environments

The A2C system manages complex interactions with parallel StarCraft II environments through the `Runner` class:

### Environment State Management

```mermaid
graph TD
    subgraph "Runner State Tracking"
        OBS["obs: Current observations<br/>Shape: (n_env, 32, 32, 12)"]
        MARINES["xy_per_marine: Marine positions<br/>Dict per environment"]
        GROUPS["control_groups: Unit groupings"]
        SELECTED["selected: Currently selected units"]
        ACTIONS["action_queue: Scripted action sequences"]
    end
    
    subgraph "Update Cycle"
        UPDATE_OBS["update_obs(): Process new observations"]
        UPDATE_AVAIL["update_available(): Valid action masking"]
        CONSTRUCT["construct_action(): Build SC2 actions"]
        STEP_ENV["env.step(): Execute in StarCraft II"]
    end
    
    OBS --> UPDATE_OBS
    UPDATE_OBS --> UPDATE_AVAIL
    UPDATE_AVAIL --> CONSTRUCT
    CONSTRUCT --> STEP_ENV
    STEP_ENV --> OBS
```

Sources: [a2c/a2c.py:254-301](), [a2c/a2c.py:302-320](), [a2c/a2c.py:321-337]()

The A2C implementation provides a comprehensive solution for training StarCraft II agents with mixed scripted/RL training, specialized spatial action outputs, and robust parallel environment management.

---

# Page: Deep Q-Networks (DQN)

# Deep Q-Networks (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepq_mineral_4way.py](deepq_mineral_4way.py)
- [deepq_mineral_shards.py](deepq_mineral_shards.py)
- [defeat_zerglings/dqfd.py](defeat_zerglings/dqfd.py)

</details>



## Purpose and Scope

This document covers the Deep Q-Network (DQN) implementations in the pysc2-examples framework for training StarCraft II agents. The framework provides three distinct DQN variants optimized for different scenarios and action spaces. For information about the A2C algorithm implementation, see [A2C (Advantage Actor-Critic)](#4.1). For details about the overall training pipeline that orchestrates these algorithms, see [Core Training Pipeline](#3).

## System Overview

The DQN system consists of three main implementations, each tailored for specific StarCraft II scenarios and action representations:

| Implementation | File | Action Space | Resolution | Primary Use Case |
|---|---|---|---|---|
| Coordinate-based DQN | `deepq_mineral_shards.py` | Dual X/Y coordinates | 16x16 | Mineral shard collection with precise positioning |
| Directional DQN | `deepq_mineral_4way.py` | 4 discrete directions | 32x32 | Mineral shard collection with movement commands |
| DQfD (DQN from Demonstrations) | `defeat_zerglings/dqfd.py` | 3 discrete actions | 64x64 | Zergling combat with demonstration learning |

### DQN System Architecture

```mermaid
graph TB
    subgraph "Training Entry Points"
        TMS["train_mineral_shards.py"]
        TDZ["train_defeat_zerglings.py"]
        MAIN["main.py"]
    end
    
    subgraph "DQN Implementations"
        DMS["deepq_mineral_shards.py<br/>learn()"]
        D4W["deepq_mineral_4way.py<br/>learn()"]
        DQFD["defeat_zerglings/dqfd.py<br/>learn()"]
    end
    
    subgraph "Core Components"
        AW["ActWrapper<br/>Model Persistence"]
        RB["ReplayBuffer<br/>Experience Storage"]
        PRB["PrioritizedReplayBuffer<br/>Priority Sampling"]
        LS["LinearSchedule<br/>Exploration Schedule"]
    end
    
    subgraph "Neural Networks"
        QFUNC["q_func<br/>CNN-to-MLP Architecture"]
        TARGET["Target Network<br/>Stable Q-learning"]
    end
    
    subgraph "Environment Interface"
        SC2ENV["SC2Env<br/>StarCraft II Environment"]
        OBS["Observation Processing<br/>Screen Features"]
        ACT["Action Construction<br/>SC2 Function Calls"]
    end
    
    TMS --> DMS
    TDZ --> DQFD
    MAIN --> D4W
    
    DMS --> AW
    D4W --> AW
    DQFD --> AW
    
    DMS --> RB
    DMS --> PRB
    D4W --> RB
    D4W --> PRB
    DQFD --> RB
    DQFD --> PRB
    
    DMS --> LS
    D4W --> LS
    DQFD --> LS
    
    DMS --> QFUNC
    D4W --> QFUNC
    DQFD --> QFUNC
    
    QFUNC --> TARGET
    
    DMS --> SC2ENV
    D4W --> SC2ENV
    DQFD --> SC2ENV
    
    SC2ENV --> OBS
    SC2ENV --> ACT
```

Sources: [deepq_mineral_shards.py:1-446](), [deepq_mineral_4way.py:1-532](), [defeat_zerglings/dqfd.py:1-419]()

## Implementation Variants

### Coordinate-based DQN (deepq_mineral_shards.py)

The coordinate-based implementation uses dual Q-networks to predict X and Y coordinates independently for precise unit positioning.

**Key Features:**
- Dual Q-networks (`act_x`, `act_y`) for coordinate prediction
- 16x16 screen resolution with neutral unit detection
- Separate replay buffers for X and Y coordinate learning
- Direct coordinate output for `Move_screen` actions

**Action Space:**
```python
# Each network outputs coordinates in [0, 15] range
action_x = act_x(screen_observation)  # X coordinate
action_y = act_y(screen_observation)  # Y coordinate
coord = [action_x, action_y]  # Final movement target
```

Sources: [deepq_mineral_shards.py:196-214](), [deepq_mineral_shards.py:295-304]()

### Directional DQN (deepq_mineral_4way.py)

The directional implementation uses discrete movement actions with screen shifting to maintain player-centered view.

**Key Features:**
- 4 discrete actions: UP, DOWN, LEFT, RIGHT
- 32x32 screen resolution with screen shifting logic
- Player-centered observation space
- Fixed movement distances (8 units per action)

**Action Mapping:**
```python
# Action space: [0=UP, 1=DOWN, 2=LEFT, 3=RIGHT]
if action == 0:      # UP
    coord = [player[0], player[1] - 8]
elif action == 1:    # DOWN
    coord = [player[0], player[1] + 8]
elif action == 2:    # LEFT
    coord = [player[0] - 8, player[1]]
elif action == 3:    # RIGHT
    coord = [player[0] + 8, player[1]]
```

Sources: [deepq_mineral_4way.py:322-363](), [deepq_mineral_4way.py:510-531]()

### DQfD Implementation (defeat_zerglings/dqfd.py)

The DQN from Demonstrations variant incorporates expert demonstrations for improved learning in combat scenarios.

**Key Features:**
- 3 discrete actions for marine unit control
- 64x64 screen resolution for detailed unit management
- Integration with `common.py` utilities for unit selection
- Demonstration replay buffer support

Sources: [defeat_zerglings/dqfd.py:114-138](), [defeat_zerglings/dqfd.py:294-305]()

## Core Components

### ActWrapper Class

The `ActWrapper` class provides model persistence functionality across all DQN implementations:

```mermaid
graph LR
    subgraph "ActWrapper Interface"
        AW["ActWrapper"]
        SAVE["save()"]
        LOAD["load()"]
        CALL["__call__()"]
    end
    
    subgraph "Persistence Mechanism"
        DILL["dill.dump()"]
        ZIP["zipfile.ZipFile"]
        TEMP["tempfile.TemporaryDirectory"]
    end
    
    subgraph "TensorFlow Integration"
        SESS["tf.Session"]
        SAVESTATE["U.save_state()"]
        LOADSTATE["U.load_state()"]
    end
    
    AW --> SAVE
    AW --> LOAD
    AW --> CALL
    
    SAVE --> DILL
    SAVE --> ZIP
    SAVE --> TEMP
    
    LOAD --> DILL
    LOAD --> ZIP
    LOAD --> TEMP
    
    SAVE --> SAVESTATE
    LOAD --> LOADSTATE
    LOADSTATE --> SESS
    SAVESTATE --> SESS
```

Sources: [deepq_mineral_shards.py:36-76](), [deepq_mineral_4way.py:36-76](), [defeat_zerglings/dqfd.py:52-92]()

### Training Process Flow

The DQN training process follows a consistent pattern across all implementations:

```mermaid
sequenceDiagram
    participant ENV as "SC2Env"
    participant AGENT as "DQN Agent"
    participant REPLAY as "ReplayBuffer"
    participant QNET as "Q-Network"
    participant TARGET as "Target Network"
    
    ENV->>AGENT: "Initial observation"
    
    loop Training Steps
        AGENT->>QNET: "Forward pass"
        QNET-->>AGENT: "Q-values"
        AGENT->>AGENT: "Epsilon-greedy action selection"
        AGENT->>ENV: "Execute action"
        ENV-->>AGENT: "Next observation, reward, done"
        AGENT->>REPLAY: "Store transition"
        
        alt Learning Step
            REPLAY->>AGENT: "Sample batch"
            AGENT->>QNET: "Compute Q-values"
            AGENT->>TARGET: "Compute target Q-values"
            AGENT->>QNET: "Backpropagation"
        end
        
        alt Target Update
            QNET->>TARGET: "Copy parameters"
        end
        
        alt Checkpoint
            AGENT->>AGENT: "Save best model"
        end
    end
```

Sources: [deepq_mineral_shards.py:272-414](), [deepq_mineral_4way.py:286-496](), [defeat_zerglings/dqfd.py:268-418]()

## Training Configuration

### Hyperparameters

All DQN implementations share common hyperparameter patterns:

| Parameter | Default Value | Purpose |
|---|---|---|
| `lr` | 5e-4 | Adam optimizer learning rate |
| `max_timesteps` | 100000 | Total training steps |
| `buffer_size` | 50000 | Replay buffer capacity |
| `exploration_fraction` | 0.1 | Fraction of training for exploration annealing |
| `exploration_final_eps` | 0.02 | Final epsilon value |
| `train_freq` | 1 | Training frequency (steps) |
| `batch_size` | 32 | Minibatch size |
| `learning_starts` | 1000 | Steps before learning begins |
| `gamma` | 1.0 | Discount factor |
| `target_network_update_freq` | 500 | Target network update frequency |

Sources: [deepq_mineral_shards.py:97-120](), [deepq_mineral_4way.py:98-121](), [defeat_zerglings/dqfd.py:114-137]()

### Observation Processing

Each implementation processes StarCraft II observations differently:

**Coordinate DQN:**
- Extracts neutral units (minerals) from `player_relative` feature
- Creates binary mask: `(player_relative == _PLAYER_NEUTRAL).astype(int)`
- Tracks player position for action execution

**Directional DQN:**
- Uses screen shifting to maintain player-centered view
- Applies `shift()` function to keep player at center
- Maintains 32x32 observation window

**DQfD:**
- Processes full 64x64 screen resolution
- Integrates with common utilities for unit management
- Handles marine selection and combat actions

Sources: [deepq_mineral_shards.py:259-264](), [deepq_mineral_4way.py:263-278](), [defeat_zerglings/dqfd.py:256-260]()

## Model Management

### Checkpoint System

The DQN implementations use performance-based model checkpointing:

```mermaid
graph TD
    subgraph "Performance Tracking"
        ER["episode_rewards"]
        MR["mean_100ep_reward"]
        SMR["saved_mean_reward"]
    end
    
    subgraph "Checkpoint Decision"
        CHECK["checkpoint_freq reached?"]
        IMPROVE["mean_reward > saved_mean_reward?"]
        SAVE["U.save_state(model_file)"]
    end
    
    subgraph "Model Restoration"
        TRAINED["Training complete"]
        RESTORE["U.load_state(model_file)"]
        BEST["Best model restored"]
    end
    
    ER --> MR
    MR --> CHECK
    CHECK --> IMPROVE
    IMPROVE --> SAVE
    SAVE --> SMR
    
    TRAINED --> RESTORE
    RESTORE --> BEST
```

Sources: [deepq_mineral_shards.py:400-412](), [deepq_mineral_4way.py:480-494](), [defeat_zerglings/dqfd.py:402-416]()

### Model Loading and Evaluation

The `ActWrapper.load()` method enables model loading for evaluation:

```python
# Load trained model
act_wrapper = ActWrapper.load(
    path="model/mineral_shards.pkl",
    act_params=act_params,
    num_cpu=16
)

# Use for inference
action = act_wrapper(observation)
```

Sources: [deepq_mineral_shards.py:42-56](), [deepq_mineral_4way.py:42-56](), [defeat_zerglings/dqfd.py:58-72]()

---

# Page: Advanced Optimization Methods

# Advanced Optimization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c/kfac.py](a2c/kfac.py)
- [profile_diagram.pdf](profile_diagram.pdf)

</details>



This document covers the advanced optimization techniques implemented in the pysc2-examples framework, specifically focusing on the Kronecker-Factored Approximate Curvature (K-FAC) optimizer. This page details the implementation of second-order optimization methods that enhance the training efficiency of reinforcement learning algorithms.

For information about the core A2C algorithm implementation, see [A2C (Advantage Actor-Critic)](#4.1). For Deep Q-Networks implementation details, see [Deep Q-Networks (DQN)](#4.2).

## K-FAC Optimization Overview

The framework implements K-FAC (Kronecker-Factored Approximate Curvature), a sophisticated second-order optimization method that approximates the Fisher Information Matrix using Kronecker-factored approximations. This approach provides better convergence properties compared to first-order methods while maintaining computational efficiency.

The K-FAC implementation supports advanced features including:
- Factored damping for improved numerical stability
- Channel factorization for convolutional layers
- Asynchronous statistics computation
- Homogeneous coordinate representation for bias parameters

```mermaid
graph TD
    KO["KfacOptimizer"] --> CS["compute_stats()"]
    KO --> AS["apply_stats()"]
    KO --> GSE["getStatsEigen()"]
    KO --> CSE["computeStatsEigen()"]
    KO --> GP["getKfacPrecondUpdates()"]
    
    CS --> GF["getFactors()"]
    CS --> GS["getStats()"]
    
    AS --> ACS["_apply_stats()"]
    ACS --> EMA["Exponential Moving Average"]
    ACS --> SA["Simple Averaging"]
    
    GSE --> EV["Eigenvalue Variables"]
    GSE --> EVC["Eigenvector Variables"]
    
    CSE --> SVD["Singular Value Decomposition"]
    CSE --> SE["Self-Adjoint Eigendecomposition"]
    
    GP --> GM["gmatmul Operations"]
    GP --> FD["Factored Damping"]
    GP --> GC["Gradient Clipping"]
```

**K-FAC Optimizer Architecture**

Sources: [a2c/kfac.py:11-55]()

## KfacOptimizer Class Structure

The `KfacOptimizer` class serves as the main interface for K-FAC optimization, managing the complex interplay between Fisher information approximation, eigendecomposition, and gradient preconditioning.

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | float | 0.01 | Base learning rate for optimization |
| `momentum` | float | 0.9 | Momentum coefficient for updates |
| `clip_kl` | float | 0.01 | KL divergence clipping threshold |
| `kfac_update` | int | 2 | Frequency of K-FAC factor updates |
| `stats_accum_iter` | int | 60 | Iterations for statistics accumulation |
| `epsilon` | float | 1e-2 | Damping parameter for numerical stability |
| `stats_decay` | float | 0.95 | Decay rate for exponential moving average |
| `factored_damping` | bool | False | Enable factored damping approach |
| `channel_fac` | bool | False | Enable channel factorization for conv layers |

The optimizer maintains several state variables for tracking training progress and managing updates:

```mermaid
graph LR
    subgraph "State Variables"
        SGD["sgd_step"] 
        GS["global_step"]
        CS["cold_step"] 
        FS["factor_step"]
        SS["stats_step"]
        VFV["vFv"]
    end
    
    subgraph "Data Structures"
        FACTORS["factors{}"]
        STATS["stats{}"]
        SE["stats_eigen{}"]
        PV["param_vars[]"]
    end
    
    SGD --> FACTORS
    FS --> SE
    SS --> STATS
    VFV --> GS
```

**K-FAC State Management**

Sources: [a2c/kfac.py:41-55]()

## Statistics Computation and Factor Analysis

The K-FAC algorithm requires computing and maintaining statistics about the neural network's activations and gradients. The `getFactors()` method performs automatic differentiation graph analysis to identify factorizable operations.

### Supported Operations

The implementation supports factorization for specific operation types defined in `KFAC_OPS`:

- `MatMul`: Matrix multiplication operations
- `Conv2D`: 2D convolution operations  
- `BiasAdd`: Bias addition operations

```mermaid
flowchart TD
    GR["Gradient Tensor"] --> SO["searchFactors()"]
    SO --> BOP["Backprop Operation"]
    BOP --> FOP["Forward Operation"]
    
    FOP --> MT{{"MatMul"}}
    FOP --> CV{{"Conv2D"}}
    FOP --> BA{{"BiasAdd"}}
    FOP --> UK{{"Unknown Op"}}
    
    MT --> FT["Forward Tensors"]
    MT --> BT["Backward Tensors"]
    
    CV --> FT
    CV --> BT
    CV --> PS["Patch Extraction"]
    
    BA --> BT
    BA --> HC["Homogeneous Coords"]
    
    UK --> BA["Block Approximation"]
```

**Factor Extraction Process**

The factor extraction process analyzes the computational graph to identify tensors that can be factorized using Kronecker products. For convolutional layers, the method extracts image patches and applies appropriate transformations based on the operation type.

Sources: [a2c/kfac.py:56-179]()

## Statistics Management and Eigendecomposition

### Statistics Variable Creation

The `getStats()` method creates and manages TensorFlow variables for storing covariance statistics. These variables are created on CPU to facilitate eigendecomposition computations.

```mermaid
graph TD
    subgraph "Statistics Creation"
        SV["Statistics Variables"]
        FCS["fprop_concat_stats"]
        BCS["bprop_concat_stats"]
    end
    
    subgraph "Covariance Computation"
        AC["Activation Covariance"]
        GC["Gradient Covariance"]
        MM["MatMul Operations"]
    end
    
    subgraph "Special Handling"
        CF["Channel Factorization"]
        HC["Homogeneous Coordinates"]
        BD["Block Diagonal Approximation"]
    end
    
    SV --> FCS
    SV --> BCS
    
    FCS --> AC
    BCS --> GC
    
    AC --> MM
    GC --> MM
    
    CF --> AC
    HC --> AC
    BD --> GC
```

**Statistics Variable Management**

### Eigendecomposition Process

The eigendecomposition is performed using `tf.self_adjoint_eig()` for symmetric matrices. The implementation supports both synchronous and asynchronous eigendecomposition modes.

```mermaid
sequenceDiagram
    participant CO as "computeStatsEigen()"
    participant TF as "TensorFlow"
    participant CPU as "CPU Device"
    participant ASE as "applyStatsEigen()"
    
    CO->>CPU: Place operations on CPU
    CO->>TF: tf.self_adjoint_eig(stats_var)
    TF-->>CO: eigenvalues, eigenvectors
    CO->>CO: Cast to float32 if needed
    CO->>ASE: Update eigen variables
    ASE->>ASE: Increment factor_step
```

**Eigendecomposition Workflow**

Sources: [a2c/kfac.py:181-282](), [a2c/kfac.py:536-614]()

## Gradient Preconditioning and Application

The core functionality of K-FAC lies in preconditioning gradients using the computed Fisher information approximation. The `getKfacPrecondUpdates()` method transforms gradients from Euclidean space to the natural gradient space.

### Preconditioning Pipeline

```mermaid
flowchart TD
    GR["Raw Gradients"] --> RS["Reshape"]
    RS --> PE["Project to Eigen Space"]
    PE --> FD["Apply Factored Damping"]
    FD --> PB["Project Back"]
    PB --> RC["Restore Shape"]
    RC --> GC["Gradient Clipping"]
    GC --> UG["Updated Gradients"]
    
    subgraph "Damping Computation"
        FD --> ND["Normal Damping"]
        FD --> FDP["Factored Damping"]
        FDP --> TN["Trace Norm Adjustment"]
    end
    
    subgraph "Clipping"
        GC --> VFV["Compute vFv"]
        GC --> KL["KL Clip Scaling"]
    end
```

**Gradient Preconditioning Pipeline**

### Factored Damping Strategy

When `factored_damping` is enabled, the optimizer computes per-factor damping coefficients based on trace norm ratios:

| Number of Factors | Damping Strategy |
|-------------------|------------------|
| 1 | Standard damping: `ε + λ` |
| 2 | Square root adjustment: `√(e_norm₁/e_norm₂)` |
| >2 | Generalized adjustment: `(e_norm^(n-1) / ∏e_norm_others)^(1/n)` |

Sources: [a2c/kfac.py:616-799]()

## Training Integration and Update Schedule

The K-FAC optimizer integrates with the training pipeline through a carefully orchestrated update schedule that balances computational efficiency with optimization effectiveness.

### Update Schedule

```mermaid
gantt
    title K-FAC Update Timeline
    dateFormat X
    axisFormat %s
    
    section Cold Start
    SGD Updates     :0, 100
    
    section Warm-up
    Stats Accumulation :100, 160
    
    section Full K-FAC
    Stats Updates   :160, 320
    Factor Updates  :162, 320
    Precond Updates :162, 320
```

**Training Phase Timeline**

### Application Methods

The optimizer provides two main application methods:

1. **`apply_gradients()`**: Full K-FAC optimization with automatic phase management
2. **`apply_gradients_kfac()`**: Direct K-FAC application (used internally)

```mermaid
flowchart TD
    AG["apply_gradients()"] --> CS{{"Cold Start?"}}
    CS -->|Yes| SGD["SGD with cold_lr"]
    CS -->|No| KFAC["apply_gradients_kfac()"]
    
    KFAC --> US["Update Stats"]
    KFAC --> UF["Update Factors"]
    KFAC --> PG["Precondition Gradients"]
    KFAC --> MO["Momentum Optimizer"]
    
    SGD --> IS["Increment sgd_step"]
    MO --> IS
```

**Training Application Flow**

The integration supports both synchronous and asynchronous modes. In asynchronous mode, eigendecomposition is performed on separate queue runners to avoid blocking the main training loop.

Sources: [a2c/kfac.py:809-927]()

---

# Page: Environment Integration

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/common.py](common/common.py)
- [common/vec_env/subproc_vec_env.py](common/vec_env/subproc_vec_env.py)
- [tests/scripted_test.py](tests/scripted_test.py)

</details>



This document covers how the pysc2-examples framework integrates with StarCraft II through the PySC2 library and manages multiple parallel environments for efficient reinforcement learning training. It explains the core environment abstractions, configuration systems, and the interface between RL algorithms and the StarCraft II game engine.

For detailed information about parallel environment management specifically, see [Parallel Environment Management](#5.1). For StarCraft II interface utilities and scripted logic, see [StarCraft II Interface and Utilities](#5.2).

## Environment Architecture Overview

The framework implements a multi-layered environment architecture that abstracts StarCraft II game interactions for RL training:

```mermaid
graph TD
    subgraph "RL Training Layer"
        ALG["RL Algorithms<br/>(A2C, DQN)"]
    end
    
    subgraph "Environment Abstraction Layer"
        SVE["SubprocVecEnv<br/>Parallel Environment Manager"]
        WORKER["worker() functions<br/>Process-level Environment Handlers"]
    end
    
    subgraph "PySC2 Integration Layer"
        SC2ENV["sc2_env.SC2Env<br/>Individual Environment Instance"]
        AIFMT["AgentInterfaceFormat<br/>Screen/Minimap Configuration"]
    end
    
    subgraph "StarCraft II Game Engine"
        SC2["StarCraft II Client<br/>Game Simulation"]
    end
    
    subgraph "Utilities Layer"
        COMMON["common.py utilities<br/>Action Construction & Observation Processing"]
    end
    
    ALG --> SVE
    SVE --> WORKER
    WORKER --> SC2ENV
    SC2ENV --> AIFMT
    SC2ENV --> SC2
    
    WORKER --> COMMON
    ALG --> COMMON
    
    style ALG fill:#e8f5e8
    style SVE fill:#fff3e0
    style SC2ENV fill:#e3f2fd
    style COMMON fill:#f3e5f5
```

Sources: [common/vec_env/subproc_vec_env.py:1-226](), [common/common.py:1-685](), [tests/scripted_test.py:1-55]()

## Core Environment Components

### SubprocVecEnv Class

The `SubprocVecEnv` class in [common/vec_env/subproc_vec_env.py:145-226]() serves as the primary environment manager for parallel training:

| Method | Purpose | Key Parameters |
|--------|---------|---------------|
| `__init__` | Initialize parallel environments | `nenvs`, `nscripts`, `map_name` |
| `step` | Execute actions across all environments | `actions` |
| `reset` | Reset all environments | None |
| `close` | Shutdown all worker processes | None |
| `action_spec` | Get action specifications | `base_actions` |

### Worker Process Architecture

Each environment runs in a separate process via the `worker` function [common/vec_env/subproc_vec_env.py:14-143](). The worker handles:

- Environment initialization with `sc2_env.SC2Env`
- Action execution and observation processing
- Episode reset and termination logic
- Inter-process communication via `Pipe`

```mermaid
sequenceDiagram
    participant "SubprocVecEnv" as SVE
    participant "Worker Process" as WP
    participant "SC2Env" as SC2
    participant "StarCraft II" as SCII
    
    SVE->>WP: "Send action via Pipe"
    WP->>SC2: "env.step(actions=[action])"
    SC2->>SCII: "Execute in game"
    SCII-->>SC2: "Game state update"
    SC2-->>WP: "TimeStep with observations/rewards"
    WP-->>SVE: "Processed observations via Pipe"
    
    Note over WP,SC2: "Worker processes observations:<br/>- Feature screen extraction<br/>- Control group tracking<br/>- Army count monitoring"
```

Sources: [common/vec_env/subproc_vec_env.py:14-143](), [common/vec_env/subproc_vec_env.py:170-180]()

## Environment Configuration

### Agent Interface Setup

Environment configuration is managed through `sc2_env.AgentInterfaceFormat` [common/vec_env/subproc_vec_env.py:16-21]():

```python
agent_format = sc2_env.AgentInterfaceFormat(
    feature_dimensions=sc2_env.Dimensions(
        screen=(32,32),
        minimap=(32,32)
    )
)
```

### SC2Env Parameters

The `sc2_env.SC2Env` initialization [common/vec_env/subproc_vec_env.py:23-26]() configures:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `agent_interface_format` | `[agent_format]` | Screen/minimap dimensions |
| `map_name` | Configurable | Game scenario (e.g., "DefeatZerglingsAndBanelings") |
| `step_mul` | `2` | Game steps per agent action |

Sources: [common/vec_env/subproc_vec_env.py:16-26](), [tests/scripted_test.py:30-41]()

## Observation Processing Pipeline

The framework extracts and processes multiple observation types from StarCraft II:

```mermaid
flowchart TD
    subgraph "Raw SC2 Observations"
        FS["feature_screen"]
        CG["control_groups"] 
        AA["available_actions"]
        PC["player_common"]
    end
    
    subgraph "Feature Extraction"
        PR["Player Relative<br/>(_PLAYER_RELATIVE)"]
        SEL["Selected Units<br/>(_SELECTED)"]
        AC["Army Count"]
        XY["Unit Positions<br/>(xy_per_marine)"]
    end
    
    subgraph "Processed Output"
        OBS["Observation Arrays<br/>(32x32 grids)"]
        META["Metadata<br/>(army_count, control_groups)"]
        INFO["Action Info<br/>(available_actions)"]
    end
    
    FS --> PR
    FS --> SEL
    PC --> AC
    CG --> XY
    
    PR --> OBS
    SEL --> OBS
    AC --> META
    CG --> META
    AA --> INFO
    
    style FS fill:#e3f2fd
    style OBS fill:#e8f5e8
    style META fill:#fff3e0
```

Sources: [common/vec_env/subproc_vec_env.py:70-80](), [common/vec_env/subproc_vec_env.py:118-131](), [common/common.py:8-16]()

## Action Execution Flow

The action system supports complex multi-step actions through a two-action pattern [common/vec_env/subproc_vec_env.py:41-69]():

1. **Primary Action (`action1`)**: Unit selection or control group operations
2. **Secondary Action (`action2`)**: Movement or attack commands

### Action Processing Logic

```mermaid
graph TD
    A["Receive Action Pair<br/>(action1, action2)"] --> B["Execute action1<br/>env.step(actions=[action1])"]
    B --> C["Check Movement Conditions<br/>(action2 length, coordinates)"]
    C --> D{"Move Action Valid?<br/>(331 in available_actions)"}
    D -->|Yes| E["Execute action2<br/>env.step(actions=[action2])"]
    D -->|No| F["Skip Secondary Action"]
    E --> G["Aggregate Rewards<br/>reward += result.reward"]
    F --> G
    G --> H["Process Observations<br/>Extract features & metadata"]
    H --> I["Return Complete State<br/>(obs, reward, done, info, ...)"]
    
    style A fill:#e3f2fd
    style G fill:#e8f5e8
    style I fill:#fff3e0
```

Sources: [common/vec_env/subproc_vec_env.py:41-69](), [common/vec_env/subproc_vec_env.py:62-68]()

## Environment Lifecycle Management

### Initialization and Reset

The environment lifecycle includes sophisticated unit management through the `common.init()` function [common/common.py:34-127]():

| Phase | Operations | Purpose |
|-------|------------|---------|
| **Unit Discovery** | Extract friendly unit positions | Identify controllable units |
| **Control Group Assignment** | Create groups of 1 unit each | Enable individual unit control |
| **Position Tracking** | Store `xy_per_marine` mapping | Track unit locations |

### Episode Management

Episodes automatically reset when `done = True` [common/vec_env/subproc_vec_env.py:81-90](), triggering:
- Environment reset via `env.reset()`
- Control group reinitialization
- Position tracking reset

Sources: [common/vec_env/subproc_vec_env.py:81-90](), [common/common.py:34-127](), [common/common.py:418-434]()

## Error Handling and Robustness

The system implements several robustness mechanisms:

### Control Group Validation

The `common.check_group_list()` function [common/common.py:418-434]() validates control group integrity by comparing:
- Individual group unit counts
- Total army count from `player_common.army_count`

### Exception Handling

Worker processes include try-catch blocks [common/vec_env/subproc_vec_env.py:63-68]() to handle:
- Invalid action execution
- Communication failures
- Environment state inconsistencies

Sources: [common/common.py:418-434](), [common/vec_env/subproc_vec_env.py:63-68]()

---

# Page: Parallel Environment Management

# Parallel Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/vec_env/subproc_vec_env.py](common/vec_env/subproc_vec_env.py)

</details>



## Purpose and Scope

This document covers the parallel environment management system that enables multiple StarCraft II environments to run concurrently in separate processes. This system is essential for efficient reinforcement learning training by allowing simultaneous collection of experience from multiple game instances. The implementation provides a vectorized interface that abstracts away the complexity of multi-process coordination while maintaining compatibility with the standard gym environment API.

For information about the core StarCraft II interface and utilities, see [StarCraft II Interface and Utilities](#5.2). For details about how this system integrates with specific RL algorithms, see [A2C (Advantage Actor-Critic)](#4.1).

## Architecture Overview

The parallel environment system is built around a subprocess-based architecture where each StarCraft II environment runs in its own process, coordinated by a central `SubprocVecEnv` manager.

### Process Architecture

```mermaid
graph TB
    MainProcess["Main Process<br/>SubprocVecEnv"] 
    
    subgraph "Worker Processes"
        Worker1["Worker Process 1<br/>worker()"]
        Worker2["Worker Process 2<br/>worker()"]
        WorkerN["Worker Process N<br/>worker()"]
    end
    
    subgraph "SC2 Environments"
        SC2Env1["SC2Env Instance 1<br/>sc2_env.SC2Env"]
        SC2Env2["SC2Env Instance 2<br/>sc2_env.SC2Env"]
        SC2EnvN["SC2Env Instance N<br/>sc2_env.SC2Env"]
    end
    
    subgraph "Communication Channels"
        Pipe1["Pipe 1<br/>multiprocessing.Pipe"]
        Pipe2["Pipe 2<br/>multiprocessing.Pipe"]
        PipeN["Pipe N<br/>multiprocessing.Pipe"]
    end
    
    MainProcess --> Pipe1
    MainProcess --> Pipe2
    MainProcess --> PipeN
    
    Pipe1 --> Worker1
    Pipe2 --> Worker2
    PipeN --> WorkerN
    
    Worker1 --> SC2Env1
    Worker2 --> SC2Env2
    WorkerN --> SC2EnvN
```

Sources: [common/vec_env/subproc_vec_env.py:145-206]()

### Class Hierarchy

```mermaid
graph TB
    VecEnv["baselines.common.vec_env.VecEnv<br/>Base Interface"]
    SubprocVecEnv["SubprocVecEnv<br/>Parallel Environment Manager"]
    Process["multiprocessing.Process<br/>Worker Processes"]
    SC2Env["pysc2.env.sc2_env.SC2Env<br/>StarCraft II Environment"]
    
    VecEnv --> SubprocVecEnv
    SubprocVecEnv --> Process
    Process --> SC2Env
```

Sources: [common/vec_env/subproc_vec_env.py:3,145]()

## SubprocVecEnv Implementation

The `SubprocVecEnv` class serves as the central coordinator for multiple parallel StarCraft II environments. It inherits from OpenAI Baselines' `VecEnv` interface, providing a standardized API for vectorized environments.

### Initialization and Process Management

The class initializes multiple worker processes during construction:

```mermaid
sequenceDiagram
    participant Main as "SubprocVecEnv.__init__"
    participant Pipes as "multiprocessing.Pipe"
    participant Processes as "multiprocessing.Process"
    participant Workers as "worker functions"
    
    Main->>Pipes: "Create communication pipes"
    Note over Pipes: "One pipe per environment"
    
    Main->>Processes: "Create worker processes"
    Note over Processes: "Target: worker function"
    
    Main->>Processes: "Start all processes"
    Processes->>Workers: "Begin execution"
    
    Main->>Workers: "Query action/observation spaces"
    Workers-->>Main: "Return space specifications"
```

The initialization process creates bidirectional communication channels and spawns worker processes as shown in [common/vec_env/subproc_vec_env.py:146-168]().

### Core Interface Methods

| Method | Purpose | Communication Pattern |
|--------|---------|---------------------|
| `step()` | Execute actions across all environments | Broadcast actions, collect results |
| `reset()` | Reset all environments | Broadcast reset command, collect initial states |
| `close()` | Shutdown all worker processes | Send close command, join processes |
| `action_spec()` | Query action specifications | Broadcast query, collect specs |

Sources: [common/vec_env/subproc_vec_env.py:170-205]()

## Worker Process Implementation

Each worker process runs the `worker` function, which manages a single StarCraft II environment and responds to commands from the main process.

### Worker Function Structure

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CreateSC2Env
    CreateSC2Env --> WaitCommand
    
    WaitCommand --> ProcessStep : cmd='step'
    WaitCommand --> ProcessReset : cmd='reset'
    WaitCommand --> QuerySpaces : cmd='get_spaces'
    WaitCommand --> QueryActionSpec : cmd='action_spec'
    WaitCommand --> Cleanup : cmd='close'
    
    ProcessStep --> ExecuteActions
    ExecuteActions --> ExtractObservations
    ExtractObservations --> SendResults
    SendResults --> WaitCommand
    
    ProcessReset --> ResetEnvironment
    ResetEnvironment --> InitializeGroups
    InitializeGroups --> SendInitialState
    SendInitialState --> WaitCommand
    
    QuerySpaces --> SendSpaceInfo
    SendSpaceInfo --> WaitCommand
    
    QueryActionSpec --> SendActionSpec
    SendActionSpec --> WaitCommand
    
    Cleanup --> [*]
```

### Environment Configuration

Each worker creates an SC2 environment with specific configuration:

- **Screen/Minimap Resolution**: 32x32 pixels for both dimensions
- **Step Multiplier**: 2 (reduces game speed for easier control)
- **Agent Interface**: Single agent format with feature-based observations

The configuration is defined in [common/vec_env/subproc_vec_env.py:16-26]().

### Action Processing

The worker processes handle a sophisticated action system that supports:

1. **Primary Actions**: Main game actions (selection, movement, etc.)
2. **Secondary Actions**: Follow-up movement commands when applicable
3. **Group Management**: Marine unit grouping and position tracking

Sources: [common/vec_env/subproc_vec_env.py:41-103]()

## Inter-Process Communication Protocol

The communication between the main process and workers follows a command-response pattern using `multiprocessing.Pipe`.

### Command Types

```mermaid
graph LR
    MainProcess["Main Process"] 
    
    subgraph "Commands"
        StepCmd["'step'<br/>Execute actions"]
        ResetCmd["'reset'<br/>Reset environment"]
        SpacesCmd["'get_spaces'<br/>Query spaces"]
        SpecCmd["'action_spec'<br/>Query action spec"]
        CloseCmd["'close'<br/>Shutdown"]
    end
    
    subgraph "Worker Response Data"
        ObsData["Observations<br/>Rewards<br/>Done flags"]
        InfoData["Available actions<br/>Army count<br/>Control groups"]
        PosData["Unit positions<br/>xy_per_marine"]
    end
    
    MainProcess --> StepCmd
    MainProcess --> ResetCmd
    MainProcess --> SpacesCmd
    MainProcess --> SpecCmd
    MainProcess --> CloseCmd
    
    StepCmd --> ObsData
    ResetCmd --> ObsData
    SpacesCmd --> InfoData
    SpecCmd --> InfoData
    CloseCmd --> PosData
```

### Data Flow During Step Operation

The step operation involves complex data processing and synchronization:

1. **Action Distribution**: Main process sends actions to all workers
2. **Parallel Execution**: Each worker executes actions in its SC2 environment
3. **Observation Processing**: Workers extract and process game state
4. **Result Aggregation**: Main process collects and stacks results

The complete data tuple returned includes: observations, rewards, done flags, info dictionaries, army counts, control groups, selected units, and marine positions as shown in [common/vec_env/subproc_vec_env.py:174-180]().

Sources: [common/vec_env/subproc_vec_env.py:32-142]()

## Integration with Common Utilities

The worker processes integrate heavily with the `common.common` module for game-specific logic:

### Marine Group Management

```mermaid
graph TD
    WorkerInit["Worker Initialization"]
    CheckGroups["common.check_group_list()"]
    InitGroups["common.init()"]
    UpdateGroups["common.update_group_list()"]
    
    WorkerInit --> CheckGroups
    CheckGroups -->|"Groups invalid/empty"| InitGroups
    InitGroups --> UpdateGroups
    CheckGroups -->|"Groups valid"| UpdateGroups
    UpdateGroups --> CheckGroups
```

This integration ensures consistent unit management across all parallel environments, with functions called at [common/vec_env/subproc_vec_env.py:36-39,84-87,111-114]().

### Feature Extraction

The worker processes extract specific game features:

- **Player Relative Features**: Enemy unit positions using `_PLAYER_RELATIVE` index
- **Selected Unit Features**: Currently selected units using `_SELECTED` index  
- **Control Group Data**: Unit group assignments and counts
- **Army Statistics**: Total army count from game observations

Sources: [common/vec_env/subproc_vec_env.py:8-11,70-77,95-102,118-125]()

## Performance Considerations

The parallel environment system is designed for efficient training:

- **Asynchronous Processing**: All environments run simultaneously
- **Minimal Data Transfer**: Only essential game state is communicated
- **Memory Efficiency**: Each process maintains its own SC2 environment instance
- **Fault Tolerance**: Individual worker failures don't affect other environments

The system supports variable numbers of parallel environments, configured at initialization time through the `nenvs` parameter in [common/vec_env/subproc_vec_env.py:146]().

Sources: [common/vec_env/subproc_vec_env.py:146-226]()

---

# Page: StarCraft II Interface and Utilities

# StarCraft II Interface and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/common.py](common/common.py)
- [mineral/scripted_agent.py](mineral/scripted_agent.py)
- [tests/scripted_test.py](tests/scripted_test.py)

</details>



This document covers the direct interface layer between the pysc2-examples framework and StarCraft II, including utility functions for game state management, unit control, and scripted agent implementations. This layer provides abstractions for common StarCraft II operations and serves as the foundation for RL agents to interact with the game environment.

For information about parallel environment management and vectorized training, see [Parallel Environment Management](#5.1). For details about core training systems that utilize these interfaces, see [Core Training Pipeline](#3).

## Interface Architecture

The StarCraft II interface is built on top of the PySC2 library and provides several key components for game interaction:

### Core Interface Components

```mermaid
graph TD
    subgraph "PySC2 Foundation"
        SC2ENV["sc2_env.SC2Env"]
        ACTIONS["actions.FUNCTIONS"]
        FEATURES["features.SCREEN_FEATURES"]
        BASEAGENT["base_agent.BaseAgent"]
    end
    
    subgraph "Utility Layer"
        COMMON["common.py"]
        INIT["init()"]
        GROUMGMT["Group Management"]
        TSP["solve_tsp()"]
        SCREENING["Screen Utilities"]
    end
    
    subgraph "Agent Implementations"
        SCRIPTED["scripted_agent.py"]
        COLLECTMINERALS["CollectMineralShards"]
        COLLECTMINERALS2["CollectMineralShards2"]
    end
    
    subgraph "Testing Framework"
        TESTS["scripted_test.py"]
        TESTSCRIPTED["TestScripted"]
    end
    
    SC2ENV --> COMMON
    ACTIONS --> SCRIPTED
    FEATURES --> SCRIPTED
    BASEAGENT --> COLLECTMINERALS
    BASEAGENT --> COLLECTMINERALS2
    
    COMMON --> SCRIPTED
    INIT --> GROUMGMT
    TSP --> COLLECTMINERALS
    SCREENING --> COMMON
    
    SC2ENV --> TESTS
    TESTSCRIPTED --> SC2ENV
    
    COLLECTMINERALS --> TESTS
    COLLECTMINERALS2 --> TESTS
```

Sources: [mineral/scripted_agent.py:1-210](), [common/common.py:1-685](), [tests/scripted_test.py:1-55]()

## Observation and Action Systems

The interface layer handles the translation between StarCraft II's observation space and actionable game commands:

### Feature Processing

| Feature Type | Constant | Purpose |
|--------------|----------|---------|
| Player Relative | `_PLAYER_RELATIVE` | Identifies unit ownership |
| Unit Type | `_UNIT_TYPE` | Distinguishes unit types on screen |
| Selected | `_SELECTED` | Tracks currently selected units |

The system uses these feature constants to process screen observations:

- `_PLAYER_FRIENDLY = 1` - Player's own units
- `_PLAYER_NEUTRAL = 3` - Neutral objects (minerals, beacons)  
- `_PLAYER_HOSTILE = 4` - Enemy units

Sources: [mineral/scripted_agent.py:20-24](), [common/common.py:10-16]()

### Action Construction

```mermaid
graph LR
    subgraph "Action Types"
        NOOP["_NO_OP"]
        MOVE["_MOVE_SCREEN"]
        ATTACK["_ATTACK_SCREEN"]
        SELECT["_SELECT_POINT"]
        SELECTARMY["_SELECT_ARMY"]
        CONTROLGROUP["_SELECT_CONTROL_GROUP"]
    end
    
    subgraph "Action Parameters"
        NOTQUEUED["_NOT_QUEUED"]
        SELECTALL["_SELECT_ALL"]
        CONTROLSET["_CONTROL_GROUP_SET"]
        CONTROLRECALL["_CONTROL_GROUP_RECALL"]
    end
    
    subgraph "Coordinate System"
        SCREENXY["Screen Coordinates [x,y]"]
        BOUNDCHECK["Boundary Validation"]
    end
    
    MOVE --> SCREENXY
    ATTACK --> SCREENXY
    SELECT --> SCREENXY
    SCREENXY --> BOUNDCHECK
    
    MOVE --> NOTQUEUED
    ATTACK --> NOTQUEUED
    CONTROLGROUP --> CONTROLSET
    CONTROLGROUP --> CONTROLRECALL
```

Sources: [mineral/scripted_agent.py:26-38](), [common/common.py:17-32]()

## Unit Management Utilities

### Control Group Management

The `common.py` module provides comprehensive control group management through several key functions:

#### Initialization System

The `init()` function [common/common.py:34-127]() establishes control groups for individual unit management:

1. **Unit Discovery**: Scans screen for friendly units using `player_relative == _PLAYER_FRIENDLY`
2. **Group Assignment**: Assigns units to control groups (0-9) with single unit per group
3. **Control Group Creation**: Uses `_SELECT_POINT` and `_SELECT_CONTROL_GROUP` actions
4. **Position Tracking**: Maintains `xy_per_marine` dictionary for unit positions

#### Group Validation

```mermaid
flowchart TD
    START["check_group_list()"] --> SCAN["Scan Control Groups"]
    SCAN --> COUNT["Count Army Units"]
    COUNT --> COMPARE["Compare with Environment Army Count"]
    COMPARE --> VALID{"Groups Valid?"}
    VALID -->|Yes| RETURN_FALSE["Return False"]
    VALID -->|No| RETURN_TRUE["Return True - Reinit Needed"]
    
    RETURN_TRUE --> REINIT["init() Called"]
    REINIT --> NEWGROUPS["New Control Groups Created"]
```

The `check_group_list()` function [common/common.py:418-434]() validates control group integrity by comparing unit counts between control groups and the environment's army count.

Sources: [common/common.py:34-127](), [common/common.py:418-434]()

### Traveling Salesman Problem Integration

The system incorporates TSP solving for optimal unit movement through the `solve_tsp()` function [common/common.py:130-285]():

#### TSP Algorithm Flow

```mermaid
sequenceDiagram
    participant AGENT as "Agent"
    participant TSP as "solve_tsp()"
    participant SOLVER as "multistart_localsearch"
    participant ACTION as "Action Generator"
    
    AGENT->>TSP: "Current position, targets"
    TSP->>TSP: "Filter targets by partner proximity"
    TSP->>TSP: "Build points array"
    TSP->>SOLVER: "mk_matrix(), distL2"
    SOLVER->>TSP: "Optimal tour"
    TSP->>TSP: "Find next waypoint"
    TSP->>ACTION: "Generate move action"
    ACTION->>AGENT: "Coordinate to move to"
```

The TSP solver uses:
- `mk_matrix()` to create distance matrix
- `distL2` for Euclidean distance calculation  
- `multistart_localsearch()` with 50 iterations for optimization
- Coordination between multiple units to avoid target conflicts

Sources: [common/common.py:130-285](), [mineral/scripted_agent.py:17-18]()

## Scripted Agent Implementations

### CollectMineralShards Agent

The `CollectMineralShards` class [mineral/scripted_agent.py:41-186]() demonstrates advanced unit coordination:

#### Core Agent Logic

```mermaid
stateDiagram-v2
    [*] --> CheckGroups
    CheckGroups --> InitGroups : Groups Invalid
    CheckGroups --> SelectUnit : Groups Valid
    InitGroups --> UpdateGroups
    UpdateGroups --> SelectUnit
    
    SelectUnit --> FindTargets
    FindTargets --> SolveTSP : Multiple Targets
    FindTargets --> MoveToClosest : Single Target
    
    SolveTSP --> CoordinateMovement
    MoveToClosest --> CoordinateMovement
    CoordinateMovement --> [*]
```

#### Multi-Agent Coordination

The agent implements coordination between multiple marine units:
- Maintains `dest_per_marine` dictionary to track unit destinations
- Prevents target conflicts through proximity checking [mineral/scripted_agent.py:93-98]()
- Uses control group switching for multi-unit management [mineral/scripted_agent.py:180-183]()

Sources: [mineral/scripted_agent.py:41-186]()

### Simplified Agent Variant

`CollectMineralShards2` [mineral/scripted_agent.py:188-210]() provides a basic implementation:
- Direct movement to closest mineral without TSP optimization
- Army selection when movement unavailable
- Simplified logic for baseline comparison

Sources: [mineral/scripted_agent.py:188-210]()

## Screen Coordinate Management

### Screen Shifting System

The `shift()` function [common/common.py:440-461]() handles screen viewport management:

| Direction | Matrix Operation | Padding Value |
|-----------|------------------|---------------|
| UP | `np.roll(matrix, -number, axis=0)` | `-2` on bottom |
| DOWN | `np.roll(matrix, number, axis=0)` | `-2` on top |
| LEFT | `np.roll(matrix, -number, axis=1)` | `-2` on right |
| RIGHT | `np.roll(matrix, number, axis=1)` | `-2` on left |

### Marine Selection with Screen Centering

The `select_marine()` function [common/common.py:464-560]() implements intelligent unit selection:

1. **Threat Assessment**: Prioritizes marines under enemy threat (distance ≤ 5)
2. **Formation Management**: Selects marines too close to allies (distance ≤ 3)  
3. **Screen Centering**: Shifts screen to keep selected unit centered
4. **Fallback Selection**: Random control group selection if no priority targets

Sources: [common/common.py:440-461](), [common/common.py:464-560]()

## Testing Framework

### Environment Configuration

The `TestScripted` class [tests/scripted_test.py:24-54]() provides testing infrastructure:

```python
agent_format = sc2_env.AgentInterfaceFormat(
    feature_dimensions=sc2_env.Dimensions(
        screen=(32,32),
        minimap=(32,32)
    )
)
```

Key test parameters:
- **Map**: "DefeatZerglingsAndBanelings"
- **Resolution**: 32x32 screen/minimap
- **Episode Length**: 2000 steps
- **Visualization**: Enabled for debugging

The test framework validates:
- Environment initialization
- Agent-environment interaction
- Feature screen processing
- Action execution

Sources: [tests/scripted_test.py:24-54]()

## Action Execution System

### Marine Combat Actions

The `marine_action()` function [common/common.py:563-684]() implements tactical behavior:

#### Action Types

| Action ID | Behavior | Implementation |
|-----------|----------|----------------|
| 0 | Spacing from allies | Move away from friendly units |
| ≤1 | Attack nearest enemy | `_ATTACK_SCREEN` to closest hostile |
| 2 | Retreat from enemy | Move opposite direction from threat |
| 4 | Move up | Fixed displacement up 3 units |
| 5 | Move down | Fixed displacement down 3 units |
| 6 | Move left | Fixed displacement left 3 units |
| 7 | Move right | Fixed displacement right 3 units |

#### Coordinate Validation

All movement commands include boundary checking to ensure coordinates remain within the 64x64 screen space [common/common.py:605-613]().

Sources: [common/common.py:563-684]()

---

# Page: Additional Training Scripts

# Additional Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [mineral_shards.pkl](mineral_shards.pkl)
- [train_defeat_zerglings.py](train_defeat_zerglings.py)

</details>



This document covers the alternative training entry points available in the pysc2-examples framework beyond the primary training pipeline. These scripts provide specialized training configurations for different scenarios and algorithmic approaches.

For information about the primary training system, see [Core Training Pipeline](#3). For details about the specific algorithms implemented, see [RL Algorithms](#4).

## Overview

The framework provides two additional training scripts that serve as alternatives to the main training pipeline:

- **Alternative Main Script** (`main.py`) - A comprehensive training script supporting multiple algorithms with NSML integration
- **Defeat Zerglings Training** (`train_defeat_zerglings.py`) - A specialized script for training agents on the DefeatZerglingsAndBanelings scenario

These scripts offer different environmental configurations, algorithm combinations, and training parameters compared to the core training system.

## Training Scripts Architecture

```mermaid
graph TB
    subgraph "Training Entry Points"
        MAIN["main.py<br/>Multi-Algorithm Training"]
        ZERG["train_defeat_zerglings.py<br/>Zerglings Scenario"]
        CORE["train_mineral_shards.py<br/>Primary Training"]
    end
    
    subgraph "Algorithm Support"
        A2C_ALG["A2C Algorithm"]
        DQN_ALG["DeepQ Networks"]
        DQFD_ALG["DQfD Algorithm"]
        ACKTR_ALG["ACKTR Algorithm"]
    end
    
    subgraph "Environment Configurations"
        MINERAL_ENV["CollectMineralShards<br/>16x16 / 32x32"]
        ZERGLING_ENV["DefeatZerglingsAndBanelings<br/>Default Resolution"]
        VEC_ENV["SubprocVecEnv<br/>Parallel Environments"]
    end
    
    subgraph "Integration Systems"
        NSML_SYS["NSML Integration"]
        TB_LOG["TensorBoard Logging"]
        MODEL_SAVE["Model Checkpointing"]
    end
    
    MAIN --> A2C_ALG
    MAIN --> DQN_ALG
    MAIN --> MINERAL_ENV
    MAIN --> VEC_ENV
    MAIN --> NSML_SYS
    
    ZERG --> DQN_ALG
    ZERG --> DQFD_ALG
    ZERG --> ACKTR_ALG
    ZERG --> ZERGLING_ENV
    
    CORE --> A2C_ALG
    CORE --> DQN_ALG
    CORE --> MINERAL_ENV
    
    A2C_ALG --> TB_LOG
    DQN_ALG --> TB_LOG
    DQFD_ALG --> TB_LOG
    
    MAIN --> MODEL_SAVE
    ZERG --> MODEL_SAVE
    CORE --> MODEL_SAVE
```

Sources: [main.py:1-285](), [train_defeat_zerglings.py:1-174]()

## Script Comparison

| Feature | main.py | train_defeat_zerglings.py |
|---------|---------|---------------------------|
| **Primary Map** | CollectMineralShards | DefeatZerglingsAndBanelings |
| **Algorithms** | deepq, deepq-4way, a2c | deepq, acktr |
| **Screen Resolution** | 16x16 (deepq), 32x32 (deepq-4way) | Default resolution |
| **Parallel Environments** | Yes (A2C via SubprocVecEnv) | No |
| **NSML Integration** | Yes | No |
| **DQfD Support** | No | Yes |
| **Random Learning Rate** | Yes | No |
| **Model Directory** | `/home/nsml/models/` | `./models/` |

Sources: [main.py:37-53](), [main.py:108-191](), [train_defeat_zerglings.py:23-30](), [train_defeat_zerglings.py:74-103]()

## Alternative Main Script Flow

```mermaid
flowchart TD
    START["main.py Execution"] --> FLAGS["Parse Command Flags"]
    FLAGS --> LR_CHECK{"Learning Rate == 0?"}
    
    LR_CHECK -->|Yes| RANDOM_LR["Generate Random LR<br/>0.00001 to 0.001"]
    LR_CHECK -->|No| ALG_SELECT["Algorithm Selection"]
    RANDOM_LR --> ALG_SELECT
    
    ALG_SELECT --> DEEPQ_CHECK{"Algorithm == 'deepq'?"}
    ALG_SELECT --> DEEPQ4_CHECK{"Algorithm == 'deepq-4way'?"}
    ALG_SELECT --> A2C_CHECK{"Algorithm == 'a2c'?"}
    
    DEEPQ_CHECK -->|Yes| DEEPQ_ENV["SC2Env Setup<br/>16x16 resolution<br/>CollectMineralShards"]
    DEEPQ4_CHECK -->|Yes| DEEPQ4_ENV["SC2Env Setup<br/>32x32 resolution<br/>CollectMineralShards"]
    A2C_CHECK -->|Yes| A2C_ENV["SubprocVecEnv Setup<br/>Multiple Agents"]
    
    DEEPQ_ENV --> DEEPQ_MODEL["CNN-to-MLP Model<br/>16 Actions (X,Y coordinates)"]
    DEEPQ4_ENV --> DEEPQ4_MODEL["CNN-to-MLP Model<br/>4 Actions (Directional)"]
    A2C_ENV --> A2C_MODEL["CnnPolicy Model<br/>Actor-Critic"]
    
    DEEPQ_MODEL --> DEEPQ_LEARN["deepq_mineral_shards.learn"]
    DEEPQ4_MODEL --> DEEPQ4_LEARN["deepq_mineral_4way.learn"]
    A2C_MODEL --> A2C_LEARN["a2c.learn"]
    
    DEEPQ_LEARN --> DEEPQ_CB["deepq_callback<br/>Model Saving"]
    DEEPQ4_LEARN --> DEEPQ4_CB["deepq_4way_callback<br/>Model Saving"]
    A2C_LEARN --> A2C_CB["a2c_callback<br/>NSML Integration"]
    
    DEEPQ_CB --> SAVE_MODEL["Save mineral_shards.pkl"]
    DEEPQ4_CB --> SAVE_MODEL
    A2C_CB --> NSML_SAVE["nsml.save()"]
```

Sources: [main.py:62-191](), [main.py:195-283]()

## Defeat Zerglings Training Flow

```mermaid
flowchart TD
    START["train_defeat_zerglings.py"] --> FLAGS["Parse Command Flags"]
    FLAGS --> LOG_SETUP["Setup Logging<br/>TensorBoard or Stdout"]
    
    LOG_SETUP --> ENV_SETUP["SC2Env Setup<br/>DefeatZerglingsAndBanelings<br/>visualize=True"]
    
    ENV_SETUP --> MODEL_CREATE["Create CNN Model<br/>convs=[(32,8,4), (64,4,2), (64,3,1)]<br/>hiddens=[256]<br/>dueling=True"]
    
    MODEL_CREATE --> DQFD_LEARN["dqfd.learn<br/>num_actions=3<br/>buffer_size=100000<br/>prioritized_replay=True"]
    
    DQFD_LEARN --> CALLBACK["deepq_callback<br/>Performance Monitoring"]
    
    CALLBACK --> PERF_CHECK{"Performance > Max?"}
    PERF_CHECK -->|Yes| SAVE_BEST["Save Best Model<br/>models/deepq/zergling_X.pkl"]
    PERF_CHECK -->|No| CONTINUE["Continue Training"]
    
    SAVE_BEST --> DELETE_OLD["Delete Previous Model"]
    DELETE_OLD --> CONTINUE
    CONTINUE --> DQFD_LEARN
    
    DQFD_LEARN --> FINAL_SAVE["Save Final Model<br/>defeat_zerglings.pkl"]
```

Sources: [train_defeat_zerglings.py:39-103](), [train_defeat_zerglings.py:105-137]()

## Configuration Differences

### Environment Configuration

The scripts differ significantly in their environment setup:

**main.py Environment Setup:**
- Uses different screen resolutions based on algorithm: 16x16 for `deepq`, 32x32 for `deepq-4way`
- Supports parallel environments through `SubprocVecEnv` for A2C training
- Configurable step multiplier (`step_mul = 8`)

**train_defeat_zerglings.py Environment Setup:**
- Fixed to DefeatZerglingsAndBanelings map
- Uses visualization by default (`visualize=True`)
- Lower step multiplier (`step_mul = 1`) for more precise control
- Fixed episode length (`steps = 2000`)

Sources: [main.py:108-176](), [train_defeat_zerglings.py:74-78]()

### Algorithm-Specific Parameters

```mermaid
graph LR
    subgraph "main.py Algorithms"
        MAIN_DQN["DeepQ<br/>16 actions<br/>buffer_size=10000<br/>train_freq=4"]
        MAIN_DQN4["DeepQ-4way<br/>4 actions<br/>buffer_size=10000<br/>train_freq=4"]
        MAIN_A2C["A2C<br/>parallel environments<br/>configurable agents"]
    end
    
    subgraph "train_defeat_zerglings.py"
        ZERG_DQN["DQfD<br/>3 actions<br/>buffer_size=100000<br/>train_freq=2"]
        ZERG_ACKTR["ACKTR<br/>supported but not implemented"]
    end
    
    subgraph "Common Parameters"
        GAMMA["gamma=0.99"]
        PRIORITY["prioritized_replay=True"]
        TARGET_UPDATE["target_network_update_freq=1000"]
    end
    
    MAIN_DQN --> GAMMA
    MAIN_DQN4 --> GAMMA
    ZERG_DQN --> GAMMA
    
    MAIN_DQN --> PRIORITY
    MAIN_DQN4 --> PRIORITY
    ZERG_DQN --> PRIORITY
    
    MAIN_DQN --> TARGET_UPDATE
    MAIN_DQN4 --> TARGET_UPDATE
    ZERG_DQN --> TARGET_UPDATE
```

Sources: [main.py:120-134](), [main.py:149-163](), [train_defeat_zerglings.py:86-101]()

### Callback System Differences

Both scripts implement performance-based model saving but with different approaches:

**main.py Callbacks:**
- Separate callbacks for each algorithm (`deepq_callback`, `deepq_4way_callback`, `a2c_callback`)
- Saves models with performance scores in filenames
- A2C callback integrates with NSML for experiment tracking
- Supports dual model saving for coordinate-based DQN (X and Y networks)

**train_defeat_zerglings.py Callbacks:**
- Single callback function with conditional logic
- Creates algorithm-specific directory structure
- Implements file cleanup (removes previous best models)
- Uses ActWrapper for model serialization

Sources: [main.py:195-283](), [train_defeat_zerglings.py:105-170]()

## Integration with Main System

These additional training scripts complement the main training pipeline by providing:

1. **Specialized Scenarios** - Different maps and objectives for diverse training experiences
2. **Algorithm Variations** - Support for DQfD and different DQN variants not available in the main pipeline
3. **Development Flexibility** - Alternative configurations for experimentation and research
4. **Platform Integration** - NSML support for cloud-based training and experiment management

The scripts share common components with the main system including neural network architectures, environment wrappers, and logging infrastructure, ensuring consistency across the training ecosystem.

Sources: [main.py:1-28](), [train_defeat_zerglings.py:1-12]()

---

# Page: Alternative Main Script

# Alternative Main Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This document covers the alternative main script (`main.py`), which provides a unified command-line interface for training multiple reinforcement learning algorithms on StarCraft II environments. Unlike the primary training pipeline documented in [Core Training Pipeline](#3), this script offers a single entry point that can dispatch to different RL algorithms based on command-line flags.

For information about the individual RL algorithms themselves, see [RL Algorithms](#4). For the primary training system, see [Core Training Pipeline](#3).

## Purpose and Architecture

The `main.py` script serves as a flexible training orchestrator that supports three distinct training workflows:

- **DeepQ Learning**: Coordinate-based Q-learning with dual X/Y outputs
- **DeepQ 4-Way**: Directional Q-learning with discrete movement actions  
- **A2C**: Advantage Actor-Critic with parallel environment execution

The script provides a unified command-line interface with algorithm-specific parameter tuning, automatic model saving based on performance metrics, and integration with NSML for experiment tracking.

## Command-Line Interface

### Core Training Parameters

The script defines extensive command-line flags for configuring training behavior:

| Flag | Default | Purpose |
|------|---------|---------|
| `--algorithm` | "a2c" | Selects RL algorithm: "deepq", "deepq-4way", or "a2c" |
| `--timesteps` | 20000000 | Maximum training timesteps |
| `--lr` | 0 | Learning rate (0 triggers random selection) |
| `--map` | "CollectMineralShards" | StarCraft II map for training |

### Algorithm-Specific Parameters

| Flag | Default | Applies To | Purpose |
|------|---------|------------|---------|
| `--exploration_fraction` | 0.5 | DeepQ | Fraction of training for exploration |
| `--prioritized` | True | DeepQ | Enable prioritized experience replay |
| `--dueling` | True | DeepQ | Enable dueling network architecture |
| `--num_agents` | 1 | A2C | Number of RL agents in parallel |
| `--num_scripts` | 1 | A2C | Number of scripted agents |
| `--nsteps` | 20 | A2C | Rollout length for policy gradients |
| `--ent_coef` | 0.01 | A2C | Entropy coefficient |
| `--vf_coef` | 0.5 | A2C | Value function loss coefficient |

Sources: [main.py:36-53]()

## Algorithm Dispatch System

The main training logic dispatches to different algorithm implementations based on the `--algorithm` flag:

### Control Flow Diagram

```mermaid
flowchart TD
    A["main()"] --> B["FLAGS(sys.argv)"]
    B --> C{"FLAGS.algorithm"}
    
    C -->|"deepq"| D["SC2Env Setup<br/>16x16 resolution"]
    C -->|"deepq-4way"| E["SC2Env Setup<br/>32x32 resolution"]  
    C -->|"a2c"| F["SubprocVecEnv Setup<br/>Parallel environments"]
    
    D --> G["deepq_mineral_shards.learn()"]
    E --> H["deepq_mineral_4way.learn()"]
    F --> I["a2c.learn()"]
    
    G --> J["deepq_callback"]
    H --> K["deepq_4way_callback"]
    I --> L["a2c_callback"]
    
    J --> M["Model Saving<br/>mineral_x_*.pkl<br/>mineral_y_*.pkl"]
    K --> N["Model Saving<br/>mineral_*.pkl"]
    L --> O["NSML Integration<br/>nsml.save()"]
```

Sources: [main.py:108-191]()

### DeepQ Training Path

For `--algorithm="deepq"`, the script configures a single SC2 environment with 16x16 resolution and trains coordinate-based Q-networks:

```mermaid
graph TD
    A["SC2Env"] --> B["screen_size_px: (16,16)<br/>minimap_size_px: (16,16)<br/>visualize: True"]
    B --> C["cnn_to_mlp model<br/>convs: [(16,8,4), (32,4,2)]<br/>hiddens: [256]<br/>dueling: True"]
    C --> D["deepq_mineral_shards.learn"]
    D --> E["num_actions: 16<br/>buffer_size: 10000<br/>prioritized_replay: True"]
    E --> F["deepq_callback<br/>Performance-based saving"]
```

Sources: [main.py:108-135]()

### DeepQ 4-Way Training Path

For `--algorithm="deepq-4way"`, the script uses higher resolution and discrete directional actions:

```mermaid
graph TD
    A["SC2Env"] --> B["screen_size_px: (32,32)<br/>minimap_size_px: (32,32)<br/>visualize: True"]
    B --> C["cnn_to_mlp model<br/>convs: [(16,8,4), (32,4,2)]<br/>hiddens: [256]<br/>dueling: True"]
    C --> D["deepq_mineral_4way.learn"]
    D --> E["num_actions: 4<br/>buffer_size: 10000<br/>prioritized_replay: True"]
    E --> F["deepq_4way_callback<br/>Performance-based saving"]
```

Sources: [main.py:137-166]()

### A2C Training Path

For `--algorithm="a2c"`, the script configures parallel environments and actor-critic training:

```mermaid
graph TD
    A["SubprocVecEnv"] --> B["FLAGS.num_agents + FLAGS.num_scripts<br/>FLAGS.num_scripts<br/>FLAGS.map"]
    B --> C["CnnPolicy<br/>policy_fn"]
    C --> D["a2c.learn"]
    D --> E["total_timesteps: 40e6 // 4<br/>nprocs: num_agents + num_scripts<br/>nscripts: num_scripts"]
    E --> F["a2c_callback<br/>NSML integration"]
```

Sources: [main.py:167-191]()

## Callback System and Model Persistence

The script implements algorithm-specific callback functions for performance monitoring and model saving:

### Performance-Based Model Saving

Each algorithm uses a callback system that monitors training performance and saves models when improvements are detected:

```mermaid
graph TD
    A["Training Episode Completion"] --> B{"Episode done?"}
    B -->|"True"| C{"mean_100ep_reward ><br/>max_mean_reward?"}
    B -->|"False"| A
    C -->|"True"| D["Update max_mean_reward"]
    C -->|"False"| A
    D --> E["Create models directory"]
    E --> F["Delete previous best model"]
    F --> G["Save new best model"]
    G --> H["Update last_filename"]
    H --> A
```

### DeepQ Callback Implementation

The `deepq_callback` function manages dual model saving for X and Y coordinate networks:

- **Trigger Condition**: `mean_100ep_reward > max_mean_reward` and `num_episodes >= 10`
- **Model Directory**: `models/deepq/`
- **File Pattern**: `mineral_x_{reward}.pkl` and `mineral_y_{reward}.pkl`
- **Cleanup**: Removes previous best model files to save disk space

Sources: [main.py:195-235]()

### DeepQ 4-Way Callback Implementation

The `deepq_4way_callback` function handles single model saving for directional Q-networks:

- **Trigger Condition**: `mean_100ep_reward > max_mean_reward` and `num_episodes >= 10`
- **Model Directory**: `models/deepq-4way/`
- **File Pattern**: `mineral_{reward}.pkl`
- **Cleanup**: Removes previous best model files

Sources: [main.py:237-270]()

### A2C Callback Implementation

The `a2c_callback` function integrates with NSML for model versioning:

- **Trigger Condition**: `mean_100ep_reward_a2c > max_mean_reward` and `num_episodes >= 10`
- **Storage**: Uses `nsml.save()` with reward score as version identifier
- **No File Cleanup**: NSML handles model versioning internally

Sources: [main.py:272-282]()

## NSML Integration

The script includes integration with NSML (Naver Smart Machine Learning platform) for experiment tracking and model management:

### NSML Configuration

```mermaid
graph TD
    A["import nsml"] --> B["a2c_callback triggered"]
    B --> C["max_mean_reward update"]
    C --> D["nsml.save(locals['mean_100ep_reward_a2c'])"]
    D --> E["Model versioned by reward score"]
```

The NSML integration is specifically designed for A2C training and provides:

- **Automatic Versioning**: Models are saved with reward scores as version identifiers
- **Experiment Tracking**: Training metrics are automatically logged
- **Model Management**: Centralized model storage and retrieval

Sources: [main.py:27](), [main.py:282]()

## Random Learning Rate Selection

The script includes automatic learning rate selection when `--lr=0` is specified:

```python
if (FLAGS.lr == 0):
    FLAGS.lr = random.uniform(0.00001, 0.001)
```

This feature enables hyperparameter exploration by randomly sampling learning rates from a predefined range `[1e-5, 1e-3]` when no explicit learning rate is provided.

Sources: [main.py:73-76]()

## Usage Examples

### Basic DeepQ Training
```bash
python main.py --algorithm=deepq --timesteps=1000000 --lr=0.0001
```

### A2C with Multiple Agents
```bash
python main.py --algorithm=a2c --num_agents=4 --num_scripts=2 --nsteps=50
```

### 4-Way DeepQ with Custom Parameters
```bash
python main.py --algorithm=deepq-4way --exploration_fraction=0.3 --prioritized=False
```

The script provides a flexible alternative to the primary training pipeline, offering unified parameter tuning, automatic model management, and platform integration for various RL algorithms in the StarCraft II domain.

---

# Page: Defeat Zerglings Training

# Defeat Zerglings Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [defeat_zerglings/dqfd.py](defeat_zerglings/dqfd.py)
- [mineral_shards.pkl](mineral_shards.pkl)
- [train_defeat_zerglings.py](train_defeat_zerglings.py)

</details>



This document covers the specialized training system for the DefeatZerglingsAndBanelings scenario, which uses Deep Q-learning from Demonstrations (DQfD) to train agents specifically for combat against Zerglings and Banelings. This system is separate from the main training pipeline and implements custom logic tailored to the marine combat scenario.

For information about the primary training system that supports multiple scenarios, see [Core Training Pipeline](#3). For details about the general DQN implementations used across scenarios, see [Deep Q-Networks (DQN)](#4.2).

## Overview and Architecture

The Defeat Zerglings training system consists of two main components: a training orchestrator script and a specialized DQfD implementation. The system is designed specifically for training marine units to defeat enemy Zerglings and Banelings through reinforcement learning.

### System Components

```mermaid
graph TB
    subgraph "Training Entry Point"
        TDZ["train_defeat_zerglings.py<br/>Main Training Script"]
    end
    
    subgraph "Algorithm Implementation"
        DQFD["defeat_zerglings/dqfd.py<br/>DQfD Learning Algorithm"]
        ACT["ActWrapper<br/>Model Persistence"]
    end
    
    subgraph "Environment"
        SC2["SC2Env<br/>DefeatZerglingsAndBanelings"]
        COMMON["common/common.py<br/>Marine Utilities"]
    end
    
    subgraph "Neural Network"
        CNN["CNN-to-MLP Model<br/>Q-Network"]
        REPLAY["PrioritizedReplayBuffer<br/>Experience Storage"]
    end
    
    subgraph "Logging & Persistence"
        TB["TensorBoard Logging"]
        MODELS["Model Checkpoints<br/>Performance-based Saving"]
    end
    
    TDZ --> DQFD
    TDZ --> SC2
    TDZ --> TB
    
    DQFD --> ACT
    DQFD --> CNN
    DQFD --> REPLAY
    DQFD --> COMMON
    
    DQFD --> MODELS
    COMMON --> SC2
    
    style TDZ fill:#e1f5fe
    style DQFD fill:#f3e5f5
    style SC2 fill:#fff3e0
```

Sources: [train_defeat_zerglings.py:1-173](), [defeat_zerglings/dqfd.py:1-419]()

### Training Configuration

The system accepts several command-line parameters to configure the training process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--algorithm` | string | "deepq" | RL algorithm (deepq or acktr) |
| `--timesteps` | integer | 2000000 | Total training steps |
| `--exploration_fraction` | float | 0.5 | Exploration annealing fraction |
| `--prioritized` | boolean | True | Enable prioritized replay |
| `--dueling` | boolean | True | Enable dueling networks |
| `--lr` | float | 0.001 | Learning rate |
| `--log` | string | "tensorboard" | Logging type |

Sources: [train_defeat_zerglings.py:23-30]()

## Training Process Flow

The training process follows a specialized pipeline designed for the marine combat scenario:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Setup Logging<br/>TensorBoard/Stdout"]
    B --> C["Initialize SC2Env<br/>DefeatZerglingsAndBanelings"]
    
    C --> D["Create CNN Model<br/>cnn_to_mlp"]
    D --> E["Initialize DQfD Learner<br/>dqfd.learn()"]
    
    E --> F["Episode Loop"]
    F --> G["Select Marines<br/>common.select_marine()"]
    G --> H["Get Q-Network Action<br/>act(screen)"]
    H --> I["Convert to SC2 Action<br/>common.marine_action()"]
    
    I --> J["Execute Action<br/>env.step()"]
    J --> K["Process Observation<br/>Screen Shifting Logic"]
    K --> L["Store Experience<br/>ReplayBuffer.add()"]
    
    L --> M{"Episode Done?"}
    M -->|No| N["Update Q-Network<br/>Prioritized Sampling"]
    N --> G
    
    M -->|Yes| O["Episode Complete<br/>Reset Environment"]
    O --> P{"Performance<br/>Improved?"}
    
    P -->|Yes| Q["Save Best Model<br/>deepq_callback()"]
    P -->|No| R["Continue Training"]
    Q --> R
    R --> F
    
    style F fill:#e8f5e8
    style N fill:#f3e5f5
    style Q fill:#fff3e0
```

Sources: [train_defeat_zerglings.py:39-173](), [defeat_zerglings/dqfd.py:114-418]()

## DQfD Implementation Details

### Core Learning Algorithm

The `dqfd.learn` function implements the main training loop with specialized marine combat logic:

```mermaid
graph TB
    subgraph "Initialization"
        SESS["TensorFlow Session<br/>U.make_session()"]
        OBSPH["Observation Placeholder<br/>BatchInput(64, 64)"]
        BUILD["Build DQN Components<br/>deepq.build_train()"]
    end
    
    subgraph "Replay Management"
        PRIO["PrioritizedReplayBuffer<br/>buffer_size=100000"]
        BETA["Beta Schedule<br/>LinearSchedule"]
        EPS["Exploration Schedule<br/>LinearSchedule"]
    end
    
    subgraph "Training Loop"
        RESET["Environment Reset<br/>common.init()"]
        SELECT["Marine Selection<br/>common.select_marine()"]
        ACTION["Action Selection<br/>act(screen)"]
        EXECUTE["Action Execution<br/>common.marine_action()"]
        SHIFT["Screen Shifting<br/>common.shift()"]
        STORE["Store Transition<br/>replay_buffer.add()"]
        TRAIN["Network Update<br/>train()"]
        TARGET["Target Update<br/>update_target()"]
    end
    
    SESS --> BUILD
    OBSPH --> BUILD
    BUILD --> PRIO
    BUILD --> BETA
    BUILD --> EPS
    
    PRIO --> RESET
    RESET --> SELECT
    SELECT --> ACTION
    ACTION --> EXECUTE
    EXECUTE --> SHIFT
    SHIFT --> STORE
    STORE --> TRAIN
    TRAIN --> TARGET
    TARGET --> SELECT
    
    style BUILD fill:#e1f5fe
    style TRAIN fill:#f3e5f5
```

Sources: [defeat_zerglings/dqfd.py:206-248](), [defeat_zerglings/dqfd.py:268-418]()

### Marine Action Processing

The system implements specialized logic for marine unit management:

#### Marine Selection and Positioning
- Uses `common.select_marine()` to maintain marine selection [defeat_zerglings/dqfd.py:296]()
- Implements screen centering logic to keep marines visible [defeat_zerglings/dqfd.py:333-342]()
- Converts neural network outputs to StarCraft II actions via `common.marine_action()` [defeat_zerglings/dqfd.py:305]()

#### Screen Shifting Logic
The system implements dynamic screen shifting to maintain marine visibility:

```mermaid
flowchart TD
    A["Get Selected Units<br/>SELECTED feature"] --> B["Calculate Marine Center<br/>player_x.mean(), player_y.mean()"]
    
    B --> C{"Marine X > 32?"}
    C -->|Yes| D["Shift LEFT<br/>player[0] - 32"]
    C -->|No| E{"Marine X < 32?"}
    E -->|Yes| F["Shift RIGHT<br/>32 - player[0]"]
    
    D --> G{"Marine Y > 32?"}
    F --> G
    E -->|No| G
    
    G -->|Yes| H["Shift UP<br/>player[1] - 32"]
    G -->|No| I{"Marine Y < 32?"}
    I -->|Yes| J["Shift DOWN<br/>32 - player[1]"]
    
    H --> K["Store Shifted Screen<br/>new_screen"]
    J --> K
    I -->|No| K
    
    style C fill:#e1f5fe
    style G fill:#e1f5fe
```

Sources: [defeat_zerglings/dqfd.py:325-342]()

### Model Persistence

The `ActWrapper` class provides model saving and loading functionality:

#### ActWrapper Class Structure
- `__init__(self, act)`: Wraps the act function [defeat_zerglings/dqfd.py:52-55]()
- `save(path)`: Serializes model using dill and zipfile [defeat_zerglings/dqfd.py:77-93]()
- `load(path, act_params, num_cpu)`: Deserializes and reconstructs model [defeat_zerglings/dqfd.py:58-72]()

## Performance Monitoring and Checkpointing

### Callback System

The training script implements two callback functions for performance-based model saving:

#### DeepQ Callback
The `deepq_callback` function monitors training progress and saves improved models:

```mermaid
flowchart TD
    A["Episode Complete<br/>locals['done'] == True"] --> B{"Mean 100 Episode<br/>Reward Improved?"}
    
    B -->|Yes| C["Create Model Directory<br/>models/deepq/"]
    C --> D["Remove Previous Best<br/>os.remove(last_filename)"]
    D --> E["Wrap Act Function<br/>dqfd.ActWrapper(act)"]
    E --> F["Save New Best Model<br/>zergling_{reward}.pkl"]
    F --> G["Update Global State<br/>max_mean_reward, last_filename"]
    
    B -->|No| H["Continue Training"]
    G --> H
    
    style B fill:#e1f5fe
    style F fill:#f3e5f5
```

Sources: [train_defeat_zerglings.py:105-137]()

#### ACKTR Callback
Similar functionality exists for ACKTR training, though it uses different model saving logic:

```mermaid
flowchart TD
    A["Performance Check<br/>mean_100ep_reward > max"] --> B["Create ACKTR Directory<br/>models/acktr/"]
    B --> C["Save Model Directly<br/>model.save(filename)"]
    C --> D["Update Tracking Variables"]
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
```

Sources: [train_defeat_zerglings.py:138-169]()

### Logging Configuration

The system supports two logging modes configured via the `--log` flag:

| Mode | Configuration | Output |
|------|---------------|---------|
| tensorboard | `TensorBoardOutputFormat` | Structured logs in `tensorboard/zergling/` directory |
| stdout | `HumanOutputFormat` | Console output for debugging |

The TensorBoard logs are organized by algorithm and hyperparameters for easy comparison [train_defeat_zerglings.py:42-61]().

Sources: [train_defeat_zerglings.py:62-72]()

## Integration with Common Utilities

The training system heavily relies on the `common` module for StarCraft II specific operations:

- `common.init()`: Initial marine selection and setup [defeat_zerglings/dqfd.py:260]()
- `common.select_marine()`: Maintain marine unit selection [defeat_zerglings/dqfd.py:296]()
- `common.marine_action()`: Convert neural network actions to game actions [defeat_zerglings/dqfd.py:305]()
- `common.shift()`: Screen coordinate transformations [defeat_zerglings/dqfd.py:334-342]()

For detailed information about these utility functions, see [StarCraft II Interface and Utilities](#5.2).

Sources: [defeat_zerglings/dqfd.py:22](), [defeat_zerglings/dqfd.py:260](), [defeat_zerglings/dqfd.py:296](), [defeat_zerglings/dqfd.py:305](), [defeat_zerglings/dqfd.py:334-342]()

## Usage Example

To train an agent on the DefeatZerglingsAndBanelings scenario:

```bash
python train_defeat_zerglings.py \
  --algorithm=deepq \
  --timesteps=2000000 \
  --exploration_fraction=0.5 \
  --prioritized=True \
  --dueling=True \
  --lr=0.001 \
  --log=tensorboard
```

The training will automatically save the best performing model based on mean 100-episode reward to `models/deepq/zergling_{reward}.pkl`.

Sources: [train_defeat_zerglings.py:23-30](), [train_defeat_zerglings.py:172-173]()

---

# Page: Evaluation and Testing

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines_legacy.py](baselines_legacy.py)
- [defeat_zerglings/demo_agent.py](defeat_zerglings/demo_agent.py)
- [enjoy_mineral_shards.py](enjoy_mineral_shards.py)

</details>



This document covers the evaluation and testing infrastructure for trained reinforcement learning agents in the pysc2-examples framework. It explains how to load and evaluate trained models, run demonstration agents, and assess agent performance in StarCraft II environments.

The evaluation system provides tools for visual demonstration of agent behavior, performance measurement, and testing of both learned and scripted agents. For information about the training process itself, see [Core Training Pipeline](#3). For details about the underlying RL algorithms being evaluated, see [RL Algorithms](#4).

## Purpose and Scope

The evaluation system serves several key functions:

- **Model Deployment**: Loading and running trained neural network models in live StarCraft II environments
- **Performance Assessment**: Measuring agent performance through episode rewards and success metrics
- **Visual Demonstration**: Providing real-time visualization of agent decision-making and behavior
- **Testing Framework**: Validating agent implementations and environment integration
- **Comparative Analysis**: Comparing learned behaviors against scripted baselines

## Evaluation Architecture

The evaluation system consists of several interconnected components that handle model loading, environment setup, and performance measurement.

### Evaluation Flow

```mermaid
flowchart TD
    A["main()"] --> B["SC2Env Setup"]
    B --> C["Model Loading"]
    C --> D["cnn_to_mlp Network"]
    D --> E["deepq_mineral_shards.load()"]
    E --> F["Episode Loop"]
    
    F --> G["env.reset()"]
    G --> H["SELECT_ARMY Action"]
    H --> I["Observation Processing"]
    
    I --> J["player_relative Feature"]
    J --> K["Player Position Detection"]
    K --> L["Screen Shifting Logic"]
    L --> M["act() Model Inference"]
    
    M --> N["Action Translation"]
    N --> O["Coordinate Calculation"]
    O --> P["MOVE_SCREEN Command"]
    P --> Q["env.step()"]
    
    Q --> R["Reward Collection"]
    R --> S["Done Check"]
    S --> T{Episode Complete?}
    
    T -->|No| I
    T -->|Yes| U["Episode Reward Print"]
    U --> F
```

Sources: [enjoy_mineral_shards.py:33-145]()

### Component Relationships

```mermaid
graph TB
    subgraph "Evaluation Entry Points"
        ENJOY["enjoy_mineral_shards.py"]
        DEMO["defeat_zerglings/demo_agent.py"]
    end
    
    subgraph "Model Infrastructure"
        CNN["cnn_to_mlp"]
        BATCH["BatchInput"]
        DEEPQ["deepq_mineral_shards.load"]
    end
    
    subgraph "Environment Layer"
        SC2ENV["sc2_env.SC2Env"]
        AGENTWRAP["sc2_env.Agent"]
        INTERFACE["AgentInterfaceFormat"]
    end
    
    subgraph "Action Processing"
        ACTIONS["sc2_actions.FunctionCall"]
        FEATURES["features.SCREEN_FEATURES"]
        COMMON["common utilities"]
    end
    
    ENJOY --> CNN
    ENJOY --> BATCH
    ENJOY --> DEEPQ
    ENJOY --> SC2ENV
    ENJOY --> ACTIONS
    ENJOY --> FEATURES
    
    DEMO --> COMMON
    DEMO --> SC2ENV
    DEMO --> ACTIONS
    DEMO --> FEATURES
    
    CNN --> BATCH
    DEEPQ --> CNN
    
    SC2ENV --> AGENTWRAP
    SC2ENV --> INTERFACE
    
    style ENJOY fill:#e1f5fe
    style DEMO fill:#e8f5e8
    style CNN fill:#fff3e0
    style SC2ENV fill:#f3e5f5
```

Sources: [enjoy_mineral_shards.py:1-15](), [defeat_zerglings/demo_agent.py:9-17](), [baselines_legacy.py:80-138]()

## Model Loading and Inference

The evaluation system loads trained models and performs inference to generate actions in real-time.

### Model Architecture Setup

The evaluation script recreates the same neural network architecture used during training:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **Convolutional Layers** | `[(16, 8, 4), (32, 4, 2)]` | Feature extraction from screen observations |
| **Hidden Layers** | `[256]` | Action value computation |
| **Dueling Architecture** | `True` | Separate state and action value streams |
| **Input Dimensions** | `(1, 16, 16)` | Screen feature resolution |
| **Output Actions** | `16` | Discrete action space size |

Sources: [enjoy_mineral_shards.py:51-63]()

### Model Loading Process

```mermaid
sequenceDiagram
    participant Script as "enjoy_mineral_shards.py"
    participant Model as "cnn_to_mlp"
    participant Batch as "BatchInput"
    participant Loader as "deepq_mineral_shards.load"
    participant File as "mineral_shards.pkl"
    
    Script->>Model: "Create architecture"
    Model-->>Script: "Network function"
    
    Script->>Batch: "make_obs_ph((1,16,16))"
    Batch-->>Script: "Observation placeholder"
    
    Script->>Loader: "Load with act_params"
    Note over Loader: "scope: deepq_x"
    Note over Loader: "num_actions: 16"
    
    Loader->>File: "Load saved weights"
    File-->>Loader: "Model parameters"
    Loader-->>Script: "act() function"
    
    Note over Script: "Ready for inference"
```

Sources: [enjoy_mineral_shards.py:51-68](), [baselines_legacy.py:117-138]()

## Environment Configuration

The evaluation system configures the StarCraft II environment for visual demonstration and performance measurement.

### Environment Setup Parameters

```python
AGENT_INTERFACE_FORMAT = sc2_env.AgentInterfaceFormat(
    feature_dimensions=sc2_env.Dimensions(screen=16, minimap=16)
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| **Map** | `"CollectMineralShards"` | Evaluation scenario |
| **Players** | `[sc2_env.Agent(sc2_env.Race.terran)]` | Single Terran agent |
| **Step Multiplier** | `16` | Game speed control |
| **Visualization** | `True` | Real-time visual display |
| **Screen Resolution** | `16x16` | Feature observation size |
| **Minimap Resolution** | `16x16` | Strategic view size |

Sources: [enjoy_mineral_shards.py:35-41]()

## Observation Processing and Action Translation

The evaluation system processes observations and translates model outputs into StarCraft II actions.

### Observation Processing Pipeline

```mermaid
flowchart TD
    A["step_result[0].observation"] --> B["feature_screen[PLAYER_RELATIVE]"]
    B --> C["Player Position Detection"]
    C --> D["nonzero() Coordinates"]
    D --> E["Mean Position Calculation"]
    E --> F["Screen Shifting Logic"]
    
    F --> G{"Player X > 32?"}
    G -->|Yes| H["shift(LEFT, player[0]-32, obs)"]
    G -->|No| I{"Player X < 32?"}
    I -->|Yes| J["shift(RIGHT, 32-player[0], obs)"]
    I -->|No| K["Check Y Coordinate"]
    
    H --> K
    J --> K
    
    K --> L{"Player Y > 32?"}
    L -->|Yes| M["shift(UP, player[1]-32, obs)"]
    L -->|No| N{"Player Y < 32?"}
    N -->|Yes| O["shift(DOWN, 32-player[1], obs)"]
    N -->|No| P["Processed Observation"]
    
    M --> P
    O --> P
    
    P --> Q["np.expand_dims(obs[None], axis=0)"]
    Q --> R["act() Model Inference"]
```

Sources: [enjoy_mineral_shards.py:83-102]()

### Action Translation Logic

The model outputs discrete actions that are translated into movement commands:

| Action ID | Direction | Coordinate Calculation |
|-----------|-----------|----------------------|
| `0` | UP | `[player[0], max(0, player[1]-16)]` |
| `1` | DOWN | `[player[0], min(63, player[1]+16)]` |
| `2` | LEFT | `[max(0, player[0]-16), player[1]]` |
| `3` | RIGHT | `[min(63, player[0]+16), player[1]]` |

Sources: [enjoy_mineral_shards.py:105-132]()

### Screen Shifting Implementation

The evaluation system includes sophisticated screen shifting logic to handle coordinate transformations:

```python
def shift(direction, number, matrix):
    if direction in (UP):
        matrix = np.roll(matrix, -number, axis=0)
        matrix[number:, :] = -2
    elif direction in (DOWN):
        matrix = np.roll(matrix, number, axis=0)
        matrix[:number, :] = -2
    # ... additional directions
```

Sources: [enjoy_mineral_shards.py:150-172]()

## Demo Agents and Testing

The framework includes demo agents that demonstrate scripted behavior and serve as testing baselines.

### Demo Agent Architecture

```mermaid
classDiagram
    class MarineAgent {
        +env: SC2Environment
        +demo_replay: List
        +__init__(env)
        +step(obs): Action
    }
    
    class common {
        +select_marine(env, obs)
        +marine_action(env, obs, player, action_type)
    }
    
    class base_agent {
        <<abstract>>
        +step(obs): Action
    }
    
    MarineAgent --|> base_agent
    MarineAgent --> common
    
    note for MarineAgent "Implements tactical behavior:\n- Select marine units\n- Avoid nearby enemies\n- Maintain unit spacing\n- Attack when safe"
```

Sources: [defeat_zerglings/demo_agent.py:44-97]()

### Demo Agent Behavior Logic

The `MarineAgent` implements tactical decision-making through scripted rules:

| Condition | Distance Threshold | Action |
|-----------|-------------------|--------|
| **Enemy Nearby** | `<= 7` units | Run away (`marine_action(obs, player, 2)`) |
| **Friendly Too Close** | `<= 3` units | Random sparse/attack (`marine_action(obs, player, 0/1)`) |
| **Default** | N/A | Attack (`marine_action(obs, player, 1)`) |

Sources: [defeat_zerglings/demo_agent.py:60-95]()

## Performance Measurement

The evaluation system tracks agent performance through episode rewards and success metrics.

### Performance Metrics

```mermaid
flowchart LR
    A["Episode Start"] --> B["episode_rew = 0"]
    B --> C["Action Execution"]
    C --> D["step_result[0].reward"]
    D --> E["episode_rew += rew"]
    E --> F{"Episode Done?"}
    F -->|No| C
    F -->|Yes| G["print('Episode reward', episode_rew)"]
    G --> H["Reset for Next Episode"]
    H --> A
```

Sources: [enjoy_mineral_shards.py:70-145]()

### Evaluation Loop Structure

The evaluation system runs continuous episodes to assess agent performance:

```python
while True:
    obs = env.reset()
    episode_rew = 0
    done = False
    
    # Episode execution loop
    while not done:
        # Observation processing
        # Model inference
        # Action execution
        # Reward accumulation
        episode_rew += rew
    
    print("Episode reward", episode_rew)
```

Sources: [enjoy_mineral_shards.py:70-144]()

## Neural Network Utilities

The evaluation system relies on neural network utilities for model loading and inference.

### Network Architecture Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **PlaceholderTfInput** | Input placeholder wrapper | Handles batch processing |
| **BatchInput** | Batch tensor creation | `[None] + list(shape)` |
| **cnn_to_mlp** | CNN-to-MLP architecture | Convolutional + fully connected layers |
| **Dueling Network** | Separate value streams | State value + action advantages |

Sources: [baselines_legacy.py:25-49](), [baselines_legacy.py:80-114]()

### Model Loading Interface

The evaluation system uses a standardized interface for loading trained models:

```python
act_params = {
    'make_obs_ph': make_obs_ph,
    'q_func': model,
    'num_actions': 16,
    'scope': "deepq_x"
}

act = deepq_mineral_shards.load("mineral_shards.pkl", act_params=act_params)
```

Sources: [enjoy_mineral_shards.py:58-68]()

---

# Page: Agent Evaluation

# Agent Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines_legacy.py](baselines_legacy.py)
- [enjoy_mineral_shards.py](enjoy_mineral_shards.py)

</details>



## Purpose and Scope

This document covers the agent evaluation system, which enables users to load and test trained reinforcement learning agents in the StarCraft II environment with visual demonstration. The evaluation system allows for real-time observation of agent performance and behavior validation after training completion.

For information about the training process that produces these agents, see [Core Training Pipeline](#3). For details about the underlying RL algorithms being evaluated, see [RL Algorithms](#4).

## Overview

The agent evaluation system provides a framework for loading saved model checkpoints and running them in the StarCraft II environment with visualization enabled. The primary evaluation script demonstrates trained agents performing the CollectMineralShards task, allowing users to observe learned behaviors and assess training effectiveness.

### Evaluation System Architecture

```mermaid
graph TD
    SavedModel["mineral_shards.pkl<br/>Saved Model Checkpoint"] --> ModelLoader["deepq_mineral_shards.load()<br/>Model Loading Function"]
    
    ModelLoader --> LoadedAgent["act()<br/>Loaded Agent Function"]
    
    EnvConfig["SC2Env Configuration<br/>16x16 resolution, visualize=True"] --> SC2Environment["sc2_env.SC2Env<br/>StarCraft II Environment"]
    
    NetworkArch["cnn_to_mlp Network<br/>convs=[(16,8,4), (32,4,2)]<br/>hiddens=[256], dueling=True"] --> ModelLoader
    
    SC2Environment --> ObservationProcessor["Observation Processing<br/>player_relative extraction"]
    
    ObservationProcessor --> ScreenShifter["shift() function<br/>Screen centering logic"]
    
    ScreenShifter --> LoadedAgent
    
    LoadedAgent --> ActionTranslator["Action Translation<br/>Network output to SC2 actions"]
    
    ActionTranslator --> SC2Environment
    
    SC2Environment --> EpisodeMetrics["Episode Rewards<br/>Performance Tracking"]
```

Sources: [enjoy_mineral_shards.py:1-175]()

## Model Loading and Configuration

The evaluation system loads trained DQN models using the `deepq_mineral_shards.load()` function with specific architecture parameters that must match the training configuration.

### Model Loading Parameters

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `make_obs_ph` | `BatchInput((1, 16, 16))` | Observation placeholder shape |
| `q_func` | `cnn_to_mlp` model | Neural network architecture |
| `num_actions` | 16 | Action space size |
| `scope` | "deepq_x" | TensorFlow variable scope |

The model architecture uses a CNN-to-MLP structure with convolutional layers `[(16, 8, 4), (32, 4, 2)]` and hidden layers `[256]` with dueling network enabled.

Sources: [enjoy_mineral_shards.py:51-68](), [baselines_legacy.py:117-138]()

## Environment Setup for Evaluation

The evaluation environment is configured specifically for visual demonstration with reduced resolution for compatibility with the trained model's input requirements.

```mermaid
graph LR
    EnvParams["Environment Parameters"] --> SC2EnvSetup["sc2_env.SC2Env Setup"]
    
    EnvParams --> MapName["map_name='CollectMineralShards'"]
    EnvParams --> Player["players=[Agent(Race.terran)]"]
    EnvParams --> StepMul["step_mul=16"]
    EnvParams --> Visualize["visualize=True"]
    EnvParams --> InterfaceFormat["AgentInterfaceFormat<br/>screen=16, minimap=16"]
    
    SC2EnvSetup --> RunningEnv["Active SC2 Environment<br/>Ready for agent interaction"]
```

The environment runs with visualization enabled (`visualize=True`) and uses a 16x16 screen resolution to match the model's training configuration.

Sources: [enjoy_mineral_shards.py:35-41]()

## Observation Processing and Screen Shifting

The evaluation system implements screen shifting logic to handle agent positioning within the larger game world, ensuring the agent remains centered in its observation window.

### Screen Shifting Logic

The `shift()` function performs directional matrix shifting to keep the player unit centered:

```mermaid
flowchart TD
    PlayerPos["Player Position Detection<br/>player_relative == _PLAYER_FRIENDLY"] --> PositionCheck{"Position Check<br/>player[0] vs 32, player[1] vs 32"}
    
    PositionCheck -->|"player[0] > 32"| ShiftLeft["shift(LEFT, player[0]-32, obs)"]
    PositionCheck -->|"player[0] < 32"| ShiftRight["shift(RIGHT, 32-player[0], obs)"]
    PositionCheck -->|"player[1] > 32"| ShiftUp["shift(UP, player[1]-32, obs)"]
    PositionCheck -->|"player[1] < 32"| ShiftDown["shift(DOWN, 32-player[1], obs)"]
    
    ShiftLeft --> ProcessedObs["Processed Observation<br/>np.expand_dims(obs[None], axis=0)"]
    ShiftRight --> ProcessedObs
    ShiftUp --> ProcessedObs
    ShiftDown --> ProcessedObs
    
    ProcessedObs --> AgentAction["act(observation)[0]<br/>Neural Network Inference"]
```

The shifting operations use `np.roll()` with boundary padding of `-2` values to maintain observation consistency.

Sources: [enjoy_mineral_shards.py:88-103](), [enjoy_mineral_shards.py:150-171]()

## Action Translation and Execution

The evaluation system translates neural network outputs into StarCraft II action functions, converting discrete action indices to coordinate-based movement commands.

### Action Translation Mapping

| Action Index | Direction | Coordinate Calculation |
|--------------|-----------|----------------------|
| 0 | UP | `[player[0], max(0, player[1] - 16)]` |
| 1 | DOWN | `[player[0], min(63, player[1] + 16)]` |
| 2 | LEFT | `[max(0, player[0] - 16), player[1]]` |
| 3 | RIGHT | `[min(63, player[0] + 16), player[1]]` |

The translated coordinates are wrapped in `sc2_actions.FunctionCall(_MOVE_SCREEN, [_NOT_QUEUED, coord])` for execution.

Sources: [enjoy_mineral_shards.py:105-136]()

## Evaluation Loop and Performance Tracking

The evaluation system runs continuous episodes, tracking performance metrics and displaying results.

```mermaid
sequenceDiagram
    participant ENV as "SC2 Environment"
    participant AGENT as "Loaded Agent"
    participant METRICS as "Performance Tracker"
    
    loop "Continuous Episodes"
        ENV->>ENV: "env.reset()"
        ENV->>ENV: "Initial army selection"
        
        loop "Episode Steps"
            ENV->>AGENT: "observation (player_relative)"
            AGENT->>AGENT: "Screen shifting if needed"
            AGENT->>AGENT: "act(processed_obs)"
            AGENT->>ENV: "FunctionCall(_MOVE_SCREEN, coord)"
            ENV->>AGENT: "reward, done status"
            METRICS->>METRICS: "episode_rew += reward"
        end
        
        METRICS->>METRICS: "print('Episode reward', episode_rew)"
    end
```

The system accumulates episode rewards and prints performance after each episode completion, allowing users to observe agent effectiveness over multiple runs.

Sources: [enjoy_mineral_shards.py:70-144]()

## Usage and Execution

To run agent evaluation:

1. Ensure a trained model file `mineral_shards.pkl` exists in the working directory
2. Execute the evaluation script: `python enjoy_mineral_shards.py`
3. The StarCraft II client will launch with visualization enabled
4. Observe the agent's performance in real-time
5. Episode rewards will be printed to console after each episode

The evaluation runs indefinitely until manually terminated, allowing for extended observation of agent behavior and performance consistency.

Sources: [enjoy_mineral_shards.py:33-175]()

---

# Page: Demo Agents and Examples

# Demo Agents and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [defeat_zerglings/demo_agent.py](defeat_zerglings/demo_agent.py)
- [defeat_zerglings/noop_agent.py](defeat_zerglings/noop_agent.py)
- [defeat_zerglings/run_demo_agent.py](defeat_zerglings/run_demo_agent.py)
- [mineral/run_scripted_agent.py](mineral/run_scripted_agent.py)

</details>



This document covers the collection of demo agents, scripted agents, and example implementations available in the pysc2-examples framework. These agents serve as learning tools, testing utilities, and baseline implementations that demonstrate various approaches to StarCraft II agent behavior without requiring extensive training.

For information about evaluating trained RL agents, see [Agent Evaluation](#7.1). For details about the actual training algorithms, see [RL Algorithms](#4).

## Agent Types and Architecture

The framework provides several categories of demo agents designed for different learning scenarios and testing purposes. These agents implement rule-based logic rather than learned behavior, making them useful for understanding game mechanics and validating environment setup.

### Demo Agent Architecture

```mermaid
graph TB
    subgraph "Demo Agent System"
        RunScripts["run_scripted_agent.py<br/>run_demo_agent.py"]
        BaseAgent["pysc2.agents.base_agent.BaseAgent"]
    end
    
    subgraph "Mineral Collection Agents"
        ScriptedAgent["mineral.scripted_agent.CollectMineralShards"]
        RunScripted["mineral.run_scripted_agent.py"]
    end
    
    subgraph "Zerglings Scenario Agents"
        NOOPAgent["defeat_zerglings.noop_agent.NOOPAgent"]
        MarineAgent["defeat_zerglings.demo_agent.MarineAgent"]
        RunDemo["defeat_zerglings.run_demo_agent.py"]
    end
    
    subgraph "SC2 Environment"
        SC2Env["sc2_env.SC2Env"]
        RunLoop["run_loop.run_loop"]
        Maps["CollectMineralShards<br/>DefeatZerglingsAndBanelings"]
    end
    
    BaseAgent --> ScriptedAgent
    BaseAgent --> NOOPAgent
    BaseAgent --> MarineAgent
    
    RunScripted --> ScriptedAgent
    RunDemo --> NOOPAgent
    RunDemo --> MarineAgent
    
    ScriptedAgent --> SC2Env
    NOOPAgent --> SC2Env
    MarineAgent --> SC2Env
    
    SC2Env --> Maps
    RunLoop --> SC2Env
    
    RunScripted --> RunLoop
    RunDemo --> RunLoop
```

Sources: [mineral/run_scripted_agent.py:1-41](), [defeat_zerglings/run_demo_agent.py:1-39](), [defeat_zerglings/noop_agent.py:9-55](), [defeat_zerglings/demo_agent.py:9-97]()

## Mineral Collection Demo

The mineral collection demo provides a scripted agent that demonstrates optimal mineral shard collection behavior on the `CollectMineralShards` map. This agent implements rule-based logic for efficiently gathering mineral shards.

### Mineral Demo Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant RunScript as "run_scripted_agent.py"
    participant SC2Env as "SC2Env"
    participant Agent as "CollectMineralShards"
    participant RunLoop as "run_loop"
    
    User->>RunScript: "Execute script"
    RunScript->>SC2Env: "SC2Env(map_name='CollectMineralShards')"
    RunScript->>Agent: "CollectMineralShards(env=env)"
    RunScript->>RunLoop: "run_loop([agent], env, steps)"
    
    loop "2000000 steps"
        RunLoop->>Agent: "step(obs)"
        Agent->>Agent: "Process observation"
        Agent->>Agent: "Calculate mineral collection strategy"
        Agent-->>RunLoop: "Return action"
        RunLoop->>SC2Env: "Execute action"
        SC2Env-->>RunLoop: "Next observation"
    end
    
    RunLoop-->>RunScript: "Episode complete"
    RunScript-->>User: "Demo finished"
```

The mineral demo script [mineral/run_scripted_agent.py:22-37]() configures the environment with specific parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `map_name` | "CollectMineralShards" | Target scenario |
| `step_mul` | 1 | Real-time execution |
| `visualize` | True | Enable visual display |
| `save_replay_episodes` | 10 | Save replay files |
| `screen_size_px` | (32, 32) | Screen resolution |
| `game_steps_per_episode` | 2000000 | Maximum episode length |

Sources: [mineral/run_scripted_agent.py:23-31]()

## Zerglings Scenario Demos

The zerglings scenario provides two distinct demo agents that showcase different behavioral approaches for the `DefeatZerglingsAndBanelings` map.

### NOOP Agent Implementation

The `NOOPAgent` serves as the simplest possible agent implementation, performing no operations in each step. This agent is useful for testing environment setup and understanding baseline performance.

```mermaid
graph LR
    subgraph "NOOPAgent Behavior"
        Init["NOOPAgent.__init__(env)"]
        Step["step(obs)"]
        NoOp["FunctionCall(_NO_OP, [])"]
    end
    
    subgraph "Base Components"
        BaseAgent["base_agent.BaseAgent"]
        Actions["actions.FUNCTIONS.no_op"]
    end
    
    Init --> BaseAgent
    Step --> NoOp
    NoOp --> Actions
    
    BaseAgent --> Step
```

The `NOOPAgent` class [defeat_zerglings/noop_agent.py:44-55]() inherits from `base_agent.BaseAgent` and implements minimal functionality:
- Constructor accepts environment reference
- `step` method returns `no_op` action consistently
- No state management or decision logic

Sources: [defeat_zerglings/noop_agent.py:44-55]()

### Marine Agent Behavior

The `MarineAgent` implements sophisticated marine unit control with tactical decision-making capabilities including enemy avoidance, unit spacing, and coordinated movement.

#### Marine Agent Decision Logic

```mermaid
flowchart TD
    Start["step(obs)"] --> SelectMarine["common.select_marine()"]
    SelectMarine --> DetectEnemies["Scan for hostile units"]
    DetectEnemies --> CheckEnemyDistance{"Enemy distance <= 7?"}
    
    CheckEnemyDistance -->|Yes| RunAway["marine_action(player, 2)<br/>Retreat behavior"]
    CheckEnemyDistance -->|No| CheckFriendly{"Friendly distance <= 3?"}
    
    CheckFriendly -->|Yes| RandomAction{"Random choice"}
    CheckFriendly -->|No| AttackMove["marine_action(player, 1)<br/>Attack move"]
    
    RandomAction --> Sparse["marine_action(player, 0)<br/>Spacing behavior"]
    RandomAction --> Attack["marine_action(player, 1)<br/>Attack behavior"]
    
    RunAway --> ReturnAction["Return action"]
    AttackMove --> ReturnAction
    Sparse --> ReturnAction
    Attack --> ReturnAction
```

The `MarineAgent` implements complex behavior patterns [defeat_zerglings/demo_agent.py:51-96]():

1. **Unit Selection**: Uses `common.select_marine()` to identify and select marine units
2. **Threat Assessment**: Calculates distances to hostile units using `numpy.linalg.norm`
3. **Tactical Decision Making**:
   - **Retreat**: When enemies within 7 units, execute retreat behavior
   - **Spacing**: When friendly units too close (≤3 units), maintain unit spacing
   - **Attack**: Default aggressive behavior when no immediate threats

| Behavior Mode | Action Code | Trigger Condition |
|---------------|-------------|-------------------|
| Spacing | 0 | Friendly units ≤3 distance |
| Attack Move | 1 | Default behavior |
| Retreat | 2 | Enemy units ≤7 distance |

Sources: [defeat_zerglings/demo_agent.py:51-96](), [defeat_zerglings/demo_agent.py:81-94]()

## Demo Execution Environment

Both demo agent scenarios utilize standardized execution patterns through the run scripts, providing consistent environment configuration and agent lifecycle management.

### Environment Configuration Comparison

| Configuration | Mineral Demo | Zerglings Demo |
|---------------|--------------|----------------|
| Map | CollectMineralShards | DefeatZerglingsAndBanelings |
| Step Multiplier | 1 | 1 |
| Visualization | Enabled | Enabled |
| Max Steps | 2,000,000 | 20,000 |
| Screen Size | (32, 32) | Default |
| Replay Saving | 10 episodes | Disabled |

The execution pattern [defeat_zerglings/run_demo_agent.py:23-35]() follows a consistent structure:
1. Initialize `SC2Env` with scenario-specific parameters
2. Create agent instance with environment reference
3. Execute `run_loop.run_loop()` with agent list and step limit

### Agent Factory Pattern

```mermaid
graph TB
    subgraph "Agent Selection"
        RunDemo["run_demo_agent.py"]
        AgentChoice{"Agent Selection"}
    end
    
    subgraph "Available Agents"
        NOOP["noop_agent.NOOPAgent"]
        Marine["demo_agent.MarineAgent"]
    end
    
    subgraph "Common Interface"
        BaseAgent["base_agent.BaseAgent"]
        StepMethod["step(obs) -> action"]
    end
    
    RunDemo --> AgentChoice
    AgentChoice --> NOOP
    AgentChoice --> Marine
    
    NOOP --> BaseAgent
    Marine --> BaseAgent
    BaseAgent --> StepMethod
```

The demo execution system supports swapping between different agent implementations by modifying the agent instantiation [defeat_zerglings/run_demo_agent.py:33-34]():
- Current: `noop_agent.NOOPAgent(env=env)`
- Alternative: `demo_agent.MarineAgent(env=env)`

Sources: [defeat_zerglings/run_demo_agent.py:23-35](), [defeat_zerglings/run_demo_agent.py:33-34]()

---

# Page: Supporting Infrastructure

# Supporting Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nsml.py](nsml.py)
- [replay_mineral.py](replay_mineral.py)
- [replays/mineral1.SC2Replay](replays/mineral1.SC2Replay)

</details>



This documentation covers the supporting tools, utilities, and development infrastructure that enable the pysc2-examples framework to function effectively. This includes cloud platform integration, replay analysis tools, data processing pipelines, and development environment utilities. For information about the core training algorithms, see [RL Algorithms](#4). For environment integration details, see [Environment Integration](#5).

## Overview

The supporting infrastructure provides essential capabilities for data processing, cloud integration, and development workflow management. The system processes StarCraft II replay files to extract training data, integrates with cloud training platforms, and provides utilities for development and debugging.

```mermaid
graph TD
    subgraph "Data Processing"
        RF["Replay Files<br/>(*.SC2Replay)"] --> RP["replay_mineral.py<br/>Replay Processor"]
        RP --> TD["Trajectory Data<br/>(JSON)"]
        RP --> RS["Replay Statistics<br/>Performance Metrics"]
    end
    
    subgraph "Cloud Integration"
        NSML["nsml.py<br/>NSML Interface"] --> CP["Cloud Platform<br/>Training Services"]
        TD --> NSML
        RS --> NSML
    end
    
    subgraph "Development Tools"
        DU["Development Utilities<br/>Debug & Analysis"] --> RP
        CT["Configuration Tools<br/>Environment Setup"] --> NSML
    end
    
    subgraph "Training Pipeline"
        TD --> TA["Training Algorithms<br/>A2C, DQN"]
        RS --> TA
    end
    
    style RF fill:#f9f9f9
    style TD fill:#e8f5e8
    style CP fill:#e3f2fd
    style TA fill:#fff3e0
```

**Sources:** [replay_mineral.py:1-448](), [nsml.py:1-8](), [replays/mineral1.SC2Replay:1-10]()

## NSML Integration

The NSML (Naver Smart Machine Learning) integration provides compatibility with cloud-based machine learning platforms. The integration is implemented through a lightweight wrapper that provides standard interfaces for model management and experiment tracking.

### NSML Interface Implementation

```mermaid
graph LR
    subgraph "NSML Interface"
        NR["nsml.report()"] --> ME["Metric Reporting<br/>Training Progress"]
        NB["nsml.bind()"] --> MM["Model Management<br/>Save/Load Hooks"]
        NS["nsml.save()"] --> MP["Model Persistence<br/>Checkpoint Storage"]
    end
    
    subgraph "Training Integration"
        TA["Training Algorithm"] --> NR
        TA --> NB
        TA --> NS
    end
    
    subgraph "Cloud Platform"
        ME --> CP["Cloud Dashboard<br/>Experiment Tracking"]
        MM --> CS["Cloud Storage<br/>Model Repository"]
        MP --> CS
    end
```

The NSML module provides three core functions:

| Function | Purpose | Usage Context |
|----------|---------|---------------|
| `report()` | Report training metrics and progress | Called during training loops |
| `bind()` | Register model save/load callbacks | Called during initialization |
| `save()` | Trigger model checkpoint saving | Called at training milestones |

**Sources:** [nsml.py:1-8]()

## Replay Processing and Data Analysis

The replay processing system extracts training data and statistics from StarCraft II replay files. This system supports parallel processing and comprehensive data extraction for machine learning training.

### Replay Processing Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        RQ["ReplayQueue<br/>multiprocessing.JoinableQueue"] --> RP["ReplayProcessor<br/>Process Workers"]
        RF["Replay Files<br/>*.SC2Replay"] --> RQ
    end
    
    subgraph "Processing Pipeline"
        RP --> SC2["SC2 Controller<br/>Game Interface"]
        SC2 --> OBS["Observation Processing<br/>Feature Extraction"]
        OBS --> ACT["Action Analysis<br/>Ability & Movement"]
        ACT --> STATS["Statistics Collection<br/>ReplayStats"]
    end
    
    subgraph "Output Generation"
        STATS --> SQ["StatsQueue<br/>Aggregation"]
        OBS --> TD["Trajectory Data<br/>JSON Format"]
        SQ --> SP["StatsPrinter<br/>Threading"]
        SP --> OUT["Output Files<br/>trajectories/*.json"]
    end
    
    subgraph "Data Structures"
        STATS --> RS["ReplayStats<br/>Aggregated Metrics"]
        STATS --> PS["ProcessStats<br/>Worker Status"]
    end
```

### Key Processing Components

#### ReplayProcessor Class
The `ReplayProcessor` handles individual replay file processing with multiprocessing support:

```mermaid
graph LR
    subgraph "ReplayProcessor Lifecycle"
        INIT["__init__<br/>Process Setup"] --> RUN["run()<br/>Main Loop"]
        RUN --> PR["process_replay()<br/>Single Replay"]
        PR --> OBS["Observation Loop<br/>Step Processing"]
        OBS --> ACT["Action Analysis<br/>Feature Extraction"]
        ACT --> STATS["Statistics Update<br/>Data Accumulation"]
    end
```

#### Data Extraction Pipeline
The system extracts multiple types of data from replay observations:

| Data Type | Source | Purpose |
|-----------|--------|---------|
| Mineral Maps | `obs_trans['screen'][5]` | Environment state tracking |
| Player Actions | `obs.actions` | Behavioral analysis |
| Unit Commands | `act_fl.unit_command` | Movement and ability usage |
| Control Groups | `action.action_ui.control_group` | Player strategy analysis |
| Reward Signals | `obs_trans['player'][1]` | Performance metrics |

**Sources:** [replay_mineral.py:173-359](), [replay_mineral.py:70-132](), [replay_mineral.py:247-359]()

### Statistics and Metrics Collection

The system maintains comprehensive statistics about replay processing and game analysis:

```mermaid
graph TD
    subgraph "ReplayStats Collection"
        BS["Basic Stats<br/>replays, steps, camera_move"] --> AD["Action Data<br/>select_pt, select_rect, control_group"]
        AD --> GD["Game Data<br/>maps, races, unit_ids"]
        GD --> AB["Abilities<br/>valid_abilities, made_abilities"]
        AB --> AC["Actions<br/>valid_actions, made_actions"]
        AC --> ER["Error Tracking<br/>crashing_replays, invalid_replays"]
    end
    
    subgraph "Data Aggregation"
        MS["merge()<br/>Combine Statistics"] --> AD
        MS --> GD
        MS --> AB
        MS --> AC
    end
    
    subgraph "Output Format"
        ER --> STR["__str__()<br/>Human Readable"]
        STR --> PRINT["Console Output<br/>Progress Reports"]
    end
```

**Sources:** [replay_mineral.py:70-132](), [replay_mineral.py:361-399]()

## Development Tools and Utilities

### Configuration and Environment Setup

The system provides flexible configuration through command-line flags and environment variables:

| Flag | Default | Purpose |
|------|---------|---------|
| `--parallel` | 1 | Number of parallel processing instances |
| `--step_mul` | 8 | Game steps per observation |
| `--replays` | `replays/mineral1.SC2Replay` | Path to replay files |

### Interface Configuration

The replay processor uses standardized interface settings for consistent data extraction:

```python
size = point.Point(32, 32)
interface = sc_pb.InterfaceOptions(
    raw=True, 
    score=False,
    feature_layer=sc_pb.SpatialCameraSetup(width=24)
)
```

### Multiprocessing Architecture

```mermaid
graph TD
    subgraph "Main Process"
        MAIN["main()<br/>Orchestrator"] --> RQF["ReplayQueueFiller<br/>Thread"]
        MAIN --> SP["StatsPrinter<br/>Thread"]
        MAIN --> WM["Worker Management<br/>Process Creation"]
    end
    
    subgraph "Worker Processes"
        WM --> RP1["ReplayProcessor 0<br/>Process"]
        WM --> RP2["ReplayProcessor 1<br/>Process"]
        WM --> RPN["ReplayProcessor N<br/>Process"]
    end
    
    subgraph "Communication"
        RQF --> RQ["ReplayQueue<br/>JoinableQueue"]
        RP1 --> SQ["StatsQueue<br/>Queue"]
        RP2 --> SQ
        RPN --> SQ
        SQ --> SP
    end
```

**Sources:** [replay_mineral.py:407-447](), [replay_mineral.py:57-63](), [replay_mineral.py:361-399]()

### Error Handling and Monitoring

The system includes comprehensive error tracking and process monitoring:

- **Process Health Monitoring**: Each worker reports status through `ProcessStats`
- **Replay Validation**: Checks for corrupt or invalid replay files  
- **Exception Handling**: Graceful handling of connection and protocol errors
- **Progress Reporting**: Real-time statistics printing every 10 seconds

**Sources:** [replay_mineral.py:134-155](), [replay_mineral.py:157-171](), [replay_mineral.py:232-237]()

---

# Page: NSML Integration and Utilities

# NSML Integration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nsml.py](nsml.py)

</details>



## Purpose and Scope

This document covers the NSML (Naver Smart Machine Learning) integration utilities provided in the pysc2-examples framework. The current implementation consists of stub functions designed to facilitate future integration with NSML's cloud-based machine learning platform.

For information about the core training pipeline that would utilize these utilities, see [Core Training Pipeline](#3). For details about model persistence and evaluation, see [Agent Evaluation](#7.1).

## NSML Overview

NSML is Naver's cloud-based machine learning platform that provides infrastructure for training, monitoring, and deploying machine learning models. In the context of this StarCraft II reinforcement learning framework, NSML integration would enable:

- **Distributed Training**: Leverage cloud resources for parallel training across multiple environments
- **Experiment Tracking**: Monitor training metrics and performance across different runs
- **Model Management**: Centralized storage and versioning of trained models
- **Resource Scaling**: Dynamic allocation of computational resources based on training demands

## Implementation Details

The NSML integration is currently implemented as a set of stub functions in [nsml.py:1-8](). These functions provide the interface contract for future NSML integration while allowing the codebase to remain functional without NSML dependencies.

### Core Functions

| Function | Purpose | Current Implementation |
|----------|---------|----------------------|
| `report()` | Report training metrics and status to NSML platform | Stub implementation |
| `bind()` | Bind model or data artifacts to NSML session | Stub implementation |
| `save()` | Save model checkpoints to NSML storage | Stub implementation |

Each function currently contains only a placeholder assignment (`a = 1`) and accepts arbitrary arguments through `*args` and `**kwargs` parameters, making them compatible with any future NSML API signatures.

**Sources:** [nsml.py:1-8]()

## Integration Architecture

### NSML Platform Integration

```mermaid
graph TD
    subgraph "Training Environment"
        TS["train_mineral_shards.py"]
        A2C["A2C Algorithm"]
        DQN["DQN Algorithm"]
        MODEL["Neural Network Models"]
    end
    
    subgraph "NSML Integration Layer"
        REPORT["nsml.report()"]
        BIND["nsml.bind()"]
        SAVE["nsml.save()"]
    end
    
    subgraph "NSML Platform"
        METRICS["Metrics Dashboard"]
        STORAGE["Model Storage"]
        COMPUTE["Distributed Compute"]
    end
    
    TS --> REPORT
    A2C --> REPORT
    DQN --> REPORT
    
    MODEL --> BIND
    MODEL --> SAVE
    
    REPORT --> METRICS
    BIND --> STORAGE
    SAVE --> STORAGE
    
    COMPUTE --> TS
```

**Sources:** [nsml.py:1-8]()

### Function Call Flow

```mermaid
sequenceDiagram
    participant "Training Script" as TS
    participant "RL Algorithm" as ALG
    participant "nsml.report" as REP
    participant "nsml.bind" as BIND
    participant "nsml.save" as SAVE
    participant "NSML Platform" as NSML
    
    TS->>BIND: "bind(model_fn, data_fn)"
    BIND-->>NSML: "Register model/data handlers"
    
    loop "Training Loop"
        ALG->>REP: "report(step=i, loss=loss, reward=reward)"
        REP-->>NSML: "Send metrics"
        
        alt "Checkpoint Condition"
            ALG->>SAVE: "save(checkpoint_name)"
            SAVE-->>NSML: "Store model checkpoint"
        end
    end
```

**Sources:** [nsml.py:1-8]()

## Usage Context

### Typical Integration Pattern

In a full NSML implementation, these functions would typically be used within the training scripts as follows:

1. **Session Binding**: The `bind()` function would be called during initialization to register model and data loading functions with the NSML platform
2. **Metrics Reporting**: The `report()` function would be called periodically during training to send performance metrics to NSML's monitoring dashboard
3. **Model Persistence**: The `save()` function would be called at checkpoints to store trained models in NSML's storage system

### Current Stub Behavior

The stub implementations in [nsml.py:1-8]() allow training scripts to include NSML function calls without requiring actual NSML platform connectivity. This design enables:

- **Development Flexibility**: Code can be written with NSML integration in mind without platform dependencies
- **Testing Compatibility**: Training scripts can be tested locally without cloud platform access
- **Future Migration**: Easy transition to full NSML implementation by replacing stub functions

**Sources:** [nsml.py:1-8]()

## Implementation Considerations

### Future Enhancement Requirements

When implementing full NSML integration, the following enhancements would be necessary:

1. **Authentication**: Implement NSML session authentication and authorization
2. **Error Handling**: Add proper exception handling for network and platform errors
3. **Data Serialization**: Implement proper serialization for model states and metrics
4. **Configuration Management**: Add configuration options for NSML endpoint and session parameters

### Compatibility Maintenance

The current stub design ensures that existing training scripts will continue to function when NSML integration is fully implemented, as the function signatures can be maintained while adding full functionality.

**Sources:** [nsml.py:1-8]()

---

# Page: Data Analysis and Replay Processing

# Data Analysis and Replay Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [replay_mineral.py](replay_mineral.py)
- [replays/mineral1.SC2Replay](replays/mineral1.SC2Replay)

</details>



## Purpose and Scope

This document covers the replay analysis and data processing capabilities of the pysc2-examples framework. The system provides tools for extracting statistical information, trajectories, and behavioral patterns from StarCraft II replay files. This functionality is primarily implemented through automated replay processing pipelines that can analyze multiple replays in parallel and generate structured datasets for further analysis.

For information about training agent evaluation and live gameplay analysis, see [Agent Evaluation](#7.1).

## System Architecture

The replay processing system is built around a multiprocessing architecture that can efficiently analyze large collections of StarCraft II replay files. The system extracts comprehensive statistics about player behavior, game state transitions, and action patterns.

### Replay Processing Pipeline

```mermaid
graph TB
    subgraph "Input Layer"
        RF["Replay Files<br/>(.SC2Replay)"]
        CONFIG["Command Line Flags<br/>--replays, --parallel"]
    end
    
    subgraph "Queue Management"
        RQ["replay_queue<br/>(JoinableQueue)"]
        SQ["stats_queue<br/>(Queue)"]
        RQF["replay_queue_filler<br/>(Thread)"]
    end
    
    subgraph "Processing Layer"
        RP["ReplayProcessor<br/>(Process)"]
        SC2["SC2 Controller<br/>(run_config.start)"]
        FEAT["features.Features<br/>(PySC2)"]
    end
    
    subgraph "Statistics Collection"
        RS["ReplayStats<br/>(Aggregated Stats)"]
        PS["ProcessStats<br/>(Per-Process Stats)"]
        TD["td_maps<br/>(Trajectory Data)"]
    end
    
    subgraph "Output Layer"
        JSON["JSON Files<br/>(trajectories/*.json)"]
        CONSOLE["Console Output<br/>(Statistics Summary)"]
    end
    
    RF --> RQF
    CONFIG --> RQF
    RQF --> RQ
    
    RQ --> RP
    RP --> SQ
    RP --> SC2
    SC2 --> FEAT
    
    RP --> RS
    RP --> PS
    RP --> TD
    
    RS --> CONSOLE
    PS --> CONSOLE
    TD --> JSON
    
    SQ --> CONSOLE
```

Sources: [replay_mineral.py:1-447]()

### Core Components

The replay processing system consists of several key classes and components that work together to extract and analyze replay data.

#### ReplayStats Class

The `ReplayStats` class serves as the primary data structure for accumulating statistics across all processed replays.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `replays` | int | Total number of replays processed |
| `steps` | int | Total game steps observed |
| `maps` | defaultdict | Map name frequency counts |
| `races` | defaultdict | Player race distribution |
| `unit_ids` | defaultdict | Unit type occurrence counts |
| `valid_abilities` | defaultdict | Available ability statistics |
| `made_abilities` | defaultdict | Executed ability statistics |
| `valid_actions` | defaultdict | Available action statistics |
| `made_actions` | defaultdict | Executed action statistics |
| `td_maps` | list | Trajectory data points |

Sources: [replay_mineral.py:70-132]()

#### ReplayProcessor Class

The `ReplayProcessor` class implements the core replay analysis logic as a multiprocessing worker.

```mermaid
graph TD
    subgraph "ReplayProcessor Lifecycle"
        INIT["__init__<br/>(proc_id, run_config, queues)"]
        RUN["run()<br/>Main Process Loop"]
        SC2START["SC2 Instance Startup"]
        REPLAY_LOOP["Replay Processing Loop"]
        PROCESS["process_replay()<br/>Single Replay Analysis"]
        SHUTDOWN["Process Shutdown"]
    end
    
    subgraph "Replay Analysis Steps"
        START_REPLAY["start_replay<br/>(SC2 API Call)"]
        OBSERVE_LOOP["Observation Loop"]
        EXTRACT_FEATURES["Feature Extraction"]
        ACTION_ANALYSIS["Action Analysis"]
        STATS_UPDATE["Statistics Update"]
    end
    
    INIT --> RUN
    RUN --> SC2START
    SC2START --> REPLAY_LOOP
    REPLAY_LOOP --> PROCESS
    PROCESS --> START_REPLAY
    START_REPLAY --> OBSERVE_LOOP
    OBSERVE_LOOP --> EXTRACT_FEATURES
    EXTRACT_FEATURES --> ACTION_ANALYSIS
    ACTION_ANALYSIS --> STATS_UPDATE
    STATS_UPDATE --> OBSERVE_LOOP
    OBSERVE_LOOP --> SHUTDOWN
```

Sources: [replay_mineral.py:173-359]()

## Data Extraction Process

The replay processing system extracts multiple types of data from StarCraft II replays, focusing on both high-level statistics and detailed trajectory information.

### Feature Extraction Pipeline

```mermaid
flowchart TD
    subgraph "SC2 Replay Data"
        REPLAY_DATA["replay_data<br/>(Binary Replay File)"]
        MAP_DATA["map_data<br/>(Map Information)"]
        PLAYER_INFO["player_info<br/>(Player Statistics)"]
    end
    
    subgraph "PySC2 Processing"
        CONTROLLER["controller.observe()<br/>(SC2 API)"]
        FEATURES["feat.transform_obs()<br/>(Feature Transformation)"]
        ACTIONS["obs.actions<br/>(Action Sequences)"]
    end
    
    subgraph "Extracted Features"
        SCREEN["screen[5] == 3<br/>(Mineral Locations)"]
        SELECTED["screen[7]<br/>(Unit Selection)"]
        PLAYER_STATS["player[1]/100<br/>(Episode Reward)"]
        UNIT_COMMANDS["unit_command<br/>(Movement Actions)"]
        CONTROL_GROUPS["control_group<br/>(Group Management)"]
    end
    
    subgraph "Trajectory Data"
        TD_MAP["td_map Dictionary<br/>{step, done, obs, action, x, y, reward}"]
        JSON_OUTPUT["JSON Lines Output<br/>(trajectories/mineral1.json)"]
    end
    
    REPLAY_DATA --> CONTROLLER
    MAP_DATA --> CONTROLLER
    PLAYER_INFO --> CONTROLLER
    
    CONTROLLER --> FEATURES
    CONTROLLER --> ACTIONS
    
    FEATURES --> SCREEN
    FEATURES --> SELECTED
    FEATURES --> PLAYER_STATS
    
    ACTIONS --> UNIT_COMMANDS
    ACTIONS --> CONTROL_GROUPS
    
    SCREEN --> TD_MAP
    UNIT_COMMANDS --> TD_MAP
    PLAYER_STATS --> TD_MAP
    
    TD_MAP --> JSON_OUTPUT
```

Sources: [replay_mineral.py:247-359]()

### Statistics Collection

The system collects comprehensive statistics about replay content and player behavior:

#### Action Statistics
- **Valid Actions**: Actions available to players at each step [replay_mineral.py:348-349]()
- **Made Actions**: Actions actually executed by players [replay_mineral.py:339]()
- **Ability Usage**: Frequency of specific StarCraft II abilities [replay_mineral.py:320-321](), [replay_mineral.py:342-343]()

#### Game State Statistics
- **Unit Tracking**: Types and counts of units present [replay_mineral.py:345-346]()
- **Map Analysis**: Distribution of maps in the replay dataset [replay_mineral.py:213]()
- **Player Information**: Race selection and performance metrics [replay_mineral.py:214-217]()

#### Interaction Statistics
- **Camera Movement**: Frequency of camera repositioning [replay_mineral.py:322-323]()
- **Unit Selection**: Point and rectangle selection patterns [replay_mineral.py:324-327]()
- **Control Groups**: Usage of control group management [replay_mineral.py:328-333]()

Sources: [replay_mineral.py:296-350]()

## Output Formats

The replay processing system generates structured output in multiple formats for downstream analysis.

### Trajectory Data Format

The system outputs trajectory data as JSON Lines format, where each line represents a single game state transition:

```json
{
  "step": 1,
  "done": false,
  "obs": [[0,0,1,0,...], [1,0,0,1,...]],
  "base_action": 0,
  "x": 15,
  "y": 20,
  "reward": 1
}
```

| Field | Type | Description |
|-------|------|-------------|
| `step` | int | Sequential step number in replay |
| `done` | bool | Episode termination flag |
| `obs` | 2D array | Mineral map observation (32x32) |
| `base_action` | int | Control group identifier |
| `x`, `y` | int | Target coordinates for movement |
| `reward` | int | Reward signal (score delta) |

Sources: [replay_mineral.py:309-319](), [replay_mineral.py:386-390]()

### Statistics Summary Format

The system outputs comprehensive statistics summaries to the console, including:

- **Replay Overview**: Total replays processed, steps observed
- **Interaction Metrics**: Camera moves, selections, control group usage
- **Content Analysis**: Map distribution, race statistics, unit type frequencies
- **Action Analysis**: Available vs. executed actions and abilities
- **Error Tracking**: Invalid and crashing replay identification

Sources: [replay_mineral.py:114-131]()

## Configuration and Usage

### Command Line Interface

The replay processing system accepts several configuration parameters:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--replays` | string | Required | Path to replay file or directory |
| `--parallel` | int | 1 | Number of parallel processing workers |
| `--step_mul` | int | 8 | Game steps per observation |

Sources: [replay_mineral.py:50-54]()

### Processing Parameters

The system uses predefined interface settings for consistent replay analysis:

- **Screen Resolution**: 32x32 pixels for feature extraction
- **Interface Mode**: Raw data access with feature layers enabled
- **Minimap Resolution**: 32x32 pixels matching screen resolution
- **Feature Layer Width**: 24 pixels for spatial camera setup

Sources: [replay_mineral.py:57-62]()

### Parallel Processing Architecture

```mermaid
graph LR
    subgraph "Main Process"
        MAIN["main()<br/>Orchestrator"]
        SQ["stats_queue<br/>(Multiprocessing Queue)"]
        ST["stats_thread<br/>(Threading)"]
    end
    
    subgraph "Worker Processes"
        RP1["ReplayProcessor 1<br/>(Process)"]
        RP2["ReplayProcessor 2<br/>(Process)"]
        RPN["ReplayProcessor N<br/>(Process)"]
    end
    
    subgraph "Shared Resources"
        RQ["replay_queue<br/>(JoinableQueue)"]
        RC["run_config<br/>(SC2 Configuration)"]
    end
    
    MAIN --> RP1
    MAIN --> RP2
    MAIN --> RPN
    
    RP1 --> SQ
    RP2 --> SQ
    RPN --> SQ
    
    SQ --> ST
    
    RP1 --> RQ
    RP2 --> RQ
    RPN --> RQ
    
    RP1 --> RC
    RP2 --> RC
    RPN --> RC
```

Sources: [replay_mineral.py:407-444]()

The system launches multiple `ReplayProcessor` instances as separate processes, each with its own StarCraft II instance, enabling parallel analysis of replay files while maintaining process isolation and fault tolerance.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [acer/acer_simple.py](acer/acer_simple.py)
- [pylintrc](pylintrc)

</details>



This document covers the development tools, configuration files, and project metadata that support the pysc2-examples codebase. It includes code quality configuration, version control settings, licensing information, and development environment setup considerations.

For information about NSML integration and utilities, see [NSML Integration and Utilities](#8.1). For data analysis tools, see [Data Analysis and Replay Processing](#8.2).

## Code Quality Configuration

The project uses Pylint for automated code quality analysis and enforcement of coding standards. The configuration is centralized in the `pylintrc` file, which defines comprehensive rules for code style, complexity limits, and naming conventions.

### Pylint Configuration Structure

```mermaid
graph TD
    pylintrc["pylintrc configuration file"]
    
    subgraph "Core Sections"
        master["MASTER section<br/>Profile settings, plugins"]
        messages["MESSAGES CONTROL<br/>Error/warning filters"]
        reports["REPORTS section<br/>Output formatting"]
    end
    
    subgraph "Code Analysis Rules"
        variables["VARIABLES section<br/>Import and naming rules"]
        basic["BASIC section<br/>Naming patterns, docstrings"]
        format["FORMAT section<br/>Line length, indentation"]
    end
    
    subgraph "Quality Metrics"
        design["DESIGN section<br/>Complexity limits"]
        similarities["SIMILARITIES<br/>Code duplication detection"]
        typecheck["TYPECHECK<br/>Dynamic attribute handling"]
    end
    
    pylintrc --> master
    pylintrc --> messages
    pylintrc --> reports
    pylintrc --> variables
    pylintrc --> basic
    pylintrc --> format
    pylintrc --> design
    pylintrc --> similarities
    pylintrc --> typecheck
```

**Sources:** [pylintrc:1-236]()

### Key Configuration Settings

The Pylint configuration enforces several important development standards:

| Category | Setting | Value | Purpose |
|----------|---------|-------|---------|
| Line Length | `max-line-length` | 80 characters | Ensures code readability |
| Module Size | `max-module-lines` | 1000 lines | Prevents overly large files |
| Function Complexity | `max-args` | 5 arguments | Limits function complexity |
| Class Design | `max-attributes` | 7 attributes | Controls class complexity |
| Code Duplication | `min-similarity-lines` | 4 lines | Detects code duplication |

The naming conventions are strictly enforced through regular expressions:

- **Modules:** `(([a-z_][a-z0-9_]*)|([A-Z][a-zA-Z0-9]+))$`
- **Functions:** `[a-z_][a-z0-9_]{2,30}$`
- **Classes:** `[A-Z_][a-zA-Z0-9]+$`
- **Variables:** `[a-z_][a-z0-9_]{2,30}$`

**Sources:** [pylintrc:136-236]()

## Version Control Configuration

The project uses Git for version control with specific ignore patterns to exclude development artifacts and generated files from the repository.

### Git Ignore Structure

```mermaid
graph LR
    gitignore[".gitignore file"]
    
    subgraph "Excluded Files"
        ide[".idea<br/>IntelliJ/PyCharm IDE files"]
        python["*.pyc<br/>Python bytecode files"]
        logs["tensorboard<br/>Training logs directory"]
    end
    
    gitignore --> ide
    gitignore --> python
    gitignore --> logs
```

The `.gitignore` configuration excludes:

- **IDE files:** `.idea` directory (IntelliJ IDEA/PyCharm configuration)
- **Python artifacts:** `*.pyc` compiled Python files
- **Training outputs:** `tensorboard` directory containing training logs and metrics

This ensures that only source code and essential configuration files are tracked in version control, while excluding environment-specific and generated files.

**Sources:** [.gitignore:1-3]()

## Licensing and Legal Framework

The project is distributed under the Apache License 2.0, which provides a permissive open-source licensing framework with specific terms for distribution, modification, and patent rights.

### License Structure

```mermaid
graph TD
    license["Apache License 2.0"]
    
    subgraph "Key Provisions"
        copyright["Copyright Grant<br/>Perpetual, worldwide license"]
        patent["Patent Grant<br/>Royalty-free patent license"]
        distribution["Distribution Terms<br/>Source/binary distribution rules"]
    end
    
    subgraph "Requirements"
        attribution["Attribution<br/>License notice inclusion"]
        notices["Change Notices<br/>Modification documentation"]
        disclaimer["Warranty Disclaimer<br/>AS-IS basis"]
    end
    
    license --> copyright
    license --> patent
    license --> distribution
    license --> attribution
    license --> notices
    license --> disclaimer
```

The Apache License 2.0 grants users the right to:

- Use, reproduce, and distribute the software
- Create derivative works
- Sublicense the software
- Distribute in source or binary form

With the requirement to:

- Include the license text in distributions
- Provide attribution notices
- Document changes to the original work

**Sources:** [LICENSE:1-202]()

## Development Environment Setup

### Code Quality Integration

The development environment should integrate Pylint for continuous code quality monitoring. The configuration supports several development workflows:

```mermaid
graph LR
    dev["Developer Workflow"]
    
    subgraph "Code Quality Pipeline"
        edit["Code Editing"]
        lint["Pylint Analysis"]
        fix["Issue Resolution"]
        commit["Git Commit"]
    end
    
    subgraph "Configuration Files"
        pylintrc_ref["pylintrc<br/>Quality rules"]
        gitignore_ref[".gitignore<br/>File exclusions"]
    end
    
    dev --> edit
    edit --> lint
    lint --> fix
    fix --> commit
    
    lint --> pylintrc_ref
    commit --> gitignore_ref
```

### Recommended Development Tools

Based on the configuration files, the development environment should include:

1. **Python Linting:** Pylint with the provided configuration
2. **IDE Support:** IntelliJ IDEA/PyCharm (`.idea` directory excluded)
3. **Version Control:** Git with configured ignore patterns
4. **Training Monitoring:** TensorBoard (logs directory excluded from VCS)

### Project Structure Considerations

The development configuration supports the modular architecture of the pysc2-examples project:

- **Algorithmic modules:** A2C, DQN implementations with quality constraints
- **Training scripts:** Main training orchestrators with complexity limits
- **Utility modules:** Common functions with naming conventions
- **Configuration files:** Environment and parameter settings

**Sources:** [pylintrc:1-236](), [.gitignore:1-3](), [LICENSE:1-202]()

## Configuration File Relationships

```mermaid
graph TD
    repo["pysc2-examples Repository"]
    
    subgraph "Development Configuration"
        pylint_config["pylintrc<br/>Code Quality Rules"]
        git_config[".gitignore<br/>Version Control Exclusions"]
        license_file["LICENSE<br/>Apache 2.0 Terms"]
    end
    
    subgraph "Excluded Artifacts"
        bytecode["*.pyc files<br/>Python compilation"]
        ide_files[".idea directory<br/>IDE configuration"]
        logs["tensorboard directory<br/>Training metrics"]
    end
    
    repo --> pylint_config
    repo --> git_config
    repo --> license_file
    
    git_config --> bytecode
    git_config --> ide_files
    git_config --> logs
    
    pylint_config -.-> "All Python modules"
    license_file -.-> "Distribution and usage"
```

The development configuration files work together to maintain code quality while excluding generated artifacts from version control and providing clear licensing terms for distribution and usage.

**Sources:** [pylintrc:1-236](), [.gitignore:1-3](), [LICENSE:1-202]()